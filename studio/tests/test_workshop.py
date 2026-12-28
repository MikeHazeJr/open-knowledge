"""Run the optional Studio and the paired lesson in one private Atlas document."""

import base64
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from knowledge import bundle, learner
from knowledge.formats import Invalid
from offline import package, pilot
from reader import workshop
from reader.tests.browser import DOCUMENT, MIRROR, ROOT, LocalMirror, expect
from reader.tests.check_workshop import CONCEPT, ROUTE, TERM
from studio.tests.test_atlas import confirmed, files, leave, record, studio
from studio.tests.test_browser import STUDIO, confirm, download, press


def inspection(output, *flags):
    result = subprocess.run([sys.executable, "-m", "reader.workshop", *flags, output],
                            cwd=ROOT, capture_output=True, check=True)
    if b"Private inspection only" not in result.stdout:
        raise AssertionError("Missing draft warning")
    return {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob("*") if p.is_file()}


def exported(p, shell, lang):
    files(shell)
    raw = download(p, "Download learner JSON" if lang == "en" else "Baixar registros em JSON")
    p.keyboard.press("Escape")
    return learner.restore(raw)


class StudioWorkshop(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with TemporaryDirectory() as temp:
            cls.files = inspection(Path(temp) / "combined", "--studio")

    def test_private_inputs_media_and_unchanged_text(self):
        with TemporaryDirectory() as temp:
            plain = inspection(Path(temp) / "plain")
            output = Path(temp) / "rejected"
            for command in (["reader.workshop", "--studio", "--catalog", workshop.PILOT],
                            ["reader", "--studio", "--catalog", workshop.PILOT]):
                result = subprocess.run([sys.executable, "-m", *command, output], cwd=ROOT, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(output.exists())
            with patch.dict(workshop.PAIR, {"figures.mjs": "changed"}), self.assertRaises(Invalid):
                workshop.build(output, studio=True)
            self.assertFalse(output.exists())
        self.assertEqual(set(self.files), {*plain, "third-party-notices.txt"})
        for name, data in plain.items():
            if name != "index.html":
                self.assertEqual(self.files[name], data)
        self.assertEqual(self.files["third-party-notices.txt"],
                         (STUDIO / "dist/preview/third-party-notices.txt").read_bytes())
        html = self.files["index.html"].decode()
        script, = re.findall('<script type="module">(.*?)</script>', html, re.S)
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "';", html)
        self.assertNotIn("unsafe-eval", html)
        catalog = bundle.load(workshop.PILOT)
        pilot.check_draft(catalog)
        pilot.check_media(html, entry=True)
        self.assertEqual(pilot.embedded(html, "catalog"), catalog)
        self.assertEqual(self.files["text/catalog.json"], bundle.export(catalog))
        with self.assertRaises(Invalid):
            package.build(catalog)

    def trial(self, p, lang, length):
        hz, ms, wavelength = (100, 10, 1) if length == "0.5" else (50, 20, 2)
        expect(p.locator("html")).to_have_attribute("lang", lang)
        expect(p.locator("#trial-lifetime")).to_contain_text("Reloading" if lang == "en" else "Recarregar")
        expect(p.locator("#trial-length")).to_have_value(length)
        expect(p.locator("#trial-result")).to_contain_text(f"{hz} Hz · {ms} ms")
        model = p.locator(".ok-model")
        expect(model.locator("svg [data-value=frequency]")).to_have_text(f"{hz} Hz")
        expect(model.locator("tr[aria-current=true] bdi")).to_have_text(["1", str(wavelength), str(hz), str(ms)])
        if hz == 50:
            expect(model.locator("[data-value=effect]")).to_contain_text("100 Hz")
        self.layout(p)

    def test_term_trial_resume_bookmark_and_clear(self):
        for lang, other in [("en", "pt-BR"), ("pt-BR", "en")]:
            with self.subTest(lang=lang):
                self.journey(lang, other)

    def test_unavailable_dialog_and_script_free_return(self):
        p = self.open(ROUTE + TERM, storage="refused",
                      setup="HTMLDialogElement.prototype.showModal = () => { throw new Error('unavailable') }")
        p.locator("#studio-open").press("Enter")
        expect(p.locator("#studio-host")).to_have_count(0)
        expect(p.locator(".main-menu [role=alert]")).to_contain_text("keep reading")
        p.locator("#trial-length").select_option("1")
        self.trial(p, "en", "1")
        p.locator("#return-result").press("Enter")
        self.focused(p, TERM)
        self.assertEqual(p.evaluate("storageAccess"), [])

        p = self.open(ROUTE + TERM, scripts=False)
        p.locator(".source-choices a[hreflang=pt-BR]:visible").click()
        p.wait_for_url(MIRROR + "text/string-pt-BR.html#" + TERM)
        self.focused(p, TERM)
        p.locator("nav:visible a").first.click()
        p.wait_for_url(MIRROR + "text/catalog-pt-BR.html#" + TERM)
        self.focused(p, TERM)

    def test_direct_trial_and_refused_browser_copy(self):
        for lang in ("en", "pt-BR"):
            with self.subTest(lang=lang):
                en = lang == "en"
                p = self.open(ROUTE + TERM, locale=lang, storage="refused", mobile=True, width=320, reduced=True)
                p.locator("#trial-length").select_option("1")
                p.locator("[data-play]").tap()
                player = p.locator("[data-player]")
                expect(player).to_have_attribute("data-state", "playing")
                shell = studio(p)
                expect(player).to_have_attribute("data-state", "paused")
                expect(shell.locator("#studio-return")).to_have_text("Return to model" if en else "Voltar ao modelo")
                record(p, shell, lang)
                self.assertEqual(p.evaluate("storageAccess"), [])
                confirmed(p, shell, "Save in this browser" if en else "Salvar neste navegador")
                expect(shell.locator("#issue")).to_contain_text("Browser save failed" if en else "Falha ao salvar")
                expect(shell.locator("#history")).to_have_text("History off" if en else "Histórico desativado")
                leave(shell)
                self.focused(p, "trial-result")
                expect(player).to_have_attribute("data-state", "paused")
                self.trial(p, lang, "1")
                p.locator("#return-result").tap()
                self.focused(p, TERM)
                self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + TERM)
                self.assertEqual(p.evaluate("storageAccess"), ["localStorage"])
                self.assertEqual(len(self.requests), 1)

    def journey(self, lang, other):
        en = lang == "en"
        p = self.open(TERM, locale=lang, storage="refused", mobile=True, width=390, reduced=True)
        self.focused(p, TERM)
        initial = p.locator(".passage > .prose").inner_text()
        shell = studio(p)
        expect(shell.locator("#preview")).to_contain_text("Unpublished pilot" if en else "Piloto não publicado")
        expect(shell.locator("#history")).to_have_text("History off" if en else "Histórico desativado")
        self.assertEqual(exported(p, shell, lang), learner.empty())
        record(p, shell, lang)
        shell.locator("#passage-toggle").tap()
        shell.locator("#bookmark").tap()
        leave(shell)
        self.focused(p, TERM)
        p.keyboard.press("Space")
        p.keyboard.press("Tab")
        self.focused(p, "dive-" + TERM)
        p.keyboard.press("Enter")
        self.focused(p, CONCEPT)
        p.keyboard.press("Tab")
        self.focused(p, "open-workshop")
        p.keyboard.press("Enter")
        self.trial(p, lang, "0.5")
        p.locator("#trial-length").select_option("1")
        self.trial(p, lang, "1")
        p.locator("#trial-language").select_option(other)
        self.focused(p, "trial-result")
        self.trial(p, other, "1")
        p.locator("#return-result").tap()
        self.focused(p, CONCEPT)
        p.locator("#return-term").tap()
        self.focused(p, TERM)
        self.assertEqual(p.url, DOCUMENT + "?lang=" + other + "#" + TERM)
        p.go_forward()
        self.focused(p, CONCEPT)
        p.go_forward()
        self.trial(p, other, "1")

        # No model URL, settings, answers or extra visits in the learner snapshot.
        shell = studio(p)
        expect(shell.locator("#bookmark")).to_have_count(0)
        shell.locator("#language").select_option(lang)
        data = exported(p, shell, lang)
        self.assertEqual([v["target"] for v in data["visits"]], [TERM, CONCEPT])
        self.assertEqual(data, {**learner.empty(), "bookmarks": [TERM], "recordHistory": True,
                                "visits": data["visits"]})
        leave(shell)
        self.focused(p, "trial-result")
        self.trial(p, lang, "1")
        self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + ROUTE + CONCEPT)
        self.assertEqual(p.evaluate("Object.keys(history.state)"), ["atlas"])
        p.locator("#open-search").tap()
        shell = studio(p)
        shell.locator("#section-visits").tap()
        resume = re.compile("^Resume" if en else "^Retomar")
        shell.get_by_role("button", name=resume).tap()
        self.focused(p, CONCEPT)
        shell = studio(p)
        clear = "Clear history" if en else "Limpar histórico"
        press(shell, clear)
        confirm(p, clear)
        expect(shell.get_by_role("button", name=resume)).to_have_count(0)
        self.assertEqual(exported(p, shell, lang), {**learner.empty(), "bookmarks": [TERM], "recordHistory": True})
        shell.locator("#section-bookmarks").tap()
        shell.locator("#list .entry .jump").tap()
        self.focused(p, TERM)
        shell = studio(p)
        confirmed(p, shell, "Clear this tab only" if en else "Limpar apenas esta aba")
        self.assertEqual(exported(p, shell, lang), learner.empty())
        leave(shell)
        self.focused(p, TERM)
        p.locator("#open-workshop").tap()
        self.trial(p, lang, "1")
        self.assertEqual(p.evaluate("storageAccess"), [])
        self.assertEqual(len(self.requests), 1)
        p.reload()
        self.trial(p, lang, "0.5")
        p.locator("#return-workshop").tap()
        self.focused(p, TERM)
        self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + TERM)
        self.assertEqual(p.locator(".passage > .prose").inner_text(), initial)
        self.assertEqual(p.evaluate("storageAccess"), [])
        self.assertEqual(p.context.cookies(), [])
        self.assertEqual(len(self.requests), 2)
