"""Launch-language preflight on a validated v1 selection. Never used by a learner."""

from collections import Counter
from unicodedata import category

from knowledge.languages import _fields

from .components import gaps
from .editing import owners, revision

OFFICIAL_DIRECTIONS = {"en": "ltr", "pt-BR": "ltr"}
SUPPORTED = tuple(OFFICIAL_DIRECTIONS)
MEDIA = {"image", "audio", "video", "model"}


def media_fields(kind):
    if kind == "video":
        return ("alternative", "transcript", "captions")
    if kind == "audio":
        return ("alternative", "transcript")
    return ("alternative",) if kind in MEDIA else ()


def embedded_text(owner, locale):
    """Flag explicit language changes for review, without guessing a language from text."""
    findings = []
    for level in owner.get("levels", []):
        runs = level["body"].get(locale, [])
        native_words = any(any(x.isalpha() for x in (r if isinstance(r, str) else r["text"]))
                           for r in runs if isinstance(r, str) or r.get("lang", locale) == locale)
        for i, run in enumerate(runs):
            if isinstance(run, dict) and run.get("lang", locale) not in {locale, "zxx"}:
                findings.append({"level": level["id"], "index": i, "lang": run["lang"],
                                 "nativeTextAlongside": native_words})
    return findings


def _paths(value, path=""):
    """Find exact locations without maintaining a second list of v1 localized fields."""
    if isinstance(value, dict):
        yield id(value), path
        for key, child in value.items():
            yield from _paths(child, path + "/" + key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _paths(child, path + "/" + str(index))


def _extra_gaps(owner, paths):
    # v1 shares cells across editions. Put language and units in localized headers.
    table = owner.get("representation", {})
    if table.get("kind") == "table":
        for i, row in enumerate(table["rows"]):
            for j, cell in enumerate(row):
                if any(category(char).startswith("L") for char in cell):
                    yield f"{paths[id(table)]}/rows/{i}/{j} (shared cell needs localization)"


def report(catalog, bindings=(), components=(), *, decisions=None, team=None, when=None):
    """A direct map lookup only. Never ask a resolver for its fallback text.

    Decisions are the active round's replayed, revision-bound decisions. Imported
    catalog metadata never supplies either half of the independent review.
    """
    decisions = decisions or {}
    entries = owners(catalog)
    paths = dict(_paths(catalog))
    result = []
    for target, row in entries.items():
        if "@" in target:
            continue
        fields = list(_fields(row, target))
        extra = list(_extra_gaps(row, paths))
        for lang in SUPPORTED:
            original = row["sourceLocale"] == lang
            key = target if original else target + "@" + lang
            item = entries.get(key)
            missing = [paths[id(values)] + "/" + lang for _, values in fields if lang not in values]
            if lang not in catalog["locales"]:
                missing.append("/locales/" + lang)
            elif catalog["locales"][lang]["dir"] != OFFICIAL_DIRECTIONS[lang]:
                missing.append(f"/locales/{lang}/dir (expected {OFFICIAL_DIRECTIONS[lang]})")
            embedded = embedded_text(row, lang)
            for flag in embedded:
                if not flag["nativeTextAlongside"]:
                    level = next(level for level in row["levels"] if level["id"] == flag["level"])
                    missing.append(paths[id(level)] + "/body/" + lang + "/" + str(flag["index"])
                                   + " (no native text with embedded language)")
            missing.extend(extra)
            for b in bindings:
                if b["source"] != target or b["use"] == "link-only":
                    continue
                for name in media_fields(b["resource"]["kind"]):
                    if not b.get("asset", {}).get(name, {}).get(lang):
                        missing.append("asset/" + name + "/" + lang)
            source_revision = revision(row) if original else item["sourceRevision"] if item else None
            stale = item is not None and source_revision != revision(row)
            attached = {}
            for part in components:
                if part["target"] != target:
                    continue
                absent, obsolete = gaps(part, entries, lang)
                missing.extend(absent)
                stale = stale or obsolete
                edition = part["editions"].get(lang)
                attached[part["id"]] = {
                    "kind": part["kind"], "level": part["level"], "stale": obsolete,
                    "digest": edition["sha256"] if edition else None,
                }

            def signed(axis):
                check = decisions.get((axis, key))
                if not (check and team and when):
                    return False
                person = team[check["actor"]]
                return person["through"] >= when and (axis != "language" or lang in person["locales"])

            language, subject = signed("language"), signed("subject")
            if not item or missing:
                status = "missing"
            elif stale:
                status = "stale"
            elif not (language and subject):
                status = "unreviewed"
            else:
                status = "reviewed"
            result.append({
                "target": target, "locale": lang, "originalLocale": row["sourceLocale"],
                "originalRevision": revision(row), "sourceRevision": source_revision,
                "translationRevision": revision(item) if item and not original else None,
                "method": "original" if original else item["method"] if item else None,
                "missing": missing, "stale": stale, "languageReview": language,
                "subjectReview": subject, "status": status, "components": attached,
                "embeddedText": embedded,
            })
    totals = {lang: dict(Counter(r["status"] for r in result if r["locale"] == lang))
              for lang in SUPPORTED}
    return {
        "supported": list(SUPPORTED), "totals": totals,
        "fieldsComplete": all(row["status"] in {"unreviewed", "reviewed"} for row in result),
        "nativeReviewsComplete": catalog["mode"] == "draft" and all(
            row["status"] == "reviewed" for row in result),
        "items": result,
    }
