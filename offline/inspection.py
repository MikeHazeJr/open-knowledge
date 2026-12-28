"""Fixed, local-only inputs for the M6 browser diagnostic. No media export path."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from activities import preview
from activities.tests.test_contract import Inspector
from knowledge import bundle
from knowledge.formats import Invalid
from knowledge.proof import filename
from locales import LAUNCH
from reader.__main__ import build as build_atlas
from .guide import guide_name
from .package import build


# Counts include repeated drawings and the two chapter players. Revisit the
# inspection contract before admitting a new source, revision or rights state.
VISUALS = {"seedling-pair": 2, "event-window": 4, "string-modes": 5,
           "interval-chapters": 1, "string-chapters": 1}
CITATIONS = {"https://openstax.org/books/university-physics-volume-1/pages/16-key-equations",
             "https://www.phys.unsw.edu.au/jw/strings.html"}


def check_visuals(html, *, data=False):
    """Check trusted M4 output against the original-only inspection inventory."""
    page = Inspector(html)
    if (page.bad or re.search(r"@import|url\s*\(", html, re.I)
            or page.scripts != (0 if data else 1)):
        raise Invalid("unexpected workshop dependency or missing image alternative")
    external = {href for href in page.links if href.startswith("//") or ":" in href.split("#")[0]}
    if external != (set() if data else CITATIONS):
        raise Invalid("workshop citation inventory changed")
    counts = Counter(row["data-asset"] for row in page.assets)
    if counts != ({} if data else VISUALS) or page.descriptions != (0 if data else 11):
        raise Invalid("workshop visuals or descriptions changed")
    for row in page.assets:
        if (row.get("data-origin"), row.get("data-revision"), row.get("data-rights")) != (
                "original", "1", "pending"):
            raise Invalid("unrecognized media provenance, revision or rights")
    return dict(counts)


def check_draft(catalog):
    """A diagnostic cannot authorize publication or treat a citation as a media grant."""
    rights = {entry["id"]: (entry["use"], entry["license"]) for entry in catalog["rights"]}
    if catalog["mode"] != "draft" or rights != {
        "original": ("original", "pending"), "citation": ("reference", "citation-only"),
    }:
        raise Invalid("reassess the seedling draft and rights before inspection")
    for row in [catalog, *catalog["records"], *catalog["translations"]]:
        editorial = row["editorial"]
        if editorial["state"] != "draft" or editorial["rights"] != "original":
            raise Invalid("unexpected editorial decision in inspection input")
        if "url" in row and row.get("locatorRights") != "citation":
            raise Invalid("expected citation-only reference")


def restore_draft(root):
    """Import from the verified text archive, then reproduce it from the imported bytes."""
    catalog = bundle.load(bundle.EXAMPLE / "bilingual")
    check_draft(catalog)
    edition = build(catalog, preview=True, previous=bundle.load())
    if edition.report["distributionAuthorized"] or any(
            edition.report["languages"][lang]["missing"] for lang in LAUNCH):
        raise Invalid("unexpected rights or incomplete launch text")
    allowed = {"guide.css", "reading.css", "availability.json", "catalog.json"}
    for lang in catalog["locales"]:
        allowed.update((filename(lang, catalog["defaultLocale"]), guide_name(lang, catalog["defaultLocale"])))
    if set(edition.files) != allowed or any(b"data-asset=" in data for data in edition.files.values()):
        raise Invalid("keep workshop media out of the text archive")
    archive, restored = root / "reading.zip", root / "restored"
    edition.save(archive)
    edition.restore(archive, restored)
    source = restored / "catalog.json"
    imported = bundle.load(source)
    if imported != catalog or any((restored / name).read_bytes() != content
                                  for name, content in edition.files.items()):
        raise Invalid("restored edition differs from the validated draft")
    build(imported, preview=True).verify(archive)
    guest = root / "guest"
    try:
        build_atlas(guest, catalog=source)
    except Invalid as error:
        if "unpublished" not in str(error) or guest.exists():
            raise
    else:
        raise Invalid("guest builder admitted a draft")
    return imported, {
        "catalogSha256": sha256(source.read_bytes()).hexdigest(),
        "archiveSha256": sha256(archive.read_bytes()).hexdigest(),
        "bytes": archive.stat().st_size, "files": sorted(edition.files),
        "localLinks": edition.local_links, "rights": edition.report["rights"],
        "guestBuild": "refused", "rebuild": "identical",
    }


def inspect_workshop(directory: Path, imported):
    """Generate only the M4 example. Verify the observation basis shared by the two fixtures."""
    preview.build(directory)
    original = bundle.load(directory / "catalog" / "catalog.json")
    if original != bundle.load() or original["mode"] != "example":
        raise Invalid("workshop must retain the unmodified example")
    key = preview.TARGETS["table"].split("/")[0]

    def table(package):
        return next(row["representation"] for row in package["records"] if row["id"] == key)

    if table(original) != table(imported):
        raise Invalid("workshop and bilingual observation tables differ")
    result = {}
    for tag, name in (("en", "index.html"), ("pt-BR", "pt-BR.html"), ("ar", "ar.html")):
        page = (directory / name).read_bytes()
        data = (directory / f"data-{tag}.html").read_bytes()
        check_visuals(data.decode(), data=True)
        result[tag] = {"instances": check_visuals(page.decode()), "htmlSha256": sha256(page).hexdigest(),
                       "dataSha256": sha256(data).hexdigest()}
    return result
