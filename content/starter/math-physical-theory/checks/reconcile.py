"""Inspect the proposed links on two exact draft inputs, without editing either one."""

import argparse
import sys
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from content.pilot.checks.coverage_proposal import propose as propose_pilot
from knowledge import bundle, inventory, revisions
from knowledge.formats import ROOT, Invalid, decode, encode

HERE = Path(__file__).resolve().parent
STARTER = HERE.parent
PILOT = ROOT / "content/pilot"
PILOT_DIGEST = "b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0"
STARTER_DIGEST = "f349a3e6511ea7f32e14f322b673dfb1c8bacbf3f0017aed76ca075b63b69db8"

# The first trial used 6 and 4. The revised link explanations change both
# assemblies even though the pilot itself is unchanged.
TRIAL_REVISION = 7
TRIAL_PT_REVISION = 5

# Select a few representative cells. Preserve M3's choices, including motion.
# The plan has no table slots for models or chance. Count only actual formats.
SELECTION = (
    ("numbers", "orientation", "concept:mpt-unit/idea"),
    ("numbers", "explanation", "question:mpt-farther/compare"),
    ("numbers", "advanced", "question:mpt-farther/deeper"),
    ("chance", "orientation", "question:mpt-next/look"),
    ("chance", "explanation", "concept:mpt-selection/idea"),
    ("chance", "advanced", "concept:mpt-probability/deeper"),
    ("plotting", "orientation", "question:mpt-bars/look"),
    ("plotting", "explanation", "question:mpt-bars/compare"),
    ("plotting", "explanation", "learning-object:mpt-cards-table/try"),
    ("heat", "orientation", "question:mpt-stop/look"),
    ("heat", "explanation", "concept:mpt-conservation/idea"),
    ("heat", "explanation", "learning-object:mpt-energy-table/try"),
    ("models", "orientation", "question:mpt-middle/look"),
    ("models", "explanation", "question:mpt-middle/compare"),
    ("models", "advanced", "concept:mpt-model/deeper"),
)


def associations():
    return decode((HERE / "bridges.json").read_bytes())


def combine(pilot, starter):
    """Return a disposable inspection candidate. v1 stays in draft mode throughout."""
    # An individual table can change without changing the assembly revision.
    # Pin both validated exports so neither side silently inherits the proposals.
    if sha256(bundle.export(pilot)).hexdigest() != PILOT_DIGEST:
        raise Invalid("Recheck the pilot anchors, readings and coverage against the new revision")
    if sha256(bundle.export(starter)).hexdigest() != STARTER_DIGEST:
        raise Invalid("Recheck the starter selection before trying a different draft")
    for name in ("access", "sourceLocale", "defaultLocale", "taxonomy", "locales"):
        if pilot[name] != starter[name]:
            raise Invalid(f"Reconcile {name} before joining catalogs")
    for part in (pilot, starter):
        if any(r["editorial"]["state"] != "draft"
               for r in (part, *part["records"], *part["translations"])):
            raise Invalid("This inspection only combines unreviewed drafts")
    old = {r["id"] for r in pilot["records"]}
    new = {r["id"] for r in starter["records"]}
    bridges = associations()
    for edge in bridges:
        if (edge["from"] not in new or edge["to"] not in old or edge["type"] != "association"
                or edge["why"].keys() != starter["locales"].keys()):
            raise Invalid(f"Unresolved cross-catalog proposal from {edge['from']}")

    trial = deepcopy(pilot)
    for name in ("records", "rights", "links"):
        trial[name].extend(deepcopy(starter[name]))
    trial["links"].extend(bridges)
    # Only the assembly and its translated link reasons get trial revisions.
    # No inherited record or translation changes. The starter rights stay pending.
    trial["editorial"] = dict(starter["editorial"], revision=TRIAL_REVISION)
    translation = next(t for t in trial["translations"] if t["target"] == "catalog")
    translated = next(t for t in starter["translations"] if t["target"] == "catalog")
    translation["editorial"] = dict(translated["editorial"], revision=TRIAL_PT_REVISION)
    translation["sourceRevision"] = trial["editorial"]["revision"]
    trial["translations"].extend(deepcopy(t) for t in starter["translations"] if t["target"] != "catalog")
    # Also checks all aliases, rights, sources, revisions and relationship directions.
    revisions.compare(pilot, trial)
    return trial


def proposed_plan(pilot, starter):
    """Keep all existing proposal cells. Never write the shared plan."""
    plan = propose_pilot(inventory.load(), pilot)
    records = {r["id"]: r for r in starter["records"]}
    translations = {(t["target"], t["locale"]): t for t in starter["translations"]}
    plan["revision"] += 1
    for cluster, depth, target in SELECTION:
        row = records[target.split("/")[0]]
        kind = row.get("representation", {}).get("kind", "text")
        for lang in plan["locales"]:
            cell = dict(cluster=cluster, target=target, depth=depth, representation=kind,
                        locale=lang, revision=row["editorial"]["revision"])
            if lang != row["sourceLocale"]:
                entry = translations[row["id"], lang]
                cell["translationRevision"] = entry["editorial"]["revision"]
            plan["evidence"].append(cell)
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--trial", action="store_true", help="write the combined v1 draft to stdout")
    output.add_argument("--proposal", action="store_true", help="write the paired trial plan to stdout")
    args = parser.parse_args()
    pilot = bundle.load(PILOT)
    starter = bundle.load(STARTER)
    trial = combine(pilot, starter)
    plan = proposed_plan(pilot, starter)
    report = inventory.report(plan, trial)
    if args.trial:
        sys.stdout.buffer.write(bundle.export(trial))
    elif args.proposal:
        sys.stdout.buffer.write(encode(plan, pretty=True))
    else:
        print("Draft inspection only. No decisions or files changed.")
        print(len(associations()), "proposed associations across", len(trial["records"]), "records")
        print(len(SELECTION) * len(plan["locales"]), "additional draft cells")
        print(report["totals"])


if __name__ == "__main__":
    main()
