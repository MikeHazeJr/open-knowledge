"""Compatibility command for the reader's built-in Studio example."""

import argparse
from pathlib import Path

from reader.__main__ import build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", metavar="NEW_DIRECTORY", type=Path, required=True)
    args = parser.parse_args()
    try:
        build(args.example, studio=True)
    except (OSError, ValueError):
        parser.error("build Studio first and use a fresh output directory")


if __name__ == "__main__":
    main()
