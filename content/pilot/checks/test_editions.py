"""Use the ordinary author CLI and inspect its real draft output offline."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from playwright.sync_api import expect, sync_playwright

from content.pilot.checks.coverage_proposal import PILOT
from knowledge import bundle
from knowledge.formats import ROOT, decode
from knowledge.proof import STRINGS

# Large offline inspection pages can take minutes on the shared cloud CPU.
# Keep the full content for all interactions. Timings are reported separately.
BROWSER_TIMEOUT_MS = 300_000
MIRROR = "https://pilot.test/mirror/"
FILENAMES = {"en": "index.html", "pt-BR": "catalog-pt-BR.html"}


def cli(*args, check=True):
    return subprocess.run([sys.executable, "-B", "-m", "knowledge", *args], cwd=ROOT,
                          check=check, capture_output=True)


class EditionChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(PILOT)
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "editions"
            cli("editions", folder, "--catalog", PILOT)
            cls.files = {f.name: f.read_bytes() for f in folder.iterdir()}
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
        cls.browser = playwright.chromium.launch(executable_path=executable, headless=True, timeout=BROWSER_TIMEOUT_MS)
        cls.addClassCleanup(cls.browser.close)

    def test_author_output_and_normal_guest_boundary(self):
        self.assertEqual(set(self.files), {*FILENAMES.values(), "catalog.json"})
        self.assertEqual(self.files["catalog.json"], bundle.export(self.catalog))
        args = ("read", "question:first-leaves/compare/next-leaf", "--catalog", PILOT, "--locale", "pt-BR")
        guest = cli(*args, check=False)
        self.assertNotEqual(guest.returncode, 0)
        self.assertIn(b"unpublished catalog", guest.stderr)
        author = decode(cli(*args, "--preview").stdout)
        self.assertEqual((author["target"], author["mode"], author["label"]["lang"]),
                         (args[1], "draft", "pt-BR"))

    def open_draft(self, fragment, locale="en", *, scripts=False, touch=False, width=320):
        context = self.browser.new_context(java_script_enabled=scripts, offline=True, has_touch=touch,
                                           reduced_motion="reduce", viewport={"width": width, "height": 680})
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(BROWSER_TIMEOUT_MS)
        expect.set_options(timeout=BROWSER_TIMEOUT_MS)
        unexpected = []

        def respond(route):
            url = re.sub(r"\?view=[1-9][0-9]*$", "", route.request.url)
            for file in FILENAMES.values():
                if url == MIRROR + file:
                    route.fulfill(body=self.files[file], content_type="text/html; charset=utf-8")
                    return
            unexpected.append(url)
            route.abort()

        self.addCleanup(self.assertFalse, unexpected)
        page.route("**/*", respond)
        page.goto(MIRROR + FILENAMES[locale] + "#" + fragment)
        expect(page.locator(":focus")).to_have_id(fragment)
        expect(page.locator("header strong")).to_have_text(STRINGS["preview"][locale])
        return page

    def test_both_offline_editions_at_narrow_width(self):
        expected = set()
        sources = []
        for row in self.catalog["records"]:
            if "url" in row:
                sources.append(row["url"])
            for name in (row["id"], *row.get("aliases", [])):
                expected.add(name)
                for level in row.get("levels", []):
                    path = name + "/" + level["id"]
                    expected.add(path)
                    for run in level["body"][row["sourceLocale"]]:
                        if isinstance(run, dict) and "anchor" in run:
                            expected.add(path + "/" + run["anchor"])
        self.assertEqual(len(expected), 620)
        for lang in FILENAMES:
            with self.subTest(locale=lang):
                page = self.open_draft("learning-object:stage-data", lang)
                expect(page.locator("html")).to_have_attribute("lang", lang)
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertFalse(page.context.cookies())
                self.assertEqual(page.evaluate("localStorage.length"), 0)
                self.assertEqual(page.locator(".fallback, form, [disabled]").count(), 0)
                ids = page.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(set(ids), expected)
                # Publisher PDF fragments are page references, not internal route IDs.
                targets = page.locator("a[href*='#']").evaluate_all(
                    "nodes => nodes.filter(n => n.origin === location.origin).map(n => n.hash.slice(1))")
                self.assertTrue(targets)
                self.assertFalse(set(targets) - set(ids))
                self.assertEqual(page.locator("summary[id]").count(), 150)
                remote = page.locator('a[rel="noreferrer"][href^="https://"]').evaluate_all(
                    "nodes => nodes.map(n => n.getAttribute('href'))")
                self.assertCountEqual(remote, sources)
                for row in self.catalog["records"]:
                    if row["id"] == "source:esoil":
                        article = page.locator('h2[id="source:esoil"]').locator("..")
                        expect(article).to_contain_text(row["summary"][lang])
                    if row["id"] in {
                        "question:higher-note", "question:more-mass",
                        "learning-object:stage-cards", "learning-object:stage-data",
                        "learning-object:signal-sketch", "learning-object:signal-map",
                        "learning-object:tone-cards", "learning-object:tone-data",
                    }:
                        for level in row["levels"]:
                            target = row["id"] + "/" + level["id"]
                            body = page.locator(f'h3[id="{target}"] + div')
                            for run in level["body"][lang]:
                                if isinstance(run, str) and run.strip():
                                    expect(body).to_contain_text(run.strip())
                    rep = row.get("representation", {})
                    if rep.get("kind") == "table":
                        article = page.locator(f'h2[id="{row["id"]}"]').locator("..")
                        table = article.locator("table")
                        expect(table).to_have_accessible_name(rep["caption"][lang])
                        expect(table.locator('th[scope="col"]')).to_have_text([c[lang] for c in rep["columns"]])
                        expect(table.locator("td")).to_have_text([v for cells in rep["rows"] for v in cells])

    def test_keyboard_nested_definitions_and_two_explicit_returns(self):
        start = "question:first-leaves/compare/next-leaf"
        middle = "concept:true-leaf/distinguish"
        end = "concept:cotyledon/inside"
        page = self.open_draft(start)
        focus = page.locator(":focus")
        key = page.keyboard.press
        for anchor, destination in [(start, middle), (middle + "/pair", end)]:
            expect(focus).to_have_id(anchor)
            key("Space")
            expect(focus.locator("..").locator("p")).to_be_visible()
            key("Tab")
            expect(focus).to_have_attribute("href", re.compile(r"^\?view=\d+#" + destination + "$"))
            key("Enter")
            expect(focus).to_have_id(destination)
            if destination == middle:
                key("Tab")
        for anchor in (middle + "/pair", start):
            for _ in range(22):
                key("Tab")
                if focus.get_attribute("href") == "#" + anchor:
                    break
            expect(focus).to_have_attribute("href", "#" + anchor)
            key("Enter")
            expect(focus).to_have_id(anchor)

    def test_switch_language_at_a_music_term_and_continue(self):
        anchor = "question:two-voices/notice/quality"
        page = self.open_draft(anchor, scripts=True, width=1024)
        focus = page.locator(":focus")
        key = page.keyboard.press
        key("Space")
        key("Tab")
        key("Tab")
        expect(focus).to_have_attribute("hreflang", "pt-BR")
        key("Enter")
        expect(page).to_have_url(MIRROR + FILENAMES["pt-BR"] + "#" + anchor)
        expect(focus).to_have_id(anchor)
        expect(focus).to_contain_text("timbre")
        key("Space")
        key("Tab")
        key("Enter")
        expect(focus).to_have_id("concept:timbre/idea")
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        page.go_back()
        expect(focus).to_have_id(anchor)

    def test_touch_the_flight_rule_and_trace_a_claim_without_opening_the_publisher(self):
        anchor = "question:draw-a-flight/compare/rule"
        page = self.open_draft(anchor, "pt-BR", touch=True)
        summary = page.locator(f'summary[id="{anchor}"]')
        summary.tap()
        summary.locator("..").locator('a[href^="?view="]').tap()
        expect(page.locator(":focus")).to_have_id("concept:interpolation/deeper")
        expect(page.locator(":focus + div")).to_contain_text("A + p × (B − A)")
        page.goto(MIRROR + FILENAMES["pt-BR"] + "#question:more-mass")
        for target in ("claim:barley-mass", "source:esoil"):
            page.locator("h2:focus").locator("..").locator(f'a[href="#{target}"]').first.tap()
            expect(page.locator(":focus")).to_have_id(target)
        link = page.locator("h2:focus").locator("..").locator('a[rel="noreferrer"]')
        expect(link).to_have_attribute("href", "https://pubmed.ncbi.nlm.nih.gov/38147542/")
        self.assertEqual(page.evaluate("localStorage.length"), 0)
