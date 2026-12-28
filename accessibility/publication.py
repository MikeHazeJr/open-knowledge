"""Assess direct-language coverage separately from access, fallback and publication authority."""

import argparse
import sys

from knowledge import bundle
from knowledge.formats import Invalid, encode, has_text
from knowledge.languages import Languages
from knowledge.reader import Reader
from locales import LAUNCH, controls, dictionaries
from offline.coverage import translatable_fields


def catalog_checks(package, *, additional=()):
    """Inspect validated v1 fields, including the original author's language.

    Output is diagnostic. A clean catalog cannot establish rendered coverage or human fluency.
    """
    languages = tuple(dict.fromkeys((*LAUNCH, *additional)))
    selector = Languages(package)
    ui = dictionaries()
    owners = {"catalog": package, **{r["id"]: r for r in package["records"]}}
    translations = {(r["target"], r["locale"]): r for r in package["translations"]}
    fields = list(translatable_fields(package))
    lessons = {k: len(row["levels"]) for k, row in owners.items() if row.get("levels")}
    results = {}
    for lang in languages:
        absent, unavailable, mixed, unreviewed = [], [], [], []
        versions, vocabulary = [], []
        for key, field, values in fields:
            if lang not in values:
                absent.append([key, field])
                continue
            meta, value = selector.select(key, values, lang)
            if meta["lang"] != lang or meta["fallback"]:
                unavailable.append([key, field])
                continue
            if field.endswith("/body"):
                for index, run in enumerate(value):
                    if isinstance(run, dict) and run.get("lang", lang) not in (lang, "zxx"):
                        mixed.append([key, field, index, run["lang"]])
        for key, row in owners.items():
            decision = row if row["sourceLocale"] == lang else translations.get((key, lang))
            if decision is not None:
                entry = decision["editorial"]
                if entry["state"] != "approved" or not entry.get("approval", {}).get("languageQualification"):
                    unreviewed.append(key)
            for level in row.get("levels", []):
                source_revision = row["editorial"]["revision"]
                versions.append({
                    "target": key + "/" + level["id"], "locale": lang,
                    "original": row["sourceLocale"], "sourceRevision": source_revision,
                    "basedOnRevision": decision.get("sourceRevision", source_revision) if decision else None,
                    "editionRevision": decision["editorial"]["revision"] if decision else None,
                    "method": decision.get("method", "original") if decision else None,
                    "rights": decision["editorial"]["rights"] if decision else None,
                    "state": decision["editorial"]["state"] if decision else "missing",
                })
            if row.get("vocabulary"):
                meta, words = selector.select(key, row["vocabulary"], lang)
                if words and meta["fallback"]:
                    vocabulary.append([key, meta["lang"]])
            # v1 table cells are literal strings. Require an editorial decision for
            # shared words instead of silently treating them as localized fields.
            for i, data in enumerate(row.get("representation", {}).get("rows", [])):
                for j, cell in enumerate(data):
                    if any(char.isalpha() for char in cell):
                        mixed.append([key, f"rows/{i}/{j}", None, "unlocalized"])
        wrong_text = {key for key, _ in absent + unavailable} | {issue[0] for issue in mixed}
        exact_ui = controls(lang, ui)
        declared = package["locales"].get(lang)
        results[lang] = {
            "declared": declared is not None,
            "matchingUI": bool(declared and not exact_ui.fallback and exact_ui.direction == declared["dir"]),
            "missing": absent, "unavailable": unavailable, "checkEmbeddedText": mixed,
            "needsLanguageReview": unreviewed,
            "vocabularyFallback": vocabulary, "editions": versions,
            "lessonsWithTextGaps": sorted(set(lessons) & wrong_text),
        }
    originals = sorted(key for key, row in owners.items()
                       if row["editorial"]["state"] != "approved"
                       or not row["editorial"].get("approval", {}).get("languageQualification"))
    pending = sorted(item["id"] for item in package["rights"] if item["license"] == "pending")
    ready = not (originals or pending) and package["mode"] == "published" and package["defaultLocale"] == "en" and all(
        result["declared"] and result["matchingUI"] and not any(
            result[key] for key in ("missing", "unavailable", "checkEmbeddedText", "needsLanguageReview",
                                    "vocabularyFallback")
        ) for result in results.values()
    )
    return {
        "mode": package["mode"], "defaultLocale": package["defaultLocale"],
        "required": list(languages), "testOnly": sorted(set(package["locales"]) - set(languages)),
        "lessonRecords": len(lessons), "depths": sum(lessons.values()),
        "requiredFields": len(fields), "languages": results, "catalogReadyForRenderedChecks": ready,
        "originalsNeedingLanguageReview": originals, "rightsPending": pending,
        "pendingOutsideCatalog": ["rendered lesson inventory", "UI and media language review",
                                  "fluent speaker and assistive technology qualification"],
    }


