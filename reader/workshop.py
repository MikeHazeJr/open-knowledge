"""Build a private string-workshop inspection for the fixed, unapproved M3 pilot."""

import argparse
from hashlib import sha256
from html import escape
from pathlib import Path
import re
import subprocess

from knowledge import bundle, proof
from knowledge.formats import Invalid, decode, encode
from knowledge.reader import Reader
from reader.__main__ import HERE, SUPPORTED, atlas_script, shell, source, studio_script

PILOT = HERE.parent / "content/pilot"
ACTIVITIES = HERE.parent / "activities"
PILOT_SHA256 = "b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0"
PAIR = {
    "string-lesson.mjs": "2be2ee4e0fb481fdf791948db0f1294b4a351d826db69d90746e5154ee813ba1",
    "simulations.mjs": "1db7a29c3f8f14b4b4d756203f8556241276de31421a78c23ee4b8fb675608c7",
    "figures.mjs": "88d5bb673672d95a4ecadd6b43eae961a0098cb0033b29ac49abd7fed5cfe45b",
}
STORY = ("question:higher-note", "concept:harmonic-series")
START = "question:higher-note/change"


def passages(reader, lang):
    """Permanent return addresses from the same resolved body as the reader."""
    labels = {}
    for target in STORY:
        page = reader.read(target, lang)
        labels[target] = page["label"]["text"]
        for level in page["levels"]:
            labels[level["target"]] = level["label"]["text"]
            for term in level["body"]:
                if isinstance(term, dict) and "returnTo" in term:
                    labels[term["returnTo"]] = term["text"]
    return labels


def static_lesson(lang, other, labels, words, card, style):
    """A fragment selects a return link. No script or trial state is needed."""
    filename = proof.filename(lang, "en")
    returns = []
    for path, label in labels.items():
        default = ' class="start"' if path == START else ''
        returns.append(
            f'<nav tabindex="-1" id="{path}"{default}>'
            f'<a href="{filename}#{path}">{escape(words["reader.returnTerm"])} {escape(label)}</a>'
            f'<a lang="{other}" hreflang="{other}" href="string-{other}.html#{path}">'
            f'{"English" if other == "en" else "Português do Brasil"}</a></nav>'
        )
    title = escape(words["reader.workshopText"])
    notice = escape(words["reader.pilotDraft"] if lang == "en" else words["reader.machine"])
    lesson = card["card"].replace("<details data-description>", "<details data-description open>")
    return f'''<!doctype html>
<html lang="{lang}" dir="ltr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title} · Open Knowledge</title>
<style>{style}</style>
<body class="shell workshop string-text"><main>
<h1>{title}</h1>
<div class="source-choices">{"".join(returns)}</div>
<p class="notice">{notice}</p>
{card["tables"]}
{lesson}
</main></body></html>
'''


def add_links(proof_html, lang, other, labels, words):
    """Keep the proof's language choices, term links and exact focus targets."""
    alternate = proof.filename(other, "en")
    for path in labels:
        marker = f'href="{alternate}#{path}"'
        if proof_html.count(marker) != 1:
            raise Invalid("review the pilot text edition's passage navigation")
        start = proof_html.index(marker)
        end = proof_html.index("</div>", start) + len("</div>")
        link = (f'<a class="string-link" href="string-{lang}.html#{path}">'
                f'{escape(words["reader.workshopText"])}</a>')
        proof_html = proof_html[:end] + link + proof_html[end:]
    return proof_html


def entrance(paths, words):
    """Without JavaScript, a workshop bookmark still selects its source passage."""
    options = []
    for path in paths:
        default = ' class="start"' if path == START else ''
        links = "".join(
            f'<p lang="{lang}"><a hreflang="{lang}" href="text/string-{lang}.html#{path}">'
            f'{escape(words[lang]["reader.workshopText"])}</a></p>' for lang in SUPPORTED)
        options.append(f'<div id="~workshop/{path}"{default}>{links}</div>')
    return f'<div class="source-choices">{"".join(options)}</div>'


def build(output, *, studio=False):
    if output.exists():
        raise FileExistsError
    package = bundle.load(PILOT)
    catalog = bundle.export(package)
    if package["mode"] != "draft" or sha256(catalog).hexdigest() != PILOT_SHA256:
        raise Invalid("recheck the pilot before binding another revision")
    for name, expected in PAIR.items():
        if sha256((ACTIVITIES / name).read_bytes()).hexdigest() != expected:
            raise Invalid("recheck the paired workshop lesson, model and figures")
    reader = Reader(package, preview=True)
    labels = {lang: passages(reader, lang) for lang in SUPPORTED}
    paths = list(labels["en"])
    if labels["en"].keys() != labels["pt-BR"].keys() or START not in paths:
        raise Invalid("reconcile the two sets of return addresses")
    cards = decode(subprocess.check_output(["node", str(HERE / "string-cards.mjs")],
                                           stderr=subprocess.PIPE))
    if set(cards) != set(SUPPORTED):
        raise Invalid("expected both workshop editions")
    style = source("style.css") + (ACTIVITIES / "activities.css").read_text(encoding="utf-8") + source("workshop.css")
    # These same import-free M4 controllers power the standalone workshop.
    modules = [(ACTIVITIES / name).read_text(encoding="utf-8") for name in ("simulations.mjs", "player.mjs")]
    script = atlas_script() + "\n".join([*modules, source("workshop.mjs")])
    # Only this fixed inspection may start the draft adapter. Use the normal
    # Studio bundle and the activity stylesheet already present above.
    guest, notices = studio_script() if studio else ("", None)
    options = "optionalStudio()" if studio else "undefined"
    script += guest + f"\nlaunchAtlas({options}, stringWorkshop());\n"
    templates = [f'<script type="application/json" id="string-passages">{encode(paths).decode()}</script>']
    lessons = {}
    words = {}
    for lang, other in zip(SUPPORTED, reversed(SUPPORTED)):
        card = cards[lang]
        if any(re.search(r"<(?:script|/template)\b", markup, re.I) for markup in card.values()):
            raise Invalid("unexpected workshop template")
        words[lang] = decode((HERE / "i18n" / f"{lang}.json").read_bytes())
        templates.append(f'<template id="string-{lang}">{card["card"]}</template>')
        lessons[lang] = static_lesson(lang, other, labels[lang], words[lang], card, style)
    html = shell(catalog, script, style, templates="\n".join(templates), text_links=entrance(paths, words))
    output.mkdir(parents=True)
    text = output / "text"
    proof.editions(package, text)
    for lang, other in zip(SUPPORTED, reversed(SUPPORTED)):
        path = text / proof.filename(lang, "en")
        linked = add_links(path.read_text(encoding="utf-8"), lang, other, labels[lang], words[lang])
        path.write_text(linked, encoding="utf-8")
        (text / f"string-{lang}.html").write_text(lessons[lang], encoding="utf-8")
    if notices is not None:
        (output / "third-party-notices.txt").write_bytes(notices)
    (output / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for private inspection only")
    parser.add_argument("--studio", action="store_true",
                        help="include the reader's local Studio after npm --prefix studio run build")
    args = parser.parse_args()
    try:
        build(args.output, studio=args.studio)
    except FileExistsError:
        parser.error("choose a new output directory")
    except (ValueError, OSError, subprocess.CalledProcessError):
        hint = ". For --studio run npm --prefix studio run build first" if args.studio else ""
        parser.error("check the pinned pilot, workshop, Node runtime and output location" + hint)
    print("Private inspection only · unreviewed pilot and string workshop · no distribution")


if __name__ == "__main__":
    main()
