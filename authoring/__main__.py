"""Run from the project root with python3 -m authoring --help."""

import argparse
import json
import sys
from pathlib import Path

from knowledge import bundle, revisions
from knowledge.formats import encode

from . import editing, library, native
from .common import Refusal, private_path, read_json, require, today, write_new
from .journal import Journal


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "Check the arguments with --help.\n")


def parser():
    root = Parser(prog="python3 -m authoring",
                  description="Open Knowledge · private editorial workbench. No network or publishing.")
    commands = root.add_subparsers(dest="command", required=True)
    source = commands.add_parser("inspect", help="Check v1 input, citation trails and optional coverage.")
    source.add_argument("catalog", nargs="?", default=bundle.EXAMPLE, type=Path)
    source.add_argument("--previous", type=Path)
    source.add_argument("--target")
    source.add_argument("--plan", type=Path)
    coverage = commands.add_parser("coverage", help="Report complete native fields and reviews, without fallback.")
    selection = coverage.add_mutually_exclusive_group()
    selection.add_argument("--catalog", type=Path)
    selection.add_argument("--store", type=Path)
    coverage.add_argument("--require-complete", action="store_true",
                          help="Return nonzero unless both editions have full current review.")
    shelf = commands.add_parser("library", help="Trace v1 sources or inspect one intake record.")
    group = shelf.add_mutually_exclusive_group()
    group.add_argument("--catalog", type=Path)
    group.add_argument("--store", type=Path)
    group.add_argument("--examples", action="store_true")
    group.add_argument("--otl", type=Path)
    commands.add_parser("verify", help="Run the authoring test suite offline.")

    def command(name, help_text, *, by=False, output=False, snapshot=False):
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("store", type=Path, help="Private directory outside this checkout.")
        if output:
            sub.add_argument("output", type=Path, help="New private file outside this checkout.")
        if by:
            sub.add_argument("--by", required=by == "required", default="local", help="Trusted role ID.")
        if snapshot:
            sub.add_argument("--snapshot", required=True, help="Exact draft ID shown by status.")
        return sub

    start = command("start", "Import six files or a draft bundle into a new private journal.", by=True)
    start.add_argument("catalog", type=Path)
    start.add_argument("--roster", type=Path, help="Custodian's private role list. Default is draft only.")
    command("checkout", "Save an editable JSON form with an empty change reason.", output=True)
    desk = command("desk", "Create a self-contained, offline HTML editing copy.", output=True)
    desk.add_argument("--locale", choices=["en", "pt-BR"], default="en")
    desk.add_argument("--reviewer", help="Read-only copy with a blank worksheet for this role ID.")
    desk.add_argument("--examples", action="store_true", help="Include the optional intake exercises.")
    command("export", "Write just the raw v1 draft. Never exports decisions.", output=True)
    status = command("status", "Inspect the current version, pending checks and sources.")
    status.add_argument("--target")
    status.add_argument("--plan", type=Path)
    status.add_argument("--queue", action="store_true")
    history = command("history", "Replay the local ledger and check a saved head if supplied.")
    history.add_argument("--expected", help="Expected journal hash from a separate record.")
    history.add_argument("--version", type=int)
    history.add_argument("--target")
    comparison = command("compare", "Show v1 impact and exact differences between two private selections.")
    comparison.add_argument("before", type=int, help="Earlier version number.")
    comparison.add_argument("after", type=int, nargs="?", help="Later version number, defaulting to current.")
    comparison.add_argument("--target", help="Show changed fields, citations and rights for a specific target.")
    for name, help_text in (
        ("edit", "Apply an edited checkout or offline desk file."),
        ("assess", "Record completed, explicitly confirmed checks."),
        ("request", "Return an exact target for correction."),
        ("withdraw", "Hold unsafe or unauthorized material and record a notice."),
        ("authorize", "Record a separate owner decision locally. No upload or release."),
    ):
        sub = command(name, help_text, by=True if name == "edit" else "required")
        sub.add_argument("form", type=Path)
    for name, help_text in (
        ("import", "Compare a new v1 draft against the active material."),
        ("omit", "Leave named target@locale translations out of the next version."),
        ("restore", "Restore a prior version as a fresh draft for review."),
    ):
        sub = command(name, help_text, by=True, snapshot=True)
        sub.add_argument("--reason", required=True, help="Brief nonpersonal change summary.")
        if name == "omit":
            sub.add_argument("targets", nargs="+", help="Exact translation ID, or all.")
        elif name == "restore":
            sub.add_argument("version", type=int)
        else:
            sub.add_argument("catalog", type=Path)
    command("submit", "Freeze this selection for independent review.", by=True, snapshot=True)
    command("worksheet", "Save blank checks for one authorized role.", by="required", output=True)
    command("proof", "Let the owner inspect reviewed v1 fields in draft mode.", by="required", output=True)
    command("receipt", "Save an unsigned owner form for a reviewed draft.", by="required", output=True)
    command("preflight", "Recheck the local decision and return only its digest.").add_argument(
        "--expected", required=True, help="Independently retained journal head.")
    return root


def _inspect(catalog, args):
    result = {"mode": catalog["mode"], "records": len(catalog["records"]),
              "duplicateCandidates": editing.duplicates(catalog),
              "linksToVerify": editing.check_links(catalog, today()),
              "translations": editing.translation_queue(catalog)}
    if args.previous:
        result["impact"] = revisions.compare(editing.load(args.previous), catalog)
    if args.plan:
        result["coverage"] = editing.coverage(catalog, args.plan)
    if args.target:
        result["trace"] = editing.trace(catalog, args.target)
    return result


