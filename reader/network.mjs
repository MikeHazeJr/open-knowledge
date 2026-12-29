// One tree drives both presentations. Each expansion follows the original
// edge order. Suppress only the edge just traversed, not parallel relations.
// A cycle can be read and followed but doesn't expand forever in place.
export function connectionTree(view, target, state) {
  const pageSize = 3;
  function branch(path, key, ancestors, via) {
    const {center, items} = view.neighborhood(path, 0, Number.MAX_SAFE_INTEGER);
    const candidates = items.filter(({link}) => !via || link.type !== via.type ||
      link.from !== via.from || link.to !== via.to);
    const canExpand = !ancestors.includes(center.id) && candidates.length > 0;
    const open = canExpand && (key === '0' || state.expanded.has(key));
    const window = state.limits.get(key) || pageSize;
    const children = open ? candidates.slice(0, window).map((item, index) => ({
      ...item, child: branch(item.record.id, key + '-' + index, [...ancestors, center.id], item.link),
    })) : [];
    return {path, key, center, children, canExpand, open, window,
      more: open ? candidates.length - children.length : 0};
  }
  return branch(target, '0', [], null);
}

export function atlasMap(u) {
  const {el, t, catalog, view, heading, frame, select, go, optionLabel} = u;
  const entries = [...catalog.rows.keys()].filter(id => id.startsWith('concept:') || catalog.links.has(id));
  const first = [...entries].sort((a, b) => {
    const weight = id => (id.startsWith('concept:') ? 100 : 0) + (catalog.links.get(id)?.length || 0);
    return weight(b) - weight(a);
  })[0];
  const target = frame.center || first;
  const container = el('div', {class: 'shell collection network-page'},
    heading('heading', t('network')), el('p', {class: 'intro'}, t('mapIntro')));
  if (!target) return el('div', {}, container, el('p', {class: 'shell'}, t('none')));
  const page = view.read(target);
  if (!entries.includes(page.id)) entries.unshift(page.id);
  container.append(el('label', {class: 'choose-center'}, el('strong', {}, t('center')),
    select('choose-center', t('center'), entries.map(id => {
      const record = view.title(id);
      return [id, [record.label, ...record.domains.slice(0, 1)].map(optionLabel).join(' · ')];
    }), page.id, id => go('~map/' + id, {origin: document.getElementById('choose-center'), focusId: 'choose-center'}))),
    connectionPanel(u, target));
  // A concept may have sources through several claims and no direct graph
  // edges. Preserve each claim's stance and locator without inventing links.
  const citations = catalog.sources.get(page.id);
  if (citations.length && !page.id.startsWith('claim:')) {
    container.append(disclosure(u, 'map-sources', t('sources') + ' · ' + u.number(citations.length),
      citations.map(({from, to}, index) => {
        const edge = view.read(from).links.find(item => item.to === to);
        return el('div', {class: 'source-explanation'},
          u.link(to, {id: 'map-source-' + index}, u.title(to, false)), u.evidence(edge),
          u.link(from, {class: 'quiet'}, t('viewEvidence'), u.icon('next', 'flip')));
      })));
  }
  return container;
}

