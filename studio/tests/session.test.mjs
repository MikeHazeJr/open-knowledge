import test from 'node:test';
import assert from 'node:assert/strict';

import { change, empty, restore, resume } from '../learner.mjs';
import { markdown, newPage, parseMarkdown } from '../notebook.mjs';
import { createSession, storageKey } from '../session.mjs';

const at = '2026-02-28T15:30:11Z';
const clock = () => at;
const target = 'question:first-leaves/compare/seed-leaf';
const other = 'concept:uninstalled/extra';
const record = { type: 'record', enabled: true };
const visit = { type: 'visit', target };
const demo = { type: 'demonstrate', target, activity: 'explain', criterion: 'Bound it', evidence: 'After A, by B.' };
const bytes = text => new TextEncoder().encode(text);

function device() {
  const items = new Map([['unrelated', 'keep']]);
  return {
    items,
    getItem: key => items.get(key) ?? null,
    setItem: (key, value) => items.set(key, value),
    removeItem: key => items.delete(key),
  };
}

test('turning off, forgetting a subtree and deleting one event preserve unrelated work', () => {
  const start = empty();
  assert.equal(change(start, visit), start);
  let state = change(start, record);
  for (const t of [target, 'question:first-leaves/compare', 'question:first-leaves/compare-more', other]) {
    state = change(state, { ...visit, target: t, at });
  }
  state = change(state, { type: 'record', enabled: false });
  assert.equal(change(state, visit), state);
  assert.equal(resume(state), other);
  state = change(state, { type: 'bookmark', target });
  assert.equal(change(state, { type: 'bookmark', target }), state);
  state = change(state, { type: 'reflect', target, at, reflection: 'I may have confused the two.' });
  state = change(state, { ...demo, at });
  state = change(state, { type: 'forget', target: 'question:first-leaves/compare' });
  assert.deepEqual(state.visits.map(e => e.target), ['question:first-leaves/compare-more', other]);
  const cleared = change(state, { type: 'forget' });
  assert.deepEqual(cleared, { ...state, visits: [] });
  assert.equal(resume(cleared), null);
  for (const group of ['bookmarks', 'selfReports', 'demonstrations']) {
    assert.equal(cleared[group].length, 1);
    assert.deepEqual(change(cleared, { type: 'delete', group, index: 0 }), { ...cleared, [group]: [] });
  }
  assert.deepEqual(start, empty());
});

test('a visit never promotes a reflection or a demonstration, even after repeated navigation', () => {
  const session = createSession({ clock });
  session.dispatch(record);
  for (let i = 0; i < 20; i++) session.dispatch({ ...visit, evidence: 'ignored', grade: 10 });
  const { learner } = session.snapshot();
  assert.equal(learner.visits.length, 20);
  assert.deepEqual(learner.visits[0], { target, at });
  assert.deepEqual([learner.selfReports, learner.demonstrations], [[], []]);
  for (const bad of [{ activity: 'read' }, { criterion: ' ' }, { evidence: '\u200b' }, { evidence: null }]) {
    assert.throws(() => session.dispatch({ ...demo, ...bad }), /Invalid private data/);
  }
  assert.deepEqual(session.snapshot().learner, learner);
});

test('literal Markdown round-trips independent pages, fields, line endings and uninstalled routes', () => {
  const pages = ['note', 'project', 'collection'].map(kind => ({
    ...newPage(kind, [target, other]), title: 'جذر  •  Cotile\u0301done', at,
    notes: '### stage\n\n# Title\n    \n<script>never run</script>\n\n',
  }));
  Object.assign(pages[1], {
    stage: 'Revise', template: 'interval', question: 'When?', hypothesis: 'Before the second check?',
    sources: 'source:nist\nAn imaginary reference', artifact: 'sketch 2',
  });
  const raw = markdown(pages);
  assert.deepEqual(parseMarkdown(raw.replaceAll('\n', '\r\n')), pages);
  assert.equal(markdown(parseMarkdown(raw)), raw);
  for (const invalid of [raw.slice(0, -2), raw + 'extra\n', raw.replace('### title', '### unknown'),
    raw.replace('## note', '## grade'), raw.replace(other, target), raw.replace(target, 'alias')]) {
    assert.throws(() => parseMarkdown(invalid), /Invalid private data/);
  }
});

test('tab-only editing, search data, visits and two explicit exports never request storage', () => {
  let calls = 0;
  const session = createSession({ storage() { calls++; throw new Error(); }, clock });
  session.dispatch(record);
  session.dispatch(visit);
  session.dispatch(demo);
  session.edit(undefined, { ...newPage('note', [target]), title: 'Fiction', notes: 'note only' });
  const snapshot = session.snapshot();
  snapshot.pages[0].targets[0] = other;
  snapshot.learner.visits.length = 0;
  const work = session.exportFile('pages');
  const learner = session.exportFile('learner');
  assert.equal(parseMarkdown(work)[0].targets[0], target);
  assert.ok(work.includes('note only') && !work.includes('After A'));
  assert.equal(resume(restore(learner)), target);
  assert.ok(!learner.includes('note only'));
  session.closeTab();
  assert.equal(calls, 0);
  assert.deepEqual(session.snapshot().learner, empty());
});

