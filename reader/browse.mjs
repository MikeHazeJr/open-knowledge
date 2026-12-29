// Discovery shares one index across the home entrance, full results and
// reference library. Search terms stay in the current document.
function searchHint(u, input, full, short) {
  const label = u.el('label', {class: 'search-prompt', for: input.id, hidden: true}, full);
  const samples = [full, short].map(text => u.el('span', {}, text));
  // The home grid and the full-width library allocate different space at
  // the same viewport width. Measure the actual type, including user spacing.
  u.defer(() => {
    function fit() {
      const css = getComputedStyle(input);
      const width = input.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight);
      const hint = samples.find(sample => Math.ceil(sample.getBoundingClientRect().width) + 2 <= width);
      // At high magnification even the short hint can be too long. Let
      // the full prompt wrap above the field. Never replace the input.
      label.hidden = Boolean(hint);
      input.placeholder = hint?.textContent || '';
    }
    fit();
    if (typeof ResizeObserver === 'undefined') {
      window.addEventListener('resize', fit);
      return () => window.removeEventListener('resize', fit);
    }
    const observer = new ResizeObserver(fit);
    for (const element of [input, ...samples]) observer.observe(element);
    return () => observer.disconnect();
  });
  return [label, u.el('span', {class: 'hint-samples', 'aria-hidden': 'true'}, samples)];
}

function searchBox(u, {suggest = false, update, submit, placeholder}) {
  const {el, frame, t, link, icon, button, lookup, go, focus, title, view, type, announce, number} = u;
  const input = el('input', {
    id: 'search', type: 'search', autocomplete: 'off', autocapitalize: 'off', autocorrect: 'off',
    spellcheck: 'false', enterkeyhint: 'search', dir: 'auto', maxlength: 300,
    'aria-label': placeholder, value: frame.filters.query || '',
  });
  const list = el('div', {id: 'suggestions', class: 'suggestions', hidden: true});
  const form = el('form', {
    class: 'search-form', role: 'search', 'aria-label': t('searchAtlas'),
    submit: event => {
      event.preventDefault();
      if (submit) submit();
      else go('~search', {origin: input, query: input.value.trim(), focusId: 'results-count'});
    },
  }, searchHint(u, input, placeholder, t(frame.section === 'references' ? 'shortRefs' : 'shortSearch')),
  el('div', {class: 'search-box'}, icon('search'), input,
    el('button', {type: 'submit', class: 'primary', id: 'submit'},
      t('search'), icon('next', 'flip'))), suggest && list);
  function refresh() {
    const query = input.value;
    frame.filters.query = query;
    if (!suggest) { update(); return; }
    list.hidden = !query.trim();
    if (list.hidden) return;
    const results = lookup().search(view, {query});
    list.replaceChildren(
      ...results.slice(0, 4).map(({id, target}) =>
        link(target, {id: 'suggest-' + id}, el('span', {}, title(id)), el('small', {}, type(id)))),
      results.length ? button('all-results', 'quiet', () => form.requestSubmit(),
        t('seeAll'), icon('next', 'flip')) : el('p', {}, t('empty'), '. ', t('emptyHint')));
    announce(t('matches', {count: number(results.length)}));
  }
  if (suggest) {
    input.setAttribute('aria-controls', 'suggestions');
    input.addEventListener('focus', refresh);
    form.addEventListener('focusout', event => {
      if (!form.contains(event.relatedTarget)) list.hidden = true;
    });
    form.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !list.hidden) {
        event.preventDefault();
        input.focus();
        list.hidden = true;
      }
      if (!event.altKey && ['ArrowUp', 'ArrowDown'].includes(event.key)) {
        if (list.hidden) refresh();
        if (list.hidden) return;
        const actions = [input, ...list.querySelectorAll('a,button')];
        const i = actions.indexOf(event.target);
        const action = actions[i + (event.key === 'ArrowUp' ? -1 : 1)];
        if (action) { event.preventDefault(); focus(action.id); }
      }
    });
    // Recreate the list for Back to a specific suggestion.
    if (frame.focus?.startsWith('suggest-')) refresh();
  }
  input.addEventListener('input', event => {
    if (!event.isComposing) refresh();
  });
  return form;
}

function subjectCounts(u) {
  const counts = new Map();
  for (const ids of u.catalog.domains.values()) {
    for (const id of ids) counts.set(id, (counts.get(id) || 0) + 1);
  }
  return [...counts].sort((a, b) => b[1] - a[1]);
}

