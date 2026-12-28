"""Inspect the two fixed local fixtures in a browser. Print diagnostic metadata only."""

import argparse
from contextlib import closing
from operator import itemgetter
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import Error, expect, sync_playwright

from accessibility.browser import LocalFiles, launch
from accessibility.check_activity import TABLE, TERM
from accessibility.check_reader import observe, report
from accessibility.check_workshop import check_workshop
from knowledge import bundle
from knowledge.formats import Invalid, ROOT, decode, encode
from knowledge.reader import Reader
from locales import LAUNCH
from offline.inspection import check_draft, inspect_workshop, restore_draft
from reader.__main__ import document
from reader.tests.check_activity import activity_files
from reader.tests.check_editions import marked

RECOVERY = {
    "en": "Keep the browser policy in place. The offline checks use restored files in memory. "
          "Read the same draft passage in the terminal with the command below.",
    "pt-BR": "Mantenha a política de segurança do navegador. Os testes usam os arquivos restaurados "
             "em memória, sem conexão. Para ler o mesmo trecho do rascunho no terminal, use o comando abaixo.",
}


def probe_files(browser, directory):
    """Probe only the script-free reader. Never start a server or change file permissions."""
    with closing(browser.new_context(offline=True, java_script_enabled=False, service_workers="block")) as ctx:
        page = ctx.new_page()
        for lang, name in (("en", "index.html"), ("pt-BR", "catalog-pt-BR.html")):
            try:
                page.goto((directory / name).as_uri() + "#" + TERM)
            except Error as error:
                if "ERR_BLOCKED_BY_ADMINISTRATOR" not in error.message:
                    raise
                return {"status": "blocked-by-policy", "recovery": {
                    tag: {"message": RECOVERY[tag], "command":
                          f"python3 -m knowledge read --preview --catalog content/example/bilingual --locale {tag} {TERM}"}
                    for tag in LAUNCH}}
            expect(page.locator("html")).to_have_attribute("lang", lang)
            term = page.locator(f'summary[id="{TERM}"]')
            expect(term).to_be_in_viewport()
            term.press("Space")
            expect(page.locator(f'summary[id="{TERM}"] + p')).to_be_visible()
        return {"status": "opened", "scope": "two script-free term disclosures"}


def atlas_files(catalog):
    """Use M2's local DOM test convention. Never save the example envelope or change a decision."""
    check_draft(catalog)
    example = bundle.export({**catalog, "mode": "example"})
    if {**decode(example), "mode": "draft"} != catalog:
        raise Invalid("unexpected change in the reader inspection input")
    return activity_files(document(example), ROOT / "activities")


def check_selected(page, lang):
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("#language")).to_have_value(lang)
    notice = decode((ROOT / "reader" / "i18n" / (lang + ".json")).read_bytes())["reader.previewMachine"]
    expect(page.locator("#top .notice")).to_have_text(notice)
    expect(page.locator("#activity .ok-activity")).to_have_attribute("lang", lang)
    expect(page.locator("#app [data-fallback]")).to_have_count(0)
    if page.evaluate("navigator.onLine"):
        raise Invalid("expected an offline activity")
    return page.evaluate("Math.max(0, document.documentElement.scrollWidth - innerWidth)")


def check_table(page, reference, lang):
    """Require matching captions, labels, values and linear readings from both components."""
    overflow = check_selected(page, lang)
    item = reference.read(TABLE, lang)["details"]
    source = item["representation"]
    # Atlas marks unreviewed text at the field. M4 groups its notice above the table.
    plain = itemgetter("text")
    for selector, text in ((".table-wrap", marked), ("#activity .ok-data", plain)):
        table = page.locator(selector)
        expect(table.locator("caption bdi")).to_have_text(text(source["caption"]))
        expect(table.locator("thead th bdi")).to_have_text([text(x) for x in source["columns"]])
        expect(table.locator("tbody :is(th,td)")).to_have_text(sum(source["rows"], []))
    for toggle, rows, values, text in (
        ("#read-rows", ".table-rows li", "dt bdi,dd", marked),
        ("#activity .ok-data summary", "#activity .ok-data details p", "bdi", plain),
    ):
        columns = [text(column) for column in source["columns"]]
        expand = page.locator(toggle)
        if not expand.evaluate("e => e.closest('details').open"):
            expand.press("Space")
        lines = page.locator(rows)
        expect(lines).to_have_count(len(source["rows"]))
        for index, row in enumerate(source["rows"]):
            expect(lines.nth(index)).to_be_visible()
            pairs = [text for pair in zip(columns, row, strict=True) for text in pair]
            expect(lines.nth(index).locator(values)).to_have_text(pairs)
    skill = reference.read(item["objective"], lang)
    for label in (skill["label"]["text"], skill["details"]["criterion"]["text"]):
        expect(page.locator("#activity .ok-objective")).to_contain_text(label)
    return max(overflow, check_selected(page, lang))


