"""Real draft entry points. Run this module with chromium or webkit for both engines."""

import argparse
import base64
import gzip
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urlsplit

from accessibility.browser import LocalFiles, enlarge, surface
from activities import motion
from activities.tests.test_contract import Inspector
from activities.tests.test_workshop import NO_STATE
from knowledge import bundle
from knowledge.formats import Invalid
from knowledge.reader import Reader
from reader.tests.browser import Browser, expect

FILES = {"en": "index.html", "pt-BR": "pt-BR.html"}
MODELS = ("timing", "automaton")
HOST = """<!doctype html><html lang="en" dir="rtl"><meta charset="utf-8">
<link rel="stylesheet" href="activities/activities.css"><link rel="stylesheet" href="activities/motion.css">
<title>Two mounts</title><main><div id="a"></div><div id="b"></div></main>
<script type="module">
import { mountMotionLab } from './activities/motion-labs.mjs'
window.aLab = mountMotionLab(document.querySelector('#a'), {model:'timing', locale:'en'})
window.bLab = mountMotionLab(document.querySelector('#b'), {model:'automaton', locale:'pt-BR'})
</script></html>"""


def rows(model, lang):
    if model == "timing":
        data = [[f"{n} s", f"{2 + 3*n} m", f"{x} m"] for n, x in enumerate([2, 3.875, 8, 12.125, 14])]
    else:
        x = [0, 2, 3.464, 4, 3.464, 2, 0, -2, -3.464, -4, -3.464, -2, 0]
        data = [[f"{n*30}°", f"{n/2:g} s", f"{d} cm"] for n, d in enumerate(x)]
    return [[cell.replace(".", ",") for cell in row] for row in data] if lang == "pt-BR" else data


def build(directory):
    return subprocess.run([sys.executable, "-m", "activities.motion", directory],
                          cwd=motion.HERE.parent, capture_output=True)


