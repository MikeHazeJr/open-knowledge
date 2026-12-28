"""Private inventories for first-party lesson surfaces that v1 cannot carry."""

import re

from .common import require, shape, visible
from .editing import owners, revision


# A minimum inventory. The reviewer must compare the full rendered state space.
REQUIRED = {
    "activity": {"instructions", "controls", "feedback", "alternative"},
    "simulation": {"instructions", "controls", "limits", "units", "result", "reset", "alternative", "data"},
    "image": {"caption", "alternative"},
    "model": {"alternative"},
    "audio": {"controls", "alternative", "transcript"},
    "video": {"controls", "alternative", "transcript", "captions"},
}


def check(catalog, components):
    """Only catalog authors, grants and language methods can cover this private supplement."""
    require(isinstance(components, list), "Expected a list of private components.")
    rows, seen = owners(catalog), set()
    slug = r"[a-z][a-z0-9-]*"
    for part in components:
        shape(part, ["id", "target", "level", "kind", "editions"])
        key = visible(part["id"])
        require(re.fullmatch(slug, key) and key not in seen and part["kind"] in REQUIRED,
                "Use distinct component IDs and a known kind.")
        seen.add(key)
        target = rows.get(part["target"])
        require(target and part["level"] in {s["id"] for s in target.get("levels", [])},
                "Pin a component to an existing record and level.")
        source = target["sourceLocale"]
        require(type(part["editions"]) is dict and source in part["editions"],
                "Start with the component in the original language.")
        for tag, edition in part["editions"].items():
            original = tag == source
            entry = target if original else rows.get(part["target"] + "@" + tag)
            shape(edition, ["revision", "sha256", "rights", "fields"] + ([] if original else ["sourceDigest"]))
            require(entry and entry["editorial"]["rights"] == edition["rights"],
                    "Components must share the corresponding edition's provenance and authored grant.")
            require(type(edition["revision"]) is int and edition["revision"] > 0,
                    "Pin the corresponding v1 revision.")
            for name in ("sha256",) if original else ("sha256", "sourceDigest"):
                require(re.fullmatch("[a-f0-9]{64}", visible(edition[name])), "Pin exact component bytes.")
            require(type(edition["fields"]) is dict, "List the component fields for this edition.")
            for key, value in edition["fields"].items():
                require(re.fullmatch(slug + "(?:/" + slug + ")*", key), "Use a stable field path.")
                visible(value)


def gaps(part, rows, locale):
    """Return missing field paths and whether this edition refers to obsolete material."""
    editions = part["editions"]
    fields = {key for edition in editions.values() for key in edition["fields"]}
    fields.update(REQUIRED[part["kind"]] - {key.split("/")[0] for key in fields})
    edition = editions.get(locale)
    present = edition["fields"].keys() if edition else set()
    prefix = "/components/" + part["id"] + "/editions/" + locale
    missing = [prefix + "/fields/" + key for key in sorted(fields - present)]
    source = rows[part["target"]]["sourceLocale"]
    translated = locale != source
    entry = rows.get(part["target"] + ("@" + locale if translated else ""))
    stale = bool(edition and (not entry or edition["revision"] != revision(entry)
                            or translated and edition["sourceDigest"] != editions[source]["sha256"]))
    return missing, stale


def holds(components, catalog):
    """Also protect any non-launch original or extra translation in the selection."""
    rows = owners(catalog)
    for part in components:
        for lang in part["editions"]:
            missing, stale = gaps(part, rows, lang)
            if missing or stale:
                yield f'{part["id"]} · {lang} · incomplete or stale component'