export function connectionPanel(u, target) {
  const {el, frame, t, view, link, icon, tool, button, field, title, number, evidence,
    screen, jump, focus, announce, defer, description} = u;
  const root = view.read(target);
  const state = frame.network ||= {expanded: new Set(), limits: new Map(), camera: null};
  const {preferences} = u;
  const panel = el('section', {id: 'connections', class: 'connections', tabindex: -1,
    'aria-labelledby': 'connections-title'});
  const heading = el('h2', {id: 'connections-title'}, t('connections'), ' · ', field(root.label, true));
  if (!root.links.length) {
    panel.append(heading, el('p', {}, t('noLinks')), link(target, {class: 'quiet'}, title(root.id)));
    return panel;
  }

  const visual = el('div', {class: 'visual', id: 'visual'});
  const diagram = el('div', {class: 'diagram'});
  const viewport = el('div', {class: 'viewport', id: 'viewport', role: 'region', tabindex: 0,
    'aria-label': t('network'), 'aria-describedby': 'pan-help'}, diagram);
  const zoomText = el('span', {class: 'scale', dir: 'ltr'});
  const listing = el('div', {class: 'linear', id: 'linear'});
  const reasons = new Map();
  const explanation = el('section', {id: 'map-explanation', hidden: true, 'aria-label': t('reason'),
    keydown: event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        explain(null, true);
      }
    }});
  const listHeading = el('h3', {id: 'list-title', tabindex: -1}, t('connectionList'));
  const toggle = button('show-map', 'secondary', () => {
    preferences.listOnly = !preferences.listOnly;
    updateMode();
    const shortcut = document.getElementById('entry-map');
    if (shortcut) shortcut.hidden = preferences.listOnly;
    if (!preferences.listOnly) place();
    focus('show-map');
  });
  const pair = el('div', {class: 'network-grid'}, visual, listing);
  const zoom = (factor, x, y) => camera.zoom(factor, x, y);
  function reset() {
    state.expanded.clear();
    state.limits.clear();
    state.explained = null;
    state.camera = null;
    draw();
    place();
    focus('reset-map');
    announce(countText());
  }
  const toolbar = el('div', {class: 'camera-controls'},
    el('div', {class: 'pan-controls', dir: 'ltr'},
      tool('pan-left', t('panLeft'), 'back', () => camera.pan(70, 0)),
      tool('pan-up', t('panUp'), 'up', () => camera.pan(0, 70)),
      tool('pan-down', t('panDown'), 'up', () => camera.pan(0, -70), 'inverted'),
      tool('pan-right', t('panRight'), 'next', () => camera.pan(-70, 0))),
    el('div', {class: 'zoom-controls'},
    tool('zoom-out', t('zoomOut'), 'minus', () => zoom(1 / 1.25)),
    zoomText,
    tool('zoom-in', t('zoomIn'), 'plus', () => zoom(1.25)),
    tool('fit-map', t('fit'), 'fit', () => camera.fit()),
    tool('reset-map', t('resetView'), 'reset', reset)));
  visual.append(jump('skip-map', 'list-title', 'skip', t('skipMap')),
    viewport, toolbar, el('p', {class: 'pan-help', id: 'pan-help'}, t('pan'), ' ', t('inspectEdge')),
    explanation);
  panel.append(el('div', {class: 'section-heading'}, heading,
    frame.section === 'entry' && link('~map/' + target, {id: 'open-map', class: 'quiet'},
      icon('map'), t('openMap')), typeof SVGSVGElement !== 'undefined' && toggle), pair);
  const camera = graphCamera(viewport, diagram, state, zoomText, u);
  function updateMode() {
    visual.hidden = preferences.listOnly;
    pair.classList.toggle('list-only', preferences.listOnly);
    toggle.textContent = t(preferences.listOnly ? 'showMap' : 'list');
    toggle.setAttribute('aria-expanded', String(!preferences.listOnly));
    toggle.setAttribute('aria-controls', 'visual');
  }
  function countText() {
    return t('visibleLinks', {count: number(listing.querySelectorAll('[data-edge]').length)});
  }

  function expandControl(branch, area) {
    if (!branch.canExpand || branch.key === '0') return null;
    const id = area + '-expand-' + branch.key;
    const action = t(branch.open ? 'collapse' : 'expand');
    const domain = branch.center.domains[0];
    // Use the same action and localized name for speech and for display.
    // Keep lang/dir and any fallback notice on the name and subject.
    const label = [action, ' ', field(branch.center.label, true),
      domain && screen(' · ', field(domain, true))];
    const control = button(id, area === 'map' ? 'node-toggle' : 'quiet expansion', () => {
      if (branch.open) state.expanded.delete(branch.key);
      else state.expanded.add(branch.key);
      redraw(id, area === 'map' && !branch.open ? 'map-link-' + branch.key + '-0' : null);
    }, icon(branch.open ? 'minus' : 'plus'), area === 'list' ? label : screen(label));
    control.title = action + ' ' + description(branch.center);
    control.setAttribute('aria-expanded', String(branch.open));
    return control;
  }

  function showMore(branch, area) {
    if (!branch.more) return null;
    const id = area + '-more-' + branch.key;
    return button(id, 'more-connections', () => {
      state.limits.set(branch.key, branch.window + 3);
      redraw(area + '-link-' + branch.key + '-' + branch.children.length);
    }, t('moreLinks', {count: number(branch.more)}), screen(' · ', title(branch.center.id)));
  }

  function graphBranch(branch, edge) {
    const {key, center, children} = branch;
    const domain = center.domains[0];
    const card = el('div', {class: 'graph-card' + (key === '0' ? ' selected' : ''),
      'data-node': center.id, 'data-edge': edge?.link.type, 'data-direction': edge?.direction},
      link(branch.path, {id: 'map-link-' + key, draggable: 'false'},
        el('strong', {}, field(center.label, true)),
        el('span', {class: 'graph-domain'}, domain ? field(domain, true) : u.type(center.id)),
        edge && screen(' · ', t(edge.direction), ' · ', field(edge.link.label), ' · ', field(edge.link.why))),
      expandControl(branch, 'map'));
    const arms = children.map(item => {
      const direction = item.direction;
      const arrow = {incoming: '←', outgoing: '→', symmetric: '↔'}[direction];
      const id = item.child.key;
      const why = el('button', {type: 'button', id: 'map-why-' + id, class: 'wire-label',
        'aria-controls': 'map-explanation', 'data-alternate': 'list-link-' + id,
        'data-relation': item.link.type, title: item.link.why.text,
        click: () => explain(state.explained === id ? null : id, true)},
      el('span', {class: 'wire-arrow flip', 'aria-hidden': 'true'}, arrow),
      field(item.link.label, true), item.link.advisory && el('small', {}, t('advice')),
      screen(' · ', t(direction), ' · ', t('reason'), ' · ',
        title(center.id, false), ' · ', title(item.record.id, false)));
      reasons.set(id, {branch, item, why});
      // Tab enters an expanded branch at its first destination. The
      // relationship follows that branch in the keyboard traversal.
      return el('div', {class: 'arm'}, graphBranch(item.child, item), why);
    });
    const more = showMore(branch, 'map');
    return el('div', {class: 'branch'}, card,
      arms.length > 0 && el('div', {class: 'arms'}, arms, more));
  }

  function facts(branch, item, onMap) {
    const {link: edge, direction, record, child} = item;
    const destination = link(record.id, {
      id: (onMap ? 'map-fact-' : 'list-link-') + child.key, class: 'destination',
      'data-alternate': onMap ? 'list-link-' + child.key : null,
    }, field(record.label, true), record.domains.map(domain =>
      el('span', {class: 'context'}, ' · ', field(domain, true))));
    const other = el('span', {class: 'edge-context'}, field(branch.center.label, true));
    const arrow = el('span', {class: 'flow-arrow flip', 'aria-hidden': 'true', dir: 'ltr'},
      direction === 'symmetric' ? '↔' : '→');
    return el('div', {class: 'facts', 'data-from': edge.from, 'data-to': edge.to, 'data-stance': edge.stance},
      el('div', {class: 'relation'}, field(edge.label, true), ' · ', t(direction)),
      el('div', {class: 'edge-title'},
        direction === 'incoming' ? [destination, ' ', arrow, ' ', other] : [other, ' ', arrow, ' ', destination]),
      el('code', {dir: 'ltr'}, record.id),
      edge.advisory && el('div', {class: 'advice'}, t('advice')),
      edge.stance ? evidence(edge) : el('p', {}, field(edge.why)),
      edge.claim && link(edge.claim, {
        id: (onMap ? 'map-claim-' : 'edge-claim-') + child.key, class: 'quiet edge-claim',
        'data-alternate': onMap ? 'edge-claim-' + child.key : null,
      }, t('viewEvidence'), icon('next', 'flip')));
  }

  function explain(key, moveFocus = false) {
    const previous = reasons.get(state.explained);
    const current = reasons.get(key);
    state.explained = current ? key : null;
    for (const [id, {why}] of reasons) why.setAttribute('aria-expanded', String(id === key));
    explanation.hidden = !current;
    if (current) {
      explanation.replaceChildren(
        el('h3', {id: 'map-reason', tabindex: -1, 'data-alternate': 'list-link-' + key}, t('reason')),
        facts(current.branch, current.item, true),
        button('map-return', 'quiet', () => explain(null, true), icon('back', 'flip'), t('backToMap')));
      if (moveFocus) focus('map-reason', true);
    } else {
      explanation.replaceChildren();
      if (moveFocus && previous) focus(previous.why.id);
    }
  }

  function linearBranch(branch) {
    if (!branch.children.length) return null;
    const list = el('ol', {class: 'connection-list'});
    for (const item of branch.children) {
      const {link: edge, direction, record, child} = item;
      list.append(el('li', {class: 'connection', 'data-node': record.id,
        'data-edge': edge.type, 'data-direction': direction},
        facts(branch, item, false),
        el('div', {class: 'branch-actions'}, expandControl(child, 'list'),
          link('~map/' + record.id, {id: 'center-' + child.key, class: 'quiet'},
            icon('map'), t('moreAt'), ' ', field(record.label, true))),
        linearBranch(child)));
    }
    return el('div', {class: 'connections-group'}, list, showMore(branch, 'list'));
  }

  function draw() {
    const tree = connectionTree(view, target, state);
    reasons.clear();
    listing.replaceChildren(listHeading, link(target, {id: 'list-link-0', class: 'list-center'},
      title(root.id)), linearBranch(tree));
    if (typeof SVGSVGElement !== 'undefined') diagram.replaceChildren(graphBranch(tree));
    explain(state.explained);
    updateMode();
  }
  function place() {
    if (!visual.hidden) camera.place();
  }
  function redraw(id, neighbor) {
    const old = document.getElementById(id)?.getBoundingClientRect();
    draw();
    place();
    const current = document.getElementById(id);
    if (old && current && id.startsWith('map-')) {
      const box = current.getBoundingClientRect();
      camera.pan(old.left - box.left, old.top - box.top);
    }
    // Show the new branch immediately even on a touch screen. Pan just
    // enough for its first neighbor, then keep the activator in view.
    if (neighbor) {
      camera.reveal(document.getElementById(neighbor));
      camera.reveal(current);
    }
    focus(id);
    announce(countText());
  }
  draw();
  defer(() => camera.mount());
  return panel;
}

