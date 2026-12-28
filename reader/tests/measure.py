"""Optional slow-mirror exercise. Only the built-in local example is served."""

import gzip
import statistics
import threading
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from playwright.sync_api import expect

from knowledge import bundle
from knowledge.reader import Reader
from reader.tests.browser import Browser, build_files


@contextmanager
def local_copy(compressed):
    """One in-memory response, no files, request log or public listener."""
    path = '/moved/atlas/index.html'
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            valid = urlsplit(self.path).path == path
            requests.append(valid)
            if not valid:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', 'text/html;charset=UTF-8')
            self.send_header('Content-Encoding', 'gzip')
            self.send_header('Content-Length', str(len(compressed)))
            self.end_headers()
            self.wfile.write(compressed)

    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}{path}', requests
        finally:
            server.shutdown()
            worker.join()


class Mirror(Browser):
    def test_cold_load_then_offline_journey(self):
        html = build_files()['index.html']
        payload = gzip.compress(html, mtime=0)
        reference = Reader(bundle.load(), preview=True)
        print(f'\nIndex {len(html)} bytes, gzip {len(payload)} bytes. '
              'Chromium throttling set to 200 ms latency and 64 KiB/s.')
        with local_copy(payload) as (url, requests):
            for lang, mobile in [('en', False), ('pt-BR', True)]:
                with self.subTest(language=lang):
                    query = reference.read('question:first-leaves', lang)['label']['text']
                    self.walk(url, lang, mobile, query)
            self.assertEqual(requests, [True, True])

    def walk(self, url, lang, mobile, query):
        context = self.browser.new_context(
            viewport={'width': 390 if mobile else 1366, 'height': 844 if mobile else 900},
            is_mobile=mobile, has_touch=mobile, service_workers='block')
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(8000)
        requests = []
        page.on('request', lambda request: requests.append(request.resource_type))
        errors = []
        page.on('pageerror', lambda error: errors.append(error.message))
        page.add_init_script("""
          window.samples = [];
          window.stores = [];
          for (const name of ['localStorage', 'sessionStorage', 'indexedDB', 'caches']) {
            Object.defineProperty(window, name, {get() {
              stores.push(name);
              throw new DOMException('storage denied', 'SecurityError');
            }});
          }
          addEventListener('click', () => {
            const start = performance.now();
            requestAnimationFrame(() => samples.push(performance.now() - start));
          }, true);
        """)
        client = context.new_cdp_session(page)
        client.send('Network.enable')
        client.send('Network.emulateNetworkConditions', {
            'offline': False, 'latency': 200,
            'downloadThroughput': 65536, 'uploadThroughput': 65536,
        })
        page.goto(url + '?lang=' + lang)
        expect(page.locator('#search')).to_be_visible()
        elapsed = page.evaluate("performance.getEntriesByType('navigation')[0].loadEventEnd")
        context.set_offline(True)
        self.assertFalse(page.evaluate('navigator.onLine'))

        def visit(origin, destination):
            link = page.locator(f'[id="{origin}"]')
            if mobile:
                link.scroll_into_view_if_needed()
            else:
                self.tab_to(page, origin, limit=90)
            y = page.evaluate('scrollY')
            if mobile:
                link.tap()
            else:
                page.keyboard.press('Enter')
            self.focused(page, destination)
            self.layout(page)
            return origin, y

        if mobile:
            page.locator('#search').tap()
        else:
            self.tab_to(page, 'search')
        page.keyboard.insert_text(query)
        visit('submit', 'results-count')
        stops = [visit('result-question:first-leaves', 'question:first-leaves')]
        term = 'question:first-leaves/compare/next-leaf'
        visit(term, term)
        stops.append(visit('dive-' + term, 'concept:true-leaf/distinguish'))
        stops.append(visit('open-map', 'heading'))
        stops.append(visit('list-link-0-1', 'concept:time-interval'))
        stops.append(visit('list-link-0-0', 'project:leaf-story'))
        stops.append(visit('uses-learning-object:two-checks', 'learning-object:two-checks'))
        expect(page.get_by_role('table')).to_be_visible()
        stops.append(visit('sources-source:nist', 'source:nist'))
        expect(page.locator('.source-info .offline')).not_to_be_empty()
        for origin, y in reversed(stops):
            if mobile:
                page.locator('#back').tap()
            else:
                self.tab_to(page, 'back', limit=90, reverse=True)
                page.keyboard.press('Enter')
            self.focused(page, term if origin.startswith('dive-') else origin)
            expect(page.locator('html')).to_have_attribute('lang', lang)
            # Closing the inline definition changes the paragraph height.
            if not origin.startswith('dive-'):
                self.assertLessEqual(abs(page.evaluate('scrollY') - y), 2, origin)
        expect(page.locator('#search')).to_have_value(query)
        self.assertEqual(page.evaluate('stores'), [])
        self.assertEqual(requests, ['document'])
        self.assertEqual(errors, [])
        self.assertEqual(context.cookies(), [])
        samples = page.evaluate('() => new Promise(end => requestAnimationFrame(() => end(samples)))')
        print(f'{lang}: load event {elapsed:.0f} ms. Click to first animation callback '
              f'n={len(samples)}, median {statistics.median(samples):.1f} ms, max {max(samples):.1f} ms.')


if __name__ == '__main__':
    unittest.main()
