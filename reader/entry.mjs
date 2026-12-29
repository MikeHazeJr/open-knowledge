function termControl(u, level, term, notices) {
  const {el, frame, t, raw, field, title, screen, controls, occurrence, link, language,
    button, icon, tool, focus, replace, announce, fallback} = u;
  const id = term.returnTo;
  const meaning = 'meaning-' + id;
  const opened = frame.openTerm === id;
  const word = el('span', {id: 'word-' + id}, term.text);
  const sense = screen(t('definition'), ' · ', field(term.domains[0], true), occurrence(term, level));
  sense.id = 'sense-' + id;
  const toggle = button(id, 'term', () => show(panel.hidden), word, sense);
  const name = word.id + ' ' + sense.id;
  // Distinct name references preserve word boundaries across language runs.
  toggle.setAttribute('aria-labelledby', name);
  toggle.setAttribute('aria-expanded', String(opened));
  toggle.setAttribute('aria-controls', meaning);
  if (notices) toggle.setAttribute('aria-describedby', notices);
  const panel = el('span', {class: 'definition', id: meaning, ...controls, hidden: !opened,
    role: 'group', 'aria-labelledby': name},
    el('strong', {}, title(term.id)),
    el('span', {class: 'meaning-text'}, field(term.definition)),
    el('span', {class: 'definition-actions'},
      link(term.target, {class: 'quiet', id: 'dive-' + id, 'data-return': id},
        t('explore'), ' ', title(term.id), icon('next', 'flip')),
      language('language-' + id, id),
      tool('close-' + id, t('close'), 'close', () => { show(false); focus(id); })));
  const group = el('span', {class: 'term-group', keydown: event => {
    if (event.key === 'Escape' && !panel.hidden) {
      event.preventDefault();
      show(false);
      focus(id);
    }
  }}, toggle, panel);

  function show(open) {
    if (frame.openTerm && frame.openTerm !== id) {
      const previous = document.getElementById(frame.openTerm);
      previous?.setAttribute('aria-expanded', 'false');
      const old = document.getElementById('meaning-' + frame.openTerm);
      if (old) old.hidden = true;
    }
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    frame.openTerm = open ? id : null;
    replace(id, open ? 'visit' : 'context');
    if (open) {
      announce(raw(term.text, level.lang), ' · ', raw(term.definition.text, term.definition.lang),
        fallback(term.definition));
      const bounds = panel.getBoundingClientRect();
      if (bounds.bottom > innerHeight || toggle.getBoundingClientRect().top < 0) {
        toggle.scrollIntoView({block: 'center', inline: 'nearest'});
      }
    }
  }
  return group;
}

function termReturn(u) {
  const {frame, view, el, link, t, raw, field, icon, occurrence} = u;
  if (!frame.fromTerm) return null;
  const parent = view.read(frame.fromTerm);
  const level = parent.levels[0];
  const term = level.body.find(item => item.returnTo === frame.fromTerm);
  return link(frame.fromTerm, {id: 'return-term', class: 'return-link', 'data-index': frame.fromIndex},
    icon('back', 'flip'), el('span', {}, t('returnTerm'), ' ', raw(term.text, level.lang),
      ' ', t('at'), ' ', field(level.label, true), occurrence(term, level)));
}

