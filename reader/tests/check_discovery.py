"""Offline subject, pathway and reading journeys on the pinned draft inspection."""

import argparse
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from accessibility.browser import enlarge, surface
from reader.tests.browser import DOCUMENT, MIRROR, ROOT, LocalMirror, bilingual, build_files, expect
from reader.tests.check_workshop import CONCEPT, PASSAGE, TERM
from reader.tests.test_guest import BLOCK_HISTORY

MUSIC = 'pathway:hearing-a-string'
HEARING = 'question:higher-note'
SUBJECT = '~subject/music'
HARMONICS = 'concept:harmonic-series'


def element(p, key):
    return p.locator(f'[id="{key}"]')


class Discovery(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with TemporaryDirectory() as temp:
            out = Path(temp) / 'inspection'
            subprocess.run([sys.executable, '-m', 'reader.workshop', out], cwd=ROOT,
                           capture_output=True, check=True)
            cls.files = {p.relative_to(out).as_posix(): p.read_bytes() for p in out.rglob('*') if p.is_file()}
        cls.package = json.loads(cls.files['text/catalog.json'])

    def visit(self, path='', lang='', width=1366, **options):
        p = self.open(path, locale=lang, width=width, mobile=width < 700,
                      height={320: 805, 390: 844}.get(width, 900), storage='refused',
                      offline=False, reduced=True, **options)
        self.set_offline(p, True)
        self.addCleanup(self.check_local, p, self.requests)
        return p

    def check_local(self, p, requests):
        self.layout(p)
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(requests), 1)

    def reading(self, p, passage):
        self.focused(p, passage)
        # A focused heading at the bottom edge can still hide all the text.
        # Check the first lines on these specific, ordinary-sized screens.
        self.assertTrue(p.locator('.passage .prose').evaluate("""body => {
            const rect = body.getBoundingClientRect();
            const lines = 2 * parseFloat(getComputedStyle(body).lineHeight);
            return rect.top >= 0 && rect.top + Math.min(rect.height, lines) <= innerHeight;
        }"""), 'opening lines of ' + passage + ' are below the screen')

    def test_keyboard_home_to_path_term_map_and_exact_returns(self):
        p = self.visit()
        press = p.keyboard.press
        expect(p.locator('html')).to_have_attribute('lang', 'en')
        expect(p.locator('.covers a')).to_have_count(3)
        self.tab_to(p, 'home-' + MUSIC)
        press('Enter')
        self.focused(p, MUSIC)
        self.tab_to(p, 'jump-steps')
        press('Enter')
        self.focused(p, 'steps-title')
        press('Tab')
        self.focused(p, 'step-notes')
        press('Space')
        expect(p.locator('.steps .summary:visible')).to_have_count(8)
        expect(element(p, 'step-' + HEARING)).to_have_attribute('aria-describedby', 'summary-' + HEARING)
        self.tab_to(p, 'step-' + HEARING)
        press('Enter')
        self.focused(p, HEARING)
        self.tab_to(p, 'depth-' + PASSAGE)
        press('Enter')
        self.reading(p, PASSAGE)
        self.tab_to(p, TERM)
        press('Space')
        for key in ('entry-map', 'entry-list', 'open-map'):
            expect(element(p, key)).to_have_attribute('href', '#~map/' + TERM)
        self.tab_to(p, 'entry-map', reverse=True)
        press('Enter')
        self.focused(p, 'viewport')
        press('Tab')
        self.focused(p, 'map-link-0')
        expect(p.locator(':focus')).to_have_attribute('data-route', TERM)
        p.go_back()
        self.focused(p, 'entry-map')
        self.tab_to(p, TERM)
        expect(p.locator(':focus')).to_have_attribute('aria-expanded', 'true')
        press('Tab')
        self.focused(p, 'dive-' + TERM)
        press('Enter')
        self.focused(p, CONCEPT)
        self.tab_to(p, 'relatedTerms-concept:standing-wave')
        press('Enter')
        self.focused(p, 'concept:standing-wave')
        self.tab_to(p, 'language', reverse=True)
        press('End')
        expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
        p.go_back()
        self.focused(p, 'relatedTerms-concept:standing-wave')
        p.go_back()
        self.focused(p, TERM)
        self.assertTrue(p.url.endswith('?lang=pt-BR#' + TERM))
        p.go_back()
        self.focused(p, 'depth-' + PASSAGE)
        p.go_back()
        self.focused(p, 'step-' + HEARING)
        expect(p.locator('.steps .summary:visible')).to_have_count(8)
        p.go_back()
        self.focused(p, 'home-' + MUSIC)
        p.go_forward()
        self.focused(p, 'step-' + HEARING)
        expect(p.locator('#jump-steps')).to_have_text('8 etapas')

    def test_touch_shared_step_subject_search_and_two_connection_views(self):
        p = self.visit(lang='pt-BR', width=390)
        p.locator('#home-paths').tap()
        self.focused(p, 'heading')
        p.locator('#path-search').tap()
        bridge = MUSIC + '/bridge'
        p.locator('#search').fill(bridge)
        expect(element(p, 'result-level-' + MUSIC)).to_have_attribute('data-route', bridge)
        element(p, 'result-' + MUSIC).tap()
        self.focused(p, bridge)
        p.go_back()
        self.focused(p, 'result-' + MUSIC)
        expect(p.locator('#search')).to_have_value(bridge)
        p.locator('#clear').tap()
        self.focused(p, 'search')
        p.locator('#search').fill('unmatched-word-for-test')
        expect(p.locator('.path-result')).to_have_count(0)
        p.locator('#path-search').tap()
        expect(p.locator('#search')).to_be_hidden()
        p.locator('#reset-empty').tap()
        self.focused(p, 'search')
        expect(p.locator('.path-result')).to_have_count(3)
        p.locator('#filter-subject').select_option('music')
        expect(p.locator('.path-rows .path-result')).to_have_count(1)
        element(p, 'steps-' + MUSIC).tap()
        last = 'direct-' + MUSIC + '-7'
        element(p, last).tap()
        self.focused(p, 'question:in-between')
        p.locator('#language').select_option('en')
        expect(p.locator('#all-steps')).to_have_attribute('data-route', MUSIC)
        expect(p.locator('#path-previous')).to_have_attribute('data-route', 'project:tone-portrait')
        p.locator('#back').tap()
        self.focused(p, last)
        expect(p.locator('#filter-subject')).to_have_value('music')
        origin = 'area-' + MUSIC + '-music'
        element(p, origin).tap()
        self.focused(p, 'heading')
        expect(p.locator('#nav-subjects')).to_have_attribute('aria-current', 'page')
        expect(p.locator('#subject-pathway')).to_have_attribute('data-route', MUSIC)
        expect(p.locator('#subject-concept')).to_have_attribute('data-route', HARMONICS)
        for key in ('subject-map', 'subject-list'):
            expect(element(p, key)).to_have_attribute('href', '?lang=en#~map/' + HARMONICS)
        p.locator('#subject-depth').tap()
        self.reading(p, CONCEPT)
        p.locator('#language').select_option('pt-BR')
        self.reading(p, CONCEPT)
        expect(p.locator('.passage h2')).to_contain_text('Por que números inteiros?')
        # Normal history restoration keeps the reader's scroll adjustment.
        before = p.evaluate('scrollY')
        position = p.evaluate('() => { scrollBy(0, 64); return scrollY; }')
        self.assertGreater(position, before)
        self.focused(p, CONCEPT)
        p.go_back()
        self.focused(p, 'subject-depth')
        self.assertTrue(p.url.endswith('?lang=pt-BR#' + SUBJECT))
        p.go_forward()
        self.focused(p, CONCEPT)
        self.assertAlmostEqual(p.evaluate('scrollY'), position, delta=1)
        p.go_back()
        self.focused(p, 'subject-depth')
        p.locator('#subject-map').tap()
        self.focused(p, 'viewport')
        p.locator('#show-map').tap()
        p.go_back()
        self.focused(p, 'subject-list')
        expect(p.locator('#subject-map')).to_be_hidden()
        p.locator('#subject-list').tap()
        self.focused(p, 'list-title')
        p.locator('#list-link-0-0').tap()
        self.focused(p, 'concept:standing-wave')
        expect(p.locator('#entry-map')).to_be_hidden()
        p.locator('#show-map').tap()
        expect(p.locator('#entry-map')).to_be_visible()
        p.go_back()
        self.focused(p, 'list-link-0-0')
        p.go_back()
        self.focused(p, 'subject-list')
        p.locator('#find-subject').tap()
        self.focused(p, 'search')
        p.locator('#search').fill('frequencia')
        result = 'result-concept:frequency'
        element(p, result).tap()
        self.focused(p, 'concept:frequency')
        p.go_back()
        self.focused(p, result)
        expect(p.locator('#search')).to_have_value('frequencia')
        p.locator('#filter-subject').select_option('physical-science')
        self.focused(p, 'filter-subject')
        expect(p.locator('h1')).to_contain_text('Ciências físicas e da Terra')
        self.assertTrue(p.url.endswith('#~subject/physical-science'))
        expect(p.locator('#search')).to_have_value('frequencia')
        p.locator('#clear').tap()
        self.focused(p, 'search')
        expect(p.locator('#search')).to_have_value('')
        self.assertTrue(p.url.endswith('#~search'))
        p.go_back()
        self.focused(p, origin)

    def test_directory_counts_language_and_plans_come_from_this_edition(self):
        taxonomy = {d['id']: d for d in self.package['taxonomy']['domains']}
        records = {row['id']: row for row in self.package['records']}
        planned = {'medicine-health', 'people'}
        for lang, width in [('en', 390), ('pt-BR', 1366)]:
            with self.subTest(lang=lang):
                p = self.visit('~subjects', lang, width)
                self.assertEqual(p.locator('.edition dd').all_text_contents(), ['8', '47', '45'])
                expect(p.locator('.edition-state')).to_have_attribute('data-edition', 'draft')
                expect(p.locator('.planned-topic')).to_have_count(2)
                expect(p.locator('.planned a,.planned button')).to_have_count(0)
                for name in planned:
                    expect(p.locator('.planned')).to_contain_text(taxonomy[name]['label'][lang])
                expect(p.locator('.directory .subject-card')).to_have_count(8)
                for key, domain in taxonomy.items():
                    if key in planned:
                        continue
                    trigger = 'subject-' + key
                    count = element(p, trigger).locator('.count').inner_text()
                    element(p, trigger).click()
                    self.focused(p, 'heading')
                    self.assertTrue(p.url.endswith('#~subject/' + key))
                    expect(p.locator('h1')).to_contain_text(domain['label'][lang])
                    expect(p.locator('.topic-copy')).to_contain_text(domain['scope'][lang])
                    expect(p.locator('#results-count')).to_contain_text(count)
                    expect(p.locator('#filter-subject')).to_have_value(key)
                    for link in p.locator('.concept-preview h2 a, .stops a').all():
                        record = records[link.get_attribute('data-route')]
                        self.assertIn(key, record['domains'])
                        expect(link).to_contain_text(record['label'][lang])
                    expect(p.locator('main [data-fallback]')).to_have_count(0)
                    self.layout(p)
                    p.go_back()
                    self.focused(p, trigger)
        p = self.visit('~subject/people', 'pt-BR', 390)
        expect(p.locator('main')).to_contain_text('Áreas em planejamento')
        expect(p.locator('.results, .stops, #search')).to_have_count(0)
        p.locator('#all-subjects').tap()
        self.focused(p, 'heading')

    def test_keyboard_in_a_touch_viewport_reveals_the_whole_search_input(self):
        p = self.visit(lang='pt-BR', width=390)
        p.locator('#nav-subjects').tap()
        p.locator('#subject-music').tap()
        self.tab_to(p, 'search')
        p.keyboard.type('frequencia')
        self.focused(p, 'search')
        expect(element(p, 'result-concept:frequency')).to_be_visible()

    def test_text_navigation_without_storage_or_browser_history(self):
        p = self.visit('~paths', 'pt-BR', 390, no_graph=True, setup=BLOCK_HISTORY)
        expect(p.locator('.path-cover')).to_have_count(3)
        expect(p.locator('.path-art')).to_have_count(0)
        element(p, 'area-' + MUSIC + '-music').tap()
        expect(p.locator('#subject-map')).to_have_count(0)
        p.locator('#subject-list').tap()
        self.focused(p, 'list-title')
        expect(p.locator('#visual')).to_be_hidden()
        p.locator('#list-link-0-0').tap()
        self.focused(p, 'concept:standing-wave')
        for key in ('list-link-0-0', 'subject-list', 'area-' + MUSIC + '-music'):
            p.locator('#back').tap()
            self.focused(p, key)
        p.locator('#forward').tap()
        self.focused(p, 'subject-list')

    def test_new_controls_reflow_with_enlarged_text_and_spacing(self):
        for lang in ('en', 'pt-BR', 'ar'):
            p = self.visit(lang=lang, width=320)
            if lang == 'ar':
                expect(p.locator('html')).to_have_attribute('dir', 'rtl')
                expect(p.locator('.covers [data-fallback]').first).to_be_visible()
            for key, root in [(None, '.home'), ('nav-subjects', '.directory'),
                              ('subject-music', '.results-page'), ('nav-paths', '.pathways'),
                              ('result-' + MUSIC, '.article')]:
                with self.subTest(lang=lang, page=key):
                    if key:
                        element(p, key).tap()
                    if key == 'nav-paths':
                        p.locator('#path-search').tap()
                        element(p, 'steps-' + MUSIC).tap()
                    if key == 'result-' + MUSIC:
                        p.locator('#step-notes').tap()
                    enlarge(p)
                    self.assertEqual(p.evaluate('innerWidth'), 320)
                    self.layout(p)
                    surface(p, root=root, targets='a,button,summary,select')
                    if key == 'result-' + MUSIC and lang != 'ar':
                        p.locator('#jump-steps').tap()
                        self.focused(p, 'steps-title')
                        self.tab_to(p, 'step-question:two-voices')
                        self.tab_to(p, 'step-' + HEARING)

    def test_path_and_language_links_with_scripts_disabled_in_local_text_editions(self):
        # The text route loads two further local documents. Keep interception
        # active because an engine may refuse a new document in offline mode.
        p = self.open(scripts=False, offline=False, width=320, mobile=True, reduced=True)
        p.locator('noscript + p a').tap()
        p.wait_for_url(MIRROR + 'text/index.html')
        p.locator(f'a[href="#{MUSIC}"]').first.tap()
        self.focused(p, MUSIC)
        p.locator(f'a[href="catalog-pt-BR.html#{MUSIC}"]').tap()
        p.wait_for_url(MIRROR + 'text/catalog-pt-BR.html#' + MUSIC)
        self.focused(p, MUSIC)
        expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
        article = p.locator(f'article:has(> h2[id="{MUSIC}"])')
        article.locator(f'a[href="#{HEARING}"]').tap()
        self.focused(p, HEARING)
        # The text edition includes an optional inline history repair. It
        # cannot execute here. Native links must work without another fetch.
        expect(p.locator('script[src], form')).to_have_count(0)
        self.assertEqual(self.requests, [DOCUMENT, MIRROR + 'text/index.html', MIRROR + 'text/catalog-pt-BR.html'])

    def test_reviewed_label_only_for_test_published_edition(self):
        # Fictional review tokens stay in the isolated browser fixture.
        p = self.visit('~subjects', files=build_files(bilingual()))
        expect(p.locator('.edition-state')).to_have_attribute('data-edition', 'published')
        expect(p.locator('.edition-state')).to_have_text('Reviewed')
        expect(p.locator('.notice')).to_have_count(0)
        p.locator('#language').select_option('pt-BR')
        expect(p.locator('.edition-state')).to_have_text('Com revisão')
        p.locator('#subject-plants').click()
        expect(p.locator('.edition-state')).to_have_text('Com revisão')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', choices=('chromium', 'webkit'))
    args, other = parser.parse_known_args()
    Discovery.engine = args.engine
    unittest.main(argv=[sys.argv[0], *other])
