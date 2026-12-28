'use strict';

// Fixed inspection data is embedded by inspection.py. No storage or network client.
function inspectShelf(slate) {
  const labels = {
    en: {
      name: 'Cultural library', private: 'Private draft · Links only', skip: 'Skip to content',
      language: 'Interface language', close: 'Clear search',
      intro: 'Explore five proposed links to works in libraries and museums.',
      notice: 'Links only. Rights and editorial review are pending. No files are included.',
      search: 'Search titles, creators or concepts', filter: 'Filter by form', any: 'All works',
      source: 'Original language or notation', all: 'All languages',
      drama: 'Drama', stories: 'Stories', print: 'Art', score: 'Scores', singleScore: 'Score',
      en: 'English', pt: 'Portuguese', ja: 'Japanese inscriptions', zxx: 'Instrumental notation',
      found: 'works', one: 'work', empty: 'No matching works',
      try: 'Try a shorter title, a creator or a different filter.', clear: 'Clear filters',
      back: 'Back to library', backWork: 'Back to work', unavailable: 'Record unavailable',
      missing: 'This address does not match the five editions in this inspection.',
      work: 'Work', edition: 'Selected edition', object: 'Selected impression',
      institution: 'Institution', code: 'Identifier',
      original: 'Catalog title', view: 'Open source record', tab: 'External site · opens in a new tab',
      rights: 'Rights and access', limits: 'Distribution blocked', locate: 'Where to check',
      pending: 'Pending', other: 'Unassessed', us: 'United States', br: 'Brazil', elsewhere: 'Elsewhere',
      stamp: 'Metadata observed', record: 'Rights record', policy: 'Policy or guidance',
      indexed: 'Indexed notice only. The live Library of Congress record returned 403 during research. Use the identifier to verify it with the library.',
      captured: 'The record was inspected. Live access still needs checking.',
      credit: 'Proposed credit', alternative: 'Accessible alternative needed',
      link: 'Atlas connection', concept: 'Draft concept', future: 'Proposed exhibit',
      refs: 'Reference details', ids: 'Work and edition IDs', preview: 'Planning only',
      excerpt: 'Draft lesson excerpt', revision: 'Source revision', version: 'Language revision',
      draft: 'Machine-drafted metadata · No release approval', art: 'Illustrative covers created for this shelf.',
      network: 'Source links need a connection. No works or recordings are stored here.',
    },
    'pt-BR': {
      name: 'Biblioteca cultural', private: 'Rascunho privado · Somente links', skip: 'Ir para o conteúdo',
      language: 'Idioma da interface', close: 'Limpar busca',
      intro: 'Explore cinco propostas de links para obras de bibliotecas e museus.',
      notice: 'Somente links. Revisão editorial e análise de direitos pendentes. Nenhum arquivo incluído.',
      search: 'Buscar por título, autoria ou conceito', filter: 'Filtrar por categoria', any: 'Todas',
      source: 'Idioma original ou notação', all: 'Todos os idiomas',
      drama: 'Teatro', stories: 'Contos', print: 'Arte', score: 'Partituras', singleScore: 'Partitura',
      en: 'Inglês', pt: 'Português', ja: 'Inscrições em japonês', zxx: 'Notação instrumental',
      found: 'obras', one: 'obra', empty: 'Nenhuma obra encontrada',
      try: 'Tente um título mais curto, o nome de quem criou a obra ou outro filtro.', clear: 'Limpar filtros',
      back: 'Voltar à biblioteca', backWork: 'Voltar à obra', unavailable: 'Registro indisponível',
      missing: 'Este endereço não corresponde às cinco edições desta consulta.',
      work: 'Obra', edition: 'Edição selecionada', object: 'Exemplar selecionado',
      institution: 'Instituição', code: 'Identificador',
      original: 'Título no catálogo', view: 'Abrir registro na fonte', tab: 'Site externo · abre em outra aba',
      rights: 'Direitos e acesso', limits: 'Distribuição bloqueada', locate: 'Onde conferir',
      pending: 'Pendente', other: 'Sem análise', us: 'Estados Unidos', br: 'Brasil', elsewhere: 'Demais países',
      stamp: 'Consulta aos metadados', record: 'Registro de direitos', policy: 'Política ou orientação',
      indexed: 'Somente aviso indexado. O acesso ao registro da Biblioteca do Congresso dos EUA retornou o erro 403 na pesquisa. Confira o identificador com a biblioteca.',
      captured: 'Registro consultado. Ainda é preciso conferir o acesso atual.',
      credit: 'Crédito proposto', alternative: 'Alternativa acessível necessária',
      link: 'Conexão com o Atlas', concept: 'Conceito em rascunho', future: 'Proposta de exposição',
      refs: 'Dados de referência', ids: 'Códigos da obra e da edição', preview: 'Em planejamento',
      excerpt: 'Trecho de aula em rascunho', revision: 'Revisão do original', version: 'Revisão neste idioma',
      draft: 'Metadados gerados por IA · Publicação sem autorização', art: 'Capas ilustrativas criadas para a biblioteca.',
      network: 'Os links externos exigem conexão. A biblioteca não armazena obras nem gravações.',
    },
  };
  const root = document.getElementById('desk');
  const byId = id => document.getElementById(id);
  const languages = ['en', 'pt-BR'];
  const categories = ['any', 'drama', 'score', 'print', 'stories'];
  const filters = {query: '', type: 'any', language: 'all'};
  const routes = new Map();
  for (const row of slate.works) {
    const path = row.work + '/' + row.edition.id;
    routes.set(path, {view: 'work', row});
    routes.set(path + '/' + row.connection.target, {view: 'concept', row});
  }
  let lang = 'en', ui = labels.en, current, shelfScroll = 0, workScroll = 0;

  function el(tag, attrs, ...content) {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attrs || {})) {
      if (name.startsWith('on')) node.addEventListener(name.slice(2), value);
      else if (value !== undefined) node.setAttribute(name, value);
    }
    node.append(...content.flat().filter(child => child != null));
    return node;
  }

  function icon(id, cls = 'icon') {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('class', cls);
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    const use = document.createElementNS(ns, 'use');
    use.setAttribute('href', '#' + id);
    svg.append(use);
    return svg;
  }

  const motifs = {
    'work:shakespeare-first-folio': 'stage', 'work:beethoven-op10-3': 'pitch',
    'work:hokusai-kanagawa': 'viewpoint', 'work:beethoven-op31-2': 'timbre',
    'work:assis-historias-sem-data': 'story-time',
  };
  const cover = row => el('span', {class: 'cover'}, icon(motifs[row.work], 'design'));
  const tag = text => el('span', {class: 'tag'}, text);
  const displayTitle = row => row.label[lang].split(' — ')[0];
  const nameOf = row => el('span', {lang: row.kind === 'stories' ? 'pt' : lang}, displayTitle(row));
  function era(row) {
    if (row.kind === 'stories') return '1884 · ' + (lang === 'en' ? 'eBook ' : 'ed. ') + row.edition.year;
    return row.edition.year || (lang === 'en' ? 'c. 1830–32' : 'c. 1830–1832');
  }
  const form = row => row.kind === 'score' ? ui.singleScore : ui[row.kind];
  const heading = (...children) => el('h1', {id: 'heading', tabindex: '-1'}, ...children);
  const pathTo = (row, topic = false) => '#' + lang + (row ? '/' + row.work + '/' + row.edition.id +
    (topic ? '/' + row.connection.target : '') : '');
  const outside = (href, text, cls) => el('a', {
    href, target: '_blank', rel: 'noreferrer noopener', class: cls, 'aria-describedby': 'away',
  }, text, icon('out'));
  const back = (row = null) => el('a', {class: 'back', href: pathTo(row)}, icon('back'), row ? ui.backWork : ui.back);
  const pair = (key, value) => el('div', {}, el('dt', {}, key), el('dd', {}, value));
  const normalize = text => text.normalize('NFD').toLowerCase().replace(/\p{M}/gu, '')
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

  function matching() {
    const words = normalize(filters.query).split(' ');
    return slate.works.filter(r => {
      if (filters.type !== 'any' && filters.type !== r.kind) return false;
      if (filters.language !== 'all' && filters.language !== r.edition.language) return false;
      const ed = r.edition;
      const terms = [r.creator, r.work, ed.title, ed.id, ed.identifier, ed.institution, era(r), r.connection.target];
      for (const key of languages) {
        terms.push(r.label[key], r.topics[key].name, labels[key][r.kind], labels[key][ed.language]);
      }
      const haystack = normalize(terms.join(' '));
      return words.every(word => haystack.includes(word));
    });
  }

  function tile(row) {
    return el('li', {}, el('a', {class: 'tile', id: row.work, href: pathTo(row)},
      cover(row),
      el('span', {class: 'caption'},
        el('span', {class: 'kind'}, form(row), ' · ', String(era(row))),
        el('strong', {}, nameOf(row)),
        el('span', {class: 'creator'}, row.creator),
        el('span', {class: 'source-language'}, ui[row.edition.language])),
      icon('go')));
  }

  function refresh() {
    const found = matching();
    byId('total').textContent = found.length + ' ' + (found.length === 1 ? ui.one : ui.found);
    byId('items').replaceChildren(...found.map(tile));
    byId('items').hidden = !found.length;
    byId('empty').hidden = Boolean(found.length);
    byId('dismiss').hidden = !filters.query;
    for (const button of document.querySelectorAll('[data-kind]')) {
      button.setAttribute('aria-pressed', String(button.dataset.kind === filters.type));
    }
  }

  function browse() {
    const search = el('input', {
      type: 'search', id: 'find', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false',
      placeholder: ui.search, 'aria-label': ui.search, maxlength: '180',
      oninput: e => { filters.query = e.target.value; refresh(); },
    });
    search.value = filters.query;
    function reset(all) {
      search.value = filters.query = '';
      if (all) {
        filters.type = 'any';
        byId('source').value = filters.language = 'all';
      }
      refresh();
      search.focus();
    }
    const picker = el('select', {id: 'source', 'aria-label': ui.source,
      onchange: e => { filters.language = e.target.value; refresh(); }},
    ['all', 'en', 'pt', 'ja', 'zxx'].map(key => el('option', {value: key}, ui[key])));
    picker.value = filters.language;
    return [
      el('div', {class: 'intro'}, heading(ui.name), el('p', {}, ui.intro)),
      el('div', {role: 'search', class: 'tools'},
        el('div', {class: 'bar'}, el('div', {class: 'search'}, icon('search'), search,
          el('button', {type: 'button', id: 'dismiss', 'aria-label': ui.close, onclick: () => reset(false)},
            icon('close'))), picker),
        el('div', {class: 'filters'},
          el('div', {role: 'group', class: 'kinds', 'aria-label': ui.filter},
            categories.map(kind => el('button', {type: 'button', 'data-kind': kind,
              onclick: () => { filters.type = kind; refresh(); }}, ui[kind]))),
          el('span', {role: 'status', id: 'total', 'aria-atomic': 'true'}))),
      el('ul', {id: 'items', role: 'list'}),
      el('div', {id: 'empty', hidden: ''}, el('h2', {}, ui.empty), el('p', {}, ui.try),
        el('button', {type: 'button', class: 'action', onclick: () => reset(true)}, ui.clear)),
      el('p', {class: 'footnote'}, ui.art),
    ];
  }

  function rights(row) {
    const {evidence, note} = row;
    const br = lang === 'pt-BR';
    const date = new Intl.DateTimeFormat(lang, {dateStyle: 'medium', timeZone: 'UTC'})
      .format(new Date(slate.observed + 'T00:00:00Z'));
    return el('section', {class: 'rights'},
      el('h2', {}, ui.rights), el('p', {class: 'blocked'}, icon('lock'), ui.limits),
      el('dl', {class: 'territories'}, pair(ui.us, ui.pending), pair(ui.br, ui.pending),
        pair(ui.elsewhere, ui.other)),
      el('p', {}, br ? note.limitsBR : evidence.limits),
      el('p', {class: 'check'}, evidence.access === 'indexed-record' ? ui.indexed : ui.captured),
      el('details', {id: 'reference'}, el('summary', {}, ui.refs),
        el('dl', {}, pair(ui.stamp, date), pair(ui.locate, br ? note.locatorBR : evidence.locator),
          pair(ui.credit, el('span', {lang: 'en'}, row.edition.credit)),
          pair(ui.ids, el('span', {}, el('code', {}, row.work), ' · ', el('code', {}, row.edition.id)))),
        el('div', {class: 'links'}, outside(evidence.record, ui.record), outside(evidence.policy, ui.policy))));
  }

  function detail(row) {
    const {edition, note, topics, connection} = row;
    return [back(), el('div', {class: 'detail'},
      el('div', {class: 'description'},
        el('div', {class: 'book'}, cover(row),
          el('div', {}, tag(ui.work + ' · ' + form(row)), heading(nameOf(row)),
            el('p', {class: 'byline'}, row.creator), el('p', {class: 'meta'}, ui.source, ' · ', ui[edition.language]))),
        el('section', {class: 'edition'},
          el('h2', {}, row.kind === 'print' ? ui.object : ui.edition),
          el('p', {}, lang === 'pt-BR' ? note.issueBR : edition.issue),
          el('dl', {},
            pair(ui.original, el('span', {lang: row.kind === 'stories' ? 'pt' : 'en'}, edition.title)),
            pair(ui.institution, el('span', {lang: 'en'}, edition.institution)),
            pair(ui.code, el('code', {}, edition.identifier))),
          outside(edition.url, ui.view, 'action'),
          el('small', {id: 'away'}, ui.tab), el('small', {}, ui.network))),
      el('div', {class: 'review'},
        el('section', {class: 'related'}, tag(ui.link),
          el('h2', {}, el('a', {href: pathTo(row, true), id: 'topic'}, topics[lang].name, icon('go'))),
          el('p', {}, connection.why[lang])),
        rights(row),
        el('section', {class: 'to-do'}, el('h2', {}, ui.alternative),
          el('p', {}, row.alternativeNeeded[lang]),
          el('h2', {}, ui.future), el('p', {}, note.exhibit[lang], ' · ', ui.preview))))];
  }

  function concept(row) {
    const topic = row.topics[lang];
    return [back(row), el('article', {class: 'passage'}, tag(ui.concept), heading(topic.name),
      el('aside', {class: 'related'}, el('strong', {}, nameOf(row)), el('p', {}, row.connection.why[lang])),
      tag(ui.excerpt), el('h2', {}, topic.title),
      el('p', {class: 'body'}, topic.text.map(s => typeof s === 'string' ? s : el('mark', {}, s.term))),
      el('code', {}, row.connection.target),
      el('small', {}, ui.revision, ' ', String(topic.sourceRevision), ' · ', ui.version, ' ', String(topic.revision)))];
  }

  function readRoute() {
    const [code, ...parts] = location.hash.slice(1).split('/');
    if (!location.hash) return {view: 'browse'};
    if (!languages.includes(code)) return {view: 'missing'};
    if (!current) lang = code;
    if (!parts.length) return {view: 'browse'};
    return routes.get(parts.join('/')) || {view: 'missing'};
  }

  function header() {
    return el('header', {}, el('div', {class: 'wrap top'},
      el('span', {class: 'brand', lang: 'en'}, icon('brand', 'logo'), 'Open Knowledge'),
      el('span', {class: 'private'}, icon('lock'), ui.private),
      el('div', {class: 'switch', role: 'group', 'aria-label': ui.language}, languages.map(code =>
        el('button', {lang: code, type: 'button', id: 'lang-' + code, 'aria-pressed': String(code === lang),
          'aria-label': code === 'en' ? 'English' : 'Português do Brasil',
          onclick: () => {
            if (lang !== code) {
              lang = code;
              render(true);
            }
          }}, code === 'en' ? 'EN' : 'PT-BR')))));
  }

  function focus(node, scroll) {
    window.scrollTo(0, scroll);
    node.focus({preventScroll: true});
    const box = node.getBoundingClientRect();
    if (box.top < 0 || box.bottom > innerHeight) node.scrollIntoView({block: 'nearest'});
  }

  function render(switching = false) {
    const prev = current;
    const oldY = scrollY;
    const open = byId('reference')?.open;
    current = readRoute();
    const {view, row} = current;
    ui = labels[lang];
    if (prev?.view === 'browse') shelfScroll = oldY;
    if (prev?.view === 'work') workScroll = oldY;
    if (view !== 'missing') {
      // Preserve an explicit interface choice through Back without storing the query.
      const path = pathTo(row, view === 'concept');
      if (location.hash !== path) history.replaceState(null, '', path);
    }
    document.documentElement.lang = lang;
    const title = row ? (view === 'concept' ? row.topics[lang].name : displayTitle(row)) : ui.name;
    document.title = title + ' · ' + ui.private + ' · Open Knowledge';
    const content = view === 'work' ? detail(row) : view === 'concept' ? concept(row) :
      view === 'browse' ? browse() : [back(), heading(ui.unavailable), el('p', {}, ui.missing)];
    root.replaceChildren(
      el('button', {class: 'skip', type: 'button', onclick: () => byId('heading').focus()}, ui.skip),
      header(), el('main', {class: 'wrap'}, content),
      el('footer', {class: 'wrap'}, el('p', {}, ui.notice), el('p', {}, ui.draft)));
    if (view === 'browse') refresh();
    if (switching) {
      if (byId('reference')) byId('reference').open = open;
      focus(byId('lang-' + lang), 0);
    } else if (view === 'browse' && prev?.row && byId(prev.row.work)) {
      focus(byId(prev.row.work), shelfScroll);
    } else if (view === 'work' && prev?.view === 'concept' && prev.row === row) {
      focus(byId('topic'), workScroll);
    } else if (prev) {
      focus(byId('heading'), 0);
    }
  }

  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  window.addEventListener('hashchange', () => render());
  render();
}