function passage(u, level) {
  const {el, field, fallback, t, icon, link, language, controls} = u;
  const hasTerms = level.body.some(run => run.returnTo);
  const missing = fallback(level);
  if (missing) missing.id = 'missing-' + level.target;
  const machine = level.method.startsWith('machine') && level.review !== 'approved' &&
    el('small', {id: 'machine-' + level.target, class: 'fallback', ...controls}, t('machine'));
  const notices = [missing?.id, machine?.id].filter(Boolean).join(' ') || null;
  // A shared fallback is announced as the heading description and shown below it.
  const label = missing && level.label.lang === level.lang ?
    {...level.label, fallback: false} : level.label;
  return el('section', {class: 'passage', 'aria-labelledby': level.target},
    el('h2', {id: level.target, tabindex: -1, 'aria-describedby': notices}, field(label)),
    missing, machine,
    hasTerms && el('p', {class: 'term-help'}, t('termHint')),
    el('p', {class: 'prose', lang: level.lang, dir: level.dir},
      level.body.map(run => typeof run === 'string' ? run : run.returnTo ?
        termControl(u, level, run, notices) : el('bdi', {lang: run.lang, dir: run.dir}, run.text))),
    u.workshop?.matches(level.target) && link('~workshop/' + u.frame.path,
      {id: 'open-workshop', class: 'primary'}, t('tryString'), icon('next', 'flip')),
    termReturn(u),
    el('div', {class: 'passage-tools'},
      link(level.target, {class: 'quiet', id: 'permalink-' + level.target}, icon('link'), t('passage')),
      language('language-' + level.target, level.target)));
}

function representation(u, page) {
  const {el, field, mountActivity, defer, t} = u;
  const rep = page.details.representation;
  if (!rep) return null;
  const block = el('div', {class: 'representation'});
  if (rep.kind === 'table') {
    const rows = el('ol', {class: 'table-rows'});
    const linear = disclosure(u, 'read-rows', t('tableText'), rows);
    // Keep the table intact for column comparisons. The text alternative
    // repeats each column name beside its value and needs no side scrolling.
    function readRows() {
      if (!linear.open || rows.childElementCount) return;
      for (const row of rep.rows) {
        rows.append(el('li', {}, el('dl', {}, row.map((cell, i) =>
          el('div', {}, el('dt', {}, field(rep.columns[i])), el('dd', {dir: 'auto'}, cell))))));
      }
    }
    linear.addEventListener('toggle', readRows);
    readRows();
    block.append(el('div', {class: 'table-wrap', tabindex: 0, role: 'region',
      'aria-labelledby': 'table-title'}, el('table', {},
      el('caption', {id: 'table-title'}, field(rep.caption)),
      el('thead', {}, el('tr', {}, rep.columns.map(col => el('th', {scope: 'col'}, field(col))))),
      el('tbody', {}, rep.rows.map(row => el('tr', {},
        row.map(cell => el('td', {dir: 'auto'}, cell))))))), linear);
  }
  if (mountActivity) {
    const container = el('div', {id: 'activity'});
    const optional = disclosure(u, 'activity-panel', t('kind.learning-object'), container);
    block.append(optional);
    defer(() => {
      try { return attachActivity(mountActivity, container, page, u); }
      catch { optional.remove(); }
    });
  }
  return block;
}

function routeSteps(u, path) {
  const {el, t, view, link, field, icon, number, type} = u;
  // A summary can exceed a phone screen with large type. Keep the link's
  // focus ring around its title, with the optional description just below.
  const steps = path.details.steps.map((id, i) => {
    const action = link(id, {id: 'step-' + id, 'data-pathway': path.id},
      el('span', {class: 'step-number'}, number(i + 1)),
      el('span', {}, el('span', {class: 'kicker'}, type(id)), el('strong', {}, field(view.title(id).label))),
      icon('next', 'flip'));
    const note = el('span', {class: 'summary', id: 'summary-' + id},
      field(view.field(id, u.catalog.rows.get(id).summary)));
    return {action, note};
  });
  const button = u.button('step-notes', 'quiet', () => summaries(!u.frame.notes));
  button.setAttribute('aria-controls', steps.map(({note}) => note.id).join(' '));
  function summaries(show) {
    u.frame.notes = show;
    button.textContent = t(show ? 'hideSummaries' : 'showSummaries');
    button.setAttribute('aria-expanded', String(show));
    for (const {action, note} of steps) {
      note.hidden = !show;
      if (show) action.setAttribute('aria-describedby', note.id);
      else action.removeAttribute('aria-describedby');
    }
  }
  summaries(u.frame.notes ?? false);
  return el('section', {class: 'steps'},
    el('div', {class: 'section-heading'}, el('h2', {id: 'steps-title', tabindex: -1}, t('steps')), button),
    el('p', {}, t('pathIntro')),
    el('ol', {}, steps.map(({action, note}) => el('li', {}, action, note))));
}

