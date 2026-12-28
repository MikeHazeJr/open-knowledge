"""Check complete search results against the previous reader in offline Chromium.

Run python3 -m reader.tests.check_search from a checkout containing BASE.
Pass --combined PATH for the pinned inspection JSON from the starter
compiler at f8cc9e7ed5ec9cca3365800d2e0258efda56557e. Add --samples 24
for paired timings. All HTML stays in memory. Git reads local objects only.
"""

import argparse
import base64
import hashlib
import math
import statistics
import subprocess
import sys
import unittest
from pathlib import Path

from knowledge import bundle
from knowledge.formats import decode
from knowledge.reader import Reader
from reader.__main__ import atlas_script, document, shell, source
from reader.tests.browser import LANE, ROOT, LocalMirror
from tests.test_reader import targets

BASE = 'ebdc7b8487d4541367eb389bd2141be98a8957be'
COMBINED = 'fe16b77b1dabfb772eeba9b345155549d824817e47e96506d71049cc265232b2'


def inspection(package):
    # Same test-only envelope as check_pilot. No change to any review or right.
    if Reader(package, preview=True).mode != 'draft':
        raise AssertionError('Expected an inspection draft')
    preview = bundle.export({**package, 'mode': 'example'})
    if {**decode(preview), 'mode': 'draft'} != package:
        raise AssertionError('Unexpected catalog change')
    return preview


def module(code):
    return 'data:text/javascript;base64,' + base64.b64encode(code).decode()


