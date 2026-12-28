"""Exercise a moved draft pilot without a server. Print metadata only."""

import argparse
from contextlib import closing
from itertools import product
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import Error, expect, sync_playwright

from accessibility.browser import LocalFiles, ORIGIN, PREFIX, launch
from accessibility.check_workshop import CONTROLS, LENGTHS, check_mode, short
from knowledge.formats import Invalid, encode
from knowledge.proof import filename
from locales import LAUNCH
from offline.pilot import CONCEPT, TERM, prepare, reopen

WORKSHOP = "~workshop/" + CONCEPT
DENY_STORAGE = """
window.storageAttempts = [];
for (const key of ['localStorage', 'sessionStorage', 'indexedDB', 'caches']) {
  Object.defineProperty(window, key, {get() {
    storageAttempts.push(key);
    throw new DOMException('Storage refused', 'SecurityError');
  }});
}
"""


class PilotFiles(LocalFiles):
    def _allows_query(self, key, query):
        if key in ("text/index.html", "text/catalog-pt-BR.html"):
            return super()._allows_query(key, query)
        return key == "index.html" and query in ("lang=en", "lang=pt-BR")


def check_position(page, lang, path, target):
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("#language")).to_have_value(lang)
    expect(page.locator(":focus")).to_have_id(target)
    expect(page.locator(":focus")).to_be_in_viewport(ratio=0.8)
    expect(page.locator("#app [data-fallback]")).to_have_count(0)
    if page.url != ORIGIN + PREFIX + f"index.html?lang={lang}#{path}":
        raise Invalid("pilot lost the selected language or exact passage")
    if page.evaluate("""navigator.onLine || storageAttempts.length ||
                        document.documentElement.scrollWidth > innerWidth"""):
        raise Invalid("expected a disconnected pilot without storage access or lateral scrolling")