// Plain HTML nodes above decorative wires. Only the drawing is transformed,
// so a clipped or unavailable diagram cannot remove any linear destination.
function graphCamera(viewport, diagram, state, output, u) {
  const clamp = (v, low, high) => Math.min(high, Math.max(low, v));
  const fingers = new Map();
  let dragged = false;
  let dimensions;
  let layout;

  function paint() {
    const c = state.camera;
    if (!c || !viewport.clientWidth) return;
    const w = diagram.offsetWidth * c.scale;
    const h = diagram.offsetHeight * c.scale;
    c.x = clamp(c.x, Math.min(0, 72 - w), viewport.clientWidth - Math.min(w, 72));
    c.y = clamp(c.y, Math.min(0, 56 - h), viewport.clientHeight - Math.min(h, 56));
    diagram.style.transform = 'translate(' + c.x + 'px,' + c.y + 'px) scale(' + c.scale + ')';
    const scale = u.number(Math.round(c.scale * 100)) + '%';
    if (output.textContent !== scale) output.textContent = scale;
  }
  function fit(initial = false) {
    const w = viewport.clientWidth;
    const h = viewport.clientHeight;
    if (!w || !h) return;
    const scale = clamp(Math.min((w - 32) / diagram.offsetWidth, (h - 30) / diagram.offsetHeight),
      initial ? 0.76 : 0.15, 1);
    const dx = (w - diagram.offsetWidth * scale) / 2;
    state.camera = {scale, x: initial && dx < 0 ? u.dir === 'rtl' ? dx * 2 - 10 : 10 : dx,
      y: Math.max(initial ? 14 : -Infinity, (h - diagram.offsetHeight * scale) / 2)};
    paint();
  }
  function pan(dx, dy) {
    if (!state.camera || (!dx && !dy)) return;
    state.camera.x += dx;
    state.camera.y += dy;
    paint();
  }
  function zoom(factor, x = viewport.clientWidth / 2, y = viewport.clientHeight / 2) {
    const c = state.camera;
    if (!c) return;
    const next = clamp(c.scale * factor, 0.15, 2.5);
    const ratio = next / c.scale;
    Object.assign(c, {x: x + (c.x - x) * ratio, y: y + (c.y - y) * ratio, scale: next});
    paint();
  }
  function reveal(item) {
    if (item === viewport) return keepFocusVisible(item);
    if (!item || !diagram.contains(item)) return;
    const bounds = viewport.getBoundingClientRect();
    const box = item.getBoundingClientRect();
    const shift = (start, end, min, max) => {
      if (start < min + 10) return min + 10 - start;
      if (end > max - 10) return max - 10 - end;
      return 0;
    };
    pan(shift(box.left, box.right, bounds.left, bounds.right),
      shift(box.top, box.bottom, bounds.top, bounds.bottom));
    keepFocusVisible(item);
  }
  function keepFocusVisible(item) {
    // Tab can scroll the page to the node's old position before focusin.
    // The region itself can also be only partly visible on first focus.
    // Don't move a pointer target between touch-down and click, or scroll
    // to the adjacent branch being revealed during expansion.
    if (item === document.activeElement && item.matches(':focus-visible')) {
      const placed = item.getBoundingClientRect();
      if (placed.top < 8 || placed.bottom > innerHeight - 8) {
        item.scrollIntoView({block: 'nearest', inline: 'nearest'});
      }
    }
  }

  function wires() {
    if (typeof SVGSVGElement === 'undefined') return;
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('class', 'wires');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('viewBox', '0 0 ' + diagram.offsetWidth + ' ' + diagram.offsetHeight);
    const vertical = diagram.classList.contains('vertical');
    const rtl = u.dir === 'rtl';
    // The diagram is the only positioned ancestor of each card.
    function point(card, start) {
      const x = card.offsetLeft;
      const y = card.offsetTop;
      if (vertical) return [x + card.offsetWidth / 2, y + (start ? card.offsetHeight : 0)];
      return [x + (rtl !== start ? card.offsetWidth : 0), y + card.offsetHeight / 2];
    }
    for (const arm of diagram.querySelectorAll('.arm')) {
      const parent = arm.parentElement.parentElement.firstElementChild;
      const child = arm.querySelector(':scope > .branch > .graph-card');
      const [x1, y1] = point(parent, true);
      const [x2, y2] = point(child, false);
      const path = document.createElementNS(ns, 'path');
      const center = (x2 - x1) * 0.27;
      const side = x2 + (rtl ? 1 : -1) * (child.offsetWidth / 2 + 18);
      const points = vertical
        ? (arm.previousElementSibling ? ' V' + (y1 + 8) + ' H' + side + ' V' + (y2 - 8) : '') +
          ' H' + x2 + ' V' + y2
        : 'C' + (x1 + center) + ' ' + y1 + ' ' + x1 + ' ' + y2 + ' ' + (x1 + center) + ' ' + y2 +
          ' H' + x2;
      path.setAttribute('d', 'M' + x1 + ' ' + y1 + ' ' + points);
      svg.append(path);
    }
    diagram.querySelector('svg.wires')?.remove();
    diagram.prepend(svg);
  }
  function place() {
    if (!viewport.clientWidth || !viewport.isConnected) return;
    diagram.classList.toggle('vertical', viewport.clientWidth < 450);
    const next = viewport.clientWidth + ':' + viewport.clientHeight;
    const geometry = next + ':' + diagram.offsetWidth + ':' + diagram.offsetHeight;
    // ResizeObserver also delivers an initial notification. Skip rebuilding
    // an identical diagram after first paint, but redraw after every expansion.
    if (geometry === layout && diagram.querySelector('.wires')) return;
    layout = geometry;
    wires();
    if (!state.camera || (dimensions && next !== dimensions)) fit(true);
    else paint();
    dimensions = next;
    reveal(document.activeElement);
  }
  function mount() {
    place();
    const observer = typeof ResizeObserver === 'function' ? new ResizeObserver(place) : null;
    observer?.observe(viewport);
    observer?.observe(diagram);
    viewport.addEventListener('focusin', event => reveal(event.target));
    viewport.addEventListener('keydown', event => {
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      const action = {
        ArrowLeft: () => pan(48, 0), ArrowRight: () => pan(-48, 0),
        ArrowUp: () => pan(0, 48), ArrowDown: () => pan(0, -48),
        '+': () => zoom(1.25), '=': () => zoom(1.25), '-': () => zoom(0.8), '0': () => fit(),
      }[event.key];
      if (action) {
        event.preventDefault();
        action();
        reveal(event.target);
      }
    });
    viewport.addEventListener('dragstart', event => event.preventDefault());
    viewport.addEventListener('pointerdown', event => {
      if (event.button !== 0) return;
      if (fingers.size === 0) dragged = false;
      fingers.set(event.pointerId, {x: event.clientX, y: event.clientY});
      event.target.setPointerCapture(event.pointerId);
    });
    viewport.addEventListener('pointermove', event => {
      const old = fingers.get(event.pointerId);
      if (!old) return;
      const dx = event.clientX - old.x;
      const dy = event.clientY - old.y;
      if (!dragged && Math.abs(dx) + Math.abs(dy) < 6) return;
      dragged = true;
      viewport.classList.add('dragging');
      if (fingers.size === 1) pan(dx, dy);
      else {
        const other = [...fingers.values()].find(p => p !== old);
        const start = Math.hypot(old.x - other.x, old.y - other.y);
        const distance = Math.hypot(event.clientX - other.x, event.clientY - other.y);
        const bounds = viewport.getBoundingClientRect();
        if (start > 2) zoom(distance / start, other.x - bounds.left, other.y - bounds.top);
      }
      old.x = event.clientX;
      old.y = event.clientY;
    });
    for (const eventName of ['pointerup', 'pointercancel', 'lostpointercapture']) {
      viewport.addEventListener(eventName, event => {
        fingers.delete(event.pointerId);
        if (!fingers.size) viewport.classList.remove('dragging');
      });
    }
    viewport.addEventListener('click', event => {
      if (dragged && event.detail > 0) {
        event.preventDefault();
        event.stopPropagation();
      }
    }, true);
    return () => observer?.disconnect();
  }
  return {mount, place, fit, pan, zoom, reveal};
}
