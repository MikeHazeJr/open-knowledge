"""Drive the actual file-only editor and review forms with offline Chromium."""

import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from knowledge import bundle

from authoring.common import read_json
from authoring.editing import omit, owners
from authoring.journal import Journal
from authoring.tests.support import bilingual, card_binding, cli, start, submit, task_catalog
from authoring.tests.test_components import attach, sample

DOCUMENT = "https://editor.test/"


class OfflineDeskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(headless=True, timeout=120000,
                                         executable_path=os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None)
        cls.addClassCleanup(cls.browser.close)
        cls.files = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.files.cleanup)
        cls.example = Path(cls.files.name) / "example"
        cli("start", cls.example, bundle.EXAMPLE)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.store = self.folder / "journal"

    def open_desk(self, store, *args, width=1280, block_storage=False):
        html = self.folder / "editor.html"
        cli("desk", store, html, *args)
        data = html.read_bytes()
        self.assertNotIn(b"Fictitious test role", data)
        self.assertNotIn(b"Private data sentinel", data)
        context = self.browser.new_context(offline=True, viewport={"width": width, "height": 800},
                                           reduced_motion="reduce", accept_downloads=True)
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(60000)
        problems, requests = [], []
        page.on("pageerror", lambda exc: problems.append(str(exc)))
        page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)

        def respond(route):
            requests.append(route.request.url)
            if route.request.url == DOCUMENT:
                route.fulfill(body=data, content_type="text/html; charset=utf-8")
            else:
                route.abort()

        if block_storage:
            page.add_init_script("""
                window.storesRead = []
                for (const key of ['localStorage', 'sessionStorage', 'indexedDB']) {
                  Object.defineProperty(window, key, {
                    get() {
                      window.storesRead.push(key)
                      throw new DOMException('Storage disabled', 'SecurityError')
                    }
                  })
                }
            """)
            self.addCleanup(lambda: self.assertEqual(page.evaluate("window.storesRead"), []))
            self.addCleanup(lambda: self.assertEqual(context.cookies(), []))
        else:
            self.addCleanup(lambda: self.assertEqual(context.storage_state(), {"cookies": [], "origins": []}))
        page.route("**/*", respond)
        page.goto(DOCUMENT)
        self.addCleanup(self.assertEqual, requests, [DOCUMENT])
        self.addCleanup(self.assertEqual, problems, [])
        return page

    def download(self, page, button):
        with page.expect_download() as event:
            button.press("Enter")
        target = self.folder / event.value.suggested_filename
        event.value.save_as(target)
        return target

    def save_edit(self, page):
        page.get_by_role("button", name="Save changes").press("Enter")
        dialog = page.get_by_role("dialog")
        dialog.get_by_label("What changed").fill("Fictitious change")
        return self.download(page, dialog.get_by_role("button", name="Download JSON"))

    def assert_fits(self, page):
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))

    def test_keyboard_search_mixed_scripts_and_return_twice(self):
        page = self.open_desk(self.example, "--locale", "pt-BR", width=320)
        self.assert_fits(page)
        page.keyboard.press("Tab")
        expect(page.get_by_role("link", name="Ir à área de trabalho")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator("main")).to_be_focused()
        search = page.get_by_role("searchbox")
        search.fill("germinacao")
        expect(page.locator("#results")).to_contain_text("learning-object:seedling-stages")
        search.fill("raiz")
        for meaning in ("plant-root", "polynomial-root"):
            expect(page.locator("#results")).to_contain_text("concept:" + meaning)
        search.fill("question:first-leaves")
        page.locator("#results button").first.press("Enter")
        page.get_by_label("Texto exibido").select_option("ar")
        expect(page.locator("h1")).to_have_attribute("dir", "rtl")
        expect(page.get_by_label("Resumo", exact=True)).to_have_attribute("lang", "ar")
        self.assert_fits(page)
        claim = page.get_by_role("button", name="Ver afirmação").first
        claim.focus()
        start_y = page.evaluate("window.scrollY")
        page.keyboard.press("Enter")
        expect(page.locator("h1")).to_be_focused()
        source = page.get_by_role("button", name="Ver fonte").first
        source.focus()
        page.keyboard.press("Enter")
        expect(page.get_by_label("URL", exact=True)).to_be_visible()
        back = page.get_by_role("button", name="← Voltar")
        back.press("Enter")
        expect(source).to_be_focused()
        back.press("Enter")
        expect(claim).to_be_focused()
        self.assertEqual(page.evaluate("window.scrollY"), start_y)
        expect(search).to_have_value("question:first-leaves")
        expect(page.get_by_label("Texto exibido")).to_have_value("ar")
        for tab in ("Fila de revisão", "Referências"):
            page.get_by_role("button", name=tab, exact=True).press("Enter")
            expect(page.locator("h1")).to_be_focused()
            if tab == "Fila de revisão":
                expect(page.get_by_text("Um exemplo não pode ser aprovado.", exact=True)).to_be_visible()
                expect(page.get_by_text("original · permissão pendente", exact=True)).to_be_visible()
            self.assert_fits(page)

    def test_preferred_language_survives_an_explicitly_labeled_gap_in_the_private_desk(self):
        start(self.store, omit(bilingual(), ["source:card@pt-BR"]))
        page = self.open_desk(self.store, "--locale", "pt-BR", width=320, block_storage=True)
        title = page.locator("h1")
        notice = page.locator("#draft-language-warning")
        chosen = page.get_by_label("Texto exibido")
        expect(notice).to_have_text("Sem rascunho em pt-BR. Exibindo o original em en.")
        expect(title).to_have_attribute("aria-describedby", "draft-language-warning")
        expect(title).to_have_attribute("lang", "en")
        page.locator("#results button").filter(has_text="Marca fictícia").press("Enter")
        expect(title).to_have_text("Marca fictícia")
        expect(notice).to_have_count(0)
        inspect_claim = page.get_by_role("button", name="Ver afirmação").first
        inspect_claim.press("Enter")
        expect(chosen).to_have_value("pt-BR")
        expect(title).to_have_text("Uma marca")
        page.get_by_role("button", name="Ver fonte").first.press("Enter")
        expect(chosen).to_have_value("en")
        expect(notice).to_be_visible()
        inspect_claim.press("Enter")
        expect(chosen).to_have_value("pt-BR")
        expect(notice).to_have_count(0)
        self.assert_fits(page)

    def test_edit_import_and_literal_text(self):
        draft = task_catalog()
        hostile = '</script><strong>Literal</strong> & "text"'
        draft["records"][0]["summary"]["en"] = hostile
        start(self.store, draft)
        page = self.open_desk(self.store)
        expect(page.locator("strong")).to_have_count(0)
        summary = page.get_by_label("Summary", exact=True)
        expect(summary).to_have_value(hostile)
        summary.fill("Corrected fictional card")
        page.get_by_role("button", name="References", exact=True).press("Enter")
        page.get_by_role("button", name="Citation evidence").first.press("Enter")
        dialog = page.get_by_role("dialog")
        for name, value in (("Source revision", "2"), ("Exact edition or file version", "Test revision"),
                            ("Identifier", "Test card 1"), ("Language of the work · tag", "en"),
                            ("Credit and notices", "Fictitious test material"),
                            ("Rights check date", "2025-01-01"), ("Location of rights notice", "Test notice"),
                            ("Exceptions and limitations", "Unknown test rights")):
            dialog.get_by_label(name, exact=True).fill(value)
        dialog.get_by_role("button", name="Keep link only").press("Enter")
        path = self.save_edit(page)
        self.assertEqual(set(read_json(path)), {"snapshot", "reason", "catalog", "references", "components"})
        binding = read_json(path)["references"][0]
        self.assertEqual((binding["use"], binding["revision"]), ("link-only", 2))
        self.assertEqual(binding["resource"]["rights"]["license"], "unknown")
        result = cli("edit", self.store, path, "--by", "author")
        self.assertEqual(result["impact"]["changed"], ["source:card"])
        self.assertIn("claim:marker", result["impact"]["reviewImpact"])
        self.assertEqual(Journal.open(self.store).current.catalog["records"][0]["summary"]["en"],
                         "Corrected fictional card")

    def test_create_new_original_and_association(self):
        start(self.store)
        page = self.open_desk(self.store)
        page.get_by_role("button", name="New record").press("Enter")
        dialog = page.get_by_role("dialog")
        dialog.get_by_label("Original language").select_option("pt-BR")
        for name, value in (("Permanent slug", "linha"), ("Title", "Linha"),
                            ("Summary", "Exemplo fictício."), ("Public author alias", "Test-only author"),
                            ("Level ID", "observar"), ("Level title", "Veja a linha"), ("Passage", "Uma linha.")):
            dialog.get_by_label(name, exact=True).fill(value)
        dialog.get_by_role("button", name="Add to draft").press("Enter")
        expect(page.locator("h1")).to_have_text("Linha")
        page.get_by_role("button", name="Add association").press("Enter")
        dialog.get_by_label("Explain this link").fill("Compare two fictional examples.")
        dialog.get_by_role("button", name="Add link").press("Enter")
        saved = self.save_edit(page)
        cli("edit", self.store, saved, "--by", "author")
        material = Journal.open(self.store).current.catalog
        row = owners(material)["concept:linha"]
        self.assertEqual(row["sourceLocale"], "pt-BR")
        self.assertEqual(row["levels"][0]["body"], {"pt-BR": ["Uma linha."]})
        edge = material["links"][-1]
        self.assertEqual((edge["type"], edge["to"]), ("association", "concept:marker"))

    def test_intake_adds_one_link_only_source_and_no_extra_rights(self):
        start(self.store)
        page = self.open_desk(self.store, "--examples", width=320, block_storage=True)
        page.get_by_role("button", name="References", exact=True).press("Enter")
        page.get_by_role("button", name="Draft a citation").first.press("Enter")
        dialog = page.get_by_role("dialog")
        self.assert_fits(page)
        expect(dialog.get_by_label("Title", exact=True)).not_to_be_editable()
        dialog.get_by_label("Permanent slug").fill("sample-citation")
        dialog.get_by_label("Summary").fill("Fictional citation exercise.")
        dialog.get_by_label("Public author alias").fill("Test-only author")
        dialog.get_by_label("Date checked").fill("2026-12-28")
        dialog.get_by_role("button", name="Add to draft").press("Enter")
        path = self.save_edit(page)
        cli("edit", self.store, path, "--by", "author")
        result = cli("library", "--store", self.store)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[1]["source"], "source:sample-citation")
        self.assertEqual(result[1]["use"], "link-only")
        self.assertEqual(result[1]["evidence"], [])
        self.assertEqual(result[1]["resource"]["rights"]["license"], "CC-BY-NC-SA-4.0")
        self.assertEqual(Journal.open(self.store).current.catalog["rights"], task_catalog()["rights"])

    def test_complete_native_passage_and_package_labels_without_changing_anchors(self):
        draft = bilingual()
        level = owners(draft)["concept:marker"]["levels"][0]
        del level["label"]["pt-BR"]
        del level["body"]["pt-BR"]
        level["body"]["en"] = ["Look at ", {"text": "the mark", "anchor": "mark",
                                           "target": "concept:marker", "level": "spot"}]
        del draft["taxonomy"]["domains"][0]["label"]["pt-BR"]
        del draft["links"][0]["why"]["pt-BR"]
        journal = start(self.store, draft)
        self.assertFalse(journal.current.fields_complete)
        page = self.open_desk(self.store, width=320)
        page.locator("#results button").filter(has_text="concept:marker").press("Enter")
        page.get_by_label("Displayed text").select_option("pt-BR")
        page.get_by_label("Level title", exact=True).fill("Observar")
        page.get_by_role("button", name="Translate passage").press("Enter")
        dialog = page.get_by_role("dialog")
        dialog.get_by_label("Passage 1").fill("Observe ")
        dialog.get_by_label("mark · pt-BR").fill("a marca")
        dialog.get_by_role("button", name="Add passage").press("Enter")
        page.get_by_role("button", name="Inspect claim").first.press("Enter")
        expect(page.locator("h1")).to_have_text("Uma marca")
        page.get_by_role("button", name="Inspect source").first.press("Enter")
        expect(page.locator("h1")).to_have_text("Ficha")
        expect(page.get_by_label("Displayed text")).to_have_value("pt-BR")
        back = page.get_by_role("button", name="← Return")
        back.press("Enter")
        back.press("Enter")
        expect(page.get_by_label("Displayed text")).to_have_value("pt-BR")
        expect(page.get_by_label("Passage 1", exact=True)).to_have_value("Observe ")
        page.get_by_role("button", name="Catalog text").press("Enter")
        page.get_by_label("Catalog language").select_option("pt-BR")
        page.get_by_text("Domains", exact=True).press("Space")
        page.get_by_label("Name · test", exact=True).fill("Teste")
        page.get_by_text("Link explanations", exact=True).press("Space")
        page.get_by_label("Reason · claim:marker").fill("Uma ficha fictícia.")
        self.assert_fits(page)
        saved = self.save_edit(page)
        result = cli("edit", self.store, saved, "--by", "author")
        self.assertTrue(result["languageGate"]["fieldsComplete"])
        self.assertFalse(result["languageGate"]["nativeReviewsComplete"])
        self.assertEqual(result["impact"]["changed"], ["catalog@pt-BR", "concept:marker@pt-BR"])
        material = Journal.open(self.store).current.catalog
        body = owners(material)["concept:marker"]["levels"][0]["body"]
        self.assertEqual(body["pt-BR"][1], {**body["en"][1], "text": "a marca"})

    def test_review_is_read_only_and_exports_only_completed_checks(self):
        journal = start(self.store)
        submit(journal)
        page = self.open_desk(self.store, "--reviewer", "language")
        expect(page.get_by_role("button", name="Save changes")).to_have_count(0)
        page.get_by_role("button", name="Save completed checks").press("Enter")
        expect(page.get_by_role("alert")).to_be_visible()
        panel = page.locator("section").filter(has_text=re.compile("concept:marker@pt-BR"))
        panel.get_by_role("button", name="Inspect record").press("Enter")
        expect(page.get_by_label("Title", exact=True)).not_to_be_editable()
        page.get_by_role("button", name="← Return").press("Enter")
        expect(panel.get_by_role("button", name="Inspect record")).to_be_focused()
        boxes = panel.get_by_role("checkbox")
        self.assertEqual(boxes.count(), 8)
        for box in boxes.all():
            self.assertFalse(box.is_checked())
            box.press("Space")
        panel.get_by_label("Public-safe basis").fill("Fictional test review only")
        claim = page.get_by_role("heading", name="claim:marker", exact=True)
        page.locator("section").filter(has=claim).get_by_role("checkbox").first.press("Space")
        checks = self.download(page, page.get_by_role("button", name="Save completed checks"))
        self.assertEqual(len(read_json(checks)["checks"]), 1)
        expect(page.locator(".status")).to_contain_text("unsaved changes")
        result = cli("assess", self.store, checks, "--by", "language")
        self.assertEqual((result["state"], result["decided"]), ("in-review", 1))
        panel.get_by_role("button", name="Request changes").press("Enter")
        dialog = page.get_by_role("dialog")
        dialog.get_by_label("Specific issue").fill("Fictitious terminology issue")
        issue = self.download(page, dialog.get_by_role("button", name="Download request"))
        request = cli("request", self.store, issue, "--by", "language")
        self.assertEqual(request["state"], "changes-requested")

    def test_brazilian_review_shows_the_specific_component_and_outcome(self):
        draft = bilingual()
        draft["defaultLocale"] = "pt-BR"
        owners(draft)["concept:marker"]["levels"][0]["body"]["pt-BR"] = [
            "Uma ficha chamada ", {"text": "Marker", "lang": "en", "dir": "ltr"}]
        journal = start(self.store, draft, refs=[card_binding()])
        attach(journal, sample())
        submit(journal)
        page = self.open_desk(self.store, "--reviewer", "language", "--locale", "pt-BR",
                              width=320, block_storage=True)
        title = page.get_by_role("heading", name="concept:marker@pt-BR", exact=True)
        panel = page.locator("section").filter(has=title)
        panel.get_by_text("Versões vinculadas a verificar", exact=True).press("Space")
        expect(panel.locator("pre")).to_contain_text("feedback/retry")
        expect(panel.locator("pre")).to_contain_text("Tente novamente.")
        control = panel.get_by_role("checkbox", name=re.compile("Conferi cada controle"))
        self.assertFalse(control.is_checked())
        control.press("Space")
        self.assertTrue(control.is_checked())
        expect(panel.get_by_role("checkbox", name=re.compile("Conferi cada nome"))).not_to_be_checked()
        page.get_by_role("button", name="Fila de revisão", exact=True).press("Enter")
        expect(page.get_by_text("O Atlas exige inglês como idioma inicial")).to_be_visible()
        expect(page.get_by_text("Confira o trecho em outro idioma com a equipe do leitor")).to_be_visible()
        self.assert_fits(page)
