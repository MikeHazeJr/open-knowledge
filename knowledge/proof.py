"""A script-free proof and linked editions with optional browser focus repair."""

from collections import defaultdict
from html import escape as esc
from pathlib import Path

from .formats import Invalid, decode, encode
from .reader import Reader

STRINGS = decode(Path(__file__).with_name("proof_strings.json").read_bytes())

HEAD = """<!doctype html>
<html lang="LANGUAGE" dir="DIRECTION">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Open Knowledge · TITLE</title>
<style>
body { margin: auto; padding: 1rem; max-width: 45rem; font: 1.1rem/1.6 system-ui;
       background: #fffefa; color: #192d32; overflow-wrap: anywhere }
article { padding: 1.5rem 0; border-top: 1px solid #a4b3af }
h1,h2,h3 { line-height: 1.25 }
a,summary { color: #005955; text-decoration: underline; text-underline-offset: .15em }
:focus, body:not(:focus-within) :target { outline: .18rem solid #9d3900; outline-offset: .2rem }
:target { scroll-margin: 2rem }
details { display: inline-block; max-width: 100%; vertical-align: top }
summary { cursor: pointer }
details[open] { display: block; padding: 1rem; background: #e4f3ec }
.hint { position: absolute; height: 1px; width: 1px; overflow: hidden; clip-path: inset(50%) }
.alias:not(:target) { display: none }
.alias:focus { display: inline-block; width: .4rem; height: 1em; background: #9d3900 }
.versions { display: flex; flex-wrap: wrap; gap: .3rem 1rem; margin-block: .5rem 1.2rem; font-size: .95rem }
.versions a { display: inline-block; padding-block: .2rem }
small { font-size: .9rem; font-weight: 400; color: #405960 }
table { border-collapse: collapse; width: 100%; table-layout: fixed }
caption { text-align: start }
th,td { padding: .35rem; border: 1px solid #617676; text-align: start }
</style>
<body>
<header><h1 lang="en" dir="ltr">Open Knowledge</h1>"""


# Static code only. Do not interpolate catalog strings or store navigation data.
# Some engines restore the scroll offset on history traversal but leave focus
# on the body. Read the already resolved fragment, including for cached pages.
HISTORY_FOCUS = """<script>
(() => {
  function focusPassage() {
    const target = document.querySelector(':target');
    if (!target) return;
    target.focus({preventScroll: true});
    target.scrollIntoView({block: 'nearest'});
  }
  addEventListener('pageshow', event => {
    if (event.persisted || performance.getEntriesByType('navigation')[0]?.type === 'back_forward') {
      requestAnimationFrame(focusPassage);
    }
  });
  addEventListener('hashchange', focusPassage);
})();
</script>"""


def filename(lang, default):
    return "index.html" if lang == default else f"catalog-{lang}.html"


def editions(package, output):
    """One file per declared language. Internal links stay relative when mirrored."""
    reader = Reader(package, preview=True)
    output = Path(output)
    output.mkdir()
    # Keep the complete public-data model next to its lossy inspection views.
    (output / "catalog.json").write_bytes(encode(package))
    for lang in sorted(package["locales"]):
        html = _render(package, reader, lang, switch=True)
        (output / filename(lang, reader.default)).write_bytes(html.encode("utf-8"))


def render(package, locale=None):
    reader = Reader(package, preview=True)
    return _render(package, reader, locale or reader.default, switch=False)


