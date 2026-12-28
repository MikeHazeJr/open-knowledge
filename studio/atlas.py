"""Build only the local Atlas example or print proposed M2 hooks for review.

The shared reader sources, catalog gates and ordinary build remain unchanged.
"""

import argparse
import base64
import difflib
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from reader.__main__ import HERE as READER, build

HERE = Path(__file__).resolve().parent
DIST = HERE / "dist"
NOTIFY = """
  function notifyReader(reason) {
    if (!onReader) return;
    const frame = frames[position];
    const target = frame.page ? frame.path : null;
    try {
      onReader({
        menu: app.querySelector('.main-menu'), catalog, target, locale: locale.lang, reason,
        open(request) {
          if (request.locale !== locale.lang || view.read(request.target).target !== request.target) return false;
          go(request.target, {origin: target ? {id: target} : undefined});
          return true;
        },
        language: tag => setLanguage(tag, target),
      });
    } catch { /* optional private tools cannot block guest navigation */ }
  }
"""
HOOKS = {
    "app.mjs": (
        ("startAtlas({mountActivity}", "startAtlas({mountActivity, onReader}"),
        ("  function replace(path) {", NOTIFY + "\n  function replace(path, reason = 'context') {"),
        ("if (plain && frames[position].page) plain.hash = path;",
         "if (plain && frames[position].page) plain.hash = path;\n    if (frames[position].page) notifyReader(reason);"),
        ("paint({focusId: options.focusId});", "paint({focusId: options.focusId, reason: 'visit'});"),
        ("function paint({focusId, restore = false, cold = false}",
         "function paint({focusId, restore = false, cold = false, reason = 'context'}"),
        ("    window.scrollTo(0, restore ? frame.y || 0 : 0);",
         "    notifyReader(reason);\n    window.scrollTo(0, restore ? frame.y || 0 : 0);"),
    ),
    "entry.mjs": (
        ("    replace(id);", "    replace(id, open ? 'visit' : 'context');"),
    ),
}


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Reader changed. Review the integration points before rebuilding.")
    return text.replace(before, after)


def proposed_hooks():
    for name, changes in HOOKS.items():
        original = (READER / name).read_text(encoding="utf-8")
        changed = original
        for before, after in changes:
            changed = replace_once(changed, before, after)
        yield name, original, changed


def digest(script):
    return base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()


def integrated_example(output):
    """Exercise the proposed callbacks in a copy of the actual --example output."""
    guest = (DIST / "guest.js").read_text(encoding="utf-8")
    activity = (HERE.parent / "activities/activities.css").read_text(encoding="utf-8")
    if "</script" in guest.lower() or "</style" in activity.lower():
        raise ValueError("Unexpected executable or style boundary")
    with TemporaryDirectory(dir=DIST) as scratch:
        work = Path(scratch) / "atlas"
        build(work)  # M2's own validation and only its built-in unreviewed example.
        html = (work / "index.html").read_text(encoding="utf-8")
        start = '<script type="module">'
        original = html.split(start, 1)[1].split("</script>", 1)[0]
        script = original
        for _, before, after in proposed_hooks():
            script = replace_once(script, before, after)
        script = replace_once(script, "\nlaunchAtlas();\n",
                              "\nfunction optionalStudio() {\n  try {\n" + guest +
                              "\n    return StudioGuest.options();\n  } catch { return {}; }\n}\n"
                              "launchAtlas(optionalStudio());\n")
        html = replace_once(html, start + original + "</script>", start + script + "</script>")
        html = replace_once(html, "sha256-" + digest(original), "sha256-" + digest(script))
        html = replace_once(html, "</style>\n</head>", "\n" + activity + "</style>\n</head>")
        (work / "index.html").write_bytes(html.encode())
        (work / "third-party-notices.txt").write_bytes((DIST / "preview/third-party-notices.txt").read_bytes())
        # A fresh destination only. Never change an installed reader or an earlier inspection copy.
        shutil.copytree(work, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--example", metavar="NEW_DIRECTORY", type=Path)
    action.add_argument("--hooks", action="store_true", help="print the proposed M2 source diff only")
    args = parser.parse_args()
    if args.hooks:
        for name, original, changed in proposed_hooks():
            print("".join(difflib.unified_diff(
                original.splitlines(True), changed.splitlines(True), "a/reader/" + name, "b/reader/" + name,
            )), end="")
    else:
        try:
            integrated_example(args.example)
        except (OSError, ValueError):
            parser.error("build Studio first, verify the proposed hooks and use a fresh output directory")


if __name__ == "__main__":
    main()