function pathContext(u, item) {
  const {el, t, link, catalog, view, frame, icon, number, field} = u;
  const paths = (catalog.usedBy.get(item.id) || []).filter(key => key.startsWith('pathway:'));
  if (!paths.length) return null;
  const pathId = paths.includes(frame.pathId) ? frame.pathId : paths[0];
  const path = view.read(pathId);
  const {steps} = path.details;
  const index = steps.indexOf(item.id);
  function step(i, key) {
    const id = steps[i];
    if (!id) return null;
    return link(id, {'data-pathway': path.id, id: 'path-' + key, class: 'step-action'},
      el('small', {}, key === 'previous' && icon('back', 'flip'), t(key),
        key === 'next' && icon('next', 'flip')), field(view.title(id).label, true));
  }
  return el('nav', {class: 'path-context', 'aria-label': t('inPath')},
    el('div', {class: 'kicker'}, t('inPath'), ' · ',
      t('step', {number: number(index + 1), total: number(steps.length)})),
    link(pathId, {class: 'path-title', id: 'all-steps'},
      field(path.label), ' · ', t('allSteps')),
    el('div', {class: 'step-actions'}, step(index - 1, 'previous'), step(index + 1, 'next')),
    paths.filter(id => id !== pathId).map(id =>
      link(id, {class: 'quiet'}, t('inPath'), ' · ', field(view.title(id).label))));
}

function disclosure(u, id, label, ...children) {
  const {el, frame} = u;
  frame.disclosures ||= new Set();
  const element = el('details', {open: frame.disclosures.has(id), toggle: () => {
    if (element.open) frame.disclosures.add(id);
    else frame.disclosures.delete(id);
  }}, el('summary', {id}, label), ...children);
  return element;
}

function evidenceSection(u, item) {
  const {el, t, view, link, field, evidence, sectionTitle} = u;
  const claims = item.details.claims;
  if (!claims) return null;
  return el('section', {class: 'claims', id: 'claims', tabindex: -1},
    sectionTitle(t('claims')),
    claims.map(id => {
      const claim = view.read(id);
      return el('div', {class: 'claim'},
        el('h3', {}, link(id, {id: 'claim-' + id}, field(claim.label))),
        el('p', {}, field(claim.summary)),
        el('div', {class: 'scope'}, el('strong', {}, t('scope')), ' · ', field(claim.details.scope)),
        claim.links.map(edge => el('div', {class: 'reference'},
          link(edge.to, {id: 'citation-' + id + '-' + edge.to}, field(view.title(edge.to).label)),
          evidence(edge))));
    }));
}

function sourceInfo(u, item) {
  const {el, t, raw, external, date, defer, catalog} = u;
  const details = item.details;
  if (!details.url) return null;
  const original = catalog.rows.get(item.id).label[details.sourceLocale];
  const note = el('p', {class: 'offline', role: 'status'});
  defer(() => {
    const update = () => { note.textContent = navigator.onLine ? '' : t('offline'); };
    update();
    window.addEventListener('online', update);
    window.addEventListener('offline', update);
    return () => {
      window.removeEventListener('online', update);
      window.removeEventListener('offline', update);
    };
  });
  function day(value) {
    return el('time', {datetime: value}, date(value));
  }
  return el('section', {class: 'source-info', 'aria-label': t('kind.source')},
    el('dl', {},
      item.label.lang !== details.sourceLocale && [
        el('dt', {}, t('originalTitle')),
        el('dd', {class: 'original-title'}, raw(original, details.sourceLocale)),
      ],
      el('dt', {}, t('publisher')), el('dd', {}, raw(details.publisher, details.sourceLocale)),
      details.issued && [el('dt', {}, t('issued')), el('dd', {}, day(details.issued))],
      el('dt', {}, t('checked')), el('dd', {}, day(details.checked))),
    external(details.url, t('external'), ' · ', t('format.' + entryFormat(details))),
    el('p', {}, t('citationOnly'), ' ', t('requiresNetwork')), note);
}

