"""End-to-end guest journeys through the ordinary static build in Chromium."""

import re
import tempfile
import unittest
from pathlib import Path

from knowledge.formats import Invalid, encode
from reader.__main__ import build
from reader.tests.browser import DOCUMENT, Guest, bilingual, build_files, expect
from tests.support import record
from tests.test_reader import targets

START = 'question:first-leaves/compare/next-leaf'
MIDDLE = 'concept:true-leaf/distinguish'
PAIR = MIDDLE + '/pair'
END = 'concept:cotyledon/inside'
ROOTS = 'question:which-root/context'
BLOCK_HISTORY = """
    for (const method of ['replaceState', 'pushState', 'go']) {
      history[method] = () => { throw new DOMException('history disabled', 'SecurityError'); };
    }
"""


def element(page, id):
    return page.locator(f'[id="{id}"]')


class Journeys(Guest):
    def test_each_cold_link_and_alias_and_step_without_storage(self):
        p = self.open(storage='refused', mobile=True, width=320)
        paths = list(targets(self.package))
        for lang, query in [('en', ''), ('pt-BR', 'lang=pt-BR&')]:
            for index, (path, canonical) in enumerate(paths):
                # A transport timeout must fail the test immediately. Starting
                # another load on the same page would interrupt a pending one.
                p.goto(DOCUMENT + f'?{query}cold={index}#' + path)
                with self.subTest(lang=lang, path=path):
                    expect(p.locator(':focus')).to_have_id(canonical)
                    self.assertEqual(p.evaluate('location.hash'), '#' + canonical)
                    self.assertEqual(p.evaluate('document.documentElement.lang'), lang)
                    self.assertEqual(p.evaluate('storageAccess'), [])
                    self.assertEqual(p.locator('.fallback, .unreviewed, .notice').count(), 0)
                    self.layout(p)
        self.assertEqual(len(self.requests), 1 + 2 * len(paths))
        self.assertEqual(p.context.cookies(), [])

    def test_incomplete_candidate_leaves_previous_portuguese_depth_open(self):
        path = 'learning-object:two-checks/predict'
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / 'input.json'
            source.write_bytes(encode(self.package))
            old = base / 'first'
            build(old, source)
            p = self.open(path, storage='refused', mobile=True, locale='pt-BR',
                          files={'index.html': (old / 'index.html').read_bytes()})
            for fault in ('caption', 'revision', 'rights', 'review'):
                with self.subTest(fault=fault):
                    data = bilingual()
                    row = record(data, 'learning-object:two-checks')
                    if fault == 'caption':
                        del row['representation']['caption']['pt-BR']
                    elif fault == 'revision':
                        row['editorial']['revision'] += 1
                        row['editorial']['approval']['revision'] += 1
                    elif fault == 'rights':
                        del row['editorial']['rights']
                    else:
                        del row['editorial']['approval']['languageQualification']
                    source.write_bytes(encode(data))
                    with self.assertRaises(Invalid):
                        build(base / 'next', source)
                    self.assertFalse((base / 'next').exists())
                    self.assertEqual((old / 'index.html').read_bytes(), self.files['index.html'])
                    p.reload()
                    self.focused(p, path)
                    expect(p.locator('.prose')).to_have_attribute('lang', 'pt-BR')
                    expect(p.get_by_role('columnheader')).to_have_text(
                        ['Dia', 'Cotilédones visíveis', 'Folhas verdadeiras visíveis'])
                    self.assertEqual(p.evaluate('storageAccess'), [])

    def test_direct_invalid_targets_never_redirect_to_a_lesson(self):
        p = self.open('root')
        for path in ('root', 'seed-leaf/unknown', 'which-leaves/compare/no',
                     'seed-leaf/inside/x/y', 'unknown', '%E4', '~map/foo', 'source:nist/depth'):
            with self.subTest(path=path):
                p.goto(DOCUMENT + '#' + path)
                expect(p.locator('h1')).to_have_text('This passage is unavailable')
                self.assertEqual(p.locator('.article').count(), 0)
        p.locator('main .primary').click()
        self.focused(p, 'search')

    def test_nested_detours_language_back_forward_and_explicit_returns(self):
        p = self.open(START, storage='refused', reduced=True)
        press = p.keyboard.press
        self.focused(p, START)
        for start, deep in ((START, MIDDLE), (PAIR, END)):
            self.tab_to(p, start)
            press('Space')
            expect(element(p, start)).to_have_attribute('aria-expanded', 'true')
            expect(element(p, 'meaning-' + start)).to_be_visible()
            press('Tab')
            self.focused(p, 'dive-' + start)
            press('Enter')
            self.focused(p, deep)
        # The local selector follows the explicit Return link at this depth.
        self.tab_to(p, 'language-' + END)
        press('End')
        self.focused(p, END)
        self.assertEqual(p.locator('html').get_attribute('lang'), 'pt-BR')
        self.assertIn('Antes de a semente se abrir', element(p, END).inner_text())
        for target in (PAIR, START):
            p.go_back()
            self.focused(p, target)
            self.assertTrue(p.url.endswith('?lang=pt-BR#' + target))
            expect(element(p, target)).to_have_attribute('aria-expanded', 'false')
        p.go_forward()
        self.focused(p, PAIR)
        p.go_forward()
        self.focused(p, END)
        for target in (PAIR, START):
            self.tab_to(p, 'return-term')
            expect(p.locator(':focus')).to_have_attribute('href', '?lang=pt-BR#' + target)
            press('Enter')
            self.focused(p, target)
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def test_return_from_depth_in_same_record_then_outer_occurrence(self):
        package = bilingual()
        concept = record(package, 'concept:true-leaf')
        inner = MIDDLE + '/closer'
        for lang, body in concept['levels'][0]['body'].items():
            body.extend([' · ', {'text': concept['label'][lang], 'anchor': 'closer',
                                 'target': concept['id'], 'level': 'limits'}])
        p = self.open(START, files=build_files(package), storage='refused')
        for anchor, target in [(START, MIDDLE), (inner, 'concept:true-leaf/limits')]:
            element(p, anchor).click()
            element(p, 'dive-' + anchor).click()
            self.focused(p, target)
        p.locator('#language').select_option('pt-BR')
        for anchor in (inner, START):
            p.locator('#return-term').click()
            self.focused(p, anchor)
            self.assertEqual(p.url.split('#')[1], anchor)
        self.assertEqual(p.evaluate('storageAccess'), [])

    def test_repeated_term_after_translation_reorder_and_literal_markup(self):
        package = bilingual()
        question = record(package, 'question:first-leaves')
        original = question['levels'][0]
        for lang, body in original['body'].items():
            term = next(run for run in body if isinstance(run, dict) and run.get('anchor') == 'seed-leaf')
            copy = {**term, 'anchor': 'seed-leaf-again'}
            if lang == 'pt-BR':
                body[:0] = ['Reveja o ', copy, '. ']
            else:
                body.extend([' Revisit the ', copy, '.'])
        literal = '</script><img src="https://invalid.test/unexpected">@@SCRIPT@@'
        question['summary']['en'] += ' ' + literal
        anchor = 'question:first-leaves/compare/seed-leaf-again'
        p = self.open(anchor, files=build_files(package), storage='refused')
        self.focused(p, anchor)
        expect(p.locator('.answer')).to_contain_text(literal)
        self.assertEqual(p.locator('img').count(), 0)
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('Occurrence 2 of 2.*Revisit'))
        p.keyboard.press('Enter')
        p.keyboard.press('Tab')
        p.keyboard.press('Enter')
        self.focused(p, END)
        p.locator('#language').select_option('pt-BR')
        expect(p.locator('#return-term')).to_have_accessible_name(re.compile('Ocorrência 1 de 2.*Reveja'))
        p.locator('#return-term').click()
        self.focused(p, anchor)
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('Ocorrência 1 de 2.*Reveja'))
        self.layout(p)

    def test_navigation_survives_history_api_denial_and_no_storage(self):
        p = self.open(START, storage='refused', mobile=True, setup=BLOCK_HISTORY)
        element(p, START).tap()
        element(p, 'dive-' + START).tap()
        self.focused(p, MIDDLE)
        p.locator('#language').select_option('pt-BR')
        p.locator('#back').tap()
        self.focused(p, START)
        expect(element(p, START)).to_have_attribute('aria-expanded', 'false')
        expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
        p.locator('#forward').tap()
        self.focused(p, MIDDLE)
        expect(p.locator('#return-term')).to_have_attribute('href', '?lang=pt-BR#' + START)
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def test_crossing_subject_and_depth_links_keeps_keyboard_passage_returns(self):
        for blocked in (False, True):
            with self.subTest(history_blocked=blocked):
                p = self.open(START, storage='refused', setup=BLOCK_HISTORY if blocked else '', reduced=True)
                press = p.keyboard.press
                self.focused(p, START)
                press('Space')
                press('Tab')
                self.focused(p, 'dive-' + START)
                press('Enter')
                self.focused(p, MIDDLE)
                self.tab_to(p, 'language', reverse=True)
                press('End')
                expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
                self.focused(p, MIDDLE)
                for action, passage in [('back', START), ('forward', MIDDLE), ('back', START)]:
                    self.tab_to(p, action, reverse=True)
                    press('Enter')
                    self.focused(p, passage)
                    expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
                    if not blocked:
                        self.assertTrue(p.url.endswith('?lang=pt-BR#' + passage))
                # Following a subject deliberately should still restore its link.
                self.tab_to(p, 'domain-plants', reverse=True)
                press('Enter')
                expect(p.locator('.results')).to_be_visible()
                self.tab_to(p, 'back', reverse=True)
                press('Enter')
                self.focused(p, 'domain-plants')
                self.assertEqual(p.evaluate('storageAccess'), [])
                self.assertEqual(len(self.requests), 1)

    def test_supported_languages_and_reflow_with_enlarged_text_and_forced_colors(self):
        p = self.open(width=320, storage='refused', reduced=True)
        p.emulate_media(forced_colors='active')
        p.evaluate("document.documentElement.style.fontSize='200%'")
        expect(p.locator('#language option')).to_have_count(2)
        self.assertEqual(p.locator('#language option').evaluate_all('els => els.map(o => o.value)'), ['en', 'pt-BR'])
        self.layout(p)
        for path in ('~subjects', '~references', '~map', 'question:which-root/context/plant',
                     'learning-object:two-checks/predict', 'learning-object:seedling-stages/compare/folha'):
            with self.subTest(path=path):
                p.goto(p.url.split('#')[0] + '#' + path)
                p.locator('#language').select_option('pt-BR')
                self.layout(p)
                self.assertEqual(p.locator('.fallback, .unreviewed, .notice').count(), 0)
                if not path.startswith('~'):
                    expect(p.locator('.prose')).to_have_attribute('lang', 'pt-BR')
                    expect(p.locator('h1 bdi')).to_have_attribute('lang', 'pt-BR')
                p.locator('#language').select_option('en')
                self.assertEqual(p.locator('.fallback, .unreviewed, .notice').count(), 0)
                self.layout(p)
        self.assertEqual(p.evaluate('storageAccess'), [])
        p.goto(DOCUMENT + '?lang=pt-PT#' + END)
        expect(p.locator('.notice')).to_contain_text('Language preview')
        expect(p.locator('.passage .fallback').first).to_be_visible()

    def test_search_question_two_senses_cross_domain_and_return_twice(self):
        p = self.open(storage='corrupt')
        self.tab_to(p, 'search')
        press = p.keyboard.press
        p.keyboard.type('Does root always mean the same thing?')
        press('Enter')
        self.focused(p, 'results-count')
        press('Tab')
        self.focused(p, 'result-question:which-root')
        press('Enter')
        self.focused(p, 'question:which-root')
        anchor = ROOTS + '/plant'
        self.tab_to(p, anchor)
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('root definition.*Botany'))
        press('Space')
        expect(element(p, 'meaning-' + anchor)).to_have_accessible_name(re.compile('root definition.*Botany'))
        expect(p.locator('.meaning-text:visible')).to_contain_text('take up water')
        press('Escape')
        self.focused(p, anchor)
        press('Enter')
        press('Tab')
        press('Enter')
        self.focused(p, 'concept:plant-root/functions')
        self.tab_to(p, 'list-link-0-0')
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('Root.*Mathematics'))
        press('Enter')
        self.focused(p, 'concept:polynomial-root')
        expect(p.locator('.answer')).to_contain_text('polynomial equal zero')
        for expected in ('list-link-0-0', anchor, 'result-question:which-root'):
            p.go_back()
            self.focused(p, expected)
        self.assertEqual(p.locator('#search').input_value(), 'Does root always mean the same thing?')
        self.assertEqual(p.evaluate("localStorage.getItem('open-knowledge.learner/1')"), '{invalid')
        p.evaluate('localStorage.clear()')
        p.go_forward()
        self.focused(p, anchor)
        self.assertEqual(p.evaluate('localStorage.length'), 0)
        self.assertEqual(len(self.requests), 1)

    def test_suggestions_subject_counts_and_more_results_restore_the_match(self):
        p = self.open(storage='refused')
        key = p.keyboard.press
        key('Tab')
        self.focused(p, 'skip')
        key('Enter')
        expect(p.locator(':focus')).to_have_id('main')
        self.tab_to(p, 'search')
        p.keyboard.type('root')
        key('ArrowDown')
        self.focused(p, 'suggest-concept:plant-root')
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('Botany'))
        key('ArrowDown')
        suggestion = 'suggest-concept:polynomial-root'
        self.focused(p, suggestion)
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('Mathematics'))
        key('Enter')
        self.focused(p, 'concept:polynomial-root')
        p.go_back()
        self.focused(p, suggestion)
        key('Escape')
        self.focused(p, 'search')
        expect(p.locator('#suggestions')).to_be_hidden()
        p.locator('#nav-subjects').click()
        subject = p.locator('#subject-plants')
        total = int(subject.locator('.count').inner_text())
        subject.click()
        expect(p.locator('#filter-subject')).to_have_value('plants')
        expect(p.locator('#results-count')).to_contain_text(str(total))
        p.locator('#show-more').click()
        thirteenth = p.locator('.result h3 a').nth(12).get_attribute('id')
        self.focused(p, thirteenth)
        key('Enter')
        p.go_back()
        self.focused(p, thirteenth)
        self.assertTrue(p.url.endswith('#~subject/plants'))
        self.assertEqual(list(p.evaluate('history.state')), ['atlas'])
        p.locator('#search').fill('#seed-leaf/inside')
        p.locator('.result h3 a').first.click()
        self.focused(p, END)
        p.go_back()
        expect(p.locator('#search')).to_have_value('#seed-leaf/inside')
        self.assertNotIn('seed-leaf', p.url)
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.layout(p)

    def test_mixed_script_criteria_regional_fallback_and_rtl(self):
        p = self.open('~search', mobile=True, locale='ar-EG', width=320, files=build_files())
        expect(p.locator('html')).to_have_attribute('dir', 'rtl')
        p.locator('#search').fill('root جذر')
        p.locator('#filter-kind').select_option('concept')
        self.assertEqual(p.locator('.result').count(), 2)
        p.locator('#filter-subject').select_option('math-reasoning')
        expect(p.locator('.result')).to_have_count(1)
        p.locator('.result h3 a').tap()
        self.focused(p, 'concept:polynomial-root')
        expect(p.locator('[data-fallback=ar]').first).to_be_visible()
        p.locator('#language').select_option('ar')
        expr = p.locator('.prose bdi[lang=zxx]')
        expect(expr.first).to_have_css('unicode-bidi', 'isolate')
        expect(expr.first).to_have_css('direction', 'ltr')
        expect(p.locator('.prose')).to_have_css('direction', 'rtl')
        self.layout(p)
        p.locator('#back').tap()
        expect(p.locator('#search')).to_have_value('root جذر')
        expect(p.locator('#filter-subject')).to_have_value('math-reasoning')
        expect(p.locator('html')).to_have_attribute('lang', 'ar')
        expect(p.locator('#forward')).to_be_visible()
        p.locator('#forward').tap()
        expect(p.locator('h1')).to_contain_text('جذر')
        self.layout(p)

    def test_keyboard_same_term_switch_and_original_fallback(self):
        anchor = ROOTS + '/algebra'
        p = self.open(anchor, locale='PT-br', width=320, mobile=True, files=build_files())
        self.focused(p, anchor)
        expect(p.locator(':focus')).to_have_accessible_name(re.compile('raiz definição.*Matemática'))
        p.keyboard.press('Enter')
        self.tab_to(p, 'language-' + anchor)
        p.keyboard.press('Home')
        self.focused(p, anchor)
        expect(p.locator(':focus')).to_have_attribute('aria-expanded', 'true')
        expect(p.locator('.meaning-text:visible')).to_contain_text('polynomial')
        p.locator('#language').select_option('ar')
        self.focused(p, anchor)
        self.assertEqual(p.url.split('#')[1], anchor)
        expect(p.locator('.prose')).to_have_attribute('dir', 'rtl')
        p.keyboard.press('Escape')
        expect(p.locator(':focus')).to_have_attribute('aria-expanded', 'false')
        self.layout(p)
        p.goto(DOCUMENT + '?lang=es-MX#learning-object:seedling-stages/compare/folha')
        expect(p.locator('h1 > .field > bdi[lang=es]')).to_be_visible()
        expect(p.locator('.prose')).to_have_attribute('lang', 'pt-BR')
        expect(p.locator('.prose')).to_contain_text('2,5 cm')
        expect(p.locator('.passage > .fallback').first).to_contain_text('Português do Brasil')
        expect(p.locator(':focus')).to_have_accessible_description(re.compile('Português do Brasil'))
        p.locator('#language').select_option('en')
        self.focused(p, 'learning-object:seedling-stages/compare/folha')
        self.assertIn('Português do Brasil', p.locator('#announce').inner_text())
        expect(p.locator('#announce bdi[lang="pt-BR"]')).to_have_text('Português do Brasil')
        heading = p.locator('.passage h2')
        expect(heading).to_have_accessible_name('O que as anotações mostram?')
        expect(heading).to_have_accessible_description('Translation unavailable for English. Showing Português do Brasil.')
        self.layout(p)

    def test_optional_pathway_last_step_first_and_reusable_activity(self):
        for mobile in (False, True):
            with self.subTest(mobile=mobile):
                p = self.open('pathway:looking-for-leaves', mobile=mobile, storage='refused')
                steps = p.locator('.steps ol a')
                self.assertEqual(steps.count(), 5)
                self.assertEqual(steps.last.get_attribute('href'), '#project:leaf-story')
                if mobile:
                    steps.last.tap()
                else:
                    self.tab_to(p, 'step-project:leaf-story')
                    p.keyboard.press('Enter')
                self.focused(p, 'project:leaf-story')
                p.locator('#hint-0').click()
                expect(p.locator('.hints details[open] p')).to_contain_text('fictional notes')
                p.locator('#path-previous').click()
                self.focused(p, 'learning-object:two-checks')
                expect(p.get_by_role('table')).to_be_visible()
                self.assertEqual(p.get_by_role('cell').all_inner_texts(), ['4', '2', '0', '6', '2', '1'])
                p.locator('#language').select_option('pt-BR')
                expect(p.get_by_role('columnheader')).to_have_text(
                    ['Dia', 'Cotilédones visíveis', 'Folhas verdadeiras visíveis'])
                p.locator('#all-steps').click()
                expect(p.locator('.steps ol a')).to_have_count(5)
                p.locator('.steps ol a').nth(2).click()
                expect(p.locator('h1')).to_have_id('concept:time-interval')
                self.layout(p)
                self.assertEqual(p.evaluate('storageAccess'), [])

    def test_wide_table_by_keyboard_and_rows_survive_language_change(self):
        path = 'learning-object:two-checks/predict'
        p = self.open(path, width=320, storage='refused', reduced=True)
        p.evaluate("document.documentElement.style.fontSize='200%'")
        wrap = p.locator('.table-wrap')
        self.assertTrue(wrap.evaluate('el => el.scrollWidth > el.clientWidth'))
        self.tab_to(p, 'read-rows')
        p.keyboard.press('Shift+Tab')
        expect(wrap).to_be_focused()
        p.keyboard.press('ArrowRight')
        expect(wrap).not_to_have_js_property('scrollLeft', 0)
        self.assertTrue(wrap.evaluate("""el => {
          const caption = el.querySelector('caption').getBoundingClientRect();
          const region = el.getBoundingClientRect();
          return caption.left >= region.left - 1 && caption.right <= region.right + 1;
        }"""))
        p.keyboard.press('Tab')
        self.focused(p, 'read-rows')
        p.keyboard.press('Space')
        expect(p.locator('.table-rows li')).to_have_count(2)
        expect(p.locator('#read-rows')).to_have_text('Read each row as text')
        p.locator('#language').select_option('pt-BR')
        self.focused(p, 'read-rows')
        expect(p.locator('#read-rows')).to_have_text('Ler cada linha em texto')
        expect(p.locator('.table-rows li').last).to_be_visible()
        self.assertEqual(p.locator('.table-rows dt').all_inner_texts(),
                         ['Dia', 'Cotilédones visíveis', 'Folhas verdadeiras visíveis'] * 2)
        self.assertEqual(p.locator('.table-rows dd').all_inner_texts(), ['4', '2', '0', '6', '2', '1'])
        self.assertEqual(p.evaluate('location.hash'), '#' + path)
        self.layout(p)
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def test_portuguese_hint_fits_after_resizing_without_losing_the_query(self):
        p = self.open(locale='pt-BR', width=1366, storage='refused')
        search = p.locator('#search')
        label = p.locator('label[for=search]')

        def viewport(width):
            p.set_viewport_size({'width': width, 'height': 840})

        for route in ('', '~search', '~references'):
            if route:
                p.goto(DOCUMENT + '?lang=pt-BR#' + route)
            refs = route == '~references'
            full = 'Buscar títulos, conceitos ou editoras' if refs else 'Faça uma pergunta ou busque um termo'
            short = 'Busque uma fonte' if refs else 'Faça uma pergunta'
            expect(search).to_have_attribute('placeholder', full)
            for width in (951, 729, 390, 320):
                with self.subTest(route=route, width=width):
                    viewport(width)
                    # Measure with the placeholder font independently of the
                    # reader's sizing spans, including the tablet grid break.
                    fits = search.evaluate("""async el => {
                      await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
                      const text = document.createElement('canvas').getContext('2d');
                      text.font = getComputedStyle(el, '::placeholder').font;
                      const style = getComputedStyle(el);
                      const usable = el.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
                      return el.placeholder !== '' && text.measureText(el.placeholder).width <= usable;
                    }""")
                    self.assertTrue(fits)
                    expect(search).to_have_accessible_name(full)
                    self.layout(p)
            expect(search).to_have_attribute('placeholder', short)
            p.evaluate("document.documentElement.style.fontSize='200%'")
            expect(label).to_be_visible()
            expect(label).to_have_text(full)
            expect(search).to_have_attribute('placeholder', '')
            expect(search).to_have_accessible_name(full)
            self.layout(p)
            p.evaluate("document.documentElement.style.fontSize=''")
            search.fill('raiz')
            search.evaluate('el => el.setSelectionRange(1, 3)')
            viewport(1366)
            expect(search).to_have_attribute('placeholder', full)
            expect(label).to_be_hidden()
            expect(search).to_be_focused()
            expect(search).to_have_value('raiz')
            self.assertEqual(search.evaluate('el => [el.selectionStart, el.selectionEnd]'), [1, 3])
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def test_cold_source_notice_follows_the_browser_and_keeps_connection_advice(self):
        p = self.open('source:embrapa-hortalicas', storage='refused', offline=True)
        titles = record(self.package, 'source:embrapa-hortalicas')['label']
        expect(p.locator('.article h1')).to_have_text(titles['en'])
        expect(p.locator('.source-info .original-title bdi')).to_have_text(titles['pt-BR'])
        expect(p.locator('.source-info .original-title bdi')).to_have_attribute('lang', 'pt-BR')
        note = p.locator('.source-info .offline')
        advice = 'External links require a connection.'
        expect(p.locator('.source-info')).to_contain_text(advice)
        # Check what the document actually observed on this browser build.
        self.assertEqual(note.inner_text(), '' if p.evaluate('navigator.onLine') else
                         'You’re offline. Follow the external link when you reconnect.')
        for offline in (False, True):
            self.set_offline(p, offline)
            if offline:
                expect(note).to_contain_text('You’re offline')
            else:
                expect(note).to_be_empty()
            expect(p.locator('.source-info')).to_contain_text(advice)
        p.locator('#language').select_option('pt-BR')
        expect(note).to_contain_text('sem conexão')
        expect(p.locator('.article h1')).to_have_text(titles['pt-BR'])
        expect(p.locator('.source-info .original-title')).to_have_count(0)
        self.set_offline(p, False)
        expect(note).to_be_empty()
        expect(p.locator('.source-info')).to_contain_text('Os links externos exigem conexão.')
        self.assertEqual(p.evaluate('storageAccess'), [])
        self.assertEqual(len(self.requests), 1)

    def test_reference_discovery_citation_rights_and_locale_formatted_dates(self):
        # An intercepted document can initially report online even in an
        # offline context. Establish a real transition before the first
        # source render. All requests remain confined to the in-memory mirror.
        p = self.open('~references', mobile=True, locale='pt-BR', offline=False)
        self.set_offline(p, True)
        p.locator('#filter-format').select_option('pdf')
        p.locator('#filter-language').select_option('pt-BR')
        p.locator('#filter-subject').select_option('plants')
        p.locator('#search').fill('Embrapa')
        expect(p.locator('.result')).to_have_count(1)
        p.locator('.result summary').tap()
        expect(p.locator('.source-explanation').first).to_contain_text('p. 116')
        expect(p.locator('.source-explanation a').first).to_have_attribute('href', re.compile('#claim:'))
        p.locator('.result h3 a').tap()
        self.focused(p, 'source:embrapa-hortalicas')
        expect(p.locator('time')).to_have_text('28/12/2026')
        expect(p.locator('.source-info .external')).to_have_attribute('href', re.compile(r'https://.*\.pdf#page=117'))
        expect(p.locator('.source-info')).to_contain_text('Os links externos exigem conexão.')
        expect(p.locator('.source-info .offline')).to_contain_text('sem conexão')
        expect(p.locator('.connection .evidence')).to_contain_text('p. 116')
        expect(p.locator('.connection .evidence')).to_contain_text('A lista inicial')
        p.locator('#credits').tap()
        expect(p.locator('.credit').last).to_contain_text('Apenas referência')
        self.layout(p)
        self.set_offline(p, False)
        expect(p.locator('.source-info .offline')).to_be_empty()
        expect(p.locator('.source-info')).to_contain_text('Os links externos exigem conexão.')
        p.go_back()
        self.focused(p, 'result-source:embrapa-hortalicas')
        p.locator('#clear').tap()
        p.locator('#search').fill('impossível-zz')
        expect(p.locator('.empty')).to_be_visible()
        p.locator('#reset-empty').tap()
        p.locator('#search').fill('polynomial')
        p.locator('#related-source\\:utah-roots-concept\\:polynomial-root').tap()
        self.focused(p, 'concept:polynomial-root')
        expect(element(p, 'sources-source:utah-roots')).to_have_attribute('href', '?lang=pt-BR#source:utah-roots')
        self.assertEqual(len(self.requests), 1)

    def test_static_example_and_no_script_text_edition(self):
        files = build_files()
        p = self.open('seed-leaf/inside', files=files)
        expect(p.locator('.notice')).to_contain_text('Unpublished example')
        self.focused(p, 'concept:cotyledon/inside')
        p.locator('#language').select_option('pt-BR')
        url = p.locator('#plain-edition').get_attribute('href')
        self.assertEqual(url, 'text/catalog-pt-BR.html#concept:cotyledon/inside')
        q = self.open(files=files, scripts=False)
        q.locator('noscript + p a').click()
        expect(q.locator('h1')).to_have_text('Open Knowledge')
        self.assertTrue(q.locator('article').count() > 20)
        self.assertEqual(q.locator('form').count(), 0)
        self.assertIn('Editorial preview', q.locator('header').inner_text())

    def test_unreadable_embedded_snapshot_keeps_local_text_alternative(self):
        broken = dict(self.files)
        key = b'<script type="application/json" id="catalog">'
        broken['index.html'] = broken['index.html'].replace(key, key + b'invalid', 1)
        p = self.open(files=broken, storage='refused', expected_error='startup')
        expect(p.get_by_role('alert')).to_contain_text('The atlas could not open')
        p.get_by_role('link', name='Abrir a edição em texto').click()
        expect(p.locator('html')).to_have_attribute('lang', 'pt-BR')
        self.assertTrue(p.locator('article').count() > 20)
        self.assertEqual(len(self.requests), 2)


if __name__ == '__main__':
    unittest.main()
