"""Run the exact CLI proof bytes in Chromium with all external traffic disabled."""

import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from knowledge.bundle import export
from knowledge.formats import ROOT
from knowledge.reader import Reader
from tests.support import cli, synthetic_public
from tests.test_reader import targets

ORIGIN = "https://catalog.test"
DOCUMENT = ORIGIN + "/"
MIRROR = DOCUMENT + "portable/edition/"
STATE_KEY = "open-knowledge.learner/1"


class OfflineBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = synthetic_public()
        with tempfile.TemporaryDirectory() as temp:
            catalog = Path(temp) / "fixture.json"
            catalog.write_bytes(export(cls.package))
            cls.html = cli("proof", catalog).stdout
            folder = Path(temp) / "offline"
            cli("editions", folder, "--catalog", catalog)
            cls.files = {MIRROR + f.name: f.read_bytes() for f in folder.iterdir()}
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        # An explicit empty path selects Playwright's matching browser in CI.
        executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
        cls.browser = playwright.chromium.launch(executable_path=executable, headless=True, timeout=120000)
        cls.addClassCleanup(cls.browser.close)

    def open_guest(self, target, *, corrupt=False, documents=(DOCUMENT,), detours=False, scripts=False):
        origins = []
        if corrupt:
            origins.append({
                "origin": ORIGIN,
                "localStorage": [{"name": STATE_KEY, "value": "{invalid"}],
            })
        context = self.browser.new_context(
            java_script_enabled=scripts, offline=True, viewport={"width": 320, "height": 680},
            storage_state={"cookies": [], "origins": origins},
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(60000)
        expect.set_options(timeout=30000)
        requests = []

        def respond(route):
            url = route.request.url
            if detours:
                url = re.sub(r"\?view=[1-9][0-9]*$", "", url)
            if not detours or url not in requests:
                requests.append(url)
            if url in documents:
                data = self.html if url == DOCUMENT else self.files[url]
                route.fulfill(body=data, content_type="text/html; charset=utf-8")
            else:
                route.abort()

        # Supply just the document bytes in memory. No listener, site or network required.
        page.route("**/*", respond)
        page.goto(documents[0] + "#" + target)
        expect(page.locator(":focus")).to_have_id(target)
        self.addCleanup(self.assertEqual, requests, list(documents))
        return page

    def test_direct_deep_link_even_with_absent_or_unparseable_state(self):
        for corrupt in (False, True):
            with self.subTest(corrupt=corrupt):
                page = self.open_guest("concept:true-leaf/limits", corrupt=corrupt)
                expect(page.locator(":focus")).to_have_text("What can one picture tell us?")
                self.assertIn("earlier observation", page.locator(":focus + div").inner_text())
                self.assertEqual(page.evaluate("(key) => localStorage.getItem(key)", STATE_KEY),
                                 "{invalid" if corrupt else None)
                self.assertEqual(page.locator("script, form, [disabled]").count(), 0)
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertFalse(page.context.cookies())

    def test_keyboard_definition_dive_return_and_accessible_text(self):
        page = self.open_guest("question:first-leaves/compare", detours=True)
        key = page.keyboard.press
        key("Tab")
        anchor = "question:first-leaves/compare/seed-leaf"
        expect(page.locator(":focus")).to_have_id(anchor)
        # The fragment remains selected after Tab, but only the live focus gets a ring.
        expect(page.locator(":target")).to_have_css("outline-style", "none")
        expect(page.locator(":focus")).to_have_css("outline-style", "solid")
        details = page.locator("details").first
        self.assertIn("cotyledon definition · Botany and horticulture", details.aria_snapshot())
        key("Space")
        expect(details.locator("p")).to_be_visible()
        self.assertIn("A cotyledon is a seed leaf", details.aria_snapshot())
        key("Tab")
        expect(page.locator(":focus")).to_have_accessible_name("Explore Cotyledon · Botany and horticulture")
        key("Enter")
        expect(page.locator(":focus")).to_have_id("concept:cotyledon/inside")
        expect(page.locator(":focus")).to_have_accessible_name("Before the seed opens")
        key("Tab")
        expect(page.locator(":focus")).to_have_attribute("href", "#" + anchor)
        self.assertIn("Return to cotyledon", page.locator(":focus").aria_snapshot())
        key("Enter")
        expect(page.locator(":focus")).to_have_id(anchor)
        # A new document starts with its disclosures closed. The same term still toggles.
        expect(details.locator("p")).not_to_be_visible()
        key("Enter")
        expect(details.locator("p")).to_be_visible()
        key("Space")
        expect(details.locator("p")).not_to_be_visible()
        # Alias fragments should have the same spoken context as their canonical target.
        page.goto(DOCUMENT + "#seed-leaf/inside")
        expect(page.locator(":focus")).to_have_id("seed-leaf/inside")
        expect(page.locator(":focus")).to_be_visible()
        expect(page.locator(":focus")).to_have_accessible_name("Before the seed opens")
        expect(page.locator(":focus ~ h3").first).to_have_id("concept:cotyledon/inside")

    def test_every_fragment_exists_and_root_meanings_are_accessible(self):
        page = self.open_guest("question:which-root/context")
        ids = page.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), {t for t, _ in targets(self.package)})
        links = page.locator('a[href^="#"]').evaluate_all("nodes => nodes.map(n => n.hash.slice(1))")
        self.assertTrue(links)
        self.assertFalse(set(links) - set(ids))
        for anchor, name, target in (
            ("plant", "Botany and horticulture", "concept:plant-root/functions"),
            ("algebra", "Mathematics and reasoning", "concept:polynomial-root/substitute"),
        ):
            summary = page.locator(f'summary[id="question:which-root/context/{anchor}"]')
            details = summary.locator("..")
            self.assertIn("root definition · " + name, details.aria_snapshot())
            summary.press("Enter")
            expect(details.get_by_role("link")).to_have_attribute("href", re.compile(r"^\?view=\d+#" + target + "$"))
            expect(details.get_by_role("link")).to_have_accessible_name("Explore Root · " + name)
        table = page.get_by_role("table", name="Fictional checks of one seedling, two days apart")
        expect(table.get_by_role("columnheader")).to_have_count(3)
        self.assertEqual(table.get_by_role("cell").all_inner_texts(), ["4", "2", "0", "6", "2", "1"])

    def test_keyboard_switch_preserves_level_term_and_return_in_a_nested_mirror(self):
        pt, ar, en = (MIRROR + name for name in ("catalog-pt-BR.html", "catalog-ar.html", "index.html"))
        self.assertEqual(set(self.files), {pt, ar, en, MIRROR + "catalog-es.html", MIRROR + "catalog.json"})
        level = "concept:cotyledon/inside"
        anchor = "question:first-leaves/compare/seed-leaf"
        page = self.open_guest(level, corrupt=True, documents=[pt, ar, en])
        key = page.keyboard.press
        focus = page.locator(":focus")
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        expect(focus).to_have_accessible_name("Antes de a semente se abrir")
        self.assertEqual(page.locator("time").first.inner_text(), "28/12/2026")
        self.assertIn("Duas observações em uma tabela", page.locator("nav").inner_text())
        table = page.get_by_role("table", name="Observações fictícias de uma plântula com dois dias de intervalo")
        expect(table.get_by_role("columnheader")).to_have_text(["Dia", "Cotilédones visíveis", "Folhas verdadeiras visíveis"])
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        key("Tab")
        self.assertIn("Voltar a cotilédone", focus.inner_text())
        for _ in range(2):  # Second incoming reference, then the first other language.
            key("Tab")
        expect(focus).to_have_accessible_name("العربية")
        expect(focus).to_have_attribute("hreflang", "ar")
        expect(focus).to_have_attribute("href", "catalog-ar.html#" + level)
        key("Enter")
        expect(page).to_have_url(ar + "#" + level)
        expect(focus).to_have_id(level)
        expect(focus).to_have_accessible_name("قبل أن تنفتح البذرة")
        expect(page.locator("html")).to_have_attribute("lang", "ar")
        expect(page.locator("html")).to_have_attribute("dir", "rtl")
        expect(page.locator(":focus + div")).to_have_css("direction", "rtl")
        expression = page.locator('bdi[lang="zxx"]').first
        expect(expression).to_have_text("x − 3")
        expect(expression).to_have_css("direction", "ltr")
        expect(expression).to_have_css("unicode-bidi", "isolate")
        missing = page.locator('h3[id="concept:cotyledon/investigate"]')
        self.assertIn("الترجمة غير متاحة", missing.aria_snapshot())
        self.assertIn("English", missing.aria_snapshot())
        expect(missing.locator("bdi").first).to_have_attribute("lang", "en")
        expect(missing.locator("bdi").first).to_have_css("direction", "ltr")
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        key("Tab")
        expect(focus).to_have_attribute("href", "#" + anchor)
        key("Enter")
        expect(focus).to_have_id(anchor)
        key("Space")
        key("Tab")
        expect(focus).to_have_attribute("href", re.compile(r"^\?view=\d+#" + level + "$"))
        key("Tab")
        expect(focus).to_have_accessible_name("English")
        expect(focus).to_have_attribute("href", "index.html#" + anchor)
        key("Enter")
        expect(page).to_have_url(en + "#" + anchor)
        expect(focus).to_have_id(anchor)
        self.assertIn("cotyledon definition", focus.aria_snapshot())
        self.assertEqual(page.evaluate("(key) => localStorage.getItem(key)", STATE_KEY), "{invalid")
        self.assertFalse(page.context.cookies())

    def test_optional_locale_consumer_uses_real_unicode_search_and_local_formats(self):
        # This independent adapter test enables JS. None of the reading tests do.
        context = self.browser.new_context(offline=True, timezone_id="America/Sao_Paulo")
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(60000)
        urls = []

        def respond(route):
            urls.append(route.request.url)
            if route.request.url == DOCUMENT:
                route.fulfill(body="<!doctype html><title>Locale check</title>", content_type="text/html")
            elif route.request.url == DOCUMENT + "intl.mjs":
                route.fulfill(body=(ROOT / "knowledge/intl.mjs").read_bytes(), content_type="text/javascript")
            else:
                route.abort()

        page.route("**/*", respond)
        page.goto(DOCUMENT)
        reader = Reader(self.package)
        views = [reader.read(row["id"], "pt-BR") for row in self.package["records"]]
        result = page.evaluate("""async pages => {
            const { displayFor } = await import('./intl.mjs');
            const pt = displayFor('pt-BR');
            const en = displayFor('en-US');
            const ar = displayFor('ar-EG');
            const lookup = word => pt.meanings(pages, word).map(v => v.id);
            const date = pages.find(v => v.id === 'source:nist').details.checked;
            return [pt.numberLocale, pt.dateLocale, pt.number(1234.5), pt.date(date),
                    en.number(1234.5), en.date(date), ar.number(1234.5),
                    pt.measurement(2.5, 'centimeter'), en.measurement(2.5, 'centimeter'),
                    lookup('germinacao'),
                    lookup('cotiledone'), lookup('COTILÉDONE'.normalize('NFD')),
                    lookup('folha embrionaria'), lookup('raiz')];
        }""", views)
        self.assertEqual(result, [
            "pt-BR", "pt-BR", "1.234,5", "28/12/2026", "1,234.5", "12/28/2026", "١٬٢٣٤٫٥",
            "2,5 cm", "2.5 cm", ["learning-object:seedling-stages"],
            ["concept:cotyledon"], ["concept:cotyledon"], ["concept:cotyledon"],
            ["concept:plant-root", "concept:polynomial-root"],
        ])
        self.assertEqual(urls, [DOCUMENT, DOCUMENT + "intl.mjs"])

    def test_two_explicit_keyboard_returns_to_the_exact_terms_without_scripts(self):
        start = "question:first-leaves/compare/next-leaf"
        middle = "concept:true-leaf/distinguish"
        page = self.open_guest(start, detours=True)
        key = page.keyboard.press
        focus = page.locator(":focus")
        for target in (middle, "concept:cotyledon/inside"):
            key("Space")
            key("Tab")
            key("Enter")
            expect(focus).to_have_id(target)
            if target == middle:
                key("Tab")
                expect(focus).to_have_id(middle + "/pair")
        key("Tab")  # Another passage also points to this explanation.
        for exact in (middle + "/pair", start):
            key("Tab")
            expect(focus).to_have_attribute("href", "#" + exact)
            key("Enter")
            expect(focus).to_have_id(exact)
            expect(focus).to_be_in_viewport(ratio=1)
            expect(focus).to_have_css("outline-style", "solid")
        self.assertEqual(page.locator("script").count(), 0)
        self.assertEqual(page.evaluate("localStorage.length"), 0)

    def test_nested_history_restores_visible_keyboard_focus_in_linked_editions(self):
        self.nested_history(scripts=True)

    def test_script_free_back_shows_the_target_and_never_keeps_offscreen_focus(self):
        self.nested_history(scripts=False)

    def nested_history(self, *, scripts):
        start = "question:first-leaves/compare/next-leaf"
        middle = "concept:true-leaf/distinguish"
        end = "concept:cotyledon/inside"
        documents = [MIRROR + "index.html"] if scripts else [DOCUMENT]
        page = self.open_guest(start, detours=True, documents=documents, scripts=scripts)
        key = page.keyboard.press
        focus = page.locator(":focus")

        def visible(target, back=False):
            expect(page).to_have_url(re.compile("#" + target + "$"))
            marked = page.locator(":target")
            expect(marked).to_have_id(target)
            expect(marked).to_be_in_viewport(ratio=1)
            expect(marked).to_have_css("outline-style", "solid")
            if not back or scripts:
                expect(focus).to_have_id(target)
                expect(focus).to_be_in_viewport(ratio=1)
            else:
                # A browser may omit keyboard focus on native history traversal.
                # An existing focused control must never be left offscreen.
                self.assertTrue(page.evaluate(
                    "document.activeElement === document.body || document.activeElement.matches(':target')"
                ))

        visible(start)
        for destination in (middle, end):
            key("Space")
            expect(focus.locator("..")).to_have_attribute("open", "")
            key("Tab")
            key("Enter")
            visible(destination)
            if destination == middle:
                key("Tab")
                expect(focus).to_have_id(middle + "/pair")
        page.go_back()
        visible(middle, back=True)
        if scripts:
            key("Tab")
            expect(focus).to_have_id(middle + "/pair")
        page.go_back()
        visible(start, back=True)
        if scripts:
            key("Space")
            expect(focus.locator("..")).to_have_attribute("open", "")
        self.assertEqual(page.locator("script").count(), int(scripts))
        self.assertEqual(page.evaluate("localStorage.length"), 0)

    def test_repeated_terms_have_distinct_spoken_names_context_and_destinations(self):
        from knowledge.proof import render

        package = synthetic_public()
        level = package["records"][0]["levels"][0]
        for lang, body in level["body"].items():
            body.append({"en": " Revisit the ", "es": " Compara el ", "pt-BR": " Reveja o ", "ar": " راجع "}[lang])
            body.append({**body[1], "anchor": "seed-leaf-2"})
        self.html = render(package, locale="pt-BR").encode("utf-8")
        page = self.open_guest("concept:cotyledon/inside")
        start = "question:first-leaves/compare/seed-leaf"
        for index, suffix in ((1, ""), (2, "-2")):
            anchor = start + suffix
            label = f"Ocorrência {index} de 2"
            link = page.locator(f'a[href="#{anchor}"]')
            summary = page.locator(f'summary[id="{anchor}"]')
            expect(link).to_have_accessible_name(re.compile(label))
            expect(summary).to_have_accessible_name(re.compile(label))
            self.assertIn("Reveja o" if suffix else "folha da semente", link.inner_text())
        page.locator(f'a[href="#{start}-2"]').press("Enter")
        expect(page.locator(":focus")).to_have_id(start + "-2")
        expect(page.locator(":focus")).to_be_in_viewport()
