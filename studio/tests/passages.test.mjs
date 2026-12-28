import test from 'node:test';
import assert from 'node:assert/strict';
import fixture from '../dist/fixture.json' with { type: 'json' };
import { connect, indexPassages } from '../passages.mjs';
import { dateFormat, entries, find, reviewTargets } from '../find.mjs';
import { createSession } from '../session.mjs';

const editions = new Map(Object.entries(fixture).map(([tag, view]) => [tag, indexPassages(view.pages)]));
const passage = 'question:first-leaves/compare/next-leaf';
const target = 'learning-object:seedling-stages/compare/folha';
const at = '2026-12-28T01:30:00Z';
const locale = 'pt-BR';

test('same exact paths in each edition include all levels, pathway steps, terms, detours and returns', () => {
  for (const [tag, index] of editions) {
    assert.deepEqual(new Set(index.keys()), new Set(editions.get('en').keys()));
    for (const page of fixture[tag].pages) {
      assert.equal(index.get(page.id).page, page);
      for (const step of page.details.steps ?? []) assert.ok(index.has(step));
      for (const level of page.levels) {
        assert.equal(index.get(level.target).level, level);
        for (const part of level.body) {
          if (!part.returnTo) continue;
          assert.ok(index.has(part.target));
          assert.equal(index.get(part.returnTo).term, part);
          assert.equal(index.get(part.returnTo).level, level);
        }
      }
    }
    assert.equal(index.get(target).term.target, editions.get('en').get(target).term.target);
    assert.equal(index.has('which-leaves/compare'), false);
  }
});

test('the only outbound request is one known canonical passage and the explicit locale', () => {
  const requests = [];
  const displays = [];
  const visits = [];
  const port = connect({ editions, open: request => requests.push(request),
    context: request => displays.push(request), visit: t => visits.push(t) });
  assert.ok(port.passage({ target, locale: 'en', reason: 'visit', query: 'private' }));
  assert.ok(port.passage({ target, locale }));
  assert.deepEqual(visits, [target]);
  assert.deepEqual(displays, [{ target, locale: 'en' }, { target, locale }]);
  for (const bad of ['concept:uninstalled', 'root', 'question:first-leaves/compare/no-anchor', '#'+target]) {
    assert.equal(port.requestOpen(bad, locale), false);
    assert.equal(port.passage({ target: bad, locale, reason: 'visit' }), false);
  }
  assert.equal(port.requestOpen(target, 'pt-PT'), false);
  assert.ok(port.requestOpen(target, locale));
  assert.deepEqual(requests, [{ target, locale }]);
  const fail = () => { throw new Error('private'); };
  const unavailable = connect({ editions, open: fail, visit: fail, compose: fail, context: fail });
  assert.equal(unavailable.passage({ target, locale, reason: 'visit' }), false);
  assert.equal(unavailable.requestOpen(target, locale), false);
});

test('M4 text and table suggest the same criterion but cannot submit evidence or record a visit', () => {
  const drafts = [];
  let visits = 0;
  const port = connect({ editions, visit: () => visits++, compose: item => drafts.push(item) });
  const index = editions.get(locale);
  for (const route of ['learning-object:two-checks/predict', 'learning-object:two-notes/reason']) {
    const skill = index.get(route).page.details.objective;
    assert.equal(skill, 'skill:bound-an-event');
    for (const activity of ['explain', 'apply', 'create']) {
      assert.ok(port.offer({ target: skill, activity, locale, evidence: 'pre-filled', criterion: 'other', grade: 10 }));
      assert.deepEqual(drafts.at(-1), { target: skill, activity, locale,
        criterion: index.get(skill).page.details.criterion });
    }
    assert.equal(port.offer({ target: skill, activity: 'complete', locale }), false);
  }
  assert.equal(port.offer({ target, activity: 'apply', locale }), false);
  assert.equal(drafts.length, 6);
  assert.equal(visits, 0);
});

test('disabled, empty, partially restored, paused and cleared snapshots cannot filter guest requests', () => {
  const session = createSession({ clock: () => at });
  const requests = [];
  const port = connect({ editions, open: item => requests.push(item), context: () => {},
    visit: t => session.dispatch({ type: 'visit', target: t }) });
  const routes = [...editions].flatMap(([language, index]) =>
    [...index.keys()].map(t => ({ target: t, locale: language })));
  const before = JSON.stringify(fixture);
  for (const setup of [
    () => {},
    () => session.dispatch({ type: 'record', enabled: true }),
    () => session.dispatch({ type: 'record', enabled: false }),
    () => session.dispatch({ type: 'forget' }),
    () => session.dispatch({ type: 'bookmark', target: 'concept:unavailable' }),
    () => session.closeTab(),
  ]) {
    setup();
    requests.length = 0;
    for (const item of routes) {
      assert.ok(port.requestOpen(item.target, item.locale));
      assert.ok(port.passage({ ...item, reason: 'visit' }));
    }
    assert.deepEqual(requests, routes);
    assert.equal(JSON.stringify(fixture), before);
  }
});

