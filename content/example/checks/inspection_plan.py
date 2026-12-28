"""Print a disposable comparison plan for the bilingual example only."""

import sys

from knowledge import bundle, inventory
from knowledge.formats import Invalid, encode

# These are the only three existing evidence entries whose revisions changed.
# Never advance a reference just because a new translation exists.
UPDATES = {
    ("question:first-leaves/compare", "pt-BR"): {"translationRevision": 2},
    ("concept:plant-root/functions", "en"): {"revision": 2},
    ("concept:plant-root/functions", "pt-BR"): {"revision": 2, "translationRevision": 2},
}


def inspection_plan():
    plan = inventory.load()
    draft = bundle.load(bundle.EXAMPLE / "bilingual")
    if plan["revision"] != 3 or draft["mode"] != "draft":
        raise Invalid("recheck the example against this inventory revision")
    original = inventory.report(plan, bundle.load())
    plan["revision"] += 1
    remaining = dict(UPDATES)
    for row in plan["evidence"]:
        update = remaining.pop((row["target"], row["locale"]), {})
        row.update(update)
    trial = inventory.report(plan, draft)
    if remaining or trial["totals"] != original["totals"]:
        raise Invalid("the comparison must preserve the original coverage totals")
    return plan


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(inspection_plan(), pretty=True))
