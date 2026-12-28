"""Compile a local reader from the validated v1 package and fixed UI sources."""

import argparse
import base64
import hashlib
import re
from pathlib import Path

from knowledge import bundle, proof
from knowledge.formats import Invalid, decode, encode
from knowledge.languages import _fields
from knowledge.reader import Reader

HERE = Path(__file__).parent
SUPPORTED = ("en", "pt-BR")
# Independent ES modules share a single module scope in the edition. Static
# imports would need a server on browsers that restrict file: module loads.
MODULES = ("routes", "search", "locale", "art", "ui", "network", "browse", "activity", "entry", "views", "app")


def require_language_coverage(package):
    """Edition policy on an already validated published snapshot.

    Use the same field enumeration as v1 translation provenance. A current
    reviewed translation of one field never fills a gap in another. Human
    reviewers still have to verify the meaning, language and usability.
    """
    if package["defaultLocale"] != "en" or any(
        package["locales"].get(tag, {}).get("dir") != "ltr" for tag in SUPPORTED
    ):
        raise Invalid("expected English default and both launch languages")
    owners = {"catalog": package, **{row["id"]: row for row in package["records"]}}
    for target, owner in owners.items():
        for field, values in _fields(owner, target):
            for tag in SUPPORTED:
                if tag not in values:
                    raise Invalid(f"{target}.{field} missing {tag}")
                if field == "body" and any(
                    isinstance(run, dict) and run.get("lang", tag) not in (tag, "zxx")
                    for run in values[tag]
                ):
                    raise Invalid(f"{target} needs review of embedded languages")
        # Shared v1 table cells have no translations. Put words and units
        # in the translated headers, captions or accompanying explanation.
        rows = owner.get("representation", {}).get("rows", [])
        if any(char.isalpha() for row in rows for cell in row for char in cell):
            raise Invalid(f"{target} contains unlocalized table text")
        if not owner["editorial"]["approval"].get("languageQualification"):
            raise Invalid(f"{target} needs original-language review")


def source(name):
    return (HERE / name).read_text(encoding="utf-8")


def atlas_script():
    return "\n".join(source(f"{module}.mjs") for module in MODULES) + "\n"


def shell(catalog, script, style, *, templates="", text_links=""):
    """Render a fixed build. Only the separate inspection tool adds lab templates."""
    if re.search(r"</script", script, re.I) or re.search(r"</style", style, re.I):
        raise Invalid("unexpected inline source")
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    messages = {tag: decode((HERE / "i18n" / f"{tag}.json").read_bytes())
                for tag in ("en", "pt-BR", "es", "ar")}
    values = {
        "MESSAGES": encode(messages).decode().replace("<", r"\u003c"),
        "SUPPORTED": encode(list(SUPPORTED)).decode(),
        "SCRIPT_HASH": digest,
        "SCRIPT": script,
        "STYLE": style,
        "TEMPLATES": templates,
        "TEXT_LINKS": text_links,
        # Inert JSON, never executable markup or JavaScript. A literal < can
        # terminate a script data block even inside a JSON string.
        "CATALOG": catalog.decode().replace("<", r"\u003c"),
    }
    return re.sub(r"@@([A-Z_]+)@@", lambda match: values[match[1]], source("index.html"))


def document(catalog):
    return shell(catalog, atlas_script() + "launchAtlas();\n", source("style.css"))


def studio_script():
    """Read the optional local bundle and its required notices, without launching Atlas."""
    dist = HERE.parent / "studio" / "dist"
    guest = (dist / "guest.js").read_text(encoding="utf-8")
    notices = (dist / "preview" / "third-party-notices.txt").read_bytes()
    if not guest.strip() or not notices.strip():
        raise Invalid("incomplete Studio build")
    # The bundle gets no private input. Initialization failure leaves reading intact.
    return """
function optionalStudio() {
  try {
""" + guest + """
    return StudioGuest.options();
  } catch { return {}; }
}
""", notices


def studio_document(catalog):
    """Embed the fixed local Studio bundle after the normal catalog checks."""
    guest, notices = studio_script()
    style = source("style.css") + "\n" + (HERE.parent / "activities" / "activities.css").read_text(encoding="utf-8")
    script = atlas_script() + guest + "launchAtlas(optionalStudio());\n"
    return shell(catalog, script, style), notices


def build(output, catalog=None, *, studio=False):
    # The sole preview path is the checked-in example. Neither a request
    # parameter nor a supplied catalog can switch the gate to preview.
    example = catalog is None
    package = bundle.load(bundle.EXAMPLE if example else catalog)
    if example and package["mode"] != "example":
        raise Invalid("expected the project's example fixture")
    Reader(package, preview=example)
    if not example:
        require_language_coverage(package)
    exported = bundle.export(package)
    html, notices = studio_document(exported) if studio else (document(exported), None)
    output.mkdir(parents=True, exist_ok=False)
    # Never advertise a test locale as a completed guest text edition.
    # Retain the original catalog, including the full ledger, byte for byte.
    text = output / "text"
    if example or set(package["locales"]) == set(SUPPORTED):
        proof.editions(package, text)
    else:
        text.mkdir()
        (text / "catalog.json").write_bytes(exported)
        for tag in SUPPORTED:
            (text / proof.filename(tag, "en")).write_bytes(proof.render(package, locale=tag).encode())
    if notices is not None:
        (output / "third-party-notices.txt").write_bytes(notices)
    (output / "index.html").write_bytes(html.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory, never overwritten")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--example", action="store_true", help="inspect the local M1 example only")
    source.add_argument("--catalog", type=Path, help="published v1 catalog file or directory")
    parser.add_argument("--studio", action="store_true",
                        help="include optional local Studio after npm --prefix studio run build")
    args = parser.parse_args()
    try:
        build(args.output, args.catalog, studio=args.studio)
    except FileExistsError:
        parser.error("choose a new output directory")
    except (ValueError, OSError):
        # Avoid echoing rejected input or private paths in tool logs.
        hint = ". For --studio run npm --prefix studio run build first" if args.studio else ""
        parser.error("check input, rights, reviews and output path. Supply a validated published "
                     "catalog complete in en and pt-BR, or the built-in --example" + hint)


if __name__ == "__main__":
    main()
