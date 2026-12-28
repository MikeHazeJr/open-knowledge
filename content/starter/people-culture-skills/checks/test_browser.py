"""Keyboard and touch journeys in the real v1 inspection output, never a release."""

import os
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, guide_connections, surface
from accessibility.contracts import check_connections
from knowledge import bundle, proof
from knowledge.formats import decode
from knowledge.reader import Reader
from locales import controls
from offline.guide import guide_name
from offline.package import build

from reconcile import LANGS, LANE, PILOT, index, mapping, trial
from test_catalog import routes
from test_workflow import cli


ORIGIN = "https://square.test/local/editions/"
FILES = {lang: proof.filename(lang, "en") for lang in LANGS}
TIMEOUT = 120_000


class Inspection(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.local = bundle.load(LANE)
        cls.rows = index(cls.local)
        (LANE / "dist").mkdir(exist_ok=True)
        cls.work = Path(cls.enterClassContext(TemporaryDirectory(dir=LANE / "dist")))
        output = cls.work / "reading"
        cli("knowledge", "editions", output, "--catalog", LANE)
        cls.files = {f.name: f.read_bytes() for f in output.iterdir()}
        manager = sync_playwright().start()
        cls.addClassCleanup(manager.stop)
        exe = os.environ.get("CHROMIUM_PATH") or shutil.which("chromium")
        cls.browser = manager.chromium.launch(executable_path=exe, headless=True, timeout=TIMEOUT)
        cls.addClassCleanup(cls.browser.close)

    def open(self, target, lang, *, scripts=False, touch=False, width=320, files=None):
        assets = self.files if files is None else files
        context = self.browser.new_context(offline=True, service_workers="block", java_script_enabled=scripts,
                                           reduced_motion="reduce", has_touch=touch,
                                           viewport={"width": width, "height": 700})
        self.addCleanup(context.close)
        errors = []

        def respond(route):
            url = re.sub(r"\?view=[1-9][0-9]*$", "", route.request.url)
            for name in FILES.values():
                if url == ORIGIN + name and name in assets and route.request.method == "GET":
                    route.fulfill(body=assets[name], content_type="text/html; charset=utf-8")
                    return
            errors.append("unexpected request")
            route.abort()

        context.route("**/*", respond)
        if scripts:
            context.add_init_script("""
                window.storageAttempts = 0;
                for (const key of ['localStorage', 'sessionStorage', 'indexedDB', 'caches']) {
                  Object.defineProperty(window, key, {get() {
                    window.storageAttempts++;
                    throw new Error('Storage unavailable');
                  }});
                }
            """)
        page = context.new_page()
        page.set_default_timeout(TIMEOUT)
        page.on("pageerror", lambda _: errors.append("page error"))
        self.addCleanup(self.assertEqual, errors, [])
        self.addCleanup(lambda: self.assertFalse(context.cookies()))
        page.goto(ORIGIN + FILES[lang] + "#" + target)
        expect(page.locator(":focus")).to_have_id(target, timeout=TIMEOUT)
        expect(page.locator("header strong")).to_have_text(proof.STRINGS["preview"][lang])
        return page

    def test_draft_only_cli_and_preview_identity(self):
        self.assertEqual(set(self.files), {"catalog.json", *FILES.values()})
        self.assertEqual(self.files["catalog.json"], cli("knowledge", "export", LANE).stdout)
        for lang in LANGS:
            target = "learning-object:pcs-headline/test"
            args = ("read", "--catalog", LANE, "--locale", lang, target)
            fail = cli("knowledge", *args, check=False)
            self.assertNotEqual(fail.returncode, 0)
            self.assertIn(b"unpublished catalog", fail.stderr)
            page = decode(cli("knowledge", *args, "--preview").stdout)
            self.assertEqual((page["mode"], page["target"], page["label"]["lang"]),
                             ("draft", target, lang))
        denied = self.work / "atlas"
        self.assertNotEqual(cli("reader", "--catalog", LANE, denied, check=False).returncode, 0)
        self.assertFalse(denied.exists())

    def test_all_fragments_bilingual_tables_and_reflow(self):
        expected = set(routes(self.local))
        for lang in LANGS:
            with self.subTest(lang=lang):
                # Enter the safety route's final activity directly, with scripts off.
                page = self.open("learning-object:pcs-exit/check", lang)
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator(".fallback, [disabled], form")).to_have_count(0)
                ids = page.locator("[id]").evaluate_all("nodes => nodes.map(el => el.id)")
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(set(ids), expected)
                self.assertEqual(page.evaluate("""() => Array.from(document.links)
                    .filter(a => a.hash && a.origin === location.origin)
                    .filter(a => !document.getElementById(a.hash.slice(1))).length"""), 0)
                self.assertEqual(set(page.locator("a[rel=noreferrer]").evaluate_all(
                    "links => links.map(a => a.getAttribute('href'))")),
                    {r["url"] for r in self.rows.values() if "url" in r})
                for row in self.rows.values():
                    rep = row.get("representation", {})
                    if rep.get("kind") == "table":
                        table = page.locator('h2[id="' + row["id"] + '"]').locator("..").locator("table")
                        expect(table).to_have_accessible_name(rep["caption"][lang])
                        expect(table.locator('th[scope="col"]')).to_have_text([h[lang] for h in rep["columns"]])
                        expect(table.locator("td")).to_have_text([v for cells in rep["rows"] for v in cells])
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_nested_terms_and_keyboard_returns_without_scripts(self):
        start = "question:pcs-poll/count/selection"
        middle = "concept:pcs-selection/look"
        anchor = middle + "/frame"
        for lang in LANGS:
            with self.subTest(lang=lang):
                page = self.open(start, lang)
                key = page.keyboard.press
                focus = page.locator(":focus")
                for source, target in [(start, middle), (anchor, "concept:pcs-frame/look")]:
                    expect(focus).to_have_id(source)
                    key("Space")
                    expect(focus.locator("..").locator("p")).to_be_visible()
                    key("Tab")
                    expect(focus).to_have_attribute("href", re.compile("#" + target + "$"))
                    key("Enter")
                    expect(focus).to_have_id(target, timeout=TIMEOUT)
                    if target == middle:
                        key("Tab")
                for previous in (anchor, start):
                    for _ in range(32):
                        key("Tab")
                        if focus.get_attribute("href") == "#" + previous:
                            break
                    expect(focus).to_have_attribute("href", "#" + previous)
                    key("Enter")
                    expect(focus).to_have_id(previous, timeout=TIMEOUT)

    def test_offline_guide_connections_and_enlarged_reading(self):
        reader = Reader(self.local, preview=True)
        edition = build(self.local, preview=True)
        local = LocalFiles(self.browser, edition.files, width=320, scripts=False)
        self.addCleanup(local.close)
        targets = (".offline a, .versions a, .nearby, summary, .jump a, .action, "
                   ".neighbor, .claim, th a, .directory a")
        for lang in LANGS:
            guide = guide_name(lang, self.local["defaultLocale"])
            for name in (guide, FILES[lang]):
                with self.subTest(filename=name):
                    page = local.open(name)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    if name == guide:
                        visible = guide_connections(page)
                        self.assertEqual(set(visible), set(self.rows))
                        seen = sum(check_connections(reader, key, lang, rows)
                                   for key, rows in visible.items())
                        self.assertEqual(seen, len(self.local["links"]) * 2)
                        labels = controls(lang).labels
                        directions = page.locator("li[data-direction]").evaluate_all(
                            "items => items.map(el => [el.dataset.direction,"
                            " el.querySelector('.relation span').innerText])")
                        for direction, label in directions:
                            self.assertEqual(label, labels["offline." + direction])
                    before = surface(page, targets=targets)
                    self.assertGreaterEqual(before["targets"], len(self.rows))
                    enlarge(page)
                    after = surface(page, targets=targets)
                    self.assertEqual(before["targets"], after["targets"])

    def test_switch_and_follow_a_citation_with_storage_refused(self):
        anchor = "question:pcs-archive/voices/origin"
        page = self.open(anchor, "en", scripts=True, width=1024)
        key = page.keyboard.press
        key("Space")
        key("Tab")
        key("Tab")
        expect(page.locator(":focus")).to_have_attribute("hreflang", "pt-BR")
        self.assertEqual(page.evaluate("storageAttempts"), 0)
        key("Enter")
        expect(page.locator(":focus")).to_have_id(anchor, timeout=TIMEOUT)
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        expect(page.locator(":focus")).to_contain_text("procedência")
        for target in ("claim:pcs-change", "source:pcs-empire"):
            article = page.locator(":focus").locator("xpath=ancestor::article")
            article.locator(f'a[href="#{target}"]').first.press("Enter")
            expect(page.locator(":focus")).to_have_id(target)
        source = page.locator(":focus").locator("..").locator("a[rel=noreferrer]")
        expect(source).to_have_attribute("href", self.rows["source:pcs-empire"]["url"])
        self.assertEqual(page.evaluate("storageAttempts"), 0)

    def test_trial_touches_the_actual_pilot_table_and_returns(self):
        combined = trial(self.local, bundle.load(PILOT), mapping())
        use = mapping()["claimUse"]
        row = index(combined)[use["via"]]
        self.assertEqual(row["representation"]["origin"], "fictional")
        for lang in LANGS:
            with self.subTest(lang=lang):
                files = {FILES[lang]: proof.render(combined, lang).encode()}
                page = self.open(use["record"] + "/test", lang, touch=True, files=files)
                here = page.locator(":focus").locator("..")
                here.locator('a[href="#' + use["via"] + '"]').tap()
                expect(page.locator(":focus")).to_have_id(use["via"])
                table = here.locator("table")
                expect(table).to_have_accessible_name(row["representation"]["caption"][lang])
                expect(table.locator("td")).to_have_text([s for r in row["representation"]["rows"] for s in r])
                here.locator('a[href="#' + use["record"] + '"]').tap()
                expect(page.locator(":focus")).to_have_id(use["record"])
