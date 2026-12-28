"""Build two private, bilingual motion studies using the fixed draft pilot."""

import argparse
from hashlib import sha256
from pathlib import Path
import subprocess

from knowledge import bundle
from knowledge.formats import Invalid, decode, encode
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "content/pilot"
PILOT_SHA256 = "b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0"
TARGETS = ("concept:keyframe/idea", "concept:interpolation/idea",
           "concept:period/idea", "concept:displacement/idea")


def passages(package):
    if package["mode"] != "draft" or sha256(bundle.export(package)).hexdigest() != PILOT_SHA256:
        raise Invalid("review the paired pilot and motion studies before changing revisions")
    reader = Reader(package, preview=True)
    editions = {}
    for lang in ("en", "pt-BR"):
        excerpts = editions[lang] = {}
        for target in TARGETS:
            page = reader.read(target, lang)
            (level,) = page["levels"]
            fields = [page["label"], level["label"], level]
            if level["target"] != target or any(f["lang"] != lang or f["fallback"] for f in fields):
                raise Invalid("expected the exact pilot passage in the requested language")
            # Linear reading of the resolved body, with each term in place.
            # No catalog, answer, source file or third-party asset is copied.
            excerpts[target] = {
                "name": page["label"]["text"],
                "heading": level["label"]["text"],
                "body": "".join(run if isinstance(run, str) else run["text"] for run in level["body"]),
            }
    return editions


def build(output):
    if output.exists():
        raise ValueError("choose a new private directory")
    data = passages(bundle.load(PILOT))
    result = subprocess.run(["node", str(HERE / "motion-preview.mjs")], input=encode(data),
                            capture_output=True, check=False)
    if result.returncode:
        raise Invalid("check Node and the paired motion drafts")
    views = decode(result.stdout)
    if set(views) != {"index.html", "pt-BR.html"}:
        raise Invalid("expected both inspection editions")
    output.mkdir(parents=True)
    for name, document in views.items():
        (output / name).write_bytes(document.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="python3 -m activities.motion", description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for private inspection")
    args = parser.parse_args()
    try:
        build(args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")
    print("Draft motion studies ·", args.output / "index.html")
