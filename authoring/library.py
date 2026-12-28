"""One-item discovery and rights review. No book, image or remote fetch."""

import json
import re
from pathlib import Path

from knowledge.editorial import TERMS
from knowledge.formats import validator

from .common import day, https, read_json, require, shape, visible
from .native import MEDIA, SUPPORTED, media_fields

EXAMPLES = Path(__file__).with_name("examples") / "intake.json"
DISCOVERY = "https://open.umn.edu/opentextbooks/discovery"
TERMS_BY_ID = {
    **TERMS,
    **{f"CC-{code.upper()}-4.0": f"https://creativecommons.org/licenses/{code}/4.0/"
       for code in ("by-sa", "by-nc", "by-nc-sa", "by-nd", "by-nc-nd")},
}
USES = ("link-only", "reuse", "redistribute", "remix")


def read_otl(path):
    """OTL includes non-integer review statistics. Drop them before v1 processing."""
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "Choose a single local OTL record.")

    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "Ambiguous bibliographic record.")
        return result

    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                      parse_float=lambda _: None, parse_constant=lambda _: None)
    return discover(data)


def discover(response):
    """Allowlist bibliographic facts from one OTL JSON response. Ignore reviews and files."""
    shape(response, ["data"])
    row = response["data"]
    require(isinstance(row, dict) and type(row.get("id")) is int and row["id"] > 0,
            "Choose a single Open Textbook Library record.")
    url = visible(row.get("url"))
    require(re.fullmatch(r"https://open\.umn\.edu/opentextbooks/textbooks/[a-z0-9-]+", url),
            "Use the canonical Open Textbook Library record.")
    metadata = {"source": url, "license": "CC0-1.0", "evidence": DISCOVERY}
    facts = {"record": row["id"], "title": visible(row.get("title")), "metadata": metadata}
    for key in ("edition_statement", "language", "isbn13"):
        if row.get(key):
            facts[key] = visible(row[key])
    if row.get("copyright_year"):
        year = row["copyright_year"]
        require(type(year) is int and 1 <= year <= 9999, "Invalid bibliographic year.")
        facts["year"] = year
    # No publisher license assertion, URL for downloading a work or automated citation.
    return {"facts": facts, "itemRights": "unverified", "use": "link-only"}


def check_resource(item, when):
    """Validate a bibliographic lead. The declared terms are still subject to human review."""
    shape(item, ["kind", "title", "edition", "identifier", "publisher",
                 "locale", "url", "credit", "metadata", "rights"])
    for field in ("title", "edition", "identifier", "publisher", "credit", "locale"):
        visible(item[field])
    require(item["kind"] in MEDIA | {"book", "chapter", "article", "page", "dataset"},
            "Choose a supported resource type.")
    locale = validator("catalog").schema["$defs"]["locale"]
    require(len(item["locale"]) <= locale["maxLength"] and re.fullmatch(locale["pattern"], item["locale"]),
            "Use a v1 language tag.")
    https(item["url"])
    meta = item["metadata"]
    shape(meta, ["source", "license", "evidence"])
    https(meta["source"])
    https(meta["evidence"])
    require(meta["license"] in {"CC0-1.0", "citation-only"}, "Unsupported metadata basis.")
    if meta["license"] == "CC0-1.0":
        require(meta["evidence"] == DISCOVERY and re.fullmatch(
            r"https://open\.umn\.edu/opentextbooks/textbooks/[a-z0-9-]+", meta["source"]),
            "This importer recognizes CC0 metadata only from OTL discovery.")
    work = item["rights"]
    shape(work, ["license", "evidence", "locator", "exceptions", "checked"], ["terms"])
    https(work["evidence"])
    visible(work["locator"])
    visible(work["exceptions"])
    require(day(work["checked"]) <= day(when), "Resource check is in the future.")
    license_id = work["license"]
    if license_id in TERMS_BY_ID:
        require(work.get("terms") == TERMS_BY_ID[license_id], "Mismatched item license terms.")
        require(work["evidence"] not in (DISCOVERY, work["terms"])
                and https(work["evidence"]).hostname != "open.umn.edu",
                "Supply item-specific rights evidence, separate from the metadata license.")
    else:
        require(license_id in {"unknown", "restricted"} and "terms" not in work,
                "Hold unfamiliar terms as unknown or restricted.")
    return item


def examples(when):
    """Unassigned intake examples only. These do not define any source IDs."""
    items = read_json(EXAMPLES)
    require(isinstance(items, list) and items, "Expected a nonempty list of leads.")
    return [check_resource(item, when) for item in items]


