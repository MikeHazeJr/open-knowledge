"""Inspect proposed links in memory. This command never writes a merged catalog or plan."""

from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys

from authoring.editing import draft_only
from authoring.native import report as language_report
from knowledge import bundle, inventory
from knowledge.catalog import validate
from knowledge.formats import ROOT, Invalid, decode, encode
from knowledge.reader import Reader

LANE = Path(__file__).resolve().parents[1]
PILOT = ROOT / "content" / "pilot"
LANGS = ("en", "pt-BR")


def mapping():
    return decode((LANE / "reconciliation.json").read_bytes())


def index(catalog):
    return {row["id"]: row for row in catalog["records"]}


def require(condition, why):
    if not condition:
        raise Invalid(why)


def proposed_plan(local, proposal):
    """Inspect only these draft slots on a disposable copy of the current plan.

    The base plan references the M1 example. Its evidence cannot be transferred
    to a different standalone catalog. This calculation supplies no replacement.
    """
    plan = inventory.load()
    require(plan["revision"] == proposal["inventoryRevision"], "recheck the planning baseline")
    topics = {r["proposal"]: r["id"] for r in plan["clusters"] if "proposal" in r}
    entries = index(local)
    translations = {(t["target"], t["locale"]): t for t in local["translations"]}
    plan["evidence"] = []
    for item in proposal["topics"]:
        require(topics.get(item["proposal"]) == item["cluster"], "unrecognized planning topic")
        record = entries[item["target"].split("/")[0]]
        for lang in LANGS:
            slot = {k: item[k] for k in ("cluster", "depth", "representation", "target", "revision")}
            slot["locale"] = lang
            if lang != record["sourceLocale"]:
                edition = translations.get((record["id"], lang))
                require(edition is not None and edition["sourceRevision"] == item["revision"],
                        f"{item['target']}: missing or stale translation for {lang}")
                slot["translationRevision"] = edition["editorial"]["revision"]
            plan["evidence"].append(slot)
    for later in proposal["deferred"]:
        require(later["from"] in entries and topics.get(later["proposal"]) == later["cluster"],
                "unrecognized proposed connection")
        require(set(later) == {"from", "cluster", "proposal", "question"},
                "an unassigned idea cannot supply a graph destination")
    return plan


def current_translation(catalog, target, locale, revision):
    editions = [t for t in catalog["translations"] if t["target"] == target and t["locale"] == locale]
    require(len(editions) == 1 and editions[0]["sourceRevision"] == revision,
            f"{target}: missing or stale translation for {locale}")
    require(editions[0]["method"] == "machine", f"{target}: recheck translation provenance")
    return editions[0]


def attach_headline_claims(draft, proposal):
    """Apply the proposed pair of revisions once, in an assembled draft only."""
    require(draft["mode"] == "draft", "use only a draft")
    draft_only(draft)
    use = proposal["claimUse"]
    target, via, claims = use["record"], use["via"], use["claims"]
    rows = index(draft)
    require(target in rows and via in rows and any(
        b["edge"]["from"] == target and b["edge"]["to"] == via and b["edge"] in draft["links"]
        and b["pilotRevision"] == rows[via]["editorial"]["revision"] for b in proposal["pilotLinks"]
    ), "recheck the claim source")
    original = rows[target]
    selected = set(claims)
    require(len(claims) == len(selected) == 3 and selected <= set(rows[via]["claims"])
            and selected <= rows.keys() and selected.isdisjoint(original["claims"]),
            "recheck the three pilot claims")
    previous = original["editorial"]["revision"]
    edition = current_translation(draft, target, use["translationLocale"], previous)
    require(use["revision"] == previous + 1 and
            use["translationRevision"] == edition["editorial"]["revision"] + 1,
            "recheck the headline and translation revisions")
    original["claims"].extend(claims)
    original["editorial"]["revision"] = use["revision"]
    edition["sourceRevision"] = use["revision"]
    edition["editorial"]["revision"] = use["translationRevision"]


