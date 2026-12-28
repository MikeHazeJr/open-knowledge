"""Developer entry point. Write to stdout or a new directory."""

import argparse
import sys
from pathlib import Path

from . import bundle, inventory, revisions
from .formats import encode
from .proof import editions, render
from .reader import Reader


def main():
    parser = argparse.ArgumentParser(prog="python3 -m knowledge")
    commands = parser.add_subparsers(required=True, dest="command")
    for name, description in (
        ("check", "validate an editable catalog or JSON bundle"),
        ("export", "emit a deterministic JSON bundle"),
        ("proof", "emit a script-free HTML inspection copy"),
    ):
        cmd = commands.add_parser(name, help=description)
        cmd.add_argument("catalog", nargs="?", type=Path, default=bundle.EXAMPLE)
        if name == "proof":
            cmd.add_argument("--locale", help="one declared edition language")
    static = commands.add_parser("editions", help="build linked static language editions in a new directory")
    static.add_argument("output", type=Path)
    static.add_argument("--catalog", type=Path, default=bundle.EXAMPLE)
    compare = commands.add_parser("compare", help="check a candidate against the previous valid catalog")
    compare.add_argument("previous", type=Path)
    compare.add_argument("catalog", type=Path)
    coverage = commands.add_parser("coverage", help="check the curriculum plan against an exact catalog")
    coverage.add_argument("plan", nargs="?", type=Path, default=inventory.PLAN)
    coverage.add_argument("--catalog", type=Path, default=bundle.EXAMPLE)
    coverage.add_argument("--json", action="store_true", help="emit all locales with evidence")
    coverage.add_argument("--locale", default="en", help="text summary language (en or pt-BR)")
    unpack = commands.add_parser("unpack", help="restore editable files to a new directory")
    unpack.add_argument("catalog", type=Path)
    unpack.add_argument("output", type=Path)
    for name, description in (
        ("read", "resolve an ID or alias with optional /level/anchor"),
        ("meanings", "look up an exact label or synonym, with subject context"),
    ):
        cmd = commands.add_parser(name, help=description)
        cmd.add_argument("query", metavar="target" if name == "read" else "word")
        cmd.add_argument("--locale")
        cmd.add_argument("--catalog", type=Path, default=bundle.EXAMPLE)
        cmd.add_argument("--preview", action="store_true", help="allow editorial inspection of unpublished data")
    args = parser.parse_args()
    try:
        package = bundle.load(args.catalog)
        if args.command == "check":
            print(f'OK · {package["format"]} · {package["mode"]} · '
                  f'{len(package["records"])} records · {len(package["links"])} links')
        elif args.command == "compare":
            report = revisions.compare(bundle.load(args.previous), package)
            sys.stdout.buffer.write(encode(report, pretty=True))
        elif args.command == "coverage":
            result = inventory.report(inventory.load(args.plan), package)
            if args.json:
                sys.stdout.buffer.write(encode(result))
            else:
                print(inventory.summary(result, args.locale))
        elif args.command == "export":
            sys.stdout.buffer.write(bundle.export(package))
        elif args.command == "unpack":
            bundle.unpack(package, args.output)
        elif args.command == "proof":
            sys.stdout.buffer.write(render(package, args.locale).encode("utf-8"))
        elif args.command == "editions":
            editions(package, args.output)
        elif args.command in {"read", "meanings"}:
            reader = Reader(package, preview=args.preview)
            resolve = reader.read if args.command == "read" else reader.meanings
            sys.stdout.buffer.write(encode(resolve(args.query, args.locale), pretty=True))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
