"""A printable, script-free companion to the existing v1 reading editions."""

from html import escape
from pathlib import Path

from accessibility.contracts import neighbors
from knowledge.proof import STRINGS, filename
from locales import LAUNCH, controls

CSS = Path(__file__).with_name("guide.css")


def guide_name(lang, default):
    return "guide.html" if lang == default else f"guide-{lang}.html"


def _bars(page):
    """Opt into a specific count table. Digits alone need not measure magnitude."""
    if (page["id"], page["label"]["sourceRevision"]) != ("learning-object:two-checks", 1):
        return []
    rows = page["details"]["representation"]["rows"]
    if not rows or any(len(row) != 3 for row in rows):
        return []
    nums = [r[1:] for r in rows]
    if not all(s.isascii() and s.isdecimal() and len(s) <= 12 for row in nums for s in row):
        return []
    return list(zip(*[[int(v) for v in row] for row in nums], strict=True))


class Guide:
    def __init__(self, package, reader, coverage, locale, tables):
        self.package = package
        self.reader = reader
        self.coverage = coverage
        self.locale = locale
        self.locales = package["locales"]
        self.file = filename(locale, reader.default)
        self.ui = controls(locale, tables)
        self.label = {key: escape(value) for key, value in self.ui.labels.items()}
        self.attrs = f'lang="{self.ui.lang}" dir="{self.ui.direction}"'

    def autonym(self, tag):
        meta = self.locales[tag]
        return f'<bdi lang="{tag}" dir="{meta["dir"]}">{escape(meta["name"])}</bdi>'

    def selection(self):
        """Declare the actual selection independently of individual fallback languages."""
        labels = self.label
        current = f'{labels["reader.currentLanguage"]} · {self.autonym(self.locale)}'
        if self.locale not in LAUNCH:
            current += f' ({labels["offline.testEdition"]})'
        notes = []
        fixtures = sorted(set(self.locales) - set(LAUNCH))
        if fixtures:
            notes.append(labels["offline.testEditions"] + " · " + " · ".join(map(self.autonym, fixtures)))
        if self.coverage["languages"][self.locale]["fallbacks"]:
            notes.append(labels["offline.incomplete"])
        return (f'<div class="language-status" {self.attrs}><strong>{current}</strong>'
                + "".join(f"<small>{note}</small>" for note in notes) + "</div>")

    def text(self, item):
        actual = item["lang"]
        result = f'<bdi lang="{actual}" dir="{item["dir"]}">{escape(item["text"])}</bdi>'
        if item["fallback"]:
            result += (f' <small class="fallback" {self.attrs}>'
                       f'({self.label["reader.fallback"]} {self.autonym(actual)})</small>')
        return result

    def versions(self, fragment=""):
        items = []
        for tag in sorted(self.locales):
            title = self.autonym(tag)
            if tag == self.locale:
                items.append(f'<span aria-current="true">{title}</span>')
            else:
                href = guide_name(tag, self.reader.default) + fragment
                items.append(f'<a href="{href}" hreflang="{tag}">{title}</a>')
        tag = 'div' if fragment else 'nav'
        role = ' role="group"' if fragment else ''
        return (f'<{tag}{role} class="versions" aria-label="{self.label["reader.language"]}">'
                + "".join(items) + f"</{tag}>")

    def availability(self, *, inspect=False):
        labels = self.label
        rows = []
        for tag, item in self.coverage["languages"].items():
            href = "#missing-" + tag if inspect else guide_name(tag, self.reader.default)
            language = "" if inspect else f' hreflang="{tag}"'
            rows.append(f'<tr><th scope="row"><a href="{href}"{language}>{self.autonym(tag)}</a></th>'
                        f'<td>{self.ui.count(item["fallbacks"])}</td><td>{self.ui.count(item["fields"])}</td></tr>')
        return (f'<section class="coverage"><table><caption>{labels["offline.availability"]}</caption>'
                f'<thead><tr><th scope="col">{labels["reader.language"]}</th>'
                f'<th scope="col">{labels["offline.missing"]}</th>'
                f'<th scope="col">{labels["offline.total"]}</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table>'
                f'<p>{labels["offline.coverageNote"]}</p></section>')

    def right_label(self, item):
        legal = item["license"]
        if legal == "pending":
            status = self.label["offline.licensePending"]
        elif legal == "citation-only":
            status = self.label["offline.citationOnly"]
        else:
            status = f'<bdi lang="en" dir="ltr">{escape(legal)}</bdi>'
        return f'{self.label["offline." + item["use"]]} · {status}'

    def inspect(self, plan):
        """Standalone coverage report, before saving an archive. No external requests."""
        labels = self.label
        expanded = sum(plan["files"].values())
        sections = []
        for tag, info in plan["languages"].items():
            title = self.autonym(tag)
            sections.append(f'<section><h2 id="missing-{tag}" tabindex="-1">{title}</h2>')
            if not info["missing"]:
                sections.append(f'<p>{labels["offline.complete"]}</p>')
            else:
                sections.append(f'<table><caption>{labels["offline.missing"]} · {self.ui.count(info["fallbacks"])}</caption>'
                                f'<thead><tr><th scope="col">{labels["offline.passage"]}</th>'
                                f'<th scope="col">{labels["offline.field"]}</th>'
                                f'<th scope="col">{labels["offline.shown"]}</th></tr></thead><tbody>')
                for target, field, actual in info["missing"]:
                    sections.append(f'<tr><th scope="row"><bdi dir="ltr">{escape(target)}</bdi></th>'
                                    f'<td><bdi dir="ltr">{escape(field)}</bdi></td>'
                                    f'<td>{self.autonym(actual)}</td></tr>')
                sections.append('</tbody></table>')
            sections.append(f'<a href="#guide">{labels["offline.top"]}</a></section>')
        rights = "".join(f'<li>{self.right_label(item)}</li>' for item in self.package["rights"])
        notice = (labels["offline.preview"] if self.reader.mode != "published"
                  else labels["offline.controls"] + " " + labels["offline.hold"])
        return f'''<!doctype html>
<html {self.attrs}>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{labels["offline.inspect"]} · Open Knowledge</title>
<style>{CSS.read_text(encoding="utf-8")}</style>
<main id="guide" tabindex="-1">{self.selection()}<div class="lead">
<section><h1>{labels["offline.inspect"]}</h1>
<p class="notice">{notice}</p>
<p>{labels["offline.compressed"]} · <bdi dir="ltr">{self.ui.count(plan["archiveBytes"])}</bdi><br>
{labels["offline.expanded"]} · <bdi dir="ltr">{self.ui.count(expanded)}</bdi><br>
{labels["offline.revision"]} · {plan["catalogRevision"]}</p>
<strong>{labels["offline.credits"]}</strong><ul>{rights}</ul><p>{labels["offline.citations"]}</p>
</section>{self.availability(inspect=True)}</div>
{"".join(sections)}</main></html>
'''

    def figure(self, page):
        rep = page["details"]["representation"]
        columns, rows = rep["columns"], rep["rows"]
        parts = [f'<figure id="chart-{page["id"]}">',
                 f'<figcaption><a href="{self.file}#{page["id"]}">{self.text(page["label"])}</a></figcaption>',
                 f'<p>{self.text(page["summary"])}</p>']
        # Bars duplicate the visible data, with labels and exact values beside them.
        # The table and summary remain complete if CSS or graphics are unavailable.
        series = _bars(page)
        if series:
            parts.append('<div class="strips" aria-hidden="true">')
            # Both columns count leaves. One common baseline permits comparisons
            # across groups as well as comparisons between days within a group.
            largest = max(max(values) for values in series) or 1
            for index, values in enumerate(series, start=1):
                parts.append(f'<div class="series"><strong>{self.text(columns[index])}</strong>')
                for row, value in zip(rows, values, strict=True):
                    width = 100 * value / largest
                    parts.append(
                        f'<div class="observation"><span>{self.text(columns[0])} '
                        f'<bdi>{escape(row[0])}</bdi></span><span class="track">'
                        f'<span class="bar" style="width:{width:.4f}%"></span></span>'
                        f'<bdi>{escape(row[index])}</bdi></div>')
                parts.append('</div>')
            parts.append(f'</div><p class="scale" aria-hidden="true">{self.label["offline.scale"]}</p>')
        parts.append(f'<table><caption>{self.text(rep["caption"])}</caption><thead><tr>')
        parts.extend(f'<th scope="col">{self.text(col)}</th>' for col in columns)
        parts.append('</tr></thead><tbody>')
        for row in rows:
            parts.append(f'<tr><th scope="row"><bdi>{escape(row[0])}</bdi></th>')
            parts.extend(f'<td><bdi>{escape(value)}</bdi></td>' for value in row[1:])
            parts.append('</tr>')
        parts.append('</tbody></table></figure>')
        return "".join(parts)

    def edge(self, item):
        row, edge, direction = item["record"], item["link"], item["direction"]
        kind = edge["type"]
        left, right = edge["from"], edge["to"]
        domains = " · ".join(self.text(field) for field in row["domains"])
        note = ""
        if edge.get("advisory"):
            note += f'<small class="advice">{self.label["reader.advice"]}</small>'
        if "claim" in edge:
            claim = self.reader.read(edge["claim"], self.locale)
            note += (f'<a class="claim" href="{self.file}#{claim["id"]}">'
                     f'{self.text(claim["label"])}</a>')
        if "stance" in edge:
            tag = self.reader.read(right, self.locale)["details"]["sourceLocale"]
            stance = edge["stance"]
            note += (f'<span data-stance="{stance}">{STRINGS[stance][self.ui.lang]} · '
                     f'<bdi class="locator" lang="{tag}">{escape(edge["locator"])}</bdi></span>')
        return (
            f'<li data-from="{left}" data-to="{right}" data-type="{kind}" data-direction="{direction}">'
            f'<div class="relation"><span>{self.label["offline." + direction]}</span> '
            f'<span class="kind">{self.text(edge["label"])}</span></div>'
            f'<div><a class="neighbor" href="{self.file}#{row["id"]}">{self.text(row["label"])}</a>'
            f'<div class="domains">{domains}</div><p class="why">{self.text(edge["why"])}</p>'
            f'{note}</div></li>')

    def group(self, page):
        key = page["id"]
        rows = [self.edge(item) for item in neighbors(self.reader, key, self.locale)]
        content = '<ol>' + "".join(rows) + '</ol>' if rows else f'<p>{self.label["offline.noLinks"]}</p>'
        return (f'<article id="{key}" tabindex="-1" aria-labelledby="_m6-heading-{key}">'
                f'<h3 id="_m6-heading-{key}"><a href="{self.file}#{key}">'
                f'{self.text(page["label"])}</a></h3>'
                f'<p class="domains">{" · ".join(self.text(d) for d in page["domains"])}</p>'
                + content + self.versions("#" + key)
                + f'<a href="#guide">{self.label["offline.top"]}</a></article>')

    def credits(self):
        """Keep adaptation terms and credit visible in print as well as in the catalog."""
        source = self.package["sourceLocale"]
        attr = f'lang="{source}" dir="{self.locales[source]["dir"]}"'
        parts = [f'<p>{self.label["offline.revision"]} {self.coverage["catalogRevision"]}</p><ul>']
        for item in self.package["rights"]:
            code = (f' (<bdi lang="en" dir="ltr">{item["license"]}</bdi>)'
                    if item["license"] in {"pending", "citation-only"} else "")
            parts.append(f'<li>{self.right_label(item)}{code}<br>'
                         f'<bdi {attr}>{escape(item["credit"])}</bdi><br>'
                         f'<bdi {attr}>{escape(item["basis"])}</bdi>')
            for key in ("original", "changes", "terms"):
                if key in item:
                    props = attr if key == "changes" else 'dir="ltr"'
                    parts.append(f'<br><bdi {props}>{escape(item[key])}</bdi>')
            parts.append('</li>')
        return "".join(parts) + f'</ul><p>{self.label["offline.citations"]}</p>'

    def glossary(self):
        """Terms move to a print appendix so disclosure bodies do not split sentences."""
        entries = {}
        for row in self.package["records"]:
            for level in self.reader.read(row["id"], self.locale)["levels"]:
                for run in level["body"]:
                    if not isinstance(run, dict) or "returnTo" not in run:
                        continue
                    key = (run["id"], level["lang"], run["text"])
                    entries[key] = (
                        f'<div><dt><bdi lang="{level["lang"]}" dir="{level["dir"]}">'
                        f'{escape(run["text"])}</bdi> · {self.text(run["domains"][0])}</dt>'
                        f'<dd>{self.text(run["definition"])}</dd></div>')
        if not entries:
            return ""
        return (f'<section class="print-glossary" {self.attrs}><h2>{self.label["offline.glossary"]}</h2>'
                f'<dl>{"".join(entries.values())}</dl></section>')

    def render(self):
        labels = self.label
        pages = [self.reader.read(row["id"], self.locale) for row in self.package["records"]]
        figures = [self.figure(page) for page in pages
                   if page["details"].get("representation", {}).get("kind") == "table"]
        sections = (f'<a href="#observations">{labels["offline.observations"]}</a>' if figures else "")
        directory = "".join(f'<li><a href="#{page["id"]}">{self.text(page["label"])}</a>'
                            + (f' · {self.text(page["domains"][0])}' if page["domains"] else "")
                            + '</li>' for page in pages)
        groups = "".join(self.group(page) for page in pages)
        notice = labels["offline.preview"] if self.reader.mode != "published" else labels["offline.controls"]
        if self.ui.fallback:
            actual = self.ui.lang
            name = self.autonym(actual) if actual in self.locales else f'<bdi>{actual}</bdi>'
            notice += f' {labels["reader.fallback"]} {name}'
        visuals = (f'<section><h2 id="observations" tabindex="-1">{labels["offline.observations"]}</h2>'
                   + "".join(figures) + '</section>' if figures else "")
        return f'''<!doctype html>
<html {self.attrs}>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{labels["offline.guide"]} · Open Knowledge</title>
<link rel="stylesheet" href="guide.css">
<body>
<a class="skip" href="#guide">{labels["reader.skip"]}</a>
<header><bdi lang="en" dir="ltr">Open Knowledge</bdi>{self.versions()}</header>
<main id="guide" tabindex="-1">
{self.selection()}
<div class="lead">
<section><h1>{labels["offline.guide"]}</h1>
<p>{labels["offline.intro"]}</p><a class="action" href="{self.file}">{labels["offline.open"]}</a>
<p class="notice">{notice}</p></section>{self.availability()}</div>
<nav class="jump" aria-label="{labels["reader.contents"]}">{sections}
<a href="#connections">{labels["reader.connections"]}</a>
<a href="#credits">{labels["offline.credits"]}</a></nav>
{visuals}
<section><h2 id="connections" tabindex="-1">{labels["reader.connections"]}</h2>
<ul class="directory">{directory}</ul>{groups}</section>
<footer><h2 id="credits" tabindex="-1">{labels["offline.credits"]}</h2>
{self.credits()}
<a href="catalog.json">{labels["offline.catalog"]}</a>
<a href="#guide">{labels["offline.top"]}</a></footer>
</main></body></html>
'''