test('local search keeps original indices, exact accents, domains, vocabulary, mixed scripts and dates', () => {
  const session = createSession({ clock: () => at });
  session.dispatch({ type: 'record', enabled: true });
  for (const t of [target, passage, 'concept:plant-root', 'concept:polynomial-root', 'concept:uninstalled']) {
    session.dispatch({ type: 'visit', target: t });
  }
  const visits = entries(session.snapshot(), 'visits', editions.get(locale));
  assert.deepEqual(visits.map(v => v.index), [4, 3, 2, 1, 0]);
  for (const word of ['germinacao', 'GERMINAÇÃO'.normalize('NFD')]) {
    assert.deepEqual(find(visits, { locale, query: word }).map(row => row.index), [0]);
  }
  assert.deepEqual(find(visits, { locale, query: 'raiz' }).map(row => row.index), [3, 2]);
  assert.equal(find(visits, { locale, subject: 'math-reasoning' })[0].index, 3);
  assert.equal(find(visits, { locale, query: 'uninstalled' })[0].index, 4);
  for (const reflection of ['avó', 'avô', 'جذر + x', 'avo']) {
    session.dispatch({ type: 'reflect', target, reflection });
  }
  const reports = entries(session.snapshot(), 'selfReports', editions.get(locale));
  for (const query of ['avó', 'avô', 'جذر + x', 'avo']) {
    assert.deepEqual(find(reports, { locale, query }).map(row => row.data.reflection), [query]);
  }
  assert.deepEqual(find(reports.slice(1), { locale, query: 'avo' }).map(row => row.data.reflection),
    ['avô', 'avó']);
  assert.match(dateFormat(locale, 'America/Sao_Paulo').format(new Date(at)), /27\/12\/2026.*22:30/);
  assert.match(dateFormat('en', 'UTC').format(new Date(at)), /12\/28\/2026/);
});

test('review suggestions ignore exposure and use the latest deliberate work with a chosen interval', () => {
  const data = { visits: [{ target: 'concept:plant-root', at }],
    selfReports: [{ target, at }, { target: passage, at }],
    demonstrations: [{ target, at: '2027-01-04T01:30:00Z' }] };
  const later = Date.parse('2027-01-05T01:30:00Z');
  assert.deepEqual(reviewTargets(data, 30, later), []);
  assert.deepEqual(reviewTargets(data, 7, later), [passage]);
  assert.deepEqual(reviewTargets(data, 1, later), [passage, target]);
});

test('repeated text stays scoped to the field language and the current search', () => {
  const item = (text, lang) => ({ data: {}, targets: [], terms: [{ text, lang }] });
  const fallback = item('ação', 'en');
  const localized = item('ação', 'pt-BR');
  const plain = item('acao', 'pt-BR');
  const query = 'acao';
  for (const list of [[fallback, localized], [localized, fallback]]) {
    assert.deepEqual(find(list, { locale, query }), [localized]);
    assert.deepEqual(find([...list, plain], { locale, query }), [plain]);
    assert.deepEqual(find(list, { locale, query: 'ação' }), list);
    assert.deepEqual(find(list, { locale, query: 'different' }), []);
  }
});

test('M4 onProject accepts both exact sources and discards unrelated inputs without touching state', () => {
  const prompts = [];
  const unexpected = [];
  const port = connect({ editions, project: item => prompts.push(item),
    open: item => unexpected.push(item), visit: item => unexpected.push(item) });
  for (const edition of editions.keys()) {
    for (const returnTo of ['learning-object:two-notes/reason', 'learning-object:two-checks/predict']) {
      assert.ok(port.onProject('project:leaf-story', { returnTo, grade: 2, answer: 'ignored' }, edition));
      assert.deepEqual(prompts.at(-1), { target: 'project:leaf-story', returnTo, locale: edition });
    }
    for (const returnTo of [target, 'learning-object:two-notes/no-level', 'concept:plant-root', 'draw-a-timeline']) {
      assert.equal(port.onProject('project:leaf-story', { returnTo }, edition), false);
    }
    assert.equal(port.onProject('question:first-leaves', { returnTo: 'learning-object:two-notes/reason' }, edition), false);
    assert.equal(port.onProject('project:leaf-story', null, edition), false);
  }
  assert.equal(prompts.length, 2 * editions.size);
  assert.deepEqual(unexpected, []);
  assert.equal(port.passage(null), false);
});

test('a term uses the selected meaning’s subject, even when both are in one question', () => {
  const data = { learner: { bookmarks: ['question:which-root/context/algebra', 'question:which-root/context/plant'] } };
  for (const [tag, index] of editions) {
    const saved = entries(data, 'bookmarks', index);
    assert.deepEqual(find(saved, { locale: tag, subject: 'math-reasoning' }).map(item => item.index), [0]);
    assert.deepEqual(find(saved, { locale: tag, subject: 'plants' }).map(item => item.index), [1]);
  }
});
