"""A fixed set of source files and a single portable, deterministic JSON bundle."""

from pathlib import Path

from .catalog import validate
from .formats import ROOT, Invalid, decode, encode

EXAMPLE = ROOT / "content" / "example"
PARTS = ("taxonomy", "rights", "records", "links", "translations")


def load(path=EXAMPLE):
    """Accept the source directory or one bundle, never scan for neighboring files."""
    path = Path(path)
    if path.is_dir():
        package = decode((path / "manifest.json").read_bytes())
        if not isinstance(package, dict) or package.keys() & set(PARTS):
            raise Invalid("manifest must contain only catalog metadata")
        for key in PARTS:
            package[key] = decode((path / f"{key}.json").read_bytes())
    else:
        package = decode(path.read_bytes())
    if not isinstance(package, dict) or package.get("format") != "open-knowledge.catalog/1":
        raise Invalid("expected an Open Knowledge v1 catalog")
    validate(package)
    return package


def export(package):
    """Serialize all validated catalog data, retaining the editorial mode."""
    validate(package)
    return encode(package)


def unpack(package, output):
    """Restore editable files only into a new directory. Never use paths from the input."""
    validate(package)
    output = Path(output)
    output.mkdir()
    manifest = {k: v for k, v in package.items() if k not in PARTS}
    (output / "manifest.json").write_bytes(encode(manifest, pretty=True))
    for key in PARTS:
        (output / f"{key}.json").write_bytes(encode(package[key], pretty=True))