// Coverage is derived from this edition only. Domain facets include claims
// and sources, so keep the entry count distinct from the concept count.
function subjectCard(u, [id, count], full = false) {
  const {el, icon, field, view, link, domainGlyph, number, catalog, parts} = u;
  const topic = view.taxon('domains', id);
  const scope = full && view.field('catalog', catalog.taxa.domains.get(id).scope);
  const contents = [domainGlyph(id), el('span', {}, el('strong', {}, field(topic, true)),
    full && el('span', {class: 'summary'}, field(scope)))];
  if (!count) return el('div', {class: 'planned-topic'}, contents);
  return link('~subject/' + id, {id: 'subject-' + id, class: 'subject-card'}, contents,
    el('span', {class: 'entry-count'}, parts(count === 1 ? 'oneEntry' : 'entries',
      {count: el('span', {class: 'count'}, number(count))})),
    icon('chevron', 'flip'));
}

function editionStatus(u) {
  const {catalog, el, t} = u;
  const published = catalog.data.mode === 'published';
  return el('span', {class: 'edition-state', 'data-edition': catalog.data.mode},
    t(published ? 'approved' : catalog.data.mode === 'draft' ? 'draft' : 'unreviewed'));
}

function pathwayCover(u, row, id, target = row.id) {
  const {el, link, view, field, icon} = u;
  const item = view.title(row.id);
  return link(target, {id, class: 'path-cover', 'data-subject': row.domains[0]},
    u.graphics && drawPathway(row),
    el('span', {class: 'cover-copy'},
      el('span', {class: 'small-label'}, u.stepCount(row.steps)),
      el('strong', {}, field(item.label, true)), icon('next', 'flip')));
}

export function atlasHome(u) {
  const {el, t, link, view, catalog, heading, field, sectionTitle, icon, atlasPlate, status, type} = u;
  const records = [...catalog.rows.values()];
  // Read titles, not every passage, while choosing starting points.
  const questions = records.filter(row => row.id.startsWith('question:'))
    .map(row => view.title(row.id)).sort((a, b) => a.label.fallback - b.label.fallback);
  const concepts = records.filter(row => row.id.startsWith('concept:'));
  const featured = questions.length ? questions : records.slice(0, 3).map(row => view.title(row.id));
  const suggestions = new Map();
  for (const question of questions.slice(0, 3)) {
    const topic = catalog.rows.get(question.id).about.map(view.title)
      .find(item => !item.label.fallback && !suggestions.has(item.label.text));
    if (topic) suggestions.set(topic.label.text, topic.label);
  }
  for (const {id} of concepts) {
    if (suggestions.size === 3) break;
    const {label} = view.title(id);
    if (!label.fallback && !suggestions.has(label.text)) suggestions.set(label.text, label);
  }
  const subjects = subjectCounts(u);
  const paths = records.filter(row => row.steps);
  return el('div', {class: 'home'},
    el('div', {class: 'hero'}, el('div', {class: 'shell hero-grid'},
      el('div', {class: 'welcome'},
        el('p', {class: 'eyebrow'}, t('eyebrow')),
        heading('heading', t('hero')), el('p', {class: 'intro'}, t('intro')),
        searchBox(u, {suggest: true, placeholder: t('searchHint')}),
        suggestions.size ? el('div', {class: 'try'}, t('try'),
          [...suggestions.values()].map((label, i) => u.button('try-' + i, 'tag',
            event => u.go('~search', {query: label.text, origin: event.currentTarget}), field(label, true)))) : null),
      u.graphics && atlasPlate())),
    paths.length > 0 && el('section', {class: 'shell routes'},
      sectionTitle(t('choosePath'), link('~paths', {class: 'quiet', id: 'home-paths'},
        t('allPaths'), icon('next', 'flip'))),
      el('div', {class: 'covers'}, paths.slice(0, 3).map((row, i) =>
        pathwayCover(u, row, i ? 'home-' + row.id : 'home-path')))),
    el('div', {class: 'shell discover'},
      el('section', {class: 'question-section'},
        sectionTitle(t(questions.length ? 'questions' : 'inEdition'),
          link(questions.length ? '~questions' : '~search', {class: 'quiet', id: 'home-questions'},
            t(questions.length ? 'allQuestions' : 'allEntries'), icon('next', 'flip'))),
        el('div', {class: 'question-list'},
          featured.slice(0, 3).map((item, i) =>
            link(item.id, {class: 'question-card', id: 'featured-' + item.id},
              el('span', {class: 'stamp stamp-' + i, 'aria-hidden': 'true'},
                u.domainGlyph(item.domains[0]?.id)),
              el('span', {class: 'question-text'},
                el('span', {class: 'small-label'},
                  item.domains.length ? field(item.domains[0], true) : type(item.id)),
                el('strong', {}, field(item.label, true)), status(item.label)),
              icon('next', 'flip'))))),
      subjects.length ? el('section', {class: 'subject-section'},
        sectionTitle(t('bySubject'), link('~subjects', {class: 'quiet', id: 'home-subjects'},
          t('allSubjects'), icon('next', 'flip'))),
        el('div', {class: 'subject-list'}, subjects.slice(0, 5).map(item => subjectCard(u, item)))) : null),
    el('div', {class: 'shell entrances'},
      link('~map', {class: 'entrance', id: 'home-map'}, icon('map'),
        el('span', {}, el('strong', {}, t('network')), el('span', {}, t('mapIntro'))), icon('next', 'flip')),
      link('~references', {class: 'entrance', id: 'home-references'}, icon('book'),
        el('span', {}, el('strong', {}, t('references')), el('span', {}, t('searchRefs'))), icon('next', 'flip'))));
}

