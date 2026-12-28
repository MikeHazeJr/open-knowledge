"""Optional M2/M6 rendered-language check on the two independent review lanes."""

import unittest

from accessibility.browser import enlarge, surface, visible_parts
from accessibility.publication import catalog_checks, check_matrix, check_rendered, required_parts
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader
from locales import LAUNCH, dictionaries
from reader.__main__ import SUPPORTED
from reader.tests.browser import DOCUMENT, LANE, Guest, build_files, expect
from tests.support import fixture


def expected_view(row, level):
    """Predeclare this fixture's native reader controls and representations."""
    nav = ['subjects', 'network', 'paths', 'references']
    table = row.get('representation', {}).get('kind') == 'table'
    terms = [run['anchor'] for run in level['body'][row['sourceLocale']]
             if isinstance(run, dict) and 'anchor' in run]
    hints = [str(i) for i in range(len(row.get('hints', [])))]
    required = required_parts(
        navigation=nav + ['dive-' + anchor for anchor in terms],
        tables=['observations'] if table else [], terms=terms, hints=hints,
        vocabulary=['synonyms'] if row.get('vocabulary') else [],
    )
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
        required.update(('navigation/read-rows/name', 'rowText'))
        selectors.update({
            'table/observations/caption': '.representation caption',
            'table/observations/headers': '.representation thead',
            'table/observations/data': '.representation tbody',
            'navigation/read-rows/name': '#read-rows',
            'rowText': '.table-rows',
        })
    for i in hints:
        selectors[f'hint/{i}/text'] = f'#hint-{i} + p'
    if row.get('vocabulary'):
        selectors['vocabulary/synonyms/text'] = '.synonyms'
    for anchor in terms:
        target = row['id'] + '/' + level['id'] + '/' + anchor
        selectors[f'term/{anchor}/name'] = f'[id="word-{target}"]'
    if row.get('criterion'):
        required.add('criterion')
        selectors['criterion'] = '.article > .scope'
    return required, selectors


class SharedControls(unittest.TestCase):
    def test_launch_languages_and_shared_visible_actions(self):
        self.assertEqual(tuple(LAUNCH), SUPPORTED)
        labels = dictionaries()
        for tag in ('en', 'pt-BR', 'ar', 'es'):
            local = decode((LANE / 'i18n' / (tag + '.json')).read_bytes())
            for action in ('skip', 'search', 'language', 'connections', 'explore', 'sources', 'zoomIn', 'zoomOut'):
                with self.subTest(tag=tag, action=action):
                    key = 'reader.' + action
                    self.assertEqual(local[key], labels[tag][key])


def marked(field):
    """A draft machine translation must also carry the visible review marker."""
    draft = field['method'].startswith('machine') and field['review'] != 'approved'
    return field['text'] + ('\u2060*' if draft else '')


class DepthChecks:
    def inspect_terms(self, p, runs, parts):
        # Opening a definition closes the previous one, so observe each
        # visible panel in turn. The inventory comes from the source body.
        for term in runs:
            if not isinstance(term, dict) or 'returnTo' not in term:
                continue
            target = term['returnTo']
            anchor = target.rsplit('/', 1)[1]
            self.assertEqual(parts[f'term/{anchor}/name']['text'], term['text'])
            toggle = p.locator(f'[id="{target}"]')
            toggle.press('Space')
            panel = p.locator(f'[id="meaning-{target}"]')
            expect(panel).to_be_visible()
            self.assertEqual(p.evaluate('location.hash.slice(1)'), target)
            name = f'term/{anchor}/definition'
            parts.update(visible_parts(panel, {
                name: '.meaning-text', f'navigation/dive-{anchor}/name': '.definition-actions a',
            }))
            self.assertEqual(parts[name]['text'], marked(term['definition']))
            expect(panel.locator('a')).to_have_attribute('data-route', term['target'])
            toggle.press('Escape')
            expect(panel).not_to_be_visible()

    def inspect_depths(self, reference):
        inventory = {}
        observations = {}
        for lang in SUPPORTED:
            p = self.open(locale=lang, mobile=lang == 'pt-BR', storage='refused', reduced=True)
            for row in self.package['records']:
                for level in row.get('levels', []):
                    path = row['id'] + '/' + level['id']
                    with self.subTest(lang=lang, path=path):
                        required, selectors = expected_view(row, level)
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
                        table = expected['details'].get('representation', {})
                        if table.get('kind') == 'table':
                            p.locator('#read-rows').click()
                            expect(p.locator('.table-rows li')).to_have_count(len(table['rows']))
                        parts = visible_parts(p.locator('#app'), selectors)
                        self.assertEqual(parts['title']['text'], marked(expected['label']))
                        self.assertEqual(parts['heading']['text'], marked(expected['levels'][0]['label']))
                        self.assertEqual(parts['summary']['text'], marked(expected['summary']))
                        if 'criterion' in expected['details']:
                            self.assertEqual(p.locator('.article > .scope .field').inner_text(),
                                             marked(expected['details']['criterion']))
                        synonyms = p.locator('.synonyms > .field > bdi')
                        self.assertEqual(synonyms.all_inner_texts(), [marked(item) for item in expected['vocabulary']])
                        for i, hint in enumerate(expected['details'].get('hints', [])):
                            self.assertEqual(parts[f'hint/{i}/text']['text'], marked(hint))
                        if table.get('kind') == 'table':
                            self.assertEqual(parts['table/observations/caption']['text'], marked(table['caption']))
                            columns = [marked(col) for col in table['columns']]
                            cells = [cell for row in table['rows'] for cell in row]
                            self.assertEqual(p.locator('.representation th').all_inner_texts(), columns)
                            self.assertEqual(p.locator('.representation td').all_inner_texts(), cells)
                            self.assertEqual(p.locator('.table-rows dt').all_inner_texts(), columns * len(table['rows']))
                            self.assertEqual(p.locator('.table-rows dd').all_inner_texts(), cells)
                        # Read the actual words, including each inline term once.
                        text = p.locator('.prose').evaluate("""p => {
                          const copy = p.cloneNode(true);
                          copy.querySelectorAll('.sr,.definition').forEach(el => el.remove());
                          return copy.textContent;
                        }""")
                        runs = expected['levels'][0]['body']
                        self.assertEqual(text, ''.join(r if isinstance(r, str) else r['text'] for r in runs))
                        destination = p.evaluate('location.hash.slice(1)')
                        self.inspect_terms(p, runs, parts)
                        observations[lang, path] = {
                            'selected': choice.input_value(), 'destination': destination, 'parts': parts,
                        }
                        self.layout(p)
            self.assertEqual(p.evaluate('storageAccess'), [])
        return inventory, observations


