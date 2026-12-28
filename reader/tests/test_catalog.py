"""Check browser-side selection and discovery against the actual v1 reader."""

import base64
import unittest

from knowledge.reader import Reader
from tests.support import synthetic_public, fixture, record
from tests.test_reader import targets

from reader.tests.browser import Browser, LANE


class Catalog(Browser):
    def setUp(self):
        self.context = self.browser.new_context(offline=True)
        self.addCleanup(self.context.close)
        self.tab = self.new_page(self.context)
        for module in ('routes', 'search', 'activity'):
            body = base64.b64encode((LANE / f'{module}.mjs').read_bytes() + f'\n//# sourceURL={module}.mjs'.encode()).decode()
            self.tab.evaluate('async url => Object.assign(window, await import(url)) && true',
                              'data:text/javascript;base64,' + body)

    def load(self, package):
        self.tab.evaluate("""data => {
          window.catalog = atlasCatalog(data);
          window.find = atlasSearch(catalog).search;
        }""", package)

    def test_every_resolved_guest_target_and_neighbor_matches_reference(self):
        data = synthetic_public()
        self.load(data)
        reference = Reader(data)
        paths = [p for p, _ in targets(data)]
        for locale in [*data['locales'], 'PT-br', 'pt-PT', 'es-MX', 'ar-EG', 'zh-Hant-TW']:
            pages = self.tab.evaluate("""([paths, locale]) => {
              const view = catalog.view(locale);
              return paths.map(path => [
                view.read('#' + path), view.neighborhood(path, 0, 1), view.neighborhood(path, 1, 3),
              ]);
            }""", [paths, locale])
            for path, (page, first, more) in zip(paths, pages, strict=True):
                with self.subTest(path=path, locale=locale):
                    self.assertEqual(page, reference.read(path, locale))
                    self.assertEqual(first, reference.neighborhood(path, locale, limit=1))
                    self.assertEqual(more, reference.neighborhood(path, locale, offset=1, limit=3))

    def test_unicode_homonyms_mixed_scripts_and_matching_depth(self):
        data = fixture()
        self.load(data)

        def search(query='', tag='en', **filters):
            return self.tab.evaluate("""([query, tag, filters]) =>
                find(catalog.view(tag), {query, ...filters}).map(hit => hit.target)
            """, [query, tag, filters])

        roots = ['concept:plant-root', 'concept:polynomial-root']
        for query, lang in [('root', 'en'), ('RAI\u0301Z', 'es-MX'), ('raiz', 'pt-BR'),
                            ('جذر', 'ar'), ('root جذر', 'en')]:
            with self.subTest(query=query, lang=lang):
                self.assertEqual(search(query, lang)[:2], roots)
        self.assertEqual(search('root جذر', 'ar', subject='math-reasoning', kind='concept'), roots[1:])
        self.assertEqual(search('botanical-root')[0], roots[0])
        self.assertEqual(search('#seed-leaf/inside')[0], 'concept:cotyledon/inside')
        self.assertEqual(search('Which is which?')[0], 'question:first-leaves/compare')
        self.assertEqual(search('germinacao', 'pt-BR')[0], 'learning-object:seedling-stages')
        self.assertEqual(search('folha embrionaria', 'pt-BR')[0], 'concept:cotyledon')
        self.assertEqual(search('cotile\u0301done')[0], 'concept:cotyledon')
        self.assertEqual(search('What is a root?')[:2], roots)
        self.assertEqual(search('x − 3', 'ar')[0].split('/')[0], 'question:which-root')
        self.assertEqual(search(kind='source', subject='math-reasoning', format='pdf'), ['source:utah-roots', 'source:embrapa-hortalicas'])
        self.assertEqual(search('root', kind='source', subject='plants'), ['source:oregon'])
        self.assertEqual(search(kind='source', language='pt-BR'), ['source:embrapa-hortalicas'])
        self.assertEqual(search('Embrapa', format='pdf'), ['source:embrapa-hortalicas'])
        self.assertEqual(search(format='table'), ['learning-object:two-checks'])
        self.assertFalse(search('no-matching-thing'))

    def test_accentful_distinctions_priority_and_stale_preview(self):
        data = fixture()
        root = record(data, 'concept:plant-root')
        other = record(data, 'concept:polynomial-root')
        root['vocabulary']['pt-BR'] += ['avó', 'pôr']
        other['vocabulary']['pt-BR'] += ['avô', 'por']
        root['editorial']['revision'] += 1
        for item in data['translations']:
            if item['target'] == root['id'] and item['locale'] == 'pt-BR':
                item['sourceRevision'] += 1
        reference = Reader(data, preview=True)
        self.load(data)
        for word in ('avó', 'avô', 'avo', 'por'):
            actual = self.tab.evaluate("word => find(catalog.view('pt-BR'), {query: word, kind: 'concept'}).map(h=>h.id)", word)
            expected = [hit['id'] for hit in reference.meanings(word, 'pt-BR')]
            self.assertEqual(actual[:len(expected)], expected)
            if word in ('avó', 'avô'):
                self.assertEqual(actual, expected)
        page = self.tab.evaluate("() => catalog.view('ar').read('botanical-root')")
        self.assertEqual(page, reference.read('botanical-root', 'ar'))
        self.assertTrue(page['label']['fallback'])
        self.assertEqual(self.tab.evaluate("""() =>
            find(catalog.view('ar'), {query:'جذر النبات', kind:'concept'}).map(h=>h.id)"""), [])

    def test_invalid_routes_and_pagination(self):
        self.load(fixture())
        self.assertTrue(self.tab.evaluate("""() => {
            const view = catalog.view('en');
            return ['', 'missing', 'root', 'seed-leaf/', 'seed-leaf/other', 'seed-leaf/inside/x',
                    'seed-leaf/inside/x/y', 'source:nist/other', 'constructor'].every(path => {
              try { view.read(path); return false; } catch (e) { return e instanceof RangeError; }
            }) && [[0, 0], [-1, 1], [true, 1], [0, 2.5]].every(args => {
              try { view.neighborhood('seed-leaf', ...args); return false; }
              catch (e) { return e instanceof RangeError; }
            });
        }"""))

    def test_optional_activity_receives_its_own_resolved_pages_and_exact_term(self):
        self.load(fixture())
        result = self.tab.evaluate("""() => {
          const lang = 'pt-BR';
          const view = catalog.view(lang);
          const calls = [];
          const opened = [];
          const container = document.createElement('div');
          const go = (destination, options) => calls.push([destination, options]);
          let destroyed = 0;
          function mount(host, {page, locale, skill, project, onNavigate}) {
            opened.push([page.target, locale, skill.id, project?.id || null]);
            page.label.text = 'Synthetic change inside the component';
            host.textContent = page.label.text;
            const term = page.levels[0].body.find(run => run.returnTo);
            if (term) onNavigate(term.target, {returnTo: term.returnTo});
            else onNavigate(skill.target, {returnTo: page.target});
            return {destroy() { destroyed++; throw new Error('simulated teardown failure'); }};
          }
          for (const path of ['learning-object:two-checks/predict', 'learning-object:seedling-stages/compare']) {
            const page = view.read(path);
            const title = page.label.text;
            const dispose = attachActivity(mount, container, page, {catalog, view, lang, go});
            dispose();
            if (container.children.length || container.textContent || page.label.text !== title)
              throw new Error('component leaked changes');
          }
          return {calls, opened, destroyed};
        }""")
        self.assertEqual(result['destroyed'], 2)
        self.assertEqual(result['opened'][0], [
            'learning-object:two-checks/predict', 'pt-BR', 'skill:bound-an-event', 'project:leaf-story'])
        self.assertEqual(result['calls'], [
            ['skill:bound-an-event', {'origin': {'id': 'learning-object:two-checks/predict'}}],
            ['concept:true-leaf/distinguish', {'returnTo': 'learning-object:seedling-stages/compare/folha'}],
        ])


if __name__ == '__main__':
    unittest.main()
