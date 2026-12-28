"""Optional M2/M4 contract exercise with an inspected local activities directory."""

import argparse
import re
import sys
import unittest
from pathlib import Path

from reader.__main__ import MODULES, SUPPORTED
from reader.tests.browser import LocalMirror, LANE, ROOT, DOCUMENT, build_files, expect


def activity_files(html, directory):
    """Offline module harness only. The standalone build loads no extra scripts."""
    data = re.findall('<script type="application/json".*?</script>', html, re.S)
    if len(data) != 3:
        raise AssertionError("Expected exactly the catalog, messages and language list")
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
        files['activities/' + name] = (directory / name).read_bytes()
    return files


class WithActivity(LocalMirror):
    directory = ROOT / 'activities'

    def test_resolved_host_prompt_table_localization_project_and_return(self):
        files = activity_files(build_files()['index.html'].decode(), self.directory)
        p = self.open('learning-object:two-checks/predict', mobile=True, files=files)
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
        self.assertEqual(len(self.requests), len(files))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('activities', type=Path, nargs='?', default=WithActivity.directory)
    WithActivity.directory = parser.parse_args().activities
    unittest.main(argv=[sys.argv[0]])
