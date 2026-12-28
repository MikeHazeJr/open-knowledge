"""Count translatable fields using the same selector that resolves guest passages."""

from collections import Counter

from knowledge.languages import Languages
from locales import LAUNCH


def translatable_fields(package):
    # Count a shared label once, even if dozens of pages use it. Vocabulary is optional.
    for group in ("domains", "lenses"):
        for row in package["taxonomy"][group]:
            for field in ("label", "scope"):
                yield "catalog", f'{group}/{row["id"]}/{field}', row[field]
    for name, values in sorted(package["taxonomy"]["relations"].items()):
        yield "catalog", f"relations/{name}", values
    for edge in package["links"]:
        yield "catalog", f'links/{edge["from"]}/{edge["type"]}/{edge["to"]}', edge["why"]
    for row in package["records"]:
        key = row["id"]
        for field in ("label", "summary", "scope", "criterion"):
            if field in row:
                yield key, field, row[field]
        for level in row.get("levels", []):
            for field in ("label", "body"):
                yield key, f'levels/{level["id"]}/{field}', level[field]
        for index, hint in enumerate(row.get("hints", [])):
            yield key, f"hints/{index}", hint
        table = row.get("representation", {})
        if table.get("kind") == "table":
            yield key, "caption", table["caption"]
            for index, col in enumerate(table["columns"]):
                yield key, f"columns/{index}", col


def report(package):
    """Use only validated public catalog data. Availability never implies approval."""
    selector = Languages(package)
    fields = list(translatable_fields(package))
    languages = {}
    for locale in sorted(package["locales"]):
        gaps, reviews = [], Counter()
        for target, field, values in fields:
            meta, _ = selector.select(target, values, locale)
            reviews[meta["review"]] += 1
            if meta["fallback"]:
                gaps.append([target, field, meta["lang"]])
        languages[locale] = {
            "fields": len(fields), "fallbacks": len(gaps), "missing": gaps,
            "review": dict(reviews),
        }
    return {
        "catalogRevision": package["editorial"]["revision"], "mode": package["mode"],
        "defaultLocale": package["defaultLocale"], "languages": languages,
        "requiredLocales": list(LAUNCH), "testOnlyLocales": sorted(set(languages) - set(LAUNCH)),
        "rights": {r["id"]: r["license"] for r in package["rights"]},
        "citationLinks": sum(r["id"].startswith("source:") for r in package["records"]),
        "uiReview": "pending", "distributionAuthorized": False,
    }