def trial(page, lang, *, changed):
    model = page.locator("[data-simulation=string]")
    expect(model).to_have_attribute("lang", lang)
    length, frequency, period = ("1", 50, 20) if changed else ("0.5", 100, 10)
    expect(model.get_by_role("combobox", name=CONTROLS[lang][0])).to_have_value(length)
    for key, value in (("mode", "1"), ("tension", "40"), ("density", "4")):
        expect(model.locator("#trial-" + key)).to_have_value(value)
    result = model.get_by_role("status", name=CONTROLS[lang][3], exact=True)
    expect(result).to_be_visible()
    expect(result).to_have_attribute("aria-atomic", "true")
    expect(result.locator("#trial-result")).to_contain_text(f"{frequency} Hz · {period} ms")
    row = model.locator("tr[aria-current=true]")
    expect(row).to_be_visible()
    cells = row.locator("bdi")
    expect(cells).to_have_text(["1", str(period // 10), str(frequency), str(period)])
    description = model.locator("[data-description] p")
    expect(description).to_have_text(re.compile(r"\S"))
    expect(model.locator("svg desc")).to_have_text(description.text_content())
    expect(page.locator("[data-narrate]")).not_to_be_checked()
    return int(cells.nth(2).inner_text())


def journey(page, lang):
    check_position(page, lang, TERM, TERM)
    page.keyboard.press("Space")
    page.keyboard.press("Tab")
    expect(page.locator(":focus")).to_have_id("dive-" + TERM)
    page.keyboard.press("Enter")
    check_position(page, lang, CONCEPT, CONCEPT)
    page.locator("#open-workshop").press("Enter")
    check_position(page, lang, WORKSHOP, "heading")
    observed = [trial(page, lang, changed=False)]
    page.locator("#trial-length").select_option("1")
    observed.append(trial(page, lang, changed=True))
    page.locator("[data-text]").check()
    page.locator("[data-chapter]").nth(2).press("Enter")
    page.locator("[data-transcript] summary").press("Space")
    other = "en" if lang == "pt-BR" else "pt-BR"
    for current in (other, lang):
        page.locator("#trial-language").select_option(current)
        check_position(page, current, WORKSHOP, "trial-result")
        trial(page, current, changed=True)
        expect(page.locator(".ok-model figure")).to_be_hidden()
        expect(page.locator("[data-description] p")).to_be_visible()
        expect(page.locator("[data-chapter]").nth(2)).to_have_attribute("aria-current", "step")
        caption = page.locator("[data-frame]:visible [data-caption]")
        expect(caption).to_be_visible()
        entry = page.locator("[data-transcript] li").nth(2)
        expect(entry).to_be_visible()
        expect(entry).to_contain_text(caption.inner_text())
    page.locator("#return-result").press("Enter")
    check_position(page, lang, CONCEPT, CONCEPT)
    page.locator("#return-term").press("Enter")
    check_position(page, lang, TERM, TERM)
    page.go_forward()
    check_position(page, lang, CONCEPT, CONCEPT)
    page.go_forward()
    check_position(page, lang, WORKSHOP, "trial-result")
    trial(page, lang, changed=True)
    expect(page.locator("[data-text]")).to_be_checked()
    page.locator("[data-reset]").press("Enter")
    observed.append(trial(page, lang, changed=False))
    page.locator("#trial-length").select_option("1")
    observed.append(trial(page, lang, changed=True))  # Leave a nondefault state for the fresh-context check.
    return observed


def interactive(browser, files, lang, *, cold, fresh=False):
    path = WORKSHOP if fresh else TERM
    with closing(PilotFiles(browser, files, scripts=True, width=390, touch=True,
                            offline_after_load=not cold)) as local:
        local.context.add_init_script(DENY_STORAGE)
        before = local.page.evaluate("navigator.onLine")
        if before != (not cold):
            raise Invalid("unexpected network status before opening the pilot")
        try:
            page = local.open("index.html?lang=" + lang, path)
        except Error as error:
            if (cold and browser.browser_type.name == "webkit" and not local.requests
                    and "WebKit encountered an internal error" in error.message):
                return {"status": "failed-before-response", "language": lang, "configuredOfflineAtStart": cold,
                        "reportedOnlineBefore": before,
                        "reason": "WebKit encountered an internal error", "responses": 0}
            raise
        if fresh:
            check_position(page, lang, WORKSHOP, "heading")
            observed = [trial(page, lang, changed=False)]
            expect(page.locator("[data-text]")).not_to_be_checked()
        else:
            observed = journey(page, lang)
        if (len(local.requests) != 1 or local.context.cookies()
                or page.evaluate("navigator.onLine || storageAttempts.length")):
            raise Invalid("unexpected request, cookie, network status or storage access")
        return {"status": "opened", "language": lang, "configuredOfflineAtStart": cold,
                "reportedOnlineBefore": before, "reportedOnlineAtLoad": local.online_at_load[0],
                "reportedOnlineAfter": page.evaluate("navigator.onLine"), "responses": 1,
                "storageAttempts": 0, "resultHz": observed}


def static_model(page, lang):
    """Check the actual script-free chapters and independently recompute every data row."""
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("script, select:visible, button:visible")).to_have_count(0)
    expect(page.locator("[data-description] p")).to_be_visible()
    page.locator("[data-transcript] summary").press("Space")
    frames, entries = page.locator("[data-frame]"), page.locator("[data-transcript] li")
    expect(frames).to_have_count(4)
    expect(entries).to_have_count(4)
    for i in range(4):
        expect(entries.nth(i)).to_be_visible()
        for selector in ("[data-caption]", ".ok-scene"):
            text = frames.nth(i).locator(selector)
            expect(text).to_be_visible()
            expect(text).to_have_text(re.compile(r"\S"))
            expect(entries.nth(i)).to_contain_text(text.inner_text())
    tables = page.locator(".all-settings table").evaluate_all("""tables => tables.map(table => {
      if (table.querySelectorAll('th[scope=col]').length !== 4) throw Error('Missing column header');
      return [table.caption.textContent.trim(), [...table.tBodies[0].rows].map(row => {
        if (!row.querySelector('th[scope=row]')) throw Error('Missing row header');
        return [...row.querySelectorAll('bdi')].map(cell => cell.textContent);
      })];
    })""")
    force, mass = ("Tensão", "Massa por metro") if lang == "pt-BR" else ("Tension", "Mass per metre")
    settings = product(LENGTHS, (10, 20, 40, 80, 160), (1, 2, 4, 8))
    for (length, tension, density), (caption, rows) in zip(settings, tables, strict=True):
        expected = f"{CONTROLS[lang][0]} {short(length, lang)} m · {force} {tension} N · {mass} {density} g/m"
        if caption != expected:
            raise Invalid("static string settings changed")
        for mode, row in zip(range(1, 5), rows, strict=True):
            check_mode(row, lang, length, tension, density, mode)
    length = page.locator(".all-settings > details").last
    length.locator(":scope > summary").press("Space")
    tension = length.locator("details").nth(2)
    tension.locator("summary").press("Space")
    row = tension.locator("table").nth(2).locator("tbody tr").first
    expect(row).to_be_visible()
    expect(row.locator("bdi")).to_have_text(["1", "2", "50", "20"])
    if page.evaluate("navigator.onLine"):
        raise Invalid("script-free checks require offline interaction")
    return {"rows": len(tables) * 4, "captionTranscriptPairs": 4}


def text_route(browser, files, *, cold):
    with closing(PilotFiles(browser, files, width=390, offline_after_load=not cold)) as local:
        result = {}
        for lang in LAUNCH:
            if not cold:
                # These are independent loaded-document checks, never cold navigation.
                local.open(f"text/string-{lang}.html", TERM)
            elif lang == "en":
                page = local.open("text/index.html", TERM)
                page.locator(f'summary[id="{TERM}"]').press("Space")
                link = page.locator(f'a.string-link[href="string-en.html#{TERM}"]')
                expect(link).to_be_visible()
                local.navigate(lambda: link.press("Enter"))
            else:
                link = local.page.locator("nav:visible a[hreflang=pt-BR]")
                local.navigate(lambda: link.press("Enter"))
            page = local.page
            expect(page).to_have_url(ORIGIN + PREFIX + f"text/string-{lang}.html#{TERM}")
            result[lang] = static_model(page, lang)
        if cold:
            link = local.page.locator("nav:visible a").first
            page = local.navigate(lambda: link.press("Enter"))
            expect(page).to_have_url(ORIGIN + PREFIX + "text/" + filename("pt-BR", "en") + "#" + TERM)
            expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
            term = page.locator(f'summary[id="{TERM}"]')
            expect(term).to_be_in_viewport()
            term.press("Space")
            dive = page.locator(f'summary[id="{TERM}"] ~ a[href^="?view="]')
            expect(dive).to_have_attribute("href", re.compile(r"^\?view=[1-9][0-9]*#" + CONCEPT + "$"))
            page = local.navigate(lambda: dive.press("Enter"))
            expect(page.locator(f'h3[id="{CONCEPT}"]')).to_be_in_viewport()
            expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        return {"languages": result, "linkedOfflineReturn": cold, "reportedOnlineAtLoad": local.online_at_load}


def probe_file(browser, directory):
    """One real local navigation. Leave the browser policy and sandbox intact."""
    with closing(browser.new_context(offline=True, service_workers="block")) as context:
        context.add_init_script(DENY_STORAGE)
        page = context.new_page()
        try:
            page.goto((directory / "index.html").as_uri() + "?lang=pt-BR#" + TERM)
        except Error as error:
            if "ERR_BLOCKED_BY_ADMINISTRATOR" not in error.message:
                raise
            return {"status": "blocked-by-policy", "reason": "ERR_BLOCKED_BY_ADMINISTRATOR"}
        expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
        expect(page.locator(":focus")).to_have_id(TERM)
        return {"status": "opened", "scope": "direct pt-BR term only",
                "reportedOnlineAtLoad": page.evaluate("navigator.onLine")}


def inspect(browser, directory, manifest, *, probe=False):
    files = reopen(directory, manifest)
    first = interactive(browser, files, "pt-BR", cold=True)
    cold = first["status"] == "opened"
    runs = [first]
    if cold:
        runs.append(interactive(browser, files, "en", cold=True))
    loaded = [interactive(browser, files, lang, cold=False) for lang in LAUNCH]
    fresh = interactive(browser, reopen(directory, manifest), "pt-BR", cold=cold, fresh=True)
    result = {"engine": browser.browser_type.name, "version": browser.version, "transport": "in-memory",
              "cold": runs, "afterLoad": loaded, "freshContext": fresh, "text": text_route(browser, files, cold=cold)}
    result["directFile"] = probe_file(browser, directory) if probe else {"status": "not-tested"}
    return result


def complete(report, *, probe):
    runs = [*report["cold"], *report["afterLoad"], report["freshContext"]]
    if probe:
        runs.append(report["directFile"])
    return all(item["status"] == "opened" for item in runs) and report["text"]["linkedOfflineReturn"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", required=True, action="store_true", help="private draft inspection only")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--manifest-only", action="store_true")
    mode.add_argument("--browser", choices=("chromium", "webkit"))
    parser.add_argument("--probe-files", action="store_true", help="try direct file navigation once, last")
    args = parser.parse_args()
    if args.manifest_only and args.probe_files:
        parser.error("a file probe needs a browser")
    with TemporaryDirectory() as tmp:
        directory, manifest = prepare(Path(tmp))
        result = {"manifest": manifest}
        if not args.manifest_only:
            with sync_playwright() as pw:
                browser = (pw.webkit.launch(executable_path=os.environ.get("WEBKIT_PATH") or None)
                           if args.browser == "webkit" else launch(pw))
                with closing(browser):
                    result["browser"] = inspect(browser, directory, manifest, probe=args.probe_files)
    sys.stdout.buffer.write(encode(result, pretty=True))
    if not args.manifest_only and not complete(result["browser"], probe=args.probe_files):
        parser.exit(1, "offline opening incomplete · see browser results\n")


if __name__ == "__main__":
    main()
