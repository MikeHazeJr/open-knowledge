"""Mount real, resolved starter cards on the M4 component in an offline test host."""

from importlib import import_module
from pathlib import Path
from unittest import TestCase

from playwright.sync_api import Expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, launch, surface
from knowledge import bundle
from knowledge.formats import ROOT
from knowledge.reader import Reader

STARTER = Path(__file__).resolve().parents[1]
wrapped_numbers = import_module("content.starter.math-physical-theory.checks.typography").wrapped_numbers
ASSETS = ("index.mjs", "html.mjs", "objects.mjs", "interval.mjs", "strings.mjs", "activities.css")
HOST = b"""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<link rel=stylesheet href="activities.css"><main></main></html>"""
MOUNT = """async options => {
    const {mountActivity} = await import('./index.mjs');
    document.documentElement.lang = options.locale;
    window.visits = [];
    options.onNavigate = (id, state) => window.visits.push([id, state.returnTo]);
    window.card = mountActivity(document.querySelector('main'), options);
    return window.card.focus();
}"""
expect = Expect()
expect.set_options(timeout=60_000)


class ActivityCards(TestCase):
    @classmethod
    def setUpClass(cls):
        book = bundle.load(STARTER)
        cls.reader = Reader(book, preview=True)
        cls.projects = {item: row["id"] for row in book["records"] for item in row.get("uses", [])}
        cls.files = {name: (ROOT / "activities" / name).read_bytes() for name in ASSETS}
        cls.files["local.html"] = HOST
        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = launch(driver)
        cls.addClassCleanup(cls.browser.close)

    def check_edition(self, lang):
        self.assertEqual(len(self.projects), 8)
        local = LocalFiles(self.browser, self.files, scripts=True, touch=True)
        self.addCleanup(local.close)
        local.block_storage()
        local.page.set_default_timeout(60_000)
        for key, project_id in self.projects.items():
            with self.subTest(lang=lang, card=key):
                # A fresh document also resets the user stylesheet.
                page = local.open("local.html")
                obj = self.reader.read(key, lang)
                project = self.reader.read(project_id, lang)
                skill = self.reader.read(obj["details"]["objective"], lang)
                self.assertTrue(page.evaluate(MOUNT, dict(page=obj, project=project, skill=skill, locale=lang)))
                card = page.locator("article.ok-activity")
                expect(card).to_have_attribute("lang", lang)
                expect(card.locator("h2:focus bdi")).to_have_text(obj["label"]["text"])
                expect(card.locator(".ok-kicker")).to_contain_text(
                    "Rascunho para revisão" if lang == "pt-BR" else "Draft for review")
                if obj["label"]["method"] == "machine":
                    expect(card.locator("header .ok-note")).to_be_visible()
                self.assertEqual(card.locator("[data-fallback], form, [disabled]").count(), 0)
                expect(card.locator(".ok-objective")).to_contain_text(skill["details"]["criterion"]["text"])
                expect(card.locator(".ok-project h3").first).to_contain_text(project["label"]["text"])
                for level in obj["levels"] + project["levels"]:
                    title = f'h3[data-passage="{level["target"]}"]'
                    expect(card.locator(title + " > bdi")).to_have_text(level["label"]["text"])
                    prompt = card.locator(title + " + .ok-prompt")
                    expect(prompt).to_have_attribute("lang", lang)
                    for run in level["body"]:
                        expect(prompt).to_contain_text(run.strip() if isinstance(run, str) else run["text"])
                for i, hint in enumerate(project["details"]["hints"]):
                    disclosure = card.locator(".ok-project > details").nth(i)
                    disclosure.locator("summary").tap()
                    expect(disclosure.locator("p bdi")).to_be_visible()
                    expect(disclosure.locator("p bdi")).to_have_text(hint["text"])
                rep = obj["details"]["representation"]
                if rep["kind"] == "table":
                    self.check_text_rows(card, rep, lang)
                else:
                    expect(card.locator("table")).to_have_count(0)
                term, = [r for level in obj["levels"] for r in level["body"] if isinstance(r, dict)]
                self.assertTrue(page.evaluate("id => card.focus(id)", term["returnTo"]))
                page.keyboard.press("Space")
                opened = card.locator(".ok-term[open] > div")
                expect(opened.locator(":scope > bdi")).to_have_text(term["definition"]["text"])
                page.keyboard.press("Tab")
                expect(card.locator("a:focus")).to_have_attribute("data-target", term["target"])
                page.keyboard.press("Enter")
                card.locator(".ok-objective a").tap()
                card.locator("a[data-project]").tap()
                self.assertEqual(page.evaluate("visits"), [
                    [term["target"], term["returnTo"]], [skill["id"], key], [project_id, key],
                ])
                for enlarged in (False, True):
                    if enlarged:
                        enlarge(page)
                        # Chromium keeps the same active element across a style change.
                        # Test real movement from there, including the next keyboard stop.
                        expect(card.locator("h3:focus")).to_have_attribute("data-passage", key + "/feedback")
                        page.keyboard.press("Tab")
                        expect(card.locator("a:focus")).to_have_attribute("data-target", skill["id"])
                        surface(page, root="article", focus=True, inline=".ok-term > summary")
                    self.assertTrue(page.evaluate("id => card.focus(id)", key + "/feedback"))
                    surface(page, root="article", focus=True, inline=".ok-term > summary")
                    self.assertEqual(wrapped_numbers(card), [])
                page.evaluate("card.destroy()")
                expect(card).to_have_count(0)
                self.assertFalse(page.context.cookies())

    def check_text_rows(self, card, rep, lang):
        columns = [item["text"] for item in rep["columns"]]
        table = card.locator("table")
        expect(table).to_have_accessible_name(rep["caption"]["text"])
        expect(table.locator("th[scope=col] bdi")).to_have_text(columns)
        expect(table.locator("th[scope=row]")).to_have_text([row[0] for row in rep["rows"]])
        expect(table.locator("td")).to_have_text([cell for row in rep["rows"] for cell in row[1:]])
        switch = card.locator(".ok-data summary")
        expect(switch).to_have_text("Ler cada linha em texto" if lang == "pt-BR" else "Read each row as text")
        switch.tap()
        rows = card.locator(".ok-data details p")
        expect(rows).to_have_count(len(rep["rows"]))
        for index, values in enumerate(rep["rows"]):
            row = rows.nth(index)
            expect(row).to_be_visible()
            expect(row.locator("bdi")).to_have_text([s for pair in zip(columns, values) for s in pair])

    def test_brazilian_portuguese(self):
        self.check_edition("pt-BR")

    def test_english(self):
        self.check_edition("en")
