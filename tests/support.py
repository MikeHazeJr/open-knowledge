"""Only synthetic review decisions are used to exercise publication rules."""

import subprocess
import sys
from copy import deepcopy
from functools import cache

from knowledge import bundle
from knowledge.formats import ROOT


@cache
def _fixture():
    return bundle.load()


def fixture():
    return deepcopy(_fixture())


def approve(entry, role="editor"):
    entry["state"] = "approved"
    entry["approval"] = {
        "revision": entry["revision"], "date": "2026-12-28",
        "reviewer": "Fictional test reviewer", "role": role,
        "basis": "Synthetic approval for testing. No review performed.",
    }


def synthetic_public():
    """In-memory test double for metadata only. Never a distribution artifact."""
    package = fixture()
    package["mode"] = "published"
    for row in [package, *package["records"]]:
        approve(row["editorial"])
    for item in package["translations"]:
        approve(item["editorial"])
        item["editorial"]["approval"]["languageQualification"] = "Fictional test language reviewer"
    package["rights"][0].update(
        license="CC-BY-4.0", terms="https://creativecommons.org/licenses/by/4.0/",
        basis="Fictional test permission. No rights granted.",
    )
    return package


def record(package, key):
    return next(r for r in package["records"] if r["id"] == key)


def edge(package, kind):
    return next(e for e in package["links"] if e["type"] == kind)


def cli(*args, succeeds=True, **options):
    result = subprocess.run(
        [sys.executable, "-m", "knowledge", *args], cwd=ROOT,
        capture_output=True, **options,
    )
    if succeeds and result.returncode != 0:
        raise AssertionError(result.stderr.decode())
    if not succeeds and (result.returncode != 1 or result.stdout or b"Traceback" in result.stderr):
        raise AssertionError(f"Expected clean failure, got {result}")
    return result
