"""Optional cross-engine journey using the local example and a single loopback response."""

import argparse
import gzip
import sys
import unittest

from accessibility.browser import enlarge, surface
from reader.tests.browser import Browser, build_files, expect
from reader.tests.measure import local_copy


class Engines(Browser):
    def test_portuguese_selectors_reflow_without_clipping_the_native_control(self):
        payload = gzip.compress(build_files()['index.html'], mtime=0)
        with local_copy(payload) as (url, requests):
            for path in ('concept:plant-root/functions', '~map/concept:plant-root/functions'):
                with self.subTest(path=path), self.browser.new_context(
                    viewport={'width': 320, 'height': 805}, reduced_motion='reduce',
                    is_mobile=self.engine != 'firefox', has_touch=True,
                ) as context:
                    p = self.new_page(context)
                    p.goto(url + '?lang=pt-BR#' + path)
                    context.set_offline(True)
                    for large in (False, True):
                        if large:
                            enlarge(p)
                        p.locator('#jump-top').press('Enter')
                        self.tab_to(p, 'language')
                        self.assertEqual(p.evaluate('[document.documentElement.clientWidth, '
                                                    'document.documentElement.scrollWidth]'), [320, 320])
                        expect(p.locator('.short-language bdi')).to_have_text('Português do Brasil')
                        expect(p.locator('.short-language bdi')).to_be_in_viewport(ratio=0.99)
                        surface(p, root='#top', targets='a, .tools .language')
                        self.assertTrue(p.locator('#language').evaluate("""el => {
                            const label = el.closest('label');
                            const box = label.getBoundingClientRect();
                            const hit = el.getBoundingClientRect();
                            return label.scrollWidth <= label.clientWidth &&
                                Math.abs(box.width - hit.width) <= 1 && Math.abs(box.height - hit.height) <= 1 &&
                                parseFloat(getComputedStyle(label).outlineWidth) >= 2;
                        }"""))
                    if path.startswith('~map/'):
                        self.tab_to(p, 'viewport')
                        p.keyboard.press('Tab')
                        self.focused(p, 'map-link-0')
                        p.keyboard.press('Shift+Tab')
                        self.focused(p, 'viewport')
                        p.locator('#jump-top').press('Enter')
                        self.tab_to(p, 'language')
                    p.keyboard.press('Home')
                    expect(p.locator('html')).to_have_attribute('lang', 'en')
                    self.assertEqual(p.evaluate('location.hash'), '#' + path)
                    self.layout(p)
            self.assertEqual(requests, [True, True])

    def test_load_once_then_search_dive_return_and_explore_offline(self):
        payload = gzip.compress(build_files()['index.html'], mtime=0)
        with local_copy(payload) as (url, requests):
            for width in (1366, 320):
                with self.subTest(engine=self.engine, width=width):
                    self.visit(url, width)
            self.assertEqual(requests, [True, True])

    def visit(self, url, width):
        small = width == 320
        # Firefox supports a narrow viewport but no mobile device emulation.
        with self.browser.new_context(
            viewport={'width': width, 'height': 820}, reduced_motion='reduce',
            has_touch=small, is_mobile=small and self.engine != 'firefox',
        ) as context:
            context.add_init_script("""
              window.stores = [];
              for (const key of ['localStorage', 'sessionStorage', 'indexedDB', 'caches']) {
                Object.defineProperty(window, key, {get() {
                  stores.push(key); throw new DOMException('storage denied', 'SecurityError');
                }});
              }
            """)
            p = self.new_page(context)
            errors = []
            resources = []
            p.on('pageerror', lambda error: errors.append(error.message))
            p.on('request', lambda request: resources.append(request.resource_type))
            p.goto(url)
            context.set_offline(True)
            p.locator('#search').fill('raiz')
            p.keyboard.press('ArrowDown')
            self.focused(p, 'suggest-concept:plant-root')
            p.keyboard.press('Enter')
            self.focused(p, 'concept:plant-root')
            p.go_back()
            self.focused(p, 'suggest-concept:plant-root')
            expect(p.locator('#search')).to_have_value('raiz')

            outer = 'question:first-leaves/compare/next-leaf'
            inner = 'concept:true-leaf/distinguish/pair'
            p.goto(url + '#' + outer)
            for origin, destination in [(outer, 'concept:true-leaf/distinguish'),
                                        (inner, 'concept:cotyledon/inside')]:
                self.tab_to(p, origin)
                p.keyboard.press('Space')
                p.keyboard.press('Tab')
                self.focused(p, 'dive-' + origin)
                p.keyboard.press('Enter')
                self.focused(p, destination)
            p.locator('#language').select_option('pt-BR')
            for anchor in (inner, outer):
                p.go_back()
                self.focused(p, anchor)
                expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
                self.assertEqual(p.evaluate('location.hash'), '#' + anchor)

            p.locator('#nav-network').click()
            p.locator('#choose-center').select_option('concept:true-leaf')
            p.locator('#map-expand-0-1').click()
            for selector in ('.graph-card[data-edge]', '.connection[data-edge]'):
                expect(p.locator(selector)).to_have_count(3)
            self.tab_to(p, 'map-why-0-1-0')
            p.keyboard.press('Enter')
            self.focused(p, 'map-reason')
            expect(p.locator('#map-explanation')).to_contain_text('Por que se conectam')
            expect(p.locator('#map-fact-0-1-0')).to_have_attribute('data-route', 'project:leaf-story')
            p.keyboard.press('Escape')
            self.focused(p, 'map-why-0-1-0')
            p.locator('#show-map').click()
            p.locator('#list-link-0-1').click()
            self.focused(p, 'concept:time-interval')
            p.locator('#language').select_option('ar')
            expect(p.locator('html')).to_have_attribute('dir', 'rtl')
            self.layout(p)
            self.assertEqual(p.evaluate('stores'), [])
            self.assertEqual(resources, ['document'])
            self.assertEqual(errors, [])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', choices=('chromium', 'firefox', 'webkit'))
    Engines.engine = parser.parse_args().engine
    unittest.main(argv=[sys.argv[0]])