def check_atlas(browser, catalog, *, offline_after_load=False):
    reference = Reader(catalog, preview=True)
    files = atlas_files(catalog)
    overflow = {TABLE: {}, TERM: {}}
    with closing(LocalFiles(browser, files, scripts=True, touch=True, offline_after_load=offline_after_load)) as local:
        local.block_storage()
        page = local.open("index.html", TABLE)
        page.locator("#activity-panel").tap()
        for lang in LAUNCH:
            if lang != "en":
                page.locator("#language").select_option(lang)
            overflow[TABLE][lang] = check_table(page, reference, lang)
        # Start at the Brazilian original, enter its definition, then switch on return.
        level = TERM.rsplit("/", 1)[0]
        page = local.open("index.html", level)
        expect(page.locator(".passage > h2")).to_have_id(level)
        page.locator("#language").select_option("pt-BR")
        page.locator("#activity-panel").press("Space")
        term = page.locator("#activity .ok-term summary")
        term.press("Space")
        page.locator("#activity .ok-term a").press("Enter")
        expect(page.locator(":focus")).to_have_id("concept:true-leaf/distinguish")
        page.locator("#return-term").press("Enter")
        for lang in ("pt-BR", "en"):
            if lang == "en":
                page.locator("#language").select_option(lang)
            overflow[TERM][lang] = check_selected(page, lang)
            expect(page.locator("#activity :focus")).to_have_attribute("data-passage", TERM)
            expect(term).to_be_in_viewport()
            prompt = page.locator("#activity .ok-prompt")
            expect(prompt).to_have_attribute("lang", lang)
            expect(prompt).to_contain_text("2,5 cm" if lang == "pt-BR" else "2.5 cm")
            expect(term).to_contain_text("folha verdadeira" if lang == "pt-BR" else "true leaf")
            if page.evaluate("location.hash.slice(1)") != TERM:
                raise Invalid("activity lost its language-independent return anchor")
        if local.context.cookies():
            raise Invalid("unexpected cookies")
    return {"mode": "in-memory example", "tableAndLinearText": TABLE, "returnAndSwitch": TERM,
            "languages": list(LAUNCH), "viewportCssPixels": 320, "touch": "emulated",
            "reportedOnlineAtLoad": dict(zip((TABLE, level), local.online_at_load, strict=True)),
            "horizontalOverflowPx": overflow}


def findings(combined, models):
    issues = []
    for route, measurements in combined["horizontalOverflowPx"].items():
        for lang, width in measurements.items():
            if width:
                issues.append(f"Atlas {lang} {route} overflow {width}px")
    for lang, result in models.items():
        for model, retained in result["retainedOnSwitch"].items():
            if not retained:
                issues.append(f"Workshop {lang} {model} changed setting on switch")
            for condition, passed in result["back"][model].items():
                if not passed:
                    issues.append(f"Workshop {lang} {model} Back {condition}")
    return issues


def inspect(browser, root, *, probe=False):
    catalog, archive = restore_draft(root)
    restored = root / "restored"
    workshop = root / "workshop"
    media = inspect_workshop(workshop, catalog)
    direct = probe_files(browser, restored) if probe else {"status": "not-tested"}
    # Some engines block even a fulfilled, in-memory cold navigation when offline.
    after_load = browser.browser_type.name != "chromium"
    pages = {name: (restored / name).read_bytes() for name in archive["files"]}
    with closing(LocalFiles(browser, pages, width=1024, offline_after_load=after_load)) as local:
        reading = report(catalog, observe(local, catalog, preview=True))
        if any(item["flagged"] for item in reading["languages"].values()):
            raise Invalid("incomplete bilingual reading components")
    combined = check_atlas(browser, catalog, offline_after_load=after_load)
    models = check_workshop(browser, workshop, emit=lambda message: None, offline_after_load=after_load, collect=True)
    return {
        "scope": "local inspection", "distributionAuthorized": False,
        "browser": {"engine": browser.browser_type.name, "version": browser.version,
                    "transport": "in-memory only", "configuredOfflineAtStart": not after_load,
                    "offlineFrom": "interaction",
                    "storage": "denied during interactive checks"},
        "directFiles": direct, "textArchive": archive, "reading": reading, "atlasActivity": combined,
        "findings": findings(combined, models),
        "workshop": {"catalog": "original example", "rights": "pending", "archived": False,
                     "assetOrigin": "original", "assetRevision": 1, "testOnlyLocales": ["ar"],
                     "visuals": media, "models": models},
        "unverified": ["physical devices", "assistive technology", "fluent and subject review",
                       "rights clearance", "learner outcomes"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", required=True, action="store_true", help="local unreviewed fixtures only")
    parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"), default="chromium")
    parser.add_argument("--probe-files", action="store_true", help="also try direct local reader navigation")
    parser.add_argument("--require-files", action="store_true", help="fail if direct navigation is blocked")
    args = parser.parse_args()
    with TemporaryDirectory() as work, sync_playwright() as pw:
        browser = launch(pw) if args.browser == "chromium" else getattr(pw, args.browser).launch(
            executable_path=os.environ.get(args.browser.upper() + "_PATH") or None)
        with closing(browser):
            result = inspect(browser, Path(work), probe=args.probe_files or args.require_files)
    sys.stdout.buffer.write(encode(result, pretty=True))
    if args.require_files and result["directFiles"]["status"] != "opened":
        parser.exit(1, "direct local navigation blocked by policy\n")
    if result["findings"]:
        parser.exit(1, "offline inspection found access issues · see findings\n")


if __name__ == "__main__":
    main()
