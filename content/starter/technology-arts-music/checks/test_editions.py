"""Real local editorial editions, using the project's offline Chromium setup."""

import os
import re
import shutil
import subprocess
import sys
from copy import deepcopy
from fractions import Fraction
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from playwright.sync_api import expect, sync_playwright

from accessibility.publication import check_matrix, required_parts
from knowledge import bundle, proof
from knowledge.formats import ROOT, Invalid

HERE = Path(__file__).resolve().parents[1]
FRAMING = "content.starter.technology-arts-music.framing"
MIRROR = "https://starter.test/preview/"
LANGS = ("en", "pt-BR")


def expected(records, lang):
    """Use catalog fields, independently of any HTML. Verify the rendered strings too."""
    desired = {}
    for key, row in records.items():
        for level in row.get("levels", []):
            path = key + "/" + level["id"]
            runs = level["body"][lang]
            text = "".join(r if isinstance(r, str) else r["text"] for r in runs)
            parts = {"title": row["label"][lang], "heading": level["label"][lang], "body": text,
                     "navigation/language/name": {"en": "English", "pt-BR": "Português do Brasil"}[lang]}
            terms = []
            for term in (r for r in runs if isinstance(r, dict)):
                anchor = term["anchor"]
                terms.append(anchor)
                parts[f"term/{anchor}/name"] = term["text"]
                parts[f"term/{anchor}/definition"] = records[term["target"]]["summary"][lang]
            hints = []
            for number, hint in enumerate(row.get("hints", []), 1):
                hints.append(str(number))
                parts[f"hint/{number}/text"] = hint[lang]
            table = row.get("representation", {})
            tables = []
            if table.get("kind") == "table":
                tables.append("case")
                parts["table/case/caption"] = table["caption"][lang]
                parts["table/case/headers"] = [h[lang] for h in table["columns"]]
                parts["table/case/data"] = table["rows"]
            if level["id"] == "feedback":
                parts["feedback/answer/text"] = text
            required = required_parts(navigation=["language"], terms=terms, hints=hints, tables=tables,
                                      feedback=["answer"] if level["id"] == "feedback" else [])
            desired[path] = (required, parts)
    return desired


# Inspect the actual text of expanded definitions, excluding the interface's
# contextual hints, alternate language links and machine draft notices.
OBSERVE = r"""
hint => {
  const result = {};
  function field(node, text = node.textContent) {
    if (!node.checkVisibility()) throw new Error("Invisible field");
    return {text, lang: node.closest("[lang]").lang, fallback: !!node.querySelector(".fallback")};
  }
  for (const heading of document.querySelectorAll("article h3")) {
    const article = heading.closest("article");
    const body = heading.nextElementSibling;
    const versions = Array.from(article.querySelectorAll(":scope > .versions"))
      .find(v => v.querySelector("a").hash === "#" + heading.id);
    const selection = versions.querySelector("[aria-current] bdi");
    const text = Array.from(body.childNodes, n => {
      if (n.nodeType === Node.TEXT_NODE) return n.data;
      if (n.matches("details")) return n.querySelector("summary").firstChild.textContent;
      return n.matches("bdi") ? n.textContent : "";
    }).join("").trimEnd(); // the draft tag has one leading separator space
    const parts = {
      title: field(article.querySelector("h2 bdi")),
      heading: field(heading.querySelector("bdi")), body: field(body, text),
      "navigation/language/name": field(selection)
    };
    for (const summary of body.querySelectorAll("summary")) {
      const code = summary.id.split("/").at(-1);
      parts["term/" + code + "/name"] = field(summary, summary.firstChild.textContent);
      parts["term/" + code + "/definition"] = field(summary.parentElement.querySelector("p bdi"));
    }
    const hints = Array.from(article.querySelectorAll(":scope > p")).filter(p => p.textContent.startsWith(hint + " · "));
    hints.forEach((p, i) => parts["hint/" + (i+1) + "/text"] = field(p.querySelector("bdi")));
    const table = article.querySelector("table");
    if (table) {
      parts["table/case/caption"] = field(table.querySelector("caption bdi"));
      parts["table/case/headers"] = field(table.tHead,
        Array.from(table.querySelectorAll("th[scope=col] bdi"), n => n.textContent));
      parts["table/case/data"] = field(table.tBodies[0],
        Array.from(table.tBodies[0].rows, r => Array.from(r.cells, c => c.textContent)));
    }
    if (heading.id.endsWith("/feedback")) parts["feedback/answer/text"] = field(body, text);
    result[heading.id] = {selected: selection.lang, destination: heading.id, parts};
  }
  return result;
}
"""


