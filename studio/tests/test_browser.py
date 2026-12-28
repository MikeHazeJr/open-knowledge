"""Exercise the built entry point offline. Only project example bytes and fictional notes."""

import os
import re
import shutil
import unittest
from datetime import datetime, timezone

from playwright.sync_api import expect, sync_playwright

from knowledge import learner
from knowledge.bundle import load
from knowledge.formats import ROOT, has_text
from knowledge.reader import Reader

STUDIO = ROOT / "studio"
PREVIEW = STUDIO / "dist" / "preview"
ORIGIN = "https://studio.test"
HOME = ORIGIN + "/moved/preview/"
APP = HOME + "index.html"
KEY = "open-knowledge.studio.preview"
TERM = "question:which-root/context/algebra"
SEED = "learning-object:seedling-stages/compare/folha"
AT = "2026-12-28T01:30:00Z"


def button(parent, name):
    return parent.get_by_role("button", name=name, exact=True)


def dialog(page, name):
    return page.get_by_role("dialog", name=name, exact=True)


def press(parent, name):
    button(parent, name).press("Enter")


def confirm(page, label):
    press(dialog(page, label), label)


def choose(page, target):
    page.locator("#choose").press("Enter")
    box = page.get_by_role("dialog")
    search = box.get_by_role("searchbox")
    expect(search).to_be_focused()
    search.fill(target)
    box.locator(".jump").filter(has=page.locator(".target", has_text=re.compile("^" + target + "$"))).press("Enter")
    expect(page.locator("#current")).to_be_focused()
    expect(page.locator("#guest")).to_have_attribute("href", re.compile("#" + target + "$"))


def download(page, name):
    with page.expect_download() as event:
        press(page, name)
    return event.value.path().read_bytes()


def upload(page, label, name, data):
    page.get_by_label(label, exact=True).set_input_files({
        "name": name, "mimeType": "text/plain", "buffer": data,
    })


class StudioBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets = {
            HOME + path.relative_to(PREVIEW).as_posix(): path
            for path in PREVIEW.rglob("*") if path.is_file()
        }
        if APP not in cls.assets:
            raise RuntimeError("Build the offline studio with npm --prefix studio run build first.")
        cls.reader = Reader(load(), preview=True)
        cls.axe = (STUDIO / "node_modules/axe-core/axe.min.js").read_text()
        runtime = sync_playwright().start()
        cls.addClassCleanup(runtime.stop)
        executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
        cls.browser = runtime.chromium.launch(executable_path=executable, headless=True, timeout=120000)
        cls.addClassCleanup(cls.browser.close)

    def open(self, *, width=1280, init=None, scripts=True, storage=None, fixed=False, touch=False):
        origins = [] if storage is None else [{
            "origin": ORIGIN, "localStorage": [{"name": KEY, "value": storage}],
        }]
        context = self.browser.new_context(
            offline=True, java_script_enabled=scripts, timezone_id="America/Sao_Paulo",
            viewport={"width": width, "height": 780}, storage_state={"cookies": [], "origins": origins},
            service_workers="block", has_touch=touch, is_mobile=touch,
        )
        self.addCleanup(context.close)
        context.set_default_timeout(15000)
        errors = []

        def respond(route):
            url = route.request.url
            # M1 deep links carry a documented, non-private numeric view hint.
            asset = self.assets.get(re.sub(r"\?view=[1-9][0-9]*$", "", url))
            if asset and route.request.method == "GET" and not route.request.post_data:
                route.fulfill(path=asset)
            else:
                errors.append("Unexpected request")
                route.abort()

        def observe(tab):
            tab.on("pageerror", lambda _: errors.append("Page error"))
            tab.on("console", lambda _: errors.append("Unexpected console message"))

        context.route("**/*", respond)
        context.on("page", observe)
        if init:
            context.add_init_script(init)
        page = context.new_page()
        # Only fix the clock for timestamp assertions. The mock hides the native
        # navigation timing entries that the linked editions use on Back.
        if fixed:
            page.clock.set_fixed_time(datetime(2026, 12, 28, 1, 30, tzinfo=timezone.utc))
        page.goto(APP)
        expect(page.locator("#guest")).to_be_visible()
        self.addCleanup(self.assertEqual, errors, [])
        self.addCleanup(lambda: self.assertEqual(context.cookies(), []))
        if scripts:
            expect(page.locator("#choose")).to_be_visible()
        return page

    def assert_fits(self, page):
        self.assertTrue(page.evaluate("""() => [document.documentElement, ...document.querySelectorAll('dialog[open]')]
            .every(element => element.scrollWidth <= element.clientWidth + 1)"""))

    def assert_axe(self, page):
        findings = page.evaluate("""async () => {
          const results = await axe.run(document, {runOnly: {type:'tag',
            values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
          return results.violations.map(issue => [issue.id, issue.nodes.map(n => n.target)]);
        }""")
        self.assertEqual(findings, [])