function credits(u, item, level) {
  const {el, t, status, catalog, number, external, raw, autonym} = u;
  const data = catalog.data;
  const rights = new Set([data.editorial.rights, item.details.editorial.rights]);
  if (item.details.locatorRights) rights.add(item.details.locatorRights);
  const langs = new Map();
  for (const meta of [item.label, item.summary, level?.label, level, item.details.criterion,
    item.details.scope, ...(item.details.hints || []), ...(item.vocabulary || []),
    item.details.representation?.caption, ...(item.details.representation?.columns || [])]) {
    if (!meta) continue;
    langs.set(meta.lang, meta);
    if (meta.method !== 'original') {
      rights.add(catalog.translations.get(item.id + '@' + meta.lang).editorial.rights);
    }
  }
  const original = item.details.sourceLocale;
  return disclosure(u, 'credits', t('credits'),
    el('p', {}, raw(item.id, 'zxx')),
    el('p', {}, autonym(original), ' · ', t('sourceRevision', {
      number: number(item.details.editorial.revision),
    }), ' · ', raw(item.details.editorial.author, original)),
    [...langs.values()].map(meta => el('p', {}, status(meta),
      ' · ', t('revision', {number: number(meta.revision)}),
      meta.method !== 'original' && [' · ', raw(
        catalog.translations.get(item.id + '@' + meta.lang).editorial.author, meta.lang)])),
    data.rights.filter(entry => rights.has(entry.id)).map(entry => el('div', {class: 'credit'},
      el('strong', {}, entry.license.startsWith('CC') ? entry.license : t('rights.' + entry.license)),
      el('p', {}, raw(entry.credit, data.sourceLocale)),
      el('p', {}, raw(entry.basis, data.sourceLocale)),
      entry.terms && external(entry.terms, t('terms')),
      entry.original && [' · ', external(entry.original, t('original'))],
      entry.changes && el('p', {}, t('changes'), ' · ', raw(entry.changes, data.sourceLocale)))));
}

function entrySidebar(u, item) {
  const {el, t, catalog, link, field, title, icon, jump} = u;
  const parent = catalog.usedBy.get(item.id) || [];
  const info = item.details;
  const cited = catalog.citing.get(item.id);
  const sources = [...new Set(catalog.sources.get(item.id).map(edge => edge.to))];
  const examples = parent.filter(id => id.startsWith('learning-object:'));
  const related = new Set();
  if (item.id.startsWith('concept:')) {
    for (const edge of item.links) {
      const other = edge.from === item.id ? edge.to : edge.from;
      if (other.startsWith('concept:')) related.add(other);
    }
  }
  if (item.id.startsWith('concept:') || item.id.startsWith('question:')) {
    for (const claim of info.claims) {
      for (const id of catalog.usedBy.get(claim) || []) {
        if (id.startsWith('learning-object:') && !examples.includes(id)) examples.push(id);
      }
    }
  }
  function group(label, ids) {
    if (!ids?.length) return null;
    return el('section', {class: 'related'}, el('h2', {}, t(label)),
      el('ul', {}, ids.map(id => el('li', {},
        link(id, {id: label + '-' + id}, el('span', {}, title(id, label === 'concepts' || label === 'relatedTerms')), icon('chevron', 'flip'))))));
  }
  return el('aside', {class: 'sidebar', 'aria-label': t('deeper')},
    el('nav', {class: 'shortcuts', 'aria-label': t('onPage')},
      item.links.length > 0 && jump('jump-map', 'connections', 'quiet', icon('map'), t('connections')),
      info.claims && jump('jump-claims', 'claims', 'quiet', icon('book'), t('claims'))),
    group('concepts', info.about), group('relatedTerms', [...related].slice(0, 3)),
    group('skill', info.objective ? [info.objective] : null),
    group('uses', info.uses),
    group('examples', examples),
    group('questionsRelated', parent.filter(id => id.startsWith('question:'))),
    group('projects', parent.filter(id => id.startsWith('project:'))),
    group('sources', sources), group('citedBy', cited),
    item.lenses.length > 0 && el('section', {class: 'related'}, el('h2', {}, t('lenses')),
      el('div', {class: 'link-cloud'}, item.lenses.map(lens =>
        link('~lens/' + lens.id, {class: 'tag'}, field(lens, true))))));
}

