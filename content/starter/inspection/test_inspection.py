"""Test the fixed CLI output in offline Chromium with no learner profile."""

import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from accessibility.browser import enlarge
from knowledge.formats import ROOT, decode
from knowledge.reader import Reader
from reader.tests.browser import DOCUMENT, LocalMirror, expect
from tests.test_reader import targets

CLI = "content.starter.inspection"
LANGS = ("en", "pt-BR")
EXPECTED = "fe16b77b1dabfb772eeba9b345155549d824817e47e96506d71049cc265232b2"


def command(*args, success=True):
    result = subprocess.run([sys.executable, "-B", "-m", *args], cwd=ROOT, capture_output=True)
    if success != (result.returncode == 0):
        raise AssertionError(f"unexpected exit from {args[0]} ({result.returncode})")
    return result.stdout if success else result.stderr


def contents(directory):
    return {p.relative_to(directory).as_posix(): p.read_bytes() for p in directory.rglob("*") if p.is_file()}


class Inspection(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.root = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.output = cls.root / "local"
        cls.log = command(CLI, "--private", cls.output)
        cls.files = contents(cls.output)
        cls.source = cls.output / "text/catalog.json"
        cls.draft = decode(cls.source.read_bytes())
        cls.concepts = {r["id"]: r for r in cls.draft["records"] if r["id"].startswith("concept:")}
        cls.sources = {r["id"]: r for r in cls.draft["records"] if r["id"].startswith("source:")}

    def test_only_the_exact_unpublished_selection(self):
        self.assertIn(b"no distribution", self.log)
        self.assertEqual(set(self.files), {"index.html", "inspection.json", "text/catalog.json",
                                           "text/index.html", "text/catalog-pt-BR.html"})
        self.assertEqual(sha256(self.source.read_bytes()).hexdigest(), EXPECTED)
        self.assertEqual(self.draft["mode"], "draft")
        self.assertEqual((len(self.concepts), len(self.sources)), (122, 129))
        report = decode(self.files["inspection.json"])
        self.assertTrue(report["fieldsComplete"])
        self.assertFalse(report["nativeReviewsComplete"])
        self.assertFalse(report["distributionAuthorized"])
        self.assertEqual(len(report["pendingRights"]), 9)
        for item in [self.output, *self.output.rglob("*")]:
            self.assertEqual(item.stat().st_mode & 0o077, 0)
        other = self.root / "second"
        command(CLI, "--private", other)
        self.assertTrue(self.files == contents(other), "private inspection changed on rebuild")
        self.assertIn(b"new private directory", command(CLI, "--private", self.output, success=False))
        self.assertTrue(self.files == contents(self.output))
        bad = self.root / "alternate"
        command(CLI, "--private", bad, "--catalog", self.source, success=False)
        self.assertFalse(bad.exists())

    def test_distribution_stays_closed(self):
        guest, archive = self.root / "guest", self.root / "edition.zip"
        for args, reason in (
            (("knowledge", "read", "concept:mpt-unit"), b"unpublished catalog"),
            (("reader", guest), b"validated published catalog"),
            (("offline", "pack", archive), b"unpublished catalog"),
        ):
            self.assertIn(reason, command(*args, "--catalog", self.source, success=False))
        self.assertFalse(guest.exists())
        self.assertFalse(archive.exists())

    def test_outlines_have_no_catalog_ids_or_publication_path(self):
        plan = decode(Path(__file__).with_name("quantum-materials.outlines.json").read_bytes())
        inventory = decode((ROOT / "content/inventory.json").read_bytes())
        clusters = {r["id"]: r["proposal"] for r in inventory["clusters"]}
        self.assertGreaterEqual(inventory["revision"], plan["baseInventoryRevision"])
        # Also check the more specific planning links without importing the new inventory.
        pin = plan["planningInventory"]
        self.assertRegex(pin["commit"], "^[0-9a-f]{40}$")
        later = decode(subprocess.check_output([
            "git", "--no-replace-objects", "--no-lazy-fetch", "cat-file", "blob",
            pin["commit"] + ":content/inventory.json",
        ], cwd=ROOT))
        self.assertEqual(later["revision"], pin["revision"])
        planning = {r["id"]: r["proposal"] for r in later["clusters"]}
        self.assertEqual((plan["status"], plan["catalogInput"], plan["rights"]),
                         ("planning-only", False, "pending"))
        urls = {ref["url"] for ref in plan["references"] if ref["use"] == "citation-only"}
        self.assertEqual(len(urls), 2)
        for url in urls:
            self.assertFalse(any(url.lower().encode() in data.lower() for data in self.files.values()))
        for item in plan["outlines"]:
            self.assertTrue({"id", "claims", "editorial"}.isdisjoint(item))
            self.assertEqual(clusters[item["cluster"]], item["proposal"])
            self.assertEqual(planning[item["cluster"]], item["proposal"])
            related = item["planningLink"]
            self.assertEqual(planning[related["cluster"]], related["proposal"])
            self.assertIn(item["reference"], urls)
            for link in item["connections"]:
                self.assertEqual(self.concepts[link["target"]]["editorial"]["revision"], link["revision"])
            for field in [item["question"], item["firstLook"], item["detour"], related["why"],
                          *(link["why"] for link in item["connections"])]:
                self.assertEqual(set(field), set(LANGS))
                self.assertTrue(all(value.strip() for value in field.values()))

    def test_every_address_and_text_edition(self):
        reader = Reader(self.draft, preview=True)
        for lang, file in zip(LANGS, ("text/index.html", "text/catalog-pt-BR.html")):
            text = self.files[file].decode()
            for name, canonical in targets(self.draft):
                page = reader.read(name, lang)
                self.assertEqual(page["target"], canonical)
                self.assertEqual(page["label"]["lang"], lang)
                self.assertFalse(page["label"]["fallback"])
                self.assertIn(f'id="{name}"', text)
                for level in page["levels"]:
                    self.assertEqual(level["lang"], lang)
                    self.assertFalse(level["fallback"])

    def test_desk_in_both_languages_exports_the_same_draft(self):
        journal, copy = self.root / "journal", self.root / "copy.json"
        status = decode(command("authoring", "start", journal, self.source))
        self.assertEqual((status["state"], status["decided"]), ("draft", 0))
        self.assertEqual(len(status["sourcesAwaitingEvidence"]), 129)
        for lang in LANGS:
            desk = self.root / f"desk-{lang}.html"
            command("authoring", "desk", journal, desk, "--locale", lang)
            p = self.open(files={"index.html": desk.read_bytes()}, storage="refused")
            p.locator("aside select").select_option("concept")
            expect(p.locator("#results li")).to_have_count(122)
            p.locator("aside input[type=search]").fill("concept:mpt-unit")
            p.locator("#results button").press("Enter")
            expect(p.locator("#detail h1")).to_have_text(self.concepts["concept:mpt-unit"]["label"][lang])
            self.assertEqual(p.evaluate("storageAccess"), [])
            p.context.close()
        command("authoring", "export", journal, copy)
        self.assertTrue(self.source.read_bytes() == copy.read_bytes())

    def test_all_concepts_with_keyboard_and_evidence(self):
        for lang in LANGS:
            p = self.open(locale=lang, storage="refused", reduced=True, mobile=lang == "pt-BR")
            self.assertTrue(p.locator("#catalog").evaluate("n => JSON.parse(n.textContent)") == self.draft)
            toggle = p.locator("#all-topics")
            toggle.press("Enter")
            links = p.locator("[data-topic]").evaluate_all("""links => links.map(a => [
              a.dataset.topic, a.closest('section').dataset.group, a.querySelector('bdi').textContent,
              a.getAttribute('href')])""")
            self.assertCountEqual(links, [[key, row["domains"][0], row["label"][lang], f"?lang={lang}#{key}"]
                                          for key, row in self.concepts.items()])
            p.keyboard.press("Escape")
            expect(toggle).to_be_focused()
            for key, row in self.concepts.items():
                with self.subTest(lang=lang, target=key):
                    toggle.press("Enter")
                    p.locator(f'[data-topic="{key}"]').press("Enter")
                    self.focused(p, key)
                    self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + key)
                    self.assertEqual(p.locator("[data-fallback]").count(), 0)
                    label, summary = p.locator(".article h1 bdi, .answer > p bdi").evaluate_all(
                        "nodes => nodes.map(n => [n.lang, n.firstChild.nodeValue])")
                    self.assertEqual(label, [lang, row["label"][lang]])
                    self.assertEqual(summary, [lang, row["summary"][lang]])
                    actual = p.locator(".claims .reference > a").evaluate_all(
                        "links => links.map(a => [a.id, a.dataset.route])")
                    expected = [[f'citation-{e["from"]}-{e["to"]}', e["to"]] for e in self.draft["links"]
                                if e["type"] == "evidence" and e["from"] in row["claims"]]
                    self.assertTrue(expected)
                    self.assertCountEqual(actual, expected)
            self.assertEqual((p.evaluate("storageAccess"), len(self.requests)), ([], 1))
            p.context.close()

    def test_title_search_and_reference_destinations(self):
        for lang in LANGS:
            p = self.open("~search", locale=lang, storage="refused", reduced=True)
            p.locator("#filter-kind").select_option("concept")
            for key, row in self.concepts.items():
                p.locator("#search").fill(row["label"][lang])
                self.assertEqual(p.locator(f'[id="result-{key}"]').get_attribute("data-route"), key)
            p.locator("#nav-references").press("Enter")
            for key, row in self.sources.items():
                p.locator("#search").fill("#" + key)
                p.locator(f'[id="result-{key}"]').press("Enter")
                self.focused(p, key)
                self.assertEqual(p.locator(".source-info .external").get_attribute("href"), row["url"])
                self.assertEqual(p.locator("[data-fallback]").count(), 0)
                p.locator("#back").press("Enter")
                expect(p.locator("#search")).to_have_value("#" + key)
            self.assertEqual((p.evaluate("storageAccess"), len(self.requests)), ([], 1))
            p.context.close()

    def test_subject_filter_and_text_enlargement(self):
        for lang in LANGS:
            p = self.open(locale=lang, storage="refused", reduced=True, mobile=True, width=320)
            p.locator("#all-topics").press("Enter")
            for domain in self.draft["taxonomy"]["domains"]:
                key = domain["id"]
                p.locator("#topic-subject").select_option(key)
                links = p.locator("[data-topic]:visible").evaluate_all("links => links.map(a => a.dataset.topic)")
                self.assertCountEqual(links, [k for k, r in self.concepts.items() if r["domains"][0] == key])
                self.assertTrue(p.locator("#topic-index").evaluate("n => n.scrollWidth <= n.clientWidth"))
            enlarge(p)
            p.locator("#topic-subject").focus()
            p.keyboard.press("Tab")
            item = p.locator("[data-topic]:focus")
            expect(item).to_be_in_viewport(ratio=1)
            self.assertTrue(p.locator("#topic-index").evaluate("n => n.scrollWidth <= n.clientWidth"))
            p.keyboard.press("Escape")
            expect(p.locator("#all-topics")).to_be_focused()
            p.context.close()

    def test_switch_during_a_detour(self):
        for lang, other in zip(LANGS, reversed(LANGS)):
            for term, destination in (
                ("question:higher-note/change/model", "concept:harmonic-series/deeper"),
                ("concept:mpt-unit/idea/parts", "concept:mpt-ratio/idea"),
                ("concept:lph-cell/idea/rim", "concept:lph-membrane/idea"),
                ("concept:tam-quantization/idea/decision", "concept:tam-threshold/idea"),
                ("learning-object:pcs-headline/check/frame", "concept:pcs-frame/look"),
            ):
                p = self.open(term, locale=lang, storage="refused", reduced=True, mobile=True)
                self.focused(p, term)
                p.keyboard.press("Space")
                p.locator(f'[id="dive-{term}"]').press("Enter")
                self.focused(p, destination)
                p.locator("#language").select_option(other)
                self.focused(p, destination)
                p.locator("#return-term").press("Enter")
                self.focused(p, term)
                self.assertEqual(p.url, DOCUMENT + "?lang=" + other + "#" + term)
                self.assertEqual(p.locator("[data-fallback]").count(), 0)
                self.assertEqual((p.evaluate("storageAccess"), len(self.requests)), ([], 1))
                p.locator("#plain-edition").press("Enter")
                self.focused(p, term)
                expect(p.locator("html")).to_have_attribute("lang", other)
                p.context.close()

    def test_index_keeps_the_current_inline_return_address(self):
        passage = "learning-object:pcs-headline/check"
        term = passage + "/frame"
        for lang in LANGS:
            p = self.open(passage, locale=lang, storage="refused", reduced=True)
            p.locator(f'[id="{term}"]').press("Space")
            p.locator("#all-topics").press("Enter")
            p.locator('[data-topic="concept:plant-root"]').press("Enter")
            self.focused(p, "concept:plant-root")
            p.locator("#back").press("Enter")
            self.focused(p, term)
            self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + term)
            self.assertEqual((p.evaluate("storageAccess"), len(self.requests)), ([], 1))
            p.context.close()
