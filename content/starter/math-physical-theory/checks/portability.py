"""Optional cross-engine check of the trusted draft's offline reading files."""

import argparse
from pathlib import Path

from playwright.sync_api import Expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, launch
from knowledge import bundle, proof
from offline.package import build

from .reconcile import STARTER
from .typography import wrapped_numbers

TIMEOUT = 120_000
expect = Expect()
expect.set_options(timeout=TIMEOUT)


def visit(browser, files, *, locale, width, engine):
    small = width == 320
    local = LocalFiles(browser, files, width=width, scripts=True, touch=small)
    try:
        # Firefox and WebKit can reject offline navigations before a test
        # route runs. All three use the same in-memory allowlist and abort
        # every other request. Chromium also emulates an offline connection.
        if engine != "chromium":
            local.context.set_offline(False)
        local.block_storage()
        local.page.set_default_timeout(TIMEOUT)
        start = "question:mpt-bars/blocks"
        page = local.open(proof.filename(locale, "en"), start)
        expect(page.locator("html")).to_have_attribute("lang", locale)
        expect(page.locator("h3:focus")).to_have_id(start)
        for enlarged in (False, True):
            if enlarged:
                enlarge(page)
            expect(page.locator("table tbody td")).to_have_count(32)
            if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                raise AssertionError(f"{locale} {width} enlarged={enlarged} horizontal overflow")
            split = wrapped_numbers(page)
            if split:
                raise AssertionError(f"{locale} {width} enlarged={enlarged} split numbers {split}")

        occurrence = "question:mpt-middle/compare/gap"
        term = page.locator(f'summary[id="{occurrence}"]')
        if small:
            term.tap()
        else:
            term.click()
        link = term.locator("..").locator('a[href^="?view="]')
        if small:
            link.tap()
        else:
            link.click()
        expect(page.locator("h3:focus")).to_have_id("concept:mpt-residual/idea")
        back = page.locator("h3:focus").locator("..").locator(f'a[href="#{occurrence}"]')
        back.click()
        expect(page.locator("summary:focus")).to_have_id(occurrence)
        expect(page.locator("html")).to_have_attribute("lang", locale)
        if local.context.cookies():
            raise AssertionError("Unexpected cookies")
    finally:
        local.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="verify the local ZIP against the trusted build first")
    parser.add_argument("--engine", choices=("chromium", "firefox", "webkit"), default="chromium")
    args = parser.parse_args()
    edition = build(bundle.load(STARTER), preview=True)
    if args.archive:
        edition.verify(args.archive)
    with sync_playwright() as driver:
        if args.engine == "chromium":
            browser = launch(driver)
        else:
            engine = getattr(driver, args.engine)
            browser = engine.launch(headless=True, executable_path=engine.executable_path, timeout=TIMEOUT)
        try:
            for width in (320, 1366):
                for lang in ("en", "pt-BR"):
                    visit(browser, edition.files, width=width, locale=lang, engine=args.engine)
                    print(args.engine, browser.version, width, lang, "OK", flush=True)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
