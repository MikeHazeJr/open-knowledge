"""Check a trusted M4 inspection copy without publishing, playing audio or going online."""

import argparse
from itertools import product
from math import isclose, sqrt
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, enlarge, launch, surface
from locales import LAUNCH, controls

PAGES = {"en": "index.html", "pt-BR": "pt-BR.html"}
LENGTHS = (0.25, 0.5, 0.75, 1)
DAYS = (4.5, 5, 5.5)
FINDINGS = {"en": ("No check", "Leaf absent", "Leaf visible"),
            "pt-BR": ("Sem observação", "Folha ausente", "Folha visível")}
CONTROLS = {"en": ("Vibrating length", "Extra check (day)", "Reset model", "Result"),
            "pt-BR": ("Comprimento vibrante", "Nova observação (dia)", "Restaurar valores iniciais", "Resultado")}


def selection(page, lang):
    marker = page.locator("[data-current-language]")
    expect(marker).to_be_visible()
    ui = controls(lang if lang in LAUNCH else "en").labels
    expect(marker).to_contain_text(ui["reader.currentLanguage"])
    expect(marker.locator("bdi")).to_have_attribute("lang", lang)
    expect(marker.locator("bdi")).to_have_text({"en": "English", "pt-BR": "Português do Brasil", "ar": "العربية"}[lang])
    if lang == "ar":
        expect(marker).to_contain_text(ui["offline.testEdition"])
        expect(page.locator("html")).to_have_attribute("dir", "rtl")
        expect(page.locator("[data-lab=string] [data-fallback=true]")).to_be_visible()


def number(value, lang):
    """Read only localized nonnegative numbers with at most three decimal places."""
    grouping, decimal = (".", ",") if lang == "pt-BR" else (",", ".")
    integer = rf"(?:0|[1-9][0-9]{{0,2}}(?:{re.escape(grouping)}[0-9]{{3}})*)"
    if not re.fullmatch(rf"{integer}(?:{re.escape(decimal)}[0-9]{{1,3}})?", value):
        raise AssertionError(f"Unexpected {lang} number {value!r}")
    return float(value.replace(grouping, "").replace(decimal, "."))


def short(value, lang):
    # Exact decimals used for the selected days, lengths and interval widths.
    return f"{value:g}".replace(".", "," if lang == "pt-BR" else ".")


def check_mode(row, lang, length, tension, density, mode):
    """Compute from physical inputs. Do not import M4's model or formatting."""
    frequency = mode * sqrt(1000 * tension / density) / (2 * length)
    expected = (mode, 2 * length / mode, frequency, 1000 / frequency)
    # Half the last displayed place plus floating-point noise at up to 3,200 Hz.
    if len(row) != 4 or any(not isclose(number(v, lang), target, rel_tol=0, abs_tol=0.000500000001)
                            for v, target in zip(row, expected)):
        raise AssertionError(f"{lang} mode row {row!r} disagrees with {expected}")


def check_interval(row, lang, day, state):
    low, high = ((4, 6), (day, 6), (4, day))[state]
    expected = [FINDINGS[lang][state], *(short(v, lang) for v in (low, high, high - low))]
    if row != expected:
        raise AssertionError(f"{lang} interval row {row!r} disagrees with {expected}")


def data_sheets(page, lang):
    """Read all visible, named tables with scripting disabled in the document."""
    observed = page.locator("table").evaluate_all("""tables => tables.map(table => {
      const text = el => el && el.checkVisibility({visibilityProperty:true, opacityProperty:true})
        && !el.closest('[aria-hidden="true"]') ? el.innerText.trim() : '';
      if (table.querySelectorAll('th[scope=col]').length !== 4) throw Error('Missing column header');
      return [text(table.caption), [...table.tBodies[0].rows].map(row => {
        if (!row.querySelector('th[scope=row]')) throw Error('Missing row header');
        return [...row.querySelectorAll('bdi')].map(text);
      })];
    })""")
    length_name, day_name, *_ = CONTROLS[lang]
    force, mass = ("Tensão", "Massa por metro") if lang == "pt-BR" else ("Tension", "Mass per metre")
    tables = dict(observed)
    if len(observed) != 83 or len(tables) != 83:
        raise AssertionError("Expected 83 distinct settings with captions")
    for day in DAYS:
        rows = tables[f"{day_name} {short(day, lang)}"]
        for state, row in zip(range(3), rows, strict=True):
            check_interval(row, lang, day, state)
    for length, tension, density in product(LENGTHS, (10, 20, 40, 80, 160), (1, 2, 4, 8)):
        caption = f"{length_name} {short(length, lang)} m · {force} {tension} N · {mass} {density} g/m"
        for mode, row in zip(range(1, 5), tables[caption], strict=True):
            check_mode(row, lang, length, tension, density, mode)
    return sum(len(rows) for rows in tables.values())


