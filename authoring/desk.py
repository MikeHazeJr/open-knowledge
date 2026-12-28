"""Render a file-only workbench with static behavior and inert, escaped draft data."""

import base64
import hashlib
from pathlib import Path

from knowledge.formats import encode

from .common import today
from .library import TERMS_BY_ID, examples, exercise

HERE = Path(__file__).parent


def _hash(source):
    return base64.b64encode(hashlib.sha256(source.encode("utf-8")).digest()).decode("ascii")


def render(journal, locale="en", reviewer=None, include_examples=False):
    current = journal.current
    items = examples(today()) if include_examples else []
    model = {
        "draft": journal.checkout(), "state": current.state, "holds": current.holds,
        "sourcesAwaitingEvidence": current.unbound,
        "atlasHolds": current.atlas_holds,
        "version": len(journal.versions), "decided": len(current.decisions),
        "required": len(current.tasks), "duplicates": current.similar,
        "impact": journal.summary()["impact"],
        "coverage": current.coverage(),
        "terms": TERMS_BY_ID,
        "leads": [exercise(item) for item in items],
        "sheet": current.worksheet(reviewer, today()) if reviewer else None,
    }
    # No reviewer roster, journal entries or private notes in the generated document.
    data = encode(model).decode().translate({ord(c): f"\\u{ord(c):04x}" for c in "<>&\u2028\u2029"})
    css = (HERE / "desk.css").read_text(encoding="utf-8")
    js = (HERE / "desk.js").read_text(encoding="utf-8")
    title = "Mesa editorial" if locale == "pt-BR" else "Editorial desk"
    return f"""<!doctype html>
<html lang="{locale}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'sha256-{_hash(css)}'; script-src 'sha256-{_hash(js)}'">
<title>{title} · Open Knowledge</title>
<style>{css}</style></head>
<body><div id="app"></div>
<noscript lang="en">This private copy needs JavaScript. Use the offline authoring CLI for text-only access.</noscript>
<script type="application/json" id="model">{data}</script>
<script>{js}</script></body></html>
""".encode("utf-8")