class Motion(Browser):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.work = Path(temporary.name)
        original = cls.work / "first"
        build(original).check_returncode()
        cls.moved = original.rename(cls.work / "moved copy")
        cls.files = {file.name: file.read_bytes() for file in cls.moved.iterdir()}

    def open(self, file, fragment="", *, width=320, touch=False, scripts=True, files=None, reduced=True, history=True):
        host = LocalFiles(self.browser, files or self.files, width=width, touch=touch, scripts=scripts,
                          offline_after_load=self.engine == "webkit")
        self.addCleanup(host.close)
        host.context.add_init_script(NO_STATE)
        if not history:
            host.context.add_init_script("""
              for (const name of ['pushState','replaceState']) {
                history[name] = () => { throw new DOMException('No history', 'SecurityError') }
              }
            """)
        host.page.on("console", lambda msg: host.errors.append(msg.text) if msg.type == "error" else None)
        page = host.open(file, fragment)
        if not reduced:
            # WebKit may deliver the preference change a frame after the
            # emulation call. Enter must go to the actual visible button.
            page.emulate_media(reduced_motion="no-preference")
            expect(page.locator("[data-run]").first).to_be_visible()
        if scripts:
            self.addCleanup(lambda: self.assertEqual(page.evaluate("stateAccess"), 0))
        if not files:
            self.addCleanup(lambda: self.assertEqual(host.requests, [(file, len(self.files[file]))]))
        return page

    def test_reproducible_files_links_assets_hashes_and_pending_draft_only(self):
        other = self.work / "second"
        build(other).check_returncode()
        self.assertNotEqual(build(other).returncode, 0)
        self.assertEqual(self.files, {file.name: file.read_bytes() for file in other.iterdir()})
        self.assertEqual(set(self.files), set(FILES.values()))
        pages = {name: Inspector(data.decode()) for name, data in self.files.items()}
        for name, page in pages.items():
            data = self.files[name]
            self.assertLess(len(data), 100 * 1024)
            self.assertEqual(len(page.ids), len(set(page.ids)))
            self.assertEqual((page.scripts, page.descriptions, page.bad), (1, 2, []))
            self.assertEqual([item["data-asset"] for item in page.assets], ["motion-timing", "motion-automaton"])
            for asset in page.assets:
                self.assertEqual([asset["data-" + key] for key in ("origin", "rights", "revision")],
                                 ["original", "pending", "1"])
            self.assertNotRegex(data, rb"fetch\(|url\(|localStorage|sessionStorage|indexedDB|sendBeacon")
            for kind in (b"script", b"style"):
                body, = re.findall(b"<" + kind + rb"\b[^>]*>(.*?)</" + kind + b">", data, re.S)
                self.assertIn(b"sha256-" + base64.b64encode(sha256(body).digest()), data)
            partner, payload = re.findall(rb'<template data-edition="([^"]+)">([^<]+)</template>', data)[0]
            self.assertNotEqual(name, FILES[partner.decode()])
            alternate = self.files[FILES[partner.decode()]].split(b"<body>")[1].split(b"<template")[0]
            self.assertEqual(gzip.decompress(base64.b64decode(payload, validate=True)), alternate)
            for href in page.links:
                url = urlsplit(href)
                if url.scheme:
                    self.assertEqual(url.scheme, "https")
                    self.assertIn(url.netloc, ("registry.khronos.org", "lipa.physics.oregonstate.edu"))
                else:
                    self.assertFalse(url.query or url.netloc)
                    self.assertIn(url.path or name, pages)
                    if url.fragment:
                        self.assertIn(url.fragment, pages[url.path or name].ids)
        package = bundle.load(motion.PILOT)
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(package)
        package["editorial"]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "paired"):
            motion.passages(package)

    def verify_selection(self, root, expected):
        expect(root.locator("tr[aria-current=true] bdi")).to_have_text(expected)
        expect(root.get_by_role("slider")).to_have_attribute("aria-valuetext", expected[0])
        for cell in expected:
            expect(root.get_by_role("status")).to_contain_text(cell)
        self.assertTrue(root.evaluate("""el => {
          const text = path => el.querySelector(path).textContent
          const cue = '[data-transcript] li[data-selected] '
          return text('svg desc') === text('[data-description] p') &&
            text('svg desc') === text(cue+'[data-visual]') &&
            text('[data-current-caption]') === text(cue+'[data-caption]') &&
            text('[data-result]') === text(cue+'[data-summary]')
        }"""))

    def test_both_editions_all_keyboard_steps_and_independent_reset(self):
        for lang, file in FILES.items():
            page = self.open(file, "timing-model", width=1160)
            self.focused(page, "timing-model")
            page.keyboard.press("Tab")
            expect(page.locator("[data-motion=timing] input[type=range]")).to_be_focused()
            for model in MODELS:
                with self.subTest(lang=lang, model=model):
                    root = page.locator(f"[data-motion={model}]")
                    self.assertEqual(root.get_by_role("slider").count(), 1)
                    expect(root.locator("[data-run]")).to_be_hidden()
                    slider = root.get_by_role("slider")
                    choices = rows(model, lang)
                    slider.press("Home")
                    slider.press("ArrowLeft")
                    for i, expected in enumerate(choices):
                        if i:
                            slider.press("ArrowRight")
                        self.verify_selection(root, expected)
                        if model == "automaton":
                            x, y = root.locator("[data-motion-part=pin]").evaluate(
                                "el => [el.transform.baseVal[0].matrix.e, el.transform.baseVal[0].matrix.f]")
                            distance = float(expected[2].split()[0].replace(",", "."))
                            self.assertAlmostEqual((x - 260) / 18, distance, delta=.000501)
                            self.assertAlmostEqual((x - 260)**2 + (y - 198)**2, 72**2, delta=.005)
                    slider.press("ArrowRight")
                    self.verify_selection(root, choices[-1])
                    expect(root.locator("[data-step]").last).to_have_attribute("aria-disabled", "true")
            page.locator("[data-motion=timing] [data-reset]").press("Enter")
            self.verify_selection(page.locator("[data-motion=timing]"), rows("timing", lang)[1])
            self.verify_selection(page.locator("[data-motion=automaton]"), rows("automaton", lang)[-1])
            page.locator("[data-motion=automaton] [data-reset]").press("Space")
            self.verify_selection(page.locator("[data-motion=automaton]"), rows("automaton", lang)[1])

    def test_touch_language_back_forward_text_route_and_pilot_return(self):
        for lang, file in FILES.items():
            other = "en" if lang == "pt-BR" else "pt-BR"
            page = self.open(file, "timing-model", touch=True)
            timing = page.locator("[data-motion=timing]")
            bird = page.locator("[data-motion=automaton]")
            timing.locator("[data-step]").last.tap()
            timing.locator("[data-step]").last.tap()
            timing.locator("[data-answer] summary").tap()
            timing.locator("[data-text]").tap()
            expect(timing.locator("figure")).to_be_hidden()
            expect(timing.locator("[data-table] table")).to_be_visible()
            expect(timing.locator("[data-description] p")).to_be_visible()
            timing.locator(".motion-foot a").first.tap()
            self.focused(page, "automaton-model")
            bird.locator("[data-step]").last.tap()
            bird.locator("[data-transcript] summary").tap()
            bird.locator(".motion-foot a[hreflang]").tap()

            def check(edition, target):
                expect(page.locator("html")).to_have_attribute("lang", edition)
                self.focused(page, target)
                self.assertEqual(page.url.split("#")[-1], target)
                self.assertEqual(page.evaluate("history.state"), {"edition": edition})
                self.verify_selection(timing, rows("timing", edition)[3])
                self.verify_selection(bird, rows("automaton", edition)[2])
                expect(timing.locator("figure")).to_be_hidden()
                expect(timing.locator("[data-answer] p").first).to_be_visible()
                expect(bird.locator("[data-transcript] ol")).to_be_visible()

            check(other, "automaton-model")
            page.go_back()
            check(lang, "automaton-model")
            page.go_forward()
            check(other, "automaton-model")
            bird.locator(".motion-links a").last.tap()
            self.focused(page, "concept:displacement/idea")
            entry = page.locator(".motion-pilot article").last
            entry.locator("a[hreflang]").tap()
            check(lang, "concept:displacement/idea")
            entry.locator("a").first.tap()
            self.focused(page, "automaton-model")
            bird.locator("[data-reset]").tap()
            self.verify_selection(bird, rows("automaton", lang)[1])
            self.verify_selection(timing, rows("timing", lang)[3])
            timing.locator("[data-text]").tap()
            expect(timing.locator("figure")).to_be_visible()
            surface(page, targets="button,summary,.ok-text,input[type=range],nav a,.motion-foot a")
            enlarge(page)
            surface(page, targets="button,summary,.ok-text,input[type=range],nav a,.motion-foot a")

    def test_language_link_still_works_without_history_or_storage(self):
        page = self.open("pt-BR.html", "automaton-model", width=370, history=False)
        root = page.locator("[data-motion=automaton]")
        slider = root.get_by_role("slider")
        slider.press("Home")
        page.keyboard.press("Tab")
        expect(root.locator("[data-step]").first).to_be_focused()
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        page.keyboard.press("Enter")
        root.locator("[data-text]").press("Space")
        self.verify_selection(root, rows("automaton", "pt-BR")[2])
        page.locator('[data-switch][hreflang="en"]').press("Enter")
        expect(page.locator("html")).to_have_attribute("lang", "en")
        self.focused(page, "automaton-model")
        self.verify_selection(root, rows("automaton", "en")[2])
        expect(root.locator("figcaption")).to_be_hidden()
        expect(root.locator("[data-description] p")).to_be_visible()
        root.locator("[data-reset]").press("Enter")
        self.verify_selection(root, rows("automaton", "en")[1])

    def test_script_free_all_tables_transcripts_and_pilot_excerpts(self):
        reader = Reader(bundle.load(motion.PILOT), preview=True)
        for lang, file in FILES.items():
            page = self.open(file, scripts=False)
            for model in MODELS:
                root = page.locator(f"[data-motion={model}]")
                self.assertEqual(root.get_by_role("slider").count(), 0)
                root.locator("[data-text]").check()
                expect(root.locator("figcaption")).to_be_hidden()
                for summary in root.locator("summary").all():
                    summary.press("Enter")
                table = root.locator("tbody tr").evaluate_all(
                    "rs => rs.map(r => Array.from(r.cells, c => c.textContent))")
                self.assertEqual(table, rows(model, lang))
                if model == "automaton":
                    # The first two headers are single words in both editions.
                    # Keep them intact even with the longer Portuguese third header.
                    self.assertTrue(root.locator("thead th").evaluate_all("""headers =>
                        headers.slice(0, 2).every(header => {
                          const range = document.createRange()
                          range.selectNodeContents(header)
                          return range.getClientRects().length === 1
                        })"""))
                expect(root.locator("[data-transcript] li")).to_have_count(len(table))
                expect(root.locator("[data-assumptions] p").last).to_be_visible()
                expect(root.locator("[data-answer] p").last).to_be_visible()
            for target in motion.TARGETS:
                level, = reader.read(target, lang)["levels"]
                expected = "".join(term if isinstance(term, str) else term["text"] for term in level["body"])
                expect(page.locator(f'[id="{target}"] + p')).to_have_text(expected)
            surface(page)
            enlarge(page)
            surface(page)

    def test_optional_play_pause_replay_and_live_motion_preference(self):
        page = self.open("index.html", width=1100, reduced=False)
        timing = page.locator("[data-motion=timing]")
        bird = page.locator("[data-motion=automaton]")
        for model, root in zip(MODELS, (timing, bird)):
            slider = root.get_by_role("slider")
            slider.press("Home")
            play = root.locator("[data-run]")
            play.press("Enter")
            expect(root).to_have_attribute("data-running", "")
            expect(slider).not_to_have_value("0")
            play.press("Enter")
            expect(root).not_to_have_attribute("data-running", "")
            index = int(slider.input_value()) // (1 if model == "timing" else 30)
            self.verify_selection(root, rows(model, "en")[index])
            slider.press("End")
            play.press("Enter")
            expect(slider).to_have_value("0")
            expect(root).not_to_have_attribute("data-running", "", timeout=12000)
            self.verify_selection(root, rows(model, "en")[-1])
        timing.locator("[data-run]").press("Enter")
        bird.locator("[data-run]").press("Enter")
        expect(timing).not_to_have_attribute("data-running", "")
        expect(bird).to_have_attribute("data-running", "")
        page.emulate_media(reduced_motion="reduce")
        expect(bird.locator("[data-run]")).to_be_hidden()
        expect(bird).not_to_have_attribute("data-running", "")
        expect(bird.get_by_role("slider")).to_be_focused()

    def test_embedded_rtl_host_retains_focus_across_translation_and_teardown(self):
        files = {"host.html": HOST.encode()}
        for path in motion.HERE.iterdir():
            if path.suffix in (".css", ".mjs"):
                files["activities/" + path.name] = path.read_bytes()
        page = self.open("host.html", files=files)
        a = page.locator("#a")
        b = page.locator("#b")
        a.get_by_role("slider").press("End")
        b.get_by_role("slider").press("ArrowRight")
        self.assertFalse(page.evaluate("bLab.setLocale('pt-PT')"))
        self.assertTrue(page.evaluate("bLab.setLocale('en')"))
        expect(b.get_by_role("slider")).to_be_focused()
        self.verify_selection(a, rows("timing", "en")[-1])
        self.verify_selection(b, rows("automaton", "en")[2])
        self.assertTrue(page.evaluate("aLab.setLocale('pt-BR')"))
        self.verify_selection(a, rows("timing", "pt-BR")[-1])
        surface(page)
        page.evaluate("aLab.destroy(); aLab.destroy(); bLab.destroy()")
        expect(page.locator("article")).to_have_count(0)
        self.assertFalse(page.evaluate("aLab.setLocale('en')"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=["chromium", "webkit"])
    Motion.engine = parser.parse_args().engine
    unittest.main(argv=[sys.argv[0]], verbosity=2)
