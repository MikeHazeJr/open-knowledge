import { languages } from './words.mjs';
import { destinations, find, reviewTargets } from './find.mjs';
import { button, details, el, field, hint, localizedOption, localText, row, select, textBox } from './dom.mjs';
import { addToCollection, demonstrate, reflect } from './editors.mjs';

export function subjectSelect(w, passages, value, onchange) {
  const subjects = new Map();
  for (const { page } of passages.values()) {
    for (const domain of page.domains) subjects.set(domain.id, domain);
  }
  const input = select([['', w.subjects], ...[...subjects].map(([id, domain]) => [id, domain.text])],
    value, { onchange });
  for (const option of input.options) {
    if (option.value) localizedOption(option, subjects.get(option.value), w);
  }
  return field(w.subject, input, true);
}

function title(w, item) {
  const { page, level, term } = item;
  const parts = [...localText(page.label, w)];
  if (level) parts.push(' · ', ...localText(level.label, w));
  if (term) parts.push(' · ', ...localText({ ...level, text: term.text }, w));
  return parts;
}

function domains(w, page) {
  return row(...page.domains.map(domain => el('span', { class: 'tag' }, localText(domain, w))));
}

export function passageLink({ w, passages, editions, open }, target, label) {
  const item = passages.get(target);
  const id = el('bdi', { class: 'target', dir: 'ltr' }, target);
  if (!item) {
    const alternatives = [...editions].filter(([, index]) => index.has(target));
    const actions = alternatives.map(([lang]) => button(languages.get(lang) ?? lang,
      () => open(target, lang), { lang }));
    return el('div', { class: 'reference' }, id, hint(w.missingTarget),
      details(w.checkEditions, actions.length ? row(...actions) : hint(w.noEdition)));
  }
  const meaning = item.term ?? item.page;
  const subjectText = meaning.domains.flatMap(d => [' · ', ...localText(d, w)]);
  return el('div', { class: 'reference' },
    button([label && label + ' · ', ...title(w, item), el('span', { class: 'sr' }, subjectText), id],
      () => open(target), { class: 'jump' }),
    domains(w, meaning));
}

export function chooser(scope) {
  const { w, locale, passages, open, popup } = scope;
  const destinationsList = destinations(passages);
  const results = el('div', { class: 'choices' });
  const count = el('p', { class: 'hint', role: 'status' });
  let subject = '';
  const search = textBox('', null, { type: 'search', placeholder: w.placeholder, autofocus: true,
    oninput: render });
  const subjects = subjectSelect(w, passages, '', event => {
    subject = event.target.value;
    render();
  });
  const dialog = popup(w, w.choose, el('div', {},
    row(field(w.filter, search, true), subjects), count, results));
  function render() {
    const items = find(destinationsList, { locale, query: search.value, subject });
    count.textContent = w.count + ' · ' + items.length;
    results.replaceChildren(...items.map(({ data }) => passageLink({ ...scope, open(target) {
      dialog.close();
      open(target);
    } }, data.target)));
  }
  render();
}

function review(scope) {
  const { w, session } = scope;
  const results = el('div');
  const days = select([['1', '1'], ['7', '7'], ['30', '30']], '7', { onchange: update });
  function update() {
    const targets = reviewTargets(session.snapshot().learner, Number(days.value));
    results.replaceChildren(targets.length ? hint(w.reviewPrompt) : hint(w.none),
      ...targets.map(target => passageLink(scope, target)));
  }
  const disclosure = details(w.review, field(w.days, days), results);
  disclosure.addEventListener('toggle', () => { if (disclosure.open) update(); });
  return disclosure;
}

export function currentPassage(scope, { bookmarked, readerHref, offer, onProject, compact, expanded }) {
  const { w, locale, target, passages, session, refresh } = scope;
  const item = passages.get(target);
  const choose = button(w.change, () => chooser(scope), { class: 'link', id: 'choose' });
  // A subject list, search or map is not a passage. Never attach an earlier
  // passage to a new note, reflection or bookmark from those screens.
  if (!item) return el('aside', {}, el('section', { class: 'paper' },
    el('h2', { class: 'overline' }, w.current), hint(w.noPassage), choose), review(scope));
  const { page, term } = item;
  const skill = page.details.objective;
  const projects = [...passages.values()].filter(item => item.target === item.page.id
    && item.page.details.uses?.includes(page.id));
  const bookmark = button(bookmarked ? w.unbookmark : w.bookmark, () => {
    const index = session.snapshot().learner.bookmarks.indexOf(target);
    session.dispatch(index === -1 ? { type: 'bookmark', target } : { type: 'delete', group: 'bookmarks', index });
    refresh(index === -1 ? w.saved : w.deleted, 'bookmark');
  }, { id: 'bookmark', class: 'secondary' });
  // Leave evidence, causal claims and foundation notices in the Atlas,
  // which renders their direction, qualifiers and authority together.
  const related = page.links.filter(link => ['application', 'association'].includes(link.type)).map(link => {
    const other = link.from === page.id ? link.to : link.from;
    return el('div', {}, hint(localText(link.why, w)), passageLink(scope, other));
  });
  const actions = el('div', { id: 'passage-actions', hidden: compact && !expanded },
    domains(w, term ?? page), el('bdi', { class: 'target', dir: 'ltr' }, target),
    el('p', {}, localText(term?.definition ?? page.summary, w)),
    readerHref && el('a', { href: readerHref(target, locale), target: '_blank', rel: 'noopener noreferrer',
      title: w.newTab }, w.read, el('span', { class: 'sr' }, ' · ' + w.newTab)),
    el('hr'), row(bookmark, button(w.addTo, () => addToCollection(scope))),
    row(button(w.reflect, () => reflect(scope), { class: 'link' }),
      button(w.evidence, () => demonstrate(scope), { class: 'link' })),
    projects.map(project => button([w.activityProject + ' · ', ...localText(project.page.label, w)],
      () => onProject(project.target, { returnTo: target }))),
    skill && button(w.activityDraft, () => offer({ target: skill, locale, activity: 'explain' })),
    related.length > 0 && details(w.related, ...related), compact && review(scope));
  const toggle = button(w.actions, () => {
    actions.hidden = !actions.hidden;
    toggle.setAttribute('aria-expanded', String(!actions.hidden));
  }, { id: 'passage-toggle', class: 'link', 'aria-expanded': String(!actions.hidden),
    'aria-controls': 'passage-actions' });
  const reference = el('section', { class: 'paper' },
    el('div', { class: 'row split' }, el('h2', { class: 'overline' }, w.current),
      choose),
    el('h3', { tabindex: '-1', id: 'current' }, title(w, item)), compact && toggle, actions);
  return el('aside', {}, reference, !compact && review(scope));
}