def check_alternatives(model, lang):
    for role in ("img", "figure", "table"):
        expect(model.get_by_role(role)).to_have_accessible_name(re.compile(r"\S"))
    expect(model.locator("figcaption")).to_be_visible()
    result = model.get_by_role("status", name=CONTROLS[lang][3], exact=True)
    expect(result).to_have_attribute("aria-atomic", "true")
    description = model.locator("[data-description] p")
    expect(description).to_be_visible()
    expect(description).to_have_text(re.compile(r"\S"))
    expect(model.locator("svg desc")).to_have_text(description.inner_text())
    selected = model.locator("tr[aria-current=true]")
    expect(selected).to_be_visible()
    return result, selected.locator("bdi").all_inner_texts()


def written_paths(page, lang, *, emit=print):
    """Check the complete static alternative and every answer disclosure without page scripts."""
    labels = controls(lang).labels
    counts = {"captionTranscriptPairs": 0, "feedbackChoices": 0, "hints": 0, "solutions": 0}
    for name, choices in (("interval", 9), ("string", 8)):
        lab = page.locator(f"[data-lab={name}]")
        expect(lab).to_have_attribute("lang", lang)
        expect(lab.locator("[data-play]")).to_be_hidden()
        transcript = lab.locator("[data-transcript]")
        expect(transcript.locator("summary")).to_contain_text(labels["activity.transcript"])
        transcript.locator("summary").press("Space")
        frames = lab.locator("[data-frame]")
        entries = transcript.locator("li")
        expect(entries).to_have_count(4)
        expect(frames).to_have_count(4)
        for index in range(4):
            frame, entry = frames.nth(index), entries.nth(index)
            expect(frame.get_by_role("img")).to_have_accessible_name(re.compile(r"\S"))
            expect(frame.locator("svg desc")).to_have_text(re.compile(r"\S"))
            expect(entry).to_be_visible()
            for selector in ("[data-caption]", ".ok-scene"):
                text = frame.locator(selector)
                expect(text).to_be_visible()
                expect(text).to_have_text(re.compile(r"\S"))
                expect(entry).to_contain_text(text.inner_text())
            counts["captionTranscriptPairs"] += 1
        answers = lab.locator("[data-exercise] details")
        expect(answers).to_have_count(choices)
        for answer in answers.all():
            answer.locator("summary").press("Space")
            note = answer.locator("p")
            expect(note).to_be_visible()
            expect(note.locator(".ok-sr")).to_contain_text(labels["activity.feedback"])
            if not note.inner_text().removeprefix(labels["activity.feedback"] + ".").strip():
                raise AssertionError("Missing feedback")
            counts["feedbackChoices"] += 1
        worked = lab.locator("[data-solution]").locator("..")
        hints = worked.locator("details:not([data-solution])")
        expect(hints).to_have_count(3)
        for hint in hints.all():
            hint.locator("summary").press("Space")
            expect(hint.locator("p")).to_have_text(re.compile(r"\S"))
            counts["hints"] += 1
        worked.locator("[data-solution] summary").press("Space")
        expect(worked.locator("[data-solution] li").first).to_be_visible()
        counts["solutions"] += 1
        # Reject an embedded fallback even when the surrounding lab uses the right language.
        expect(lab.locator(f'[lang]:not([lang="{lang}"]):not([lang="zxx"])')).to_have_count(0)
    emit(f"{lang} · {counts['captionTranscriptPairs']} caption and transcript pairs, "
         f"{counts['feedbackChoices']} feedback choices, {counts['hints']} hints and {counts['solutions']} solutions")
    return counts