def _render(package, reader, language, *, switch):
    locales = package["locales"]
    language = next((tag for tag in locales if tag.lower() == language.lower()), language)
    if language not in locales:
        raise Invalid("select a declared edition language")
    direction = locales[language]["dir"]
    # Only this inspection tool has a fixed set of controls. Authors can use any locale.
    control = language if language in STRINGS["title"] else language.split("-")[0]
    if control not in STRINGS["title"]:
        control = "en"
    ui = {key: esc(values[control]) for key, values in STRINGS.items()}
    ui_dir = "rtl" if control == "ar" else "ltr"
    ui_attr = f'lang="{control}" dir="{ui_dir}"'
    pages = {row["id"]: reader.read(row["id"], language) for row in package["records"]}
    returns = defaultdict(list)
    for page in pages.values():
        for level in page["levels"]:
            for term in level["body"]:
                if isinstance(term, dict) and "returnTo" in term:
                    returns[term["target"]].append((page, level, term))

    # Give each dive a document history entry so a previous link cannot keep
    # focus offscreen on Back. The numeric view hint is local to this build.
    # The permanent ID stays in the fragment, never in the request query.
    views = {path: number for number, path in enumerate(returns, start=1)}

    def attr(field):
        return f'lang="{field["lang"]}" dir="{field["dir"]}"'

    def autonym(lang):
        return f'<bdi lang="{lang}" dir="{locales[lang]["dir"]}">{esc(locales[lang]["name"])}</bdi>'

    def notice(field):
        if not field["fallback"]:
            return ""
        return f' <small class="fallback" {ui_attr}>({ui["fallback"]} {autonym(field["lang"])})</small>'

    def draft(field):
        if field["method"] in {"machine", "machine-assisted"} and field["review"] != "approved":
            return f' <small class="draft" {ui_attr}>({ui["draft"]})</small>'
        return ""

    def text(field):
        return f'<bdi {attr(field)}>{esc(field["text"])}</bdi>' + notice(field)

    def versions(path):
        if not switch:
            return ""
        label = ui["language"]
        items = [f'<div class="versions" role="group" aria-label="{label}" {ui_attr}>']
        for lang in sorted(locales):
            if lang == language:
                items.append(f'<span aria-current="true">{autonym(lang)}</span>')
            else:
                href = filename(lang, reader.default) + "#" + path
                items.append(f'<a href="{href}" hreflang="{lang}">{autonym(lang)}</a>')
        return "".join(items) + '</div>'

    def title(page):
        result = text(page["label"])
        if page["domains"]:
            result += " · " + text(page["domains"][0])
        return result

    def link(key):
        return f'<a href="#{key}">{title(pages[key])}</a>'

    def aliases(page, target):
        tail = target.removeprefix(page["id"])
        return "".join(
            f'<span class="alias" id="{alias}{tail}" tabindex="-1" '
            f'role="group" aria-labelledby="{target}"></span>'
            for alias in page["details"].get("aliases", [])
        )

    def occurrence(level, term):
        item = term.get("occurrence")
        if not item:
            return ""
        phrase = esc((item["before"] + term["text"] + item["after"]).strip())
        label = ui["occurrence"].format(number=item["number"], total=item["total"])
        return f' · <span {ui_attr}>{label}</span> · <bdi {attr(level)}>…{phrase}…</bdi>'

    def run_html(page, level, run):
        if isinstance(run, str):
            return esc(run)
        if "returnTo" not in run:
            return f'<bdi {attr(run)}>{esc(run["text"])}</bdi>'
        anchor = run["returnTo"]
        context = text(run["domains"][0])
        destination = f'?view={views[run["target"]]}#{run["target"]}'
        return (
            aliases(page, anchor)
            + f'<details><summary id="{anchor}">{esc(run["text"])}'
            + f'<span class="hint" {ui_attr}> {ui["definition"]} · {context}{occurrence(level, run)}</span></summary>'
            + f'<p>{text(run["definition"])}{draft(run["definition"])}</p>'
            + f'<a href="{destination}" {ui_attr}>{ui["explore"]} {title(run)}</a>'
            + versions(anchor) + '</details>'
        )

    def date(iso):
        value = "/".join(reversed(iso.split("-"))) if language == "pt-BR" else iso
        return f'<time dir="ltr" datetime="{iso}">{value}</time>'

    out = [HEAD.replace("LANGUAGE", language).replace("DIRECTION", direction).replace("TITLE", ui["title"])]
    append = out.append
    if reader.mode != "published":
        append(f'<p {ui_attr}><strong>{ui["preview"]}</strong></p>')
    if switch:
        append(f'<p {ui_attr}><a href="catalog.json" download>{ui["bundle"]}</a></p>')
    append(f'<p {ui_attr}>{ui["start"]}</p></header>')
    append(f'<nav aria-label="{ui["contents"]}" {ui_attr}><ol>')
    for key in pages:
        append(f'<li>{link(key)}</li>')
    append('</ol></nav><main>')
    for key, page in pages.items():
        detail = page["details"]
        append('<article>' + aliases(page, key))
        append(f'<h2 id="{key}" tabindex="-1">{title(page)}</h2>')
        append(versions(key))
        if page["lenses"]:
            append('<p><small>' + " · ".join(text(lens) for lens in page["lenses"]) + '</small></p>')
        append(f'<p>{text(page["summary"])}{draft(page["summary"])}</p>')
        for prop in ("scope", "criterion"):
            if prop in detail:
                append(f'<p {ui_attr}>{ui[prop]} · {text(detail[prop])}</p>')
        if "url" in detail:
            original = detail["sourceLocale"]
            append(f'<p {ui_attr}><a href="{esc(detail["url"])}" rel="noreferrer">{ui["source"]} '
                   f'<bdi lang="{original}">{esc(detail["publisher"])}</bdi></a> · '
                   f'{ui["checked"]} {date(detail["checked"])}</p>')
        rep = detail.get("representation", {})
        if rep.get("kind") == "table":
            append('<table><caption>' + text(rep["caption"]) + '</caption><thead><tr>')
            for header in rep["columns"]:
                append(f'<th scope="col">{text(header)}</th>')
            append('</tr></thead><tbody>')
            for row in rep["rows"]:
                append('<tr>' + "".join(f'<td dir="auto">{esc(cell)}</td>' for cell in row) + '</tr>')
            append('</tbody></table>')
        for level in page["levels"]:
            path = level["target"]
            append(aliases(page, path))
            append(f'<h3 id="{path}" tabindex="-1">{text(level["label"])}</h3>')
            append(f'<div {attr(level)}>' + "".join(run_html(page, level, run) for run in level["body"])
                   + notice(level) + draft(level) + '</div>')
            for parent, previous, term in returns[path]:
                append(f'<p {ui_attr}><a href="#{term["returnTo"]}">{ui["return"]} '
                       f'<bdi {attr(previous)}>{esc(term["text"])}</bdi> {ui["in"]} '
                       f'{text(parent["label"])} · {text(previous["label"])}{occurrence(previous, term)}</a></p>')
            append(versions(path))
        for hint in detail.get("hints", []):
            append(f'<p {ui_attr}>{ui["hint"]} · {text(hint)}</p>')
        for field in ("steps", "about", "uses", "objective", "claims"):
            if field in detail:
                keys = [detail[field]] if field == "objective" else detail[field]
                append(f'<p {ui_attr}>{ui[field]} · ' + " · ".join(link(k) for k in keys) + '</p>')
        for edge in page["links"]:
            first = link(edge["from"])
            last = link(edge["to"])
            kind = text(edge["label"])
            if edge.get("advisory"):
                kind += f' ({ui["advice"]})'
            if "stance" in edge:
                original = pages[edge["to"]]["details"]["sourceLocale"]
                kind += f' · {ui[edge["stance"]]} · <bdi lang="{original}">{esc(edge["locator"])}</bdi>'
            arrow = "←" if ui_dir == "rtl" else "→"
            append(f'<p {ui_attr}>{first} {arrow} {kind} {arrow} {last}. {text(edge["why"])}</p>')
        append('</article>')
    append('</main>')
    if switch:
        append(HISTORY_FOCUS)
    append('</body></html>\n')
    return "\n".join(out)
