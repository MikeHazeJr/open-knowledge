"""Build one private, offline inspection of the fixed five proposals."""

import argparse
import base64
from hashlib import sha256
from pathlib import Path

from authoring.common import Refusal, fingerprint, read_json, require, write_new
from authoring.culture.fallback import static_shelf
from knowledge import bundle
from knowledge.formats import Invalid, ROOT, encode
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parent
SLATE = "616347b32474e2013391073fc5a3d12c06e90dd2bb056c25c372df12104b3f46"
NOTES = "e22e4f618d067fd61e73e59db0c417fe6fdc0519401cdf078c0b0c9da8e72286"
LOCALES = ("en", "pt-BR")


def passage(reader, target, locale):
    """Include the linked draft paragraph and its term, never the complete catalog."""
    page = reader.read(target, locale)
    level, = page["levels"]
    require(page["target"] == target and page["mode"] == "draft" and
            all(not x["fallback"] and x["lang"] == locale and x["review"] == "draft"
                for x in (page["label"], level, level["label"])), "Inspect the passage again.")
    text = []
    for run in level["body"]:
        if isinstance(run, str):
            text.append(run)
        else:
            require(run["returnTo"] == target, "Check the selected term.")
            text.append({"term": run["text"]})
    return {"name": page["label"]["text"], "title": level["label"]["text"], "text": text,
            "sourceRevision": level["sourceRevision"], "revision": level["revision"]}


def prepare(plan, notes, pilot):
    # Changing even an address, new file, title or review flag requires deliberate
    # reconciliation. No file chooser, alternate feed or publication mode.
    require(fingerprint(plan) == SLATE and fingerprint(notes) == NOTES,
            "Only the pinned cultural plan and display notes can be inspected.")
    require(plan["status"] == "planned" and plan["use"] == "link-only" and
            plan["distribution"] == "blocked" and not plan["files"] and not plan["translations"]
            and notes["exhibits"] == "metadata-only", "Keep all distribution on hold.")
    require(fingerprint(pilot) == plan["pilotDigest"], "Reconcile the pilot before inspection.")
    reader = Reader(pilot, preview=True)
    records = {row["work"]: row for row in plan["items"]}
    require(records.keys() == notes["works"].keys(), "Reconcile the selected works.")
    works = []
    for key, note in notes["works"].items():
        row = records[key]
        require(row["edition"]["id"] == note["edition"], "Recheck the selected edition.")
        target = row["connection"]["target"]
        topics = {lang: passage(reader, target, lang) for lang in LOCALES}
        works.append({**row, "note": note, "topics": topics})
    return {"observed": plan["observed"], "works": works}


def _digest(content):
    return base64.b64encode(sha256(content.encode("utf-8")).digest()).decode("ascii")


def document():
    data = prepare(read_json(HERE / "slate.json"), read_json(HERE / "notes.json"),
                   bundle.load(ROOT / "content" / "pilot"))
    labels = read_json(HERE / "labels.json")
    require(set(labels) == set(LOCALES) and labels["en"].keys() == labels["pt-BR"].keys(),
            "Check both sets of interface labels.")
    literal = encode([data, labels]).decode("utf-8").replace("<", "\\u003c")
    style = (HERE / "shelf.css").read_text(encoding="utf-8")
    script = (HERE / "shelf.js").read_text(encoding="utf-8") + "\ninspectShelf(..." + literal + ");"
    symbols = (HERE / "motifs.svg").read_text(encoding="utf-8")
    policy = (f"default-src 'none'; style-src 'sha256-{_digest(style)}'; "
              f"script-src 'sha256-{_digest(script)}'; base-uri 'none'; form-action 'none'")
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<meta http-equiv="x-dns-prefetch-control" content="off">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Private draft · Cultural library · Open Knowledge</title>
<style>{style}</style></head>
<body>{symbols}
<div id="desk">{static_shelf(data, labels)}</div>
<script>{script}</script></body></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New private .html path outside the repository")
    output = parser.parse_args().output
    try:
        require(output.suffix == ".html", "Choose a new private .html file.")
        write_new(output, document().encode("utf-8"))
    except (Refusal, Invalid, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
