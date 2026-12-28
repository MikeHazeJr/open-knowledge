"""Optional M4 handoff check. Read a trusted activities/ directory, never write it."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, launch, surface, visible_parts
from knowledge import bundle
from knowledge.formats import ROOT
from knowledge.reader import Reader
from locales import LAUNCH, controls, dictionaries

TABLE = "learning-object:two-checks/predict"
TERM = "learning-object:seedling-stages/compare/folha"
MOUNT = """async options => {
    const { mountActivity, activityStrings, activityKeys } = await import('./activities/index.mjs');
    window.activity?.destroy();
    window.opened = [];
    window.activity = mountActivity(document.querySelector('main'), {
      ...options,
      onNavigate: (target, details) => window.opened.push([target, details]),
    });
    if (!window.activity.focus()) throw new Error('Requested passage cannot receive focus');
    return [activityStrings, activityKeys ?? null];
}"""


def check_keys(labels, keys, tables):
    """Check the shared intent of each action while retaining model-specific labels."""
    if labels["en"].keys() != labels["pt-BR"].keys():
        raise AssertionError("Activity control languages have diverged")
    for lang in LAUNCH:
        proposed = controls(lang, tables).labels
        if keys is not None:  # Early M4 previews expose only activityStrings.
            shared = {key: "long" if key == "activity.description" else key.split(".")[1]
                      for key in proposed if key.startswith("activity.")}
            if keys != shared or any(not labels[lang].get(key, "").strip() for key in shared.values()):
                raise AssertionError("Missing or mismatched activity control mapping for " + lang)
        for key in ("pause", "resume", "caption"):
            if proposed["activity." + key] != labels[lang][key]:
                raise AssertionError("Check the shared control wording for " + key)


def check_activity(browser, source):
    names = ["index.mjs", "objects.mjs", "html.mjs", "interval.mjs", "strings.mjs", "activities.css"]
    files = {f"activities/{name}": (source / name).read_bytes() for name in names}
    files["entry.html"] = b"""<!doctype html><html lang="en"><meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Activity fixture</title><link rel="stylesheet" href="activities/activities.css">
      <main></main></html>"""
    local = LocalFiles(browser, files, scripts=True, touch=True)
    reader = Reader(bundle.load(), preview=True)
    tables = dictionaries()
    measurements = []
    gaps = []

    def options(target, lang):
        return {"locale": lang, "page": reader.read(target, lang),
                "skill": reader.read("skill:bound-an-event", lang)}

    def measure():
        measurements.append(surface(page, root=".ok-activity", inline=".ok-term > summary"))

    try:
        page = local.open("entry.html")
        for lang in ("en", "pt-BR", "ar", "pt-PT"):
            labels, keys = page.evaluate(MOUNT, options(TABLE, lang))
            check_keys(labels, keys, tables)
            ui = lang if lang in ("en", "pt-BR") else "en"
            expect(page.locator(".ok-activity")).to_have_attribute("lang", ui)
            expect(page.locator(":focus")).to_have_attribute("data-passage", TABLE)
            if lang != ui:
                expect(page.locator(".ok-activity > .ok-note").first).to_contain_text(lang)
            expect(page.get_by_role("rowheader")).to_have_text(["4", "6"])
            expect(page.get_by_role("cell")).to_have_text(["2", "0", "2", "1"])
            expect(page.locator(".ok-data summary")).to_have_text(labels[ui]["tableText"])
            page.locator(".ok-data summary").tap()
            expect(page.locator(".ok-data details p")).to_have_count(2)
            expect(page.locator(".ok-data details p").last).to_be_visible()
            if lang in LAUNCH:
                selectors = {
                    "title": "header h2", "heading": "section h3", "body": ".ok-prompt",
                    "caption": "caption", "dataReading": ".ok-data summary",
                    "objective": ".ok-objective",
                }
                observed = visible_parts(page.locator(".ok-activity"), selectors)
                for slot, selector in selectors.items():
                    part = observed.get(slot)
                    if not part or not part["text"].strip():
                        raise AssertionError("Missing visible activity text for " + slot)
                    if (part["lang"] != lang or part["fallback"]
                            or any(tag not in (lang, "zxx") for tag in part["embedded"])):
                        gaps.append(f"{lang} · {TABLE} · {slot}")
                        expect(page.locator(".ok-activity").locator(selector).locator(".ok-note").first).to_contain_text(lang)
            measure()
            page.evaluate(MOUNT, options(TERM, lang))
            term = page.locator(":focus")
            expect(term).to_have_attribute("data-passage", TERM)
            expect(term).to_contain_text("folha verdadeira")
            expect(term.locator("../..")).to_have_attribute("lang", "pt-BR")
            page.keyboard.press("Space")
            page.keyboard.press("Tab")
            expect(term).to_have_attribute("data-return", TERM)
            page.keyboard.press("Enter")
            if page.evaluate("window.opened") != [["concept:true-leaf/distinguish", {"returnTo": TERM}]]:
                raise AssertionError("Activity changed the return anchor")
            page.evaluate("window.activity.focus()")
            expect(term).to_have_attribute("data-passage", TERM)
            measure()
            disclosure = page.locator(".ok-term > summary")
            disclosure.tap()
            expect(page.locator(".ok-term > div")).to_be_hidden()
            disclosure.tap()
            expect(page.locator(".ok-term > div")).to_be_visible()
        for target in (TABLE, TERM):
            page.evaluate(MOUNT, options(target, "pt-BR"))
            enlarge(page)
            measure()
        page.evaluate("window.activity.destroy()")
        expect(page.locator("main")).to_be_empty()
        if page.evaluate("localStorage.length + sessionStorage.length") or page.context.cookies():
            raise AssertionError("Unexpected local persistence")
        inline = sorted({round(h, 1) for m in measurements for _, _, h in m["inline"]})
        return len(labels["en"]), len(keys or {}), min(m["lowestText"] for m in measurements), inline, gaps
    finally:
        local.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", default=ROOT / "activities")
    parser.add_argument("--require-native", action="store_true", help="fail on a mixed-language preview")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch(playwright)
        try:
            keys, mapped, ratio, inline, gaps = check_activity(browser, args.directory)
            print(f"M4 component · {keys} keys in both editions · lowest measured text ratio {ratio:.2f} to 1")
            print(f"Shared controls mapped · {mapped}")
            print(f"Inline terms under 24 CSS pixels · measured heights {inline}")
            for gap in gaps:
                print("Publication gap · " + gap)
            if gaps and args.require_native:
                parser.exit(1, "activity contains fallback text\n")
        finally:
            browser.close()
