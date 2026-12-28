"""Write the inspection report or the exact unpublished v1 draft to stdout."""

import argparse
import sys

from knowledge.formats import decode, encode

from .compiler import MANIFEST, assemble, read_input


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", action="store_true", help="emit the local inspection catalog")
    args = parser.parse_args()
    try:
        manifest = decode(MANIFEST.read_bytes())
        inputs = [read_input(pin) for pin in manifest["inputs"]]
        draft, report = assemble(manifest, inputs)
        sys.stdout.buffer.write(draft if args.draft else encode(report, pretty=True))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