class Search(LocalMirror):
    combined = None
    samples = 0

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.before = subprocess.check_output([
            'git', '-C', str(ROOT), '--no-replace-objects', '--no-lazy-fetch',
            'cat-file', 'blob', BASE + ':reader/search.mjs',
        ])
        cls.inputs = [inspection(bundle.load(ROOT / 'content/pilot'))]
        if cls.combined:
            raw = cls.combined.read_bytes()
            if hashlib.sha256(raw).hexdigest() != COMBINED:
                raise AssertionError('Expected the pinned starter compilation')
            cls.inputs.append(inspection(decode(raw)))

    def test_equal_results(self):
        modules = [module((LANE / 'routes.mjs').read_bytes()), module(self.before),
                   module((LANE / 'search.mjs').read_bytes())]
        for preview in self.inputs:
            data = decode(preview)
            paths = list(targets(data))
            with self.browser.new_context(offline=True) as context:
                page = self.new_page(context)
                page.evaluate("""async ([urls, data]) => {
                  const [routes, old, current] = await Promise.all(urls.map(url => import(url)));
                  const catalog = routes.atlasCatalog(data);
                  const a = old.atlasSearch(catalog), b = current.atlasSearch(catalog);
                  const equal = (x, y) => JSON.stringify(x) === JSON.stringify(y);
                  if (!equal(a.formats, b.formats)) throw Error('Changed file formats');
                  window.compare = ([lang, paths]) => {
                    const view = catalog.view(lang);
                    let count = 0;
                    function check(options, target) {
                      const expected = a.search(view, options), actual = b.search(view, options);
                      if (!equal(expected, actual)) throw Error('Changed result at case ' + count);
                      if (target && (actual[0]?.target !== target || actual[0].score !== 1000))
                        throw Error('Wrong direct match at case ' + count);
                      count++;
                    }
                    for (const [query, target] of paths) check({query: '#' + query}, target);
                    for (const row of data.records) {
                      check({query: row.label[lang]});
                      for (const query of row.vocabulary?.[lang] || []) check({query});
                    }
                    for (const query of ['', 'd', 'm', 'dry mass', 'massa seca', 'MASSA SECA?',
                        'dry mass mass', 'what is a root?', 'the', 'da', 'Σ ß', 'root جذر',
                        'germinacao', 'GERMINAÇÃO', 'frequencia', 'FREQUE\\u0302NCIA', 'raiz',
                        'concept:biomass', 'question:first-leaves/compare', 'no-such-word']) check({query});
                    for (const {id} of data.taxonomy.domains) check({subject: id, kind: 'source'});
                    for (const {id} of data.taxonomy.lenses) check({lens: id});
                    for (const format of a.formats) check({language: lang, format});
                    return count;
                  };
                }""", [modules, data])
                for lang in ('en', 'pt-BR'):
                    with self.subTest(records=len(data['records']), language=lang):
                        count = page.evaluate('args => compare(args)', [lang, paths])
                        print(f"{lang}, {len(data['records'])} records, {len(paths)} direct links, "
                              f"{count} matching result lists", flush=True)

    def measure(self, html, lang):
        # Count readiness separately from navigation through the in-memory mirror.
        # Two animation callbacks give rendering an opportunity after each event.
        observer = """
          window.cold = new Promise(done => {
            const ready = new MutationObserver(() => {
              if (!document.querySelector('#app:not([aria-busy=true]) .home #search')) return;
              ready.disconnect();
              const now = performance.now();
              done([now, now - performance.getEntriesByType('navigation')[0].responseEnd]);
            });
            ready.observe(document, {childList: true, subtree: true});
          });
          window.actions = [];
          function sample(event) {
            if (!event.isTrusted) return;
            const start = performance.now();
            actions.push(new Promise(done => requestAnimationFrame(() =>
              requestAnimationFrame(() => done(performance.now() - start)))));
          }
          for (const name of ['input', 'submit']) addEventListener(name, sample, true);
        """
        try:
            p = self.open(files={'index.html': html}, locale=lang, storage='refused',
                          reduced=True, offline=False, setup=observer)
            ready, after = p.evaluate('cold')
            self.set_offline(p, True)
            query = 'dry mass' if lang == 'en' else 'massa seca'
            p.locator('#search').focus()
            for key in (query[0], 'Backspace', query[0]):
                p.keyboard.press(key)
                p.evaluate('actions.at(-1)')
            p.keyboard.insert_text(query[1:])
            p.evaluate('actions.at(-1)')
            self.assertTrue(p.locator('[id="suggest-concept:biomass"]').is_visible())
            p.keyboard.press('Enter')
            first, _, repeat, complete, results = p.evaluate('Promise.all(actions)')
            self.focused(p, 'results-count')
            self.assertEqual(p.locator('#search').input_value(), query)
            self.assertEqual(p.locator('li.result').first.get_attribute('data-id'), 'concept:biomass')
            self.assertEqual(p.evaluate('document.documentElement.lang'), lang)
            self.assertFalse(p.evaluate('navigator.onLine'))
            self.assertEqual(p.evaluate('storageAccess'), [])
            self.assertEqual(len(self.requests), 1)
            return ready, after, first, repeat, complete, results
        finally:
            # Close each isolated context before opening the next.
            self.doCleanups()

    def test_paired_timings(self):
        if not self.samples:
            self.skipTest('Pass --samples for descriptive timings')
        script, search = atlas_script(), source('search.mjs')
        self.assertEqual(script.count(search), 1)
        old = script.replace(search, self.before.decode()) + 'launchAtlas();\n'
        print(f'\nChromium {self.browser.version}, 1366 × 900, n={self.samples}, median / p95 ms')
        for preview in self.inputs:
            pages = [shell(preview, old, source('style.css')).encode(), document(preview).encode()]
            count = len(decode(preview)['records'])
            for lang in ('en', 'pt-BR'):
                samples = [[], []]
                # Discard one pair for warm-up, then alternate which build opens first.
                for i in range(-1, self.samples):
                    for side in ((0, 1) if i % 2 == 0 else (1, 0)):
                        values = self.measure(pages[side], lang)
                        if i >= 0:
                            samples[side].append(values)

                def summary(values):
                    p95 = sorted(values)[math.ceil(.95 * len(values)) - 1]
                    return f'{statistics.median(values):.1f} / {p95:.1f}'

                labels = ('ready', 'after response', 'first', 'repeat', 'complete', 'results')
                print(f'{count} records, {lang}, baseline → current')
                for label, before, after in zip(labels, *[zip(*rows) for rows in samples], strict=True):
                    faster = sum(y < x for x, y in zip(before, after, strict=True))
                    print(f'  {label:16} {summary(before)} → {summary(after)}  '
                          f'faster in {faster}/{self.samples} pairs', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--combined', type=Path, help='private compiled starter JSON')
    parser.add_argument('--samples', type=int, default=0, help='paired samples per catalog and language')
    args = parser.parse_args()
    if args.samples < 0:
        parser.error('Choose a nonnegative sample count')
    Search.combined, Search.samples = args.combined, args.samples
    unittest.main(argv=[sys.argv[0]], verbosity=2)
