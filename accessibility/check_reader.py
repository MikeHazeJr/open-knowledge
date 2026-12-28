"""Inspect each visible teaching depth in an offline v1 edition. No publication authority."""

import argparse
from collections import defaultdict
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from accessibility.browser import LocalFiles, launch, visible_parts
from accessibility.publication import check_matrix, check_rendered, required_parts
from knowledge import bundle
from knowledge.formats import Invalid, encode
from knowledge.proof import filename
from knowledge.reader import Reader
from locales import LAUNCH, controls, dictionaries
from offline.package import build


def return_links(catalog):
    """Collect every return by its destination level in stable route order."""
    links = defaultdict(list)
    for other in catalog["records"]:
        for level in other.get("levels", []):
            for run in level["body"][other["sourceLocale"]]:
                if isinstance(run, dict) and "anchor" in run:
                    source = f'{other["id"]}/{level["id"]}/{run["anchor"]}'
                    links[run["target"], run["level"]].append(f"navigation/return/{source}/name")
    return links


def article_paragraphs(catalog, record, returns):
    """Inventory the expected supporting text and navigation before opening a page."""
    if record.get("lenses"):
        yield "lenses"
    yield "summary"
    for key in ("scope", "criterion"):
        if key in record:
            yield key
    for level in record.get("levels", []):
        yield from returns.get((record["id"], level["id"]), ())
    for index, _ in enumerate(record.get("hints", [])):
        yield f"hint/{index}/text"
    for link in ("steps", "about", "uses", "objective", "claims"):
        if link in record:
            yield f"navigation/{link}/name"
    for index, edge in enumerate(catalog["links"]):
        if record["id"] in (edge["from"], edge["to"]):
            yield f"navigation/edge/{index}/name"


def check_passage_copy(article, reading, summary_position):
    """Compare resolved teaching text to the actual offline copy, including fallback."""
    level, = reading["levels"]
    table = reading["details"].get("representation", {})
    has_table = table.get("kind") == "table"
    expected = {
        "title": reading["label"]["text"], "heading": level["label"]["text"],
        "summary": reading["summary"]["text"],
        "body": "".join(run if isinstance(run, str) else run["text"] for run in level["body"]),
    }
    if has_table:
        expected.update({"caption": table["caption"]["text"],
                         "columns": [c["text"] for c in table["columns"]], "rows": table["rows"]})
    actual = article.evaluate("""(root, {target, summary, hasTable}) => {
      const visible = el => el && !el.closest('[aria-hidden="true"]') &&
        el.checkVisibility({visibilityProperty: true, opacityProperty: true});
      const text = el => visible(el) ? el.innerText : null;
      // Omit reader notices and accessible context from authored prose only.
      function prose(node) {
        if (!node) return '';
        if (node.nodeType === Node.TEXT_NODE) return node.textContent;
        if (node.nodeType !== Node.ELEMENT_NODE) return '';
        if (!visible(node) || node.matches('.hint,.alias,.draft,.fallback')) return '';
        if (node.matches('details')) return prose(node.querySelector('summary'));
        return [...node.childNodes].map(prose).join('');
      }
      const heading = root.querySelector('h3[id="' + target + '"]');
      const fields = {
        title: text(root.querySelector('h2 > bdi')),
        heading: text(heading.querySelector('bdi')),
        summary: text(root.querySelector(':scope > p:nth-of-type(' + summary + ') > bdi')),
        body: prose(heading.nextElementSibling)
      };
      if (hasTable) {
        fields.caption = text(root.querySelector('caption > bdi'));
        fields.columns = [...root.querySelectorAll('thead th > bdi')].map(text);
        fields.rows = [...root.querySelectorAll('tbody tr')].map(row => [...row.cells].map(text));
      }
      return fields;
    }""", {"target": level["target"], "summary": summary_position, "hasTable": has_table})

    def normalized(value):
        if isinstance(value, list):
            return [normalized(item) for item in value]
        return " ".join(value.split()) if isinstance(value, str) else value

    for field, reference in expected.items():
        if normalized(actual.get(field)) != normalized(reference):
            raise Invalid(f'{level["target"]} · catalog mismatch in {field}')
    return len(expected)


