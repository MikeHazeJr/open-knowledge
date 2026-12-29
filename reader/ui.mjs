// Catalog strings are always passed to append as plain text, never as markup.
export function node(tag, attrs, ...children) {
  const element = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value == null || value === false) continue;
    if (typeof value === 'function') element.addEventListener(key, value);
    else element.setAttribute(key, value === true ? '' : value);
  }
  element.append(...children.flat(Infinity).filter(value => value != null && value !== false));
  return element;
}

export function createUI(context) {
  const {catalog, view, locale, frame, href, go, move, setLanguage, focus} = context;
  const {t, lang, name, ui, uiDir, number} = locale;
  const {data} = catalog;
  const el = node;
  const icon = drawIcon;
  const controls = {lang: ui, dir: uiDir};
  const languageOf = tag => ({lang: tag, dir: data.locales[tag]?.dir || 'auto'});
  const autonym = tag => el('bdi', languageOf(tag), name(tag));
  const raw = (text, tag) => el('bdi', languageOf(tag), text);
  const screen = (...content) => el('span', {class: 'sr', ...controls}, ...content);
  const type = id => t('kind.' + id.split(':')[0]);
  const stepCount = steps => t(steps.length === 1 ? 'oneStep' : 'stepCount', {count: number(steps.length)});
  const actual = locale.fallback;
  const graphics = typeof SVGSVGElement !== 'undefined';
  let serial = 0;

  function button(id, cls, action, ...content) {
    return el('button', {type: 'button', id, class: cls, click: action}, ...content);
  }
  function tool(id, label, glyph, action, cls = '') {
    return el('button', {
      type: 'button', id, class: 'tool ' + cls, title: label, 'aria-label': label, click: action,
    }, graphics ? icon(glyph) : label);
  }
  function link(path, attrs, ...content) {
    const anchor = el('a', {
      id: 'go-' + (++serial), href: href(path), 'data-route': path, ...attrs,
    }, ...content);
    anchor.addEventListener('click', event => {
      if (event.defaultPrevented || event.button !== 0 ||
          event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      if (anchor.hasAttribute('data-index')) move(Number(anchor.dataset.index));
      else go(anchor.dataset.route, {origin: anchor, pathId: anchor.dataset.pathway,
        returnTo: anchor.dataset.return, focusId: anchor.dataset.focus});
    });
    return anchor;
  }
  function external(url, ...content) {
    return el('a', {href: url, rel: 'noreferrer noopener external', class: 'external'},
      ...content, icon('external'));
  }
  function textLink() {
    const tag = catalog.editions.includes(actual) ? actual : 'en';
    if (frame.source) return el('a', {href: 'text/string-' + tag + '.html#' + frame.source,
      id: 'plain-edition', hreflang: tag}, t('textEdition'), tag !== lang && [' · ', autonym(tag)]);
    const filename = tag === 'en' ? 'index' : 'catalog-' + tag;
    return el('a', {href: 'text/' + filename + '.html' + (frame.page ? '#' + frame.path : ''),
      id: 'plain-edition', hreflang: tag}, t('textEdition'), tag !== lang && [' · ', autonym(tag)]);
  }
  function fallback(meta, compact = false) {
    if (!meta.fallback) return null;
    const full = t('missing', {requested: name(meta.requested), actual: name(meta.lang)});
    const spoken = locale.parts('missing', {requested: autonym(meta.requested), actual: autonym(meta.lang)});
    return el('small', {class: 'fallback', ...controls, title: full, 'data-fallback': meta.lang},
      compact ? [el('span', {'aria-hidden': 'true'}, t('fallbackShort', {
        requested: meta.requested, actual: meta.lang,
      })), screen(spoken)] : spoken);
  }
  function field(meta, compact = false) {
    const machine = meta.method?.startsWith('machine') && meta.review !== 'approved';
    return el('span', {class: 'field'},
      el('bdi', {lang: meta.lang, dir: meta.dir}, meta.text,
        machine && el('sup', {class: 'unreviewed', title: t('machine'), 'aria-hidden': 'true', ...controls}, '\u2060*')),
      fallback(meta, compact));
  }
  function status(meta) {
    return el('span', {class: 'status', ...controls},
      autonym(meta.lang), ' · ', t(meta.method === 'original' ? 'original' : 'translation'),
      ' · ', t(meta.review === 'approved' ? 'approved' : 'unreviewed'));
  }
  function domains(id) {
    return catalog.domains.get(id).map(key => view.taxon('domains', key));
  }
  function title(id, subject = true) {
    const record = view.title(id);
    return [field(record.label, true),
      subject && record.domains[0] && el('span', {class: 'context'}, ' · ', field(record.domains[0], true))];
  }
  function description(record) {
    return [record.label, ...record.domains.slice(0, 1)]
      .map(item => item.text + (item.fallback ? ' · ' + name(item.lang) : '')).join(' · ');
  }
  function select(id, label, options, value, onChange, cls) {
    const input = el('select', {id, class: cls, 'aria-label': label,
      change: event => onChange(event.target.value)});
    for (const [key, text, tag] of options) {
      const option = el('option', {value: key, ...tag && languageOf(tag)}, text);
      option.selected = key === value;
      input.append(option);
    }
    return input;
  }
  function language(id = 'language', anchor) {
    const choices = [...new Set(['en', ...catalog.editions, lang])];
    const label = t(anchor ? 'choose' : 'language');
    return el('label', {class: 'language', ...controls}, icon('language'),
      anchor ? el('span', {}, label) : el('span', {class: 'short-language', 'aria-hidden': 'true'},
        autonym(lang), icon('down')),
      select(id, label, choices.map(tag => [tag, name(tag), tag]), lang,
        tag => setLanguage(tag, anchor), 'language-select'));
  }
  function heading(id, ...content) {
    return el('h1', {id, tabindex: -1}, ...content);
  }
  function jump(id, target, cls, ...content) {
    return button(id, cls, () => focus(target, true), ...content);
  }
  function sectionTitle(label, action = null) {
    return el('div', {class: 'section-heading'}, el('h2', {}, label), action);
  }
  function optionLabel(item) {
    return item.text + (item.fallback ? ' · ' + t('fallbackShort', {
      requested: item.requested, actual: item.lang,
    }) : '');
  }
  function occurrence(term, level) {
    const item = term.occurrence;
    if (!item) return null;
    return el('span', controls, ' · ', t('occurrence', {
      number: number(item.number), total: number(item.total),
    }), ' · ', raw('…' + (item.before + term.text + item.after).trim() + '…', level.lang));
  }
  function evidence(linkInfo) {
    const source = catalog.rows.get(linkInfo.to);
    return el('div', {class: 'evidence'}, el('strong', {}, t(linkInfo.stance)), ' · ',
      raw(linkInfo.locator, source.sourceLocale), el('p', {}, field(linkInfo.why)));
  }
  return {...context, ...locale, el, icon, graphics, controls, languageOf, screen, autonym, raw, type, number,
    button, tool, link, external, textLink, fallback, field, status, domains, title, description, select,
    stepCount, language, heading, jump, sectionTitle, optionLabel, occurrence, evidence,
    domainGlyph: drawDomainGlyph, atlasPlate: drawAtlasPlate, atlasMark: drawAtlasMark};
}
