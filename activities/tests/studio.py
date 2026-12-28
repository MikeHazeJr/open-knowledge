"""Optional, in-memory M4 and M5 integration test with an already built M5 checkout."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess

from playwright.sync_api import expect, sync_playwright

from knowledge.bundle import load
from knowledge.reader import Reader

ACTIVITIES = Path(__file__).resolve().parents[1]
ORIGIN = "https://local.test/preview/"
PROJECT = "project:leaf-story"
TARGETS = ("learning-object:two-notes/reason", "learning-object:two-checks/predict")

# This temporary host owns the two imports and uses M5's normal generated
# fixture. Only a boolean change check leaves the private session.
HOST = """
import fixture from './dist/fixture.json'
import {indexPassages} from './passages.mjs'
import {createSession} from './session.mjs'
import {mountStudio} from './studio.mjs'
import {mountActivity} from 'm4'
const editions = new Map(Object.entries(fixture).map(([lang, view]) => [lang, indexPassages(view.pages)]))
window.attach = ({page, skill, project, locale}) => {
  const session = createSession()
  const saved = JSON.stringify(session.snapshot())
  const studio = mountStudio({
    editions, session, initial: {target: page.target, locale},
    readerHref: (target, tag) => './reader/' + fixture[tag].file + '#' + target,
    open: () => false,
  })
  const root = document.createElement('section')
  root.id = 'activity'
  document.querySelector('#studio').before(root)
  const view = mountActivity(root, {
    page, locale, skill, project,
    onNavigate(target, {returnTo}) {
      if (target !== project.id || returnTo !== page.target || !window.unchanged()) {
        throw new Error('Unexpected guest handoff')
      }
      location.assign('./reader/' + fixture[locale].file + '#' + target)
    },
    onProject(...args) {
      window.delivery = args
      return studio.onProject(...args)
    },
  })
  window.unchanged = () => saved === JSON.stringify(session.snapshot())
  window.move = () => studio.passage({target:'concept:true-leaf/distinguish', locale, reason:'context'})
  return view.focus()
}
"""


def host(studio):
    build = studio / "dist" / "preview"
    script = subprocess.run([
        str(studio / "node_modules" / ".bin" / "esbuild"), "--bundle", "--format=iife",
        "--target=es2022", "--legal-comments=inline", "--alias:m4=" + str(ACTIVITIES / "index.mjs"),
    ], cwd=studio, input=HOST.encode(), check=True, stdout=subprocess.PIPE)
    files = {"studio.js": (script.stdout, "text/javascript")}
    for name, kind in [("index.html", "text/html"), ("style.css", "text/css"),
                       ("reader/index.html", "text/html"), ("reader/catalog-pt-BR.html", "text/html"),
                       ("interval.svg", "image/svg+xml"), ("roots.svg", "image/svg+xml")]:
        data = (build / name).read_bytes()
        if name == "style.css":
            data += b"\n" + (ACTIVITIES / "activities.css").read_bytes()
        files[name] = data, kind
    return files


def check(browser, files, reader, target, lang):
    errors = []
    context = browser.new_context(offline=True, service_workers="block", reduced_motion="reduce",
                                  viewport={"width": 375, "height": 740})

    def respond(route):
        key = route.request.url.removeprefix(ORIGIN)
        if key not in files or route.request.method != "GET":
            errors.append("Unexpected request")
            route.abort()
            return
        data, mime = files[key]
        route.fulfill(body=data, content_type=mime + ";charset=utf-8")

    try:
        context.route("**/*", respond)
        page = context.new_page()
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(ORIGIN + "index.html")
        project = reader.read(PROJECT, lang)
        focused = page.evaluate("args => attach(args)", {
            "page": reader.read(target, lang), "skill": reader.read("skill:bound-an-event", lang),
            "project": project, "locale": lang,
        })
        if not focused:
            raise AssertionError("Could not focus the activity")
        link = page.locator("#activity [data-project]")
        link.press("Enter")
        dialog = page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        expect(dialog.locator("input[required]")).to_be_focused()
        expect(dialog.locator(".links bdi")).to_have_text([PROJECT, target])
        if page.evaluate("delivery") != [PROJECT, {"returnTo": target}] or not page.evaluate("unchanged()"):
            raise AssertionError("Unexpected project data or save")
        page.keyboard.press("Escape")
        expect(link).to_be_focused()
        expect(dialog).to_have_count(0)
        if not page.evaluate("unchanged() && move()"):
            raise AssertionError("Unexpected studio state after cancellation")
        link.press("Enter")
        file = "index.html" if lang == "en" else "catalog-pt-BR.html"
        expect(page).to_have_url(ORIGIN + "reader/" + file + "#" + PROJECT)
        expect(dialog).to_have_count(0)
        expect(page.locator(":focus")).to_have_id(PROJECT)
        expect(page.locator(":focus")).to_contain_text(project["label"]["text"])
        expect(page.locator('[id="project:leaf-story/make"]')).to_be_visible()
        if not page.evaluate("!localStorage.length && !sessionStorage.length") or context.cookies() or errors:
            raise AssertionError("Unexpected browser state or error")
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("studio", type=Path, help="trusted, already built M5 studio directory")
    args = parser.parse_args()
    files = host(args.studio.resolve())
    reader = Reader(load(), preview=True)
    with sync_playwright() as runner:
        executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
        browser = runner.chromium.launch(executable_path=executable, headless=True)
        try:
            for lang in ("en", "pt-BR"):
                for target in TARGETS:
                    check(browser, files, reader, target, lang)
                    print(f"{lang} · {target} · opened, cancelled and fell back on a later refusal")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
