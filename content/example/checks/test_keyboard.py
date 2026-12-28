"""Check the same vocabulary occurrence on the two offline draft pages."""

from unittest import TestCase

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, launch
from knowledge import bundle
from offline.package import build

TERM = "learning-object:seedling-stages/compare/folha"
DEFINITION = "concept:true-leaf/distinguish"


class BilingualBrowser(TestCase):
    def test_keyboard_switch_dive_and_return_without_scripts(self):
        draft = bundle.load(bundle.EXAMPLE / "bilingual")
        edition = build(draft, preview=True, previous=bundle.load())
        with sync_playwright() as runner:
            browser = launch(runner)
            try:
                local = LocalFiles(browser, edition.files, width=320, scripts=False)
                try:
                    self.check_passage(local)
                finally:
                    local.close()
            finally:
                browser.close()

    def check_passage(self, local):
        page = local.open("index.html", TERM)
        key, focus = page.keyboard.press, page.locator(":focus")
        for lang, other, text, height in (
            ("en", "pt-BR", "true leaf", "2.5 cm"),
            ("pt-BR", "en", "folha verdadeira", "2,5 cm"),
        ):
            expect(page.locator("html")).to_have_attribute("lang", lang)
            expect(page.locator("main .fallback")).to_have_count(0)
            expect(focus).to_have_id(TERM)
            expect(focus).to_be_in_viewport()
            self.assertIn(text, focus.aria_snapshot())
            expect(focus.locator("../..")).to_have_attribute("lang", lang)
            expect(focus.locator("../..")).to_contain_text(height)

            key("Space")
            key("Tab")
            self.assertTrue(focus.get_attribute("href").endswith("#" + DEFINITION))
            key("Enter")
            expect(focus).to_have_id(DEFINITION)
            page.locator(f'a[href="#{TERM}"]').press("Enter")
            expect(focus).to_have_id(TERM)

            if not focus.locator("..").evaluate("details => details.open"):
                key("Space")
            # The definition link comes first, followed by the other three editions.
            for _ in range(4):
                key("Tab")
                if focus.get_attribute("hreflang") == other:
                    break
            expect(focus).to_have_attribute("hreflang", other)
            key("Enter")
            expect(page.locator("html")).to_have_attribute("lang", other)
            expect(focus).to_have_id(TERM)
            expect(focus).to_be_in_viewport()
        self.assertFalse(local.context.cookies())
