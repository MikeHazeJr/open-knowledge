"""List pilot editions for independent review. Never approves or filters content."""

import argparse
import sys
from collections import Counter

from content.pilot.checks.coverage_proposal import PILOT
from knowledge import bundle
from knowledge.formats import encode

LANGUAGES = ("en", "pt-BR")


def common_fields(key, owner):
    """Include the locale maps on the same page as each level."""
    if key == "catalog":
        for group in ("domains", "lenses"):
            for topic in owner["taxonomy"][group]:
                for name in ("label", "scope"):
                    yield f'{group}/{topic["id"]}/{name}', topic[name]
        for name, label in owner["taxonomy"]["relations"].items():
            yield "relations/" + name, label
        for link in owner["links"]:
            yield "/".join([link["from"], link["type"], link["to"], "why"]), link["why"]
        return
    for field in ("label", "summary", "scope", "criterion", "vocabulary"):
        if field in owner or (field == "vocabulary" and key.startswith("concept:")):
            yield field, owner.get(field, {})
    for i, hint in enumerate(owner.get("hints", [])):
        yield f"hints/{i}", hint
    rep = owner.get("representation", {})
    if rep.get("kind") == "table":
        yield "caption", rep["caption"]
        for i, column in enumerate(rep["columns"]):
            yield f"columns/{i}", column


def rows(catalog):
    """Local diagnostic for this v1 pilot, including its cited claims and sources."""
    translations = {(t["target"], t["locale"]): t for t in catalog["translations"]}
    licenses = {r["id"]: r["license"] for r in catalog["rights"]}
    owners = {"catalog": catalog, **{r["id"]: r for r in catalog["records"]}}
    for key, owner in owners.items():
        original = owner["sourceLocale"]
        source = owner["editorial"]
        shared = dict(common_fields(key, owner))
        for level in owner.get("levels", [None]):
            fields = shared.copy()
            target = key
            if level:
                target += "/" + level["id"]
                fields.update({"level/label": level["label"], "level/body": level["body"]})
            for locale in LANGUAGES:
                translated = locale != original
                entry = translations.get((key, locale), {}) if translated else {}
                editorial = entry.get("editorial", {}) if translated else source
                rights = {source.get("rights"), editorial.get("rights")}
                if "locatorRights" in owner:
                    rights.add(owner["locatorRights"])
                yield {
                    "target": target,
                    "locale": locale,
                    "sourceLocale": original,
                    "revision": source["revision"],
                    "sourceState": source["state"],
                    "translationRevision": editorial.get("revision") if translated else None,
                    "method": entry.get("method") if translated else "original",
                    "state": editorial.get("state", "missing"),
                    "stale": translated and entry.get("sourceRevision") != source["revision"],
                    "unknownRights": any(ref not in licenses for ref in rights),
                    "rightsGap": any(licenses.get(ref) in (None, "pending") for ref in rights),
                    "needsReview": (source["state"] != "approved" or editorial.get("state") != "approved"
                                    or "languageQualification" not in source.get("approval", {})
                                    or "languageQualification" not in editorial.get("approval", {})),
                    "fields": list(fields),
                    "missing": [name for name, values in fields.items() if not values.get(locale)],
                }


def summary(entries):
    totals = Counter()
    for row in entries:
        totals["editionRows"] += 1
        totals["depthRows"] += "/" in row["target"]
        for key in ("stale", "unknownRights", "rightsGap", "needsReview", "missing"):
            totals[key] += bool(row[key])
    return dict(totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", action="store_true", help="include field names and revisions for each route")
    args = parser.parse_args()
    entries = list(rows(bundle.load(PILOT)))
    sys.stdout.buffer.write(encode(entries if args.rows else summary(entries), pretty=True))
