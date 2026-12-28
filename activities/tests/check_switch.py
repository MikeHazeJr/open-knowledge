"""Optional cross-engine check using the reader's single-response loopback mirror."""

import argparse
import gzip
from pathlib import Path
import sys
import tempfile
import unittest

from playwright.sync_api import expect

from activities.preview import build
from activities.tests.test_workshop import NO_STATE
from reader.tests.browser import Browser
from reader.tests.measure import local_copy


class Switch(Browser):
    def test_one_document_then_offline_switch_and_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "workshop"
            build(directory)
            payload = gzip.compress((directory / "index.html").read_bytes(), mtime=0)
        with local_copy(payload) as (url, requests):
            for width in (1200, 320):
                with self.subTest(engine=self.engine, width=width):
                    self.try_models(url, width)
            self.assertEqual(requests, [True, True])

    def try_models(self, url, width):
        touch = width == 320
        with self.browser.new_context(
            viewport={"width": width, "height": 740}, reduced_motion="reduce", service_workers="block",
            has_touch=touch, is_mobile=touch and self.engine != "firefox",
        ) as context:
            context.add_init_script(NO_STATE)
            page = context.new_page()
            page.set_default_timeout(12000)
            requests, errors = [], []
            page.on("request", lambda r: requests.append(r.resource_type))
            page.on("pageerror", lambda error: errors.append(error.message))
            page.goto(url + "#string-model")
            context.set_offline(True)

            def activate(locator):
                if touch:
                    locator.tap()
                else:
                    locator.press("Enter")

            self.focused(page, "string-model")
            length = page.locator("[data-input=length]")
            length.select_option("1")
            result = page.locator("#string .ok-result")
            expect(result).to_contain_text("Down from 100 Hz")
            menu = "#string .ok-index" if touch else ".ok-top"
            activate(page.locator(menu + ' a[hreflang="pt-BR"]'))
            expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
            self.focused(page, "string-model")
            expect(length).to_have_value("1")
            expect(result).to_contain_text("Caiu de 100 Hz")
            expect(page.locator("#string tr[aria-current=true] bdi")).to_have_text(["1", "2", "50", "20"])
            page.go_back()
            expect(page.locator("html")).to_have_attribute("lang", "en")
            self.focused(page, "string-model")
            expect(result).to_contain_text("50 Hz · 20 ms")
            page.go_forward()
            expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
            self.focused(page, "string-model")
            activate(page.locator('#interval a[href="#interval-model"]'))
            self.focused(page, "interval-model")
            day = page.locator("[data-input=day]")
            day.select_option("4.5")
            page.locator("[value=present]").check()
            activate(page.locator('#interval .ok-languages a[hreflang="en"]'))
            self.focused(page, "interval-model")
            expect(day).to_have_value("4.5")
            expect(page.locator("#interval tr[aria-current=true] bdi")).to_have_text(["Leaf visible", "4", "4.5", "0.5"])
            expect(length).to_have_value("1")
            activate(page.locator("#interval [data-reset]"))
            expect(day).to_have_value("5")
            expect(length).to_have_value("1")
            activate(page.locator("#string [data-reset]"))
            expect(result).to_contain_text("100 Hz · 10 ms")
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            self.assertEqual(page.evaluate("stateAccess"), 0)
            self.assertEqual(requests, ["document"])
            self.assertEqual(errors, [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=["chromium", "firefox", "webkit"])
    Switch.engine = parser.parse_args().engine
    unittest.main(argv=[sys.argv[0]], verbosity=2)
