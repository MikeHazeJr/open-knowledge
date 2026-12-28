"""Optional compatibility check with M6's visible-parts and language diagnostics."""

from pathlib import Path
import tempfile

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, launch, visible_parts
from accessibility.publication import check_rendered, required_parts
from activities.preview import build


def inventory(model):
    """Independent expectations for the two fixed draft lessons at revision 1."""
    navigation = ("model", "chapters", "predict", "worked", "explain")
    questions = {"recall": 3 if model == "interval" else 2, "predict": 3, "compare": 3}
    names = required_parts(navigation=navigation, activities=questions, figures=(model,),
                           tables=(model,), simulations=(model,), videos=("chapters",))
    selectors = {
        "title": "header h2", "heading": ".ok-model h3", "body": "header .ok-lead",
        f"simulation/{model}/instructions": ".ok-model > p:first-of-type",
        f"simulation/{model}/controls": "[data-live-controls]",
        f"simulation/{model}/result": ".ok-result",
        f"simulation/{model}/description": "[data-assumptions] p:first-of-type",
        f"simulation/{model}/data": ".ok-matrix tbody",
        f"figure/{model}/caption": ".ok-model figcaption",
        f"figure/{model}/description": "[data-description] p",
        f"table/{model}/caption": ".ok-matrix caption",
        f"table/{model}/headers": ".ok-matrix thead",
        f"table/{model}/data": ".ok-matrix tbody",
        "video/chapters/controls": "[data-player-controls]",
        "video/chapters/captions": "[data-frame]:not([hidden]) [data-caption]",
        "video/chapters/description": "[data-frame]:not([hidden]) .ok-scene",
        "video/chapters/transcript": "[data-transcript] ol",
        **{f"navigation/{key}/name": f'.ok-index a[href="#{model}-{key}"]' for key in navigation},
    }
    for key in questions:
        root = f'[data-exercise="{key}"]'
        selectors[f"activity/{key}/instructions"] = root + " > p:first-of-type"
        selectors[f"activity/{key}/controls"] = root + " details:first-of-type summary"
        selectors[f"activity/{key}/feedback"] = root + " details:first-of-type p"
    if names != selectors.keys():
        raise AssertionError("M6 components and M4 selectors disagree")

    extra = {
        "inputChoices": "[data-ranges]",
        "textRoute": "header .ok-text", "play": "[data-play]", "reset": "[data-reset]",
        "manual": "[data-assumptions] p:last-child", "prompt": ".ok-project > p:first-of-type",
        "rubric": ".ok-project > details:first-of-type p", "transfer": ".ok-project > p:last-of-type",
        "transferAnswer": ".ok-project > details:last-of-type p", "credit": ":scope > .ok-guide",
    }
    if model == "interval":
        extra.update({
            "notes": "[data-notebook] p:first-of-type", "table": "[data-notebook] table",
            "practice": "[data-practice] legend", "practiceResult": "[data-practice] [role=status]",
            "story": "[data-variant]:nth-of-type(2) > p", "height": "[data-variant]:nth-of-type(3) > p",
        })
    else:
        extra["advanced"] = ".ok-adjust summary"
    for i in range(1, 4):
        extra[f"solution/{i}"] = f"[data-solution] li:nth-child({i})"
        extra[f"hint/{i}"] = f".ok-pair section:first-child:has([data-solution]) > details:nth-of-type({i}) p"
    for key, count in questions.items():
        for i in range(2, count + 1):
            root = f'[data-exercise="{key}"] details:nth-of-type({i})'
            extra[f"{key}/{i}/label"] = root + " summary"
            extra[f"{key}/{i}/feedback"] = root + " p"
    return names | extra.keys(), selectors | extra


def inspect(browser, files, model, lang):
    local = LocalFiles(browser, files, scripts=True, touch=True)
    try:
        fragment = model + "-model"
        page = local.open("index.html" if lang == "en" else lang + ".html", fragment)
        current = page.locator("[data-current-language] bdi")
        expect(current).to_be_visible()
        selected = current.get_attribute("lang")
        book = page.locator(f'[data-lab="{model}"]')
        book.locator("details").evaluate_all("els => els.forEach(el => el.open = true)")
        if model == "interval":
            book.locator("[data-practice] button").tap()
        expected, selectors = inventory(model)
        total = 0
        for index in range(4):
            book.locator("[data-chapter]").nth(index).tap()
            expect(book.locator("[data-frame]:visible")).to_have_count(1)
            expect(book.locator("[data-frame]:visible").get_by_role("img")).to_have_count(1)
            description = book.locator("[data-frame]:visible svg").get_attribute("aria-label")
            if not description or not description.strip():
                raise AssertionError("Missing illustration description")
            observations = visible_parts(book, selectors)
            total += check_rendered(expected, observations, locale=lang, selected=selected,
                                    destination=fragment, actual_destination=page.url.split("#")[-1])
        return total
    finally:
        local.close()


def main():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as runner:
        output = Path(tmp) / "workshop"
        build(output)
        files = {name: (output / name).read_bytes() for name in ("index.html", "pt-BR.html")}
        browser = launch(runner)
        try:
            for lang in ("en", "pt-BR"):
                for model in ("interval", "string"):
                    total = inspect(browser, files, model, lang)
                    print(f"{lang} · {model} · {total} visible checks across four chapters")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
