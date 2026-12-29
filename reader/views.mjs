export function atlasViews(u) {
  const {el, t, ui, lang, catalog, frame, position, previous, canAdvance, move, link,
    icon, tool, jump, heading, language, textLink, atlasMark, autonym, controls} = u;
  const section = frame.section;
  const items = [
    ['home', ''], ['subjects', '~subjects'], ['network', '~map'],
    ['paths', '~paths'], ['references', '~references'],
  ];
  const active = section === 'subject' ? 'subjects' : section === 'map' ? 'network' : section;
  const previewLanguage = !catalog.supported.includes(lang) && catalog.data.mode !== 'example';
  const nav = el('nav', {class: 'main-menu', 'aria-label': t('menu')},
    items.map(([key, path]) => link(path, {
      id: 'nav-' + key, 'aria-current': active === key ? 'page' : null,
    }, key === 'network' || key === 'references' ? [
      el('span', {class: 'wide-label'}, t(key)),
      el('span', {class: 'short-label'}, t(key === 'network' ? 'graph' : 'sources')),
    ] : t(key))));
  const header = el('header', {id: 'top', tabindex: -1},
    el('div', {class: 'shell masthead'},
      link('', {id: 'brand', class: 'brand', lang: 'en', dir: 'ltr'}, atlasMark(), 'Open Knowledge'),
      nav,
      el('div', {class: 'tools'},
        section !== 'home' && section !== 'search' &&
          link('~search', {id: 'open-search', class: 'tool', title: t('searchAtlas'),
            'aria-label': t('searchAtlas')}, u.graphics ? icon('search') : t('search')),
        language())),
    (catalog.data.mode !== 'published' || ui !== lang || previewLanguage) && el('div', {class: 'notice', ...controls},
      u.workshop && el('span', {}, t('pilotDraft')),
      catalog.data.mode === 'example' && el('span', {}, t(catalog.data.translations.some(entry => entry.method.startsWith('machine') &&
        entry.editorial.state !== 'approved') ? 'previewMachine' : 'preview')),
      previewLanguage && el('span', {}, t('previewLanguage')),
      ui !== lang && el('span', {}, t('controls'), ' ', autonym(ui), ' · ', autonym(lang))));
  const main = el('main', {id: 'main', tabindex: -1});
  const footer = el('footer', {}, el('div', {class: 'shell bottom'},
    textLink(), el('a', {href: 'text/catalog.json', download: 'catalog.json'}, t('download')),
    jump('jump-top', 'top', 'quiet', t('top'), icon('up'))));

  function crumb(entry) {
    if (entry.page) return u.title(entry.page, false);
    if (entry.section === 'subject') return u.field(u.view.taxon('domains', entry.filters.subject), true);
    if (entry.center) return [t('graph'), ' · ', u.title(u.view.read(entry.center).id, false)];
    return t(entry.section === 'map' ? 'network' : entry.section === 'missing' ? 'notFound' :
      entry.section === 'questions' ? 'allQuestions' : entry.section);
  }
  if (section !== 'home' || position || canAdvance) {
    const trail = el('ol', {class: 'crumbs'});
    // Home and the latest distinct destinations. Native history retains every step.
    trail.append(el('li', {}, link('', {id: 'crumb-home'}, t('home'))));
    const recent = [];
    const identity = item => item.page || (item.section === 'subject' || item.center ? item.path : item.section);
    const seen = new Set([identity(frame), 'home', 'missing']);
    for (let i = position - 1; i >= 0 && recent.length < 2; i--) {
      const item = previous[i];
      const key = identity(item);
      if (seen.has(key)) continue;
      seen.add(key);
      recent.unshift(el('li', {}, icon('chevron', 'flip'),
        link(item.path, {id: 'crumb-' + i, 'data-index': i}, crumb(item))));
    }
    if (section !== 'home') trail.append(...recent,
      el('li', {'aria-current': 'page'}, icon('chevron', 'flip'), el('span', {}, crumb(frame))));
    main.append(el('nav', {class: 'shell trail', 'aria-label': t('trail')},
      position > 0 && tool('back', t('back'), 'back', () => move(position - 1), 'flip-icon'),
      canAdvance && tool('forward', t('forward'), 'next', () => move(position + 1), 'flip-icon'),
      trail));
  }

  switch (section) {
    case 'home': main.append(atlasHome(u)); break;
    case 'subjects': main.append(atlasSubjects(u)); break;
    case 'map': main.append(atlasMap(u)); break;
    case 'entry': main.append(atlasEntry(u)); break;
    case 'workshop': main.append(u.workshop.render(u)); break;
    case 'missing': main.append(el('div', {class: 'shell startup'},
      heading('heading', t('notFound')), el('p', {}, t('notFoundHint')),
      link('~search', {class: 'primary'}, icon('search'), t('searchAtlas')))); break;
    default: main.append(atlasResults(u));
  }
  return [jump('skip', 'main', 'skip', t('skip')), header, main, footer];
}
