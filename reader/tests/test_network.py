"""One authored edge order for the interactive diagram and the reading list."""

import unittest

from knowledge.reader import Reader
from reader.tests.browser import Guest, bilingual, build_files, expect


class Network(Guest):
    def edges(self, page):
        def rows(selector):
            return page.locator(selector).evaluate_all("""nodes => nodes.map(el => [
              el.dataset.node, el.dataset.edge, el.dataset.direction,
              el.querySelector('a').hash.slice(1)
            ])""")
        drawn = rows('.graph-card[data-edge]')
        self.assertEqual(drawn, rows('.connection[data-edge]'))
        return drawn

    def test_six_link_types_and_meanings_match_in_both_presentations(self):
        reader = Reader(self.package)
        page = self.open('~map', locale='pt-BR')
        types = set()
        for record in self.package['records']:
            target = record['id']
            graph = reader.neighborhood(target, 'pt-BR')
            if not graph['items']:
                continue
            with self.subTest(target=target):
                page.goto(page.url.split('#')[0] + '#~map/' + target)
                expect(page.locator('.graph-card.selected a')).to_have_attribute('href', '?lang=pt-BR#' + target)
                rows = self.edges(page)
                self.assertEqual(rows, [[item['record']['id'], item['link']['type'], item['direction'],
                                         item['record']['id']] for item in graph['items']])
                for i, entry in enumerate(graph['items']):
                    types.add(entry['link']['type'])
                    edge = entry['link']
                    card = page.locator('.connection').nth(i)
                    expect(card).to_contain_text(edge['why']['text'])
                    expect(card.locator('.relation')).to_contain_text(edge['label']['text'])
                    expect(page.locator('.wire-label').nth(i)).to_contain_text(edge['label']['text'])
                    if edge.get('advisory'):
                        expect(card.locator('.advice')).to_be_visible()
                    if edge.get('claim'):
                        expect(card.locator('a[id^=edge-claim]')).to_have_attribute('href',
                            '?lang=pt-BR#' + edge['claim'])
                    if edge.get('stance'):
                        expect(card).to_contain_text(edge['locator'])
                self.layout(page)
        self.assertEqual(types, {'causes', 'association', 'hard-prerequisite', 'soft-foundation',
                                 'application', 'evidence'})

    def test_keyboard_expand_pan_zoom_back_and_reset(self):
        p = self.open('~map/concept:true-leaf/distinguish', storage='refused')
        key = p.keyboard.press
        self.tab_to(p, 'viewport')
        before = p.locator('.diagram').get_attribute('style')
        key('ArrowRight')
        self.assertNotEqual(p.locator('.diagram').get_attribute('style'), before)
        key('+')
        expect(p.locator('.scale')).to_have_text('125%')
        key('-')
        key('0')
        self.tab_to(p, 'map-expand-0-1')
        for area in ['map', 'list']:
            expect(p.locator(f'#{area}-expand-0-1')).to_have_accessible_name(
                'Expand connections for Time interval · Mathematics and reasoning')
        key('Enter')
        self.focused(p, 'map-expand-0-1')
        expect(p.locator(':focus')).to_have_attribute('aria-expanded', 'true')
        for area in ['map', 'list']:
            expect(p.locator(f'#{area}-expand-0-1')).to_have_accessible_name(
                'Collapse connections for Time interval · Mathematics and reasoning')
        rows = self.edges(p)
        self.assertEqual(rows[-1], ['project:leaf-story', 'application', 'outgoing', 'project:leaf-story'])
        key('Tab')
        self.focused(p, 'map-link-0-1-0')
        # Tabbing to a clipped node must pan it into the diagram, not only
        # into the viewport of the whole document.
        self.assertTrue(p.locator(':focus').evaluate("""el => {
            const a = el.getBoundingClientRect(), b = el.closest('.viewport').getBoundingClientRect();
            return a.left >= b.left && a.right <= b.right && a.top >= b.top && a.bottom <= b.bottom
        }"""))
        camera = p.locator('.diagram').get_attribute('style')
        y = p.evaluate('scrollY')
        key('Enter')
        self.focused(p, 'project:leaf-story')
        p.go_back()
        self.focused(p, 'map-link-0-1-0')
        self.assertEqual(self.edges(p), rows)
        self.assertEqual(p.locator('.diagram').get_attribute('style'), camera)
        self.assertLessEqual(abs(p.evaluate('scrollY') - y), 2)
        self.tab_to(p, 'reset-map')
        key('Enter')
        self.focused(p, 'reset-map')
        self.assertEqual(len(self.edges(p)), 2)
        self.layout(p)

    def test_recenter_preserves_passage_and_restores_equivalent_list_focus(self):
        p = self.open('~map/seed-leaf/inside', storage='refused')
        expect(p.locator('#map-link-0')).to_have_attribute('href', '#concept:cotyledon/inside')
        self.tab_to(p, 'center-0-0')
        p.keyboard.press('Enter')
        self.focused(p, 'heading')
        expect(p.locator('#choose-center')).to_have_value('concept:true-leaf')
        self.tab_to(p, 'choose-center')
        p.locator('#choose-center').select_option('concept:plant-root')
        self.focused(p, 'choose-center')
        expect(p.locator('#list-link-0-0')).to_have_attribute('href', '#concept:polynomial-root')
        p.locator('#language').select_option('pt-BR')
        self.focused(p, 'choose-center')
        p.go_back()
        self.focused(p, 'choose-center')
        p.go_back()
        self.focused(p, 'center-0-0')
        self.assertTrue(p.url.endswith('?lang=pt-BR#~map/concept:cotyledon/inside'))
        p.locator('#map-link-0-0').click()
        self.focused(p, 'concept:true-leaf')
        p.locator('#show-map').click()
        p.go_back()
        self.focused(p, 'list-link-0-0')
        expect(p.locator('.visual')).to_be_hidden()
        self.layout(p)

    def test_keyboard_relationship_label_explains_the_claim_and_restores_focus(self):
        p = self.open('~map/concept:seed-swelling/observe', storage='refused', reduced=True)
        press = p.keyboard.press
        self.tab_to(p, 'map-why-0-0')
        label = p.locator('#map-why-0-0')
        camera = p.locator('.diagram').get_attribute('style')
        expect(label).to_have_attribute('aria-expanded', 'false')
        press('Enter')
        self.focused(p, 'map-reason')
        expect(label).to_have_attribute('aria-expanded', 'true')
        note = p.locator('#map-explanation')
        expect(note).to_contain_text(label.get_attribute('title'))
        expect(note.locator('.edge-claim')).to_have_attribute('data-route', 'claim:water-swelling')
        self.tab_to(p, 'map-claim-0-0')
        press('Enter')
        self.focused(p, 'claim:water-swelling')
        p.go_back()
        self.focused(p, 'map-claim-0-0')
        press('Escape')
        self.focused(p, 'map-why-0-0')
        expect(label).to_have_attribute('aria-expanded', 'false')
        expect(note).to_be_hidden()
        self.assertEqual(p.locator('.diagram').get_attribute('style'), camera)
        press('Space')
        p.locator('#language').select_option('pt-BR')
        expect(note).to_contain_text('Por que se conectam')
        expect(note).to_contain_text(label.get_attribute('title'))
        self.tab_to(p, 'map-return')
        press('Enter')
        self.focused(p, 'map-why-0-0')
        self.layout(p)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(p.evaluate('storageAccess'), [])

    def test_touch_relationship_exposes_locator_and_returns_in_list_only_mode(self):
        p = self.open('~map/claim:water-swelling', mobile=True, width=320, storage='refused')
        p.locator('#map-why-0-0').tap()
        self.focused(p, 'map-reason')
        expect(p.locator('#map-explanation .evidence')).to_contain_text('Water, second bullet')
        p.locator('#map-fact-0-0').tap()
        self.focused(p, 'source:missouri')
        p.locator('#show-map').tap()
        p.go_back()
        self.focused(p, 'list-link-0-0')
        expect(p.locator('#map-explanation')).to_be_hidden()
        expect(p.locator('.connection .evidence')).to_contain_text('Water, second bullet')
        p.locator('#show-map').tap()
        p.locator('#map-return').tap()
        self.focused(p, 'map-why-0-0')
        self.layout(p)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(p.evaluate('storageAccess'), [])

    def test_no_graph_uses_ordered_list_claim_evidence_source_and_return(self):
        p = self.open('~map/concept:seed-swelling/observe', no_graph=True, mobile=True, width=320)
        expect(p.locator('.visual')).not_to_be_visible()
        expect(p.locator('#show-map')).to_have_count(0)
        self.tab_to(p, 'edge-claim-0-0')
        p.keyboard.press('Enter')
        self.focused(p, 'claim:water-swelling')
        expect(p.locator('.scope')).to_contain_text('No claim about viability')
        self.tab_to(p, 'list-link-0-0')
        p.keyboard.press('Enter')
        self.focused(p, 'source:missouri')
        expect(p.locator('.source-info')).to_contain_text('University of Missouri')
        expect(p.locator('.evidence')).to_contain_text('Water, second bullet')
        p.go_back()
        self.focused(p, 'list-link-0-0')
        p.go_back()
        self.focused(p, 'edge-claim-0-0')
        self.tab_to(p, 'map-sources')
        p.keyboard.press('Enter')
        expect(p.locator('.source-explanation')).to_contain_text('Water, second bullet')
        self.tab_to(p, 'map-source-0')
        p.keyboard.press('Enter')
        self.focused(p, 'source:missouri')
        p.go_back()
        self.focused(p, 'map-source-0')
        self.layout(p)

    def test_touch_drag_pinch_expand_switch_and_list(self):
        p = self.open('~map/concept:cotyledon', mobile=True, storage='refused')
        p.locator('.viewport').scroll_into_view_if_needed()
        box = p.locator('.viewport').bounding_box()
        x, y = round(box['x'] + box['width'] / 2), round(box['y'] + box['height'] / 2)
        client = p.context.new_cdp_session(p)
        def pointers(event, *points):
            client.send('Input.dispatchTouchEvent', {'type': event, 'touchPoints': [
                {'x': a, 'y': b, 'id': i} for i, (a, b) in enumerate(points)]})
        before = p.locator('.diagram').get_attribute('style')
        pointers('touchStart', (x, y))
        pointers('touchMove', (x + 50, y - 30))
        pointers('touchEnd')
        self.assertNotEqual(p.locator('.diagram').get_attribute('style'), before)
        scale = p.locator('.scale').inner_text()
        pointers('touchStart', (x - 35, y), (x + 35, y))
        pointers('touchMove', (x - 55, y), (x + 55, y))
        pointers('touchEnd')
        self.assertNotEqual(p.locator('.scale').inner_text(), scale)
        p.locator('#fit-map').tap()
        p.locator('#map-expand-0-0').tap()
        expect(p.locator('#map-expand-0-0')).to_have_attribute('aria-expanded', 'true')
        self.assertEqual(len(self.edges(p)), 3)
        p.locator('#language').select_option('pt-BR')
        self.focused(p, 'map-expand-0-0')
        self.assertEqual(len(self.edges(p)), 3)
        p.locator('#show-map').tap()
        expect(p.locator('.visual')).to_be_hidden()
        p.locator('#list-expand-0-0').tap()
        self.assertEqual(len(self.edges(p)), 2)
        p.locator('#list-link-0-0').tap()
        self.focused(p, 'concept:true-leaf')
        expect(p.locator('.visual')).to_be_hidden()
        p.go_back()
        self.focused(p, 'list-link-0-0')
        self.layout(p)

    def test_every_hidden_neighbor_reachable_and_empty_place(self):
        data = bilingual()
        for other in ['concept:imbibition', 'concept:plant-root', 'concept:polynomial-root',
                      'concept:seed-swelling', 'project:leaf-story']:
            data['links'].append({'from': 'concept:true-leaf', 'to': other, 'type': 'association',
                                  'why': {'en': 'Fictional extra edge for pagination only.',
                                          'pt-BR': 'Relação fictícia para testar a paginação.'}})
        p = self.open('~map/concept:true-leaf', files=build_files(data))
        self.assertEqual(len(self.edges(p)), 3)
        self.tab_to(p, 'list-more-0')
        p.keyboard.press('Enter')
        self.assertEqual(len(self.edges(p)), 6)
        self.focused(p, 'list-link-0-3')
        p.locator('#map-more-0').focus()
        p.keyboard.press('Space')
        self.focused(p, 'map-link-0-6')
        self.assertEqual(len(self.edges(p)), 7)
        self.assertEqual(p.locator('.more-connections').count(), 0)
        p.goto(p.url.split('#')[0] + '#~map/skill:bound-an-event')
        expect(p.locator('#connections')).to_contain_text('No direct connections')
        p.locator('#connections a').click()
        self.focused(p, 'skill:bound-an-event')


if __name__ == '__main__':
    unittest.main()
