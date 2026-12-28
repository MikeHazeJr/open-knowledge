"""Optional cross-lane check with the real, trusted Atlas reader in an integrated checkout.

The only inputs are disposable, fictional test materials. Nothing leaves the temporary directory.
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from knowledge import bundle
from knowledge.formats import decode
from knowledge.reader import Reader

from authoring.common import Refusal, fingerprint, today
from authoring.editing import owners
from authoring.tests.support import approve, authorize, bilingual, card_binding, start


class AtlasTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.find_spec("reader")
        self.assertTrue(spec and spec.origin
                        and all((Path(spec.origin).parent / name).is_file()
                                for name in ("__main__.py", "routes.mjs", "app.mjs", "index.html")),
                        "Run from a trusted checkout with the M2 reader available.")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def build(self, name, data, *, accepted=False):
        source = self.folder / (name + ".json")
        source.write_bytes(data)
        output = self.folder / (name + "-atlas")
        result = subprocess.run([sys.executable, "-m", "reader", str(output), "--catalog", str(source)],
                                capture_output=True, text=True, check=False)
        if accepted:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((output / "index.html").is_file())
            self.assertEqual((output / "text" / "catalog.json").read_bytes(), data)
            return output
        self.assertEqual(result.returncode, 2)
        self.assertFalse(output.exists())

    def test_drafts_refused_and_disposable_complete_selection_preserved_byte_for_byte(self):
        journal = start(self.folder / "work", bilingual(), refs=[card_binding()])
        self.build("draft", bundle.export(journal.current.catalog))
        approve(journal)
        proof = journal.current.proof("owner", today())
        self.build("proof", proof)
        authorize(journal)
        # Simulate the integration owner only inside the disposable fixture.
        package = decode(proof)
        package["mode"] = "published"
        self.assertEqual(journal.current.verify_authorization(today()), fingerprint(package))
        output = self.build("complete", bundle.export(package), accepted=True)
        guest = Reader(bundle.load(output / "text" / "catalog.json"))
        for locale in ("en", "pt-BR"):
            level = guest.read("marker/spot", locale)["levels"][0]
            self.assertEqual(level["lang"], locale)
            self.assertFalse(level["fallback"])
        self.check_offline_atlas((output / "index.html").read_bytes())

    def check_offline_atlas(self, html):
        document = "https://atlas.test/index.html"
        requests, problems = [], []

        def respond(route):
            url = route.request.url.split("?")[0].split("#")[0]
            requests.append(url)
            if url == document:
                route.fulfill(body=html, content_type="text/html; charset=utf-8")
            else:
                route.abort()

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, timeout=120000,
                                         executable_path=os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None)
            try:
                page = browser.new_page(offline=True, viewport={"width": 320, "height": 740},
                                        reduced_motion="reduce")
                page.set_default_timeout(60000)
                expect.set_options(timeout=30000)
                page.route("**/*", respond)
                page.on("pageerror", lambda exc: problems.append(str(exc)))
                page.add_init_script("""
                    window.accesses = []
                    for (const key of ['localStorage', 'sessionStorage', 'indexedDB']) {
                      Object.defineProperty(window, key, {
                        get() {
                          window.accesses.push(key)
                          throw new DOMException('Storage disabled', 'SecurityError')
                        }
                      })
                    }
                """)
                for tag, text, source in (("en", "One mark.", "Card"), ("pt-BR", "Uma marca.", "Ficha")):
                    page.goto(document + "?lang=" + tag + "#concept:marker/spot")
                    expect(page.locator(":focus")).to_have_id("concept:marker/spot")
                    expect(page.locator(".prose")).to_have_attribute("lang", tag)
                    expect(page.locator(".prose")).to_have_text(text)
                    expect(page.locator(".fallback, .unreviewed, .notice")).to_have_count(0)
                    expect(page.locator(".claim .evidence")).to_contain_text("Test row 1")
                    link = page.locator('[id="citation-claim:marker-source:card"]')
                    expect(link).to_have_text(source)
                    link.press("Enter")
                    expect(page.locator(":focus")).to_have_id("source:card")
                    expect(page.locator("h1 bdi")).to_have_attribute("lang", tag)
                    self.assertEqual(page.evaluate("window.accesses"), [])
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                self.assertEqual(page.context.cookies(), [])
                self.assertEqual(requests, [document, document])
                self.assertEqual(problems, [])
            finally:
                browser.close()

    def test_owner_form_and_atlas_agree_on_pending_reader_issues(self):
        for case in ("initial-language", "embedded-language"):
            with self.subTest(case=case):
                draft = bilingual()
                if case == "initial-language":
                    draft["defaultLocale"] = "pt-BR"
                else:
                    owners(draft)["concept:marker"]["levels"][0]["body"]["pt-BR"] = [
                        "Uma ficha de teste chamada ", {"text": "Marker", "lang": "en", "dir": "ltr"}]
                journal = start(self.folder / (case + "-work"), draft, refs=[card_binding()])
                approve(journal)
                with self.assertRaisesRegex(Refusal, "Atlas"):
                    journal.current.receipt_form("owner", today())
                candidate = decode(journal.current.proof("owner", today()))
                candidate["mode"] = "published"
                self.build(case, bundle.export(candidate))


if __name__ == "__main__":
    unittest.main(verbosity=2)