class StudioBrowserTests(StudioBrowser):
    def test_keyboard_passage_switch_bookmark_pause_resume_and_history_clear(self):
        page = self.open(width=375, fixed=True)
        press(page, "Record visits")
        confirm(page, "Record visits")
        page.locator("#choose").press("Enter")
        page.keyboard.type(TERM)
        page.keyboard.press("Tab")
        page.keyboard.press("Tab")
        expect(page.locator(":focus")).to_contain_text(TERM)
        page.keyboard.press("Enter")
        expect(page.locator("#current")).to_be_focused()
        expect(page.locator("#current")).to_have_css("outline-style", "solid")
        press(page, "Bookmark")
        lang = page.locator("#language")
        lang.press("ArrowDown")
        expect(lang).to_have_value("pt-BR")
        expect(lang).to_be_focused()
        expect(page.locator("#guest")).to_have_attribute("href", "./reader/catalog-pt-BR.html#" + TERM)
        expect(page.locator("#current")).to_contain_text("raiz")
        with page.context.expect_page() as event:
            page.locator("#guest").press("Enter")
        proof = event.value
        expect(proof.locator(":focus")).to_have_id(TERM)
        expect(proof.locator("html")).to_have_attribute("lang", "pt-BR")
        proof.close()
        press(page, "Pausar histórico")
        choose(page, SEED)
        press(page, "Histórico")
        expect(page.locator(".entry")).to_have_count(1)
        expect(page.locator("time")).to_contain_text("27/12/2026")
        expect(page.locator("time")).to_contain_text("22:30")
        page.get_by_role("button", name=re.compile("^Retomar")).press("Enter")
        expect(page.locator("#guest")).to_have_attribute("href", "./reader/catalog-pt-BR.html#" + TERM)
        press(page, "Limpar histórico")
        confirm(page, "Limpar histórico")
        expect(page.locator(".entry")).to_have_count(0)
        # Clearing a paused history must never start recording again.
        choose(page, "project:leaf-story/make")
        expect(page.locator("#history")).to_have_text("Histórico desativado")
        expect(page.locator(".entry")).to_have_count(0)
        expect(page.get_by_role("button", name=re.compile("^Retomar"))).to_have_count(0)
        press(page, "Favoritos")
        expect(page.locator(".entry")).to_contain_text(TERM)
        press(page, "Reflexões")
        expect(page.locator(".entry")).to_have_count(0)
        press(page, "Evidências")
        expect(page.locator(".entry")).to_have_count(0)
        self.assert_fits(page)
        self.assertEqual(page.evaluate("localStorage.length"), 0)

    def test_clear_filtered_history_then_read_resume_and_export_without_storage(self):
        blocked = """
            window.storageReads = 0;
            Object.defineProperty(window, 'localStorage', {get() {
              window.storageReads++;
              throw new Error('Storage unavailable');
            }});
        """
        for lang, width, record, clear, resume, files, export in [
            ("en", 1280, "Record visits", "Clear history", "Resume", "Privacy & files", "Download learner JSON"),
            ("pt-BR", 375, "Registrar visitas", "Limpar histórico", "Retomar",
             "Privacidade e arquivos", "Baixar registros em JSON"),
        ]:
            with self.subTest(language=lang):
                page = self.open(width=width, init=blocked, fixed=True)
                page.locator("#language").select_option(lang)
                press(page, record)
                confirm(page, record)
                choose(page, "concept:true-leaf/distinguish")
                choose(page, TERM)
                page.locator("#section-visits").press("Enter")
                filters = page.locator(".filters")
                query = filters.get_by_role("searchbox")
                subject, order = filters.get_by_role("combobox").all()
                query.fill("algebra")
                subject.select_option("math-reasoning")
                order.select_option("old")
                expect(page.locator(".entry")).to_have_count(1)
                press(page, clear)
                page.keyboard.press("Escape")
                expect(query).to_have_value("algebra")
                expect(subject).to_have_value("math-reasoning")
                expect(order).to_have_value("old")
                expect(page.locator(".entry")).to_contain_text(TERM)
                press(page, clear)
                confirm(page, clear)
                expect(page.locator("#section-visits")).to_be_focused()
                expect(filters).to_have_count(0)
                expect(page.locator(".entry")).to_have_count(0)
                jump = page.get_by_role("button", name=re.compile("^" + resume))
                expect(jump).to_have_count(0)

                # Stay in History. Switching sections would mask a stale filter.
                choose(page, SEED)
                expect(page.locator(".entry")).to_have_count(1)
                expect(page.locator(".entry")).to_contain_text(SEED)
                expect(query).to_have_value("")
                expect(subject).to_have_value("")
                expect(order).to_have_value("new")
                expect(jump).to_contain_text(SEED)
                page.locator("#history-button").press("Enter")  # Pause before navigating away.
                choose(page, "project:leaf-story/make")
                jump.press("Enter")
                expect(page.locator("#current")).to_be_focused()
                expect(page.locator("#guest")).to_have_attribute("href", re.compile("#" + SEED + "$"))
                expect(page.locator("#language")).to_have_value(lang)
                press(page, files)
                self.assertEqual(learner.restore(download(page, export)), {
                    **learner.empty(), "visits": [{"target": SEED, "at": AT}],
                })
                self.assertEqual(page.evaluate("window.storageReads"), 0)
                self.assertEqual(page.url, APP)

    def test_removing_visits_preserves_visible_filters_only(self):
        page = self.open()
        press(page, "Record visits")
        confirm(page, "Record visits")
        choose(page, SEED)
        choose(page, TERM)
        press(page, "History")
        search = page.get_by_role("searchbox")
        search.fill("algebra")
        press(page, "Delete · " + TERM)
        confirm(page, "Delete this entry?")
        # Another visit survives, so its search controls must stay available.
        expect(search).to_have_value("algebra")
        press(page, "Clear filters")
        expect(page.locator(".entry")).to_contain_text(SEED)
        for action, confirmation, current, next_target in [
            ("Forget passage", "Forget passage", SEED, TERM),
            ("Delete", "Delete this entry?", TERM, SEED),
        ]:
            search.fill(current)
            press(page, action + " · " + current)
            confirm(page, confirmation)
            expect(search).to_have_count(0)
            choose(page, next_target)
            expect(search).to_have_value("")
            expect(page.locator(".entry")).to_contain_text(next_target)
            expect(page.get_by_role("button", name=re.compile("^Resume"))).to_contain_text(next_target)
        self.assertEqual(page.evaluate("localStorage.length"), 0)

    def test_clear_with_no_matches_updates_the_saved_copy_and_keeps_bookmarks(self):
        page = self.open(fixed=True)
        press(page, "Bookmark")
        press(page, "Record visits")
        confirm(page, "Record visits")
        choose(page, TERM)
        press(page, "Privacy & files")
        press(page, "Save in this browser")
        confirm(page, "Save in this browser")
        press(page, "History")
        page.get_by_role("searchbox").fill("fictional-no-match")
        expect(page.locator(".entry")).to_have_count(0)
        press(page, "Clear history")
        confirm(page, "Clear history")
        press(page, "Privacy & files")
        cleared = {**learner.empty(), "recordHistory": True, "bookmarks": ["question:first-leaves/compare"]}
        self.assertEqual(learner.restore(download(page, "Download learner JSON")), cleared)
        press(page, "Close")
        choose(page, SEED)
        expect(page.locator(".entry")).to_contain_text(SEED)
        page.reload()
        press(page, "Privacy & files")
        press(page, "Open browser copy")
        confirm(page, "Open browser copy")
        expect(page.locator("#history")).to_have_text("History off")
        press(page, "History")
        expect(page.locator(".entry")).to_have_count(1)
        expect(page.locator(".entry")).to_contain_text(SEED)
        press(page, "Privacy & files")
        self.assertEqual(learner.restore(download(page, "Download learner JSON")), {
            **cleared, "visits": [{"target": SEED, "at": AT}],
        })

    def test_projects_collections_filtered_edit_and_delete_are_local_and_distinct(self):
        page = self.open(init="""
        Object.defineProperty(window, 'localStorage', {
          get() { window.reads = (window.reads || 0) + 1; throw new Error('storage disabled'); }
        });""")
        press(page, "Start this project · One word, two worlds")
        project = dialog(page, "New project")
        expect(project.get_by_role("textbox", name="Title")).to_be_focused()
        project.get_by_label("Title").fill("Garden puzzle")
        project.locator("summary", has_text="Optional hint").press("Space")
        expect(project.get_by_text("Try a drawing", exact=False)).to_be_visible()
        project.get_by_label("Current stage").fill("Sketching")
        for label, value in [
            ("My question", "Can the two roots share a sign?"),
            ("Hypothesis", "The shape might mislead."),
            ("Notes", 'جذر\n<img src="blocked" onerror="no()">'),
            ("Sources and page references", "An imaginary reference"),
            ("Sketch or artifact reference", "puzzle-sketch.svg"),
        ]:
            project.get_by_label(label, exact=True).fill(value)
        press(project, "Save")
        entry = page.locator(".entry")
        expect(entry).to_contain_text("puzzle-sketch.svg")
        expect(entry).to_contain_text("جذر")
        expect(entry.locator("img")).to_have_count(0)
        expect(entry.locator(".target")).to_have_text(["concept:plant-root/functions", "concept:polynomial-root/substitute"])
        press(page, "New collection")
        collection = dialog(page, "New collection")
        collection.get_by_label("Title").fill("Study trail")
        collection.get_by_role("combobox", name="Add passage").select_option(TERM)
        press(collection, "Add passage")
        press(collection, "Move up · " + TERM)
        press(collection, "Save")
        expect(entry.first.locator(".target")).to_have_text([TERM, "question:first-leaves/compare"])
        choose(page, SEED)
        press(page, "Add to collection")
        press(dialog(page, "Add to collection"), "Save")
        expect(entry.first.locator(".target")).to_have_text([TERM, "question:first-leaves/compare", SEED])
        page.get_by_role("combobox", name="Subject").select_option("math-reasoning")
        page.get_by_role("searchbox").fill("جذر")
        expect(entry).to_have_count(1)
        press(page, "Edit · Garden puzzle")
        editor = dialog(page, "Edit · Project")
        editor.get_by_label("Title").fill("Revised puzzle")
        press(editor, "Save")
        expect(entry).to_have_count(2)
        page.get_by_role("combobox", name="Page type").select_option("collection")
        press(page, "Delete · Study trail")
        confirm(page, "Delete this entry?")
        press(page, "Clear filters")
        expect(entry).to_have_count(1)
        expect(entry).to_contain_text("Revised puzzle")
        self.assertEqual(page.evaluate("window.reads || 0"), 0)
        self.assertEqual(page.url, APP)

    def test_activity_draft_requires_evidence_and_never_implies_access_or_understanding(self):
        page = self.open(fixed=True)
        choose(page, "learning-object:two-notes/reason")
        press(page, "Try the activity criterion")
        form = dialog(page, "Save evidence")
        expected = self.reader.read("skill:bound-an-event")["details"]["criterion"]["text"]
        expect(form.get_by_label("What should the work show?")).to_have_value(expected)
        work = form.get_by_label("Your explanation, application or creation")
        expect(work).to_have_value("")
        for candidate in ["\u200b", "\U0001fae9"]:
            if not has_text(candidate):
                work.fill(candidate)
                press(form, "Save")
                expect(work).to_have_attribute("aria-invalid", "true")
                expect(work).to_be_focused()
                expect(form.get_by_role("alert")).to_contain_text("visible text")
        page.keyboard.press("Escape")
        press(page, "Evidence")
        expect(page.locator(".entry")).to_have_count(0)
        choose(page, "learning-object:two-checks/predict")
        press(page, "Try the activity criterion")
        expect(work).to_have_value("")
        form.get_by_label("How did you show it?").select_option("apply")
        work.fill("After the first check, by the second. The gap is unobserved.")
        press(form, "Save")
        expect(page.locator(".entry")).to_contain_text("Application")
        expect(page.locator(".entry")).to_contain_text("Unverified")
        expect(page.locator(".entry")).to_contain_text("skill:bound-an-event")
        press(page.locator("aside"), "Add reflection")
        reflection = dialog(page, "Add reflection")
        reflection.get_by_role("textbox").fill("The two checks make sense to me.")
        press(reflection, "Save")
        expect(page.locator(".entry")).to_have_count(1)
        press(page, "Privacy & files")
        state = learner.restore(download(page, "Download learner JSON"))
        self.assertFalse(state["recordHistory"])
        self.assertEqual(state["visits"], [])
        self.assertEqual(len(state["selfReports"]), 1)
        self.assertEqual(state["demonstrations"], [{
            "target": "skill:bound-an-event", "activity": "apply", "criterion": expected, "at": AT,
            "evidence": "After the first check, by the second. The gap is unobserved.",
        }])

    def test_download_clear_import_and_open_explicit_browser_copy(self):
        page = self.open()
        press(page, "New note")
        note = dialog(page, "New note")
        note.get_by_label("Title").fill("Assumed interval")
        note.get_by_label("Notes", exact=True).fill("Raiz\nجذر")
        press(note, "Save")
        press(page, "Bookmark")
        press(page, "Privacy & files")
        snapshot = download(page, "Download learner JSON")
        notebook = download(page, "Download notebook Markdown")
        self.assertNotIn(b"Assumed interval", snapshot)
        self.assertIn(b"Assumed interval", notebook)
        press(page, "Save in this browser")
        confirm(page, "Save in this browser")
        expect(page.locator("#storage")).to_contain_text("Saving in this browser")
        page.reload()
        expect(page.locator(".entry")).to_have_count(0)
        press(page, "Privacy & files")
        press(page, "Open browser copy")
        confirm(page, "Open browser copy")
        expect(page.locator(".entry")).to_contain_text("Assumed interval")
        press(page, "Privacy & files")
        press(page, "Erase all studio data")
        confirm(page, "Erase all studio data")
        expect(page.locator(".entry")).to_have_count(0)
        self.assertIsNone(page.evaluate("key => localStorage.getItem(key)", KEY))
        press(page, "Privacy & files")
        upload(page, "Import notebook Markdown", "fiction.md", notebook)
        confirm(page, "Replace")
        expect(page.locator(".entry")).to_contain_text("Assumed interval")
        press(page, "Privacy & files")
        upload(page, "Import learner JSON", "fiction.json", snapshot)
        confirm(page, "Replace")
        press(page, "Bookmarks")
        expect(page.locator(".entry")).to_contain_text("question:first-leaves/compare")
        press(page, "Privacy & files")
        upload(page, "Import learner JSON", "invalid.json", b'{"private":"fiction"}')
        expect(dialog(page, "Privacy & files").get_by_role("alert")).to_contain_text("Nothing was replaced.")
        self.assertEqual(download(page, "Download notebook Markdown"), notebook)
        self.assertEqual(download(page, "Download learner JSON"), snapshot)
        self.assertEqual(page.evaluate("localStorage.length"), 0)

    def test_guest_link_survives_no_scripts_unreadable_copy_and_refused_storage(self):
        for mode in ("no scripts", "corrupt", "refused"):
            with self.subTest(mode=mode):
                page = self.open(scripts=mode != "no scripts", storage="{broken",
                                 init="""Object.defineProperty(window, 'localStorage', {
                                    get() { throw new Error('storage disabled'); }
                                 });""" if mode == "refused" else None)
                if mode != "no scripts":
                    press(page, "Privacy & files")
                    press(page, "Open browser copy")
                    confirm(page, "Open browser copy")
                    expect(page.locator("#issue")).to_be_visible()
                    if mode == "corrupt":
                        self.assertEqual(page.evaluate("key => localStorage.getItem(key)", KEY), "{broken")
                        press(page, "Privacy & files")
                        self.assertEqual(download(page, "Download raw browser copy"), b"{broken")
                        press(page, "Close")
                    choose(page, TERM)
                with page.context.expect_page() as event:
                    page.locator("#guest").press("Enter")
                proof = event.value
                expect(proof.locator("h1")).to_be_visible()
                if mode != "no scripts":
                    expect(proof.locator(":focus")).to_have_id(TERM)
                    proof.keyboard.press("Space")
                    proof.keyboard.press("Tab")
                    expect(proof.locator(":focus")).to_have_attribute(
                        "href", re.compile(r"#concept:polynomial-root/substitute$"))
                proof.close()

    def test_reflow_accessible_names_language_fallback_and_local_accent_search(self):
        page = self.open()
        page.evaluate(self.axe)
        self.assert_axe(page)
        press(page, "New project")
        self.assert_axe(page)
        page.keyboard.press("Escape")
        press(page, "Privacy & files")
        self.assert_axe(page)
        page.keyboard.press("Escape")
        choose(page, SEED)
        expect(page.locator("#current")).to_contain_text("Translation unavailable")
        expect(page.locator("#current bdi").first).to_have_attribute("lang", "pt-BR")
        press(page, "Bookmark")
        page.locator("#language").select_option("pt-BR")
        expect(page.locator("#current")).not_to_contain_text("Tradução indisponível")
        press(page, "Favoritos")
        page.get_by_role("searchbox").fill("germinacao")
        expect(page.locator(".entry")).to_contain_text("germinação")
        for width in [320, 375, 768, 1280]:
            page.set_viewport_size({"width": width, "height": 700})
            self.assert_fits(page)
        page.set_viewport_size({"width": 320, "height": 680})
        self.assert_axe(page)
        for label in ["Nova anotação", "Novo projeto", "Nova coleção", "Privacidade e arquivos", "Escolher trecho"]:
            press(page, label)
            expect(page.get_by_role("dialog")).to_be_visible()
            self.assert_fits(page)
            page.keyboard.press("Escape")
        choose(page, TERM)
        page.locator("#language").select_option("ar")
        expect(page.locator("#current bdi").first).to_have_attribute("dir", "rtl")
        expect(page.locator("#preview")).to_contain_text("Studio controls are in English.")
        expect(page.locator("#guest")).to_have_attribute("href", "./reader/catalog-ar.html#" + TERM)
        self.assert_fits(page)

    def test_project_callback_carries_exact_passage_only_and_cancel_preserves_focus(self):
        page = self.open(width=375)
        source = "learning-object:two-checks/predict"
        choose(page, source)
        trigger = page.get_by_role("button", name=re.compile("^Start a linked project"))
        trigger.press("Enter")
        editor = dialog(page, "New project")
        expect(editor.get_by_label("Title")).to_have_value("")
        expect(editor.locator(".links bdi")).to_have_text(["project:leaf-story", source])
        page.keyboard.press("Escape")
        expect(trigger).to_be_focused()
        expect(page.locator("#guest")).to_have_attribute("href", "./reader/index.html#" + source)
        expect(page.locator(".entry")).to_have_count(0)
        page.locator("#language").select_option("pt-BR")
        page.get_by_role("button", name=re.compile("^Iniciar um projeto relacionado")).press("Enter")
        editor = dialog(page, "Novo projeto")
        expect(editor).to_contain_text("Tradução indisponível")
        editor.get_by_label("Título").fill("Uma linha do tempo")
        press(editor, "Salvar")
        expect(page.locator(".entry .target")).to_have_text(["project:leaf-story", source])
        press(page, "Privacidade e arquivos")
        self.assertEqual(learner.restore(download(page, "Baixar registros em JSON")), learner.empty())

    def test_guest_two_nested_returns_preserve_private_search_and_focus_with_storage_refused(self):
        with self.subTest(storage="blocked"):
            page = self.open(width=375, init="""
            Object.defineProperty(window, 'localStorage', {
              get() { throw new Error('No storage'); }
            });""")
            start = "question:first-leaves/compare/next-leaf"
            middle = "concept:true-leaf/distinguish"
            choose(page, start)
            press(page, "Bookmark")
            press(page, "Bookmarks")
            page.get_by_role("searchbox").fill("next-leaf")
            page.locator("#language").select_option("pt-BR")
            search = page.get_by_role("searchbox")
            expect(search).to_have_value("next-leaf")
            expect(page.locator(".entry")).to_contain_text(start)
            full = page.locator("aside a")
            full.focus()
            scroll = page.evaluate("scrollY")
            with page.context.expect_page() as event:
                full.press("Enter")
            proof = event.value
            expect(proof.locator(":focus")).to_have_id(start)
            for dest in (middle, "concept:cotyledon/inside"):
                proof.keyboard.press("Space")
                proof.keyboard.press("Tab")
                proof.keyboard.press("Enter")
                expect(proof.locator(":focus")).to_have_id(dest)
                if dest == middle:
                    proof.keyboard.press("Tab")
                    expect(proof.locator(":focus")).to_have_id(middle + "/pair")
            for dest in (middle, start):
                proof.go_back()
                expect(proof.locator(":focus")).to_have_id(dest)
                expect(proof.locator(":focus")).to_be_in_viewport()
                expect(proof.locator(":focus")).to_have_css("outline-style", "solid")
            proof.close()
            expect(full).to_be_focused()
            expect(search).to_have_value("next-leaf")
            expect(page.locator("#language")).to_have_value("pt-BR")
            self.assertEqual(scroll, page.evaluate("scrollY"))

    def test_explicit_erase_does_not_change_guest_ids_aliases_or_detour_links(self):
        page = self.open()
        expected = set()
        for row in load()["records"]:
            for key in [row["id"], *row.get("aliases", [])]:
                expected.add(key)
                for level in row.get("levels", []):
                    path = key + "/" + level["id"]
                    expected.add(path)
                    for run in level["body"][row["sourceLocale"]]:
                        if isinstance(run, dict) and "anchor" in run:
                            expected.add(path + "/" + run["anchor"])

        def guest_links():
            proof = page.context.new_page()
            links = {}
            for edition in ("index", "catalog-pt-BR", "catalog-ar", "catalog-es"):
                proof.goto(HOME + "reader/" + edition + ".html#project:leaf-story/make")
                expect(proof.locator(":focus")).to_have_id("project:leaf-story/make")
                ids = proof.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
                self.assertEqual(set(ids), expected)
                self.assertEqual(len(ids), len(expected))
                self.assertEqual(proof.locator("form,[disabled]").count(), 0)
                links[edition] = proof.locator("a[href*='#']").evaluate_all(
                    "nodes => nodes.filter(n => n.origin === location.origin).map(n => [n.getAttribute('href'), n.hash.slice(1)])")
                self.assertTrue(links[edition])
                self.assertFalse({target for _, target in links[edition]} - expected)
            proof.close()
            return links

        before = guest_links()
        press(page, "Record visits")
        confirm(page, "Record visits")
        choose(page, "pathway:looking-for-leaves/detour")
        press(page, "Privacy & files")
        press(page, "Save in this browser")
        confirm(page, "Save in this browser")
        self.assertTrue(page.evaluate("key => localStorage.getItem(key) !== null", KEY))
        self.assertEqual(guest_links(), before)
        press(page, "Privacy & files")
        press(page, "Erase all studio data")
        confirm(page, "Erase all studio data")
        self.assertEqual(page.evaluate("localStorage.length"), 0)
        self.assertEqual(guest_links(), before)

    def test_large_import_searches_every_page_and_keeps_uninstalled_passages_portable(self):
        page = self.open(width=375)
        state = learner.empty()
        state["recordHistory"] = True
        state["visits"] = [{"target": TERM if i % 2 else SEED, "at": AT} for i in range(1000)]
        state["visits"][0]["target"] = "concept:offline-only/deeper"
        raw = learner.export(state)
        press(page, "Privacy & files")
        upload(page, "Import learner JSON", "history.json", raw)
        confirm(page, "Replace")
        expect(page.locator("#history")).to_have_text("History off")
        choose(page, "concept:plant-root/functions")
        press(page, "History")
        expect(page.locator("#range")).to_have_text("Showing 1–12 / 1000")
        expect(page.locator(".entry")).to_have_count(12)
        press(page, "Next entries")
        expect(page.locator("#range")).to_be_focused()
        expect(page.locator("#range")).to_have_text("Showing 13–24 / 1000")
        page.get_by_role("searchbox").fill("algebra")
        expect(page.locator("#range")).to_have_text("Showing 1–12 / 500")
        page.get_by_role("searchbox").fill("offline-only")
        expect(page.locator(".entry")).to_have_count(1)
        expect(page.locator(".entry")).to_contain_text("This passage is unavailable")
        expect(page.locator(".entry .jump")).to_have_count(0)
        page.locator(".entry summary").press("Enter")
        expect(page.locator(".entry details")).to_contain_text("No installed edition has this passage")
        expect(page.locator("#guest")).to_have_attribute("href", "./reader/index.html#concept:plant-root/functions")
        page.get_by_role("searchbox").fill("")
        page.get_by_role("combobox", name="Recording order").select_option("old")
        expect(page.locator(".entry").first).to_contain_text("concept:offline-only/deeper")
        self.assert_fits(page)
        press(page, "Privacy & files")
        self.assertEqual(download(page, "Download learner JSON"), raw)

    def test_touch_forced_colors_reduced_motion_and_doubled_text(self):
        page = self.open(width=320, touch=True)
        page.emulate_media(forced_colors="active", reduced_motion="reduce")
        page.evaluate("document.documentElement.style.fontSize = '200%'")
        self.assert_fits(page)
        button(page, "New note").tap()
        form = dialog(page, "New note")
        self.assert_fits(page)
        button(form, "Save").tap()
        expect(form.get_by_label("Title")).to_have_attribute("aria-invalid", "true")
        expect(form.get_by_label("Title")).to_be_focused()
        form.get_by_label("Title").fill("Raízes")
        form.get_by_label("Notes", exact=True).fill("جذر" * 50 + "\n" + "fictional" * 20)
        button(form, "Save").tap()
        expect(page.locator(".entry h3")).to_have_text("Raízes")
        self.assert_fits(page)
        page.locator("#passage-toggle").tap()
        button(page, "Bookmark").tap()
        button(page, "Bookmarks").tap()
        expect(page.locator(".entry")).to_contain_text("question:first-leaves/compare")
        self.assert_fits(page)

    def test_discard_damaged_browser_data_without_losing_current_tab(self):
        page = self.open(storage="damaged")
        press(page, "Bookmark")
        press(page, "Privacy & files")
        press(page, "Open browser copy")
        confirm(page, "Open browser copy")
        expect(page.locator("#issue")).to_contain_text("unreadable")
        press(page, "Privacy & files")
        press(page, "Remove browser copy only")
        confirm(page, "Remove browser copy only")
        self.assertIsNone(page.evaluate("key => localStorage.getItem(key)", KEY))
        press(page, "Bookmarks")
        expect(page.locator(".entry")).to_contain_text("question:first-leaves/compare")
