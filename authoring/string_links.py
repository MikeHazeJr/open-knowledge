"""Inspect two optional string references in a disposable M7 journal, offline."""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from knowledge.formats import ROOT, encode

from . import editing, library
from .common import fingerprint, read_json, require, shape, today
from .journal import Journal

PILOT = ROOT / "content" / "pilot"
PILOT_DIGEST = "b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0"
LEADS = Path(__file__).with_name("examples") / "string-links.json"
POSITION = "concept:standing-wave/deeper/rates"
NOTES = "string-reference-notes"


def prepare(path):
    """Start with the pinned draft and apply one ordinary edit. No evidence edges."""
    pilot = editing.load(PILOT)
    require(fingerprint(pilot) == PILOT_DIGEST, "Recheck the pilot, source identities and return anchor.")
    journal = Journal.create(path, pilot)
    edit = journal.checkout()
    edit["reason"] = "Inspect two optional links for the string example without adding claim evidence."
    draft = edit["catalog"]
    draft["rights"].append({
        "id": NOTES, "use": "original", "license": "pending",
        "credit": "Open Knowledge draft reference notes",
        "basis": "AI-assisted selection, original link descriptions and translations await review and permission.",
    })
    author = "Open Knowledge machine-assisted reference draft"
    draft["editorial"].update(author=author, rights=NOTES, revision=6)
    ledger = editing.owners(draft)["catalog@pt-BR"]
    ledger.update(sourceRevision=6)
    ledger["editorial"].update(author=author, rights=NOTES, revision=4)

    for lead in read_json(LEADS):
        shape(lead, ["source", "resource", "translatedTitle", "summary"])
        tag = lead["source"]
        resource = library.check_resource(lead["resource"], today())
        language = resource["locale"]
        require(tag.startswith("source:") and tag not in editing.owners(draft)
                and language in {"en", "pt-BR"} and resource["rights"]["license"] == "unknown"
                and resource["metadata"]["license"] == "citation-only", "Recheck the link-only leads.")
        other = "en" if language == "pt-BR" else "pt-BR"
        locator = "cite-" + tag.removeprefix("source:")
        editorial = dict(author=author, revision=1, rights=NOTES, risk="standard", state="draft")
        draft["rights"].append({
            "id": locator, "use": "reference", "license": "citation-only",
            "credit": resource["credit"], "basis": resource["rights"]["exceptions"],
        })
        draft["records"].append({
            "id": tag, "sourceLocale": language, "editorial": editorial,
            "label": {language: resource["title"], other: lead["translatedTitle"]},
            "summary": lead["summary"], "publisher": resource["publisher"], "url": resource["url"],
            "checked": resource["rights"]["checked"], "locatorRights": locator,
        })
        draft["translations"].append({
            "target": tag, "sourceLocale": language, "sourceRevision": 1, "locale": other,
            "method": "machine", "editorial": dict(editorial),
        })
        edit["references"].append(dict(source=tag, revision=1, resource=resource, use="link-only"))

    added = {b["source"] for b in edit["references"]}
    require(len(added) == 2 and not any(added.intersection(d["records"]) for d in editing.duplicates(draft)),
            "Check for an existing source or edition before assigning an ID.")
    journal.append("edit", "local", edit)
    return journal


def receipt(journal):
    current = journal.current
    rows = library.shelf(current.catalog, current.bindings)
    original = journal.versions[1]["catalog"]
    require(current.state == "draft" and not current.decisions and current.authorization is None
            and current.catalog["links"] == original["links"]
            and [r for r in rows if not r["resource"]] == library.shelf(original),
            "Recheck the draft and original evidence.")
    retained = next(r for r in rows if r["source"] == "source:strings")
    optional = [dict(row, policy=library.permissions(row["resource"]))
                for row in rows if row["resource"]]
    return {
        "mode": current.state, "inspectFrom": POSITION, "pilotSha256": fingerprint(original),
        "draftSha256": fingerprint(current.catalog), "optional": optional,
        "existingEvidence": {
            "source": retained["source"], "revision": retained["revision"],
            "claims": {e["claim"]: e["stance"] for e in retained["evidence"]},
        },
        "sourcesAwaitingItemEvidence": len(current.unbound), "holds": current.holds,
        "languageStatus": current.coverage()["totals"],
        "distributionAuthorized": current.authorization is not None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        with TemporaryDirectory() as directory:
            report = receipt(prepare(Path(directory) / "work"))
        sys.stdout.buffer.write(encode(report, pretty=True))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Cannot inspect the draft. {error}\n")


if __name__ == "__main__":
    main()
