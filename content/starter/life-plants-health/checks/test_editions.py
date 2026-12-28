"""Exercise ordinary author editions in an offline Chromium context."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from playwright.sync_api import expect, sync_playwright

from knowledge import bundle
from knowledge.formats import ROOT, decode
from knowledge.proof import STRINGS

STARTER = Path(__file__).resolve().parents[1]
HOST = "https://starter.test/"
FILES = {"en": "index.html", "pt-BR": "catalog-pt-BR.html"}
TIMEOUT = 300_000


def knowledge(*args, check=True):
    return subprocess.run([sys.executable, "-B", "-m", "knowledge", *args, "--catalog", STARTER],
                          cwd=ROOT, check=check, capture_output=True)


class EditionChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(STARTER)
        with TemporaryDirectory() as directory:
            out = Path(directory) / "editions"
            knowledge("editions", out)
            cls.files = {p.name: p.read_bytes() for p in out.iterdir()}
        manager = sync_playwright().start()
        cls.addClassCleanup(manager.stop)
        chromium = os.environ.get("CHROMIUM_PATH") or shutil.which("chromium")
        cls.browser = manager.chromium.launch(headless=True, executable_path=chromium, timeout=TIMEOUT)
        cls.addClassCleanup(cls.browser.close)

    def open(self, target, locale, *, touch=False):
        context = self.browser.new_context(offline=True, has_touch=touch, java_script_enabled=False,
                                           viewport={"width": 320, "height": 680}, reduced_motion="reduce")
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(TIMEOUT)
        unexpected = []

        def serve(route):
            request = re.sub(r"\?view=[1-9][0-9]*$", "", route.request.url)
            for filename in FILES.values():
                if request == HOST + filename:
                    route.fulfill(body=self.files[filename], content_type="text/html; charset=utf-8")
                    return
            unexpected.append(request)
            route.abort()

        self.addCleanup(self.assertFalse, unexpected)
        page.route("**/*", serve)
        page.goto(HOST + FILES[locale] + "#" + target)
        expect(page.locator(":focus")).to_have_id(target, timeout=TIMEOUT)
        expect(page.locator("header strong")).to_have_text(STRINGS["preview"][locale], timeout=TIMEOUT)
        return page

    def test_guest_and_explicit_editorial_access(self):
        self.assertEqual(set(self.files), {"catalog.json", *FILES.values()})
        self.assertEqual(self.files["catalog.json"], bundle.export(self.catalog))
        target = "question:lph-sun/count/dots"
        guest = knowledge("read", target, "--locale", "pt-BR", check=False)
        self.assertEqual((guest.returncode, guest.stdout), (1, b""))
        self.assertIn(b"unpublished catalog", guest.stderr)
        draft = decode(knowledge("read", target, "--locale", "pt-BR", "--preview").stdout)
        self.assertEqual((draft["mode"], draft["target"], draft["label"]["lang"]), ("draft", target, "pt-BR"))

    def test_each_address_body_caption_and_numeric_table_at_320px(self):
        for lang in FILES:
            with self.subTest(locale=lang):
                addresses, expected, citations = set(), {}, []
                page = self.open("learning-object:lph-poll-table", lang)
                expect(page.locator("html")).to_have_attribute("lang", lang, timeout=TIMEOUT)
                self.assertFalse(page.context.cookies())
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertEqual(page.evaluate("localStorage.length + sessionStorage.length"), 0)
                self.assertEqual(page.locator(".fallback, form, [disabled]").count(), 0)
                for record in self.catalog["records"]:
                    key = record["id"]
                    addresses.add(key)
                    if "url" in record:
                        citations.append(record["url"])
                    for level in record.get("levels", []):
                        path = key + "/" + level["id"]
                        addresses.add(path)
                        runs = level["body"][lang]
                        expected[path] = "".join(r if isinstance(r, str) else r["text"] for r in runs)
                        for run in runs:
                            if isinstance(run, dict):
                                addresses.add(path + "/" + run["anchor"])
                    rep = record.get("representation", {})
                    if rep.get("kind") == "table":
                        article = page.locator(f'h2[id="{key}"]').locator("..")
                        table = article.locator("table")
                        expect(table).to_have_accessible_name(rep["caption"][lang], timeout=TIMEOUT)
                        expect(table.locator('th[scope="col"]')).to_have_text(
                            [c[lang] for c in rep["columns"]], timeout=TIMEOUT)
                        expect(table.locator("td")).to_have_text([v for r in rep["rows"] for v in r], timeout=TIMEOUT)
                ids = page.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(set(ids), addresses)
                anchors = page.locator("a[href*='#']").evaluate_all(
                    "nodes => nodes.filter(n => n.origin === location.origin).map(n => n.hash.slice(1))")
                self.assertTrue(anchors)
                self.assertFalse(set(anchors) - addresses)
                external = page.locator('a[rel="noreferrer"][href^="https://"]').evaluate_all(
                    "nodes => nodes.map(n => n.getAttribute('href'))")
                self.assertCountEqual(external, citations)
                # Retain the inline term itself, omitting disclosure text and the draft badge.
                bodies = page.locator("h3[id]").evaluate_all("""nodes => Object.fromEntries(nodes.map(n => {
                    const line = n.nextElementSibling.cloneNode(true)
                    for (const details of line.querySelectorAll('details'))
                        details.replaceWith(details.querySelector('summary').firstChild.textContent)
                    for (const mark of line.querySelectorAll('.draft,.fallback')) mark.remove()
                    return [n.id, line.textContent.trim()]
                }))""")
                self.assertEqual(bodies, expected)

    def test_keyboard_language_change_and_two_nested_returns(self):
        start = "question:lph-sun/count/dots"
        middle = "concept:lph-stoma/idea"
        end = "concept:lph-cell/idea"
        page = self.open(start, "en")
        focus = page.locator(":focus")
        press = page.keyboard.press
        for key in ("Space", "Tab", "Tab"):
            press(key)
        expect(focus).to_have_attribute("hreflang", "pt-BR", timeout=TIMEOUT)
        press("Enter")
        expect(page).to_have_url(HOST + FILES["pt-BR"] + "#" + start, timeout=TIMEOUT)
        for anchor, destination in ((start, middle), (middle + "/unit", end)):
            expect(focus).to_have_id(anchor, timeout=TIMEOUT)
            press("Space")
            expect(focus.locator("..").locator("p")).to_be_visible(timeout=TIMEOUT)
            press("Tab")
            expect(focus).to_have_attribute("href", re.compile(r"^\?view=\d+#" + destination + "$"), timeout=TIMEOUT)
            press("Enter")
            expect(focus).to_have_id(destination, timeout=TIMEOUT)
            if destination == middle:
                press("Tab")
        for back in (middle + "/unit", start):
            for _ in range(18):
                press("Tab")
                if focus.get_attribute("href") == "#" + back:
                    break
            expect(focus).to_have_attribute("href", "#" + back, timeout=TIMEOUT)
            press("Enter")
            expect(focus).to_have_id(back, timeout=TIMEOUT)
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR", timeout=TIMEOUT)

    def test_touch_from_question_to_evidence_without_opening_external_page(self):
        page = self.open("question:lph-breathe", "pt-BR", touch=True)
        for key in ("claim:lph-gills", "source:lph-guelras"):
            page.locator("h2:focus").locator("..").locator(f'a[href="#{key}"]').first.tap()
            expect(page.locator(":focus")).to_have_id(key, timeout=TIMEOUT)
        source = next(row for row in self.catalog["records"] if row["id"] == "source:lph-guelras")
        article = page.locator("h2:focus").locator("..")
        expect(article).to_contain_text(source["summary"]["pt-BR"], timeout=TIMEOUT)
        expect(article.locator('a[rel="noreferrer"]')).to_have_attribute("href", source["url"], timeout=TIMEOUT)
