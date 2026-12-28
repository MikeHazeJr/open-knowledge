import os
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from knowledge import bundle, learner
from knowledge.formats import Invalid, decode, encode
from knowledge.proof import HISTORY_FOCUS, render
from tests.support import cli, fixture, synthetic_public
from tests.test_reader import targets


class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.catalog_link = False
        self.ids = []
        self.switches = []
        self.local_links = []
        self.feed(html.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            url = attrs["href"]
            if "hreflang" in attrs:
                self.switches.append((attrs["hreflang"], url))
            elif url.startswith("?view="):
                base, marker, path = url.partition("#")
                if not marker or not base.removeprefix("?view=").isdigit():
                    raise AssertionError(url)
                self.local_links.append("#" + path)
            elif url == "catalog.json" and "download" in attrs:
                self.catalog_link = True
            elif not url.startswith("https://"):
                self.local_links.append(url)


class BundleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_cli_round_trip_into_editable_files_and_deterministic_exports(self):
        first = cli("export").stdout
        self.assertTrue(first.endswith(b"\n"))
        self.assertEqual(decode(first), fixture())
        packed = self.root / "catalog.json"
        packed.write_bytes(first)
        self.assertIn(b"records", cli("check", packed).stdout)
        output = self.root / "editable"
        cli("unpack", packed, output)
        self.assertEqual(
            {f.name for f in output.iterdir()},
            {"manifest.json", "taxonomy.json", "records.json", "links.json", "rights.json", "translations.json"},
        )
        for path in output.iterdir():
            self.assertEqual(decode(path.read_bytes()), decode((bundle.EXAMPLE / path.name).read_bytes()))
        # An unrelated private file, even if corrupt, is outside the package.
        (output / "history.learner.json").write_text("broken private entry")
        second = cli("export", output, env={**os.environ, "PYTHONHASHSEED": "29", "TZ": "UTC"}).stdout
        self.assertEqual(first, second)
        self.assertEqual(first, cli("export", packed).stdout)
        self.assertEqual(bundle.load(output), bundle.load(packed))
        self.assertNotIn(b"private entry", first)
        before = (output / "records.json").read_bytes()
        cli("unpack", packed, output, succeeds=False)
        self.assertEqual(before, (output / "records.json").read_bytes())

    def test_cli_published_reads_and_export_ignore_invalid_history(self):
        p = synthetic_public()
        output = self.root / "public"
        bundle.unpack(p, output)
        target = "concept:true-leaf/limits"
        before = cli("read", target, "--catalog", output).stdout
        published = cli("export", output).stdout
        self.assertEqual(decode(before)["target"], target)
        self.assertEqual(decode(published), p)
        (output / "history.learner.json").write_bytes(b"not JSON")
        (output / "learner.json").write_bytes(b'{"format":"open-knowledge.learner/1"}')
        self.assertEqual(before, cli("read", "true-leaves/limits", "--catalog", output).stdout)
        self.assertEqual(published, cli("export", output).stdout)
        with patch("knowledge.learner.restore", side_effect=OSError("unavailable")) as spy:
            self.assertEqual(bundle.export(bundle.load(output)), published)
            spy.assert_not_called()

    def test_cli_editorial_preview_separate_from_guest_reads(self):
        result = cli("read", "seed-leaf", succeeds=False)
        self.assertIn(b"unpublished", result.stderr)
        preview = cli("read", "seed-leaf/inside", "--preview", "--locale", "es").stdout
        self.assertEqual(decode(preview)["mode"], "example")
        self.assertEqual(decode(preview)["label"]["lang"], "es")
        self.assertIn(b"not published", cli("proof").stdout)

    def test_cli_rejects_invalid_source_before_writing_anything(self):
        bad = self.root / "bad.json"
        bad.write_text('{"format":"open-knowledge.catalog/1","format":null}')
        self.assertIn(b"duplicate JSON key", cli("check", bad, succeeds=False).stderr)
        bad.write_bytes(encode(learner.empty()))
        out = self.root / "no-output"
        cli("unpack", bad, out, succeeds=False)
        self.assertFalse(out.exists())
        p = fixture()
        p["records"][0]["about"].append("concept:broken")
        bad.write_bytes(encode(p))
        self.assertIn(b"unknown record", cli("export", bad, succeeds=False).stderr)

    def test_no_lossy_decode_and_no_manifest_overrides(self):
        for raw in (b"{", b"\xff", b'{"x":1,"x":2}', b'{"x":NaN}', b"1.0", b"Infinity"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                decode(raw)
        (self.root / "manifest.json").write_bytes(encode(fixture()))
        with self.assertRaisesRegex(Invalid, "metadata"):
            bundle.load(self.root)
        for part in ("editorial", "approval"):
            with self.subTest(part=part):
                package = synthetic_public()
                entry = package["editorial"]
                if part == "approval":
                    entry = entry["approval"]
                entry["revision"] = 1.0
                with self.assertRaisesRegex(Invalid, "integer"):
                    bundle.export(package)

    def test_proof_preserves_text_and_contains_no_active_markup_from_authors(self):
        p = fixture()
        p["records"][0]["label"]["en"] = 'Leaves <em> & "light"'
        p["records"][0]["levels"][0]["body"]["en"][0] = "<script>example</script>"
        html = render(p)
        self.assertIn("Leaves &lt;em&gt; &amp; &quot;light&quot;", html)
        self.assertIn("&lt;script&gt;example&lt;/script&gt;", html)
        self.assertNotIn("<script", html)
        self.assertNotIn("localStorage", html)


    def test_editions_are_relocatable_with_every_fragment_and_no_shared_service(self):
        catalog = self.root / "catalog.json"
        catalog.write_bytes(bundle.export(fixture()))
        output = self.root / "mirror"
        cli("editions", output, "--catalog", catalog)
        files = {
            "en": "index.html", "es": "catalog-es.html",
            "pt-BR": "catalog-pt-BR.html", "ar": "catalog-ar.html",
        }
        self.assertEqual({f.name for f in output.iterdir()}, set(files.values()) | {"catalog.json"})
        self.assertEqual((output / "catalog.json").read_bytes(), catalog.read_bytes())
        expected_ids = {target for target, _ in targets(fixture())}
        canonical = {key for _, key in targets(fixture())}
        for lang, name in files.items():
            raw = (output / name).read_bytes()
            self.assertIn(f'<html lang="{lang}"'.encode(), raw)
            self.assertEqual(raw.count(b"<script"), 1)
            self.assertIn(HISTORY_FOCUS.encode(), raw)
            self.assertNotIn(b"<script src=", raw)
            self.assertNotIn(b"<iframe", raw)
            self.assertNotIn(b"localStorage", raw)
            doc = Markup(raw)
            self.assertTrue(doc.catalog_link)
            self.assertCountEqual(doc.ids, expected_ids)
            self.assertTrue(doc.local_links)
            self.assertFalse(set(doc.local_links) - {"#" + target for target in expected_ids})
            self.assertCountEqual(doc.switches, [
                (other, filename + "#" + target) for other, filename in files.items()
                for target in canonical if other != lang
            ])
        # An existing mirror is left untouched. A single-language proof has no sibling links.
        previous = (output / "index.html").read_bytes()
        cli("editions", output, succeeds=False)
        self.assertEqual((output / "index.html").read_bytes(), previous)
        proof = cli("proof", "--locale", "pt-BR").stdout
        self.assertIn("traduções automáticas sem revisão".encode(), proof)
        self.assertIn("Tradução automática sem revisão".encode(), proof)
        self.assertFalse(Markup(proof).switches)
        cli("proof", "--locale", "pt-PT", succeeds=False)

    def test_cli_meanings_are_contextual_and_require_explicit_preview_for_drafts(self):
        cli("meanings", "--locale", "pt-BR", "raiz", succeeds=False)
        hits = decode(cli("meanings", "--preview", "--locale", "pt-BR", "raiz").stdout)
        self.assertEqual([hit["id"] for hit in hits], ["concept:plant-root", "concept:polynomial-root"])
        self.assertEqual([hit["domains"][0]["text"] for hit in hits],
                         ["Botânica e horticultura", "Matemática e raciocínio"])
        synonym = decode(cli("meanings", "--preview", "--locale", "pt-BR", "folha embrionaria").stdout)
        self.assertEqual(synonym[0]["id"], "concept:cotyledon")
        self.assertEqual(synonym[0]["match"]["text"], "folha embrionária")
