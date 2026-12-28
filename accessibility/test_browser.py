"""Normal CLI output, with zero network and no published or participant data."""

import re
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import unittest

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, ORIGIN, enlarge, guide_connections, launch, surface, visible_parts
from accessibility.contracts import check_connections
from accessibility.fixtures import cli, restored
from accessibility.publication import check_matrix, check_rendered, required_parts
from knowledge.formats import ROOT, Invalid, decode
from knowledge.reader import Reader
from locales import LAUNCH, controls, dictionaries

START = "question:first-leaves/compare/next-leaf"
MIDDLE = "concept:true-leaf/distinguish"
END = "concept:cotyledon/inside"
PORTUGUESE = "learning-object:seedling-stages/compare/folha"
TARGETS = ".offline a, .versions a, .nearby, summary, .jump a, .action, .neighbor, .claim, th a, .directory a"


class PortableBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = restored()
        cls.catalog = decode(cls.files["catalog.json"])
        cls.reader = Reader(cls.catalog, preview=True)
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = launch(playwright)
        cls.addClassCleanup(cls.browser.close)

    def local(self, extra=None, **options):
        local = LocalFiles(self.browser, {**self.files, **(extra or {})}, **options)
        self.addCleanup(local.close)
        return local

    def test_opaque_text_names_graphics_targets_and_reflow(self):
        local = self.local()
        results = []
        for name in sorted(k for k in self.files if k.endswith(".html")):
            with self.subTest(edition=name):
                page = local.open(name)
                selected = page.locator("html").get_attribute("lang")
                status = page.locator(".language-status")
                labels = controls(selected).labels
                expect(status.locator("strong > bdi")).to_have_attribute("lang", selected)
                expect(status).to_contain_text(labels["reader.currentLanguage"])
                expect(status).to_contain_text(labels["offline.incomplete"])
                self.assertEqual(labels["offline.testEdition"] in status.locator("strong").inner_text(),
                                 selected in ("ar", "es"))
                expect(status.locator("small bdi")).to_have_text(["العربية", "Español"])
                expect(page.get_by_role("main")).to_have_count(1)
                expect(page.get_by_role("heading", level=1)).to_have_count(1)
                for large in (False, True):
                    if large:
                        enlarge(page)
                        expect(page.locator("html")).to_have_css("font-size", "32px")
                    stats = surface(page, targets=TARGETS, graphics=".bar")
                    self.assertGreater(stats["targets"], 100)
                    self.assertEqual(stats["graphics"], 4 if name.startswith("guide") else 0)
                    results.append(stats)
        self.assertEqual(len(results), 16)
        print(f'Offline reflow · {len(results)} views · lowest measured text ratio '
              f'{min(s["lowestText"] for s in results):.2f} to 1')

    def test_unlabeled_or_low_contrast_controls_and_overflow_fail(self):
        raw = b"""<!doctype html><html lang="en"><button style="color:#ccc;background:white">Test</button>
                 <button></button><p style="width:900px">test</p>"""
        page = self.local({"negative.html": raw}).open("negative.html")
        with self.assertRaises(AssertionError) as failure:
            surface(page)
        for reason in ("horizontal overflow", "text contrast", "unnamed button"):
            self.assertIn(reason, str(failure.exception))

    def test_real_rendered_language_coverage_for_every_example_depth(self):
        local = self.local(width=1024)
        inventories, renderings, failures = {}, {}, {}
        for record in self.catalog["records"]:
            table = record.get("representation", {}).get("kind") == "table"
            for level in record.get("levels", []):
                target = record["id"] + "/" + level["id"]
                parts = required_parts(navigation=["connections"], tables=["observations"] if table else [])
                inventories[target] = parts
                selectors = {"title": "h2", "heading": f'h3[id="{target}"]',
                             "body": f'h3[id="{target}"] + div', "navigation/connections/name": ".nearby"}
                if table:
                    selectors.update({"table/observations/caption": "caption",
                                      "table/observations/headers": "thead",
                                      "table/observations/data": "tbody"})
                for lang in LAUNCH:
                    name = "index.html" if lang == "en" else "catalog-pt-BR.html"
                    page = local.open(name, target)
                    expect(page.locator("h3:focus")).to_have_id(target)
                    article = page.locator("h3:focus").locator("..")
                    choice = page.locator(".language-status strong bdi")
                    expect(choice).to_be_visible()
                    expect(choice).to_have_text(self.catalog["locales"][lang]["name"])
                    item = renderings[lang, target] = {
                        "parts": visible_parts(article, selectors), "selected": choice.get_attribute("lang"),
                        "destination": page.evaluate("location.hash.slice(1)"),
                    }
                    self.assertEqual(set(item["parts"]), parts)
                    try:
                        check_rendered(parts, item["parts"], locale=lang, selected=item["selected"],
                                       destination=target, actual_destination=item["destination"])
                    except Invalid as error:
                        failures[lang, target] = str(error)
        self.assertEqual(len(renderings), 38)
        self.assertIn("body", failures["en", "learning-object:seedling-stages/compare"])
        self.assertTrue(any(lang == "pt-BR" and key.startswith("skill:bound-an-event/")
                            for lang, key in failures))
        for lang in LAUNCH:
            self.assertNotIn((lang, "learning-object:two-checks/predict"), failures)
        with self.assertRaisesRegex(Invalid, "wrong language or fallback"):
            check_matrix(self.catalog, inventories, renderings)
        print("Direct reading preview · 38 real views · flagged views by language",
              {tag: sum(lang == tag for lang, _ in failures) for tag in LAUNCH})

    def test_preflight_available_before_saving_and_without_active_content(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "review.html"
            cli("offline", "inspect", path, "--preview", "--locale", "pt-BR")
            local = self.local({"review.html": path.read_bytes()})
            page = local.open("review.html")
            expect(page.get_by_role("heading", name="Antes de salvar")).to_be_visible()
            expect(page.get_by_text("Não distribua.", exact=False)).to_be_visible()
            expect(page.get_by_text("Conteúdo original · Licença pendente")).to_be_visible()
            expect(page.get_by_text("Referência · Somente citação")).to_be_visible()
            sizes = page.locator(".lead section:first-child p > bdi").all_text_contents()
            self.assertEqual(len(sizes), 2)
            self.assertTrue(all(re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s) for s in sizes))
            self.assertEqual(int(sizes[1].replace(".", "")), sum(map(len, self.files.values())))
            expect(page.locator("script, [src], [download]")).to_have_count(0)
            page.get_by_role("link", name="Português do Brasil").press("Enter")
            expect(page.locator(":focus")).to_have_id("missing-pt-BR")
            expect(page.locator('[id="missing-pt-BR"] + table tbody tr')).to_have_count(99)
            self.assertEqual([key for key, _ in local.requests], ["review.html"])
            enlarge(page)
            surface(page, targets="th a")

    def test_keyboard_skip_disclosure_nested_dive_and_explicit_returns(self):
        local = self.local()
        page = local.open("index.html")
        key, focus = page.keyboard.press, page.locator(":focus")
        key("Tab")
        expect(focus).to_have_accessible_name("Skip to content")
        key("Enter")
        expect(focus).to_have_id("_m6-reading")
        local.open("index.html", START)
        expect(focus).to_have_id(START)
        self.assertIn("true leaf definition", focus.aria_snapshot())
        for target in (MIDDLE, END):
            key("Space")
            expect(focus.locator("..").locator("p")).to_be_visible()
            key("Tab")
            expect(focus).to_have_attribute("href", re.compile(r"^\?view=\d+#" + target + "$"))
            key("Enter")
            expect(focus).to_have_id(target)
            if target == MIDDLE:
                key("Tab")
                expect(focus).to_have_id(MIDDLE + "/pair")
        key("Tab")
        for target in (MIDDLE + "/pair", START):
            key("Tab")
            expect(focus).to_have_attribute("href", "#" + target)
            key("Enter")
            expect(focus).to_have_id(target)
            expect(focus).to_be_in_viewport(ratio=1)
            stats = surface(page, focus=True, root=":focus")
            self.assertGreaterEqual(stats["focusContrast"], 3)
        self.assertEqual(page.evaluate("localStorage.length + sessionStorage.length"), 0)
        self.assertFalse(local.context.cookies())

    def test_back_with_and_without_focus_repair_preserves_a_damaged_history(self):
        state = {"cookies": [], "origins": [{"origin": ORIGIN, "localStorage": [
            {"name": "open-knowledge.learner/1", "value": "{invalid"},
        ]}]}
        for scripts in (True, False):
            with self.subTest(scripts=scripts):
                page = self.local(scripts=scripts, state=state).open("index.html", START)
                key, focus = page.keyboard.press, page.locator(":focus")
                expect(focus).to_have_id(START)
                for target in (MIDDLE, END):
                    key("Space")
                    expect(page.locator(":focus + p")).to_be_visible()
                    key("Tab")
                    expect(focus).to_have_attribute("href", re.compile("#" + target + "$"))
                    key("Enter")
                    expect(focus).to_have_id(target)
                    if target == MIDDLE:
                        key("Tab")
                        expect(focus).to_have_id(MIDDLE + "/pair")
                for target in (MIDDLE, START):
                    page.go_back()
                    expect(page.locator(":target")).to_have_id(target)
                    expect(page.locator(":target")).to_be_in_viewport(ratio=1)
                    if scripts:
                        expect(focus).to_have_id(target)
                    else:
                        self.assertTrue(page.evaluate("document.activeElement.matches('body,:target')"))
                self.assertEqual(page.context.storage_state(), state)

    def test_keyboard_locale_switch_preserves_original_and_bidi_term(self):
        local = self.local()
        page = local.open("index.html", PORTUGUESE)
        key, focus = page.keyboard.press, page.locator(":focus")
        expect(page.locator("html")).to_have_attribute("lang", "en")
        for lang in ("pt-BR", "ar", "en"):
            expect(focus).to_have_id(PORTUGUESE)
            self.assertIn("folha verdadeira", focus.aria_snapshot())
            expect(focus.locator("../..")).to_have_attribute("lang", "pt-BR")
            key("Space")
            key("Tab")
            expect(focus).to_have_attribute("href", re.compile("#" + MIDDLE + "$"))
            for _ in range(3):
                key("Tab")
                if focus.get_attribute("hreflang") == lang:
                    break
            expect(focus).to_have_attribute("hreflang", lang)
            expect(focus).to_have_attribute("href", re.compile("#" + PORTUGUESE + "$"))
            key("Enter")
            expect(focus).to_have_id(PORTUGUESE)
            expect(page.locator("html")).to_have_attribute("lang", lang)
            expect(page.locator(".language-status strong bdi")).to_have_attribute("lang", lang)
            key("Space")
            expect(focus.locator("..").locator("[aria-current] bdi")).to_have_attribute("lang", lang)
            key("Space")
            if lang == "ar":
                expect(page.locator("html")).to_have_attribute("dir", "rtl")
                expect(focus.locator("../..")).to_have_css("direction", "ltr")
                expression = page.locator('bdi[lang="zxx"]').first
                expect(expression).to_have_text("x − 3")
                expect(expression).to_have_css("direction", "ltr")
                expect(expression).to_have_css("unicode-bidi", "isolate")
                missing = page.locator('[id="concept:cotyledon/investigate"]')
                self.assertIn("الترجمة غير متاحة", missing.aria_snapshot())
                self.assertIn("English", missing.aria_snapshot())
        self.assertFalse(local.context.cookies())

    def test_touch_path_and_domain_context_without_script(self):
        local = self.local(width=390, touch=True)
        page = local.open("guide.html", "concept:cotyledon")
        page.locator('article:target [hreflang="pt-BR"]').tap()
        expect(page.locator(":target")).to_have_id("concept:cotyledon")
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        page.locator("article:target h3 a").tap()
        expect(page.locator(":target")).to_have_id("concept:cotyledon")
        expect(page.locator("time").first).to_have_text("28/12/2026")
        page.locator('nav a[href="#question:which-root"]').first.tap()
        for suffix, context, target in (("plant", "Botânica e horticultura", "concept:plant-root/functions"),
                                        ("algebra", "Matemática e raciocínio", "concept:polynomial-root/substitute")):
            path = "question:which-root/context/" + suffix
            term = page.locator(f'summary[id="{path}"]')
            self.assertIn(context, term.aria_snapshot())
            term.tap()
            details = term.locator("..")
            expect(details.locator("p")).to_be_visible()
            self.assertIn("Tradução automática sem revisão", details.aria_snapshot())
            details.locator(":scope > a").tap()
            expect(page.locator(":target")).to_have_id(target)
            page.locator(f'a[href="#{path}"]').first.tap()
            expect(page.locator(":target")).to_have_id(path)
        self.assertEqual(page.evaluate("localStorage.length"), 0)

    def test_visible_linear_connections_are_complete_including_evidence(self):
        local = self.local(width=1024)
        seen = 0
        for lang in self.catalog["locales"]:
            name = "guide.html" if lang == "en" else f"guide-{lang}.html"
            page = local.open(name)
            actual = guide_connections(page)
            self.assertEqual(set(actual), {row["id"] for row in self.catalog["records"]})
            labels = controls(lang).labels
            for key, visible in actual.items():
                seen += check_connections(self.reader, key, lang, visible)
            directions = page.locator("li[data-direction]").evaluate_all(
                "els => els.map(n => [n.dataset.direction, n.querySelector('.relation span').innerText])")
            for direction, label in directions:
                self.assertEqual(label, labels["offline." + direction])
            # A graph in another lane must pass its real visible rows separately.
            page.locator('[id="concept:cotyledon"] li').first.evaluate("el => el.style.display = 'none'")
            with self.assertRaisesRegex(Invalid, "list differs"):
                check_connections(self.reader, "concept:cotyledon", lang, guide_connections(page)["concept:cotyledon"])
        self.assertEqual(seen, 112)

    def test_keyboard_round_trip_from_a_record_to_its_own_connections(self):
        local = self.local()
        key = "concept:cotyledon"
        for language in self.catalog["locales"]:
            name = "index.html" if language == "en" else f"catalog-{language}.html"
            page = local.open(name, key)
            focus = page.locator(":focus")
            expect(focus).to_have_id(key)
            self.assertEqual(page.locator(".nearby").count(), len(self.catalog["records"]))
            page.keyboard.press("Tab")
            label = controls(language).labels["reader.connections"]
            expect(focus).to_have_accessible_name(re.compile("^" + re.escape(label)))
            expect(focus).to_have_attribute("href", re.compile("#" + key + "$"))
            page.keyboard.press("Enter")
            expect(page.locator("article:focus")).to_have_id(key)
            expect(page.locator(":target h3 a")).to_be_in_viewport()
            page.keyboard.press("Tab")
            expect(focus).to_have_attribute("href", name + "#" + key)
            page.keyboard.press("Enter")
            expect(page.locator("h2:focus")).to_have_id(key)
            expect(focus).to_be_in_viewport()

    def test_chart_has_exact_caption_summary_data_and_print_alternative(self):
        page = self.local(width=1240).open("guide-pt-BR.html", "observations")
        figure = page.locator("figure")
        expect(figure.locator("figcaption")).to_contain_text("Duas observações em uma tabela")
        expected = self.reader.read("learning-object:two-checks", "pt-BR")
        expect(figure.locator("p").first).to_contain_text(expected["summary"]["text"])
        table = figure.get_by_role("table", name=expected["details"]["representation"]["caption"]["text"])
        expect(table.get_by_role("columnheader")).to_have_text(["Dia", "Cotilédones visíveis", "Folhas verdadeiras visíveis"])
        expect(table.get_by_role("rowheader")).to_have_text(["4", "6"])
        expect(table.get_by_role("cell")).to_have_text(["2", "0", "2", "1"])
        self.assertEqual(figure.locator(".bar").evaluate_all("nodes => nodes.map(n => n.style.width)"),
                         ["100%", "100%", "0%", "50%"])
        expect(figure.locator(".strips")).to_have_attribute("aria-hidden", "true")
        page.emulate_media(forced_colors="active")
        expect(table).to_be_visible()
        expect(figure.locator(".bar").first).to_have_css("forced-color-adjust", "none")
        page.emulate_media(media="print", forced_colors="none")
        expect(page.locator(".jump")).to_be_hidden()
        expect(table).to_be_visible()
        self.assertTrue(page.pdf(format="A4", page_ranges="1-2").startswith(b"%PDF-"))

    def test_count_bars_share_scale_and_start_at_the_logical_edge(self):
        local = self.local(width=1024)
        for lang in ("pt-BR", "ar"):
            page = local.open(f"guide-{lang}.html", "observations")
            widths = page.locator("figure .bar").evaluate_all("""bars => bars.map(bar => {
                const rect = bar.getBoundingClientRect();
                const track = bar.parentElement.getBoundingClientRect();
                const edge = getComputedStyle(bar).direction === 'rtl' ? 'right' : 'left';
                return [rect.width, Math.abs(track[edge] - rect[edge])];
            })""")
            self.assertGreater(widths[0][0], 0)
            self.assertEqual(widths[2][0], 0)
            self.assertAlmostEqual(widths[3][0] * 2, widths[0][0], delta=1)
            self.assertTrue(all(offset <= 1 for _, offset in widths))

    def test_print_edition_keeps_glossary_rights_and_source_addresses(self):
        local = self.local(width=1040)
        page = local.open("catalog-pt-BR.html", PORTUGUESE)
        expect(page.locator(":focus")).to_have_id(PORTUGUESE)
        page.keyboard.press("Space")
        expect(page.locator(":focus + p")).to_be_visible()
        expect(page.locator(".print-glossary")).to_be_hidden()
        page.emulate_media(media="print")
        expect(page.locator(".print-glossary")).to_be_visible()
        expect(page.locator(".print-glossary h2")).to_have_text("Termos desta edição")
        expect(page.locator(".print-glossary")).to_contain_text("folha verdadeira")
        expect(page.locator("details[open] > p")).to_be_hidden()
        expect(page.locator("footer")).to_contain_text("Revisão do catálogo 3")
        for item in self.catalog["rights"]:
            expect(page.locator("footer")).to_contain_text(item["credit"])
            expect(page.locator("footer")).to_contain_text(item["license"])
        printed = page.locator('a[rel="noreferrer"]').evaluate_all(
            """nodes => nodes.map(n => JSON.parse(getComputedStyle(n,'::after').content))""")
        self.assertEqual(printed, [r["url"] for r in self.catalog["records"] if "url" in r])
        page.emulate_media(media="screen")
        expect(page.locator("details[open] > p")).to_be_visible()

    def test_delayed_local_responses_and_steady_passage_navigation(self):
        local = self.local(delay_ms=100)
        initial = perf_counter()
        page = local.open("catalog-pt-BR.html", PORTUGUESE)
        expect(page.locator(":focus")).to_have_id(PORTUGUESE)
        ready = perf_counter() - initial
        self.assertGreaterEqual(ready, .2)
        self.assertEqual([name for name, _ in local.requests], ["catalog-pt-BR.html", "reading.css"])
        page.keyboard.press("Space")
        expect(page.locator(":focus + p")).to_be_visible()
        self.assertEqual(len(local.requests), 2)
        print(f'Delayed opening · {sum(size for _, size in local.requests)} bytes · '
              f'{ready * 1000:.0f} ms including two 100 ms delays')

    def test_each_source_warns_before_activation_and_storage_is_optional(self):
        local = self.local(scripts=True, touch=True)
        local.context.add_init_script("""
            for (const key of ['localStorage', 'sessionStorage', 'indexedDB']) {
              Object.defineProperty(window, key, {get() { throw new DOMException('Blocked', 'SecurityError'); }});
            }
        """)
        for lang, name in (("en", "index.html"), ("pt-BR", "catalog-pt-BR.html"), ("ar", "catalog-ar.html")):
            page = local.open(name, "concept:true-leaf/limits")
            expect(page.locator(":focus")).to_have_id("concept:true-leaf/limits")
            labels = controls(lang).labels
            external = page.locator('a[rel="noreferrer"]')
            expect(external).to_have_count(8)
            warnings = external.locator(".online")
            expect(warnings).to_have_text([labels["offline.requiresConnection"] + " ·"] * 8)
            self.assertIn(labels["offline.requiresConnection"], external.first.aria_snapshot())
            page.locator('nav a[href="#source:oregon"]').first.tap()
            expect(page.locator(":target")).to_have_id("source:oregon")
            expect(external.first).to_be_in_viewport()
        self.assertEqual(len(local.requests), 6)

    def test_host_locale_data_and_js_ui_keys_match_python(self):
        extra = {"locale-check.html": b'<!doctype html><html lang="en"><title>Locale test</title>',
                 "intl.mjs": (ROOT / "knowledge/intl.mjs").read_bytes(),
                 "controls.mjs": (ROOT / "locales/controls.mjs").read_bytes()}
        local = self.local(extra, scripts=True)
        page = local.open("locale-check.html")
        tables = {key: dict(values) for key, values in dictionaries().items()}
        pages = [self.reader.read(row["id"], "pt-BR") for row in self.catalog["records"]]
        tags = [None, "PT-br", "pt-PT", "pt-BR-1990", "ar-EG", "es-MX"]
        result = page.evaluate("""async ({pages, tables, tags}) => {
          const { displayFor } = await import('./intl.mjs');
          const { controls } = await import('./controls.mjs');
          const br = displayFor('pt-BR');
          const queries = ['germinacao','cotilédone','cotiledone','cotiledône','raiz'];
          const labels = tags.map(tag => {
            const ui = controls(tag, tables);
            return [ui.lang, ui.dir, ui.fallback, Object.keys(tables.en).map(key => ui.text(key))];
          });
          let rejectsMissing = false;
          try { controls('pt-BR', tables).text('absent'); } catch { rejectsMissing = true; }
          const counts = Object.keys(tables).map(tag =>
            [0,1234,90123,321654987].map(count => new Intl.NumberFormat(tag).format(count)));
          return { labels, counts, rejectsMissing, dates: [br.date('2026-12-28'), br.number(1234.5),
            br.measurement(2.5, 'centimeter').replaceAll('\u00a0',' ')],
            ids: queries.map(q => br.meanings(pages,q).map(page => page.id)) };
        }""", {"pages": pages, "tables": tables, "tags": tags})
        self.assertTrue(result["rejectsMissing"])
        self.assertEqual(result["counts"], [[controls(tag).count(n) for n in (0, 1234, 90123, 321654987)]
                                            for tag in tables])
        self.assertEqual(result["dates"], ["28/12/2026", "1.234,5", "2,5 cm"])
        self.assertEqual(result["ids"], [["learning-object:seedling-stages"], ["concept:cotyledon"],
                                         ["concept:cotyledon"], [], ["concept:plant-root", "concept:polynomial-root"]])
        for tag, actual in zip(tags, result["labels"], strict=True):
            ui = controls(tag)
            self.assertEqual(actual, [ui.lang, ui.direction, ui.fallback, [ui.labels[key] for key in tables["en"]]])
        self.assertEqual(len(local.requests), 3)
