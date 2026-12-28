"""Render one pinned, unpublished catalog for private local inspection."""

import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from authoring.common import private_path, write_new
from content.starter.compilation import compiler
from knowledge import proof
from knowledge.formats import Invalid, decode, encode
from reader import __main__ as atlas

HERE = Path(__file__).parent
COMPILER = "f8cc9e7ed5ec9cca3365800d2e0258efda56557e"
DRAFT = "fe16b77b1dabfb772eeba9b345155549d824817e47e96506d71049cc265232b2"


def selection():
    """No caller catalog, branch lookup, network, approval or publication mode."""
    manifest = compiler.MANIFEST.read_bytes()
    if (sha256(manifest).hexdigest() != "2e6ffc7963b98e88f659e1f2880d9f6ce70cf150cd74fc5bfe554c03e2cc06c2"
            or sha256(Path(compiler.__file__).read_bytes()).hexdigest()
            != "27d2f160354a54a52233fd1cd2fff841a3dc29ef7ab4f967b4085b5a48d056b9"):
        raise Invalid("check the pinned compiler and manifest")
    plan = decode(manifest)
    inputs = [compiler.read_input(pin) for pin in plan["inputs"]]
    raw, report = compiler.assemble(plan, inputs)
    if sha256(raw).hexdigest() != DRAFT or report["concepts"] != 122:
        raise Invalid("unexpected inspection revision")
    return raw, dict(report, compiler=COMPILER, distributionAuthorized=False)


def build(output):
    output = private_path(output)
    if output.exists():
        raise FileExistsError
    raw, report = selection()
    script = atlas.atlas_script() + (HERE / "topics.mjs").read_text(encoding="utf-8")
    style = atlas.source("style.css") + (HERE / "topics.css").read_text(encoding="utf-8")
    entry = atlas.shell(raw, script, style)
    # The unchanged proof builder calls the reference Reader in inspection mode.
    # Stage in a private directory. Install the entry last, never over an old copy.
    with TemporaryDirectory() as temp:
        text = Path(temp) / "text"
        proof.editions(decode(raw), text)
        if (text / "catalog.json").read_bytes() != raw:
            raise Invalid("text and reader drafts differ")
        output.mkdir(mode=0o700)
        (output / "text").mkdir(mode=0o700)
        for name in ("catalog.json", *(proof.filename(tag, "en") for tag in atlas.SUPPORTED)):
            write_new(output / "text" / name, (text / name).read_bytes())
        write_new(output / "inspection.json", encode(report, pretty=True))
        write_new(output / "index.html", entry.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--private", type=Path, required=True, metavar="NEW_DIRECTORY",
                        help="new local directory outside the checkout")
    args = parser.parse_args()
    try:
        build(args.private)
    except FileExistsError:
        parser.error("choose a new private directory")
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        parser.error("check the compiler, local Git pins and private output path outside the checkout")
    print("Private draft only · 122 concepts · en and pt-BR · unreviewed · no distribution")


if __name__ == "__main__":
    main()
