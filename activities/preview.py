"""Build a local inspection copy from the original, unapproved M1 example."""

import argparse
import json
import subprocess
from pathlib import Path

from knowledge import bundle, proof
from knowledge.formats import encode
from knowledge.reader import Reader

ROOT = Path(__file__).resolve().parent
LANGUAGES = ("en", "pt-BR", "ar")
TARGETS = {
    "notes": "learning-object:two-notes/reason",
    "table": "learning-object:two-checks/predict",
    "stages": "learning-object:seedling-stages/compare",
    "skill": "skill:bound-an-event",
    "project": "project:leaf-story",
}


def build(output):
    if output.exists():
        raise ValueError("use a new output directory")
    # Only the public example fixture is eligible for this internal tool.
    package = bundle.load()
    if package["mode"] != "example":
        raise ValueError("expected the development example")
    reader = Reader(package, preview=True)
    pages = {
        lang: {
            "catalogFile": "catalog/" + proof.filename(lang, reader.default),
            "example": {key: reader.read(target, lang) for key, target in TARGETS.items()},
            "sources": [reader.read("source:" + key, lang) for key in ("wisconsin", "nist")],
        }
        for lang in LANGUAGES
    }
    result = subprocess.run(
        ["node", str(ROOT / "preview.mjs")], input=encode(pages),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if result.returncode:
        raise ValueError("could not render the inspection editions. Check Node and example revisions")
    views = json.loads(result.stdout)
    expected = {"index.html", "pt-BR.html", "ar.html", *(f"data-{lang}.html" for lang in LANGUAGES)}
    if set(views) != expected:
        raise ValueError("unexpected inspection edition")
    output.mkdir()
    proof.editions(package, output / "catalog")
    for name, html in views.items():
        (output / name).write_bytes(html.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(prog="python3 -m activities.preview", description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for local, unreviewed examples")
    args = parser.parse_args()
    try:
        build(args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")
    print("Local inspection copy ·", args.output / "index.html")


if __name__ == "__main__":
    main()
