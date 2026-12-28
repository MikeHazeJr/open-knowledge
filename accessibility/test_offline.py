"""Exercise guest refusal, portable reading, revisions, rights and link failures."""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from accessibility.contracts import routes
from accessibility.fixtures import cli
from knowledge import bundle
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader
from offline import coverage, links
from offline.guide import _bars
from offline.package import build


class OfflineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load()
        cls.edition = build(cls.catalog, preview=True)

    def test_guest_fails_closed_and_author_can_read_the_exact_anchor(self):
        target = "learning-object:seedling-stages/compare/folha"
        result = cli("knowledge", "read", target, success=False)
        self.assertIn(b"unpublished", result.stderr)
        for command in ("accessibility.publication", "accessibility.check_reader"):
            result = cli(command, success=False)
            self.assertIn(b"unpublished", result.stderr)
            self.assertFalse(result.stdout)
        with TemporaryDirectory() as temp:
            path = Path(temp) / "edition.zip"
            for args in [("plan",), ("inspect", path), ("pack", path)]:
                result = cli("offline", *args, success=False)
                self.assertIn(b"unpublished", result.stderr)
                self.assertFalse(path.exists())
                self.assertFalse(result.stdout)
            catalog = Path(temp) / "catalog.json"
            catalog.write_bytes(self.edition.files["catalog.json"])
            cli("knowledge", "check", catalog)
            path.write_bytes(b"not an edition")
            refusal = cli("accessibility.check_reader", "--archive", path, "--preview", success=False)
            self.assertIn(b"archive differs", refusal.stderr)
            self.assertEqual(path.read_bytes(), b"not an edition")
            data = cli("knowledge", "read", "--locale", "pt-BR", "--catalog", catalog, "--preview", target)
            self.assertEqual(decode(data.stdout), Reader(self.catalog, preview=True).read(target, "pt-BR"))

    def test_preflight_size_rights_and_real_gaps(self):
        plan = self.edition.plan()
        self.assertEqual(decode(cli("offline", "plan", "--preview").stdout), plan)
        self.assertEqual(plan["archiveBytes"], len(self.edition.archive()))
        self.assertEqual(plan["files"], {key: len(value) for key, value in self.edition.files.items()})
        self.assertEqual(plan["rights"], {"original": "pending", "citation": "citation-only"})
        self.assertEqual(plan["uiReview"], "pending")
        self.assertFalse(plan["distributionAuthorized"])
        self.assertEqual(plan["requiredLocales"], ["en", "pt-BR"])
        self.assertEqual(plan["testOnlyLocales"], ["ar", "es"])
        self.assertGreater(plan["citationLinks"], 0)
        source = "learning-object:seedling-stages"
        for lang, expected in (("en", 13), ("pt-BR", 99), ("ar", 113), ("es", 110)):
            data = plan["languages"][lang]
            self.assertEqual(data["fields"], 174)
            self.assertEqual(data["fallbacks"], expected)
            self.assertEqual(data["review"], {"draft": 174})
            self.assertEqual(len({(key, field) for key, field, _ in data["missing"]}), expected)
            self.assertEqual([source, "label", "pt-BR"] in data["missing"], lang in ("en", "ar"))
            self.assertEqual([source, "levels/compare/body", "pt-BR"] in data["missing"], lang != "pt-BR")
        self.assertEqual(self.edition.report, coverage.report(self.catalog))
        self.assertEqual(decode(self.edition.files["availability.json"]), self.edition.report)

    def test_deterministic_closed_set_full_attribution_and_alias_equivalence(self):
        raw = self.edition.archive()
        self.assertEqual(raw, build(bundle.load(), preview=True).archive())
        with ZipFile(BytesIO(raw)) as archive:
            names = {"guide.css", "reading.css", "catalog.json", "availability.json", "index.html", "guide.html"}
            for lang in ("pt-BR", "ar", "es"):
                names.update([f"catalog-{lang}.html", f"guide-{lang}.html"])
            self.assertEqual(archive.namelist(), sorted(names))
            self.assertEqual(archive.read("catalog.json"), bundle.export(self.catalog))
            saved = decode(archive.read("catalog.json"))
            before = Reader(self.catalog, preview=True)
            after = Reader(saved, preview=True)
            for lang in self.catalog["locales"]:
                for path, canonical in routes(self.catalog).items():
                    self.assertEqual(before.read(path, lang), after.read(canonical, lang))
            self.assertEqual(saved["translations"], self.catalog["translations"])
            self.assertEqual(saved["rights"], self.catalog["rights"])

    def test_verify_before_restoring_and_never_replace_previous_data(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "archive.zip"
            old = root / "old"
            new = root / "next"
            self.edition.save(archive)
            cli("offline", "verify", archive, "--preview")
            self.edition.restore(archive, old)
            (old / "notes.txt").write_text("keep", encoding="utf-8")
            snapshot = {item.name: item.read_bytes() for item in old.iterdir()}
            with self.assertRaises(FileExistsError):
                self.edition.restore(archive, old)
            with self.assertRaises(FileExistsError):
                self.edition.save(archive)
            raw = archive.read_bytes()
            for damaged in (raw[:-1], raw + b"incomplete", raw[:500] + bytes([raw[500] ^ 1]) + raw[501:]):
                archive.write_bytes(damaged)
                with self.assertRaisesRegex(Invalid, "differs"):
                    self.edition.restore(archive, new)
                self.assertFalse(new.exists())
            archive.write_bytes(raw)
            with ZipFile(archive, "a") as extra:
                extra.writestr("extra.txt", "not included")
            result = cli("offline", "restore", archive, new, "--preview", success=False)
            self.assertIn(b"differs", result.stderr)
            self.assertFalse(new.exists())
            self.assertEqual({item.name: item.read_bytes() for item in old.iterdir()}, snapshot)

    def test_update_keeps_routes_and_rejects_unavailable_revisions(self):
        revised = deepcopy(self.catalog)
        revised["translations"][0]["editorial"]["revision"] += 1
        updated = build(revised, preview=True, previous=self.catalog)
        self.assertNotEqual(self.edition.archive(), updated.archive())
        with self.assertRaisesRegex(Invalid, "backwards"):
            build(self.catalog, previous=revised, preview=True)
        removed = deepcopy(self.catalog)
        removed["records"][0]["aliases"].pop()
        with self.assertRaisesRegex(Invalid, "alias"):
            build(removed, previous=self.catalog, preview=True)
        renamed = deepcopy(self.catalog)
        renamed["defaultLocale"] = "pt-BR"
        renamed["editorial"]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "filename migration"):
            build(renamed, previous=self.catalog, preview=True)
        stale = deepcopy(self.catalog)
        stale["translations"][0]["sourceRevision"] -= 1
        self.assertGreater(coverage.report(stale)["languages"]["es"]["fallbacks"], 110)
        with self.assertRaisesRegex(Invalid, "stale"):
            build(stale, preview=True)
        for group in ("translations", "records"):
            withdrawn = deepcopy(self.catalog)
            withdrawn[group][0]["editorial"]["state"] = "withdrawn"
            with self.assertRaisesRegex(Invalid, "withdrawn"):
                build(withdrawn, preview=True)

    def test_link_failure_examples(self):
        for name, old, new in (
            ("guide.html", b"#connections", b"#absent"),
            ("index.html", b'reading.css', b'https://outside.invalid/style.css'),
            ("index.html", b'<header>', b'<header><img src="outside.png">'),
            ("index.html", b'<header>', b'<header><meta http-equiv="refresh" content="0">'),
            ("reading.css", b".offline {", b".offline { background: url(elsewhere.png);"),
            ("guide.html", b'<header>', b'<header id="guide">'),
            ("index.html", b'hreflang="ar"', b'hreflang="es"'),
            ("guide.html", b'guide-ar.html#concept:cotyledon', b'guide-ar.html#concept:true-leaf'),
        ):
            with self.subTest(change=new):
                self.assertIn(old, self.edition.files[name])
                broken = dict(self.edition.files)
                broken[name] = broken[name].replace(old, new, 1)
                with self.assertRaises(Invalid):
                    links.check(broken, self.catalog)
        citations = [r["url"].encode() for r in self.catalog["records"] if "url" in r]
        changed = dict(self.edition.files)
        changed["index.html"] = changed["index.html"].replace(citations[0], citations[1], 1)
        with self.assertRaisesRegex(Invalid, "source citation"):
            links.check(changed, self.catalog)
        # The same multiset of valid links can still send both readers to the wrong term.
        a = b'catalog-pt-BR.html#question:first-leaves/compare/next-leaf'
        b = b'catalog-pt-BR.html#question:first-leaves/compare/seed-leaf'
        swapped = dict(self.edition.files)
        swapped["index.html"] = swapped["index.html"].replace(a, b"SWAP").replace(b, a).replace(b"SWAP", b)
        with self.assertRaisesRegex(Invalid, "changes the current passage"):
            links.check(swapped, self.catalog)

    def test_only_the_specific_count_table_gets_a_graphic(self):
        page = Reader(self.catalog, preview=True).read("learning-object:two-checks")
        self.assertEqual(_bars(page), [(2, 2), (0, 1)])
        page["label"]["sourceRevision"] += 1
        self.assertFalse(_bars(page))
        page["label"]["sourceRevision"] -= 1
        page["details"]["representation"]["rows"][0][1] = "n/a"
        self.assertFalse(_bars(page))
        page["id"] = "learning-object:other"
        self.assertFalse(_bars(page))
