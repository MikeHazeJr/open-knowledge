"""Normal entry points for local editorial checks. No synthetic approvals."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from knowledge.formats import ROOT


def cli(*args, success=True):
    result = subprocess.run(
        [sys.executable, "-B", "-m", *args], cwd=ROOT, capture_output=True, timeout=120,
    )
    if success != (result.returncode == 0):
        raise AssertionError(result.stderr.decode("utf-8")[:500] or "unexpected command success")
    return result


def restored():
    """Use the author CLI and move the restored copy before retaining its bytes."""
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        archive = folder / "local.zip"
        cli("offline", "pack", archive, "--preview")
        cli("offline", "restore", archive, folder / "edition", "--preview")
        moved = folder / "other" / "edition"
        moved.parent.mkdir()
        (folder / "edition").rename(moved)
        return {entry.name: entry.read_bytes() for entry in moved.iterdir()}
