"""Check the ordinary build, its public boundaries and the proposed v1 failures."""

import base64
import gzip
import json
import re
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from knowledge import bundle
from knowledge.formats import Invalid, encode
from knowledge.reader import Reader
from activities.language_review import issues

ROOT = Path(__file__).resolve().parents[2]


def command(*args):
    return subprocess.run([sys.executable, "-m", *args], cwd=ROOT, capture_output=True)


class Inspector(HTMLParser):
    def __init__(self, document):
        super().__init__()
        self.ids = []
        self.links = []
        self.scripts = 0
        self.assets = []
        self.descriptions = 0
        self.bad = []
        self.feed(document)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "desc":
            self.descriptions += 1
        if tag == "script":
            self.scripts += 1
        if "data-asset" in attrs:
            self.assets.append(attrs)
        if tag == "svg" and not (attrs.get("aria-label") and attrs.get("role") == "img" and "data-asset" in attrs):
            self.bad.append("unlabeled image")
        if tag in {"img", "image", "video", "audio", "object", "iframe", "embed", "form", "canvas"}:
            self.bad.append(tag)
        if any(name.startswith("on") or name in {"src", "srcset", "poster", "action", "style"} for name in attrs):
            self.bad.append("unexpected attribute")


class InspectionBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.directory = Path(tmp.name) / "original"
        command_result = command("activities.preview", cls.directory)
        if command_result.returncode:
            raise RuntimeError(command_result.stderr.decode())
        cls.documents = {file.relative_to(cls.directory).as_posix(): Inspector(file.read_text(encoding="utf8"))
                         for file in cls.directory.rglob("*.html")}

    def test_deterministic_movable_files_original_bundle_and_no_overwrite(self):
        other = self.directory.parent / "another copy"
        self.assertEqual(command("activities.preview", other).returncode, 0)

        def contents(folder):
            return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}

        first = contents(self.directory)
        self.assertEqual(first, contents(other))
        self.assertEqual(first["catalog/catalog.json"], bundle.export(bundle.load()))
        self.assertEqual(len(first), 11)
        self.assertNotEqual(command("activities.preview", other).returncode, 0)
        self.assertEqual(first, contents(other))
        for path, data in first.items():
            if path.startswith("catalog/"):
                continue
            self.assertLess(len(data), 144 * 1024, path)
            self.assertFalse(re.search(rb"(?:fetch\(|localStorage|sessionStorage|indexedDB|sendBeacon|url\()", data))

    def test_relative_links_keep_every_local_destination_and_only_citations_leave(self):
        for path, parsed in self.documents.items():
            if path.startswith("catalog/"):
                continue
            self.assertEqual(len(parsed.ids), len(set(parsed.ids)), path)
            self.assertEqual(parsed.scripts, 0 if path.startswith("data-") else 1)
            self.assertFalse(parsed.bad, (path, parsed.bad))
            for target in parsed.links:
                url = urlsplit(target)
                if url.scheme or url.netloc:
                    self.assertEqual(url.scheme, "https")
                    self.assertIn(url.hostname, {"openstax.org", "www.phys.unsw.edu.au"})
                    continue
                self.assertFalse(url.query)
                self.assertIn(url.path or path, self.documents)
                if url.fragment:
                    self.assertIn(url.fragment, self.documents[url.path or path].ids, (path, target))

    def test_inert_language_copy_is_exactly_the_other_checked_workshop(self):
        files = {"en": "index.html", "pt-BR": "pt-BR.html"}
        for lang, filename in files.items():
            other = "en" if lang == "pt-BR" else "pt-BR"
            source = (self.directory / filename).read_bytes()
            other_page = (self.directory / files[other]).read_bytes()
            copies = re.findall(rb'<template data-edition="([^"]+)">([^<]+)</template>', source)
            self.assertEqual(len(copies), 1)
            tag, payload = copies[0]
            self.assertEqual(tag.decode(), other)
            body = other_page.split(b'<body>', 1)[1].split(b'<template data-edition=', 1)[0]
            self.assertNotIn(b"<script", body)
            self.assertEqual(gzip.decompress(base64.b64decode(payload, validate=True)), body)
        self.assertNotIn(b"<template", (self.directory / "ar.html").read_bytes())

    def test_all_visuals_have_draft_metadata_and_no_media_dependencies(self):
        expected = Counter({"seedling-pair": 2, "event-window": 4, "string-modes": 5,
                            "interval-chapters": 1, "string-chapters": 1})
        for name in ("index.html", "pt-BR.html", "ar.html"):
            assets = self.documents[name].assets
            self.assertEqual(self.documents[name].descriptions, 11)
            self.assertEqual(Counter(row["data-asset"] for row in assets), expected)
            for row in assets:
                self.assertEqual(row["data-origin"], "original")
                self.assertEqual(row["data-rights"], "pending")
                self.assertEqual(row["data-revision"], "1")
        self.assertFalse(any(doc.assets for name, doc in self.documents.items() if name.startswith("data-")))

    def test_v1_rejects_proposed_media_and_simulation_fields_before_any_reader_switch(self):
        for name, value in [
            ("media", {"chapters": [{"caption": {"en": "Example"}}]}),
            ("simulation", {"model": "event-window", "revision": 1}),
            ("downloads", [{"type": "text/html"}]),
        ]:
            with self.subTest(field=name):
                package = bundle.load()
                target = next(row for row in package["records"] if row["id"] == "learning-object:two-checks")
                target[name] = value
                bad = self.directory.parent / "not-v1.json"
                bad.write_bytes(encode(package))
                result = command("knowledge", "check", bad)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stderr.decode())
                self.assertFalse(result.stdout)
        self.assertEqual(command("knowledge", "check", self.directory / "catalog" / "catalog.json").returncode, 0)

    def test_language_report_distinguishes_fallback_and_unreviewed_wording(self):
        result = command("activities.language_review")
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report["mode"], "example")
        self.assertEqual(report["outsideCatalog"]["status"], "draft")
        en, br = (report["displayedFieldIssues"][lang] for lang in ("en", "pt-BR"))
        self.assertEqual({r["record"] for r in en if r["needsLanguage"]}, {"learning-object:seedling-stages"})
        self.assertEqual({r["record"] for r in br if r["needsLanguage"]},
                         {"learning-object:two-notes", "skill:bound-an-event", "project:leaf-story"})
        self.assertEqual([r["field"] for r in br if r["field"].startswith("hint/")], ["hint/0", "hint/1"])
        self.assertTrue(any(r["field"] == "compare/folha/definition" for r in br))
        caption = next(r for r in br if r["field"] == "caption")
        self.assertFalse(caption["needsLanguage"])
        self.assertEqual((caption["lang"], caption["method"], caption["review"]), ("pt-BR", "machine", "draft"))
        self.assertFalse(any("text" in r or "author" in r for r in en + br))

    def test_changed_source_and_missing_rights_do_not_qualify_as_localization(self):
        target = "learning-object:two-checks"
        package = bundle.load()
        stored = bundle.export(package)
        record = next(item for item in package["records"] if item["id"] == target)
        # Change only the original. The unreviewed Brazilian translation now
        # belongs to an older revision and its text must not be counted.
        record["label"]["en"] += " (revised)"
        record["editorial"]["revision"] += 1
        rows = issues(Reader(package, preview=True), [target], "pt-BR")
        self.assertTrue(rows and all(row["needsLanguage"] and row["lang"] == "en" for row in rows))
        self.assertTrue(all(row["sourceRevision"] == 2 for row in rows))
        del record["editorial"]["rights"]
        with self.assertRaisesRegex(Invalid, "rights"):
            Reader(package, preview=True)
        self.assertEqual(stored, bundle.export(bundle.load()))
