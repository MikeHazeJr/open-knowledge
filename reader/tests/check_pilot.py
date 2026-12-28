"""Optional, in-memory M3 draft inspection using the integrated reader, M4 and M6."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from accessibility.browser import enlarge, surface, visible_parts
from accessibility.contracts import check_connections, routes
from accessibility.publication import catalog_checks, check_matrix, check_rendered, required_parts
from knowledge import bundle
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader
from reader.__main__ import SUPPORTED, document
from reader.tests.browser import DOCUMENT, ROOT, LocalMirror, expect
from reader.tests.check_activity import activity_files
from reader.tests.check_editions import DepthChecks, marked
from tests.support import record
from tests.test_reader import targets

PILOT = ROOT / 'content' / 'pilot'


def exposed_connections(page):
    """Read the list and open each map explanation without consulting the embedded catalog."""
    return page.locator('#connections').evaluate("""panel => {
      function visible(el) {
        if (!el?.checkVisibility({visibilityProperty: true, opacityProperty: true}) ||
            el.closest('[aria-hidden=true]')) throw Error('Hidden or absent relationship content');
        return el;
      }
      // Ignore the separate unreviewed-translation superscript here. The
      // marked strings are checked independently on both presentations.
      const text = bdi => visible(bdi).firstChild.nodeValue;
      function read(row, facts, wire) {
        const destination = facts.querySelector('.destination');
        const name = wire ? row.querySelector('strong > .field > bdi') :
          destination.querySelector(':scope > .field > bdi');
        const target = visible(wire ? row.querySelector('a') : destination).hash.slice(1);
        const label = (wire || facts.querySelector('.relation')).querySelector('.field > bdi');
        const why = facts.querySelector('p .field > bdi');
        const advice = facts.querySelector('.advice');
        const claim = facts.querySelector('.edge-claim');
        const locator = facts.querySelector('.evidence > bdi');
        const stance = facts.dataset.stance || null;
        if (stance) visible(facts.querySelector('.evidence > strong'));
        if (target !== visible(destination).hash.slice(1) || facts.querySelector('[data-fallback]'))
          throw Error('Wrong destination or fallback in explanation');
        return {
          from: facts.dataset.from, to: facts.dataset.to,
          type: row.dataset.edge, direction: row.dataset.direction, target,
          name: text(name), lang: name.lang, label: text(label),
          domains: [...destination.querySelectorAll('.context .field > bdi')].map(text),
          why: text(why), whyLang: why.lang, advisory: Boolean(advice && visible(advice)),
          claim: claim && visible(claim).hash.slice(1), stance, locator: locator && text(locator)
        };
      }
      const list = [...panel.querySelectorAll('.connection')].map(row =>
        read(row, row.querySelector(':scope > .facts')));
      const map = [...panel.querySelectorAll('.graph-card[data-edge]')].map(card => {
        const wire = visible(card.closest('.arm').querySelector(':scope > .wire-label'));
        wire.click();
        if (wire.getAttribute('aria-expanded') !== 'true') throw Error('Closed explanation');
        return read(card, panel.querySelector('#map-explanation .facts'), wire);
      });
      return [list, map];
    }""")


class Pilot(DepthChecks, LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.package = bundle.load(PILOT)
        cls.reference = Reader(cls.package, preview=True)
        # The guest CLI refuses drafts. For local DOM checks use a validated
        # example envelope in memory. Never alter a record, decision or right.
        if cls.reference.mode != 'draft':
            raise AssertionError('Reassess the pilot inspection before changing its mode')
        preview = bundle.export({**cls.package, 'mode': 'example'})
        if {**decode(preview), 'mode': 'draft'} != cls.package:
            raise AssertionError('Unexpected changes to the source catalog')
        cls.files = {'index.html': document(preview).encode()}

    def test_draft_stays_out_of_guest_build_and_rendering(self):
        with self.assertRaisesRegex(Invalid, 'unpublished'):
            Reader(self.package)
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'guest'
            result = subprocess.run([sys.executable, '-m', 'reader', '--catalog', PILOT, out],
                                    cwd=ROOT, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'validated published catalog', result.stderr)
            self.assertFalse(out.exists())
        raw = document(bundle.export(self.package)).encode()
        p = self.open(files={'index.html': raw}, expected_error='startup')
        expect(p.get_by_role('alert')).to_contain_text('The atlas could not open')
        report = catalog_checks(self.package)
        self.assertFalse(report['catalogReadyForRenderedChecks'])
        # Match the authored holds, without requiring any one right or
        # alphabetic cell to remain unresolved on the next pilot revision.
        self.assertEqual(report['rightsPending'], sorted(
            r['id'] for r in self.package['rights'] if r['license'] == 'pending'))
        cells = [[r['id'], f'rows/{i}/{j}', None, 'unlocalized']
                 for r in self.package['records']
                 for i, values in enumerate(r.get('representation', {}).get('rows', []))
                 for j, value in enumerate(values) if any(c.isalpha() for c in value)]
        self.assertEqual(report['depths'], 174)
        for lang in SUPPORTED:
            checks = report['languages'][lang]
            for edition in checks['editions']:
                if edition['state'] != 'approved':
                    self.assertIn(edition['target'].split('/')[0], checks['needsLanguageReview'])
            self.assertEqual(checks['checkEmbeddedText'], cells)
            self.assertEqual(checks['missing'] + checks['unavailable'] + checks['vocabularyFallback'], [])

    def test_both_languages_all_depths_and_definitions(self):
        inventory, observations = self.inspect_depths(self.reference)
        self.assertEqual(check_matrix(self.package, inventory, observations), 348)
        self.assertEqual(sum(name.endswith('/definition') for required in inventory.values()
                             for name in required), 150)
        # Authored feedback is its own passage on each pilot activity.
        self.assertEqual(sum(path.endswith('/feedback') for path in inventory), 11)
        missing = observations['pt-BR', 'learning-object:tone-data/feedback']['parts']
        del missing['body']
        with self.assertRaisesRegex(Invalid, 'tone-data/feedback.*body'):
            check_matrix(self.package, inventory, observations)

    def test_every_record_depth_term_and_alias_in_one_document_per_language(self):
        addresses = list(targets(self.package))
        self.assertEqual(len(addresses), 620)
        self.assertEqual(dict(addresses), routes(self.package))
        for lang in SUPPORTED:
            p = self.open(locale=lang, mobile=lang == 'pt-BR', storage='refused', reduced=True)
            for path, canonical in addresses:
                p.goto(DOCUMENT + '?lang=' + lang + '#' + path)
                self.focused(p, canonical)
                self.assertEqual(p.evaluate('location.hash'), '#' + canonical)
                self.assertEqual(p.locator('html').get_attribute('lang'), lang)
                expected = self.reference.read(path, lang)
                self.assertEqual(p.locator('.article h1').inner_text(), marked(expected['label']))
                self.assertEqual(p.locator('.answer p').inner_text(), marked(expected['summary']))
                expect(p.locator('.notice')).to_be_visible()
                self.assertEqual(p.locator('[data-fallback]').count(), 0)
                if canonical == path and path.startswith('source:'):
                    row = record(self.package, path)
                    source = row['sourceLocale']
                    entry = p.locator('.source-info')
                    expect(entry.locator('.external')).to_have_attribute('href', row['url'])
                    expect(entry.locator('time').last).to_have_attribute('datetime', row['checked'])
                    original = entry.locator('.original-title bdi')
                    if lang == source:
                        expect(original).to_have_count(0)
                    else:
                        expect(original).to_have_text(row['label'][source])
                        expect(original).to_have_attribute('lang', source)
                self.layout(p)
            self.assertEqual(p.evaluate('storageAccess'), [])
            self.assertEqual(len(self.requests), 1)

    def test_featured_topics_root_senses_and_source_search(self):
        for lang, query in [('en', 'root'), ('pt-BR', 'raiz')]:
            p = self.open(locale=lang, mobile=lang == 'pt-BR', width=320 if lang == 'pt-BR' else 1366,
                          storage='refused', reduced=True)
            search = p.locator('#search')
            for i, topic in enumerate(['concept:imbibition', 'concept:timbre', 'concept:keyframe']):
                label = self.reference.read(topic, lang)['label']
                suggestion = p.locator(f'#try-{i}')
                expect(suggestion).to_have_text(marked(label))
                suggestion.click()
                expect(search).to_have_value(label['text'])
                first = p.locator('.result h3 a').first
                expect(first).to_have_attribute('data-route', topic)
                first.click()
                self.focused(p, topic)
                p.go_back()
                self.focused(p, 'result-' + topic)
                expect(search).to_have_value(label['text'])
                p.go_back()
                self.focused(p, 'try-' + str(i))
            search.fill(query)
            for topic in ('concept:plant-root', 'concept:polynomial-root'):
                p.keyboard.press('ArrowDown')
                self.focused(p, 'suggest-' + topic)
                domain = self.reference.read(topic, lang)['domains'][0]
                expect(p.locator(':focus .context')).to_contain_text(domain['text'])
            p.keyboard.press('Enter')
            self.focused(p, 'concept:polynomial-root')
            p.go_back()
            self.focused(p, 'suggest-concept:polynomial-root')
            p.keyboard.press('Escape')
            p.locator('#nav-references').click()
            p.locator('#filter-language').select_option(lang)
            p.locator('#filter-subject').select_option('music')
            p.locator('#filter-format').select_option('web')
            search.fill('strings' if lang == 'en' else 'cordas')
            p.locator('[id="result-source:strings"]').click()
            self.focused(p, 'source:strings')
            p.go_back()
            self.focused(p, 'result-source:strings')
            expect(search).to_have_value('strings' if lang == 'en' else 'cordas')
            self.assertEqual(p.evaluate('storageAccess'), [])
            self.assertEqual(len(self.requests), 1)

    def test_three_different_pathways_share_a_last_step(self):
        routes = [row for row in self.package['records'] if 'steps' in row]
        self.assertEqual(len(routes), 3)
        self.assertEqual({row['steps'][-1] for row in routes}, {'question:in-between'})
        for row in routes:
            p = self.open(row['id'], mobile=True, width=320, storage='refused', reduced=True)
            p.locator('.steps ol a').last.tap()
            self.focused(p, row['steps'][-1])
            expect(p.locator('#all-steps')).to_have_attribute('data-route', row['id'])
            p.locator('#language').select_option('pt-BR')
            p.locator('#path-previous').tap()
            self.focused(p, row['steps'][-2])
            p.locator('#path-next').tap()
            self.focused(p, row['steps'][-1])
            p.locator('#all-steps').tap()
            self.focused(p, row['id'])
            expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
            expect(p.locator('.steps ol a')).to_have_count(len(row['steps']))
            self.assertEqual(p.evaluate('storageAccess'), [])
            self.assertEqual(len(self.requests), 1)

    def test_keyboard_and_touch_detours_keep_real_passages(self):
        leaf = 'question:first-leaves/compare/next-leaf'
        pair = 'concept:true-leaf/distinguish/pair'
        p = self.open(leaf, storage='refused', reduced=True)
        for start, target in [(leaf, 'concept:true-leaf/distinguish'), (pair, 'concept:cotyledon/inside')]:
            self.tab_to(p, start)
            p.keyboard.press('Space')
            p.keyboard.press('Tab')
            self.focused(p, 'dive-' + start)
            p.keyboard.press('Enter')
            self.focused(p, target)
        self.tab_to(p, 'language-concept:cotyledon/inside')
        p.keyboard.press('End')
        for target in (pair, leaf):
            self.tab_to(p, 'return-term')
            p.keyboard.press('Enter')
            self.focused(p, target)
            self.assertTrue(p.url.endswith('?lang=pt-BR#' + target))
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)
        for start, target in [('question:two-voices/notice/quality', 'concept:timbre/idea'),
                              ('question:draw-a-flight/compare/rule', 'concept:interpolation/deeper')]:
            p = self.open(start, locale='pt-BR', mobile=True, width=320, storage='refused')
            p.locator(f'[id="{start}"]').tap()
            p.locator(f'[id="dive-{start}"]').tap()
            self.focused(p, target)
            p.locator('#language').select_option('en')
            p.locator('#return-term').tap()
            self.focused(p, start)
            self.assertTrue(p.url.endswith('?lang=en#' + start))
            self.assertEqual(p.evaluate('storageAccess'), [])
            self.assertEqual(len(self.requests), 1)

    def test_clipped_map_branches_leave_toolbar_tappable(self):
        p = self.open(locale='pt-BR', mobile=True, width=320, storage='refused', reduced=True)
        for path in ['question:two-voices/notice/quality', 'question:draw-a-flight/compare/rule']:
            p.goto(DOCUMENT + '?lang=pt-BR#' + path)
            self.focused(p, path)
            p.keyboard.press('Space')
            expect(p.locator('.definition:not([hidden])')).to_be_visible()
            bar = p.locator('.camera-controls')
            bar.evaluate("el => el.scrollIntoView({block: 'center'})")
            # Check real hit targets inside the rounded buttons. A branch
            # can extend beyond the map, behind the separate toolbar.
            self.assertEqual(bar.locator('button').evaluate_all("""buttons => buttons.map(el => {
              const rect = el.getBoundingClientRect();
              if (rect.width < 44 || rect.height < 44) return el.id;
              for (let y = 6.5; y < 38; y++) for (let x = 6.5; x < 38; x++) {
                const target = document.elementFromPoint(rect.left + x, rect.top + y);
                if (!el.contains(target)) return el.id;
              }
              return true;
            })"""), [True] * 8)
            for id_ in ('pan-left', 'pan-right'):
                before = p.locator('.diagram').get_attribute('style')
                p.locator('#' + id_).tap()
                self.assertNotEqual(p.locator('.diagram').get_attribute('style'), before)
            if path.startswith('question:draw-a-flight/'):
                # Focus must reveal an off-map action before activation.
                expand = p.locator('#map-expand-0-2')
                expand.focus()
                self.focused(p, 'map-expand-0-2')
                self.assertTrue(expand.evaluate("""el => {
                  const box = el.getBoundingClientRect();
                  const target = document.elementFromPoint(box.left + box.width/2, box.top + box.height/2);
                  return box.width >= 24 && box.height >= 24 && el.contains(target);
                }"""))
                expand.tap()
                expect(expand).to_have_attribute('aria-expanded', 'true')
            self.layout(p)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(p.evaluate('storageAccess'), [])

    def test_keyboard_map_focus_after_text_enlargement(self):
        for lang in SUPPORTED:
            with self.subTest(lang=lang):
                p = self.open('~map/question:more-mass/compare', locale=lang, width=320,
                              mobile=True, storage='refused', reduced=True)
                enlarge(p)
                self.tab_to(p, 'viewport')
                # Native Tab scrolls to the old coordinates before the map
                # pans. Test each stop in both directions, including the
                # relationship buttons reached from below by Shift+Tab.
                stops = ['map-link-0']
                for i in range(3):
                    stops.extend(f'map-{kind}-0-{i}' for kind in ('link', 'expand', 'why'))
                for key, order in [('Tab', [*stops, 'pan-left']),
                                   ('Shift+Tab', [*reversed(stops), 'viewport'])]:
                    for target in order:
                        p.keyboard.press(key)
                        self.focused(p, target)
                        if target.startswith('map-'):
                            self.assertTrue(p.locator(':focus').evaluate("""el => {
                                const a = el.getBoundingClientRect();
                                const b = el.closest('.viewport').getBoundingClientRect();
                                return a.left >= b.left && a.right <= b.right &&
                                    a.top >= Math.max(0, b.top) && a.bottom <= Math.min(innerHeight, b.bottom);
                            }"""), target)
                # The list must expose the same destinations after panning.
                for i in range(3):
                    href = p.locator(f'#map-link-0-{i}').get_attribute('href')
                    expect(p.locator(f'#list-link-0-{i}')).to_have_attribute('href', href)
                self.layout(p)
                self.assertEqual(p.evaluate('storageAccess'), [])
                self.assertEqual(len(self.requests), 1)

    def test_all_pilot_connections_in_both_views(self):
        for lang in SUPPORTED:
            p = self.open(locale=lang, mobile=lang == 'pt-BR', storage='refused', reduced=True)
            count = 0
            for row in self.package['records']:
                path = row['id']
                items = self.reference.neighborhood(path, lang, limit=len(self.package['links']))['items']
                p.goto(DOCUMENT + '?lang=' + lang + '#~map/' + path)
                expect(p.locator('.graph-card.selected')).to_have_attribute('data-node', path)
                for i in range(3, len(items), 3):
                    p.locator('#list-more-0').click()
                    self.focused(p, 'list-link-0-' + str(i))
                self.assertEqual(p.locator('#list-more-0, #map-more-0').count(), 0)
                listing = p.locator('.connection').evaluate_all("""rows => rows.map(el => [
                  el.dataset.node, el.dataset.edge, el.dataset.direction,
                  el.querySelector('.destination').hash.slice(1),
                  el.querySelector('.relation .field').innerText,
                  el.querySelector('p .field').innerText, Boolean(el.querySelector('.advice')),
                  el.querySelector('a[id^=edge-claim]')?.hash.slice(1) || null,
                  el.querySelector('.evidence > bdi')?.innerText || null
                ])""")
                drawn = p.locator('.graph-card[data-edge]').evaluate_all("""cards => cards.map(el => {
                  const label = el.closest('.arm').querySelector(':scope > .wire-label');
                  return [el.dataset.node, el.dataset.edge, el.dataset.direction,
                    el.querySelector('a').hash.slice(1), label.querySelector('.field').innerText,
                    label.title, Boolean(label.querySelector('small:not(.fallback)'))];
                })""")
                expected = []
                for item in items:
                    target, edge = item['record']['id'], item['link']
                    expected.append([target, edge['type'], item['direction'], target, marked(edge['label']),
                                     marked(edge['why']), bool(edge.get('advisory')),
                                     edge.get('claim'), edge.get('locator')])
                self.assertEqual(listing, expected, path)
                self.assertEqual(drawn, [[*line[:5], item['link']['why']['text'], line[6]]
                                         for line, item in zip(expected, items, strict=True)], path)
                observations = exposed_connections(p)
                self.assertEqual(check_connections(self.reference, path, lang, *observations), len(items))
                count += len(items)
                self.layout(p)
            self.assertEqual(count, 2 * len(self.package['links']))
            self.assertEqual(len(self.requests), 1)
            self.assertEqual(p.evaluate('storageAccess'), [])

    def test_barley_claim_citation_and_language_round_trip_offline(self):
        start, claim, source = 'question:more-mass', 'claim:barley-mass', 'source:esoil'
        p = self.open(start, locale='pt-BR', mobile=True, width=320, storage='refused', offline=False)
        self.set_offline(p, True)
        row = record(self.package, source)
        pointer, = [item for item in self.package['rights'] if item['id'] == row['locatorRights']]
        edge, = [edge for edge in self.reference.read(claim, 'pt-BR')['links'] if edge['to'] == source]
        expect(p.locator('[id="claim-claim:mass-and-stage"]')).to_be_visible()
        p.locator(f'[id="claim-{claim}"]').tap()
        self.focused(p, claim)
        p.locator(f'[id="sources-{source}"]').tap()
        self.focused(p, source)
        expect(p.locator('.article h1')).to_have_text(marked(self.reference.read(source, 'pt-BR')['label']))
        expect(p.locator('.source-info .original-title bdi')).to_have_text(row['label']['en'])
        expect(p.locator('.source-info .original-title bdi')).to_have_attribute('lang', 'en')
        expect(p.locator('.source-info .offline')).to_contain_text('sem conexão')
        expect(p.locator('.source-info .external')).to_have_attribute('href', row['url'])
        expect(p.locator('.source-info time').last).to_have_attribute('datetime', row['checked'])
        evidence = p.locator(f'.connection[data-node="{claim}"] .evidence')
        expect(evidence.locator(':scope > bdi')).to_have_text(edge['locator'])
        expect(evidence.locator(':scope > bdi')).to_have_attribute('lang', 'en')
        expect(evidence.locator('p')).to_have_text(marked(edge['why']))
        p.locator('#credits').tap()
        credit = p.locator('.credit').filter(has_text=pointer['credit'])
        expect(credit).to_be_visible()
        expect(credit).to_contain_text('Apenas referência')
        p.locator('#language').select_option('en')
        expect(p.locator('.article h1')).to_have_text(row['label']['en'])
        expect(p.locator('.original-title')).to_have_count(0)
        expect(credit).to_contain_text('Citation only')
        p.go_back()
        self.focused(p, 'sources-' + source)
        p.go_back()
        self.focused(p, 'claim-' + claim)
        expect(p.locator('html')).to_have_attribute('lang', 'en')
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def check_activity(self, p, path, lang, project):
        page = self.reference.read(path, lang)
        skill = self.reference.read(page['details']['objective'], lang)
        level = page['levels'][0]
        rep = page['details']['representation']
        table = rep['kind'] == 'table'
        activity = p.locator('#activity .ok-activity')
        expect(activity).to_be_visible()
        expect(activity).to_have_attribute('lang', lang)
        expect(activity.locator('header .ok-kicker')).to_be_visible()
        main = ':scope > section:not(.ok-project)'
        required = required_parts(navigation=['skill', 'project'], tables=['data'] if table else [])
        selectors = {
            'title': 'header h2 > bdi', 'heading': main + ' > h3 > bdi', 'body': main + ' > .ok-prompt',
            'navigation/skill/name': '.ok-objective a', 'navigation/project/name': '.ok-project [data-project]',
            'criterion': '.ok-objective > bdi', 'project': '.ok-project > h3 > bdi',
        }
        required.update(('criterion', 'project'))
        if table:
            selectors.update({
                'table/data/caption': '.ok-data caption > bdi',
                'table/data/headers': '.ok-data thead', 'table/data/data': '.ok-data tbody',
            })
            expected = [cell for row in rep['rows'] for cell in row]
            self.assertEqual(activity.locator('tbody :is(th,td)').all_inner_texts(), expected)
            self.assertEqual(activity.locator('thead th bdi').all_inner_texts(),
                             [item['text'] for item in rep['columns']])
            activity.locator('.ok-data summary').tap()
            expect(activity.locator('.ok-data details p')).to_have_count(len(rep['rows']))
            expect(activity.locator('.ok-data details p').last).to_be_visible()
        actual = visible_parts(activity, selectors)
        check_rendered(required, actual, locale=lang, selected=p.locator('#language').input_value(),
                       destination=path, actual_destination=p.evaluate('location.hash.slice(1)'))
        if table:
            self.assertEqual(actual['table/data/caption']['text'], rep['caption']['text'])
        self.assertEqual(actual['title']['text'], page['label']['text'])
        self.assertEqual(actual['heading']['text'], level['label']['text'])
        self.assertEqual(actual['criterion']['text'], skill['details']['criterion']['text'])
        self.assertEqual(actual['project']['text'], project['label'][lang])
        expect(activity.locator('.ok-objective a')).to_have_attribute('data-target', skill['id'])
        expect(activity.locator('[data-project]')).to_have_attribute('data-target', project['id'])
        prompt = activity.locator(main + ' > .ok-prompt')
        words = prompt.evaluate("""el => {
          const copy = el.cloneNode(true);
          for (const term of copy.querySelectorAll('.ok-term'))
            term.replaceWith(term.querySelector('summary').firstChild.textContent);
          copy.querySelectorAll('.ok-note').forEach(n => n.remove());
          return copy.textContent;
        }""")
        self.assertEqual(words, ''.join(r if isinstance(r, str) else r['text'] for r in level['body']))
        surface(p, root='.ok-activity', inline='.ok-term > summary')
        self.layout(p)

    def test_mounted_instructions_feedback_tables_and_read_only_projects(self):
        files = activity_files(self.files['index.html'].decode(), ROOT / 'activities')
        p = self.open(locale='en', storage='refused', mobile=True, width=320, files=files, reduced=True)
        objects = [r for r in self.package['records'] if r['id'].startswith('learning-object:')]
        self.assertEqual(len(objects), 11)
        self.assertEqual(sum(r['representation']['kind'] == 'table' for r in objects), 5)
        for row in objects:
            project, = [r for r in self.package['records'] if row['id'] in r.get('uses', [])]
            for level in row['levels']:
                path = row['id'] + '/' + level['id']
                if p.locator('#language').input_value() != 'en':
                    p.locator('#language').select_option('en')
                p.goto(DOCUMENT + '?lang=en#' + path)
                p.locator('#activity-panel').tap()
                self.check_activity(p, path, 'en', project)
                p.locator('#language').select_option('pt-BR')
                self.check_activity(p, path, 'pt-BR', project)
                p.locator('#activity [data-project]').tap()
                self.focused(p, project['id'])
                expect(p.locator('#activity')).to_have_count(0)
                p.go_back()
                expect(p.locator('#activity :focus')).to_have_attribute('data-passage', path)
                self.assertEqual(p.evaluate('location.hash'), '#' + path)
                expect(p.locator('#activity .ok-activity')).to_have_attribute('lang', 'pt-BR')
        self.assertEqual(len(self.requests), len(files))
        self.assertEqual(p.evaluate('storageAccess'), [])

    def test_activity_and_embedded_project_detours_return_to_the_exact_term(self):
        files = activity_files(self.files['index.html'].decode(), ROOT / 'activities')
        p = self.open(locale='en', storage='refused', mobile=True, width=320, files=files, reduced=True)
        visited = set()
        count = 0
        for row in self.package['records']:
            if not row['id'].startswith('learning-object:'):
                continue
            project, = [r['id'] for r in self.package['records'] if row['id'] in r.get('uses', [])]
            path = row['id'] + '/' + row['levels'][0]['id']
            p.goto(DOCUMENT + '?lang=en#' + path)
            p.locator('#activity-panel').tap()
            # Check each shared project once, before the host's own terms.
            sources = [path] if project in visited else [project, path]
            visited.add(project)
            for source in sources:
                for level in self.reference.read(source, 'en')['levels']:
                    for term in level['body']:
                        if isinstance(term, dict) and 'returnTo' in term:
                            self.check_detour(p, term, path if source == project else term['returnTo'], count % 2)
                            count += 1
        self.assertEqual((len(visited), count), (3, 23))
        self.assertEqual(len(self.requests), len(files))
        self.assertEqual(p.evaluate('storageAccess'), [])

    def check_detour(self, p, term, expected_path, use_back):
        anchor = term['returnTo']
        summary = f'#activity summary[data-passage="{anchor}"]'
        p.locator(summary).tap()
        expect(p.locator(summary + ' + div > bdi')).to_have_text(term['definition']['text'])
        p.locator(summary + ' + div a').tap()
        self.focused(p, term['target'])
        p.locator('#language').select_option('pt-BR')
        expect(p.locator('#return-term')).to_have_attribute('data-route', anchor)
        if use_back:
            p.go_back()
        else:
            p.locator('#return-term').tap()
        for lang in ['pt-BR', 'en']:
            if lang == 'en':
                p.locator('#language').select_option('en')
            active = p.locator('#activity :focus')
            expect(active).to_have_attribute('data-passage', anchor)
            expect(active).to_be_in_viewport(ratio=0.8)
            expect(active).not_to_have_css('outline-style', 'none')
            expect(p.locator('#activity .ok-activity')).to_have_attribute('lang', lang)
            self.assertTrue(p.url.endswith('?lang=' + lang + '#' + expected_path))


if __name__ == '__main__':
    unittest.main()
