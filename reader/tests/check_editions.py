"""Optional M2/M6 rendered-language check on the two independent review lanes."""

import unittest

from playwright.sync_api import expect

from accessibility.browser import visible_parts
from accessibility.publication import catalog_checks, check_matrix, check_rendered, required_parts
from knowledge.formats import Invalid
from knowledge.reader import Reader
from reader.__main__ import SUPPORTED
from reader.tests.browser import DOCUMENT, Guest, build_files
from tests.support import fixture


def expected_view(row):
    """Predeclare this fixture's native reader controls and representations."""
    nav = ('subjects', 'network', 'paths', 'references')
    table = row.get('representation', {}).get('kind') == 'table'
    required = required_parts(navigation=nav, tables=['observations'] if table else [])
    selectors = {
        'title': '.article h1',
        'heading': '.passage > h2',
        'body': '.prose',
        'summary': '.answer p',
        'link': '.passage-tools a',
        **{'navigation/' + name + '/name': '#nav-' + name for name in nav},
    }
    required.update(('summary', 'link'))
    if table:
        selectors.update({
            'table/observations/caption': '.representation caption',
            'table/observations/headers': '.representation thead',
            'table/observations/data': '.representation tbody',
        })
    for i, _ in enumerate(row.get('hints', [])):
        key = f'hint/{i}'
        selectors[key] = f'#hint-{i} + p'
        required.add(key)
    if row.get('criterion'):
        required.add('criterion')
        selectors['criterion'] = '.article > .scope'
    return required, selectors


class Editions(Guest):
    def test_all_depths_both_languages_and_real_missing_preview(self):
        summary = catalog_checks(self.package)
        self.assertTrue(summary['catalogReadyForRenderedChecks'])
        self.assertEqual(summary['required'], list(SUPPORTED))
        self.assertEqual(summary['depths'], 19)
        reference = Reader(self.package)
        inventory = {}
        observations = {}
        for lang in SUPPORTED:
            p = self.open(locale=lang, mobile=lang == 'pt-BR', storage='refused', reduced=True)
            for row in self.package['records']:
                for level in row.get('levels', []):
                    path = row['id'] + '/' + level['id']
                    with self.subTest(lang=lang, path=path):
                        required, selectors = expected_view(row)
                        inventory[path] = required
                        p.goto(DOCUMENT + '?lang=' + lang + '#' + path)
                        self.focused(p, path)
                        expected = reference.read(path, lang)
                        choice = p.locator('#language')
                        name = self.package['locales'][lang]['name']
                        if lang == 'pt-BR':
                            visible = p.locator('.tools .short-language')
                            expect(visible).to_be_visible()
                            expect(visible).to_have_text(name)
                        else:
                            expect(choice).to_be_visible()
                            expect(choice.locator('option:checked')).to_have_text(name)
                        for hint in p.locator('.hints summary').all():
                            hint.click()
                        parts = visible_parts(p.locator('#app'), selectors)
                        self.assertEqual(parts['title']['text'], expected['label']['text'])
                        self.assertEqual(parts['heading']['text'], expected['levels'][0]['label']['text'])
                        self.assertEqual(parts['summary']['text'], expected['summary']['text'])
                        # Read the actual words, including each inline term once.
                        text = p.locator('.prose').evaluate("""p => {
                          const copy = p.cloneNode(true);
                          copy.querySelectorAll('.sr,.definition').forEach(el => el.remove());
                          return copy.textContent;
                        }""")
                        runs = expected['levels'][0]['body']
                        self.assertEqual(text, ''.join(r if isinstance(r, str) else r['text'] for r in runs))
                        observations[lang, path] = {
                            'selected': choice.input_value(), 'destination': p.evaluate('location.hash.slice(1)'),
                            'parts': parts,
                        }
                        self.layout(p)
            self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(check_matrix(self.package, inventory, observations), 38)
        # A missing *rendered* caption must fail even with complete input.
        table = 'learning-object:two-checks/predict'
        cells = observations['pt-BR', table]['parts']
        del cells['table/observations/caption']
        with self.assertRaisesRegex(Invalid, 'caption'):
            check_matrix(self.package, inventory, observations)
        # M1 intentionally includes a Portuguese-only question.
        data = fixture()
        self.assertFalse(catalog_checks(data)['catalogReadyForRenderedChecks'])
        path = 'question:seed-outline/sketch'
        p = self.open(path, files=build_files())
        required, selectors = expected_view(next(r for r in data['records'] if r['id'] == 'question:seed-outline'))
        actual = visible_parts(p.locator('#app'), selectors)
        expect(p.locator('.passage > .fallback').first).to_be_visible()
        with self.assertRaises(Invalid):
            check_rendered(required, actual, locale='en', selected=p.locator('#language').input_value(),
                           destination=path, actual_destination=p.evaluate('location.hash.slice(1)'))


if __name__ == '__main__':
    unittest.main()
