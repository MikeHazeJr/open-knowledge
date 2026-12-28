"""Offline integration checks for the private M3 story and the actual M4 string lesson."""

import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from unittest.mock import patch

from accessibility.browser import enlarge, surface
from knowledge import bundle
from knowledge.formats import Invalid
from reader import workshop
from reader.__main__ import SUPPORTED, document
from reader.tests.browser import DOCUMENT, MIRROR, ROOT, LocalMirror, build_files, expect
from tests.test_reader import targets

PASSAGE = 'question:higher-note/change'
TERM = PASSAGE + '/model'
CONCEPT = 'concept:harmonic-series/deeper'
ROUTE = '~workshop/'
TARGETS = 'a,button,summary,select,input[type=checkbox]'


class Workshop(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'paired'
            result = subprocess.run([sys.executable, '-m', 'reader.workshop', output], cwd=ROOT,
                                    capture_output=True, check=True)
            if b'Private inspection only' not in result.stdout:
                raise AssertionError('Missing inspection warning')
            cls.files = {p.relative_to(output).as_posix(): p.read_bytes()
                         for p in output.rglob('*') if p.is_file()}

    def test_only_the_fixed_draft_in_the_separate_inspection(self):
        self.assertEqual(set(self.files), {
            'index.html', 'text/index.html', 'text/catalog-pt-BR.html', 'text/catalog.json',
            'text/string-en.html', 'text/string-pt-BR.html',
        })
        package = bundle.load(workshop.PILOT)
        self.assertEqual(self.files['text/catalog.json'], bundle.export(package))
        html = self.files['index.html'].decode()
        embedded = re.search('<script type="application/json" id="catalog">(.*?)</script>', html, re.S)
        self.assertEqual(json.loads(embedded[1]), package)
        self.assertEqual(package['mode'], 'draft')
        self.assertNotIn('@@', html)
        # Check both record roots, six depths and all five occurrences. Include
        # the links inside native definitions as well as those after the body.
        paths = {path for _, path in targets(package)
                 if path.split('/')[0] in {'question:higher-note', 'concept:harmonic-series'}}
        self.assertEqual(len(paths), 13)
        for lang, name in [('en', 'index'), ('pt-BR', 'catalog-pt-BR')]:
            proof = self.files[f'text/{name}.html'].decode()
            text = self.files[f'text/string-{lang}.html'].decode()
            for path in paths:
                self.assertEqual(html.count(f'href="text/string-{lang}.html#{path}"'), 1)
                self.assertEqual(proof.count(f'href="string-{lang}.html#{path}"'), 1)
                self.assertEqual(text.count(f'href="{name}.html#{path}"'), 1)
                self.assertIn(f'id="{path}"', proof)
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'new'
            result = subprocess.run([sys.executable, '-m', 'reader.workshop', '--catalog',
                                     workshop.PILOT, output], cwd=ROOT, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            with patch.object(workshop, 'PILOT_SHA256', 'changed'), self.assertRaises(Invalid):
                workshop.build(output)
            with patch.dict(workshop.PAIR, {'figures.mjs': 'changed'}), self.assertRaises(Invalid):
                workshop.build(output)
            self.assertFalse(output.exists())
            with self.assertRaises(FileExistsError):
                workshop.build(Path(temp))
        # The ordinary launch still has neither a draft loader nor a workshop.
        raw = document(self.files['text/catalog.json']).encode()
        self.open(ROUTE + CONCEPT, files={'index.html': raw}, expected_error='startup')
        example = build_files()
        self.assertNotIn(b'stringWorkshop()', example['index.html'])
        p = self.open(ROUTE + CONCEPT, files=example)
        expect(p.locator('.startup')).to_be_visible()
        expect(p.locator('[data-lab]')).to_have_count(0)

    def trial(self, p, lang, frequency, period):
        expect(p.locator('html')).to_have_attribute('lang', lang)
        card = p.locator('[data-lab=string]')
        expect(card).to_have_attribute('lang', lang)
        expect(card.locator('[data-simulation]')).to_have_attribute('lang', lang)
        expect(card.locator('[data-narrate]')).not_to_be_checked()
        expect(card.locator('[data-player]')).to_have_attribute('data-state', 'start')
        expect(p.locator('[data-fallback]')).to_have_count(0)
        expect(p.locator('#trial-result')).to_contain_text(f'{frequency} Hz · {period} ms')
        row = card.locator('tbody tr[aria-current=true] bdi')
        expect(row).to_have_text(['1', str(period // 10), str(frequency), str(period)])

    def private(self, p):
        self.layout(p)
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(p.evaluate('Object.keys(history.state)'), ['atlas'])
        self.assertTrue(p.evaluate('Number.isInteger(history.state.atlas)'))

    def test_keyboard_story_concept_trial_return_and_forward(self):
        p = self.open(TERM, storage='refused', reduced=True)
        self.focused(p, TERM)
        p.keyboard.press('Space')
        p.keyboard.press('Tab')
        self.focused(p, 'dive-' + TERM)
        p.keyboard.press('Enter')
        self.focused(p, CONCEPT)
        p.keyboard.press('Tab')
        self.focused(p, 'open-workshop')
        expect(p.locator(':focus')).to_have_attribute('href', '#' + ROUTE + CONCEPT)
        p.keyboard.press('Enter')
        self.focused(p, 'heading')
        self.trial(p, 'en', 100, 10)
        expect(p.locator('.ok-model figure figcaption')).to_be_visible()
        p.keyboard.press('Tab')
        self.focused(p, 'return-workshop')
        self.tab_to(p, 'trial-length')
        p.keyboard.press('End')
        self.trial(p, 'en', 50, 20)
        self.tab_to(p, 'trial-language')
        p.keyboard.press('End')
        self.focused(p, 'trial-result')
        self.trial(p, 'pt-BR', 50, 20)
        expect(p.locator('.ok-lab header .ok-kicker')).to_contain_text('Tradução automática sem revisão')
        expect(p.locator('[data-value=effect]')).to_contain_text('100 Hz')
        self.tab_to(p, 'return-result')
        expect(p.locator(':focus')).to_contain_text('Por que números inteiros?')
        p.keyboard.press('Enter')
        self.focused(p, CONCEPT)
        self.tab_to(p, 'return-term')
        p.keyboard.press('Enter')
        self.focused(p, TERM)
        self.assertEqual(p.url, DOCUMENT + '?lang=pt-BR#' + TERM)
        p.go_forward()
        self.focused(p, CONCEPT)
        p.go_forward()
        self.trial(p, 'pt-BR', 50, 20)
        self.assertEqual(p.url, DOCUMENT + '?lang=pt-BR#' + ROUTE + CONCEPT)
        self.tab_to(p, 'trial-length', reverse=True)
        p.go_back()
        self.focused(p, CONCEPT)
        p.go_forward()
        self.focused(p, 'trial-length')
        self.private(p)

    def test_touch_text_descriptions_chapters_language_reset_and_enlargement(self):
        p = self.open(PASSAGE, locale='pt-BR', width=320, mobile=True, storage='refused', reduced=True)
        p.locator(f'[id="{TERM}"]').tap()
        expect(p.locator('#open-workshop')).to_have_attribute('href', '?lang=pt-BR#' + ROUTE + TERM)
        p.locator('#open-workshop').tap()
        self.focused(p, 'heading')
        self.trial(p, 'pt-BR', 100, 10)
        surface(p, root='.workshop', targets=TARGETS)
        assets = p.locator('[data-asset]')
        self.assertEqual(set(assets.evaluate_all('els => els.map(el => el.dataset.asset)')),
                         {'string-modes', 'string-chapters'})
        expect(p.locator('[data-origin=original][data-rights=pending][data-revision="1"]')).to_have_count(
            assets.count())
        p.locator('.ok-text').tap()
        p.locator('#trial-length').select_option('1')
        p.locator('[data-chapter]').nth(2).tap()
        p.locator('[data-transcript] summary').tap()
        p.locator('[data-play]').tap()
        expect(p.locator('[data-player]')).to_have_attribute('data-state', 'playing')
        p.locator('#trial-language').select_option('en')
        self.focused(p, 'trial-result')
        self.trial(p, 'en', 50, 20)
        p.locator('#return-workshop').tap()
        self.focused(p, TERM)
        expect(p.locator(':focus')).to_have_attribute('aria-expanded', 'true')
        p.locator('#open-workshop').tap()
        self.trial(p, 'en', 50, 20)
        for lang in SUPPORTED:
            if lang == 'pt-BR':
                p.locator('#trial-language').select_option(lang)
                self.focused(p, 'trial-result')
            enlarge(p)
            self.trial(p, lang, 50, 20)
            expect(p.locator('[data-text]')).to_be_checked()
            expect(p.locator('.ok-model figcaption')).to_be_hidden()
            expect(p.locator('.ok-graphic:visible')).to_have_count(0)
            expect(p.locator('[data-description] p')).to_be_visible()
            expect(p.locator('tr[aria-current=true]')).to_be_visible()
            expect(p.locator('[data-chapter]').nth(2)).to_have_attribute('aria-current', 'step')
            expect(p.locator('[data-frame]:visible figcaption')).to_be_visible()
            expect(p.locator('[data-transcript] li')).to_have_count(4)
            expect(p.locator('[data-transcript] li').last).to_be_visible()
            surface(p, root='.workshop', targets=TARGETS)
            self.layout(p)
        p.locator('[data-reset]').tap()
        self.trial(p, 'pt-BR', 100, 10)
        expect(p.locator('[data-value=settings]')).to_contain_text('0,5 m')
        p.locator('.ok-text').tap()
        expect(p.locator('.ok-model figcaption')).to_be_visible()
        p.locator('#return-result').tap()
        self.focused(p, TERM)
        self.private(p)

    def test_deep_link_without_history_or_svg_and_fresh_load(self):
        setup = "history.pushState = history.replaceState = () => { throw Error('blocked') }"
        p = self.open(ROUTE + TERM, storage='refused', no_graph=True, setup=setup)
        self.focused(p, 'heading')
        expect(p.locator('#return-workshop')).to_have_attribute('href', '#' + TERM)
        expect(p.locator('.ok-model figure')).to_be_hidden()
        expect(p.locator('[data-description] p')).to_be_visible()
        self.tab_to(p, 'trial-length')
        p.keyboard.press('End')
        p.locator('#language').select_option('pt-BR')
        self.focused(p, 'trial-length')
        p.locator('#return-workshop').click()
        self.focused(p, TERM)
        p.locator('#open-workshop').click()
        self.trial(p, 'pt-BR', 50, 20)
        p.locator('.ok-adjust summary').click()
        p.locator('#trial-tension').select_option('160')
        p.locator('#trial-density').select_option('1')
        p.locator('#trial-mode').select_option('4')
        expect(p.locator('tr[aria-current=true] bdi')).to_have_text(['4', '0,5', '800', '1,25'])
        p.locator('#return-result').click()
        self.focused(p, TERM)
        p.locator('#language').select_option('en')
        self.focused(p, TERM)
        p.locator('#open-workshop').click()
        for key, value in [('length', '1'), ('tension', '160'), ('density', '1'), ('mode', '4')]:
            expect(p.locator('#trial-' + key)).to_be_visible()
            expect(p.locator('#trial-' + key)).to_have_value(value)
        expect(p.locator('tr[aria-current=true] bdi')).to_have_text(['4', '0.5', '800', '1.25'])
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)
        p.reload()
        self.trial(p, 'en', 100, 10)

    def test_unavailable_controls_or_language_and_unrelated_story(self):
        p = self.open(ROUTE + CONCEPT, locale='ar')
        expect(p.locator('html')).to_have_attribute('dir', 'rtl')
        expect(p.locator('.workshop > [data-fallback=en]')).to_be_visible()
        expect(p.locator('.ok-lab')).to_have_attribute('lang', 'en')
        expect(p.locator('.ok-lab')).to_have_attribute('dir', 'ltr')
        self.layout(p)
        p.goto(DOCUMENT + '?lang=pt-BR-fonipa#' + ROUTE + CONCEPT)
        expect(p.locator('.workshop > [data-fallback="pt-BR"]')).to_be_visible()
        expect(p.locator('.ok-lab')).to_have_attribute('lang', 'pt-BR')
        expect(p.locator('#plain-edition')).to_have_attribute('href', 'text/string-pt-BR.html#' + CONCEPT)
        p.goto(DOCUMENT + '#' + ROUTE + 'question:more-mass/compare')
        expect(p.locator('.startup')).to_be_visible()
        p.goto(DOCUMENT + '#question:more-mass/compare')
        expect(p.locator('#open-workshop')).to_have_count(0)
        p = self.open(ROUTE + TERM, setup="window.matchMedia = undefined")
        expect(p.locator('.workshop [role=status]')).to_contain_text('could not start')
        expect(p.locator('.workshop a.quiet')).to_have_attribute('href', 'text/string-en.html#' + TERM)
        p.locator('#return-workshop').click()
        self.focused(p, TERM)

    def test_native_bookmark_switch_return_and_definition_without_scripts(self):
        p = self.open(ROUTE + TERM, scripts=False, reduced=True, width=320, mobile=True)
        p.locator('.source-choices a[hreflang=en]:visible').tap()
        p.wait_for_url(MIRROR + 'text/string-en.html#' + TERM)
        self.focused(p, TERM)
        surface(p, root='main', targets=TARGETS)
        p.locator('nav:visible a[hreflang=pt-BR]').tap()
        p.wait_for_url(MIRROR + 'text/string-pt-BR.html#' + TERM)
        self.focused(p, TERM)
        expect(p.locator('nav:visible')).to_have_count(1)
        expect(p.locator('nav:visible a').first).to_have_text('Voltar a frequência fundamental')
        expect(p.locator('.ok-model figcaption')).to_be_hidden()
        expect(p.locator('[data-description] p')).to_be_visible()
        expect(p.locator('[data-frame] figcaption:visible')).to_have_count(4)
        expect(p.locator('select:visible, button:visible, script')).to_have_count(0)
        p.locator('.all-settings > details > summary').last.tap()
        p.locator('.all-settings details details > summary:visible').nth(2).tap()
        result = p.locator('.all-settings table:visible').nth(2)
        expect(result.locator('caption')).to_contain_text('1 m · Tensão 40 N · Massa por metro 4 g/m')
        expect(result.locator('tbody tr').first.locator('bdi')).to_have_text(['1', '2', '50', '20'])
        enlarge(p)
        surface(p, root='main', targets=TARGETS)
        p.locator('nav:visible a').first.tap()
        p.wait_for_url(MIRROR + 'text/catalog-pt-BR.html#' + TERM)
        self.focused(p, TERM)
        p.keyboard.press('Space')
        p.locator(f'.string-link[href="string-pt-BR.html#{TERM}"]').tap()
        p.wait_for_url(MIRROR + 'text/string-pt-BR.html#' + TERM)
        self.focused(p, TERM)

    def test_all_settings_in_live_and_script_free_editions_match_the_ideal_model(self):
        cases = list(product([0.25, 0.5, 0.75, 1], [10, 20, 40, 80, 160], [1, 2, 4, 8], range(1, 5)))
        for lang in SUPPORTED:
            p = self.open(ROUTE + CONCEPT, locale=lang, storage='refused', reduced=True)
            p.locator('.ok-adjust summary').click()
            live = p.locator('.ok-model').evaluate("""(root, cases) => cases.map(values => {
              const fields = ['length', 'tension', 'density', 'mode'].map(key =>
                root.querySelector('[data-input=' + key + ']'));
              fields.forEach((el, i) => { el.value = String(values[i]); });
              fields.at(-1).dispatchEvent(new Event('change', {bubbles: true}));
              const selected = root.querySelectorAll('tr[aria-current=true] bdi');
              const cells = [...selected].map(cell => cell.textContent);
              const result = root.querySelector('#trial-result').innerText;
              if (cells.length !== 4 || !result.includes(cells[2] + ' Hz') ||
                  !result.includes(cells[3] + ' ms') ||
                  root.querySelector('svg desc').textContent !== root.querySelector('[data-description] p').textContent)
                throw Error('Inconsistent visible result, text description or table');
              return cells;
            })""", cases)
            self.private(p)
            text = self.open(ROUTE + CONCEPT, scripts=False)
            text.locator(f'.source-choices a[hreflang="{lang}"]:visible').click()
            text.wait_for_url(MIRROR + f'text/string-{lang}.html#' + CONCEPT)
            rows = text.locator('.all-settings tbody tr').evaluate_all(
                "rows => rows.map(row => [...row.querySelectorAll('bdi')].map(cell => cell.textContent))")
            self.assertEqual(len(rows), 320)
            self.assertEqual(live, rows)
            for (length, tension, density, mode), row in zip(cases, rows, strict=True):
                speed = math.sqrt(tension / (density / 1000))
                wavelength = 2 * length / mode
                frequency = speed / wavelength
                for value, cell in zip([mode, wavelength, frequency, 1000 / frequency], row, strict=True):
                    number = cell.replace(',', '') if lang == 'en' else cell.replace('.', '').replace(',', '.')
                    self.assertAlmostEqual(float(number), value, delta=0.000500001)


if __name__ == '__main__':
    unittest.main()
