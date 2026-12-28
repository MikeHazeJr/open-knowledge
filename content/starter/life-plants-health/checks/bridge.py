"""Check proposed v1 links against the real pilot. Never writes either catalog."""

import argparse
from copy import deepcopy
from pathlib import Path

from knowledge import bundle, revisions
from knowledge.formats import Invalid, ROOT, decode
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parent
STARTER = HERE.parent
PILOT = ROOT / "content" / "pilot"
PROPOSALS = HERE / "pilot-links.json"


def propose(pilot, starter, links):
    """Build a temporary draft for revisions.compare, without resealing existing reviews."""
    for package in (pilot, starter):
        if package["mode"] != "draft" or package["editorial"]["state"] != "draft":
            raise Invalid("only draft inputs for this proposal")
    for field in ("format", "sourceLocale", "locales", "defaultLocale", "access"):
        if pilot[field] != starter[field]:
            raise Invalid("cannot reconcile " + field)
    for field in ("domains", "lenses"):
        if any(row not in pilot["taxonomy"][field] for row in starter["taxonomy"][field]):
            raise Invalid("unmatched taxonomy entry in " + field)
    if pilot["taxonomy"]["relations"] != starter["taxonomy"]["relations"]:
        raise Invalid("unmatched relation types")
    local = {r["id"] for r in starter["records"]}
    existing = {r["id"] for r in pilot["records"]}
    for edge in links:
        if edge["from"] not in local or edge["to"] not in existing or edge["type"] != "association":
            raise Invalid("expected an optional connection to an existing pilot record")
    candidate = deepcopy(pilot)
    for field in ("records", "links", "rights"):
        candidate[field].extend(deepcopy(starter[field]))
    candidate["links"].extend(deepcopy(links))
    candidate["translations"].extend(deepcopy(t) for t in starter["translations"] if t["target"] != "catalog")

    # The combined selection and its localized link reasons would be new material.
    # Keep medical risk and pending rights. No approval or publication is proposed.
    candidate["editorial"] = deepcopy(starter["editorial"])
    candidate["editorial"]["revision"] = pilot["editorial"]["revision"] + 1
    translated = next(t for t in candidate["translations"] if t["target"] == "catalog")
    if translated["editorial"]["state"] != "draft":
        raise Invalid("expected a draft catalog translation")
    translated["sourceRevision"] = candidate["editorial"]["revision"]
    translated["editorial"]["revision"] += 1
    translated["editorial"]["rights"] = starter["editorial"]["rights"]
    translated["editorial"]["risk"] = "medical"
    translated["method"] = "machine"
    impact = revisions.compare(pilot, candidate)
    return candidate, impact


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--locale", choices=("en", "pt-BR"), default="en")
    lang = args.parse_args().locale
    links = decode(PROPOSALS.read_bytes())
    candidate, _ = propose(bundle.load(PILOT), bundle.load(STARTER), links)
    reader = Reader(candidate, preview=True)
    print("Proposta em rascunho, só em memória" if lang == "pt-BR" else "Draft proposal in memory only")
    for edge in links:
        page = reader.read(edge["from"], lang)
        destination = reader.read(edge["to"], lang)
        why = next(e["why"] for e in page["links"] if e["to"] == edge["to"])
        print(f'\n#{page["id"]} → #{destination["id"]}')
        print(page["label"]["text"], "·", destination["label"]["text"])
        print(why["text"])


if __name__ == "__main__":
    main()
