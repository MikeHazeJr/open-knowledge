"""Bind one fixed draft to its local string model for temporary inspection only."""

from collections import Counter
from hashlib import sha256
import re

from activities.tests.test_contract import Inspector
from knowledge import bundle, proof
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader
from locales import LAUNCH
from offline.package import build
from reader import workshop
from reader.__main__ import build as guest

TERM = workshop.START + "/model"
CONCEPT = "concept:harmonic-series/deeper"
ASSETS = {"string-modes": 5, "string-chapters": 1}
TEXT = {"availability.json", "catalog.json", "guide.css", "reading.css",
        "guide.html", "guide-pt-BR.html", "index.html", "catalog-pt-BR.html"}


def fingerprint(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def check_draft(catalog):
    """This exact M3 input has a pending original and individual citation grants."""
    rights = {r["id"]: (r["use"], r["license"]) for r in catalog["rights"]}
    references = {r["locatorRights"] for r in catalog["records"] if "url" in r}
    if (catalog["mode"] != "draft" or set(catalog["locales"]) != set(LAUNCH)
            or rights.pop("original", None) != ("original", "pending")
            or not rights or set(rights) != references
            or set(rights.values()) != {("reference", "citation-only")}):
        raise Invalid("review the pilot editions and item permissions")
    for row in [catalog, *catalog["records"], *catalog["translations"]]:
        if row["editorial"]["state"] != "draft" or row["editorial"]["rights"] != "original":
            raise Invalid("unexpected decision in the private pilot")
    if sha256(bundle.export(catalog)).hexdigest() != workshop.PILOT_SHA256:
        raise Invalid("pilot revision differs from the paired reader")


def check_media(html, *, entry=False):
    """Check the two inert Atlas templates or one script-free model page."""
    page = Inspector(html)
    expected = Counter({name: count * (2 if entry else 1) for name, count in ASSETS.items()})
    styles = re.findall(r"<style\b[^>]*>(.*?)</style>", html, re.S | re.I)
    if (page.bad or not styles or any(re.search(r"@import|url\s*\(", css, re.I) for css in styles)
            or page.scripts != (5 if entry else 0)
            or Counter(row["data-asset"] for row in page.assets) != expected
            or page.descriptions != expected["string-modes"]):
        raise Invalid("review the string assets, dependencies and alternatives")
    for row in page.assets:
        if (row.get("data-origin"), row.get("data-rights"), row.get("data-revision")) != (
                "original", "pending", "1"):
            raise Invalid("unexpected string media origin, rights or revision")
    return page


def embedded(html, name):
    marker = f'<script type="application/json" id="{name}">'
    if html.count(marker) != 1:
        raise Invalid("missing embedded reader data")
    return decode(html.split(marker)[1].split("</script>")[0].encode())


def link_lesson(files, paired, catalog):
    """Add the reader's native links only to staging. Keep the verified ZIP text-only."""
    reader = Reader(catalog, preview=True)
    html = files["index.html"].decode()
    entry = check_media(html, entry=True)
    paths = embedded(html, "string-passages")
    if embedded(html, "catalog") != catalog or set(paths) != set(workshop.passages(reader, "en")):
        raise Invalid("inconsistent pilot source or return addresses")
    entrance = ["data:,"]
    for lang, other in zip(LAUNCH, reversed(LAUNCH)):
        name = proof.filename(lang, "en")
        lesson = f"string-{lang}.html"
        labels = workshop.passages(reader, lang)
        if set(labels) != set(paths) or not {TERM, CONCEPT} <= labels.keys():
            raise Invalid("language changes the bound lesson addresses")
        entrance.append("text/" + name)
        entrance.extend(f"text/{lesson}#{path}" for path in paths)
        static = (paired / "text" / lesson).read_bytes()
        page = check_media(static.decode())
        expected = [f"{dest}#{path}" for path in paths for dest in (name, f"string-{other}.html")]
        if Counter(page.ids) != Counter(paths) or Counter(page.links) != Counter(expected):
            raise Invalid("check the static model, language and return links")
        # The live template and the script-free lesson share the entire activity,
        # with the detailed description expanded in the latter.
        card = html.split(f'<template id="string-{lang}">')[-1].split("</template>")[0]
        expanded = card.replace("<details data-description>", "<details data-description open>")
        if not card or static.count(expanded.encode()) != 1:
            raise Invalid("the static lesson differs from the live template")
        words = decode((workshop.HERE / "i18n" / f"{lang}.json").read_bytes())
        target = "text/" + name
        linked = workshop.add_links(files[target].decode(), lang, other, labels, words)
        if any(linked.count(f'href="{lesson}#{path}"') != 1 for path in paths):
            raise Invalid("incomplete offline workshop entry links")
        files[target] = linked.encode()
        files["text/" + lesson] = static
    if Counter(entry.links) != Counter(entrance):
        raise Invalid("unexpected link at the pilot entrance")
    return paths


def reopen(directory, manifest):
    """Compare a moved tree with the trusted build in memory. No paths from an import."""
    paths = tuple(directory.rglob("*"))
    if directory.is_symlink() or any(p.is_symlink() for p in paths):
        raise Invalid("links cannot substitute for inspection files")
    names = {p.relative_to(directory).as_posix() for p in paths if p.is_file()}
    if names != set(manifest["files"]):
        raise Invalid("unexpected or missing inspection file")
    files = {name: (directory / name).read_bytes() for name in sorted(names)}
    if any(fingerprint(data) != manifest["files"][name] for name, data in files.items()):
        raise Invalid("moved pilot differs from the inspection manifest")
    return files


def prepare(root):
    """Use a fresh private temporary directory. Return only the moved path and metadata."""
    catalog = bundle.load(workshop.PILOT)
    check_draft(catalog)
    paired, restored, archive = root / "paired", root / "restored", root / "reading.zip"
    workshop.build(paired)  # Verifies the pinned M3 export and M4 lesson, model and figure hashes.
    edition = build(catalog, preview=True)
    if (set(edition.files) != TEXT or edition.report["distributionAuthorized"]
            or any(b"data-asset=" in data for data in edition.files.values())
            or any(edition.report["languages"][tag]["missing"] for tag in LAUNCH)):
        raise Invalid("expected a complete draft text archive without workshop media")
    edition.save(archive)
    edition.restore(archive, restored)
    source = restored / "catalog.json"
    imported = bundle.load(source)
    if imported != catalog or source.read_bytes() != (paired / "text/catalog.json").read_bytes():
        raise Invalid("restored pilot and workshop disagree")
    build(imported, preview=True).verify(archive)
    for attempt in (lambda: build(imported), lambda: guest(root / "guest", catalog=source)):
        try:
            attempt()
        except Invalid as error:
            if "unpublished" not in str(error) or (root / "guest").exists():
                raise
        else:
            raise Invalid("ordinary build admitted an unpublished pilot")

    files = {"text/" + name: (restored / name).read_bytes() for name in TEXT}
    files["index.html"] = (paired / "index.html").read_bytes()
    paths = link_lesson(files, paired, imported)
    records = {row["id"]: {"revision": row["editorial"]["revision"], "sourceLocale": row["sourceLocale"]}
               for row in imported["records"] if row["id"] in workshop.STORY}
    for tr in imported["translations"]:
        if tr["target"] in records:
            records[tr["target"]]["translation"] = {
                "locale": tr["locale"], "revision": tr["editorial"]["revision"],
                "sourceRevision": tr["sourceRevision"], "method": tr["method"]}
    manifest = {
        "mode": "draft", "scope": "temporary local inspection", "distributionAuthorized": False,
        "guestBuild": "refused", "normalOfflineBuild": "refused",
        "catalog": {**fingerprint(source.read_bytes()), "revision": edition.report["catalogRevision"]},
        "textZip": {**fingerprint(archive.read_bytes()), "files": sorted(TEXT),
                    "localLinks": edition.local_links, "rebuilt": "identical"},
        "languages": list(LAUNCH), "sources": records, "returnAddresses": paths,
        "citationLinks": edition.report["citationLinks"],
        "workshop": {"archived": False, "origin": "original", "rights": "pending",
                     "assetRevisions": {key: 1 for key in ASSETS}, "sourceSha256": dict(workshop.PAIR),
                     "expectedTrial": {"lifetime": "current document only", "tensionN": 40, "mode": 1,
                                       "densityGramsPerMetre": 4, "lengthCentimetres": [50, 100],
                                       "frequencyHz": [100, 50], "periodMs": [10, 20]}},
        "files": {name: fingerprint(data) for name, data in sorted(files.items())},
    }
    stage = root / "staging"
    (stage / "text").mkdir(parents=True)
    for name, data in files.items():
        with (stage / name).open("xb") as output:
            output.write(data)
    moved = root / "another folder" / "Cópia local"
    moved.parent.mkdir()
    stage.rename(moved)
    reopen(moved, manifest)
    return moved, manifest