def required_parts(*, navigation, examples=(), activities=(), figures=(), tables=(), videos=(),
                   audio=(), simulations=(), terms=(), vocabulary=(), hints=(), feedback=(),
                   separate_model_text=False):
    """Build transient assertions from the independent lesson inventory, never the observed DOM."""
    if not navigation:
        raise Invalid("supply every expected navigation control")
    parts = {"title", "heading", "body"}
    # Some hosts combine their prediction and model in the instructions and description.
    # Keep the existing shared slots and check separately rendered text when provided.
    simulation_parts = ("instructions", "controls", "result", "description", "data")
    if separate_model_text:
        simulation_parts += ("prediction", "model")
    for kind, ids, components in (
        ("navigation", navigation, ("name",)),
        ("term", terms, ("name", "definition")),
        ("vocabulary", vocabulary, ("text",)),
        ("hint", hints, ("text",)),
        ("feedback", feedback, ("text",)),
        ("example", examples, ("text",)),
        ("activity", activities, ("instructions", "controls", "feedback")),
        ("figure", figures, ("caption", "description")),
        ("table", tables, ("caption", "headers", "data")),
        ("video", videos, ("controls", "captions", "transcript", "description")),
        ("audio", audio, ("controls", "transcript")),
        ("simulation", simulations, simulation_parts),
    ):
        for key in ids:
            if not key:
                raise Invalid("missing component identifier")
            for part in components:
                name = f"{kind}/{key}/{part}"
                if name in parts:
                    raise Invalid("duplicate component identifier")
                parts.add(name)
    return parts


def check_rendered(required, observations, *, locale, selected, destination, actual_destination):
    """Compare a single visible depth with its expected texts and selected language.

    observations maps each expected slot to the visible text and actual language metadata.
    Neither catalog metadata alone nor a matching HTML language attribute certifies fluency.
    """
    if not {"title", "heading", "body"} <= required or not any(p.startswith("navigation/") for p in required):
        raise Invalid("incomplete expected lesson inventory")
    if selected != locale:
        raise Invalid("current language missing or different from selection")
    if not destination or destination != actual_destination:
        raise Invalid("language switch changed the passage")
    failures = []
    for slot in sorted(required | observations.keys()):
        item = observations.get(slot)
        if slot not in required:
            failures.append(f"{slot}: inspect unlisted component")
        elif not item or not isinstance(item.get("text"), str) or not has_text(item["text"]):
            failures.append(f"{slot}: missing text")
        elif item.get("lang") != locale or item.get("fallback") is not False:
            failures.append(f"{slot}: wrong language or fallback")
        elif any(tag not in (locale, "zxx") for tag in item.get("embedded", ())):
            failures.append(f"{slot}: unexpected embedded language")
    if failures:
        raise Invalid(" | ".join(failures))
    return len(required)


def check_matrix(package, inventories, renderings, *, additional=()):
    """Require one observed view of every teaching depth in every supported language.

    Inputs are in-memory test observations. No catalog, approval or distribution state is changed.
    """
    targets = {row["id"] + "/" + level["id"]: row
               for row in package["records"] for level in row.get("levels", [])}
    if not targets or inventories.keys() != targets.keys():
        raise Invalid("expected an independent inventory for every lesson depth")
    languages = set(LAUNCH) | set(additional)
    expected = {(tag, path) for tag in languages for path in targets}
    if renderings.keys() != expected:
        difference = sorted(expected ^ renderings.keys())[0]
        raise Invalid(f"missing or unexpected rendered lesson {difference}")
    for (lang, target), view in renderings.items():
        required = inventories[target]
        if targets[target].get("representation", {}).get("kind") == "table":
            if not {"caption", "headers", "data"} <= {
                part.rsplit("/", 1)[-1] for part in required if part.startswith("table/")
            }:
                raise Invalid(f"{target}: missing table inventory")
        try:
            check_rendered(required, view["parts"], locale=lang, selected=view.get("selected"),
                           destination=target, actual_destination=view.get("destination"))
        except Invalid as error:
            raise Invalid(f"{lang} {target} · {error}") from error
    return len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", default=bundle.EXAMPLE)
    parser.add_argument("--preview", action="store_true", help="local editorial inspection only")
    parser.add_argument("--support", action="append", default=[], help="also require this exact language")
    parser.add_argument("--require-ready", action="store_true", help="exit nonzero if catalog checks fail")
    args = parser.parse_args()
    try:
        package = bundle.load(args.catalog)
        Reader(package, preview=args.preview)
        result = catalog_checks(package, additional=args.support)
        sys.stdout.buffer.write(encode(result, pretty=True))
        if args.require_ready and not result["catalogReadyForRenderedChecks"]:
            parser.exit(1, "incomplete catalog · see language diagnostics\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