def shelf(catalog, bindings=()):
    """A view over the selected v1 source records, never a second source registry."""
    ledger = {binding["source"]: binding for binding in bindings}
    by_claim = {r["id"]: r["editorial"]["revision"] for r in catalog["records"]}
    return [{
        "source": row["id"], "revision": row["editorial"]["revision"],
        "title": row["label"], "sourceLocale": row["sourceLocale"], "url": row["url"],
        "publisher": row["publisher"], "checked": row["checked"], "locatorRights": row["locatorRights"],
        "evidence": [{"claim": e["from"], "revision": by_claim[e["from"]],
                      "locator": e["locator"], "stance": e["stance"], "why": e["why"]}
                     for e in catalog["links"] if e["type"] == "evidence" and e["to"] == row["id"]],
        "use": ledger.get(row["id"], {}).get("use", "link-only"),
        "resource": ledger.get(row["id"], {}).get("resource"),
    } for row in catalog["records"] if row["id"].startswith("source:")]


def terms_summary(item):
    """Conditions to verify against the exact work. Never a grant or review decision."""
    license_id = item["rights"]["license"]
    if license_id not in TERMS_BY_ID:
        return {"reuse": "unverified", "redistribute": "unverified", "remix": "unverified"}
    limits = []
    if license_id != "CC0-1.0":
        limits.append("credit, terms and change notices")
    if "-NC-" in license_id:
        limits.append("noncommercial only")
    common = ", ".join(limits) or "CC0 dedication"
    remix = common
    if "-SA-" in license_id:
        remix += ", ShareAlike"
    if "-ND-" in license_id:
        remix = "do not share modified material"
    return {"reuse": common, "redistribute": common, "remix": remix}


def permissions(item):
    """Conservative v1 policy. 'eligible' still needs human decisions."""
    license_id = item["rights"]["license"]
    status = dict.fromkeys(USES, "hold")
    status["link-only"] = "citation review"
    if license_id in TERMS:
        status["reuse"] = "private review"
        status["redistribute"] = "separate asset contract required"
        if item["kind"] not in MEDIA:
            status["remix"] = "eligible for v1 adaptation review"
        else:
            status["remix"] = "separate asset contract required"
    return status


def exercise(item):
    return {"resource": item, "licenseConditions": terms_summary(item),
            "v1Policy": permissions(item), "approved": False}


def _asset(asset, item, languages):
    fields = media_fields(item["kind"])
    shape(asset, ["sha256", *fields])
    require(isinstance(asset["sha256"], str) and re.fullmatch("[0-9a-f]{64}", asset["sha256"]),
            "Pin the exact asset version.")
    for field in fields:
        values = asset[field]
        require(isinstance(values, dict) and set(SUPPORTED) <= values.keys() <= languages,
                "Supply native alternatives in both supported languages.")
        for value in values.values():
            visible(value)


def check_bindings(catalog, bindings, when):
    """Bind the local ledger to real v1 source records. Return unresolved holds."""
    from .editing import owners

    require(isinstance(bindings, list), "Expected a list of references.")
    entries = owners(catalog)
    rights = {r["id"]: r for r in catalog["rights"]}
    ids, sources, uses, holds = set(), set(), set(), []
    for binding in bindings:
        shape(binding, ["source", "revision", "resource", "use"], ["right", "scope", "asset"])
        item = check_resource(binding["resource"], when)
        source = entries.get(binding["source"])
        require(source and source.get("id", "").startswith("source:")
                and type(binding["revision"]) is int
                and source["editorial"]["revision"] == binding["revision"]
                and source["url"] == item["url"] and source["publisher"] == item["publisher"]
                and source["label"][source["sourceLocale"]] == item["title"],
                "Recheck the exact source, title, publisher, URL and revision.")
        key, use = source["id"], binding["use"]
        require(item["identifier"] not in ids and key not in sources, "Duplicate resource or source binding.")
        ids.add(item["identifier"])
        sources.add(key)
        require(use in USES, "Choose link-only, reuse, redistribute or remix.")
        if use == "link-only":
            require(not binding.keys() & {"right", "scope", "asset"},
                    "A citation cannot carry a copied component.")
            continue
        visible(binding.get("scope"))
        if permissions(item)[use] == "hold":
            holds.append(f"{key} · incompatible or unverified item rights")
        if item["kind"] in MEDIA:
            _asset(binding.get("asset"), item, catalog["locales"].keys())
        else:
            require("asset" not in binding, "Unexpected media descriptor.")
        if use != "remix" or item["kind"] in MEDIA:
            require("right" not in binding, "Only a text adaptation can bind v1 adaptation rights.")
            holds.append(f"{key} · keep private, v1 cannot distribute this use")
            continue
        right = rights.get(binding.get("right"))
        require(right and right["use"] == "adaptation" and right["id"] not in uses,
                "Each text adaptation needs an individual adaptation ledger entry.")
        uses.add(right["id"])
        require(right["original"] == item["url"] and right["credit"] == item["credit"]
                and right["changes"] == binding["scope"]
                and any(row["editorial"]["rights"] == right["id"] for row in entries.values()),
                "Match the original, attribution, changes and consuming v1 entry.")
        if right["license"] != item["rights"]["license"] or right["license"] not in TERMS:
            holds.append(f"{key} · adaptation does not preserve the exact supported terms")
    for right in catalog["rights"]:
        if right["use"] == "adaptation" and right["id"] not in uses:
            holds.append(f'{right["id"]} · missing item-specific adaptation review')
    return holds
