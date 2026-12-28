"""Exercise the private artifact in Chromium and mobile WebKit without a listener."""

import argparse
import os
import shutil
from hashlib import sha256
from pathlib import Path

from playwright.sync_api import Expect, sync_playwright

from authoring.common import private_path, read_json
from authoring.culture.inspection import HERE, document

URL = "https://culture.test/desk/"
expect = Expect()
expect.set_options(timeout=30_000)


def fit(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url
    assert page.locator("iframe, img, audio, video, object, embed, a[download]").count() == 0
    assert page.evaluate("""() => [...document.querySelectorAll('a, button, input, select, summary')]
        .filter(e => e.getClientRects().length)
        .every(e => e.getBoundingClientRect().width >= 24 && e.getBoundingClientRect().height >= 24)""")


def capture(page, directory, title, errors):
    if directory:
        assert not errors, errors
        # Playwright 1.62 on WebKit injects a transient "body {}" style for
        # screenshot synchronization. Keep CSP enforced and verify that exact
        # mutation before classifying the browser's diagnostic as capture-only.
        page.evaluate("""() => {
            window.captureStyles = [];
            window.captureObserver = new MutationObserver(records => {
              for (const record of records)
                for (const node of record.addedNodes)
                  if (node.tagName === 'STYLE') window.captureStyles.push(node.textContent);
            });
            window.captureObserver.observe(document.head, {childList: true});
        }""")
        page.screenshot(path=directory / ("Open-Knowledge-" + title + ".png"),
                        full_page=True, caret="initial", timeout=60000)
        styles = page.evaluate("""() => {
            window.captureObserver.disconnect();
            return window.captureStyles;
        }""")
        if errors:
            assert page.context.browser.browser_type.name == "webkit"
            assert styles == ["body {}"] and len(errors) == 1, (styles, errors)
            assert errors[0].startswith("Refused to apply a stylesheet because its hash"), errors
            print("WebKit CSP blocked the empty Playwright capture style.", flush=True)
            errors.clear()
        assert page.evaluate("getComputedStyle(document.getElementById('desk')).display === 'flex'")


def exercise(browser, html, mobile, directory):
    engine = browser.browser_type.name
    context = browser.new_context(
        viewport={"width": 390 if mobile else 1440, "height": 844 if mobile else 960},
        has_touch=mobile, is_mobile=mobile, device_scale_factor=1, reduced_motion="reduce",
    )
    errors, requests = [], []

    def respond(route):
        requests.append(route.request.url)
        if route.request.url == URL and route.request.method == "GET":
            route.fulfill(content_type="text/html; charset=utf-8", body=html)
        else:
            route.abort()

    context.route("**/*", respond)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.set_default_timeout(30000)
    page.goto(URL + ("#pt-BR" if mobile else "#en"), timeout=120000)
    cards = page.locator(".tile")
    expect(cards).to_have_count(5)
    fit(page)
    if mobile and engine == "webkit":
        capture(page, directory, "Cultura-WebKit", errors)
    elif not mobile:
        capture(page, directory, "Culture-Chromium", errors)
    search = page.locator("#find")
    if mobile:
        page.locator('[data-kind="stories"]').tap()
        expect(cards).to_have_count(1)
        page.locator('[data-kind="any"]').tap()
        page.set_viewport_size({"width": 320, "height": 700})
        fit(page)
    else:
        page.keyboard.press("Tab")
        expect(page.locator(".skip")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator("#heading")).to_be_focused()
        page.keyboard.press("Tab")
        expect(search).to_be_focused()
    search.fill("Beethoven")
    expect(cards).to_have_count(2)
    page.locator("#source").select_option("pt")
    expect(cards).to_have_count(0)
    expect(page.locator("#empty")).to_be_visible()
    page.locator("#empty button").click()
    expect(search).to_be_focused()
    expect(cards).to_have_count(5)
    search.fill("historias sem data")
    expect(cards).to_have_count(1)
    page.locator("#dismiss").click()
    search.fill("referencial")
    expect(cards).to_have_count(1)
    expect(cards).to_have_id("work:hokusai-kanagawa")
    if mobile:
        cards.tap()
    else:
        cards.press("Enter")
    expect(page.locator("#topic")).to_be_visible()
    expect(page.locator("#heading")).to_be_focused()
    fit(page)
    if mobile:
        page.set_viewport_size({"width": 390, "height": 844})
    if engine == "webkit" or not mobile:
        capture(page, directory, "Gravura-WebKit" if mobile else "Print-Chromium", errors)
    page.locator("#reference summary").click()
    page.locator("#lang-en" if mobile else "#lang-pt-BR").click()
    expect(page.locator("#reference")).to_have_attribute("open", "")
    expect(page.locator("html")).to_have_attribute("lang", "en" if mobile else "pt-BR")
    page.locator("#topic").press("Enter")
    expect(page.locator(".passage mark")).to_have_text("camera position" if mobile else "posição da câmera")
    fit(page)
    page.go_back()
    expect(page.locator("#topic")).to_be_focused()
    page.locator(".back").press("Enter")
    expect(cards).to_have_count(1)
    expect(cards).to_be_focused()
    expect(search).to_have_value("referencial")
    page.locator("#dismiss").click()
    expect(cards).to_have_count(5)

    # Inspect all five work / edition pairs in both languages. Narrow WebKit
    # includes full reference details and term anchors at 320 CSS pixels.
    if mobile:
        page.set_viewport_size({"width": 320, "height": 700})
    if not mobile or engine == "webkit":
        for lang in ("en", "pt-BR"):
            page.locator("#lang-" + lang).click()
            for entry in read_json(HERE / "slate.json")["items"]:
                work, edition = entry["work"], entry["edition"]
                selector = f'[id="{work}"]'
                page.locator(selector).click()
                expect(page.locator("#topic")).to_be_visible()
                assert page.url.endswith(f"#{lang}/{work}/{edition['id']}")
                expect(page.locator(".edition code")).to_have_text(edition["identifier"])
                expect(page.locator(".edition .action")).to_have_attribute("href", edition["url"])
                page.locator("#reference summary").click()
                expect(page.locator("#reference")).to_have_attribute("open", "")
                expect(page.locator(".territories dd")).to_have_text(
                    ["Pending", "Pending", "Unassessed"] if lang == "en" else
                    ["Pendente", "Pendente", "Sem análise"])
                outgoing = page.locator('a[target="_blank"][rel="noreferrer noopener"]')
                assert outgoing.evaluate_all("links => links.map(a => a.href)") == [
                    edition["url"], entry["evidence"]["record"], entry["evidence"]["policy"]]
                fit(page)
                page.locator("#topic").click()
                expect(page.locator(".passage code")).to_have_text(entry["connection"]["target"])
                fit(page)
                page.locator(".back").click()
                expect(page.locator("#topic")).to_be_focused()
                page.locator(".back").click()
                expect(page.locator(selector)).to_be_focused()
    page.evaluate("location.hash = '#pt-BR/work:unknown/edition:unknown'")
    expect(page.locator("#heading")).to_have_text("Registro indisponível" if not mobile or engine == "webkit"
                                                 else "Record unavailable")
    expect(page.locator("a[target]")).to_have_count(0)
    page.locator(".back").click()
    expect(cards).to_have_count(5)
    assert requests == [URL], requests
    assert not errors, errors
    print(engine, browser.version, "mobile" if mobile else "desktop", "OK, one local request", flush=True)
    context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=("chromium", "webkit"))
    parser.add_argument("--screenshots", type=Path, help="New private folder outside this repository")
    args = parser.parse_args()
    if args.screenshots:
        private_path(args.screenshots).mkdir(mode=0o700)
    html = document().encode("utf-8")
    print("Inspection SHA-256", sha256(html).hexdigest(), flush=True)
    with sync_playwright() as pw:
        for name in ([args.engine] if args.engine else ["chromium", "webkit"]):
            engine = getattr(pw, name)
            executable = (os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
                          if name == "chromium" else engine.executable_path)
            browser = engine.launch(executable_path=executable, headless=True, timeout=120000)
            try:
                if name == "chromium":
                    exercise(browser, html, False, args.screenshots)
                exercise(browser, html, True, args.screenshots)
            finally:
                browser.close()


if __name__ == "__main__":
    main()