class Editions(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(HERE)
        cls.pilot = bundle.load(ROOT / "content/pilot")
        cls.framing = import_module(FRAMING)
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "framing"
            cli = Path(tmp) / "ordinary"
            subprocess.run([sys.executable, "-B", "-m", FRAMING, output], check=True, cwd=ROOT)
            subprocess.run([sys.executable, "-B", "-m", "knowledge", "editions", cli, "--catalog", HERE],
                           check=True, cwd=ROOT)
            cls.files = {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob("*") if p.is_file()}
            for item in cli.iterdir():
                if item.read_bytes() != cls.files["starter/" + item.name]:
                    raise AssertionError("The linked proof must match the unmodified knowledge CLI.")
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
        cls.browser = playwright.chromium.launch(executable_path=executable, headless=True, timeout=180000)
        cls.addClassCleanup(cls.browser.close)

    def page(self, path, *, width=320, touch=False, scripts=False):
        context = self.browser.new_context(java_script_enabled=scripts, has_touch=touch, offline=True,
                                           reduced_motion="reduce", viewport={"width": width, "height": 720})
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(120000)
        unexpected = []

        def serve(route):
            url = re.sub(r"\?view=[1-9][0-9]*$", "", route.request.url)
            name = url.removeprefix(MIRROR)
            if url.startswith(MIRROR) and name in self.files and name.endswith((".html", ".css")):
                mime = "text/css" if name.endswith(".css") else "text/html"
                route.fulfill(body=self.files[name], content_type=mime + "; charset=utf-8")
                return
            unexpected.append(url)
            route.abort()

        self.addCleanup(self.assertEqual, unexpected, [])
        page.on("pageerror", lambda error: unexpected.append(str(error)))
        page.route("**/*", serve)
        page.goto(MIRROR + path)
        return page

    def test_every_rendered_depth_against_both_editions(self):
        records = {r["id"]: r for r in self.catalog["records"]}
        inventories, views = {}, {}
        for lang in LANGS:
            expected_pages = expected(records, lang)
            page = self.page("starter/" + proof.filename(lang, "en"))
            expect(page.locator("header strong")).to_have_text(proof.STRINGS["preview"][lang])
            self.assertEqual(page.locator(".fallback, form, [disabled]").count(), 0)
            self.assertFalse(page.context.cookies())
            self.assertEqual(page.evaluate("localStorage.length + sessionStorage.length"), 0)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            ids = page.locator("[id]").evaluate_all("nodes => nodes.map(n => n.id)")
            targets = set(records) | set(expected_pages)
            targets.update(path + "/" + part.split("/")[1] for path, (_, fields) in expected_pages.items()
                           for part in fields if part.startswith("term/"))
            self.assertEqual((len(ids), set(ids)), (231, targets))
            self.assertEqual(len(set(ids)), len(ids))
            page.locator("details summary").evaluate_all("nodes => nodes.forEach(n => n.click())")
            self.assertEqual(page.locator("details[open]").count(), 69)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            pages = page.evaluate(OBSERVE, proof.STRINGS["hint"][lang])
            self.assertEqual(pages.keys(), expected_pages.keys())
            for path, (required, fields) in expected_pages.items():
                view = pages[path]
                inventories[path] = required
                self.assertEqual(required, set(fields))
                self.assertEqual({name: item["text"] for name, item in view["parts"].items()}, fields, path)
                # Flatten table text only after exact row-by-row comparison.
                for name in ("table/case/headers", "table/case/data"):
                    if name in view["parts"]:
                        values = view["parts"][name]["text"]
                        view["parts"][name]["text"] = " ".join(
                            " ".join(v) if isinstance(v, list) else v for v in values)
                views[(lang, path)] = view
        self.assertEqual(check_matrix(self.catalog, inventories, views), 170)

    def test_keyboard_dive_switch_language_and_return_twice(self):
        first = "question:tam-echo/trace/band"
        second = "concept:tam-hysteresis/idea/side"
        page = self.page("starter/index.html#" + first)
        for anchor, target in ((first, "concept:tam-hysteresis/idea"), (second, "concept:tam-state/idea")):
            if anchor == second:
                page.keyboard.press("Tab")
            expect(page.locator(":focus")).to_have_id(anchor)
            page.keyboard.press("Enter")
            expect(page.locator("details[open] p bdi")).to_be_visible()
            page.keyboard.press("Tab")
            page.keyboard.press("Enter")
            expect(page.locator(":focus")).to_have_id(target)
        switch = page.locator('[href="catalog-pt-BR.html#concept:tam-state/idea"]')
        switch.press("Enter")
        expect(page.locator(":focus")).to_have_id("concept:tam-state/idea")
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        for anchor in (second, first):
            link = page.locator(f'a[href="#{anchor}"]')
            expect(link).to_contain_text(proof.STRINGS["return"]["pt-BR"])
            link.press("Enter")
            expect(page.locator(":focus")).to_have_id(anchor)

    def test_direct_feedback_and_project_by_touch(self):
        key = "learning-object:tam-mix-chart"
        page = self.page("starter/catalog-pt-BR.html#" + key + "/feedback", touch=True)
        expect(page.locator(":focus")).to_have_id(key + "/feedback")
        page.locator(f'a[href="index.html#{key}/feedback"]').tap()
        expect(page.locator(":focus")).to_have_id(key + "/feedback")
        block = page.locator("article").filter(has=page.locator(f'h2[id="{key}"]'))
        expect(block.locator("table caption")).to_contain_text("Fictional mono")
        block.locator('a[href="#skill:tam-balance"]').first.tap()
        expect(page.locator(":focus")).to_have_id("skill:tam-balance")
        criterion = page.locator("article").filter(has=page.locator('h2[id="skill:tam-balance"]'))
        criterion.locator('a[href="#project:tam-timing"]').tap()
        expect(page.locator(":focus")).to_have_id("project:tam-timing")
        project = page.locator("article").filter(has=page.locator('h2[id="project:tam-timing"]'))
        self.assertEqual(project.locator("p").filter(has_text="Optional hint").count(), 3)

    def test_chart_uses_the_pilot_in_both_languages(self):
        original = self.framing.source_table(self.pilot)
        table = original["representation"]
        self.assertEqual(table["origin"], "fictional")
        self.assertEqual(self.files["pilot/catalog.json"], bundle.export(self.pilot))
        self.assertEqual(self.files["starter/catalog.json"], bundle.export(self.catalog))
        for lang in LANGS:
            page = self.page(proof.filename(lang, "en"), touch=True)
            expect(page.locator("html")).to_have_attribute("lang", lang)
            self.assertFalse(page.locator("script, form, img, video, audio").count())
            self.assertEqual(page.locator("figure figcaption").count(), 2)
            expect(page.locator("caption")).to_have_text(table["caption"][lang])
            expect(page.locator("#table + p")).to_have_text(original["summary"][lang])
            grid = page.locator("table tr").evaluate_all(
                "rows => rows.map(row => Array.from(row.cells, c => c.textContent))")
            self.assertEqual(grid, [[col[lang], *cells] for col, cells in
                                    zip(table["columns"], zip(*table["rows"], strict=True), strict=True)])
            masses = [int(row[1]) for row in table["rows"]]
            self.assertEqual(masses[0] - masses[1], 12)
            self.assertEqual(Fraction(*masses), Fraction(4, 3))
            self.assertEqual(Fraction(*(n - 30 for n in masses)), 3)
            expect(page.locator(".answer")).to_contain_text("12 mg")
            expect(page.locator(".answer")).to_contain_text("one third" if lang == "en" else "um terço")
            expect(page.locator("header")).to_contain_text("Fictional" if lang == "en" else "fictício")
            for width, scale in ((1100, 1), (320, 1), (320, 2)):
                page.set_viewport_size({"width": width, "height": 720})
                if scale == 2:
                    page.evaluate("document.documentElement.style.fontSize = '225%'")
                    page.emulate_media(forced_colors="active")
                    self.assertTrue(page.evaluate('matchMedia("(forced-colors: active)").matches'))
                    omission = ("each bar omits the first 30 mg" if lang == "en"
                                else "cada barra deixa de fora os primeiros 30 mg")
                    expect(page.locator(".answer")).to_be_visible()
                    expect(page.locator(".answer")).to_contain_text(omission)
                    self.assertNotRegex(page.locator(".answer").inner_text(), r"(?i)hatch|hachur")
                    self.assertGreaterEqual(page.locator("tbody th").first.bounding_box()["width"],
                                            page.locator("table").bounding_box()["width"] - 2)
                for role, count in (("table", 1), ("columnheader", 3), ("rowheader", 3), ("cell", 6)):
                    self.assertEqual(page.get_by_role(role).count(), count)
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertTrue(page.locator("thead th:not(:first-child)").evaluate_all("""
                    cells => cells.every(cell => {
                      const range = document.createRange();
                      range.selectNodeContents(cell);
                      return range.getClientRects().length === 1 && cell.scrollWidth <= cell.clientWidth;
                    })"""))
                self.assertTrue(page.locator("a").evaluate_all(
                    "links => links.every(a => a.getBoundingClientRect().height >= 44)"))
                sizes = page.locator(".track").evaluate_all("""tracks => tracks.map(track => {
                    const box = track.getBoundingClientRect(), bar = track.querySelector('.bar').getBoundingClientRect();
                    return [box.width, bar.width, bar.x - box.x];
                })""")
                self.assertEqual(len(sizes), 4)
                for (track, bar, offset), mass, start in zip(sizes, masses * 2, (0, 0, 30, 30), strict=True):
                    self.assertAlmostEqual(track, sizes[0][0], delta=.1)
                    self.assertAlmostEqual(bar, track * (mass - start) / 60, delta=.1)
                    self.assertAlmostEqual(offset, track * start / 60, delta=.1)
            page.locator('a[href="#table"]').tap()
            expect(page.locator(":focus")).to_have_id("table")
            page.locator('a[href^="pilot/"]').tap()
            expect(page.locator(":focus")).to_have_id("learning-object:stage-data/compare")
            expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_chart_keyboard_links_and_source_drift(self):
        page = self.page("index.html")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        page.locator('a[href^="starter/"]').first.press("Enter")
        expect(page.locator(":focus")).to_have_id("concept:tam-baseline/idea")
        changed = deepcopy(self.pilot)
        self.framing.source_table(changed)["representation"]["rows"][0][1] = "31"
        with self.assertRaisesRegex(Invalid, "changed pilot table"):
            self.framing.source_table(changed)
        with self.assertRaisesRegex(Invalid, "outside"):
            self.framing.build(HERE)
