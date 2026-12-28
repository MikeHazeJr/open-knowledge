"""Exercise M2 resolution, M4 projects and M6 restored guest routes with M5 offline."""

import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect

from knowledge import learner
from knowledge.bundle import load
from knowledge.formats import ROOT
from knowledge.proof import filename
from offline.package import build as build_edition
from reader.__main__ import build as build_reader
from studio.tests.test_browser import (
    APP, AT, HOME, PREVIEW, STUDIO, TERM, StudioBrowser, choose, confirm, download, press,
)


class CombinedTests(StudioBrowser):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Exercise real builds. No generated host belongs to any guest artifact.
        work = Path(cls.enterClassContext(TemporaryDirectory(dir=STUDIO / "dist")))
        build_reader(work / "atlas")
        edition = build_edition(load(), preview=True)
        archive = work / "reading.zip"
        edition.save(archive)
        edition.restore(archive, work / "edition")
        catalog = (PREVIEW / "reader/catalog.json").read_bytes()
        for path in ("atlas/text/catalog.json", "edition/catalog.json"):
            if (work / path).read_bytes() != catalog:
                raise AssertionError("Combined example catalogs differ")
        for directory in ("atlas", "edition"):
            for path in (work / directory).rglob("*"):
                if path.is_file():
                    cls.assets[HOME + path.relative_to(work).as_posix()] = path
        for lang in ("en", "pt-BR"):
            cls.assets[HOME + "atlas/index.html?lang=" + lang] = work / "atlas/index.html"

        script = work / "studio.js"
        subprocess.run([
            STUDIO / "node_modules/.bin/esbuild", "tests/combined.mjs", "--bundle", "--format=iife",
            "--target=es2022", "--legal-comments=inline", "--log-level=error", "--outfile=" + str(script),
        ], cwd=STUDIO, check=True)
        style = work / "style.css"
        style.write_bytes((PREVIEW / "style.css").read_bytes() + b"\n" + (ROOT / "activities/activities.css").read_bytes())
        cls.assets[HOME + "studio.js"] = script
        cls.assets[HOME + "style.css"] = style

    def test_new_read_after_clear_reaches_atlas_activity_project_and_restored_edition(self):
        for lang in ("en", "pt-BR"):
            for target in ("learning-object:two-notes/reason", "learning-object:two-checks/predict"):
                with self.subTest(language=lang, target=target):
                    self.exercise(lang, target)

    def exercise(self, lang, target):
        marker = "Fictional notebook title 734"
        if lang == "en":
            record, clear, save = "Record visits", "Clear history", "Save"
            files, records, notebook = "Privacy & files", "Download learner JSON", "Download notebook Markdown"
        else:
            record, clear, save = "Registrar visitas", "Limpar histórico", "Salvar"
            files = "Privacidade e arquivos"
            records, notebook = "Baixar registros em JSON", "Baixar caderno em Markdown"
        page = self.open(width=375, fixed=True)
        page.locator("#language").select_option(lang)
        press(page, record)
        confirm(page, record)
        choose(page, TERM)
        page.locator("#section-visits").press("Enter")
        page.get_by_role("searchbox").fill("algebra")
        press(page, clear)
        confirm(page, clear)
        choose(page, target)

        def switch(edition):
            page.locator("#language").select_option(edition)
            expect(page.locator(".ok-activity")).to_have_attribute("lang", edition)
            atlas = "./atlas/index.html?lang=" + edition + "#" + target
            offline = "./edition/" + filename(edition, self.reader.default) + "#" + target
            expect(page.locator("#guest")).to_have_attribute("href", atlas)
            expect(page.locator("#offline")).to_have_attribute("href", offline)
            expect(page.locator(".entry")).to_have_count(1)

        # A language change is context even while recording. Resume in
        # that edition, then switch back at the exact activity passage.
        other = "pt-BR" if lang == "en" else "en"
        switch(other)
        page.locator("#history-button").press("Enter")
        choose(page, "concept:true-leaf/distinguish")
        resume = "Retomar" if other == "pt-BR" else "Resume"
        page.get_by_role("button", name=re.compile("^" + resume)).press("Enter")
        expect(page.locator(".entry")).to_contain_text(target)
        expect(page.locator(".ok-activity")).to_have_attribute("lang", other)
        switch(lang)
        project = page.locator(".ok-activity [data-project]")
        project.press("Enter")
        dialog = page.get_by_role("dialog")
        expect(dialog.locator(".links bdi")).to_have_text(["project:leaf-story", target])
        page.keyboard.press("Escape")
        expect(project).to_be_focused()
        project.press("Enter")
        dialog.locator("input[required]").fill(marker)
        press(dialog, save)
        expect(page.locator(".entry")).to_have_count(1)
        page.get_by_role("searchbox").fill(marker)
        self.assert_fits(page)

        heading = self.reader.read(target, lang)["levels"][0]["label"]["text"]
        for link in ("#guest", "#offline"):
            with page.context.expect_page() as event:
                page.locator(link).press("Enter")
            guest = event.value
            expect(guest.locator("html")).to_have_attribute("lang", lang)
            expect(guest.locator(":focus")).to_have_id(target)
            expect(guest.locator(":focus")).to_contain_text(heading)
            self.assertTrue(guest.evaluate("window.opener === null"))
            self.assertTrue(guest.url.endswith("#" + target))
            self.assertFalse(guest.evaluate("""text => [location.href, document.documentElement.outerHTML,
                JSON.stringify(history.state)].some(field => field.includes(text))""", marker))
            self.assertEqual(guest.evaluate("localStorage.length + sessionStorage.length"), 0)
            guest.close()
            expect(page.get_by_role("searchbox")).to_have_value(marker)
        self.assertEqual(page.url, APP)
        press(page, files)
        self.assertEqual(learner.restore(download(page, records)), {
            **learner.empty(), "visits": [{"target": target, "at": AT}],
        })
        private = download(page, notebook).decode()
        self.assertIn(marker, private)
        self.assertIn(target, private)
        self.assertIn("project:leaf-story", private)
        self.assertNotIn(TERM, private)