def silent_player(page, name, lang):
    """Check keyboard control and still drawings under reduced motion. Leave narration off."""
    labels = controls(lang).labels
    lab = page.locator(f"[data-lab={name}]")
    player = lab.locator("[data-player]")
    expect(player.locator("[data-narrate]")).not_to_be_checked()
    captions = player.get_by_role("group", name=labels["activity.captions"], exact=True)
    expect(captions).to_have_attribute("aria-live", "polite")
    expect(captions).to_have_attribute("aria-atomic", "true")
    play = player.locator("[data-play]")
    play.press("Space")
    expect(play).to_have_accessible_name(labels["activity.pause"])
    still = captions.evaluate("""async root => {
      const image = () => root.querySelector('figure:not([hidden]) svg').outerHTML;
      const before = image();
      for (let i = 0; i < 4; i++) await new Promise(requestAnimationFrame);
      return image() === before;
    }""")
    if not still:
        raise AssertionError("The reduced-motion drawing changed")
    play.press("Enter")
    expect(play).to_have_accessible_name(labels["activity.resume"])
    player.locator("[data-chapter]").last.press("Space")
    expect(player.locator("[data-chapter]").last).to_have_attribute("aria-current", "step")
    expect(captions.locator("[data-frame]:visible")).to_have_count(1)
    lab.locator("[data-text]").press("Space")
    expect(captions.locator("svg:visible")).to_have_count(0)
    expect(captions.locator("[data-caption]:visible")).to_have_text(re.compile(r"\S"))
    expect(captions.locator(".ok-scene:visible")).to_have_text(re.compile(r"\S"))
    lab.locator("[data-text]").press("Space")


