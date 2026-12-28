"""The demonstration exercises real controls and data. It confers no lesson approval."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, launch, surface, visible_parts
from accessibility.fixtures import cli
from accessibility.publication import check_rendered, required_parts
from accessibility.simulation import VALUES, WORDS
from knowledge.formats import Invalid


class SimulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.html"
            cli("accessibility.simulation", path)
            cls.files = {"example.html": path.read_bytes()}
            cli("accessibility.simulation", path, success=False)
            if path.read_bytes() != cls.files["example.html"]:
                raise AssertionError("the CLI replaced an existing fixture")
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = launch(playwright)
        cls.addClassCleanup(cls.browser.close)

    def open(self, *, scripts=True):
        local = LocalFiles(self.browser, self.files, touch=True, scripts=scripts)
        self.addCleanup(local.close)
        page = local.open("example.html", "grid")
        expect(page.locator(":focus")).to_have_id("grid")
        return page

    def assert_parts(self, page, lang):
        panel = page.locator("[data-panel]:visible")
        expect(panel).to_have_count(1)
        expect(page.locator("html")).to_have_attribute("lang", lang)
        expect(panel.locator(".language strong")).to_have_text(WORDS[lang]["name"])
        expect(page.locator("nav [aria-pressed=true]")).to_have_text(WORDS[lang]["name"])
        inventory = required_parts(navigation=["language"], examples=["start"], figures=["grid"],
                                   simulations=["grid"], separate_model_text=True)
        check_rendered(inventory, visible_parts(panel), locale=lang,
                       selected=page.locator("nav [aria-pressed=true]").get_attribute("lang"),
                       destination="grid", actual_destination=page.evaluate("location.hash.slice(1)"))
        return panel

    def test_all_states_have_exact_text_graphic_and_table_in_both_languages(self):
        page = self.open()
        for lang in ("en", "pt-BR"):
            page.locator(f'button[data-lang="{lang}"]').tap()
            panel = self.assert_parts(page, lang)
            for rows in VALUES:
                panel.get_by_label(WORDS[lang]["rows"], exact=True).select_option(str(rows))
                for cols in VALUES:
                    panel.get_by_label(WORDS[lang]["columns"], exact=True).select_option(str(cols))
                    # Independently count individual cells instead of repeating the model formula.
                    count = sum(1 for _ in range(rows) for _ in range(cols))
                    actual = panel.evaluate("""el => [
                        el.querySelector('output').innerText,
                        el.querySelectorAll('.tiles span').length,
                        el.querySelector('[aria-current]').innerText,
                        el.querySelector('[aria-current]').dataset.pair,
                    ]""")
                    self.assertEqual(actual, [WORDS[lang]["result"].format(rows=rows, cols=cols, count=count),
                                              count, str(count), f"{rows}-{cols}"])
            expect(panel.get_by_role("status")).to_have_attribute("aria-live", "polite")
            expect(panel.get_by_role("status")).to_have_attribute("aria-atomic", "true")
            expect(panel.get_by_role("table")).to_have_accessible_name(WORDS[lang]["table"])
            expect(panel.locator(".tiles")).to_have_attribute("aria-hidden", "true")
            surface(page, targets="select, button", graphics=".tiles span")
        enlarge(page)
        surface(page, targets="select, button", graphics=".tiles span")
        self.assertEqual(page.evaluate("localStorage.length + sessionStorage.length"), 0)

    def test_keyboard_language_switch_keeps_state_and_touch_resets(self):
        page = self.open()
        key = page.keyboard.press
        for _ in range(3):
            key("Tab")
        expect(page.locator(":focus")).to_have_accessible_name("Columns")
        key("ArrowDown")
        expect(page.locator("output:visible")).to_have_text("4 columns and 2 rows make 8 squares.")
        key("Tab")
        expect(page.locator(":focus")).to_have_accessible_name("Rows")
        key("ArrowDown")
        expect(page.locator("output:visible")).to_have_text("4 columns and 3 rows make 12 squares.")
        key("Shift+Tab")
        key("Shift+Tab")
        expect(page.locator(":focus")).to_have_accessible_name("Português do Brasil")
        key("Enter")
        panel = self.assert_parts(page, "pt-BR")
        expect(page.locator(":focus")).to_have_accessible_name("Português do Brasil")
        expect(panel.get_by_role("status")).to_have_text("4 colunas e 3 linhas formam 12 quadrados.")
        surface(page, targets="select, button", focus=True)
        panel.get_by_role("button", name="Recomeçar").tap()
        expect(panel.get_by_role("status")).to_have_text("3 colunas e 2 linhas formam 6 quadrados.")
        # A stale caption in a different language cannot count as a complete rendered view.
        panel.locator("figcaption").evaluate("n => n.lang = 'en'")
        with self.assertRaisesRegex(Invalid, "figure/grid/caption"):
            self.assert_parts(page, "pt-BR")
        panel.locator("figcaption").evaluate("n => n.remove()")
        with self.assertRaisesRegex(Invalid, "figure/grid/caption: missing text"):
            self.assert_parts(page, "pt-BR")

    def test_script_free_data_covers_every_pair_without_hidden_controls(self):
        page = self.open(scripts=False)
        expect(page.get_by_role("button")).to_have_count(0)
        expect(page.get_by_role("combobox")).to_have_count(0)
        expect(page.get_by_role("table")).to_have_count(2)
        for lang in ("en", "pt-BR"):
            panel = page.locator(f'[data-panel="{lang}"]')
            expect(panel.get_by_role("cell")).to_have_text([str(a * b) for a in VALUES for b in VALUES])
            expect(panel.locator("figcaption")).to_be_visible()
            expect(panel.locator("figure p")).to_be_visible()
        surface(page, graphics=".tiles span")
