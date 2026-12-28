"""The inspection copy may contain only public example data and local studio assets."""

import json
import unittest

from knowledge.bundle import export, load
from knowledge.formats import ROOT
from knowledge.proof import filename
from knowledge.reader import Reader
from studio.fixture import fixture


class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = load()
        cls.output = ROOT / "studio/dist"
        cls.preview = cls.output / "preview"
        cls.views = json.loads((cls.output / "fixture.json").read_bytes())
        cls.reader = Reader(cls.package, preview=True)

    def test_build_uses_the_example_only_and_keeps_its_complete_catalog(self):
        self.assertEqual(self.package["mode"], "example")
        self.assertEqual((self.preview / "reader/catalog.json").read_bytes(), export(self.package))
        self.assertEqual(self.views, fixture(self.package))
        self.assertEqual(set(self.views), set(self.package["locales"]))
        for mode in ("draft", "unknown"):
            with self.assertRaises(ValueError):
                fixture({**self.package, "mode": mode})
        expected = {"index.html", "style.css", "studio.js", "roots.svg", "interval.svg",
                    "third-party-notices.txt", "reader/catalog.json"}
        for lang in self.views:
            expected.add("reader/" + filename(lang, self.reader.default))
        actual = {file.relative_to(self.preview).as_posix() for file in self.preview.rglob("*") if file.is_file()}
        self.assertEqual(actual, expected)

    def test_reader_projection_preserves_language_domains_hints_and_target_context(self):
        for lang, view in self.views.items():
            self.assertEqual(view["file"], filename(lang, self.reader.default))
            self.assertEqual([p["id"] for p in view["pages"]], [r["id"] for r in self.package["records"]])
            for item in view["pages"]:
                page = self.reader.read(item["id"], lang)
                for key in ("id", "label", "summary", "levels", "vocabulary", "domains"):
                    self.assertEqual(item[key], page[key])
                for key in ("criterion", "objective", "steps", "hints", "uses"):
                    self.assertEqual(item["details"].get(key), page["details"].get(key))
                self.assertEqual(item["links"], [link for link in page["links"]
                                                if link["type"] in ("association", "application")])
