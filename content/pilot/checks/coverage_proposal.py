"""Make a disposable draft evidence proposal for the shared v1 inventory."""

import sys
from copy import deepcopy

from knowledge import bundle, inventory
from knowledge.formats import ROOT, encode

PILOT = ROOT / "content" / "pilot"

# One representative passage for each additional slot, in both editions.
# Keep the differing language choices for existing example slots intact.
ADDITIONS = (
    ("seed-growth", "advanced", "question:from-seed/deeper"),
    ("time-window", "advanced", "concept:observation-window/deeper"),
    ("time-window", "advanced", "learning-object:stage-data/compare"),
    ("root-meanings", "advanced", "question:which-root/deeper"),
    ("plant-roots", "explanation", "concept:radicle/idea"),
    ("inheritance", "orientation", "concept:genetic-variation/idea"),
    ("strings-and-waves", "orientation", "concept:string-vibration/idea"),
    ("strings-and-waves", "explanation", "question:string-to-signal/split"),
    ("strings-and-waves", "advanced", "concept:harmonic-series/deeper"),
    ("timbre", "orientation", "question:two-voices/notice"),
    ("timbre", "explanation", "question:two-voices/compare"),
    ("timbre", "advanced", "question:two-voices/deeper"),
    ("signals", "explanation", "concept:magnetic-pickup/idea"),
    ("motion", "orientation", "concept:velocity/idea"),
    ("motion", "explanation", "concept:gravity/idea"),
    ("motion", "advanced", "question:orbit-or-line/deeper"),
    ("spacecraft", "orientation", "question:draw-a-flight/scene"),
    ("spacecraft", "explanation", "question:draw-a-flight/compare"),
    ("spacecraft", "advanced", "question:draw-a-flight/deeper"),
    ("observation-stories", "advanced", "project:flight-strip/transfer"),
)


def propose(plan, catalog):
    """Keep the current inventory untouched. Never renew a review or grant credit."""
    if (plan["revision"], catalog["editorial"]["revision"], catalog["mode"]) != (2, 4, "draft"):
        raise ValueError("Revisit the M3 proposal for this inventory or catalog revision")
    trial = deepcopy(plan)
    trial["revision"] += 1
    records = {row["id"]: row for row in catalog["records"]}
    translations = {(t["target"], t["locale"]): t for t in catalog["translations"]}
    # Fill three examples that previously had evidence in only one language.
    # Do not replace a passage already chosen for either language.
    def cell(slot):
        return (slot["cluster"], slot["depth"], slot["representation"])

    present = {(cell(slot), slot["locale"]) for slot in plan["evidence"]}
    for slot in plan["evidence"]:
        for locale in trial["locales"]:
            if (cell(slot), locale) not in present:
                trial["evidence"].append({**slot, "locale": locale})
                present.add((cell(slot), locale))

    for cluster, depth, target in ADDITIONS:
        for locale in trial["locales"]:
            row = records[target.split("/")[0]]
            representation = row.get("representation", {}).get("kind", "text")
            if row["id"].startswith("project:"):
                representation = "project"
            trial["evidence"].append(dict(cluster=cluster, depth=depth, target=target,
                                          representation=representation, locale=locale))
    for slot in trial["evidence"]:
        key = slot["target"].split("/")[0]
        row = records[key]
        if row["editorial"]["state"] != "draft":
            raise ValueError("Only draft evidence belongs in this proposal")
        slot["revision"] = row["editorial"]["revision"]
        slot.pop("translationRevision", None)
        if slot["locale"] != row["sourceLocale"]:
            entry = translations[key, slot["locale"]]
            if entry["editorial"]["state"] != "draft" or entry["sourceRevision"] != slot["revision"]:
                raise ValueError("Recheck the draft translation")
            slot["translationRevision"] = entry["editorial"]["revision"]
    return trial


if __name__ == "__main__":
    package = bundle.load(PILOT)
    proposed = propose(inventory.load(), package)
    inventory.report(proposed, package)
    sys.stdout.buffer.write(encode(proposed, pretty=True))