def _history(journal, args):
    result = {"head": journal.head, "events": []}
    version = args.version if args.version is not None else len(journal.versions)
    require(version in journal.versions, "Unknown version.")
    selected = journal.versions[version]
    result.update(version=version, snapshot=selected["snapshot"], impact=selected["impact"])
    if args.target:
        result["trace"] = editing.trace(selected["catalog"], args.target)
    number = 0
    for event in journal.events:
        action, data = event["action"], event["data"]
        if action in {"start", "edit", "restore"}:
            number += 1
        if args.version is not None and version != number and data.get("version") != version:
            continue
        row = {"version": number, "action": action, "date": event["date"]}
        if action in {"edit", "restore"}:
            row["reason"] = data["reason"]
        if action in {"request", "withdraw"}:
            row["issue"] = data
        if action == "assess":
            row["by"] = journal.team[event["actor"]]["alias"]
            row["checks"] = [x for x in data["checks"] if not args.target or x["target"] == args.target]
        if action == "authorize":
            row["digest"] = data["catalogDigest"]
            row["commit"] = data["commit"]
        result["events"].append(row)
    return result


def run(args):
    cmd = args.command
    if cmd == "coverage":
        if args.store:
            return Journal.open(args.store).current.coverage()
        return native.report(editing.load(args.catalog or bundle.EXAMPLE))
    if cmd == "library":
        if args.otl:
            return library.read_otl(args.otl)
        if args.examples:
            return [library.exercise(item) for item in library.examples(today())]
        if args.store:
            current = Journal.open(args.store).current
            return library.shelf(current.catalog, current.bindings)
        return library.shelf(editing.load(args.catalog or bundle.EXAMPLE))
    if cmd == "inspect":
        return _inspect(editing.load(args.catalog), args)
    if cmd == "start":
        team = read_json(private_path(args.roster)) if args.roster else None
        return Journal.create(args.store, editing.load(args.catalog), args.by, team).summary()
    journal = Journal.open(args.store, expected=getattr(args, "expected", None))
    current = journal.current
    if cmd == "history":
        return _history(journal, args)
    if cmd == "compare":
        end = args.after if args.after is not None else len(journal.versions)
        require(1 <= args.before < end <= len(journal.versions), "Choose two versions in chronological order.")
        delta = editing.changes(journal.versions[args.before], journal.versions[end], args.target)
        return {"before": args.before, "after": end, **delta}
    if cmd == "status":
        result = journal.summary()
        if args.target:
            result["trace"] = editing.trace(current.catalog, args.target)
        if args.plan:
            result["coverage"] = editing.coverage(current.catalog, args.plan)
        if args.queue:
            result.update(translations=current.queue, linksToVerify=current.links,
                          duplicateCandidates=current.similar,
                          requiredChecks=[task for key, (_, task) in current.tasks.items()
                                          if key not in current.decisions])
        return result
    if cmd == "preflight":
        return {"verifiedDigest": current.verify_authorization(today()), "distributed": False}
    if cmd in {"checkout", "worksheet", "receipt", "export", "desk", "proof"}:
        if cmd == "desk":
            from .desk import render
            raw = render(journal, args.locale, args.reviewer, args.examples)
        elif cmd == "export":
            raw = bundle.export(current.catalog)
        elif cmd == "proof":
            raw = current.proof(args.by, today())
        else:
            if cmd == "checkout":
                data = journal.checkout()
            elif cmd == "receipt":
                data = current.receipt_form(args.by, today())
            else:
                data = current.worksheet(args.by, today())
                require(data["checks"], "No eligible checks remain for this role at this step.")
            raw = encode(data, pretty=True)
        write_new(args.output, raw)
        return {"written": cmd, "snapshot": current.snapshot, "distributed": False}
    if cmd in {"edit", "assess", "request", "withdraw", "authorize"}:
        data = read_json(private_path(args.form))
    elif cmd == "submit":
        data = {"snapshot": args.snapshot}
    elif cmd == "restore":
        data = {"version": args.version, "snapshot": args.snapshot, "reason": args.reason}
    else:
        data = journal.checkout()
        data.update(snapshot=args.snapshot, reason=args.reason)
        if cmd == "import":
            data["catalog"] = editing.load(args.catalog)
        elif cmd == "omit":
            keys = [row["target"] for row in current.queue] if args.targets == ["all"] else args.targets
            data["catalog"] = editing.omit(current.catalog, keys)
            for part in data["components"]:
                for tag in list(part["editions"]):
                    if part["target"] + "@" + tag in keys:
                        del part["editions"][tag]
        cmd = "edit"
    journal.append(cmd, args.by, data)
    return journal.summary()


def main(argv=None):
    args = parser().parse_args(argv)
    if args.command == "verify":
        import unittest
        suite = unittest.defaultTestLoader.discover(str(Path(__file__).with_name("tests")),
                                                    top_level_dir=str(Path(__file__).resolve().parents[1]))
        return 0 if suite.countTestCases() and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    try:
        result = run(args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.command == "coverage" and args.require_complete and not result["nativeReviewsComplete"]:
            return 1
        return 0
    except Refusal as error:
        print(str(error), file=sys.stderr)
    except FileExistsError:
        print("Choose a new private file or directory.", file=sys.stderr)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError, OverflowError):
        # No raw client data, submitted prose, validation values or private paths in errors.
        print("Check the input, local permissions and v1 field types. No distribution occurred.",
              file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