def trial(local, pilot, proposal):
    """Exercise both draft inputs in memory with no publication or approval."""
    require(local["mode"] == pilot["mode"] == "draft", "use only the two drafts")
    draft_only(pilot)
    require(pilot["editorial"]["revision"] == proposal["pilotRevision"], "recheck the pilot")
    for key in ("format", "access", "locales", "defaultLocale", "sourceLocale", "taxonomy"):
        require(local[key] == pilot[key], "reconcile the shared " + key)
    result = deepcopy(local)
    ours, theirs = index(result), index(pilot)
    require(not (ours.keys() & theirs.keys()), "an identity is already present")
    for bridge in proposal["pilotLinks"]:
        edge = bridge["edge"]
        require(edge["from"] in ours and edge["to"] in theirs, "bridge owner mismatch")
        for side, rows in (("from", ours), ("to", theirs)):
            name, depth = bridge[side + "Passage"].split("/")
            require(name == edge[side] and depth in {d["id"] for d in rows[name]["levels"]},
                    "recheck bridge passage")
        require(theirs[edge["to"]]["editorial"]["revision"] == bridge["pilotRevision"],
                "recheck bridge revision")
    for key in ("records", "links", "rights"):
        result[key].extend(deepcopy(pilot[key]))
    # A joint selection changes both the catalog and its localized link reasons.
    # Advance each independently beyond both inputs, only in this inspection copy.
    original = result["editorial"]
    edition = current_translation(result, "catalog", "pt-BR", original["revision"])
    other = current_translation(pilot, "catalog", "pt-BR", pilot["editorial"]["revision"])
    original["revision"] = max(original["revision"], pilot["editorial"]["revision"]) + 1
    edition["sourceRevision"] = original["revision"]
    edition["editorial"]["revision"] = max(edition["editorial"]["revision"], other["editorial"]["revision"]) + 1
    result["translations"].extend(deepcopy(t) for t in pilot["translations"] if t["target"] != "catalog")
    result["links"].extend(deepcopy(b["edge"]) for b in proposal["pilotLinks"])
    attach_headline_claims(result, proposal)
    validate(result)
    return result


def check_table(catalog, lang):
    """Derive the headline verdict from M3's only copy of the observations."""
    reader = Reader(catalog, preview=True)
    page = reader.read("learning-object:stage-data/compare", lang)
    table = page["details"]["representation"]
    require(table["kind"] == "table" and table["origin"] == "fictional" and
            len(table["rows"]) == 2, "recheck pair")
    headings = {
        "en": ("Plant code", "Day 9 dry mass (mg)", "Last absence (day)", "First presence (day)"),
        "pt-BR": ("Código da planta", "Massa seca no dia 9 (mg)", "Última ausência (dia)",
                  "Primeira presença (dia)"),
    }
    require(tuple(c["text"] for c in table["columns"]) == headings[lang] and
            all(c["lang"] == lang and not c["fallback"] for c in table["columns"]),
            "recheck the observed outcomes, date, units and column order")
    rows = sorted((list(map(int, row)) for row in table["rows"]), key=lambda row: row[1])
    lighter, heavier = rows
    require(lighter[0] != heavier[0] and lighter[1] < heavier[1], "different masses required")
    require(lighter[2] < lighter[3] < heavier[2] < heavier[3], "recheck the leaf windows")
    return {"earlierCode": lighter[0], "heavierCode": heavier[0]}


def main():
    local, spec = bundle.load(LANE), mapping()
    plan = proposed_plan(local, spec)
    slots = inventory.report(plan, local)["totals"]
    combined = trial(local, bundle.load(PILOT), spec)
    native = language_report(local)
    result = {
        "mode": local["mode"],
        "records": Counter(r["id"].split(":")[0] for r in local["records"]),
        "links": Counter(e["type"] for e in local["links"]),
        "depths": sum(len(r.get("levels", [])) for r in local["records"]),
        "languageChecks": native["totals"],
        "proposalSlots": slots["draft"],
        "trial": {
            "records": len(combined["records"]), "pilotLinks": len(spec["pilotLinks"]),
            "fictionalPair": {lang: check_table(combined, lang) for lang in LANGS},
        },
        "deferred": len(spec["deferred"]),
    }
    sys.stdout.buffer.write(encode(result, pretty=True))


if __name__ == "__main__":
    main()
