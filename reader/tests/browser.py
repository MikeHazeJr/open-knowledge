"""The project Chromium runner. The tests use no network or stored user profile."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Expect, sync_playwright

from knowledge.bundle import export
from knowledge.languages import _fields
from tests.support import synthetic_public

ROOT = Path(__file__).resolve().parents[2]
LANE = ROOT / 'reader'

# Match the shared browser suite's ceilings, without changing Playwright's
# global expectations for other suites. An assertion still fails on timeout.
expect = Expect()
expect.set_options(timeout=30_000)


class Browser(unittest.TestCase):
    engine = 'chromium'

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        default = shutil.which('chromium') if cls.engine == 'chromium' else None
        executable = os.environ.get(cls.engine.upper() + '_PATH', default) or None
        browser_type = getattr(playwright, cls.engine)
        cls.browser = browser_type.launch(executable_path=executable, headless=True, timeout=120000)
        cls.addClassCleanup(cls.browser.close)

    def new_page(self, context):
        context.set_default_timeout(60_000)
        return context.new_page()

    def set_offline(self, page, offline):
        page.context.set_offline(offline)
        # A delayed browser event can outlive set_offline. Listen to the
        # document without overriding navigator or polling via string eval.
        actual = page.evaluate("""offline => {
          if (navigator.onLine === !offline) return navigator.onLine;
          return new Promise(resolve => {
            const timer = setTimeout(() => resolve(navigator.onLine), 30000);
            addEventListener(offline ? 'offline' : 'online', () => {
              clearTimeout(timer);
              resolve(navigator.onLine);
            }, {once: true});
          });
        }""", offline)
        self.assertEqual(actual, not offline)

    def focused(self, page, key):
        active = page.locator(':focus')
        expect(active).to_have_id(key)
        expect(active).to_be_in_viewport(ratio=0.8)
        self.assertTrue(active.evaluate("""el => {
          let style = getComputedStyle(el)
          return style.outlineStyle !== 'none' || style.boxShadow !== 'none' ||
            getComputedStyle(el.parentElement).outlineStyle !== 'none'
        }"""), 'focus indicator missing for ' + key)

    def tab_to(self, page, target, limit=40, reverse=False):
        visits = []
        for _ in range(limit):
            key = page.evaluate("document.activeElement.id")
            if key == target:
                self.focused(page, target)
                return
            visits.append(key)
            page.keyboard.press('Shift+Tab' if reverse else 'Tab')
        self.fail(f'Could not reach {target} after {visits}')

    def layout(self, page):
        self.assertEqual(page.locator('#app').get_attribute('data-error'), None)
        self.assertEqual(page.evaluate("""() => {
          const ids = [...document.querySelectorAll('[id]')].map(el => el.id)
          return ids.filter((id, i) => ids.indexOf(id) !== i)
        }"""), [])
        self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url)
        self.assertEqual(page.locator('form [name],input[type=password],iframe').count(), 0)


ORIGIN = 'https://atlas.test'
MIRROR = ORIGIN + '/portable/edition/'
DOCUMENT = MIRROR + 'index.html'


def bilingual():
    """Complete synthetic maps with unmistakably fictional test tokens.

    Keep each term target and anchor intact. This tests *structural* coverage
    only. No generated translation, permission or approval leaves the tests.
    """
    data = synthetic_public()
    owners = {'catalog': data, **{row['id']: row for row in data['records']}}
    translations = {(item['target'], item['locale']) for item in data['translations']}
    for target, owner in owners.items():
        owner['editorial']['approval']['languageQualification'] = 'Fictional test only. No review.'
        source = owner['sourceLocale']
        for name, values in _fields(owner, target):
            for lang, token in [('en', 'Test phrase'), ('pt-BR', 'Frase de teste')]:
                if lang in values:
                    continue
                if name == 'body':
                    values[lang] = [token + ' ', *[
                        {**run, 'text': token} for run in values[source]
                        if isinstance(run, dict) and 'anchor' in run
                    ]]
                else:
                    values[lang] = [token] if name == 'vocabulary' else token
                if lang != source and (target, lang) not in translations:
                    mock = deepcopy(data['translations'][0])
                    mock.update(target=target, sourceLocale=source, locale=lang,
                                sourceRevision=owner['editorial']['revision'])
                    mock['editorial']['risk'] = owner['editorial']['risk']
                    data['translations'].append(mock)
                    translations.add((target, lang))
    return data


def build_files(package=None):
    """Run the real CLI. Synthetic published bytes exist in tests only."""
    with tempfile.TemporaryDirectory() as temp:
        output = Path(temp) / 'edition'
        if package is None:
            args = ['--example']
        else:
            source = Path(temp) / 'input.json'
            source.write_bytes(export(package))
            args = ['--catalog', source]
        subprocess.run([sys.executable, '-m', 'reader', output, *args], cwd=ROOT,
                       capture_output=True, check=True)
        return {path.relative_to(output).as_posix(): path.read_bytes()
                for path in output.rglob('*') if path.is_file()}


class LocalMirror(Browser):
    """Serve only the supplied in-memory files in an isolated context."""

    def open(self, path='', *, mobile=False, width=None, height=None, storage='absent', setup='', files=None,
             scripts=True, locale='', no_graph=False, offline=True, reduced=False, expected_error=None):
        context = self.browser.new_context(
            viewport={'width': width or (390 if mobile else 1366), 'height': height or (805 if mobile else 900)},
            offline=offline, is_mobile=mobile, has_touch=mobile, java_script_enabled=scripts,
            timezone_id='America/Sao_Paulo', locale='pt-BR', service_workers='block',
            reduced_motion='reduce' if reduced else 'no-preference')
        self.addCleanup(context.close)
        if storage == 'refused':
            context.add_init_script("""
                window.storageAccess = [];
                for (const key of ['localStorage','sessionStorage','indexedDB','caches']) {
                  Object.defineProperty(window, key, {get() {
                    storageAccess.push(key); throw new DOMException('storage denied', 'SecurityError');
                  }});
                }
            """)
        elif storage == 'corrupt':
            context.add_init_script("localStorage.setItem('open-knowledge.learner/1', '{invalid')")
        if setup:
            context.add_init_script(setup)
        if no_graph:
            context.add_init_script("Object.defineProperty(window, 'SVGSVGElement', {value:undefined})")
        page = self.new_page(context)
        errors = []
        page.on('pageerror', lambda error: errors.append(error.message))
        self.addCleanup(self.assertEqual, errors, [])
        requests = []
        unexpected = []
        source = files or self.files

        def respond(route):
            url = route.request.url
            name = urlsplit(url).path.removeprefix('/portable/edition/')
            if route.request.method != 'GET' or not url.startswith(MIRROR) or name not in source:
                unexpected.append(url)
                route.abort()
                return
            requests.append(url)
            types = {'.html': 'text/html', '.css': 'text/css', '.mjs': 'text/javascript', '.json': 'application/json'}
            route.fulfill(content_type=types[Path(name).suffix] + ';charset=utf-8', body=source[name])

        context.route('**/*', respond)
        self.addCleanup(self.assertEqual, unexpected, [])
        page.goto(DOCUMENT + ('?lang=' + locale if locale else '') + ('#' + path if path else ''))
        if scripts:
            expect(page.locator('#app')).not_to_have_attribute('aria-busy', 'true')
            self.assertEqual(page.locator('#app').get_attribute('data-error'), expected_error)
        self.requests = requests
        return page


class Guest(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.package = bilingual()
        cls.files = build_files(cls.package)