class Editions(DepthChecks, Guest):
    def test_skip_targets_with_enlarged_type_and_text_spacing(self):
        for lang in SUPPORTED:
            with self.subTest(lang=lang):
                p = self.open(locale=lang, width=320, mobile=True, reduced=True, storage='refused')
                for skip, target in [('skip', 'main'), ('skip-map', 'list-title')]:
                    if skip == 'skip-map':
                        p.goto(DOCUMENT + '?lang=' + lang + '#~map')
                    enlarge(p)
                    control = p.locator('#' + skip)
                    dimensions = 'el => [el.offsetWidth, el.offsetHeight]'
                    before = control.evaluate(dimensions)
                    expect(control).to_have_css('pointer-events', 'none')
                    self.tab_to(p, skip)
                    self.assertEqual(control.evaluate(dimensions), before)
                    expect(control).to_have_css('clip-path', 'none')
                    self.assertTrue(control.evaluate("""el => {
                      const r = el.getBoundingClientRect();
                      return document.elementFromPoint(r.x + r.width/2, r.y + r.height/2) === el;
                    }"""))
                    surface(p, focus=True, inline='.term')
                    p.keyboard.press('Enter')
                    expect(p.locator(':focus')).to_have_id(target)
                    self.layout(p)
                self.assertEqual(p.evaluate('storageAccess'), [])

    def test_all_depths_both_languages_and_real_missing_preview(self):
        summary = catalog_checks(self.package)
        self.assertTrue(summary['catalogReadyForRenderedChecks'])
        self.assertEqual(summary['required'], list(SUPPORTED))
        self.assertEqual(summary['depths'], 19)
        reference = Reader(self.package)
        inventory, observations = self.inspect_depths(reference)
        self.assertEqual(check_matrix(self.package, inventory, observations), 38)
        # A missing *rendered* caption must fail even with complete input.
        table = 'learning-object:two-checks/predict'
        cells = observations['pt-BR', table]['parts']
        caption = cells.pop('table/observations/caption')
        with self.assertRaisesRegex(Invalid, 'caption'):
            check_matrix(self.package, inventory, observations)
        cells['table/observations/caption'] = caption
        del observations['pt-BR', 'question:which-root/context']['parts']['term/algebra/definition']
        with self.assertRaisesRegex(Invalid, 'term/algebra/definition'):
            check_matrix(self.package, inventory, observations)
        # M1 intentionally includes a Portuguese-only question.
        data = fixture()
        self.assertFalse(catalog_checks(data)['catalogReadyForRenderedChecks'])
        path = 'question:seed-outline/sketch'
        p = self.open(path, files=build_files())
        row = next(r for r in data['records'] if r['id'] == 'question:seed-outline')
        required, selectors = expected_view(row, row['levels'][0])
        actual = visible_parts(p.locator('#app'), selectors)
        expect(p.locator('.passage > .fallback').first).to_be_visible()
        with self.assertRaises(Invalid):
            check_rendered(required, actual, locale='en', selected=p.locator('#language').input_value(),
                           destination=path, actual_destination=p.evaluate('location.hash.slice(1)'))


if __name__ == '__main__':
    unittest.main()