export function atlasSubjects(u) {
  const {el, t, view, catalog, heading, field, icon, sectionTitle, link, number} = u;
  const rows = [...catalog.rows.values()];
  const lenses = new Set(rows.flatMap(row => row.lenses || []));
  const topics = subjectCounts(u);
  const counts = new Map(topics);
  const planned = [...catalog.taxa.domains.keys()].filter(id => !counts.has(id));
  const totals = [[t('subjects'), topics.length], [t('topics'), rows.filter(row =>
    row.id.startsWith('concept:')).length], [t('sources'), rows.filter(row => row.url).length]];
  return el('div', {class: 'shell collection directory'},
    el('div', {class: 'directory-header'},
      el('div', {}, heading('heading', t('bySubject')), el('p', {class: 'intro'}, t('subjectIntro'))),
      el('div', {class: 'edition'}, editionStatus(u), el('dl', {}, totals.map(([label, n]) =>
        el('div', {}, el('dt', {}, label), el('dd', {}, number(n))))))),
    topics.length ? el('div', {class: 'subject-grid'}, topics.map(pair => subjectCard(u, pair, true))) :
      el('p', {}, t('none')),
    lenses.size ? el('section', {class: 'lenses'}, sectionTitle(t('lenses')),
      el('div', {class: 'link-cloud'}, [...lenses].map(id => link('~lens/' + id,
        {class: 'tag', id: 'lens-' + id}, field(view.taxon('lenses', id), true), icon('next', 'flip'))))) : null,
    planned.length > 0 && el('section', {class: 'planned'},
      sectionTitle(t('planned')), el('p', {}, t('none')),
      el('div', {class: 'subject-grid'}, planned.map(id => subjectCard(u, [id, 0], true)))));
}

// Both links share the canonical map address. The list link takes keyboard
// and touch users straight to the equivalent linear presentation.
function connectionLinks(u, target, prefix) {
  const {link, icon, t} = u;
  const route = '~map/' + target;
  return [
    u.graphics && link(route, {class: 'quiet', id: prefix + '-map',
      'data-focus': 'viewport', hidden: u.preferences.listOnly}, icon('map'), t('graph')),
    link(route, {class: 'quiet', id: prefix + '-list', 'data-focus': 'list-title'},
      icon('list'), t('connectionList')),
  ];
}

function subjectGuide(u, id, rows) {
  const {el, t, view, catalog, heading, field, link, icon, jump, type} = u;
  const scope = view.field('catalog', catalog.taxa.domains.get(id).scope);
  const topic = view.taxon('domains', id);
  // Prefer an entry whose first authored subject matches. Among concepts
  // choose one with actual neighbors. Break equal scores in catalog order.
  const links = row => catalog.links.get(row.id)?.length || 0;
  const primary = row => row.domains[0] === id;
  const concepts = rows.filter(row => row.id.startsWith('concept:'));
  const connected = concepts.filter(links).sort((a, b) => primary(b) - primary(a) || links(b) - links(a));
  const focus = connected[0] || concepts[0];
  const step = focus?.levels?.at(-1);
  const choices = ['pathway', 'question', 'learning-object', 'project'].map(kind => {
    const matches = rows.filter(row => row.id.startsWith(kind + ':'));
    return matches.find(primary) || matches[0];
  }).filter(Boolean).slice(0, 3);
  return el('div', {class: 'subject-guide'},
    el('div', {class: 'topic-header'},
      el('div', {class: 'topic-copy'},
        el('div', {class: 'meta'}, link('~subjects', {id: 'all-subjects'}, t('allSubjects')), editionStatus(u)),
        heading('heading', field(topic)), el('p', {class: 'intro'}, field(scope)),
        jump('find-subject', 'search', 'secondary', icon('search'), t('findHere'))),
      focus && el('section', {class: 'concept-preview'},
        el('div', {class: 'small-label'}, u.domainGlyph(id), t('pickConcept')),
        el('h2', {}, link(focus.id, {id: 'subject-concept'}, field(view.title(focus.id).label), icon('next', 'flip'))),
        step && link(focus.id + '/' + step.id, {class: 'deep-link', id: 'subject-depth'},
          t('goDeeper'), ' · ', field(view.field(focus.id, step.label))),
        links(focus) > 0 && el('div', {class: 'link-cloud'}, connectionLinks(u, focus.id, 'subject')))),
    choices.length > 0 && el('section', {class: 'guide-choices'},
      el('h2', {}, t('guide')),
      el('div', {class: 'stops'}, choices.map(row =>
        link(row.id, {class: 'stop', id: 'subject-' + row.id.split(':')[0]},
          el('span', {class: 'kicker'}, type(row.id), row.steps && [' · ', u.stepCount(row.steps)]),
          el('strong', {}, field(view.title(row.id).label, true)), icon('next', 'flip'))))));
}

