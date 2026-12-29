// Document-local navigation, independent of any learner history. The only
// value sent to the browser history API is an index into this tab's frames.
// Keep the fixed draft inspection separate from guest integration options.
export function startAtlas({mountActivity, onReader} = {}, workshop) {
  const app = document.getElementById('app');
  app.setAttribute('aria-busy', 'true');
  const status = document.getElementById('announce');
  const data = JSON.parse(document.getElementById('catalog').textContent);
  const catalog = workshop ? workshop.index(data) : atlasCatalog(data);
  catalog.supported = JSON.parse(document.getElementById('languages').textContent);
  catalog.editions = catalog.data.mode === 'example' ? Object.keys(catalog.data.locales) : catalog.supported;
  const messages = JSON.parse(document.getElementById('messages').textContent);
  const initial = new URL(location.href).searchParams.get('lang');
  let locale = atlasLocale(catalog, messages, initial);
  let view = catalog.view(locale.lang);
  let explicit = !!initial;
  let search;
  const frames = [];
  const preferences = {listOnly: typeof SVGSVGElement === 'undefined'};
  app.classList.toggle('text-controls', preferences.listOnly);
  let position = -1;
  let historyEnabled = true;
  let release = [];
  let lastFrame = null;
  try { history.scrollRestoration = 'manual'; } catch { /* optional */ }

  function route(raw, options = {}) {
    const frame = {
      path: raw, section: 'home', filters: {}, shown: 12, pathId: options.pathId,
      ...options.query !== undefined && {filters: {query: options.query}},
    };
    try {
      const [kind, ...rest] = raw.split('/');
      const suffix = rest.join('/');
      if (!raw) return frame;
      if (['~subjects', '~paths', '~references', '~questions', '~search', '~map'].includes(raw)) {
        frame.section = raw.slice(1);
      } else if (kind === '~subject' && catalog.taxa.domains.has(suffix)) {
        frame.section = 'subject';
        frame.filters.subject = suffix;
      } else if (kind === '~lens' && catalog.taxa.lenses.has(suffix)) {
        frame.section = 'search';
        frame.filters.lens = suffix;
      } else if (kind === '~map') {
        frame.section = 'map';
        frame.center = view.read(suffix).target;
        frame.path = '~map/' + frame.center;
      } else if (kind === '~workshop' && workshop) {
        const source = view.read(suffix).target;
        if (!workshop.matches(source)) throw new RangeError('Unknown workshop');
        frame.source = source;
        frame.section = 'workshop';
        frame.path = '~workshop/' + source;
      } else {
        const page = view.read(raw);
        frame.path = page.target;
        frame.page = page.id;
        frame.section = 'entry';
      }
    } catch (error) {
      if (!(error instanceof RangeError)) throw error;
      frame.section = 'missing';
    }
    return frame;
  }

  function href(path) {
    return (explicit ? '?lang=' + encodeURIComponent(locale.lang) : '') + '#' + path;
  }
  function write(action) {
    if (!historyEnabled) return;
    const path = frames[position].path;
    const state = {atlas: position};
    try {
      history[action](state, '', href(path));
    } catch {
      // Local-file hosts may accept a fragment but reject query changes.
      try { history[action](state, '', '#' + path); }
      catch { historyEnabled = false; }
    }
  }

  // Only offer canonical passages. A trial is not a passage or a visit.
  // Keep its values, searches, filters and frame stacks out of Studio.
  function notifyReader(reason) {
    if (!onReader) return;
    const frame = frames[position];
    const target = frame.page ? frame.path : null;
    try {
      onReader({
        menu: app.querySelector('.main-menu'), catalog, target, locale: locale.lang, reason,
        ...frame.source && workshop.studioActions(focus),
        open(request) {
          if (request?.locale !== locale.lang || typeof request.target !== 'string') return false;
          try {
            if (view.read(request.target).target !== request.target) return false;
          } catch { return false; }
          go(request.target, {origin: target ? {id: target} : undefined});
          return true;
        },
        language: tag => setLanguage(tag, target),
      });
    } catch { /* optional private tools cannot block guest navigation */ }
  }

  function replace(path, reason = 'context') {
    frames[position].path = path;
    write('replaceState');
    const plain = document.getElementById('plain-edition');
    if (plain && frames[position].page) plain.hash = path;
    if (frames[position].page) notifyReader(reason);
    for (const route of document.querySelectorAll('#entry-map, #entry-list, #open-map')) {
      route.dataset.route = '~map/' + path;
      route.href = href(route.dataset.route);
    }
    const trial = document.getElementById('open-workshop');
    if (trial) {
      trial.dataset.route = '~workshop/' + path;
      trial.href = href(trial.dataset.route);
    }
  }
  // Switching a facet changes the subject heading and breadcrumb with it.
  // The query, other filters and disclosure choices stay in this frame.
  function changeCollection(path, focusId) {
    const frame = frames[position];
    frame.section = route(path).section;
    frame.shown = 12;
    frame.y = scrollY;
    replace(path);
    paint({focusId, restore: true});
    announce(document.getElementById('results-count').textContent);
  }
  function focus(id, center = false) {
    let target = document.getElementById(id);
    // The reader can hide graphics on the map before returning to its
    // origin. The equivalent list link is then the same shortcut.
    if (target?.hidden && (id === 'entry-map' || id === 'subject-map')) {
      target = document.getElementById(id.replace('-map', '-list'));
    }
    const activity = frames[position].activityFocus;
    if (activity && id === activity) {
      const host = document.getElementById('activity');
      const prompt = host && Array.from(host.querySelectorAll('[data-passage]'))
        .find(item => item.dataset.passage === id);
      if (prompt) {
        host.closest('details').open = true;
        target = prompt;
      }
    }
    if (target?.closest('.visual[hidden]')) {
      target = document.getElementById(target.dataset.alternate || id.replace(/^map-/, 'list-')) ||
        document.getElementById('list-title');
      if (target.closest('.visual[hidden]')) target = document.getElementById('list-title');
    }
    if (!target || target.closest('[hidden]')) target = document.querySelector('main h1');
    if (!target) return;
    target.setAttribute('data-navigated', '');
    target.focus({preventScroll: true});
    reveal(target, center);
  }
  function reveal(target, center = false) {
    const box = target.getBoundingClientRect();
    if (center || box.top < 8 || box.bottom > innerHeight - 8) {
      target.scrollIntoView({block: center ? 'center' : 'nearest', inline: 'nearest'});
    }
  }
  function watchTerm(term) {
    if (typeof ResizeObserver !== 'function' || typeof IntersectionObserver !== 'function') return;
    // Text can reflow without a window resize. Remember when the reader
    // scrolls away, since the browser may adjust scrollY during reflow.
    let visible = false;
    let size;
    function update() {
      if (!term.isConnected || term !== document.activeElement) return stop();
      const next = getComputedStyle(term).fontSize;
      if (visible && size !== next) reveal(term);
      size = next;
      const {top, bottom} = term.getBoundingClientRect();
      visible = top >= 0 && bottom <= innerHeight;
    }
    const resize = new ResizeObserver(update);
    const intersection = new IntersectionObserver(update, {threshold: 1});
    function stop() {
      resize.disconnect();
      intersection.disconnect();
    }
    resize.observe(term);
    intersection.observe(term);
    term.addEventListener('blur', stop, {once: true});
  }
  function announce(...items) {
    status.lang = locale.ui;
    status.dir = locale.uiDir;
    status.replaceChildren(...items.flat(Infinity).filter(Boolean));
  }
  function readingPosition(frame) {
    // Tab can cross the workshop link on the way to an outer return and
    // Shift+Tab crosses topic and depth links on the way to the header.
    // Crossing these links doesn't select a different passage.
    // Following it still records the actual origin in remember().
    const previous = document.getElementById(frame.lastContent);
    if (frame.page && previous?.closest('.article > .meta, .article > .depths, #open-workshop')) return frame.path;
    return frame.lastContent;
  }
  function remember(origin, returnTo) {
    const frame = frames[position];
    if (!frame) return;
    frame.y = scrollY;
    const inTrail = origin?.closest?.('.trail, .return-link');
    frame.focus = returnTo || (!inTrail && origin?.id) || readingPosition(frame) || frame.focus;
    if (returnTo) {
      frame.openTerm = null;
      // A project term may be displayed inside a learning object. Keep
      // the host passage in history and its embedded occurrence in focus.
      if (returnTo.startsWith(frame.page + '/')) replace(returnTo);
    }
  }
  function go(path, options = {}) {
    remember(options.origin, options.returnTo);
    const current = frames[position];
    const next = route(path, options);
    if (next.source && next.source === current.path) current.focus = current.path;
    const samePage = next.page && current?.page === next.page;
    if (samePage) next.pathId ||= current.pathId;
    if (options.returnTo) {
      // A term may lead to another depth in its own record. Save this
      // occurrence before inheriting any outer return from that record.
      next.fromTerm = options.returnTo;
      next.fromIndex = position;
    } else if (samePage) {
      next.fromTerm = current.fromTerm;
      next.fromIndex = current.fromIndex;
    }
    frames.splice(++position, Infinity, next);
    write('pushState');
    paint({focusId: options.focusId, reason: 'visit'});
  }
  function move(index) {
    if (!frames[index] || index === position) return;
    remember(document.activeElement?.closest('main [id]'));
    if (historyEnabled) {
      try { history.go(index - position); return; }
      catch { historyEnabled = false; }
    }
    position = index;
    paint({restore: true});
  }
  function readHash() {
    const fragment = location.hash.slice(1);
    try { return decodeURIComponent(fragment); }
    catch { return fragment; }
  }
  function onHistory(event) {
    const path = readHash();
    if (event.type === 'hashchange' && frames[position]?.path === path) return;
    const index = event.state?.atlas;
    const known = Number.isInteger(index) && frames[index]?.path === path;
    if (known && position === index) return;
    if (position >= 0) {
      const active = document.activeElement;
      // Browser Back from a definition should highlight its term, not a
      // transient link inside a closed disclosure.
      remember(active?.closest('main [id]'));
    }
    if (known) position = index;
    else {
      const next = route(path);
      frames.splice(++position, Infinity, next);
    }
    write('replaceState');
    paint({restore: known});
  }

  function setLanguage(tag, anchor) {
    const frame = frames[position];
    const focusId = anchor || readingPosition(frame) || frame.page && frame.path || 'heading';
    if (frame.page && focusId.startsWith(frame.page + '/')) frame.path = focusId;
    frame.y = scrollY;
    explicit = true;
    locale = atlasLocale(catalog, messages, tag);
    view = catalog.view(locale.lang);
    write('replaceState');
    paint({restore: true, focusId});
    const local = document.getElementById(focusId)?.closest('.passage, article, main');
    const notice = local?.querySelector('.passage > [data-fallback], .passage > [id^="machine-"]') ||
      local?.querySelector('[data-fallback]');
    const copy = notice?.cloneNode(true);
    copy?.removeAttribute('id');
    announce(node('bdi', {lang: locale.lang, dir: locale.dir}, locale.name(locale.lang)), copy && [' · ', copy]);
  }

  function paint({focusId, restore = false, cold = false, reason = 'context'} = {}) {
    const frame = frames[position];
    for (const dispose of release) dispose();
    release = [];
    document.documentElement.lang = locale.lang;
    document.documentElement.dir = locale.dir;
    app.lang = locale.ui;
    app.dir = locale.dir;
    const deferred = [];
    const helpers = createUI({
      catalog, view, locale, frame, position, href, go, move, focus, announce, replace, changeCollection, setLanguage, preferences,
      previous: frames.slice(0, position), canAdvance: position + 1 < frames.length,
      lookup: () => search ||= atlasSearch(catalog),
      defer: callback => deferred.push(callback), mountActivity, workshop,
    });
    status.replaceChildren();
    try {
      const elements = atlasViews(helpers);
      app.replaceChildren(...elements);
      delete app.dataset.error;
      for (const setup of deferred) {
        const dispose = setup();
        if (typeof dispose === 'function') release.push(dispose);
      }
    } catch {
      app.dataset.error = 'view';
      app.replaceChildren(node('main', {class: 'shell startup'},
        helpers.heading('heading', locale.t('error')),
        helpers.button('retry', 'primary', () => location.reload(), locale.t('retry')), ' ',
        helpers.textLink()));
      focus('heading');
      return;
    } finally {
      app.removeAttribute('aria-busy');
    }
    const title = app.querySelector('h1 bdi') || app.querySelector('h1');
    document.title = (title?.firstChild?.nodeValue || title?.textContent || locale.t('home')) + ' · Open Knowledge';
    const target = focusId || restore && frame.focus || frame.page && frame.path ||
      (frame.section === 'search' && !frame.filters.query && frame.path === '~search' ? 'search' : 'heading');
    notifyReader(reason);
    window.scrollTo(0, restore ? frame.y || 0 : 0);
    if (!cold || frame.path) {
      focus(target);
      // Put some text below the heading in view on arrival. Back and
      // Forward keep their own scroll positions, even within one passage.
      const active = document.activeElement;
      if ((!restore || focusId) && active?.matches('#list-title, .passage > h2')) {
        active.scrollIntoView({block: 'start', inline: 'nearest'});
      }
    }
    lastFrame = frame;
  }

  // Keep recent focus only in this document. Focusing an item is not a visit.
  app.addEventListener('focusin', event => {
    const target = event.target;
    if (!target.closest('main') || target.closest('.language-select, .trail, .return-link')) return;
    // Native focus can scroll only the text baseline into view when
    // tabbing past a subject guide. Reveal the rest of the input too.
    if (target.id === 'search') reveal(target);
    if (target.matches('.passage .term')) watchTerm(target);
    const frame = frames[position];
    if (target.closest('#activity')) {
      const anchor = target.closest('[data-passage]')?.dataset.passage;
      const owner = anchor?.split('/')[0];
      if (owner === frame.page || (owner?.startsWith('project:') && catalog.usedBy.get(frame.page)?.includes(owner))) {
        frame.activityFocus = frame.lastContent = anchor;
      }
    } else if (target.id) {
      frame.lastContent = target.id;
      frame.activityFocus = null;
    }
  });
  window.addEventListener('popstate', onHistory);
  window.addEventListener('hashchange', onHistory);
  window.addEventListener('pageshow', event => {
    if (event.persisted && lastFrame) focus(lastFrame.lastContent || lastFrame.path);
  });
  frames.push(route(readHash()));
  position = 0;
  write('replaceState');
  paint({cold: true});
}

export function launchAtlas(options, workshop) {
  try {
    startAtlas(options, workshop);
  } catch {
    const app = document.getElementById('app');
    app.dataset.error = 'startup';
    app.removeAttribute('aria-busy');
    const loading = document.querySelector('.loading');
    if (loading) {
      loading.setAttribute('role', 'alert');
      loading.replaceChildren('The atlas could not open. Try the text edition below. ',
        node('span', {lang: 'pt-BR'}, 'Não foi possível abrir o atlas. Tente a edição em texto abaixo.'));
    }
  }
}
