"""Build a closed set of local files. No crawler, learner history or publication path."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from knowledge import bundle, revisions
from knowledge.formats import Invalid, encode
from knowledge.proof import editions, filename
from knowledge.reader import Reader
from locales import dictionaries
from . import coverage, links
from .guide import CSS, Guide, guide_name


@dataclass
class Edition:
    files: dict[str, bytes]
    report: dict
    local_links: int

    def archive(self):
        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            for name, data in sorted(self.files.items()):
                # ZipInfo's fixed epoch keeps build time, paths and host details out.
                info = ZipInfo(name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                info.compress_type = ZIP_DEFLATED
                archive.writestr(info, data, compresslevel=9)
        return stream.getvalue()

    def plan(self):
        return {**self.report, "localLinksChecked": self.local_links,
                "files": {k: len(v) for k, v in self.files.items()},
                "archiveBytes": len(self.archive())}

    def save(self, destination):
        data = self.archive()
        with Path(destination).open("xb") as target:
            target.write(data)

    def verify(self, archive):
        # Compare the complete local build against a trusted, independently loaded
        # catalog. Never unpack unverified entries or use their names as paths.
        expected = self.archive()
        with Path(archive).open("rb") as stream:
            if stream.read(len(expected) + 1) != expected:
                raise Invalid("archive differs from this build and catalog")

    def verify_copy(self, directory):
        """Check just the generated files, even after a move. Never scan for local notes."""
        root = Path(directory)
        for name, expected in self.files.items():
            path = root / name
            if not path.is_file() or path.is_symlink():
                raise Invalid("incomplete edition. Restore to a new directory.")
            with path.open("rb") as stream:
                if stream.read(len(expected) + 1) != expected:
                    raise Invalid("edition differs from this build and catalog. Restore to a new directory.")

    def restore(self, archive, destination):
        self.verify(archive)
        root = Path(destination)
        root.mkdir()  # Never replace a prior edition or its local notes.
        for name, data in self.files.items():
            with (root / name).open("xb") as target:
                target.write(data)
        self.verify_copy(root)


def _reading(data, guide):
    """Add local navigation and print rules to the generated inspection copy only."""
    page = data.decode("utf-8")
    href = guide_name(guide.locale, guide.reader.default)
    name = guide.label["offline.guide"]
    nav = (f'<nav class="offline" {guide.attrs} aria-label="{name}">'
           f'<a href="#_m6-reading">{guide.label["reader.skip"]}</a>'
           f'<a href="{href}">{name}</a></nav>')
    footer = (f'<footer {guide.attrs}><h2>{guide.label["offline.credits"]}</h2>'
              f'{guide.credits()}</footer>')
    citation = 'rel="noreferrer">'
    if page.count(citation) != guide.coverage["citationLinks"]:
        raise Invalid("inspection page citations changed, review offline warnings")
    page = page.replace(citation, citation + f'<span class="online" {guide.attrs}>'
                        f'{guide.label["offline.requiresConnection"]} · </span>')
    # A heading is the return destination of each guide article. Give it a direct
    # way back to that same article without requiring a trip to the directory.
    seen = []

    def connections(match):
        key = match[1]
        seen.append(key)
        return (match[0] + f'<a class="nearby" href="{href}#{key}" {guide.attrs} '
                f'aria-labelledby="_m6-open-{key} {key}"><span id="_m6-open-{key}">'
                f'{guide.label["reader.connections"]}</span></a>')

    page = re.sub(r'<h2 id="([^"]+)" tabindex="-1">.*?</h2>', connections, page, flags=re.S)
    if seen != [row["id"] for row in guide.package["records"]]:
        raise Invalid("inspection page headings changed, review guide links")
    for token, replacement in [
        ("</style>", '</style><link rel="stylesheet" href="reading.css">'),
        ("<body>", "<body>" + nav + guide.selection()),
        ("<main>", '<main id="_m6-reading" tabindex="-1">'),
        ("</main>", guide.glossary() + "</main>" + footer),
    ]:
        if page.count(token) != 1:
            raise Invalid("inspection page layout changed, review offline navigation")
        page = page.replace(token, replacement)
    return page.encode("utf-8")


def build(package, *, preview=False, previous=None):
    """Prepare a local copy. Distribution of a build requires separate clearance."""
    reader = Reader(package, preview=preview)
    if previous is not None:
        revisions.compare(previous, package)
        if set(previous["locales"]) - set(package["locales"]):
            raise Invalid("missing edition language requires a migration decision")
        if previous["defaultLocale"] != package["defaultLocale"]:
            raise Invalid("changed default language requires a filename migration")
        if previous["mode"] == "published" and reader.mode != "published":
            raise Invalid("an unpublished edition cannot replace published reading")
    records = {"catalog": package, **{r["id"]: r for r in package["records"]}}
    if any(entry["editorial"]["state"] == "withdrawn"
           for entry in [*records.values(), *package["translations"]]):
        raise Invalid("withdrawn material requires a corrected edition")
    for translation in package["translations"]:
        original = records[translation["target"]]
        if translation["sourceRevision"] != original["editorial"]["revision"]:
            raise Invalid("omit stale translations before making a local copy")

    report = coverage.report(package)
    tables = dictionaries()
    files = {
        "guide.css": CSS.read_bytes(),
        "reading.css": Path(__file__).with_name("reading.css").read_bytes(),
        "availability.json": encode(report),
    }
    with TemporaryDirectory() as temp:
        source = Path(temp) / "reading"
        editions(package, source)
        files["catalog.json"] = (source / "catalog.json").read_bytes()
        if files["catalog.json"] != bundle.export(package):
            raise Invalid("edition does not match the source catalog")
        for lang in sorted(package["locales"]):
            name = filename(lang, reader.default)
            guide = Guide(package, reader, report, lang, tables)
            files[name] = _reading((source / name).read_bytes(), guide)
            files[guide_name(lang, reader.default)] = guide.render().encode("utf-8")
    return Edition(files, report, links.check(files, package))