function searchResult(u, {id, target, hit}) {
  const {el, view, link, field, type, icon, status, domains, t, raw, screen, catalog} = u;
  // Result cards need only localized headings and summaries. Resolve
  // passages and relationships only for a depth hit or a cited work.
  const row = catalog.rows.get(id);
  const label = view.title(id).label;
  const summary = view.field(id, row.summary);
  const sourceLinks = row.url ? view.read(id).links : [];
  const context = domains(id);
  const level = target === id ? null : view.read(target).levels[0];
  const match = hit && hit.lang !== ({label, summary})[hit.type]?.lang;
  const depth = level && el('div', {class: 'result-depth'}, link(level.target,
    {id: 'result-level-' + id}, icon('link'), field(level.label, true)));
  const excerpt = match && el('div', {class: 'excerpt'}, t('match'), ' · ',
    raw(hit.text, hit.lang), hit.lang !== 'zxx' && [' · ', u.autonym(hit.lang)]);
  const linked = (catalog.citing.get(id) || []).filter(key => key.startsWith('concept:'));
  if (row.steps && u.frame.section === 'paths') {
    return el('li', {class: 'result path-result', 'data-id': id},
      el('h3', {}, pathwayCover(u, row, 'result-' + id, target)),
      el('div', {class: 'path-notes'}, status(label),
        el('p', {}, field(summary)), depth, excerpt,
        el('div', {class: 'link-cloud'}, context.map(tag => link('~subject/' + tag.id,
          {id: 'area-' + id + '-' + tag.id}, field(tag, true)))),
        disclosure(u, 'steps-' + id, t('steps'), el('ol', {}, row.steps.map((step, i) =>
          el('li', {}, link(step, {id: 'direct-' + id + '-' + i, 'data-pathway': id},
            field(view.title(step).label, true))))))));
  }
  return el('li', {class: 'result', 'data-id': id},
    el('div', {class: 'meta'}, el('span', {class: 'kicker'}, type(id)),
      context.map(tag => field(tag, true)),
      (row.url || row.representation) && el('span', {}, t('format.' + entryFormat(row)))),
    el('h3', {}, link(target, {id: 'result-' + id}, field(label, true),
      context[0] && screen(' · ', field(context[0], true)), icon('next', 'flip'))),
    status(summary),
    el('p', {}, field(summary)),
    row.publisher && el('div', {class: 'publisher'}, raw(row.publisher, row.sourceLocale),
      row.issued && [' · ', t('issued'), ' ', el('time', {datetime: row.issued},
        u.date(row.issued))]),
    sourceLinks.length > 0 && disclosure(u, 'explain-' + id, t('reason'),
      sourceLinks.map(edge => el('div', {class: 'source-explanation'},
        link(edge.from, {id: 'evidence-' + id + '-' + edge.from}, u.title(edge.from, false)), u.evidence(edge)))),
    depth, excerpt,
    linked.length > 0 && el('div', {class: 'link-cloud'}, linked.map(key =>
      link(key, {id: 'related-' + id + '-' + key, class: 'tag'}, u.title(key)))),
    row.steps && el('ol', {class: 'step-strip'},
      row.steps.map((step, i) => el('li', {}, link(step, {class: 'tag', 'data-pathway': id,
        id: 'direct-' + id + '-' + i}, u.number(i + 1), ' · ', field(view.title(step).label, true))))));
}