def workshop(local, lang, name, *, follow_link=False):
    if follow_link:
        # A second language detour in the same document exercises a different
        # history path from a fresh page at the same fragment.
        page = local.page
        page.locator(f'#{name} a[href="#{name}-model"]').press("Enter")
    else:
        page = local.open(PAGES[lang], name + "-model")
    selection(page, lang)
    length, day, reset, _ = CONTROLS[lang]
    string = name == "string"
    root = f"[data-simulation={name}]"
    model = page.locator(root)
    expect(model).to_have_attribute("lang", lang)
    expect(page.locator(":focus")).to_have_id(name + "-model")
    expect(page.locator("[data-switch][aria-current=page]")).to_have_attribute("hreflang", lang)
    expect(model.locator("a")).to_have_attribute("href", f"data-{lang}.html#{name}")
    control = model.get_by_role("combobox", name=length if string else day, exact=True)
    press = page.keyboard.press
    press("Tab")
    expect(control).to_be_focused()
    surface(page, root=root, targets="button, summary, select", focus=True)
    # Open the detailed text using the keyboard and read it again after each change.
    model.locator("[data-description] summary").press("Space")
    model.locator("[data-assumptions] summary").press("Space")
    expect(model.locator("[data-assumptions] p").first).to_be_visible()
    expect(model.locator("[data-ranges] li")).to_have_count(4 if string else 2)
    expect(model.locator("[data-assumptions] p").last).to_have_text(re.compile(r"\S"))

    def observe(setting, state=0):
        expect(control).to_have_value(f"{setting:g}")
        status, row = check_alternatives(model, lang)
        if string:
            check_mode(row, lang, setting, 40, 4, 1)
            expect(status).to_contain_text(f"{row[2]} Hz · {row[3]} ms")
            expect(model.locator("svg [data-value=frequency]")).to_have_text(row[2] + " Hz")
            expect(model.locator("[data-description] p")).to_contain_text(short(setting, lang) + " m")
        else:
            check_interval(row, lang, setting, state)
            expect(status).to_contain_text(row[3] + (" dia" if lang == "pt-BR" else " day"))
            expect(model.locator("[data-description] p")).to_contain_text(row[0])
            for bound, value in zip(("start", "end"), row[1:3]):
                x = 40 + 160 * (number(value, lang) - 4)
                expect(model.locator(f"svg [data-plot={bound}]")).to_have_attribute("cx", f"{x:g}")

    initial = 0.5 if string else 5
    observe(initial)
    control.press("Home")
    if string:
        observe(0.25)
        control.press("End")
        observe(1)
    else:
        press("Tab")
        expect(model.get_by_role("radio").first).to_be_focused()
        press("ArrowDown")
        observe(4.5, 1)
        press("ArrowDown")
        observe(4.5, 2)
    model.get_by_role("button", name=reset, exact=True).tap()
    observe(initial)
    silent_player(page, name, lang)
    enlarge(page)
    surface(page, root=root, targets="button, summary, select")
    control.press("End")
    before = "1" if string else "5.5"
    expect(control).to_have_value(before)
    target = "pt-BR" if lang == "en" else "en"
    page.locator(f'[data-switch][hreflang="{target}"]').press("Enter")
    page.wait_for_url(f"**/{PAGES[target]}#{name}-model")
    expect(page.locator("html")).to_have_attribute("lang", target)
    selection(page, target)
    expect(page.locator(":focus")).to_have_id(name + "-model")
    expect(model).to_have_attribute("lang", target)
    expect(page.locator("[data-switch][aria-current=page]")).to_have_attribute("hreflang", target)
    after = model.get_by_role("combobox", name=CONTROLS[target][0 if string else 1], exact=True).input_value()
    page.go_back()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    heading = name + "-model"
    expect(page.locator(":focus")).to_have_id(heading)
    # Replacing a translated section can leave the URL, :target and the
    # focused element out of sync. Sample after layout, without refocusing.
    back = page.evaluate("""async id => {
      await document.fonts.ready;
      for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame);
      const focus = document.activeElement, rect = focus.getBoundingClientRect();
      return {fragment: location.hash === '#' + id,
              target: document.querySelector(':target')?.id === id,
              visibleFocus: focus.id === id && rect.height > 0 && rect.top >= 0 && rect.bottom <= innerHeight};
    }""", heading)
    return before, after, back


def check_workshop(browser, directory, *, emit=print, offline_after_load=False, collect=False):
    results = {}
    names = [*PAGES.values(), "ar.html", *(f"data-{lang}.html" for lang in LAUNCH)]
    files = {name: (directory / name).read_bytes() for name in names}
    local = LocalFiles(browser, files, offline_after_load=offline_after_load)
    try:
        selection(local.open("ar.html", "string-model"), "ar")
        for lang in LAUNCH:
            page = local.open(f"data-{lang}.html", "string")
            expect(page.locator("html")).to_have_attribute("lang", lang)
            selection(page, lang)
            for model in ("string", "interval"):
                expect(page.locator(f'#{model} a[href="{PAGES[lang]}#{model}-model"]')).to_be_visible()
            count = data_sheets(page, lang)
            emit(f"{lang} · {count} independently checked data rows with scripts disabled")
            written = written_paths(local.open(PAGES[lang]), lang, emit=emit)
            results[lang] = {**written, "scriptFreeRows": count, "retainedOnSwitch": {}, "back": {}}
    finally:
        local.close()
    local = LocalFiles(browser, files, scripts=True, touch=True, offline_after_load=offline_after_load)
    try:
        local.block_storage()
        for lang, model in product(LAUNCH, ("interval", "string")):
            before, after, back = workshop(local, lang, model, follow_link=model == "string")
            if not collect and not all(back.values()):
                raise AssertionError(f"{lang} {model} Back failure: {back}")
            state = "retained" if before == after else f"changed from {before} to {after}"
            emit(f"{lang} · {model} · keyboard, reset, alternatives and passage passed · setting {state} on switch")
            results[lang]["retainedOnSwitch"][model] = before == after
            results[lang]["back"][model] = back
    finally:
        local.close()
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch(playwright)
        try:
            check_workshop(browser, args.directory)
        finally:
            browser.close()
