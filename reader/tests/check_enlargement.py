"""Keep a focused inline term in view through a live change of text size."""

import argparse
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from reader.tests.browser import DOCUMENT, ROOT, LocalMirror, expect
from reader.tests.check_workshop import TERM


class Enlargement(LocalMirror):
    studio = False
    workshop = False

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Both terms start below the fold when the page is scrolled to its top.
        example = cls.studio and not cls.workshop
        cls.term = 'question:first-leaves/compare/next-leaf' if example else TERM
        command = ['reader', '--example'] if example else ['reader.workshop']
        if cls.studio:
            command.append('--studio')
        with TemporaryDirectory() as temp:
            output = Path(temp) / 'edition'
            subprocess.run([sys.executable, '-m', *command, output], check=True, cwd=ROOT, capture_output=True)
            cls.files = {'index.html': (output / 'index.html').read_bytes()}

    def passage(self, *, cold=False):
        setup = """document.addEventListener('readystatechange', () => {
            document.documentElement.style.setProperty('font-size', '200%', 'important');
        }, {once: true})""" if cold else ''
        p = self.open(self.term, locale='pt-BR', width=390, height=844, mobile=True, storage='refused',
                      offline=False, reduced=True, setup=setup)
        self.set_offline(p, True)
        p.evaluate('() => document.fonts.ready.then(() => true)')
        self.assertEqual(p.evaluate('[innerWidth, innerHeight]'), [390, 844])
        self.focused(p, self.term)
        expect(p.locator('html')).to_have_css('font-size', '32px' if cold else '16px')
        return p

    def enlarge(self, p, *, away=False):
        expect(p.locator(':focus')).to_have_id(self.term)
        before = p.evaluate("""() => {
          window.originalTerm = document.activeElement;
          window.focusChanges = 0;
          addEventListener('focusin', () => focusChanges++);
          return [history.state, history.length, originalTerm.getAttribute('aria-expanded')];
        }""")
        p.evaluate("""async () => {
          document.documentElement.style.setProperty('font-size', '200%', 'important');
          await document.fonts.ready;
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        }""")
        expect(p.locator('html')).to_have_css('font-size', '32px')
        self.assertTrue(p.evaluate('document.activeElement === originalTerm && !focusChanges'))
        after = p.evaluate("[history.state, history.length, originalTerm.getAttribute('aria-expanded')]")
        self.assertEqual(before, after)
        if not away:
            self.visible(p)
        self.assertEqual(p.url, DOCUMENT + '?lang=pt-BR#' + self.term)
        self.assertEqual(p.evaluate('document.documentElement.lang'), 'pt-BR')
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def visible(self, p):
        self.layout(p)
        self.focused(p, self.term)
        top, bottom = p.locator(':focus').evaluate("""el => {
          const {top, bottom} = el.getBoundingClientRect();
          return [top, bottom];
        }""")
        self.assertGreaterEqual(top, 0)
        self.assertLessEqual(bottom, 844)

    def test_live_enlargement_without_refocusing(self):
        self.enlarge(self.passage())

    def test_cold_enlargement(self):
        self.visible(self.passage(cold=True))

    def test_scrolling_away_does_not_pull_the_reader_back(self):
        p = self.passage()
        p.evaluate('scrollTo(0, 0)')
        expect(p.locator(':focus')).not_to_be_in_viewport()
        self.enlarge(p, away=True)
        self.assertEqual(p.evaluate('scrollY'), 0)
        expect(p.locator(':focus')).not_to_be_in_viewport()

    def test_open_definition_and_next_tab_stop(self):
        p = self.passage()
        if self.studio:
            from studio.tests.test_atlas import leave, record, studio

            shell = studio(p)
            record(p, shell, 'pt-BR')
            shell.locator('#passage-toggle').press('Enter')
            shell.locator('#bookmark').press('Enter')
            leave(shell)
            self.focused(p, self.term)
        p.keyboard.press('Space')
        expect(p.locator(':focus')).to_have_attribute('aria-expanded', 'true')
        self.enlarge(p)
        p.keyboard.press('Tab')
        self.focused(p, 'dive-' + self.term)
        if self.studio:
            shell = studio(p)
            # Opening the definition is the only recorded visit.
            for group in ('visits', 'bookmarks'):
                shell.locator('#section-' + group).press('Enter')
                expect(shell.locator('#list .entry .target')).to_have_text([self.term])
            leave(shell)
            self.focused(p, self.term)
            self.assertEqual(p.evaluate('storageAccess'), [])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine', choices=('chromium', 'webkit'))
    parser.add_argument('--studio', action='store_true', help='include Studio, using the example by default')
    parser.add_argument('--workshop', action='store_true', help='keep the fixed pilot when including Studio')
    args = parser.parse_args()
    Enlargement.engine = args.engine
    Enlargement.studio = args.studio
    Enlargement.workshop = args.workshop
    unittest.main(argv=[sys.argv[0]], verbosity=2)
