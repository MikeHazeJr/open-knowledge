import { button, dialogs, el, field, hint, literal, row, select, textBox } from './dom.mjs';
import { demonstrate, pageEditor, reflect } from './editors.mjs';
import { dateFormat, entries, find } from './find.mjs';
import { connect } from './passages.mjs';
import { privacyPanel } from './privacy.mjs';
import { currentPassage, passageLink, subjectSelect } from './views.mjs';
import { copy, languages } from './words.mjs';

const pageSize = 12;
const groups = ['pages', 'bookmarks', 'visits', 'selfReports', 'demonstrations'];

function starters(scope) {
  const { w } = scope;
  return el('section', { class: 'starters' }, el('h2', {}, w.starters),
    el('div', { class: 'pair' }, ['interval', 'roots'].map(id =>
      el('article', { class: 'starter ' + id },
        el('div', { class: 'illustration', 'aria-hidden': 'true' }),
        el('h3', {}, w[id]), el('p', {}, w[id + 'Prompt']),
        button(w.try, () => pageEditor(scope, { kind: 'project', template: id }), {
          class: 'link', 'aria-label': w.try + ' · ' + w[id],
        })))));
}

function entryCard(scope, { data, index, group, targets }) {
  const { w, dates, session, refresh, confirmAction } = scope;
  const isPage = group === 'pages';
  const label = data.title ?? data.target;
  const controls = row();
  if (isPage) controls.append(button(w.edit, () => pageEditor(scope, { index, page: data }),
    { 'aria-label': w.edit + ' · ' + label }));
  if (group === 'visits') {
    controls.append(button(w.forget, () => confirmAction(w, w.forget, w.forgetTip, () => {
      session.dispatch({ type: 'forget', target: data.target });
      refresh(w.deleted, 'section-' + group);
    }, true), { class: 'link', 'aria-label': w.forget + ' · ' + label }));
  }
  controls.append(button(w.remove, () => confirmAction(w, w.confirmRemove, w.irreversible, () => {
    if (isPage) session.edit(index, null);
    else session.dispatch({ type: 'delete', group, index });
    refresh(w.deleted, 'section-' + group);
  }, true), { class: 'warn-link', 'aria-label': w.remove + ' · ' + label }));

  const type = data.kind ?? data.activity ?? ({ visits: 'visited', selfReports: 'reported' }[group] ?? group);
  const info = el('div', { class: 'row split' },
    el('span', { class: 'overline' }, w[type]),
    data.at && el('time', { datetime: data.at }, dates.format(new Date(data.at))));
  const content = el('article', { class: 'entry' }, info);
  if (isPage) {
    content.append(el('h3', {}, literal(data.title)));
    if (data.template) content.append(hint(w[data.template]));
    for (const key of ['stage', 'question', 'hypothesis', 'notes', 'sources', 'artifact']) {
      if (data[key]) content.append(el('p', {}, el('strong', {}, w[key]), el('br'), literal(data[key])));
    }
  }
  if (data.reflection) content.append(el('p', {}, literal(data.reflection)));
  if (data.evidence) content.append(hint(w.private), el('p', {}, el('strong', {}, w.criterion),
    el('br'), literal(data.criterion)), el('p', {}, literal(data.evidence)));
  content.append(...targets.map(target => passageLink(scope, target)), controls);
  return el('li', {}, content);
}

