"""Trace the actual v1 author editions and a disposable pilot join offline."""

import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from playwright.sync_api import Expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, launch
from knowledge import bundle, proof
from knowledge.formats import ROOT, decode

reconcile = import_module("content.starter.math-physical-theory.checks.reconcile")
wrapped_numbers = import_module("content.starter.math-physical-theory.checks.typography").wrapped_numbers
EDITION = {"en": "index.html", "pt-BR": "catalog-pt-BR.html"}
GAP = "question:mpt-middle/compare/gap"
# These are long, complete author proofs on a shared machine.
TIMEOUT = 180_000
expect = Expect()
expect.set_options(timeout=TIMEOUT)


def cli(*args, check=True):
    return subprocess.run([sys.executable, "-B", "-m", "knowledge", *args],
                          cwd=ROOT, check=check, capture_output=True)


class Editions(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(reconcile.STARTER)
        with TemporaryDirectory() as directory:
            out = Path(directory) / "proofs"
            cli("editions", out, "--catalog", reconcile.STARTER)
            cls.files = {file.name: file.read_bytes() for file in out.iterdir()}
        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = launch(driver)
        cls.addClassCleanup(cls.browser.close)

    def open(self, fragment, lang="en", *, scripts=False, width=320, trial=None):
        name = EDITION[lang]
        files = self.files if trial is None else {name: proof.render(trial, lang).encode()}
        mirror = LocalFiles(self.browser, files, scripts=scripts, touch=True, width=width)
        self.addCleanup(mirror.close)
        mirror.block_storage()
        mirror.page.set_default_timeout(TIMEOUT)
        page = mirror.open(name, fragment)
        expect(page.locator("html")).to_have_attribute("lang", lang)
        expect(page.locator("header strong")).to_have_text(proof.STRINGS["preview"][lang])
        expect(page.locator(":focus")).to_have_id(fragment)
        return page

    def test_cli_keeps_the_guest_boundary(self):
        self.assertEqual(set(self.files), {*EDITION.values(), "catalog.json"})
        self.assertEqual(self.files["catalog.json"], bundle.export(self.catalog))
        args = ("read", GAP, "--catalog", reconcile.STARTER, "--locale", "pt-BR")
        guest = cli(*args, check=False)
        self.assertNotEqual(guest.returncode, 0)
        self.assertIn(b"unpublished catalog", guest.stderr)
        draft = decode(cli(*args, "--preview").stdout)
        self.assertEqual((draft["mode"], draft["target"], draft["label"]["lang"]),
                         ("draft", GAP, "pt-BR"))

    def test_both_editions_fit_and_resolve_without_scripts(self):
        refs = [r["url"] for r in self.catalog["records"] if "url" in r]
        for lang in EDITION:
            with self.subTest(lang=lang):
                page = self.open("learning-object:mpt-energy-table", lang)
                self.assertEqual(page.locator("form, [disabled], .fallback").count(), 0)
                self.assertFalse(page.context.cookies())
                ids = page.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
                self.assertEqual((len(ids), len(set(ids))), (366, 366))
                self.assertEqual(page.locator("summary[id]").count(), 78)
                links = page.locator("a").evaluate_all("""nodes => nodes
                    .filter(n => n.origin === location.origin && n.hash)
                    .map(n => n.hash.substring(1))""")
                self.assertIn(GAP, links)
                self.assertFalse(set(links) - set(ids))
                self.assertCountEqual(page.locator("a[rel=noreferrer]").evaluate_all(
                    "nodes => nodes.map(n => n.getAttribute('href'))"), refs)
                expect(page.locator("table")).to_have_count(4)
                for item in self.catalog["records"]:
                    rep = item.get("representation", {})
                    if rep.get("kind") != "table":
                        continue
                    table = page.locator(f'h2[id="{item["id"]}"]').locator("..").locator("table")
                    expect(table).to_have_accessible_name(rep["caption"][lang])
                    expect(table.locator('th[scope=col]')).to_have_text([c[lang] for c in rep["columns"]])
                    expect(table.locator("td")).to_have_text([v for row in rep["rows"] for v in row])
                fits = "document.documentElement.scrollWidth <= innerWidth"
                self.assertTrue(page.evaluate(fits))
                self.assertEqual(page.locator("tbody td").count(), 32)
                self.assertEqual(wrapped_numbers(page), [])
                enlarge(page)
                self.assertTrue(page.evaluate(fits))
                self.assertEqual(wrapped_numbers(page), [])

    def test_keyboard_returns_from_uncertainty_through_the_residual_without_scripts(self):
        page = self.open(GAP, "pt-BR")
        focus = page.locator(":focus")
        press = page.keyboard.press
        mid = "concept:mpt-residual/idea"
        for start, destination in [(GAP, mid), (mid + "/band", "concept:mpt-uncertainty/idea")]:
            expect(focus).to_have_id(start)
            press("Space")
            expect(focus.locator("..").locator("p")).to_be_visible()
            press("Tab")
            expect(focus).to_have_attribute("href", re.compile(r"^\?view=\d+#" + destination + "$"))
            press("Enter")
            expect(focus).to_have_id(destination)
            if destination == mid:
                press("Tab")
        for anchor in (mid + "/band", GAP):
            for _ in range(20):
                press("Tab")
                if focus.get_attribute("href") == "#" + anchor:
                    break
            expect(focus).to_have_attribute("href", "#" + anchor)
            press("Enter")
            expect(focus).to_have_id(anchor)

    def test_switch_at_the_occurrence_then_follow_and_go_back(self):
        page = self.open(GAP, scripts=True, width=1024)
        focus = page.locator(":focus")
        for key in ("Space", "Tab", "Tab"):
            page.keyboard.press(key)
        expect(focus).to_have_attribute("hreflang", "pt-BR")
        page.keyboard.press("Enter")
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        expect(focus).to_have_id(GAP)
        expect(focus).to_contain_text("resíduos")
        for key in ("Space", "Tab", "Enter"):
            page.keyboard.press(key)
        expect(focus).to_have_id("concept:mpt-residual/idea")
        page.go_back()
        expect(focus).to_have_id(GAP)
        page.go_forward()
        expect(focus).to_have_id("concept:mpt-residual/idea")

    def test_touch_from_the_scale_to_the_pilot_and_back_to_the_question(self):
        trial = reconcile.combine(bundle.load(reconcile.PILOT), self.catalog)
        page = self.open("question:mpt-bars", "pt-BR", trial=trial)
        article = page.locator("h2:focus").locator("..")

        def follow(target):
            article.locator(f'a[href="#{target}"]').first.tap()
            expect(page.locator("h2:focus")).to_have_id(target)

        expect(article).to_contain_text("4 para 3")
        expect(article).to_contain_text("3 para 1")
        expect(article.locator('h3[id="question:mpt-bars/blocks"] + div')).to_contain_text(
            "conte os quadrinhos em voz alta")
        follow("learning-object:stage-data")
        expect(article.locator("table")).to_be_visible()
        follow("question:mpt-bars")
        follow("question:more-mass")
        follow("question:mpt-bars")
        follow("claim:mpt-baseline")
        follow("source:mpt-ibge")
        url = next(row["url"] for row in trial["records"] if row["id"] == "source:mpt-ibge")
        expect(article.locator("a[rel=noreferrer]")).to_have_attribute("href", url)
        self.assertFalse(page.context.cookies())
