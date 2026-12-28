"""Verify language changes against the actual inspection files and mounted labs."""

from itertools import product

from playwright.sync_api import expect

from accessibility.check_workshop import check_interval, check_mode
from activities.tests.test_workshop import CHECKS, NO_STATE, NOTES, ORIGIN, ROOT, TERM, VOICE, WorkshopCase
from knowledge.bundle import load
from knowledge.reader import Reader


def observation_pages(reader, lang):
    return {key: reader.read(target, lang) for key, target in {
        "notes": NOTES, "table": CHECKS, "skill": "skill:bound-an-event", "project": "project:leaf-story",
    }.items()}


class LanguageState(WorkshopCase):
    def test_every_setting_in_both_switch_directions_matches_data_and_independent_checks(self):
        days = list(product((4.5, 5, 5.5), range(3)))
        modes = list(product((0.25, 0.5, 0.75, 1), (10, 20, 40, 80, 160), (1, 2, 4, 8), (1, 2, 3, 4)))
        tables = {lang: observation_pages(self.reader, lang) for lang in ["en", "pt-BR"]}
        page = self.open("host.html", init=NO_STATE)
        rows = page.evaluate("""async ({days, modes, tables}) => {
          const { mountExampleLab } = await import('./activities/labs.mjs')
          const host = document.querySelector('#first')
          const rows = {en: [], 'pt-BR': []}
          for (const model of ['interval', 'string']) {
            const session = mountExampleLab(host, {model, locale:'en', example:tables.en})
            const presets = model === 'string' ? modes : days
            const keys = model === 'string' ? ['length','tension','density','mode'] : ['day','finding']
            for (const settings of presets) {
              keys.forEach((key, i) => {
                const input = host.querySelector('[data-input=' + key + ']')
                if (key === 'finding') input.querySelectorAll('input')[settings[i]].click()
                else {
                  input.value = String(settings[i])
                  input.dispatchEvent(new Event('change', {bubbles:true}))
                }
              })
              for (const lang of ['pt-BR', 'en']) {
                if (!session.setLocale(lang, tables[lang])) throw Error('Translation failed')
                const panel = host.querySelector('[data-simulation]')
                const current = panel.querySelectorAll('tbody tr[aria-current=true]')
                if (current.length !== 1 || panel.lang !== lang) throw Error('Missing translated result')
                const read = selector => panel.querySelector(selector).textContent
                if (read('svg desc') !== read('[data-description] p')) throw Error('Wrong description')
                const actual = keys.map(key => {
                  const input = panel.querySelector('[data-input=' + key + ']')
                  if (key !== 'finding') return Number(input.value)
                  return [...input.querySelectorAll('input')].findIndex(el => el.checked)
                })
                if (actual.some((value,i) => value !== settings[i])) throw Error('Input changed')
                const cells = [...current[0].querySelectorAll('bdi')].map(cell => cell.textContent)
                if (!read('.ok-result').includes(cells[3])) throw Error('Live text differs from row')
                rows[lang].push(cells)
              }
            }
            session.destroy()
          }
          return rows
        }""", {"tables": tables, "days": days, "modes": modes})
        self.assertEqual(page.evaluate("stateAccess"), 0)
        for lang in tables:
            self.assertEqual(len(rows[lang]), 329)
            for row, case in zip(rows[lang][:9], days, strict=True):
                check_interval(row, lang, *case)
            for row, case in zip(rows[lang][9:], modes, strict=True):
                check_mode(row, lang, *case)
            sheet = self.open(f"data-{lang}.html", scripts=False)
            offline = sheet.locator("tbody tr").evaluate_all(
                "rows => rows.map(row => [...row.querySelectorAll('bdi')].map(el => el.textContent))"
            )
            self.assertEqual(rows[lang], offline)
            sheet.context.close()

    def test_keyboard_both_trials_feedback_back_forward_and_explicit_reset(self):
        page = self.open("index.html#interval-model", init=NO_STATE, reduced=True)
        requests = []
        page.on("request", lambda request: requests.append(request.url))
        checks = page.locator("#interval")
        string = page.locator("#string")
        practice = checks.locator("[data-practice]")
        first, second = practice.locator("select").all()
        checks.locator("[data-input=day]").press("Home")
        page.keyboard.press("Tab")
        for _ in range(2):
            page.keyboard.press("ArrowDown")
        for choice, count in [(first, 2), (second, 3)]:
            choice.press("Home")
            for _ in range(count):
                page.keyboard.press("ArrowDown")
        practice.locator("button").press("Enter")
        expect(practice.get_by_role("status")).to_contain_text("Both instants fit")
        checks.locator("[data-description] summary").press("Space")
        string.locator("[data-text]").press("Space")
        string.locator("[data-input=length]").press("Home")
        string.locator("[data-input=mode]").press("End")
        string.locator(".ok-adjust summary").press("Enter")
        string.locator("[data-input=tension]").press("End")
        string.locator("[data-input=density]").press("Home")
        expect(string.locator(".ok-result")).to_contain_text("Up from 1,600 Hz")
        # The latest adjustment was inside the string model, even though the
        # original cold link pointed at the other model.
        page.locator('[data-switch][hreflang="pt-BR"]').press("Enter")
        expect(page).to_have_url(ORIGIN + "pt-BR.html#string-model")
        expect(page.locator(":target:focus")).to_have_id("string-model")
        expect(page.locator(":focus")).to_have_css("outline-style", "solid")
        expect(string.locator("svg:visible")).to_have_count(0)
        expect(string.locator(".ok-adjust[open]")).to_have_count(1)
        for key, value in {"length": "0.25", "mode": "4", "tension": "160", "density": "1"}.items():
            expect(string.locator(f"[data-input={key}]")).to_have_value(value)
        result = string.get_by_role("status", name="Resultado")
        expect(result).to_contain_text("3.200 Hz · 0,313 ms")
        expect(result).to_contain_text("Subiu de 1.600 Hz")
        expect(string.locator("tr[aria-current=true] bdi")).to_have_text(["4", "0,125", "3.200", "0,313"])
        expect(checks.locator("[data-description][open] p")).to_contain_text("4,5")
        expect(checks.locator("tr[aria-current=true] bdi")).to_have_text(["Folha visível", "4", "4,5", "0,5"])
        expect(first).to_have_value("4.25")
        expect(second).to_have_value("4.5")
        expect(practice.get_by_role("status")).to_contain_text("Os dois instantes cabem")
        self.assertEqual(page.evaluate("history.state"), {"edition": "pt-BR"})

        # Edit after translation. Back and Forward change the language of
        # the same experiment, without resurrecting superseded values.
        page.keyboard.press("Tab")
        expect(string.get_by_role("combobox", name="Comprimento vibrante")).to_be_focused()
        page.keyboard.press("End")
        expect(result).to_contain_text("Caiu de 3.200 Hz")
        page.go_back()
        expect(page).to_have_url(ORIGIN + "index.html#string-model")
        expect(page.locator(":target:focus")).to_have_id("string-model")
        expect(string.locator(".ok-result")).to_contain_text("800 Hz · 1.25 ms")
        expect(string.locator(".ok-result")).to_contain_text("Down from 3,200 Hz")
        self.assertEqual(page.evaluate("history.state"), {"edition": "en"})
        string.locator("[data-reset]").press("Space")
        expect(string.locator("[data-reset]")).to_be_focused()
        page.go_forward()
        expect(page.locator(":target:focus")).to_have_id("string-model")
        expect(result).to_contain_text("100 Hz · 10 ms")
        expect(string.locator("[data-value=effect]")).to_be_empty()
        expect(first).to_have_value("4.25")
        checks.locator("[data-reset]").press("Enter")
        checks.locator('.ok-languages a[hreflang="en"]').press("Enter")
        expect(page.locator(":target:focus")).to_have_id("interval-model")
        expect(checks.locator("[data-input=day]")).to_have_value("5")
        expect(checks.locator("[value=unknown]")).to_be_checked()
        expect(first).to_have_value("")
        expect(second).to_have_value("")
        expect(practice.get_by_role("status")).to_be_empty()
        self.assertEqual(requests, [])
        self.assertEqual(page.evaluate("stateAccess"), 0)
        self.assertFalse(page.context.cookies())

    def test_tabbing_through_other_sections_keeps_the_last_used_passage(self):
        page = self.open("index.html#string-model", init=NO_STATE)
        page.keyboard.press("Tab")
        expect(page.locator("[data-input=length]")).to_be_focused()
        page.keyboard.press("End")
        target = '#string .ok-languages a[hreflang="pt-BR"]'
        for _ in range(60):
            page.keyboard.press("Tab")
            if page.evaluate("selector => document.activeElement.matches(selector)", target):
                break
        expect(page.locator(target)).to_be_focused()
        expect(page.locator(target)).to_have_attribute("href", "pt-BR.html#string-model")
        page.keyboard.press("Enter")
        expect(page).to_have_url(ORIGIN + "pt-BR.html#string-model")
        expect(page.locator(":target:focus")).to_have_id("string-model")
        page.keyboard.press("Tab")
        expect(page.locator("[data-input=length]")).to_be_focused()
        expect(page.locator("[data-input=length]")).to_have_value("1")
        expect(page.locator("#string .ok-result")).to_contain_text("Caiu de 100 Hz")
        page.keyboard.press("Shift+Tab")
        expect(page.locator('#string .ok-index [hreflang="en"]')).to_be_focused()
        page.keyboard.press("Enter")
        expect(page).to_have_url(ORIGIN + "index.html#string-model")
        expect(page.locator(":target:focus")).to_have_id("string-model")
        expect(page.locator("#string .ok-result")).to_contain_text("Down from 100 Hz")

    def test_touch_from_brazil_preserves_input_open_guidance_and_cold_link_is_fresh(self):
        page = self.open("pt-BR.html", init=NO_STATE, reduced=True, touch=True, width=375)
        model = page.locator("[data-simulation=interval]")
        model.locator("[data-input=day]").select_option("5.5")
        model.locator(".ok-options label").nth(1).tap()
        model.locator("[data-assumptions] summary").tap()
        model.locator("[data-practice] select").first.select_option("5.75")
        link = page.locator('#interval .ok-languages [hreflang="en"]')
        expect(link).to_have_attribute("href", "index.html#interval-model")
        targets = page.locator("a[hreflang], [data-live-controls] select:visible, .ok-options label, [data-reset]")
        self.assertTrue(targets.evaluate_all("""els => els.length > 10 && els.every(el => {
          const box = el.getBoundingClientRect()
          return box.width >= 44 && box.height >= 44
        })"""))
        link.tap()
        expect(page).to_have_url(ORIGIN + "index.html#interval-model")
        expect(page.locator(":target:focus")).to_have_id("interval-model")
        expect(page.locator(":focus")).to_be_in_viewport()
        expect(model.locator("[data-assumptions] p").first).to_be_visible()
        expect(model.locator("tr[aria-current=true] bdi")).to_have_text(["Leaf absent", "5.5", "6", "0.5"])
        expect(model.locator("[data-plot=start]")).to_have_attribute("cx", "280")
        expect(model.locator("[data-practice] select").first).to_have_value("5.75")
        expect(model.locator("[data-practice] [role=status]")).to_be_empty()
        model.locator("[data-practice] select").last.select_option("6")
        model.locator("[data-practice] button").tap()
        page.locator('[data-switch][hreflang="pt-BR"]').tap()
        expect(page.locator(":target:focus")).to_have_id("interval-model")
        expect(model.locator("[data-practice] [role=status]")).to_contain_text("Os dois instantes cabem")
        expect(model.locator("[data-input=day]")).to_have_value("5.5")
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertEqual(page.evaluate("stateAccess"), 0)
        page.reload()
        expect(page.locator(":target:focus")).to_have_id("interval-model")
        expect(model.locator("[data-input=day]")).to_have_value("5")
        expect(model.locator("[data-practice] select").first).to_have_value("")
        expect(model.locator("[data-practice] [role=status]")).to_be_empty()

    def test_no_history_or_sibling_path_permission_is_needed(self):
        for refused in [
            "history.pushState = history.replaceState = () => {throw new Error('Blocked')}",
            "history.pushState = () => {throw new Error('No new entries')}",
            """const push = history.pushState.bind(history)
               history.pushState = (s, t, url) => {
                 if (!url.startsWith('#')) throw new Error('Path change blocked')
                 push(s, t, url)
               }""",
        ]:
            with self.subTest(refused=refused):
                page = self.open("index.html#string-model", init=NO_STATE + refused)
                length = page.locator("[data-input=length]")
                length.press("End")
                page.locator('[data-switch][hreflang="pt-BR"]').press("Enter")
                expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
                expect(page.locator(":target:focus")).to_have_id("string-model")
                expect(page.locator("#string .ok-result")).to_contain_text("Caiu de 100 Hz")
                page.locator('#interval a[href="#interval-model"]').press("Enter")
                expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
                page.locator("[data-input=day]").press("Home")
                page.locator('[data-switch][hreflang="en"]').press("Enter")
                expect(page.locator(":target:focus")).to_have_id("interval-model")
                expect(page.locator("html")).to_have_attribute("lang", "en")
                expect(page.locator("[data-input=day]")).to_have_value("4.5")
                expect(length).to_have_value("1")
                self.assertEqual(page.evaluate("stateAccess"), 0)
                page.context.close()

    def test_browser_without_gzip_warns_before_an_ordinary_language_link(self):
        page = self.open("index.html#interval-model", init=NO_STATE + "window.DecompressionStream=undefined")
        link = page.locator('[data-switch][hreflang="pt-BR"]')
        expect(link).to_have_attribute("aria-describedby", "fresh-copy")
        expect(page.locator("#fresh-copy")).to_be_visible()
        expect(page.locator("#fresh-copy")).to_contain_text("initial model settings")
        link.press("Enter")
        expect(page).to_have_url(ORIGIN + "pt-BR.html#interval-model")
        expect(page.locator(":target:focus")).to_have_id("interval-model")
        expect(page.locator("#fresh-copy")).to_contain_text("valores iniciais dos modelos")
        expect(page.locator("[data-input=day]")).to_be_visible()

    def test_open_definition_and_adjustment_survive_contextual_switch_and_back(self):
        page = self.open("pt-BR.html", init=NO_STATE)
        page.locator("[data-input=length]").press("End")
        term = page.locator(".ok-term summary")
        term.press("Space")
        link = page.locator('.ok-record:has(.ok-term) .ok-languages a[hreflang="en"]')
        expect(link).to_have_attribute("href", "index.html#" + TERM)
        link.press("Enter")
        expect(page).to_have_url(ORIGIN + "index.html#" + TERM)
        expect(page.locator(":target:focus")).to_have_id(TERM)
        expect(page.locator(".ok-term[open] a")).to_be_visible()
        expect(page.locator("#string .ok-result")).to_contain_text("Down from 100 Hz")
        page.go_back()
        expect(page).to_have_url(ORIGIN + "pt-BR.html#" + TERM)
        expect(page.locator(":target:focus")).to_have_id(TERM)
        expect(page.locator(".ok-term[open] a")).to_be_visible()
        expect(page.locator("#string .ok-result")).to_contain_text("Caiu de 100 Hz")

    def test_switch_after_scrolling_to_notebook_table_and_project_hint(self):
        page = self.open("index.html#string-model", init=NO_STATE)
        page.locator("[data-input=length]").press("End")
        text_only = page.locator("#interval [data-text]")
        notebook = page.locator("[data-notebook] summary")
        rows = page.locator(".ok-record .ok-data summary")
        hint = page.locator(".ok-record .ok-project details summary").first
        to_pt = page.locator('[data-switch][hreflang="pt-BR"]')
        to_en = page.locator('[data-switch][hreflang="en"]')
        text_only.press("Space")
        expect(to_pt).to_have_attribute("href", "pt-BR.html#interval")
        notebook.press("Space")
        to_pt.press("Enter")
        expect(page.locator(":target:focus")).to_have_id("interval")
        expect(text_only).to_be_checked()
        expect(notebook.locator("..")).to_have_attribute("open", "")
        rows.press("Enter")
        to_en.press("Enter")
        expect(page.locator(":target:focus")).to_have_id(CHECKS)
        expect(rows.locator("..")).to_have_attribute("open", "")
        hint.press("Space")
        to_pt.press("Enter")
        expect(page.locator(":target:focus")).to_have_id("project:leaf-story")
        expect(hint.locator("..")).to_have_attribute("open", "")
        expect(rows.locator("..")).to_have_attribute("open", "")
        expect(page.locator("[data-input=length]")).to_have_value("1")
        expect(page.locator("#string .ok-result")).to_contain_text("Caiu de 100 Hz")
        self.assertEqual(page.evaluate("stateAccess"), 0)

    def test_chapter_stays_selected_without_autoplay_or_transferring_voice_opt_in(self):
        page = self.open("index.html#string-chapters", init=VOICE + NO_STATE, clock=True)
        player = page.locator("#string [data-player]")
        page.evaluate("""() => {
          speechSynthesis.voices = ['en', 'pt-BR'].map(lang => ({lang,localService:true}))
          speechSynthesis.dispatchEvent(new Event('voiceschanged'))
        }""")
        player.locator("[data-transcript] summary").press("Space")
        player.locator("[data-chapter]").nth(2).press("Enter")
        player.locator("[data-narrate]").press("Space")
        player.locator("[data-play]").press("Space")
        self.assertTrue(page.evaluate("speechSynthesis.speaking"))
        page.locator('[data-switch][hreflang="pt-BR"]').press("Enter")
        expect(page.locator(":target:focus")).to_have_id("string-chapters")
        page.clock.fast_forward(60000)
        expect(player.locator("[data-chapter]").nth(2)).to_have_attribute("aria-current", "step")
        expect(player.locator("[data-transcript] li").nth(2)).to_be_visible()
        expect(player.locator("[data-narrate]")).not_to_be_checked()
        expect(player).to_have_attribute("data-state", "start")
        self.assertEqual(page.evaluate("[speechSynthesis.speaking,speechSynthesis.calls.length]"), [False, 1])

    def test_mounted_labs_preserve_focused_controls_and_reject_other_sources(self):
        page = self.open("host.html", init=NO_STATE)
        tables = {lang: observation_pages(self.reader, lang) for lang in ["en", "pt-BR"]}
        page.evaluate("""async example => {
          const { mountExampleLab } = await import('./activities/labs.mjs')
          window.checks = mountExampleLab(document.querySelector('#first'), {model:'interval',locale:'en',example})
          window.string = mountExampleLab(document.querySelector('#second'), {model:'string',locale:'en'})
        }""", tables["en"])
        length = page.locator("[data-input=length]")
        length.press("End")
        self.assertTrue(page.evaluate("string.setLocale('pt-BR')"))
        expect(length).to_be_focused()
        expect(length).to_have_value("1")
        expect(page.locator("#second .ok-result")).to_contain_text("Caiu de 100 Hz")
        page.locator("[data-input=day]").press("End")
        page.keyboard.press("Tab")
        page.keyboard.press("ArrowDown")
        self.assertFalse(page.evaluate("example => checks.setLocale('pt-BR',example)", tables["en"]))
        self.assertTrue(page.evaluate("example => checks.setLocale('pt-BR',example)", tables["pt-BR"]))
        expect(page.locator("[value=absent]")).to_be_focused()
        expect(page.locator("[value=absent]")).to_be_checked()
        expect(page.locator("#first tr[aria-current=true] bdi")).to_have_text(["Folha ausente", "5,5", "6", "0,5"])
        # The integrated pilot is a separate draft. Its table can mount
        # through v1, but matching numeric cells cannot authorize the lab.
        pilot = Reader(load(ROOT / "content" / "pilot"), preview=True)
        for lang in ("en", "pt-BR"):
            example = observation_pages(pilot, lang)
            message = page.evaluate("""async ({lang, example}) => {
              try { checks.setLocale(lang, example) } catch (error) { return error.message }
            }""", {"lang": lang, "example": example})
            self.assertIn("revision-1", message)
            expect(page.locator("[value=absent]")).to_be_focused()
            expect(page.locator("[data-input=day]")).to_have_value("5.5")
            page.evaluate("""async ({lang, example}) => {
              const { mountActivity } = await import('./activities/index.mjs')
              string.destroy()
              window.card?.destroy()
              window.card = mountActivity(document.querySelector('#second'), {
                page:example.table, skill:example.skill, project:example.project, locale:lang
              })
            }""", {"lang": lang, "example": example})
            rep = example["table"]["details"]["representation"]
            table = page.locator("#second table")
            expect(table.locator("caption bdi")).to_have_text(rep["caption"]["text"])
            expect(table.locator("th[scope=col] bdi")).to_have_text([item["text"] for item in rep["columns"]])
            expect(table.locator("tbody bdi")).to_have_text(["4", "2", "0", "6", "2", "1"])
            expect(page.locator("#second [data-project]")).to_have_attribute("data-target", "project:leaf-story")
            expect(page.locator("#second [data-lab]")).to_have_count(0)
        page.evaluate("checks.destroy(); card.destroy()")
        self.assertFalse(page.evaluate("string.setLocale('en')"))
        self.assertEqual(page.evaluate("stateAccess"), 0)