export function atlasEntry(u) {
  const {el, t, frame, view, heading, field, status, link, type, icon, number, domains} = u;
  const page = view.read(frame.path);
  const item = view.read(page.id);
  const info = item.details;
  const level = page.levels[0];
  const path = info.steps;
  const overview = el('h2', {}, t(item.id.startsWith('question:') ? 'quick' : 'overview'));
  const article = el('article', {class: 'article', 'aria-labelledby': item.id},
    el('div', {class: 'meta'},
      el('span', {class: 'kicker'}, type(item.id)), info.kind && t('claim.' + info.kind),
      domains(item.id).map(tag => link('~subject/' + tag.id,
        {id: 'domain-' + tag.id}, field(tag, true)))),
    heading(item.id, field(item.label)),
    status(item.label),
    el('section', {class: path ? 'answer path-answer' : 'answer',
      'data-subject': path && u.catalog.rows.get(item.id).domains[0]},
      path && u.graphics && drawPathway(u.catalog.rows.get(item.id)),
      path ? el('div', {class: 'answer-heading'}, overview,
        u.jump('jump-steps', 'steps-title', 'quiet', u.stepCount(path), icon('down'))) : overview,
      el('p', {}, field(item.summary)),
      item.vocabulary.length > 0 && el('div', {class: 'synonyms'}, t('also'), ' · ',
        item.vocabulary.map((word, i) => [i > 0 && ', ', field(word, true)]))),
    info.scope && el('p', {class: 'scope'}, el('strong', {}, t('scope')), ' · ', field(info.scope)),
    info.criterion && el('p', {class: 'scope'}, el('strong', {}, t('criterion')), ' · ', field(info.criterion)),
    sourceInfo(u, item),
    level && el('nav', {class: 'depths', 'aria-label': t('deeper')},
      el('div', {class: 'depth-heading'}, el('h2', {class: 'small-label'}, t('deeper')),
        item.links.length > 0 && el('div', {class: 'link-cloud'}, connectionLinks(u, page.target, 'entry'))),
      el('div', {class: 'depth-links'}, item.levels.map(depth => link(depth.target,
        {id: 'depth-' + depth.target, 'aria-current': depth.target === level.target ? 'location' : null},
        field(depth.label, true))))),
    path && routeSteps(u, item),
    level && passage(u, level), representation(u, page),
    info.hints && el('section', {class: 'hints'}, el('h2', {}, t('hints')),
      info.hints.map((hint, i) => disclosure(u, 'hint-' + i, t('hint', {number: number(i + 1)}),
        el('p', {}, field(hint))))),
    pathContext(u, item));
  const result = el('div', {class: 'shell reading'},
    el('div', {class: 'reading-grid'}, article, entrySidebar(u, item)));
  if (item.links.length) result.append(connectionPanel(u, page.target));
  else if (item.id.startsWith('concept:')) result.append(el('section', {class: 'empty-map'},
    el('h2', {}, t('connections')), el('p', {}, t('noLinks')),
    link('~map/' + page.target, {class: 'quiet'}, icon('map'), t('openMap'))));
  result.append(el('div', {class: 'endmatter'}, evidenceSection(u, item), credits(u, item, level)));
  return result;
}