export function atlasResults(u) {
  const {el, frame, catalog, view, t, heading, field, number, select, button, focus,
    optionLabel, lookup, announce, link, icon} = u;
  const {section, filters} = frame;
  const refs = section === 'references';
  const paths = section === 'paths';
  const subject = section === 'subject' ? filters.subject : null;
  const rows = subject && [...catalog.rows.values()].filter(row => catalog.domains.get(row.id).includes(subject));
  if (subject && !rows.length) {
    return el('div', {class: 'shell collection'},
      el('span', {class: 'kicker'}, t('planned')), heading('heading', field(view.taxon('domains', subject))),
      el('p', {class: 'intro'}, t('none')),
      link('~subjects', {id: 'all-subjects', class: 'secondary'}, t('allSubjects'), icon('next', 'flip')));
  }
  const fixed = {references: 'source', paths: 'pathway', questions: 'question'}[section];
  const index = lookup();
  const count = el('h2', {id: 'results-count', tabindex: -1});
  const list = el('ol', {class: paths ? 'results path-rows' : 'results', 'aria-labelledby': 'results-count'});
  const tail = el('div', {class: 'results-tail'});
  const choices = [];
  const keys = new Set([...catalog.rows.values()].map(row => row.id.split(':')[0]));

  function refresh({more = false, silent = false} = {}) {
    if (!more && !silent) frame.shown = 12;
    const results = index.search(view, fixed ? {...filters, kind: fixed} : filters);
    const total = t('matches', {count: number(results.length)});
    count.textContent = total;
    if (!silent) announce(total);
    list.replaceChildren(...results.slice(0, frame.shown).map(hit => searchResult(u, hit)));
    tail.replaceChildren();
    if (!results.length) {
      tail.append(el('div', {class: 'empty'}, icon('search'), el('h3', {}, t('empty')),
        el('p', {}, t('emptyHint')), button('reset-empty', 'primary', clear, t('clear'))));
    } else if (results.length > frame.shown) {
      tail.append(button('show-more', 'secondary', () => {
        const next = results[frame.shown];
        frame.shown += 12;
        refresh({more: true});
        focus('result-' + next.id);
      }, t('more'), icon('down')));
    }
  }
  function clear() {
    input.querySelector('input').value = '';
    for (const item of choices) item.value = '';
    for (const key of Object.keys(filters)) delete filters[key];
    if (subject || lensFilter) return u.changeCollection('~search', 'search');
    if (paths) finder.open = true;
    refresh();
    focus('search');
  }
  function filter(key, label, options) {
    const item = select('filter-' + key, label, [['', t('any')], ...options], filters[key] || '',
      value => {
        filters[key] = value;
        if (!fixed && !filters.lens && key === 'subject') {
          return u.changeCollection(value ? '~subject/' + value : '~search', 'filter-subject');
        }
        refresh();
      });
    choices.push(item);
    return el('label', {}, el('span', {}, label), item);
  }
  const input = searchBox(u, {
    update: refresh, submit: () => focus('results-count', true),
    placeholder: t(refs ? 'searchRefs' : 'searchHint'),
  });
  const lensFilter = filters.lens && el('div', {class: 'lens-filter'},
    field(view.taxon('lenses', filters.lens)), button('reset-lens', 'quiet', clear, t('clear')));
  const controls = el('div', {class: 'filters', role: 'group', 'aria-label': t('filters')},
    filter('subject', t('subject'), subjectCounts(u).map(([id]) =>
      [id, optionLabel(view.taxon('domains', id))])),
    !fixed && filter('kind', t('kind'), [...keys].map(key => [key, t('kind.' + key)])),
    filter('language', t('languageFilter'), catalog.editions.map(tag => [tag, u.name(tag), tag])),
    (!fixed || refs) && filter('format', t('format'),
      index.formats.filter(f => !refs || !['text', 'table'].includes(f)).map(f => [f, t('format.' + f)])),
    button('clear', 'quiet', clear, t('clear')));
  const finder = paths ? disclosure(u, 'path-search', t('pathSearch'), input, controls) : [input, controls];
  refresh({silent: true});
  return el('div', {class: 'shell collection results-page' + (paths ? ' pathways' : '')},
    subject ? subjectGuide(u, subject, rows) :
      heading('heading', t(section === 'search' ? 'results' : section === 'questions' ? 'allQuestions' : section)),
    refs && el('p', {class: 'intro'}, t('refIntro'), ' ', t('requiresNetwork')),
    paths && el('p', {class: 'intro'}, t('pathIntro')),
    subject && el('h2', {}, t('allEntries')),
    finder, lensFilter, count, list, tail,
    fixed && link('~search', {class: 'quiet'}, t('allEntries'), icon('next', 'flip')));
}