test('import is atomic, independently scoped and never grants live recording consent', () => {
  const session = createSession({ clock });
  session.dispatch(record);
  session.dispatch(visit);
  session.edit(undefined, { ...newPage('collection'), title: 'Both roots' });
  const raw = session.exportFile('learner');
  const docs = session.exportFile('pages');
  const before = session.snapshot();
  for (const [kind, invalid] of [['learner', docs], ['pages', raw], ['learner', '{}'], ['pages', '']]) {
    assert.throws(() => session.importFile(kind, bytes(invalid)), /Invalid private file/);
    assert.deepEqual(session.snapshot(), before);
  }
  session.dispatch({ type: 'forget' });
  session.importFile('learner', bytes(raw));
  assert.equal(session.snapshot().recording, false);
  session.dispatch(visit);
  assert.equal(session.exportFile('learner'), raw);
  assert.equal(session.exportFile('pages'), docs);
  session.edit(0, null);
  session.importFile('pages', bytes(docs));
  assert.equal(session.exportFile('pages'), docs);
  assert.equal(session.exportFile('learner'), raw);
});

test('explicit browser save/open, pause, edit and delete, never touching other keys', () => {
  const store = device();
  const session = createSession({ storage: () => store, clock });
  session.dispatch(record);
  assert.ok(session.saveCopy());
  session.dispatch(visit);
  session.edit(undefined, { ...newPage('project'), title: 'Timeline', artifact: 'drawing.txt' });
  const saved = session.snapshot();
  session.closeTab();
  assert.equal(session.snapshot().attached, false);
  assert.ok(session.openCopy());
  assert.deepEqual(session.snapshot(), { ...saved, recording: false });
  session.dispatch({ type: 'forget' });
  session.edit(0, { ...saved.pages[0], title: 'Another version' });
  session.closeTab();
  session.openCopy();
  assert.deepEqual(session.snapshot().learner.visits, []);
  assert.equal(session.snapshot().pages[0].title, 'Another version');
  assert.ok(session.erase());
  assert.deepEqual(store.items, new Map([['unrelated', 'keep']]));
  assert.equal(session.snapshot().recording, false);
  assert.deepEqual(session.snapshot().learner, empty());
  assert.deepEqual(session.snapshot().pages, []);
});

test('missing and damaged copies preserve tab work and original bytes pending owner choice', () => {
  const store = device();
  const session = createSession({ storage: () => store, clock });
  session.dispatch(demo);
  const original = session.exportFile('learner');
  assert.equal(session.openCopy(), false);
  assert.equal(session.snapshot().issue, 'missing');
  for (const value of ['', '{invalid', '[]', JSON.stringify([original, 'bad notes'])]) {
    store.setItem(storageKey, value);
    assert.equal(session.openCopy(), false);
    assert.equal(session.snapshot().issue, 'corrupt');
    assert.equal(session.saveCopy(), false);
    assert.equal(session.recoveryText(), value);
    assert.equal(session.exportFile('learner'), original);
  }
});

test('unavailable, silent or full storage cannot fake a save or confirmed erase', () => {
  const store = device();
  const fail = () => { throw new Error('fictional device error'); };
  const denied = createSession({ storage: fail, clock });
  assert.equal(denied.openCopy(), false);
  assert.equal(denied.saveCopy(), false);
  denied.dispatch(demo);
  assert.equal(denied.erase(), false);
  assert.deepEqual(denied.snapshot().learner, empty());
  assert.equal(denied.snapshot().issue, 'eraseFailed');
  const session = createSession({ storage: () => store, clock });
  assert.ok(session.saveCopy());
  const original = store.getItem(storageKey);
  store.setItem = fail;
  session.dispatch(demo);
  assert.ok(session.exportFile('learner').includes(demo.evidence));
  assert.equal(store.getItem(storageKey), original);
  assert.equal(session.snapshot().issue, 'writeFailed');
  assert.equal(session.snapshot().attached, false);
  store.removeItem = () => {};
  assert.equal(session.erase(), false);
  store.items.delete(storageKey);
  store.setItem = () => {};
  assert.equal(session.saveCopy(), false);
});

test('a changed or erased browser copy cannot silently be overwritten by a stale tab', () => {
  const store = device();
  const a = createSession({ storage: () => store, clock });
  const b = createSession({ storage: () => store, clock });
  a.saveCopy();
  b.openCopy();
  a.dispatch(record);
  const before = store.getItem(storageKey);
  b.dispatch(demo);
  assert.equal(b.snapshot().issue, 'changed');
  assert.equal(store.getItem(storageKey), before);
  a.erase();
  b.dispatch(demo);
  assert.equal(store.getItem(storageKey), null);
  a.saveCopy();
  b.openCopy();
  a.erase();
  b.externalChange();
  assert.equal(b.snapshot().attached, false);
  assert.equal(b.snapshot().issue, 'changed');
});

test('discarding a broken browser copy keeps intentional tab work and pauses live recording', () => {
  const store = device();
  store.setItem(storageKey, 'broken');
  const session = createSession({ clock, storage: () => store });
  session.dispatch(demo);
  session.edit(undefined, { ...newPage('note'), title: 'Only here' });
  const saved = session.snapshot();
  assert.equal(session.openCopy(), false);
  assert.ok(session.removeCopy());
  assert.deepEqual(session.snapshot(), saved);
  assert.equal(store.getItem(storageKey), null);
  assert.ok(session.saveCopy());
  session.dispatch(record);
  assert.ok(session.removeCopy());
  assert.equal(session.snapshot().recording, false);
  assert.deepEqual(session.snapshot().pages, saved.pages);
  assert.deepEqual(store.items, new Map([['unrelated', 'keep']]));
});
