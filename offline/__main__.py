"""Local CLI for portable editions. Do not expose preview flags through guest routes."""

import argparse
import sys
from pathlib import Path

from knowledge import bundle
from knowledge.formats import Invalid, encode
from knowledge.reader import Reader
from locales import dictionaries
from .guide import Guide
from .package import build


def main():
    parser = argparse.ArgumentParser(prog="python3 -m offline")
    commands = parser.add_subparsers(dest="command", required=True)
    for command, help_text in (
        ("plan", "inspect sizes, coverage gaps and rights before saving"),
        ("inspect", "write a standalone coverage report in a declared edition language"),
        ("pack", "create a new local ZIP from a validated catalog"),
        ("verify", "check an archive against a trusted catalog and this build"),
        ("verify-copy", "check the generated files in a restored or moved directory"),
        ("restore", "verify and write the complete edition to a new directory"),
    ):
        sub = commands.add_parser(command, help=help_text)
        if command == "inspect":
            sub.add_argument("output", type=Path)
            sub.add_argument("--locale", help="report language, default from the catalog")
        elif command == "verify-copy":
            sub.add_argument("directory", type=Path)
        elif command != "plan":
            sub.add_argument("archive", type=Path)
        if command == "restore":
            sub.add_argument("destination", type=Path)
        sub.add_argument("--catalog", type=Path, default=bundle.EXAMPLE)
        sub.add_argument("--previous", type=Path, help="check compatibility with a trusted prior catalog")
        sub.add_argument("--preview", action="store_true", help="local, unpublished editorial inspection only")
    args = parser.parse_args()
    try:
        catalog = bundle.load(args.catalog)
        edition = build(catalog, preview=args.preview,
                        previous=bundle.load(args.previous) if args.previous else None)
        if args.command == "plan":
            sys.stdout.buffer.write(encode(edition.plan(), pretty=True))
            return
        if args.command == "inspect":
            lang = args.locale or catalog["defaultLocale"]
            if lang not in catalog["locales"]:
                raise Invalid("select a declared edition language")
            reader = Reader(catalog, preview=args.preview)
            guide = Guide(catalog, reader, edition.report, lang, dictionaries())
            output = guide.inspect(edition.plan())
            with args.output.open("x", encoding="utf-8") as handle:
                handle.write(output)
            return
        if args.command == "pack":
            edition.save(args.archive)
        elif args.command == "verify":
            edition.verify(args.archive)
        elif args.command == "verify-copy":
            edition.verify_copy(args.directory)
        else:
            edition.restore(args.archive, args.destination)
        print(f'OK · {edition.report["mode"]} · {len(edition.files)} files · '
              f'{edition.local_links} local links · local use only')
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
