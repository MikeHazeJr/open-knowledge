"""Local M7 intake and the reader's in-memory pilot inspection. No network."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from authoring import editing, library, string_links
from authoring.common import Refusal, fingerprint, today
from authoring.tests.support import cli
from knowledge import bundle
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader
from offline.package import build as offline_build
from reader.__main__ import build as guest_build, document
from reader.tests.browser import LocalMirror, expect

UFMG = "source:ufmg-corda-2024"
OPENSTAX = "source:openstax-physics-13-3"


class StringLinks(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        root = TemporaryDirectory()
        cls.addClassCleanup(root.cleanup)
        cls.folder = Path(root.name)
        cls.journal = string_links.prepare(cls.folder / "intake")
        cls.draft = cls.journal.current.catalog
        cls.before = cls.journal.versions[1]["catalog"]
        cls.report = string_links.receipt(cls.journal)

    def test_optional_sources_preserve_pilot_and_unsw_evidence(self):
        self.assertEqual(self.before, bundle.load(string_links.PILOT))
        self.assertEqual(fingerprint(self.before), string_links.PILOT_DIGEST)
        self.assertEqual(self.draft["links"], self.before["links"])
        self.assertEqual(self.draft["records"][:-2], self.before["records"])
        self.assertEqual(self.draft["rights"][:-3], self.before["rights"])
        self.assertEqual(self.report["existingEvidence"], {
            "source": "source:strings", "revision": 1,
            "claims": {"claim:string-motion": "supports", "claim:ideal-harmonics": "supports",
                       "claim:spectral-shape": "qualifies", "claim:tuning": "supports"},
        })
        self.assertEqual(self.report["languageStatus"], {tag: {"unreviewed": 165} for tag in ("en", "pt-BR")})
        self.assertEqual(self.draft["editorial"]["revision"], 6)
        ledger = editing.owners(self.draft)["catalog@pt-BR"]
        self.assertEqual((ledger["sourceRevision"], ledger["editorial"]["revision"]), (6, 4))
        self.assertFalse(any(row["stale"] for row in self.journal.current.queue))
        self.assertEqual(set(self.journal.summary()["impact"]["changed"]),
                         {"catalog", "catalog@pt-BR", UFMG, UFMG + "@en", OPENSTAX, OPENSTAX + "@pt-BR"})

    def test_library_replays_the_two_exact_bindings(self):
        rows = cli("library", "--store", self.journal.path)
        self.assertEqual(rows[:-2], library.shelf(self.before))
        self.assertEqual(len(rows), 47)
        self.assertEqual(len(self.journal.current.unbound), 45)
        for row, key, locale, locator in zip(rows[-2:], (UFMG, OPENSTAX), ("pt-BR", "en"),
                                             ("figura 1", "13.15–13.16"), strict=True):
            item = row["resource"]
            self.assertEqual((row["source"], row["revision"], row["use"]), (key, 1, "link-only"))
            self.assertEqual(row["evidence"], [])
            self.assertEqual((item["locale"], row["sourceLocale"]), (locale, locale))
            self.assertEqual(item["title"], row["title"][locale])
            self.assertIn(locator, item["rights"]["locator"])
            self.assertEqual(item["metadata"]["license"], "citation-only")
            self.assertEqual(item["rights"]["license"], "unknown")
            self.assertEqual(library.permissions(item),
                             {"link-only": "citation review", "reuse": "hold", "redistribute": "hold", "remix": "hold"})
            self.assertEqual(self.journal.current.tasks["item", key][0], "rights")
            self.assertEqual(self.journal.current.tasks["link", key][0], "editor")
        self.assertTrue(rows[-2]["url"].endswith("atualizado_2024.pdf#page=1"))
        self.assertIn("/books/physics/pages/13-3-", rows[-1]["url"])
        self.assertTrue(rows[-1]["resource"]["rights"]["evidence"].endswith("/physics/pages/preface"))

    def test_citations_cannot_supply_permissions_or_attachments(self):
        current = self.journal.current
        self.assertFalse(current.decisions)
        self.assertFalse(self.report["distributionAuthorized"])
        with self.assertRaisesRegex(Refusal, "No current distribution decision"):
            current.verify_authorization(today())
        for binding in current.bindings:
            for bad in (dict(binding, revision=2), dict(binding, asset={}), dict(binding, scope="copy")):
                with self.assertRaises(Refusal):
                    library.check_bindings(self.draft, [bad], today())
            copy = dict(binding, use="redistribute", scope="proposed offline copy")
            self.assertTrue(library.check_bindings(self.draft, [copy], today()))
        duplicate = deepcopy(self.draft)
        source = deepcopy(editing.owners(duplicate)[UFMG])
        source.update(id="source:other-page", url=source["url"].replace("#page=1", "#page=2"))
        duplicate["records"].append(source)
        self.assertTrue(any(f["kind"] == "same-source" and UFMG in f["records"]
                            for f in editing.duplicates(duplicate)))

    def test_unpublished_selection_fails_guest_and_offline_builds(self):
        path, guest = self.folder / "draft.json", self.folder / "guest"
        path.write_bytes(bundle.export(self.draft))
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(self.draft)
        with self.assertRaisesRegex(Invalid, "unpublished"):
            guest_build(guest, path)
        self.assertFalse(guest.exists())
        with self.assertRaisesRegex(Invalid, "unpublished"):
            offline_build(self.draft)

    def test_library_return_to_the_exact_term(self):
        # Follow reader.tests.check_pilot. Only the isolated test document uses
        # an example envelope. No flags, rights or decisions in the journal change.
        self.assertEqual(self.draft["mode"], "draft")
        example = bundle.export(dict(self.draft, mode="example"))
        self.assertEqual(dict(decode(example), mode="draft"), self.draft)
        files = {"index.html": document(example).encode()}
        start = string_links.POSITION
        for lang in ("en", "pt-BR"):
            for row in self.report["optional"]:
                with self.subTest(lang=lang, source=row["source"]):
                    page = self.open(start, locale=lang, mobile=lang == "pt-BR", files=files,
                                     storage="refused", reduced=True, offline=False)
                    # Confirm the browser's offline event before checking the warning.
                    # The mirror blocks all nonlocal requests even during initial load.
                    self.set_offline(page, True)
                    self.focused(page, start)
                    page.keyboard.press("Space")
                    page.keyboard.press("Tab")
                    self.focused(page, "dive-" + start)
                    page.keyboard.press("Enter")
                    self.focused(page, "concept:harmonic-series/deeper")
                    page.locator("#nav-references").press("Enter")
                    query = row["title"][lang]
                    search = page.locator("#search")
                    search.fill(query)
                    result = "result-" + row["source"]
                    page.locator(f'[id="{result}"]').press("Enter")
                    self.focused(page, row["source"])
                    expect(page.locator(".source-info .external")).to_have_attribute("href", row["url"])
                    expect(page.locator(".source-info .offline")).not_to_be_empty()
                    expect(page.locator(".source-info .offline")).to_be_visible()
                    expect(page.locator(".notice")).to_be_visible()
                    expect(page.locator("[data-fallback]")).to_have_count(0)
                    page.go_back()
                    self.focused(page, result)
                    expect(search).to_have_value(query)
                    page.go_back()
                    expect(page.locator("#return-term")).to_have_attribute("data-route", start)
                    page.locator("#return-term").press("Enter")
                    self.focused(page, start)
                    self.assertTrue(page.url.endswith("?lang=" + lang + "#" + start))
                    self.assertEqual(page.evaluate("storageAccess"), [])
                    self.assertEqual(len(self.requests), 1)
                    page.context.close()
