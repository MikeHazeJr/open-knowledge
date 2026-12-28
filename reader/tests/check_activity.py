"""Optional M2/M4 contract exercise with an inspected local activities directory."""

import argparse
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect

from reader.__main__ import MODULES, SUPPORTED
from reader.tests.browser import Browser, LANE, ROOT, DOCUMENT, MIRROR, build_files


class WithActivity(Browser):
    directory = ROOT / 'activities'

    def test_resolved_host_prompt_table_localization_project_and_return(self):
        # A dedicated offline module harness. The distribution build never
        # loads modules from this path or enables extra scripts.
        html = build_files()['index.html'].decode()
        data = re.findall('<script type="application/json".*?</script>', html, re.S)
        self.assertEqual(len(data), 3)
        files = {
            'index.html': ('<!doctype html><meta charset="utf-8">'
                           '<meta name="viewport" content="width=device-width,initial-scale=1">'
                           '<link rel="icon" href="data:,">'
                           '<link rel="stylesheet" href="style.css">'
                           '<link rel="stylesheet" href="activities/activities.css">'
                           '<div id="app"></div><div id="announce" class="sr" role="status"></div>'
                           + ''.join(data) + '<script type="module" src="host.mjs"></script>').encode(),
            'style.css': (LANE / 'style.css').read_bytes(),
            'host.mjs': ("import { mountActivity } from './activities/index.mjs';\n"
                         + '\n'.join((LANE / (name + '.mjs')).read_text() for name in MODULES)
                         + '\nlaunchAtlas({mountActivity});').encode(),
        }
        for name in ['activities.css', 'index.mjs', 'html.mjs', 'objects.mjs', 'strings.mjs', 'interval.mjs']:
            files['activities/' + name] = (self.directory / name).read_bytes()
        unexpected = []
        errors = []

        def serve(route):
            url = route.request.url
            path = urlsplit(url).path.removeprefix('/portable/edition/')
            if not url.startswith(MIRROR) or path not in files:
                unexpected.append(url)
                route.abort()
                return
            content = {'.html': 'text/html', '.css': 'text/css', '.mjs': 'text/javascript'}[Path(path).suffix]
            route.fulfill(body=files[path], content_type=content + ';charset=utf-8')

        context = self.browser.new_context(offline=True, viewport={'width': 390, 'height': 844},
                                           is_mobile=True, has_touch=True, service_workers='block')
        self.addCleanup(context.close)
        p = context.new_page()
        p.set_default_timeout(6000)
        p.route('**/*', serve)
        p.on('pageerror', lambda error: errors.append(error.message))
        p.goto(DOCUMENT + '#learning-object:two-checks/predict')
        self.assertEqual(p.evaluate("JSON.parse(document.getElementById('languages').textContent)"),
                         list(SUPPORTED))
        p.locator('#activity-panel').tap()
        expect(p.locator('#activity .ok-objective a')).to_have_attribute('data-target', 'skill:bound-an-event')
        cells = p.locator('#activity tbody :is(th,td)')
        self.assertEqual(cells.all_inner_texts(), ['4', '2', '0', '6', '2', '1'])
        p.locator('#language').select_option('pt-BR')
        expect(p.locator('#activity .ok-activity')).to_have_attribute('lang', 'pt-BR')
        expect(p.locator('#activity thead th bdi')).to_have_text(
            ['Dia', 'Cotilédones visíveis', 'Folhas verdadeiras visíveis'])
        self.layout(p)
        p.locator('#activity [data-project]').tap()
        self.focused(p, 'project:leaf-story')
        expect(p.locator('#activity')).to_have_count(0)
        p.go_back()
        expect(p.locator('#activity :focus')).to_have_attribute('data-passage', 'learning-object:two-checks/predict')
        anchor = 'learning-object:seedling-stages/compare/folha'
        p.goto(DOCUMENT + '?lang=pt-BR#learning-object:seedling-stages/compare')
        p.locator('#activity-panel').tap()
        p.locator('#activity .ok-term summary').tap()
        p.locator('#activity .ok-term a').tap()
        self.focused(p, 'concept:true-leaf/distinguish')
        p.locator('#return-term').tap()
        expect(p.locator('#activity :focus')).to_have_attribute('data-passage', anchor)
        self.assertEqual(p.evaluate('location.hash'), '#' + anchor)
        p.locator('#language').select_option('en')
        expect(p.locator('#activity :focus')).to_have_attribute('data-passage', anchor)
        expect(p.locator('#activity .ok-prompt')).to_have_attribute('lang', 'pt-BR')
        expect(p.locator('#activity .ok-note').first).to_be_visible()
        self.layout(p)
        self.assertEqual(p.evaluate('localStorage.length + sessionStorage.length'), 0)
        self.assertEqual(unexpected, [])
        self.assertEqual(errors, [])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('activities', type=Path, nargs='?', default=WithActivity.directory)
    WithActivity.directory = parser.parse_args().activities
    unittest.main(argv=[sys.argv[0]])