def observe(local, catalog, *, additional=(), preview=False):
    """Read the actual document for each anchor, including disclosed terms."""
    languages = tuple(dict.fromkeys((*LAUNCH, *additional)))
    reader = Reader(catalog, preview=preview)
    tables = dictionaries()
    for lang in languages:
        if lang not in catalog["locales"] or lang not in tables:
            raise Invalid(f"missing required reader edition {lang}")
    inventories, renderings, failures = {}, {}, {}
    returns = return_links(catalog)
    for record in catalog["records"]:
        table = record.get("representation", {}).get("kind") == "table"
        paragraphs = list(article_paragraphs(catalog, record, returns))
        for level in record.get("levels", []):
            target = record["id"] + "/" + level["id"]
            terms = [run["anchor"] for run in level["body"][record["sourceLocale"]]
                     if isinstance(run, dict) and "anchor" in run]
            navigation = ["connections", "skip", "guide", "language", *("explore/" + key for key in terms)]
            parts = required_parts(navigation=navigation, terms=terms,
                                   tables=["observations"] if table else [])
            parts.update(paragraphs)
            inventories[target] = parts
            selectors = {"title": "h2", "heading": f'h3[id="{target}"]',
                         "body": f'h3[id="{target}"] + div', "navigation/connections/name": ".nearby"}
            selectors.update({key: f":scope > p:nth-of-type({index})"
                              for index, key in enumerate(paragraphs, 1)})
            if table:
                selectors.update({"table/observations/caption": "caption",
                                  "table/observations/headers": "thead",
                                  "table/observations/data": "tbody"})
            for lang in languages:
                name = filename(lang, catalog["defaultLocale"])
                page = local.open(name, target)
                expect(page.locator("h3:focus")).to_have_id(target)
                article = page.locator(selectors["heading"]).locator("..")
                expect(article.locator(":scope > p")).to_have_count(len(paragraphs))
                compared = check_passage_copy(article, reader.read(target, lang), paragraphs.index("summary") + 1)
                labels = controls(lang, tables).labels
                switch = article.locator(f'.versions:has(a[href$="#{target}"])')
                expect(switch).to_have_accessible_name(labels["reader.language"])
                expect(switch.locator("[aria-current] bdi")).to_have_attribute("lang", lang)
                expect(switch.locator("[aria-current] bdi")).to_have_text(catalog["locales"][lang]["name"])
                choice = page.locator(".language-status strong bdi")
                expect(choice).to_be_visible()
                expect(choice).to_have_text(catalog["locales"][lang]["name"])
                item = renderings[lang, target] = {
                    "sourceComparisons": compared,
                    "parts": visible_parts(article, selectors), "selected": choice.get_attribute("lang"),
                    "destination": page.evaluate("location.hash.slice(1)"),
                }
                item["parts"].update(visible_parts(page.locator("body"), {
                    "navigation/skip/name": ".offline a:first-child",
                    "navigation/guide/name": ".offline a:last-child",
                    "navigation/language/name": f'.versions:has(a[href$="#{target}"]) [aria-current]',
                }))
                for term in terms:
                    selector = f'summary[id="{target}/{term}"]'
                    disclosure = article.locator(selector)
                    disclosure.press("Space")
                    expect(article.locator(selector + " + p")).to_be_visible()
                    item["parts"].update(visible_parts(article, {
                        f"term/{term}/name": selector, f"term/{term}/definition": selector + " + p",
                        f"navigation/explore/{term}/name": selector + " + p + a",
                    }))
                    disclosure.press("Space")
                try:
                    check_rendered(parts, item["parts"], locale=lang, selected=item["selected"],
                                   destination=target, actual_destination=item["destination"])
                except Invalid as error:
                    failures[lang, target] = str(error)
    if not failures:
        check_matrix(catalog, inventories, renderings, additional=additional)
    return inventories, renderings, failures


def report(catalog, observations, *, additional=()):
    """Return only identifiers and diagnostic reasons. Exclude all lesson and learner text."""
    inventories, renderings, failures = observations
    languages = {}
    for lang in dict.fromkeys((*LAUNCH, *additional)):
        gaps = {target: reason for (language, target), reason in failures.items() if language == lang}
        languages[lang] = {
            "opened": sum(language == lang for language, _ in renderings),
            "sourceComparisons": sum(view["sourceComparisons"] for (tag, _), view in renderings.items()
                                     if tag == lang),
            "flagged": len(gaps), "gaps": gaps,
        }
    return {"mode": catalog["mode"], "catalogRevision": catalog["editorial"]["revision"],
            "depths": len(inventories), "languages": languages,
            "scope": "offline reading components only, independent review required"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=bundle.EXAMPLE)
    parser.add_argument("--preview", action="store_true", help="local unpublished inspection")
    parser.add_argument("--archive", type=Path, help="first compare the exact ZIP with this build")
    parser.add_argument("--support", action="append", default=[], help="require an additional exact language")
    parser.add_argument("--require-native", action="store_true", help="fail on any flagged reading component")
    args = parser.parse_args()
    try:
        catalog = bundle.load(args.catalog)
        edition = build(catalog, preview=args.preview)
        if args.archive:
            edition.verify(args.archive)
        with sync_playwright() as playwright:
            browser = launch(playwright)
            try:
                local = LocalFiles(browser, edition.files, width=1024)
                try:
                    result = observe(local, catalog, additional=args.support, preview=args.preview)
                finally:
                    local.close()
            finally:
                browser.close()
        sys.stdout.buffer.write(encode(report(catalog, result, additional=args.support), pretty=True))
        if args.require_native and result[2]:
            parser.exit(1, "incomplete reading components · inspect the flagged paths\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
