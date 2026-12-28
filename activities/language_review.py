"""Report actual v1 language gaps on activity surfaces without issuing approvals."""

import json

from knowledge.bundle import load
from knowledge.reader import Reader

from .preview import TARGETS


def displayed(page):
    """Follow the fields used in objects.mjs. Count a repeated skill just once."""
    yield "label", page["label"]
    details = page["details"]
    if page["id"].startswith("skill:"):
        yield "criterion", details["criterion"]
        return
    yield "summary", page["summary"]
    for level in page["levels"]:
        prefix = level["target"].split("/", 1)[1]
        yield prefix + "/label", level["label"]
        yield prefix + "/body", level
        for run in level["body"]:
            if not isinstance(run, dict) or "target" not in run:
                continue
            term = run["returnTo"].split("/", 1)[1]
            for key in ("label", "definition"):
                yield term + "/" + key, run[key]
            for domain in run["domains"]:
                yield term + "/domain/" + domain["id"], domain
    table = details.get("representation", {})
    if table.get("kind") == "table":
        yield "caption", table["caption"]
        for i, label in enumerate(table["columns"]):
            yield f"column/{i}", label
    for i, hint in enumerate(details.get("hints", [])):
        yield f"hint/{i}", hint


def issues(reader, targets, language):
    """Report field names and revisions only. No learner or reviewer information."""
    result = []
    for target in targets:
        page = reader.read(target, language)
        for name, field in displayed(page):
            needs_language = field["fallback"] or field["lang"].lower() != language.lower()
            if needs_language or field["review"] != "approved":
                result.append({
                    "record": page["id"], "field": name, "needsLanguage": needs_language,
                    **{key: field[key] for key in ("lang", "sourceLocale", "sourceRevision",
                                                   "method", "revision", "review")},
                })
    return result


def main():
    package = load()
    if package["mode"] != "example":
        raise ValueError("expected the unapproved example")
    reader = Reader(package, preview=True)
    print(json.dumps({
        "mode": package["mode"],
        "catalogRevision": package["editorial"]["revision"],
        "displayedFieldIssues": {lang: issues(reader, TARGETS.values(), lang) for lang in ("en", "pt-BR")},
        "outsideCatalog": {
            "status": "draft",
            "needsSeparateReview": [
                "controls", "prompts", "captions", "transcripts", "illustrations", "descriptions",
                "units", "model output", "worked examples", "hints", "feedback", "credits",
            ],
        },
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