export function mountStudio({ editions, session, readerHref, open, initial, surface }) {
  const root = surface?.root ?? document;
  const byId = id => root.getElementById(id);
  const { popup, confirmAction } = dialogs(surface ? root : document.body);
  let { target, locale } = initial;
  let group = groups.includes(initial.group) ? initial.group : 'pages';
  let w = copy(locale);
  let query = '';
  let subject = '';
  let kind = '';
  let oldest = false;
  let offset = 0;
  let all = [];
  let scope;
  const compact = matchMedia('(max-width: 53rem)');
  const resize = () => refresh('', root.activeElement?.id);
  const port = connect({
    editions, open,
    visit: t => session.dispatch({ type: 'visit', target: t }),
    context(request) {
      const switching = request.locale !== locale;
      target = request.target;
      locale = request.locale;
      refresh('', switching ? 'language' : 'current');
    },
    project(request) {
      if (request.returnTo !== target || request.locale !== locale || root.querySelector('.popup[open]')) {
        return false;
      }
      pageEditor(scope, { kind: 'project', project: request });
    },
    compose(offer) {
      if (offer.locale !== locale || root.querySelector('.popup[open]')) return false;
      demonstrate(scope, offer);
    },
  });

  // M4's explicit action takes only the public project and the exact source passage.
  const onProject = (id, origin) => port.onProject(id, origin, locale);

  function resetFilters() {
    query = subject = kind = '';
    oldest = false;
    offset = 0;
  }

  function showGroup(next, message = '') {
    group = next;
    resetFilters();
    refresh(message, 'section-' + group);
  }

  function refreshStatus(message = '', state = session.snapshot()) {
    const { recording, attached, issue } = state;
    byId('status').textContent = issue ? '' : message;
    byId('issue').textContent = issue ? w[issue] : '';
    byId('storage').textContent = attached ? w.device : w.tab;
    byId('temporary').textContent = attached ? '' : w.temporary;
    byId('history').textContent = recording ? w.active : w.paused;
    byId('history-button').textContent = recording ? w.pause : w.start;
    surface?.status();
  }

  function toggleHistory() {
    const enabled = !session.snapshot().recording;
    const update = () => {
      session.dispatch({ type: 'record', enabled });
      refresh('', 'history-button');
    };
    if (enabled) confirmAction(w, w.start, w.optIn, update);
    else update();
  }

  function filterChanged() {
    offset = 0;
    renderList();
  }

  function filters() {
    const search = textBox(query, null, { type: 'search', placeholder: w.placeholder, id: 'search',
      oninput: e => { query = e.target.value; filterChanged(); } });
    return el('div', { class: 'filters row' },
      field(w.filter, search, true),
      subjectSelect(w, scope.passages, subject, event => { subject = event.target.value; filterChanged(); }),
      group === 'pages' && field(w.kind, select([['', w.kinds], ['note', w.note], ['collection', w.collection],
        ['project', w.project]], kind, { onchange: e => { kind = e.target.value; filterChanged(); } }), true),
      field(w.order, select([['new', w.newest], ['old', w.oldest]], oldest ? 'old' : 'new', {
        onchange: event => { oldest = event.target.value === 'old'; filterChanged(); },
      }), true));
  }

  function renderCards(list, items) {
    // Search the whole set, but never construct thousands of cards per keystroke.
    if (oldest) items.reverse();
    if (offset >= items.length) offset = Math.floor((items.length - 1) / pageSize) * pageSize;
    const batch = items.slice(offset, offset + pageSize);
    const end = offset + batch.length;
    const range = el('p', { id: 'range', class: 'hint', tabindex: '-1' },
      w.showing + ' ' + (offset + 1) + '–' + end + ' / ' + items.length);
    function move(delta) {
      offset += delta;
      renderList();
      byId('range').focus();
    }
    if (items.length > pageSize) list.append(range);
    list.append(el('ol', { class: 'results', start: offset + 1 }, batch.map(item => entryCard(scope, item))));
    if (items.length > pageSize) list.append(row(
      button(w.previous, () => move(-pageSize), { disabled: offset === 0 }),
      button(w.next, () => move(pageSize), { disabled: end === items.length })));
  }

  function renderList() {
    const items = find(all, { locale, subject, query, kind });
    const list = byId('list');
    list.replaceChildren();
    byId('count').textContent = all.length ? w.count + ' · ' + items.length : '';
    if (group === 'visits') {
      list.append(hint(w.aboutVisits));
      if (items.length) list.append(passageLink(scope, items[0].data.target, w.resume));
      if (all.length) list.append(button(w.clearHistory, () => confirmAction(w, w.clearHistory, w.clearTip, () => {
        session.dispatch({ type: 'forget' });
        refresh(w.deleted, 'section-visits');
      }, true), { class: 'warn-link' }));
    } else if (group === 'selfReports') {
      list.append(hint(w.aboutReports), target ? button(w.reflect, () => reflect(scope)) : hint(w.noPassage));
    } else if (group === 'demonstrations') {
      list.append(hint(w.aboutWork), target ? button(w.evidence, () => demonstrate(scope)) : hint(w.noPassage));
    }
    if (items.length) {
      renderCards(list, items);
    } else if (all.length) {
      list.append(hint(w.empty), button(w.clearFilters, () => showGroup(group)));
    } else if (group === 'pages') {
      list.append(el('div', { class: 'empty' }, el('h2', {}, w.welcome), el('p', {}, w.welcomeBody)));
    } else {
      list.append(hint(group === 'bookmarks' ? w.noBookmarks : group === 'visits' ? w.noHistory : w.none));
    }
  }

  function refresh(message = '', focusId) {
    const passages = editions.get(locale);
    const state = session.snapshot();
    const { learner } = state;
    all = entries(state, group, passages);
    // Empty history hides the controls. Never let their previous values
    // hide the next visit or Resume. Keep filters on partial deletions.
    if (group === 'visits' && !all.length) resetFilters();
    w = copy(locale);
    scope = {
      w, locale, session, target, passages, editions, refresh, popup, confirmAction, dates: dateFormat(locale),
      saved: next => showGroup(next, w.saved),
      open: (destination, requested = locale) => {
        if (!port.requestOpen(destination, requested)) byId('issue').textContent = w.missingTarget;
      },
    };
    const uiLanguage = locale === 'pt-BR' ? locale : 'en';
    if (surface) {
      surface.root.host.lang = uiLanguage;
      byId('studio-window').setAttribute('aria-label', w.studio);
      byId('studio-return').textContent = target ? w.backToPassage : surface.model ? w.backToModel : w.backToReader;
    } else {
      document.documentElement.lang = uiLanguage;
      document.title = w.studio + ' · Open Knowledge';
      byId('guest').textContent = w.guest;
      byId('guest').href = readerHref(target, locale);
    }
    const notice = { draft: w.draft, example: w.preview }[surface?.mode ?? 'example'];
    byId('preview').textContent = [notice, surface?.machine ? w.machine : '',
      uiLanguage !== locale ? w.englishUI : ''].filter(Boolean).join(' · ');
    const choices = [...languages].filter(([tag]) => editions.has(tag));
    if (!languages.has(locale)) choices.push([locale, locale]);
    const language = select(choices, locale, {
      id: 'language', onchange: event => {
        const next = event.target.value;
        if (surface && editions.has(next) && surface.language(next)) {
          locale = next;
          refresh('', 'language');
        } else if (surface || !port.passage({ target, locale: next })) {
          event.target.value = locale;
          byId('issue').textContent = w.missingTarget;
        }
      },
    });
    for (const option of language.options) option.lang = option.value;
    byId('tools').replaceChildren(field(w.language, language, true),
      button(w.files, () => privacyPanel({ w, session, popup, confirmAction, refresh: text => showGroup('pages', text) }),
        { id: 'files', class: 'secondary' }));

    const intro = el('section', { class: 'intro' },
      el('div', {}, el('h1', {}, w.studio),
        el('div', { class: 'row state', role: 'group', 'aria-label': w.status },
          el('span', { id: 'storage' }), '·', el('span', { id: 'history' }),
          button('', toggleHistory, { id: 'history-button', class: 'link' })),
        el('p', { class: 'hint', id: 'temporary' })),
      row(button(w.newNote, () => pageEditor(scope, { kind: 'note' }), { class: 'primary add', 'aria-label': w.newNote }),
        button(w.newProject, () => pageEditor(scope, { kind: 'project' })),
        button(w.newCollection, () => pageEditor(scope, { kind: 'collection' }))));
    const expanded = focusId === 'current' || byId('passage-toggle')?.getAttribute('aria-expanded') === 'true';
    const sidebar = currentPassage(scope, { bookmarked: learner.bookmarks.includes(target),
      readerHref, offer: port.offer, onProject, compact: compact.matches, expanded });
    const tabs = el('nav', { 'aria-label': w.sections }, groups.map(key =>
      button(w[key], () => showGroup(key), { id: 'section-' + key, 'aria-current': key === group ? 'page' : null })));
    const workspace = el('section', { class: 'workspace', 'aria-label': w[group] },
      tabs, all.length > 0 && filters(), el('span', { class: 'hint', id: 'count', role: 'status' }),
      el('div', { id: 'list' }), group === 'pages' && starters(scope));
    byId('studio').replaceChildren(intro, el('div', { class: 'layout' }, compact.matches ? [sidebar, workspace] : [workspace, sidebar]));
    renderList();
    refreshStatus(message, state);
    if (focusId) byId(focusId)?.focus();
  }

  refresh();
  compact.addEventListener('change', resize);
  return {
    passage: port.passage, onProject, refreshStatus,
    destroy() {
      compact.removeEventListener('change', resize);
      return group;
    },
  };
}
