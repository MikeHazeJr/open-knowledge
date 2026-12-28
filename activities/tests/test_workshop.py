"""Exercise actual local preview bytes and the ES module host boundary offline."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from knowledge.bundle import load
from knowledge.reader import Reader

ROOT = Path(__file__).resolve().parents[2]
ORIGIN = "https://activities.test/portable/moved/"
NOTES = "learning-object:two-notes/reason"
CHECKS = "learning-object:two-checks/predict"
STAGES = "learning-object:seedling-stages/compare"
TERM = STAGES + "/folha"

# Test doubles exercise browser callback races and unavailable local voices.
# They make no sound and supply no evidence about real pronunciation.
VOICE = """
class LocalSpeech extends EventTarget {
  calls = []
  pending = false
  speaking = false
  voices = [{lang:'pt-PT',localService:true},{lang:'pt-BR',localService:false}]
  getVoices() { return this.voices }
  speak(cue) { this.calls.push(cue); this.speaking = true; this.cue = cue }
  cancel() { this.speaking = false }
  end() { this.speaking = false; this.cue.onend() }
}
Object.defineProperty(window,'speechSynthesis',{value:new LocalSpeech()})
Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class {
  constructor(text) { this.text = text }
}})
"""

NO_STATE = """
window.stateAccess = 0
for (const name of ['localStorage','sessionStorage','indexedDB']) {
  Object.defineProperty(window, name, {get(){
    window.stateAccess++
    throw new Error("Storage refused")
  }})
}
"""


class WorkshopCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        output = Path(tmp.name) / "preview"
        subprocess.run(
            [sys.executable, "-m", "activities.preview", output], cwd=ROOT, check=True,
            stdout=subprocess.PIPE,
        )
        cls.files = {
            path.relative_to(output).as_posix(): path.read_bytes()
            for path in output.rglob("*") if path.is_file()
        }
        cls.files["host.html"] = (
            b'<!doctype html><html lang="en"><meta charset="utf-8">'
            b'<title>Host</title><link rel="stylesheet" href="activities/activities.css">'
            b'<main><div id="first"></div><div id="second"></div></main></html>'
        )
        for path in (ROOT / "activities").iterdir():
            if path.suffix in {".mjs", ".css"}:
                cls.files["activities/" + path.name] = path.read_bytes()
        cls.reader = Reader(load(), preview=True)
        runner = sync_playwright().start()
        cls.addClassCleanup(runner.stop)
        executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
        cls.browser = runner.chromium.launch(executable_path=executable, headless=True, timeout=120000)
        cls.addClassCleanup(cls.browser.close)
        expect.set_options(timeout=6000)

    def open(self, path, *, scripts=True, init=None, reduced=False, width=320, clock=False, touch=False):
        context = self.browser.new_context(
            offline=True, java_script_enabled=scripts, viewport={"width": width, "height": 720},
            reduced_motion="reduce" if reduced else "no-preference", has_touch=touch,
            is_mobile=touch,
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        self.addCleanup(self.assertEqual, errors, [])

        def respond(route):
            url = route.request.url
            path = urlsplit(url).path.removeprefix("/portable/moved/")
            if not url.startswith(ORIGIN) or path not in self.files or route.request.method != "GET":
                errors.append("Unexpected request")
                route.abort()
                return
            mime = {".css": "text/css", ".html": "text/html", ".mjs": "text/javascript"}
            route.fulfill(body=self.files[path], content_type=mime[Path(path).suffix] + "; charset=utf-8")

        page.route("**/*", respond)
        if init:
            page.add_init_script(init)
        if clock:
            page.clock.install()
        page.goto(ORIGIN + path)
        return page


class Workshop(WorkshopCase):
    def test_cold_link_and_interval_keyboard_with_refused_storage(self):
        page = self.open("index.html#interval", init=NO_STATE)
        expect(page.locator(":focus")).to_have_id("interval")
        root = page.locator('[data-simulation="interval"]')
        day = root.get_by_role("combobox", name="Extra check (day)")
        day.focus()
        key = page.keyboard.press
        key("Home")
        key("Tab")
        expect(root.get_by_role("radio", name="No check")).to_be_focused()
        key("ArrowDown")
        key("ArrowDown")
        expect(root.get_by_role("radio", name="A true leaf")).to_be_checked()
        expect(root.locator(".ok-result")).to_contain_text("day 4 check and up to and including the day 4.5 check")
        expect(root.locator('[data-plot="end"]')).to_have_attribute("cx", "120")
        expect(root.locator('tr[aria-current="true"] bdi')).to_have_text(["Leaf visible", "4", "4.5", "0.5"])
        key("Tab")
        reset = root.get_by_role("button", name="Reset model")
        expect(reset).to_be_focused()
        expect(reset).to_have_css("outline-style", "solid")
        key("Enter")
        expect(reset).to_be_focused()
        expect(root.locator(".ok-result")).to_contain_text("Initial settings restored.")
        expect(root.locator(".ok-result")).to_contain_text("2 days")
        expect(day).to_have_value("5")
        expect(root.locator('[data-plot="end"]')).to_have_attribute("cx", "360")
        key("Tab")
        key("Space")
        expect(root.locator("[data-description] p")).to_contain_text("solid circle at 6 (included)")
        key("Tab")
        key("Enter")
        expect(root.locator("[data-assumptions] p").first).to_contain_text("The same seedling")
        expect(root.locator("[data-assumptions] p").last).to_contain_text("1.5 days")
        self.assertEqual(page.evaluate("stateAccess"), 0)
        self.assertFalse(page.context.cookies())

    def test_two_optional_times_follow_current_evidence_and_reset(self):
        page = self.open("pt-BR.html#interval", init=NO_STATE)
        root = page.locator("#interval [data-simulation]")
        task = root.locator("[data-practice]")
        feedback = task.get_by_role("status", name="Comentário sobre a resposta")
        task.locator("button").press("Space")
        expect(feedback).to_contain_text("Escolha dois instantes")
        first, second = task.locator("select").all()
        first.select_option("4")
        second.select_option("6.25")
        expect(feedback).to_contain_text("depois de 4")
        expect(feedback).to_contain_text("6,25 é tarde demais")
        first.select_option("4.5")
        second.select_option("4.5")
        expect(feedback).to_contain_text("Experimente outro")
        second.select_option("6")
        expect(feedback).to_contain_text("Os dois instantes cabem")
        root.get_by_role("radio", name="Uma folha verdadeira").check()
        expect(feedback).to_contain_text("visível em 5")
        first.select_option("4.25")
        second.select_option("5")
        expect(feedback).to_contain_text("Os dois instantes cabem")
        root.locator("[data-reset]").press("Enter")
        expect(feedback).to_be_empty()
        expect(first).to_have_value("")
        expect(second).to_have_value("")
        self.assertEqual(page.evaluate("stateAccess"), 0)

    def test_text_mode_hides_the_model_legend_and_keeps_chapter_captions(self):
        for name in ("index.html", "pt-BR.html"):
            with self.subTest(name=name):
                page = self.open(name + "#interval", reduced=True, init=NO_STATE)
                for book in page.locator("[data-lab]").all():
                    toggle = book.locator("[data-text]")
                    model = book.locator("[data-simulation]")
                    legend = model.locator("figcaption")
                    label = legend.inner_text()
                    self.assertTrue(label.strip())
                    expect(model.get_by_role("figure")).to_have_accessible_name(label)
                    toggle.press("Space")
                    expect(toggle).to_be_focused()
                    expect(legend).to_be_hidden()
                    expect(model.get_by_role("figure")).to_have_count(0)
                    expect(page.locator(".ok-model figcaption:visible")).to_have_count(1)
                    expect(book.locator("[data-frame]:visible [data-caption]")).to_be_visible()
                    expect(model.get_by_role("table")).to_be_visible()
                    expect(model.locator("tr[aria-current=true]")).to_be_visible()
                    description = model.locator("[data-description] p")
                    expect(description).to_be_visible()
                    expect(description).to_have_text(model.locator("svg desc").text_content())
                    toggle.press("Space")
                    expect(legend).to_be_visible()
                    expect(model.get_by_role("figure")).to_have_accessible_name(label)
                    expect(model.get_by_role("img")).to_be_visible()
                self.assertEqual(page.evaluate("stateAccess"), 0)

    def test_predict_change_and_reset_both_models_in_text_mode_in_both_editions(self):
        for name, shorter, start, narrow, decimal, direction in [
            ("index.html", "0.25 m", "After the day 4", "0.5 days", "5.5", "Down from 100 Hz"),
            ("pt-BR.html", "0,25 m", "Depois da observação do dia 4", "0,5 dia", "5,5", "Caiu de 100 Hz"),
        ]:
            with self.subTest(name=name):
                page = self.open(name + "#interval-predict", init=NO_STATE)
                expect(page.locator(":focus")).to_have_id("interval-predict")
                book = page.locator("#interval")
                book.locator("[data-text]").press("Space")
                expect(book.locator("svg:visible")).to_have_count(0)
                prediction = book.locator("[data-exercise=predict] details").nth(1)
                prediction.locator("summary").press("Space")
                expect(prediction.locator("p")).to_contain_text(decimal)
                model = book.locator("[data-simulation]")
                result = model.locator(".ok-result[role=status]")
                expect(result).to_contain_text(start)
                model.locator("[data-input=day]").press("End")
                page.keyboard.press("Tab")
                page.keyboard.press("ArrowDown")
                expect(result).to_contain_text(narrow)
                expect(model.locator("figcaption")).to_be_hidden()
                expect(model.locator("[data-description] p")).to_contain_text(decimal)
                expect(model.locator("[aria-current=true] td bdi")).to_have_text([decimal, "6", narrow.split()[0]])
                model.locator("[data-reset]").press("Enter")
                expect(model.locator("[aria-current=true] td bdi")).to_have_text(["4", "6", "2"])
                expect(result).to_contain_text(start)

                page.locator('.ok-choices a[href="#string"]').press("Enter")
                book = page.locator("#string")
                book.locator("[data-text]").press("Space")
                expect(book.locator("svg:visible")).to_have_count(0)
                model = book.locator("[data-simulation]")
                result = model.get_by_role("status")
                expect(result).to_contain_text("100 Hz")
                model.locator("[data-input=length]").press("End")
                expect(result).to_contain_text("50 Hz")
                expect(result).to_contain_text("20 ms")
                expect(result).to_contain_text(direction)
                expect(model.locator("figcaption")).to_be_hidden()
                expect(model.locator("[data-description] p")).to_contain_text("1 m")
                expect(model.locator("[aria-current=true] bdi")).to_have_text(["1", "2", "50", "20"])
                expect(model.locator("[data-input=tension]")).to_have_value("40")
                expect(model.locator("[data-input=density]")).to_have_value("4")
                model.locator("[data-reset]").press("Space")
                expect(result).to_contain_text("100 Hz")
                expect(model.locator("[aria-current=true] bdi")).to_have_text(["1", "1", "100", "10"])
                model.locator("[data-assumptions] summary").press("Space")
                limits = model.locator("[data-ranges]")
                for value in (shorter, "1 m", "10 N", "160 N", "1 g/m", "8 g/m"):
                    expect(limits).to_contain_text(value)
                self.assertEqual(page.evaluate("stateAccess"), 0)
                page.context.close()

    def test_brazilian_model_recall_compare_and_hints_by_keyboard(self):
        page = self.open("pt-BR.html#string", init=NO_STATE)
        lab = page.locator('[data-lab="string"]')
        root = lab.locator("[data-simulation]")
        key = page.keyboard.press
        expect(root.get_by_role("combobox")).to_have_count(2)
        expect(root.locator('[data-plot="baseline"]')).to_have_attribute("x1", "114")
        root.get_by_role("combobox", name="Comprimento vibrante").focus()
        key("Home")
        expect(root.locator(".ok-result")).to_contain_text("200 Hz")
        expect(root.locator(".ok-result")).to_contain_text("Subiu de 100 Hz")
        expect(root.locator('[data-value="length"]')).to_have_text("0,25 m")
        expect(root.locator('[data-plot="baseline"]')).to_have_attribute("x1", "157")
        expect(root.locator('[data-plot="baseline"]')).to_have_attribute("x2", "243")
        key("Tab")
        key("End")
        expect(root.locator(".ok-result")).to_contain_text("800 Hz")
        expect(root.locator(".ok-result")).to_contain_text("Com mais nós")
        key("Tab")
        expect(root.locator(".ok-adjust summary")).to_be_focused()
        key("Space")
        expect(root.get_by_role("combobox")).to_have_count(4)
        key("Tab")
        key("End")
        expect(root.locator(".ok-result")).to_contain_text("1.600 Hz")
        expect(root.locator(".ok-result")).to_contain_text("A tensão maior")
        key("Tab")
        key("Home")
        expect(root.locator(".ok-result")).to_contain_text("3.200 Hz")
        expect(root.locator(".ok-result")).to_contain_text("Com menos massa por metro")
        expect(root.locator('[data-plot="node4"]')).to_have_attribute("visibility", "visible")
        expect(root.locator("tbody tr[aria-current=true] td bdi")).to_have_text(["0,125", "3.200", "0,313"])
        key("Tab")
        key("Space")
        expect(root.locator(".ok-result")).to_contain_text("100 Hz")
        expect(root.locator('[data-value="effect"]')).to_be_empty()
        expect(root.locator('[data-plot="baseline"]')).to_have_attribute("x1", "114")
        expect(root.locator('[data-plot="baseline"]')).to_have_attribute("x2", "286")
        expect(root.locator('[data-input="tension"]')).to_have_value("40")
        expect(root.locator('[data-input="density"]')).to_have_value("4")
        expect(root.locator('[data-plot="node4"]')).to_have_attribute("visibility", "hidden")
        for kind, response in [("recall", "três nós"), ("predict", "raiz quadrada"), ("compare", "5 ms")]:
            question = lab.locator(f'[data-exercise="{kind}"]')
            question.locator("summary").first.focus()
            key("Space")
            expect(question.locator("details[open] p")).to_contain_text(response)
            key("Tab")
            key("Enter")
            expect(question.locator("details[open]")).to_have_count(2)
        lab.get_by_text("Dica 3", exact=True).focus()
        key("Space")
        expect(lab.get_by_text("Divida a mesma velocidade", exact=False)).to_be_visible()
        lab.get_by_text("Compare sua explicação", exact=True).last.focus()
        key("Space")
        expect(lab.get_by_text("a primeira completa um ciclo", exact=False)).to_be_visible()
        self.assertEqual(page.evaluate("stateAccess"), 0)

    def test_no_scripts_complete_chapters_table_text_and_all_model_results(self):
        page = self.open("pt-BR.html#" + CHECKS, scripts=False)
        expect(page.locator(":focus")).to_have_id(CHECKS)
        table = page.locator(".ok-data")
        expect(table.get_by_role("table")).to_have_accessible_name("Observações fictícias de uma plântula com dois dias de intervalo")
        expect(table.locator("tbody bdi")).to_have_text(["4", "2", "0", "6", "2", "1"])
        table.locator("summary").focus()
        page.keyboard.press("Space")
        expect(table.locator("details p").last).to_contain_text("Folhas verdadeiras visíveis 1")
        expect(page.locator("[data-frame]:visible")).to_have_count(8)
        expect(page.locator("[data-live-controls]:visible, [data-player-controls]:visible")).to_have_count(0)
        lab = page.locator('[data-lab="string"]')
        lab.get_by_role("checkbox", name="Usar apenas texto e dados").focus()
        page.keyboard.press("Space")
        expect(lab.locator("svg:visible")).to_have_count(0)
        expect(lab.locator("[data-caption]:visible")).to_have_count(4)
        lab.locator("noscript a[href='data-pt-BR.html#string']").focus()
        page.keyboard.press("Enter")
        page.wait_for_url(ORIGIN + "data-pt-BR.html#string")
        expect(page.locator("script")).to_have_count(0)
        expect(page.locator("#interval tbody tr")).to_have_count(9)
        expect(page.locator("#string tbody tr")).to_have_count(320)
        expect(page.locator("#string table").first.locator("thead")).to_contain_text("Frequência")
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        page.locator("#settings").press("Space")
        page.locator('a[href="#values-50-40"]').press("Enter")
        expect(page.locator(":focus")).to_have_id("values-50-40")
        expect(page.locator(":focus")).to_contain_text("0,5 m · 40 N")

    def test_each_lesson_has_its_own_text_data_prompts_and_feedback_without_scripts(self):
        for filename, lang, voice, size, response, diagram in [
            ("index.html", "en", "narrator", "2.5 cm", "Both 13 and 14", "Standing wave"),
            ("pt-BR.html", "pt-BR", "segunda voz", "2,5 cm", "Tanto 13 quanto 14", "Onda estacionária"),
        ]:
            with self.subTest(lang=lang):
                page = self.open(filename + "#interval", scripts=False)
                books = page.locator("[data-lab]")
                expect(books).to_have_count(2)
                for book in books.all():
                    expect(book).to_have_attribute("lang", lang)
                    self.assertFalse(book.locator(f'[lang]:not([lang="{lang}"])').count())
                    self.assertFalse(book.locator(".ok-note").count())
                    book.locator("[data-text]").press("Space")
                    expect(book.locator("svg:visible")).to_have_count(0)
                    expect(book.locator("[data-caption]:visible")).to_have_count(4)
                    expect(book.locator(".ok-model figure")).to_be_hidden()
                    book.locator("[data-description] summary").press("Space")
                    expect(book.locator("[data-description] p")).to_be_visible()
                    book.locator("[data-transcript] summary").press("Enter")
                    expect(book.locator("[data-transcript] li:visible")).to_have_count(4)
                    book.locator("[data-assumptions] summary").press("Enter")
                    expect(book.locator("[data-assumptions] p:visible")).to_have_count(3)
                    book.locator("[data-solution] summary").press("Space")
                    expect(book.locator("[data-solution] li:visible")).to_have_count(3)
                notebook = books.first.locator("[data-notebook]")
                notebook.locator("summary").press("Space")
                expect(notebook.locator("tbody bdi")).to_have_text(["4", "2", "0", "6", "2", "1"])
                project, height = books.first.locator("[data-variant]").all()
                project.locator("summary").first.press("Enter")
                project.locator("details summary").nth(1).press("Space")
                expect(project.locator("details[open] p")).to_contain_text(voice)
                height.locator("summary").first.press("Space")
                height.locator("details summary").press("Enter")
                expect(height.locator("details p")).to_contain_text(size)
                answer = books.first.locator(".ok-project details").last
                answer.locator("summary").press("Enter")
                expect(answer.locator("p")).to_contain_text(response)
                for label in books.last.locator("svg").evaluate_all("list => list.map(s=>s.getAttribute('aria-label'))"):
                    self.assertIn(diagram, label)
                # The unmodified catalog is deliberately partial in both directions.
                expect(page.locator(".ok-records .ok-note").first).to_be_visible()
                page.context.close()

    def test_language_switch_matches_exact_anchor_and_m1_definition_detour(self):
        page = self.open("index.html#" + TERM)
        expect(page.locator(":focus")).to_have_id(TERM)
        expect(page.locator(".ok-object").last).to_contain_text("Requested en. Showing pt-BR")
        link = page.locator('[data-switch][hreflang="pt-BR"]')
        link.focus()
        page.keyboard.press("Enter")
        page.wait_for_url(ORIGIN + "pt-BR.html#" + TERM)
        expect(page.locator("[data-current-language]")).to_contain_text("Idioma atual · Português do Brasil")
        term = page.locator(".ok-term summary")
        expect(term).to_be_focused()
        page.keyboard.press("Space")
        expect(page.locator(".ok-term[open]")).to_have_count(1)
        page.keyboard.press("Tab")
        expect(page.locator(":focus")).to_have_attribute("href", "catalog/catalog-pt-BR.html#concept:true-leaf/distinguish")
        page.keyboard.press("Enter")
        expect(page.locator(":focus")).to_have_id("concept:true-leaf/distinguish")
        pair = page.locator('[id="concept:true-leaf/distinguish/pair"]')
        pair.focus()
        page.keyboard.press("Space")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        expect(page.locator(":focus")).to_have_id("concept:cotyledon/inside")
        page.go_back()
        expect(page.locator(":focus")).to_have_id("concept:true-leaf/distinguish")
        page.go_back()
        expect(page.locator(":focus")).to_have_id(TERM)
        expect(page.locator(":focus")).to_have_css("outline-style", "solid")

    def test_deep_model_to_scriptless_data_and_local_source(self):
        for filename in ("index.html", "pt-BR.html"):
            with self.subTest(filename=filename):
                page = self.open(filename + "#string-model", init=NO_STATE)
                expect(page.locator(":focus")).to_have_id("string-model")
                page.locator("#string .ok-model a").press("Enter")
                expect(page.locator("#string tbody tr")).to_have_count(320)
                page.locator('a[href$="#string-model"]').press("Enter")
                expect(page.locator(":focus")).to_have_id("string-model")
                page.locator('#string a[href="#sources"]').press("Enter")
                expect(page.locator(":focus")).to_have_id("sources")
                source = page.locator('a[href$="#source:wisconsin"]')
                source.press("Enter")
                expect(page.locator(":focus")).to_have_id("source:wisconsin")
                page.go_back()
                expect(page.locator(":focus")).to_have_id("sources")
                page.go_back()
                expect(page.locator(":focus")).to_have_id("string-model")
                self.assertEqual(page.evaluate("stateAccess"), 0)
                page.context.close()

    def test_language_change_back_and_cold_reopen_within_activity(self):
        for fragment in ["interval-model", "string-worked"]:
            with self.subTest(fragment=fragment):
                page = self.open("index.html#" + fragment, init=NO_STATE)
                expect(page.locator(":focus")).to_have_id(fragment)
                page.locator('[data-switch][hreflang="pt-BR"]').press("Enter")
                page.wait_for_url(ORIGIN + "pt-BR.html#" + fragment)
                expect(page.locator(":focus")).to_have_id(fragment)
                expect(page.locator("[data-current-language] bdi")).to_have_text("Português do Brasil")
                self.assertEqual(page.evaluate("stateAccess"), 0)
                page.go_back()
                expect(page.locator(":focus")).to_have_id(fragment)
                expect(page.locator("[data-current-language] bdi")).to_have_text("English")
                page.context.close()
                fresh = self.open("pt-BR.html#" + fragment, init=NO_STATE)
                expect(fresh.locator(":focus")).to_have_id(fragment)
                self.assertEqual(fresh.evaluate("stateAccess"), 0)
                fresh.context.close()

    def test_static_language_navigation_and_arabic_table_direction(self):
        page = self.open("ar.html#" + CHECKS, scripts=False)
        expect(page.locator("html")).to_have_attribute("dir", "rtl")
        expect(page.locator("[data-current-language]")).to_contain_text("Test edition")
        expect(page.locator("[data-lab] [data-fallback=true]")).to_have_count(2)
        expect(page.locator(".ok-data")).to_have_attribute("dir", "rtl")
        expect(page.locator(".ok-data")).to_have_attribute("lang", "ar")
        record = page.locator(".ok-object:has(.ok-data)")
        for selector in ["header h2", "header p", "section h3", ".ok-prompt"]:
            expect(record.locator(selector)).to_have_attribute("lang", "ar")
            expect(record.locator(selector)).to_have_css("direction", "rtl")
        expect(record.locator(".ok-objective")).to_have_css("direction", "ltr")
        expect(record.locator(".ok-data summary")).to_have_css("direction", "ltr")
        expect(page.locator(".ok-data th[scope=col]").first).to_have_text("اليوم")
        expect(page.locator(".ok-data th[scope=col]").first.locator("bdi")).to_have_attribute("lang", "ar")
        expect(page.locator(".ok-shell > header")).to_contain_text("Controls in en for this ar view")
        link = page.locator(f'a[href="pt-BR.html#{CHECKS}"]')
        link.focus()
        page.keyboard.press("Enter")
        expect(page.locator(":focus")).to_have_id(CHECKS)
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")

    def test_keyboard_animation_pause_jump_replay_and_reduced_motion(self):
        page = self.open("index.html#string", clock=True, width=1000, init=VOICE)
        player = page.locator("#string [data-player]")
        play = player.locator("[data-play]")
        wave = player.locator('[data-frame]:visible [data-wave]')
        still = wave.get_attribute("d")
        expect(play).to_have_text("Play chapters")
        expect(player.locator('[data-voice-missing]')).to_be_visible()
        play.focus()
        page.keyboard.press("Space")
        page.clock.run_for(240)
        self.assertNotEqual(wave.get_attribute("d"), still)
        page.keyboard.press("Enter")
        paused = wave.get_attribute("d")
        page.clock.fast_forward(18000)
        self.assertEqual(wave.get_attribute("d"), paused)
        expect(play).to_have_text("Resume")
        page.keyboard.press("Space")
        page.clock.fast_forward(12000)
        expect(player.locator('[aria-current="step"]')).to_have_text("2. Change the mode")
        page.emulate_media(reduced_motion="reduce")
        page.clock.run_for(100)
        still = wave.get_attribute("d")
        page.clock.run_for(500)
        self.assertEqual(wave.get_attribute("d"), still)
        player.locator("[data-chapter]").last.focus()
        page.keyboard.press("Enter")
        expect(player.locator("[data-caption]:visible")).to_contain_text("Four times")
        page.clock.fast_forward(20000)
        expect(play).to_have_text("Play again")
        play.focus()
        page.keyboard.press("Space")
        expect(player.locator("[data-caption]:visible")).to_contain_text("half-metre")
        page.locator("#interval [data-play]").press("Enter")
        expect(play).to_have_text("Resume")

    def test_local_narration_opt_in_sync_and_failure(self):
        for filename, tag in [("pt-BR.html", "pt-BR"), ("index.html", "en-US")]:
            with self.subTest(tag=tag):
                page = self.open(filename + "#interval", init=VOICE, reduced=True)
                player = page.locator("#interval [data-player]")
                expect(player.locator("[data-narrate]")).to_be_hidden()
                page.evaluate("""tag => {
                  speechSynthesis.voices.push({lang:tag,localService:true})
                  speechSynthesis.dispatchEvent(new Event('voiceschanged'))
                }""", tag)
                player.locator("[data-narrate]").press("Space")
                self.assertEqual(page.evaluate("speechSynthesis.calls.length"), 0)
                player.locator("[data-play]").press("Enter")
                for i in range(4):
                    expected = player.locator("[data-caption]:visible").inner_text()
                    self.assertEqual(page.evaluate("speechSynthesis.cue.text"), expected)
                    self.assertEqual(page.evaluate("speechSynthesis.cue.lang"), tag)
                    self.assertTrue(page.evaluate("speechSynthesis.cue.voice.localService"))
                    self.assertEqual(player.locator("[data-transcript] li").nth(i).locator("p").first.text_content(), expected)
                    page.evaluate("speechSynthesis.end()")
                expect(player).to_have_attribute("data-state", "done")
                player.locator("[data-play]").press("Space")
                page.evaluate("speechSynthesis.cue.onerror()")
                expect(player.locator("[data-narrate]")).not_to_be_checked()
                expect(player.locator("[data-voice-failed]")).to_be_visible()
                expect(player.locator("[data-caption]:visible")).to_contain_text("cotil" if tag == "pt-BR" else "cotyl")

    def test_reflow_print_and_optional_guidance(self):
        for filename in ["index.html", "pt-BR.html", "ar.html"]:
            with self.subTest(filename=filename):
                page = self.open(filename, reduced=True)
                page.locator("details").evaluate_all("list => list.forEach(el => el.open = true)")
                for width in (320, 375, 768, 1280):
                    page.set_viewport_size({"width": width, "height": 720})
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                page.set_viewport_size({"width": 320, "height": 720})
                page.emulate_media(forced_colors="active")
                page.evaluate("document.documentElement.style.fontSize = '200%'")
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertTrue(page.locator(".ok-options label").evaluate_all(
                    "labels => labels.length === 3 && labels.every(el => el.scrollHeight <= el.clientHeight + 1)"
                ))
                page.locator("details").evaluate_all("list => list.forEach(el => el.open = false)")
                page.emulate_media(media="print")
                expect(page.locator("[data-live-controls]:visible, [data-player-controls]:visible")).to_have_count(0)
                expect(page.locator("[data-transcript] li:visible")).to_have_count(8)
                expect(page.locator("[data-solution] li:visible")).to_have_count(6)
                expect(page.locator("[data-exercise] details p:visible")).to_have_count(17)
                self.assertFalse(page.locator("form, [disabled]").count())
                page.context.close()

    def test_readable_numbers_and_full_headers_at_320_with_enlarged_text(self):
        for lang, heading in [("pt-BR", "Frequência (Hz)"), ("en", "Frequency (Hz)")]:
            with self.subTest(lang=lang):
                page = self.open("data-" + lang + ".html#string", scripts=False)
                for size in [100, 125, 150, 175, 200]:
                    page.evaluate("size => document.documentElement.style.fontSize = size + '%'", size)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    self.assertTrue(page.locator(".ok-matrix td bdi").evaluate_all("""cells =>
                      cells.length === 3 * 329 && cells.every(cell => {
                        const box = cell.getBoundingClientRect()
                        const parent = cell.parentElement.getBoundingClientRect()
                        return cell.getClientRects().length === 1 && box.left >= parent.left
                          && box.right <= parent.right && box.right <= innerWidth
                      })"""), size)
                table = page.locator("#string table").last
                expect(table.get_by_role("rowheader")).to_have_count(4)
                expect(table.get_by_role("columnheader", name=heading, exact=True)).to_have_count(1)
                page.context.close()

    def test_every_live_setting_matches_its_plot_description_and_offline_row(self):
        # Exercise the rendered controls and read back actual DOM values. No
        # access to model internals or generated application state is needed.
        for file, language in [("index.html", "en"), ("pt-BR.html", "pt-BR")]:
            with self.subTest(language=language):
                page = self.open(file, init=NO_STATE)
                rows = page.evaluate("""() => {
                  const results = []
                  function select(root, key, value) {
                    const el = root.querySelector('[data-input="' + key + '"]')
                    el.value = value
                    el.dispatchEvent(new Event('change', {bubbles:true}))
                  }
                  function observe(root) {
                    const selected = root.querySelectorAll('tbody tr[aria-current=true]')
                    if (selected.length !== 1) throw new Error('Unexpected selection')
                    const row = [...selected[0].querySelectorAll('bdi')].map(cell => cell.textContent)
                    const read = selector => root.querySelector(selector).textContent
                    if (read('svg desc') !== read('[data-description] p')) throw new Error('Description mismatch')
                    const output = read('.ok-result')
                    if (root.dataset.simulation === 'string') {
                      const frequency = row[2] + ' Hz'
                      if (frequency !== read('svg [data-value=frequency]') || !output.includes(frequency)
                        || !output.includes(row[3] + ' ms')) throw new Error('Frequency or period mismatch')
                      const nodes = root.querySelectorAll('svg circle[visibility=visible]')
                      if (nodes.length !== Number(row[0]) + 1) throw new Error('Unexpected nodes')
                    } else {
                      const point = bound => 40 + 160 * (Number(bound.replace(',', '.')) - 4)
                      const x = position => Number(root.querySelector('[data-plot=' + position + ']').getAttribute('cx'))
                      if (x('start') !== point(row[1]) || x('end') !== point(row[2])
                        || !output.includes(row[3])) throw new Error('Interval mismatch')
                    }
                    results.push(row)
                  }
                  const checks = document.querySelector('[data-simulation=interval]')
                  for (const day of [4.5, 5, 5.5]) {
                    select(checks, 'day', day)
                    for (const choice of checks.querySelectorAll('[type=radio]')) {
                      choice.click()
                      observe(checks)
                    }
                  }
                  const string = document.querySelector('[data-simulation=string]')
                  string.querySelector('.ok-adjust summary').click()
                  for (const length of [0.25, 0.5, 0.75, 1]) {
                    select(string, 'length', length)
                    for (const tension of [10, 20, 40, 80, 160]) {
                      select(string, 'tension', tension)
                      for (const density of [1, 2, 4, 8]) {
                        select(string, 'density', density)
                        for (const mode of [1, 2, 3, 4]) {
                          select(string, 'mode', mode)
                          observe(string)
                        }
                      }
                    }
                  }
                  return results
                }""")
                self.assertEqual(len(rows), 329)
                self.assertEqual(page.evaluate("stateAccess"), 0)
                page.goto(ORIGIN + f"data-{language}.html")
                offline = page.locator("tbody tr").evaluate_all(
                    "rows => rows.map(row => [...row.querySelectorAll('bdi')].map(cell => cell.textContent))"
                )
                self.assertEqual(rows, offline)
                page.context.close()

    def test_mounted_pages_navigation_and_deliberate_project_handoff(self):
        page = self.open("host.html", init=NO_STATE)
        pages = {name: self.reader.read(path, "pt-BR") for name, path in [
            ("page", STAGES), ("table", CHECKS), ("project", "project:leaf-story"), ("skill", "skill:bound-an-event"),
        ]}
        page.evaluate("""async data => {
          const {mountActivity} = await import('./activities/index.mjs')
          window.calls = []
          const onNavigate = (...args) => calls.push(['navigation',...args])
          const onProject = (...args) => calls.push(['project',...args])
          window.one = mountActivity(document.querySelector('#first'), {...data,onNavigate,onProject})
          window.two = mountActivity(document.querySelector('#second'), {...data,page:data.table,onNavigate,onProject})
        }""", pages)
        self.assertTrue(page.evaluate("(term) => one.focus(term)", TERM))
        page.keyboard.press("Space")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        self.assertEqual(page.evaluate("calls"), [["navigation", "concept:true-leaf/distinguish", {"returnTo": TERM}]])
        self.assertFalse(page.locator("#first [data-project]").count())
        page.locator("#second [data-project]").press("Enter")
        self.assertEqual(page.evaluate("calls[1]"), ["project", "project:leaf-story", {"returnTo": CHECKS}])
        page.evaluate("one.destroy(); one.destroy()")
        expect(page.locator("#first")).to_be_empty()
        expect(page.locator("#second table")).to_have_count(1)
        self.assertEqual(page.evaluate("stateAccess"), 0)

    def test_studio_failure_does_not_take_away_the_readable_project(self):
        page = self.open("host.html", init=NO_STATE)
        data = {
            "page": self.reader.read(NOTES),
            "project": self.reader.read("project:leaf-story"),
        }
        page.evaluate("""async data => {
          const {mountActivity} = await import('./activities/index.mjs')
          const onProject = () => Promise.reject(new Error('Unavailable'))
          mountActivity(document.querySelector('#first'), {...data,onProject})
          mountActivity(document.querySelector('#second'), {
            ...data, onProject() { throw new Error('Unavailable') },
            onNavigate(...args) { window.lastNavigation = args },
          })
        }""", data)
        page.locator("#first [data-project]").press("Enter")
        expect(page).to_have_url(ORIGIN + "host.html#project:leaf-story")
        page.locator("#second [data-project]").press("Enter")
        self.assertEqual(page.evaluate("lastNavigation"), ["project:leaf-story", {"returnTo": NOTES}])
        self.assertEqual(page.evaluate("stateAccess"), 0)
        expect(page.locator("#second .ok-prompt").first).to_be_visible()

    def test_example_module_teardown_and_text_only_mode(self):
        page = self.open("host.html", init=VOICE, clock=True)
        page.evaluate("""async () => {
          const {mountExampleLab} = await import('./activities/labs.mjs')
          window.exampleLab = mountExampleLab(document.querySelector('#first'), {model:'string',locale:'en'})
        }""")
        page.locator("[data-text]").press("Space")
        expect(page.locator("svg:visible")).to_have_count(0)
        page.locator("[data-play]").press("Space")
        page.clock.fast_forward(12000)
        expect(page.locator("[data-caption]:visible")).to_contain_text("second mode")
        page.evaluate("exampleLab.destroy()")
        page.clock.fast_forward(60000)
        expect(page.locator("#first")).to_be_empty()
