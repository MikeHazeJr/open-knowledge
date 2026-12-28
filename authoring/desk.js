'use strict';
// A private file. No fetch, storage, remote links, server or public ingestion path.
const model = JSON.parse(document.getElementById('model').textContent);
const draft = model.draft, catalog = draft.catalog, worksheet = model.sheet;
const tr = (en, br) => document.documentElement.lang === 'pt-BR' ? br : en;
const rows = catalog.records;
const original = row => row.label[row.sourceLocale];
const record = id => rows.find(row => row.id === id);
const right = id => catalog.rights.find(row => row.id === id);
const translations = row => catalog.translations.filter(t => t.target === row.id);
const version = row => row.editorial.revision;
const tagName = tag => catalog.locales[tag]?.name || tag;
const summarized = row => original(row) + ' · ' + row.id;
let preferred = document.documentElement.lang;
const availableLanguage = row => row.sourceLocale === preferred ||
  translations(row).some(t => t.locale === preferred) ? preferred : row.sourceLocale;
let selected = rows[0], language = availableLanguage(selected), filter = '', term = '', changed = false;
const trail = [];

function node(tag, cls, ...children) {
  const element = document.createElement(tag);
  if (cls) element.className = cls;
  element.append(...children.flat().filter(child => child != null));
  return element;
}
const group = (...children) => node('div', 'stack', ...children);
const rowOf = (...children) => node('div', 'row', ...children);
const muted = text => node('p', 'muted', text);
const code = text => node('code', '', text);
const heading = text => node('h2', '', text);
const names = {
  standard: 'padrão', medical: 'clínico', safety: 'segurança', supports: 'dá apoio',
  qualifies: 'faz ressalvas', contradicts: 'contradiz', 'link-only': 'apenas link',
  machine: 'automática', 'machine-assisted': 'com auxílio automático', human: 'humana',
  draft: 'rascunho', 'in-review': 'em revisão', 'changes-requested': 'alterações pedidas',
  approved: 'revisado', authorized: 'autorizado', withdrawn: 'retirado',
  language: 'idioma', rights: 'direitos', item: 'recurso', subject: 'conteúdo',
  moderation: 'moderação', link: 'link', reuse: 'reutilização', remix: 'adaptação',
  redistribute: 'redistribuição', association: 'associação', causes: 'causalidade',
  application: 'aplicação', 'hard-prerequisite': 'base recomendada', 'soft-foundation': 'base opcional'
};
const tag = text => node('span', 'tag', tr(text, names[text] || text));
const warning = text => node('span', 'warning', text);
const holdNames = {
  'An example cannot be approved.': 'Um exemplo não pode ser aprovado.',
  'permission pending': 'permissão pendente',
  'refresh or omit stale text': 'atualize ou retire o texto desatualizado',
  'incomplete or stale component': 'componente incompleto ou desatualizado',
  'incompatible or unverified item rights': 'direitos da obra incompatíveis ou sem verificação',
  'keep private, v1 cannot distribute this use': 'mantenha em sigilo, a versão 1 não permite essa distribuição',
  'adaptation does not preserve the exact supported terms': 'a adaptação não preserva os termos aceitos',
  'missing item-specific adaptation review': 'falta revisar a adaptação desta obra'
};
function showHold(text) {
  const parts = text.split(' · ');
  const reason = parts.pop();
  if (document.documentElement.lang === 'pt-BR' && Object.hasOwn(holdNames, reason)) {
    return warning([...parts, holdNames[reason]].join(' · '));
  }
  return lang(warning(text), 'en');
}
const split = (...children) => node('div', 'split', ...children);
function lang(element, locale) {
  element.lang = locale;
  element.dir = catalog.locales[locale]?.dir || 'auto';
  return element;
}
function button(text, fn, cls = '') {
  const el = node('button', cls, text);
  el.type = 'button';
  el.addEventListener('click', fn);
  return el;
}
function options(items, current, fn) {
  const input = node('select');
  for (const opt of items) {
    const [value, text] = Array.isArray(opt) ? opt : [opt, opt];
    input.add(new Option(text, value, false, value === current));
  }
  if (fn) input.onchange = () => fn(input.value);
  return input;
}
function field(value = '', area = false) {
  const input = node(area ? 'textarea' : 'input');
  if (area) input.rows = 3;
  input.value = value;
  input.autocomplete = 'off';
  input.spellcheck = false;
  return input;
}
const label = (text, input) => node('label', '', text, input);
const fold = (title, ...children) => node('details', '', node('summary', '', title), group(...children));
const raw = (title, data) => {
  const details = fold(title);
  details.ontoggle = () => {
    if (details.open) {
      const pre = node('pre', '', JSON.stringify(data, null, 2));
      pre.tabIndex = 0;
      details.lastChild.replaceChildren(pre);
    }
  };
  return details;
};
function focus(el) {
  el.tabIndex = -1;
  el.focus();
}
function modal(title, body, ok, fn) {
  const dialog = node('dialog');
  const h = heading(title);
  h.id = 'dialog-title';
  dialog.setAttribute('aria-labelledby', h.id);
  const submit = node('button', 'main', ok);
  submit.type = 'submit';
  const error = node('p', 'warning');
  error.setAttribute('role', 'alert');
  error.hidden = true;
  const form = node('form', '', h, body, error, rowOf(submit,
    button(tr('Cancel', 'Cancelar'), () => dialog.close(), 'flat')));
  form.onsubmit = e => {
    e.preventDefault();
    const issue = fn();
    if (issue) {
      error.textContent = issue;
      error.hidden = false;
      focus(error);
    } else dialog.close();
  };
  dialog.append(form);
  dialog.onclose = () => {
    dialog.remove();
    if (document.activeElement === document.body) focus(main.querySelector('h1'));
  };
  document.body.append(dialog);
  dialog.showModal();
}
const status = node('div', 'status');
status.setAttribute('role', 'status');
function mark() {
  if (!changed) status.textContent = tr('Unsaved changes in this tab.', 'Alterações nesta aba ainda não salvas.');
  changed = true;
}
function download(data, name, unsaved = false) {
  const a = node('a');
  a.download = name;
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2) + '\n'], {type: 'application/json'}));
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  changed = unsaved;
  status.textContent = unsaved ?
    tr('File requested. Other checks still have unsaved changes.', 'Arquivo solicitado. Há outras verificações ainda não salvas.') :
    tr('Local file requested. Check it with the authoring CLI.', 'Arquivo local solicitado. Confira no terminal.');
}
window.addEventListener('beforeunload', event => {
  if (changed) {
    event.preventDefault();
    event.returnValue = '';
  }
});
function editText(title, object, key, locale, area = false) {
  const input = lang(field(object[key], area), locale);
  input.readOnly = !!worksheet;
  input.oninput = () => { object[key] = input.value; mark(); };
  return label(title, input);
}
function localized(title, map, target, source, area = false) {
  if (target === source) return editText(title, map, target, target, area);
  const fields = group(lang(muted(map[source]), source));
  if (!map[target] && worksheet) {
    fields.append(warning(title + tr(' · no translation', ' · sem tradução')));
    return fields;
  }
  const input = lang(field(map[target] || '', area), target);
  input.readOnly = !!worksheet;
  input.oninput = () => {
    if (input.value) map[target] = input.value;
    else delete map[target];
    mark();
  };
  fields.append(label(title, input));
  if (!map[target]) fields.append(warning(tr('Missing in saved version', 'Ausente na versão salva')));
  return fields;
}
function vocabulary(r) {
  const words = r.vocabulary?.[language] || [];
  const input = lang(field(words.join('\n'), true), language);
  input.readOnly = !!worksheet;
  input.oninput = () => {
    const entries = input.value.split('\n').filter(line => line.trim());
    r.vocabulary ||= {};
    if (entries.length) r.vocabulary[language] = entries;
    else delete r.vocabulary[language];
    if (!Object.keys(r.vocabulary).length) delete r.vocabulary;
    mark();
  };
  return label(tr('Search vocabulary · one per line', 'Vocabulário de busca · um termo por linha'), input);
}
function passage(level, r) {
  const source = level.body[r.sourceLocale];
  const fields = group();
  const inputs = source.map((run, i) => {
    const plain = typeof run === 'string';
    const locale = plain ? language : run.lang || language;
    const title = !plain && run.anchor ? run.anchor : tr('Passage ', 'Trecho ') + (i + 1);
    const input = lang(field('', plain), locale);
    input.required = true;
    fields.append(lang(node('p', '', plain ? run : run.text), plain ? r.sourceLocale : run.lang || r.sourceLocale),
      label(title + ' · ' + locale, input));
    return input;
  });
  modal(tr('Translate this passage', 'Traduzir este trecho'), fields, tr('Add passage', 'Adicionar trecho'), () => {
    level.body[language] = source.map((run, i) => typeof run === 'string' ?
      inputs[i].value : {...run, text: inputs[i].value});
    mark();
    openRecord(r.id, language, false);
  });
}
function saveEdit() {
  const reason = field(draft.reason, true);
  reason.required = true;
  const body = group(muted(tr('This downloads a private change form. It contains the entire draft.',
    'O arquivo de alterações é privado e contém o rascunho completo.')),
    label(tr('What changed and why?', 'O que mudou e por quê?'), reason),
    code('python3 -m authoring edit STORE edit.json --by AUTHOR'));
  modal(tr('Save draft changes', 'Salvar alterações'), body, tr('Download JSON', 'Baixar JSON'), () => {
    if (!reason.value.trim()) return tr('Add a reason.', 'Informe o motivo.');
    draft.reason = reason.value;
    download(draft, 'edit.json');
  });
}

const main = node('main');
main.id = 'workspace';
main.tabIndex = -1;
const jump = node('a', 'skip', tr('Skip to workspace', 'Ir à área de trabalho'));
jump.href = '#workspace';
const markEl = node('span', 'mark');
markEl.setAttribute('aria-hidden', 'true');
const header = node('header', '', node('div', 'brand', markEl, 'Open Knowledge'),
  rowOf(warning(tr('Private draft', 'Rascunho privado')),
    code('v' + model.version + ' · ' + draft.snapshot.slice(0, 10)),
    worksheet ? tag(tr('Read-only review', 'Revisão sem edição')) :
      button(tr('Save changes', 'Salvar alterações'), saveEdit, 'main')));
const nav = node('nav');
nav.setAttribute('aria-label', tr('Editorial tools', 'Ferramentas editoriais'));
const content = [
  [tr('Records', 'Registros') + ' · ' + rows.length, browse],
  [tr('Review queue', 'Fila de revisão'), queue],
  [tr('References', 'Referências'), library],
  [tr('Catalog text', 'Texto do catálogo'), catalogText],
];
if (worksheet) content.push([tr('My checks', 'Minhas verificações'), checks]);
for (const [title, view] of content) nav.append(button(title, () => show(view), 'flat'));
nav.append(node('span', 'muted trailing', model.decided + ' / ' + model.required +
  tr(' checks recorded', ' verificações registradas')));
const footer = node('footer', '', tr(
  'Offline copy. Changes stay in this tab until you save a file. No uploads, posting or public access.',
  'Cópia local. As alterações ficam nesta aba até você salvar um arquivo. Sem envio, publicação ou acesso público.'));
document.getElementById('app').append(jump, header, nav, status, main, footer);
function show(view, move = true) {
  activeView = view;
  content.forEach(([,name], index) => nav.children[index].setAttribute('aria-pressed', name === view));
  nav.firstChild.textContent = tr('Records', 'Registros') + ' · ' + rows.length;
  main.replaceChildren(view());
  if (move) focus(main.querySelector('h1'));
}
let activeView;
const controls = () => Array.from(main.querySelectorAll('button, select, input, textarea, summary'));
function openRecord(id, locale, remember = true) {
  if (remember && (id !== selected.id || activeView !== browse)) {
    trail.push({id: selected.id, preferred, language, view: activeView, term, filter,
      control: controls().indexOf(document.activeElement), top: window.scrollY,
      list: document.getElementById('results')?.scrollTop});
  }
  selected = record(id);
  if (locale) preferred = locale;
  language = availableLanguage(selected);
  show(browse);
}
function back() {
  const place = trail.pop();
  selected = record(place.id);
  preferred = place.preferred;
  language = place.language;
  term = place.term;
  filter = place.filter;
  show(place.view, false);
  const origin = controls()[place.control];
  if (origin) origin.focus({preventScroll: true});
  else focus(main.querySelector('h1'));
  if (place.list != null) document.getElementById('results').scrollTop = place.list;
  window.scrollTo(0, place.top);
}
function browse() {
  const search = field(term);
  search.type = 'search';
  const kinds = Array.from(new Set(rows.map(r => r.id.split(':')[0]))).sort();
  const types = options([['', tr('All types', 'Todos os tipos')], ...kinds], filter,
    value => { filter = value; update(); });
  const results = node('ul');
  results.id = 'results';
  const total = muted('');
  total.setAttribute('role', 'status');
  function update() {
    const exact = /\p{M}/u.test(term.normalize('NFD'));
    const normalize = text => {
      const value = text.toLocaleLowerCase().normalize('NFD');
      return exact ? value.normalize('NFC') : value.replace(/\p{M}/gu, '');
    };
    const q = normalize(term.trim());
    results.replaceChildren();
    for (const r of rows) {
      if (filter && !r.id.startsWith(filter + ':')) continue;
      const words = [r.id, ...Object.values(r.label), ...(r.aliases || []),
        ...Object.values(r.vocabulary || {}).flat(), ...Object.values(r.summary)];
      if (q && !words.some(w => normalize(w).includes(q))) continue;
      const titleLocale = r.label[preferred] ? preferred : r.sourceLocale;
      const item = button(lang(node('bdi', '', r.label[titleLocale]), titleLocale), () => openRecord(r.id));
      item.append(code(r.id));
      if (selected === r) item.setAttribute('aria-current', 'true');
      results.append(node('li', '', item));
    }
    total.textContent = results.childElementCount + tr(' results', ' resultados');
  }
  search.oninput = () => { term = search.value; update(); };
  update();
  const aside = node('aside', 'stack', rowOf(heading(tr('Find a record', 'Buscar registro')),
    worksheet ? null : button(tr('New record', 'Novo registro'), () => createRecord())),
    label(tr('Search titles and terms', 'Buscar títulos e termos'), search),
    label(tr('Record type', 'Tipo de registro'), types), total, results);
  const article = node('article', 'paper');
  article.id = 'detail';
  const r = selected;
  if (trail.length) article.append(rowOf(button(tr('← Return', '← Voltar'), back, 'flat')));
  const owner = translations(r).find(t => t.locale === language) || r;
  const stale = owner !== r && owner.sourceRevision !== version(r);
  const locales = options([r.sourceLocale, ...translations(r).map(t => t.locale)].map(l => [l, tagName(l)]),
    language, value => openRecord(r.id, value, false));
  article.append(rowOf(code(r.id), tag('r' + version(owner)), tag(owner.editorial.risk),
    stale ? warning(tr('Stale translation', 'Tradução desatualizada')) : null),
    lang(node('h1', '', r.label[language] || original(r)), r.label[language] ? language : r.sourceLocale),
    split(label(tr('Displayed text', 'Texto exibido'), locales),
      group(muted(tr('Original', 'Original') + ' · ' + tagName(r.sourceLocale) + ' · r' + version(r)),
      rowOf(muted(owner.editorial.author), tag(owner.method || 'original')))));
  if (language !== preferred) {
    const notice = warning(tr('No draft in ' + preferred + '. Showing the original in ' + language + '.',
      'Sem rascunho em ' + preferred + '. Exibindo o original em ' + language + '.'));
    notice.id = 'draft-language-warning';
    article.querySelector('h1').setAttribute('aria-describedby', notice.id);
    article.append(notice);
  }
  if (owner !== r) {
    article.append(fold(tr('Compare with original', 'Comparar com o original'),
      lang(node('p', '', original(r)), r.sourceLocale), lang(node('p', '', r.summary[r.sourceLocale]), r.sourceLocale),
      raw(tr('Full record', 'Registro completo'), r)));
    if (stale && !worksheet) article.append(button(tr('Update translation basis', 'Atualizar base da tradução'), () => {
      const info = muted(tr('First compare every translated field. This will queue fresh review.',
        'Compare cada campo traduzido. Uma nova revisão será necessária.'));
      modal(tr('Use original revision ', 'Usar revisão do original ') + version(r) + '?',
        info, tr('I compared the texts', 'Comparei os textos'), () => {
          owner.sourceRevision = version(r); mark(); openRecord(r.id, language, false);
        });
    }));
  }
  const maps = [['label', tr('Title', 'Título')], ['summary', tr('Summary', 'Resumo')],
                ['scope', tr('Scope', 'Escopo')], ['criterion', tr('Criterion', 'Critério')]];
  for (const [key, title] of maps) {
    if (r[key]) article.append(localized(title, r[key], language, r.sourceLocale, key !== 'label'));
  }
  if (!worksheet || r.vocabulary) article.append(vocabulary(r));
  for (const [i, hint] of (r.hints || []).entries()) {
    article.append(localized(tr('Hint ', 'Dica ') + (i + 1), hint, language, r.sourceLocale, true));
  }
  if (r.representation?.kind === 'table') {
    const table = r.representation;
    const fields = group(localized(tr('Caption', 'Legenda'), table.caption, language, r.sourceLocale));
    table.columns.forEach((column, i) => fields.append(localized(
      tr('Column ', 'Coluna ') + (i + 1), column, language, r.sourceLocale)));
    fields.append(raw(tr('Shared values', 'Valores compartilhados'), table.rows));
    article.append(fold(tr('Table text', 'Texto da tabela'), fields));
  }
  if (!worksheet && Object.keys(catalog.locales).length > translations(r).length + 1) {
    article.append(rowOf(button(tr('Add translation', 'Adicionar tradução'), () => addTranslation(r))));
  }
  if (r.url) {
    article.append(editText('URL', r, 'url', r.sourceLocale),
      split(editText(tr('Publisher', 'Editora'), r, 'publisher', r.sourceLocale),
        editText(tr('Date checked', 'Data de consulta'), r, 'checked', r.sourceLocale)),
      raw(tr('Citation rights', 'Direitos de citação'), right(r.locatorRights)));
  }
  for (const level of r.levels || []) {
    const part = node('section', 'rule', code(r.id + '/' + level.id));
    part.append(localized(tr('Level title', 'Título do nível'), level.label, language, r.sourceLocale));
    const runs = level.body[language];
    if (!runs) {
      part.append(muted(tr('No body in this language.', 'Sem texto neste idioma.')));
      if (!worksheet) part.append(rowOf(button(tr('Translate passage', 'Traduzir trecho'), () => passage(level, r))));
    }
    (runs || []).forEach((run, i) => {
      const title = tr('Passage ', 'Trecho ') + (i + 1);
      if (typeof run === 'string') part.append(editText(title, runs, i, language, true));
      else if (run.target) part.append(editText(title + ' · ' + run.anchor, run, 'text', language),
        rowOf(button(run.target + '/' + run.level, () => openRecord(run.target), 'flat')));
      else part.append(editText(title + ' · ' + run.lang, run, 'text', run.lang));
    });
    article.append(part);
  }
  article.append(evidence(r), raw(tr('Authorship and rights', 'Autoria e direitos'),
    {editorial: owner.editorial, rights: right(owner.editorial.rights)}),
    raw(tr('Full v1 record', 'Registro v1 completo'), r));
  return node('div', 'workspace', aside, article);
}

function evidence(r) {
  const section = node('section', 'rule', heading(tr('Evidence & links', 'Evidências e relações')));
  const claimIds = r.claims || (r.id.startsWith('claim:') ? [r.id] :
    catalog.links.filter(e => e.type === 'evidence' && e.to === r.id).map(e => e.from));
  for (const id of claimIds) {
    const claim = record(id);
    const panel = group(rowOf(tag(claim.kind), code(id)));
    for (const field of ['summary', 'scope']) {
      const locale = claim[field][preferred] ? preferred : claim.sourceLocale;
      if (locale !== preferred) panel.append(muted(tr('Original in ', 'Original em ') + locale));
      panel.append(lang(node('p', field === 'scope' ? 'muted' : '', claim[field][locale]), locale));
    }
    const translation = translations(claim).find(t => t.locale === preferred);
    if (translation && translation.sourceRevision !== version(claim)) {
      panel.append(warning(tr('Stale translation', 'Tradução desatualizada')));
    }
    if (claim !== r) panel.append(rowOf(button(tr('Inspect claim', 'Ver afirmação'), () => openRecord(id))));
    for (const edge of catalog.links.filter(e => e.type === 'evidence' && e.from === id)) {
      const src = record(edge.to);
      const langKey = edge.why[preferred] ? preferred : catalog.sourceLocale;
      const cite = node('section', 'rule', rowOf(tag(edge.stance), code('r' + version(src) + ' · ' + src.checked)),
        lang(node('h3', '', original(src)), src.sourceLocale), muted(src.publisher), code(src.url),
        editText(tr('Exact locator', 'Localização exata'), edge, 'locator', catalog.sourceLocale),
        editText(tr('Why it matters', 'Por que é relevante') + ' · ' + langKey, edge.why, langKey, langKey, true));
      if (src !== r) cite.append(rowOf(button(tr('Inspect source', 'Ver fonte'), () => openRecord(src.id))));
      panel.append(cite);
    }
    section.append(node('article', 'paper', panel));
  }
  const neighbors = catalog.links.filter(e => e.type !== 'evidence' && [e.from, e.to].includes(r.id));
  for (const edge of neighbors) {
    const next = edge.from === r.id ? edge.to : edge.from;
    const locale = edge.why[preferred] ? preferred : catalog.sourceLocale;
    section.append(rowOf(tag(edge.type), button(next, () => openRecord(next), 'flat')),
      editText(tr('Reason', 'Justificativa') + ' · ' + locale, edge.why, locale, locale, true));
  }
  if (!worksheet && r.claims) {
    const targets = rows.filter(other => other.claims && other !== r &&
      !neighbors.some(e => e.type === 'association' && [e.from, e.to].includes(other.id)));
    if (targets.length) section.append(rowOf(button(tr('Add association', 'Adicionar associação'), () => {
      const to = options(targets.map(row => [row.id, summarized(row)]));
      const why = lang(field('', true), catalog.sourceLocale);
      why.required = true;
      modal(tr('Connect two records', 'Relacionar dois registros'),
        group(label(tr('Related record', 'Registro relacionado'), to),
          label(tr('Explain this link', 'Explique a relação') + ' · ' + catalog.sourceLocale, why)),
        tr('Add link', 'Adicionar relação'), () => {
          catalog.links.push({type: 'association', from: r.id, to: to.value, why: {[catalog.sourceLocale]: why.value}});
          mark();
          openRecord(r.id, language, false);
        });
    })));
  }
  return section;
}

const authorship = (locale, author, rights, risk) => ({
  sourceLocale: locale, editorial: {author, rights, risk, revision: 1, state: 'draft'}
});
const authoredOptions = () => catalog.rights.filter(v => v.use !== 'reference').map(v => v.id);
const localeOptions = () => Object.keys(catalog.locales).map(k => [k, tagName(k)]);
const pick = prefix => options(rows.filter(x => x.id.startsWith(prefix + ':')).map(r => [r.id, summarized(r)]));

function createRecord(item = null) {
  const kind = options(item ? ['source'] : ['concept', 'source', 'claim', 'skill', 'learning-object']);
  const slug = field();
  slug.pattern = '[a-z][a-z0-9]*(\\x2d[a-z0-9]+)*';
  const locale = options(localeOptions(), item?.locale || catalog.sourceLocale);
  const title = field(item?.title), summary = field('', true), author = field();
  const rights = options(authoredOptions());
  const risk = options(['standard', 'safety', 'medical']);
  const publisher = field(item?.publisher), url = field(item?.url), date = field();
  date.type = 'date';
  if (item) title.readOnly = publisher.readOnly = url.readOnly = true;
  const locatorRights = options(catalog.rights.filter(v => v.use === 'reference').map(v => v.id));
  const scope = field(), locator = field(), why = field(), source = pick('source');
  const claimKind = options(['observation', 'definition', 'inference', 'hypothesis', 'causal']);
  const domain = options(catalog.taxonomy.domains.map(t => t.id));
  const lens = options(catalog.taxonomy.lenses.map(t => t.id));
  const claim = pick('claim'), objective = pick('skill'), criterion = field();
  const key = field(), level = field(), text = field('', true);
  key.pattern = slug.pattern;
  const extra = group();
  const body = group(split(label(tr('Type', 'Tipo'), kind),
    label(tr('Permanent slug', 'Identificador permanente'), slug)),
    split(label(tr('Original language', 'Idioma original'), locale), label(tr('Risk', 'Risco'), risk)),
    label(tr('Title', 'Título'), title), label(tr('Summary', 'Resumo'), summary),
    split(label(tr('Public author alias', 'Pseudônimo público'), author),
      label(tr('Authored rights', 'Direitos de autoria'), rights)), extra);
  function details() {
    if (kind.value === 'source') {
      extra.replaceChildren(label(tr('Publisher', 'Editora'), publisher), label('URL', url),
        split(label(tr('Date checked', 'Data de consulta'), date),
          label(tr('Citation rights', 'Direitos de citação'), locatorRights)));
    } else if (kind.value === 'claim') {
      extra.replaceChildren(label(tr('Claim type', 'Tipo de afirmação'), claimKind),
        label(tr('Scope', 'Escopo'), scope), label(tr('Supporting source', 'Fonte de apoio'), source),
        label(tr('Exact locator', 'Localização exata'), locator),
        label(tr('Why it supports the claim', 'Como apoia a afirmação') + ' · ' + catalog.sourceLocale, why));
    } else {
      extra.replaceChildren(split(label(tr('Domain', 'Área'), domain), label(tr('Lens', 'Perspectiva'), lens)),
        label(tr('Claim', 'Afirmação'), claim), split(label(tr('Level ID', 'ID do nível'), key),
          label(tr('Level title', 'Título do nível'), level)), label(tr('Passage', 'Trecho'), text));
      if (kind.value === 'skill') extra.append(label(tr('Criterion', 'Critério'), criterion));
      if (kind.value === 'learning-object') extra.append(label(tr('Skill objective', 'Habilidade trabalhada'), objective));
    }
    body.querySelectorAll('input,select,textarea').forEach(el => { el.required = true; });
  }
  kind.onchange = details;
  details();
  modal(tr('New record', 'Novo registro'), body, tr('Add to draft', 'Adicionar ao rascunho'), () => {
    const id = kind.value + ':' + slug.value;
    const l = locale.value;
    if (record(id)) return tr('That ID already exists.', 'Esse ID já existe.');
    const row = {id, label: {[l]: title.value}, summary: {[l]: summary.value},
      ...authorship(l, author.value, rights.value, risk.value)};
    if (kind.value === 'source') {
      if (rows.some(r => r.url === url.value)) return tr('This URL already has a source.', 'A URL já tem uma fonte.');
      if (!url.value.startsWith('https://')) return tr('Use an HTTPS URL.', 'Use uma URL HTTPS.');
      Object.assign(row, {publisher: publisher.value, url: url.value, checked: date.value,
        locatorRights: locatorRights.value});
      if (item) draft.references.push({source: id, revision: 1, use: 'link-only', resource: item});
    } else if (kind.value === 'claim') {
      Object.assign(row, {kind: claimKind.value, scope: {[l]: scope.value}});
      catalog.links.push({from: id, type: 'evidence', to: source.value, stance: 'supports',
        why: {[catalog.sourceLocale]: why.value}, locator: locator.value});
    } else {
      Object.assign(row, {domains: [domain.value], lenses: [lens.value], claims: [claim.value],
        levels: [{id: key.value, label: {[l]: level.value}, body: {[l]: [text.value]}}]});
      if (kind.value === 'skill') row.criterion = {[l]: criterion.value};
      if (kind.value === 'learning-object') Object.assign(row, {objective: objective.value, representation: {kind: 'text'}});
    }
    rows.push(row);
    term = filter = '';
    mark();
    openRecord(id, row.sourceLocale);
  });
}

function addTranslation(r) {
  const isCatalog = r === catalog;
  const target = isCatalog ? 'catalog' : r.id;
  const available = localeOptions().filter(([code]) => code !== r.sourceLocale &&
    !catalog.translations.some(t => t.target === target && t.locale === code));
  const locale = options(available), title = field(), summary = field('', true), author = field();
  const method = options([['', tr('Choose', 'Escolha')], 'human', 'machine-assisted', 'machine']);
  const rights = options(authoredOptions());
  const body = group(muted(tr('Start a partial translation. Untranslated fields retain the original.',
    'Inicie uma tradução parcial. Os demais campos mantêm o original.')),
    split(label(tr('Language', 'Idioma'), locale), label(tr('Method', 'Método'), method)),
    isCatalog ? lang(muted(catalog.taxonomy.domains[0].label[catalog.sourceLocale]), catalog.sourceLocale) : null,
    label(isCatalog ? tr('First domain name', 'Nome da primeira área') : tr('Translated title', 'Título traduzido'), title),
    isCatalog ? null : label(tr('Translated summary', 'Resumo traduzido'), summary),
    label(tr('Public translator alias', 'Pseudônimo de quem traduziu'), author),
    label(tr('Translation rights', 'Direitos da tradução'), rights));
  body.querySelectorAll('input,select,textarea').forEach(el => { el.required = true; });
  modal(tr('New translation', 'Nova tradução'), body, tr('Add to draft', 'Adicionar ao rascunho'), () => {
    const l = locale.value;
    if (isCatalog) {
      catalog.taxonomy.domains[0].label[l] = title.value;
    } else {
      r.label[l] = title.value;
      r.summary[l] = summary.value;
    }
    catalog.translations.push({target, locale: l, method: method.value, sourceRevision: version(r),
      ...authorship(r.sourceLocale, author.value, rights.value, r.editorial.risk)});
    mark();
    if (isCatalog) openCatalog(l);
    else openRecord(r.id, l, false);
  });
}

let catalogLanguage = catalog.sourceLocale;
function openCatalog(locale) {
  catalogLanguage = locale;
  show(catalogText);
}
function catalogText() {
  const original = catalog.sourceLocale, locale = catalogLanguage;
  const entries = catalog.translations.filter(t => t.target === 'catalog');
  const current = entries.find(t => t.locale === locale);
  const choices = [original, ...entries.map(t => t.locale)].map(t => [t, tagName(t)]);
  const title = tr('Catalog text', 'Texto do catálogo');
  const view = group(node('h1', '', title),
    muted(tr('Domain names, relation labels and link explanations belong to the catalog revision.',
      'Os nomes das áreas, os tipos de relação e as justificativas fazem parte da revisão do catálogo.')),
    split(label(tr('Catalog language', 'Idioma do catálogo'), options(choices, locale, openCatalog)),
      rowOf(tag(tr('Original', 'Original') + ' · ' + original + ' r' + version(catalog)),
        current ? tag(current.method) : null)));
  if (!worksheet && choices.length < Object.keys(catalog.locales).length) {
    view.append(rowOf(button(tr('Add catalog translation', 'Adicionar tradução do catálogo'), () => addTranslation(catalog))));
  }
  if (current && current.sourceRevision !== version(catalog)) {
    view.append(warning(tr('Stale catalog translation', 'Tradução do catálogo desatualizada') + ' · r' + current.sourceRevision));
    if (!worksheet) view.append(rowOf(button(tr('Update catalog basis', 'Atualizar base do catálogo'), () => {
      modal(title, muted(tr('Compare all translations with the saved catalog first.',
        'Compare todas as traduções com o catálogo salvo antes de prosseguir.')),
        tr('I compared the texts', 'Comparei os textos'), () => {
          current.sourceRevision = version(catalog);
          mark();
          openCatalog(locale);
        });
    })));
  }
  for (const [key, title] of [['domains', tr('Domains', 'Áreas')], ['lenses', tr('Lenses', 'Perspectivas')]]) {
    const parts = catalog.taxonomy[key].map(item => group(code(item.id),
      localized(tr('Name', 'Nome') + ' · ' + item.id, item.label, locale, original),
      localized(tr('Scope', 'Escopo') + ' · ' + item.id, item.scope, locale, original, true)));
    view.append(node('section', 'paper', fold(title, ...parts)));
  }
  const labels = Object.entries(catalog.taxonomy.relations)
    .map(([name, map]) => localized(name, map, locale, original));
  view.append(node('section', 'paper', fold(tr('Relation names', 'Nomes das relações'), ...labels)));
  const links = catalog.links.map(link => group(rowOf(code(link.from), tag(link.type), code(link.to)),
    localized(tr('Reason', 'Justificativa') + ' · ' + link.from + ' → ' + link.to, link.why, locale, original, true)));
  view.append(node('section', 'paper', fold(tr('Link explanations', 'Justificativas das relações'), ...links)));
  return view;
}

function queue() {
  const result = group(node('h1', '', tr('Review queue', 'Fila de revisão')),
    muted(tr('Checks refer to the last saved version. Apply changes with the CLI to update this list.',
      'As verificações se referem à versão salva. Aplique as alterações no terminal para atualizar a lista.')),
    rowOf(code(draft.snapshot), tag(model.state)));
  if (model.holds.length) result.append(node('section', 'paper', heading(tr('Holds', 'Pendências')),
    model.holds.map(showHold)));
  if (model.sourcesAwaitingEvidence.length) {
    result.append(node('section', 'paper', heading(tr('Missing citation evidence', 'Evidências de citação pendentes')),
      muted(tr('Before final review, record each exact edition and its terms under References, even for links.',
        'Antes da revisão final, registre cada edição e suas condições em Referências, mesmo que seja apenas um link.')),
      rowOf(...model.sourcesAwaitingEvidence.map(code))));
  }
  if (draft.components.length) {
    result.append(node('section', 'paper', heading(tr('Connected activities and media', 'Atividades e mídias vinculadas')),
      warning(tr('Private review only. Distribution needs a separate contract.',
        'Apenas para revisão privada. A distribuição exige um contrato próprio.')),
      raw(tr('Component inventory', 'Inventário de componentes'), draft.components)));
  }
  if (model.atlasHolds.length) {
    const panel = node('section', 'paper', heading(tr('Atlas build checks', 'Verificações do Atlas')),
      muted(tr('Private review can continue. Resolve these issues before distribution.',
        'A revisão privada pode continuar. Resolva estas questões antes da distribuição.')));
    for (const issue of model.atlasHolds) {
      panel.append(rowOf(code(issue.target), tag(issue.locale), warning(issue.issue === 'initial-language' ?
        tr('Atlas expects an English default', 'O Atlas exige inglês como idioma inicial') :
        tr('Review embedded language with the reader team', 'Confira o trecho em outro idioma com a equipe do leitor'))));
    }
    result.append(panel);
  }
  const coverage = node('section', 'paper', heading(tr('Native editions', 'Edições completas')),
    muted(tr('Fallbacks help in preview. Publication needs every field and two independent reviews per language.',
      'A prévia pode mostrar o original. Para publicar, cada idioma precisa de todos os campos e duas revisões independentes.')));
  for (const locale of model.coverage.supported) {
    const items = model.coverage.items.filter(i => i.locale === locale);
    const missing = items.filter(i => i.missing.length);
    const stale = items.filter(i => i.stale);
    const reviewed = items.filter(i => i.status === 'reviewed');
    coverage.append(rowOf(tag(tagName(locale)), muted(reviewed.length + ' / ' + items.length +
      tr(' reviewed', ' com revisão')), warning(missing.length + tr(' incomplete', ' incompletos')),
      warning(stale.length + tr(' stale', ' desatualizados'))));
    if (missing.length || stale.length) {
      const issues = items.filter(i => i.missing.length || i.stale);
      coverage.append(fold(tr('Missing fields and stale text', 'Campos ausentes e texto desatualizado') + ' · ' + locale,
        ...issues.map(i => group(i.target === 'catalog' ? rowOf(button(i.target,
          () => openCatalog(i.method ? locale : catalog.sourceLocale))) :
          rowOf(button(i.target, () => openRecord(i.target, locale))),
          i.stale ? warning(tr('Compare with r', 'Comparar com r') + i.originalRevision) : null,
          ...i.missing.map(path => code(path))))));
    }
    const mixed = items.filter(i => i.embeddedText.length);
    if (mixed.length) coverage.append(fold(tr('Check embedded languages', 'Conferir idiomas inseridos') + ' · ' + locale,
      ...mixed.map(i => group(rowOf(button(i.target, () => openRecord(i.target, locale))),
        ...i.embeddedText.map(run => code(run.level + ' · ' + (run.index + 1) + ' · ' + run.lang))))));
  }
  result.append(coverage);
  const duplicates = node('section', 'paper', heading(tr('Possible duplicates', 'Possíveis duplicatas')),
    muted(tr('Compare meanings, editions and domains before deciding.',
      'Compare significados, edições e áreas antes de decidir.')));
  for (const item of model.duplicates) duplicates.append(rowOf(tag(item.locale || 'URL'),
    ...item.records.map(id => button(id, () => openRecord(id)))));
  result.append(duplicates);
  const pending = node('section', 'paper', heading(tr('Translations', 'Traduções')));
  for (const t of catalog.translations) {
    const source = t.target === 'catalog' ? catalog : record(t.target);
    const stale = t.sourceRevision !== version(source);
    const title = t.target + '@' + t.locale;
    pending.append(rowOf(t.target === 'catalog' ? button(title, () => openCatalog(t.locale), 'flat') :
      button(title, () => openRecord(t.target, t.locale), 'flat'),
      tag(t.method), code('r' + version(t) + ' · ' + t.sourceLocale + ' r' + t.sourceRevision),
      stale ? warning(tr('Compare with r', 'Comparar com r') + version(source)) : null));
  }
  result.append(pending, raw(tr('Impact of previous edit', 'Impacto da alteração anterior'), model.impact),
    raw(tr('Complete v1 draft', 'Rascunho v1 completo'), catalog));
  return result;
}

function itemEvidence(r, existing) {
  // Changing the v1 source requires checking the corresponding evidence again.
  const item = existing?.resource;
  const kind = options(['page', 'book', 'chapter', 'article', 'image', 'audio', 'video', 'model', 'dataset'], item?.kind);
  const edition = field(item?.edition), identifier = field(item?.identifier), locale = field(item?.locale);
  const credit = field(item?.credit, true);
  const license = options(['unknown', 'restricted', ...Object.keys(model.terms)], item?.rights.license);
  const evidence = field(item?.rights.evidence || r.url);
  const locator = field(item?.rights.locator);
  const checked = field(item?.rights.checked);
  checked.type = 'date';
  const exceptions = field(item?.rights.exceptions, true);
  const projected = field(String(version(r)));
  projected.type = 'number';
  projected.min = '1';
  const info = group(rowOf(code(r.id), tag('link-only')), lang(node('h3', '', original(r)), r.sourceLocale),
    code(r.url), muted(tr('For a correction to this saved source, bind evidence to the next original revision.',
      'Ao corrigir esta fonte salva, vincule a comprovação à próxima revisão do original.')),
    split(label(tr('Source revision', 'Revisão da fonte'), projected), label(tr('Kind', 'Tipo'), kind)),
    split(label(tr('Exact edition or file version', 'Edição exata ou versão do arquivo'), edition),
      label(tr('Identifier', 'Identificador'), identifier)),
    label(tr('Language of the work · tag', 'Idioma da obra · código'), locale),
    label(tr('Credit and notices', 'Créditos e avisos'), credit),
    split(label(tr('Stated item license', 'Licença indicada na obra'), license),
      label(tr('Rights check date', 'Data de verificação dos direitos'), checked)),
    label(tr('Item evidence URL', 'URL da comprovação específica'), evidence),
    label(tr('Location of rights notice', 'Localização do aviso de direitos'), locator),
    label(tr('Exceptions and limitations', 'Exceções e limites'), exceptions),
    muted(tr('Record only evidence that you inspected. This does not grant permission to copy.',
      'Registre apenas o que você verificou. Isso não concede autorização para copiar.')));
  info.querySelectorAll('input, select, textarea').forEach(input => { input.required = true; });
  modal(tr('Citation evidence', 'Comprovação da citação'), info, tr('Keep link only', 'Manter apenas o link'), () => {
    const conditions = {license: license.value, checked: checked.value, evidence: evidence.value,
      locator: locator.value, exceptions: exceptions.value};
    if (model.terms[license.value]) conditions.terms = model.terms[license.value];
    const metadata = item?.metadata.license === 'CC0-1.0' ? item.metadata :
      {source: r.url, license: 'citation-only', evidence: r.url};
    const binding = {source: r.id, revision: Number(projected.value), use: 'link-only',
      resource: {kind: kind.value, title: original(r), publisher: r.publisher, edition: edition.value,
        identifier: identifier.value, locale: locale.value, credit: credit.value, url: r.url,
        metadata, rights: conditions}};
    if (existing) draft.references[draft.references.indexOf(existing)] = binding;
    else draft.references.push(binding);
    mark();
    show(library);
  });
}

function library() {
  const result = group(node('h1', '', tr('References', 'Referências')),
    muted(tr('Link-only unless a separate use is recorded. Opening a source requires a connection. Check each work and component.',
      'Apenas links, salvo uso registrado à parte. Consultar uma fonte exige conexão. Confira cada obra e componente.')));
  const list = node('div', 'grid');
  for (const r of rows.filter(r => r.id.startsWith('source:'))) {
    const binding = draft.references.find(b => b.source === r.id);
    const item = binding?.resource;
    const panel = node('article', 'paper', rowOf(code(r.id), tag(binding?.use || 'link-only')),
      lang(heading(original(r)), r.sourceLocale),
      muted(r.publisher + ' · ' + (item ? tr('Work in ', 'Obra em ') + tagName(item.locale) :
        tr('Citation in ', 'Citação em ') + tagName(r.sourceLocale))),
      item ? tag(item.edition) : null, code(r.url));
    for (const e of catalog.links.filter(e => e.type === 'evidence' && e.to === r.id)) {
      const l = e.why[document.documentElement.lang] ? document.documentElement.lang : catalog.sourceLocale;
      panel.append(rowOf(tag(e.stance), code(e.from)), lang(node('p', '', e.why[l]), l), muted(e.locator));
    }
    if (binding) panel.append(raw(tr('Intended use and evidence', 'Uso proposto e evidências'), binding));
    if (!worksheet && (!binding || binding.use === 'link-only')) {
      panel.append(rowOf(button(tr('Citation evidence', 'Comprovação da citação'), () => itemEvidence(r, binding))));
    }
    panel.append(rowOf(button(tr('Inspect source', 'Ver fonte'), () => openRecord(r.id))));
    list.append(panel);
  }
  result.append(list, raw(tr('Rights ledger', 'Registro de direitos'), catalog.rights));
  if (!model.leads.length) return result;
  const examples = node('div', 'grid');
  result.append(heading(tr('Intake exercises', 'Exemplos para triagem')),
    muted(tr('These examples have no project ID or approval. Verify the exact resource before making a citation.',
      'Exemplos sem ID do projeto ou aprovação. Verifique a obra exata antes de fazer uma citação.')), examples);
  for (const {resource: item, licenseConditions, v1Policy} of model.leads) {
    const panel = node('article', 'paper', rowOf(tag(item.kind), tag(item.locale), warning(item.rights.license)),
      lang(heading(item.title), item.locale), muted(item.edition), code(item.url),
      lang(node('p', '', item.rights.exceptions), 'en'),
      lang(node('p', '', item.credit), item.locale),
      fold(tr('License and local policy', 'Licença e política local'),
        muted(tr('Check the component and all notices before use. No approval has been given.',
          'Confira o componente e todos os avisos antes do uso. Nenhuma aprovação foi concedida.')),
        ...Object.keys(licenseConditions).map(key => group(rowOf(tag(key)),
          lang(node('p', '', licenseConditions[key]), 'en'),
          lang(muted('v1 · ' + v1Policy[key]), 'en')))),
      raw(tr('Item and metadata rights', 'Direitos da obra e dos metadados'), item));
    const existing = rows.find(r => r.url === item.url);
    if (existing) panel.append(rowOf(button(existing.id, () => openRecord(existing.id))));
    else if (!worksheet) panel.append(rowOf(button(tr('Draft a citation', 'Criar uma citação'), () => createRecord(item))));
    examples.append(panel);
  }
  return result;
}

const criteria = {
  wording: ['Wording and readability', 'Redação e legibilidade'],
  terminology: ['Terminology and context', 'Terminologia e contexto'],
  unitsAndExamples: ['Units and examples', 'Unidades e exemplos'],
  anchorsAndAlternatives: ['Links and accessible alternatives', 'Links e alternativas acessíveis'],
  nativeUseInContext: ['Natural wording for this language and region', 'Redação natural para o idioma e a região'],
  equivalentContentAndMedia: ['Equivalent explanations, exercises and media alternatives',
    'Equivalência das explicações, atividades e alternativas de mídia'],
  nativeEditionsAndExternalAlternatives: ['All linked activities, controls and alternatives in English and Brazilian Portuguese',
    'Atividades vinculadas, controles e alternativas em inglês e português brasileiro'],
  brazilianUsage: ['Brazilian Portuguese in context', 'Uso do português brasileiro no contexto'],
  comparedMachineTextWithOriginal: ['Compared all machine text against the original', 'Conferi todo o texto automático com o original'],
  scopeAndAccuracy: ['Accuracy and limits', 'Precisão e limites'],
  evidenceAndConflicts: ['Evidence, qualifications and conflicts', 'Evidências, ressalvas e divergências'],
  riskAndAlternatives: ['Risks and safe alternatives', 'Riscos e alternativas seguras'],
  specialistScopeAndSafety: ['Within my specialty and safe in context', 'Dentro da minha especialidade e seguro no contexto'],
  selectionAndLinks: ['Complete selection and links', 'Seleção completa e relações'],
  duplicateFindings: ['Duplicate candidates resolved', 'Possíveis duplicatas resolvidas'],
  reviewRecord: ['Independent review record checked', 'Registro de revisão independente conferido'],
  embeddedNamesAndExpressions: ['Checked each embedded name or expression and the surrounding native explanation',
    'Conferi cada nome ou expressão em outro idioma e a explicação no idioma escolhido'],
  controlsFeedbackAndAlternatives: ['Every control, response, retry and alternative checked in context',
    'Conferi cada controle, resposta, nova tentativa e alternativa no contexto'],
  modelAndActivityOutcomes: ['Verified each linked version, outcome, source, boundary and reset',
    'Conferi cada versão vinculada, resultado, fonte, limite e reinício'],
  completeComponentRights: ['Grant covers every linked file, language, credit and notice',
    'A permissão cobre cada arquivo vinculado, idioma, crédito e aviso'],
  publicFields: ['Public fields safe for disclosure', 'Campos públicos adequados para divulgação'],
  reachable: ['Opened the source', 'Consultei a fonte'],
  exactEdition: ['Exact edition confirmed', 'Edição exata confirmada'],
  locators: ['Checked each passage', 'Conferi cada trecho'],
  correctionsChecked: ['Checked corrections and retractions', 'Verifiquei correções e retratações'],
  authority: ['Authority to grant rights', 'Autoridade para conceder direitos'],
  scopeAndTerms: ['Terms and scope', 'Condições e escopo'],
  attributionAndNotices: ['Attribution and required notices', 'Créditos e avisos obrigatórios'],
  compatibility: ['License compatibility', 'Compatibilidade de licenças'],
  exactResource: ['Edition or asset identity', 'Identificação da edição ou do recurso'],
  evidenceAndExceptions: ['Rights evidence and exceptions', 'Comprovação de direitos e exceções'],
  intendedUse: ['Intended use allowed', 'Uso proposto permitido'],
  creditAndCompatibility: ['Credit and compatibility', 'Créditos e compatibilidade'],
  privacyAndConsent: ['Privacy and consent', 'Privacidade e consentimento'],
  identityAndIndependence: ['Identity, qualifications and independence', 'Identidade, competência e independência'],
  ageAndSafety: ['Age and safety review', 'Faixa etária e segurança'],
  biasAndAbuse: ['Bias and abuse checks', 'Preconceito e abuso'],
  originalityAndAssistance: ['Originality and assistance disclosed', 'Originalidade e assistência declarada'],
  correctionHistory: ['Correction history checked', 'Histórico de correções conferido']
};
function requestChanges(check) {
  const category = options([['evidence', tr('Evidence', 'Evidências')], ['rights', tr('Rights', 'Direitos')],
    ['safety', tr('Safety', 'Segurança')], ['language', tr('Language', 'Idioma')],
    ['links', tr('Links', 'Relações')], ['privacy', tr('Privacy', 'Privacidade')],
    ['other', tr('Other issue', 'Outro problema')]], 'evidence');
  const basis = field('', true);
  basis.required = true;
  const target = check.check === 'rights' ? 'catalog' : check.target;
  modal(tr('Request changes', 'Pedir alterações'), group(code(target),
    label(tr('Category', 'Categoria'), category),
    label(tr('Specific issue and evidence, without personal data', 'Problema e evidências, sem dados pessoais'), basis)),
    tr('Download request', 'Baixar pedido'), () => {
      download({snapshot: draft.snapshot, target, revision: check.revision || version(catalog),
        category: category.value, basis: basis.value}, 'request.json', changed);
    });
}
function checks() {
  const feedback = node('p', 'warning');
  feedback.setAttribute('role', 'alert');
  feedback.hidden = true;
  const save = button(tr('Save completed checks', 'Salvar verificações concluídas'), () => {
    const completed = worksheet.checks.filter(c => c.basis.trim() && Object.values(c.confirm).every(Boolean));
    if (completed.length) {
      const partial = worksheet.checks.some(c => !completed.includes(c) &&
        (c.basis.trim() || Object.values(c.confirm).some(Boolean)));
      download({...worksheet, checks: completed}, 'checks.json', partial);
    }
    else {
      feedback.hidden = false;
      feedback.textContent = tr('Confirm each point and explain the basis for at least one check.',
        'Confirme cada ponto e justifique pelo menos uma verificação.');
      focus(feedback);
    }
  }, 'main');
  const count = muted('');
  count.setAttribute('role', 'status');
  function update() {
    const done = worksheet.checks.filter(c => c.basis.trim() && Object.values(c.confirm).every(Boolean));
    count.textContent = done.length + ' / ' + worksheet.checks.length + tr(' complete', ' concluídas');
    feedback.hidden = true;
  }
  update();
  const result = group(node('h1', '', tr('My checks', 'Minhas verificações')),
    muted(tr('Inspect each exact item first. Save only the checks you have completed. Do not enter personal details.',
      'Examine cada item antes de decidir. Salve apenas as verificações concluídas. Não inclua dados pessoais.')),
    rowOf(count, save), feedback);
  if (model.holds.length) {
    save.disabled = true;
    result.append(warning(tr('Resolve the holds in the review queue first.', 'Resolva as pendências na fila de revisão.')));
  }
  for (const check of worksheet.checks) {
    const id = check.target.split('@')[0];
    const item = check.check === 'rights' ? right(id) :
      check.check === 'item' ? draft.references.find(b => b.source === id) :
      id === 'catalog' ? catalog : record(id);
    const panel = node('section', 'paper',
      rowOf(tag(check.check), code(check.revision ? 'r' + check.revision : check.rightType),
        check.locale ? tag(check.locale) : null, check.method ? tag(check.method) : null),
      heading(check.target), check.sourceRevision ? muted(tr('Original revision ', 'Revisão do original ') +
        check.sourceRevision) : null, raw(tr('Exact review material', 'Material em revisão'), item));
    if (record(id)) panel.append(rowOf(button(tr('Inspect record', 'Ver registro'), () => openRecord(id, check.locale))));
    const linked = draft.components.filter(p => Object.hasOwn(check.components || {}, p.id));
    if (linked.length) panel.append(raw(tr('Linked versions to verify', 'Versões vinculadas a verificar'), linked));
    if (check.embeddedText) panel.append(raw(tr('Embedded language changes', 'Mudanças de idioma no texto'),
      check.embeddedText));
    const confirmations = group();
    for (const [key, value] of Object.entries(check.confirm)) {
      const input = node('input');
      input.type = 'checkbox';
      input.checked = value;
      input.onchange = () => { check.confirm[key] = input.checked; mark(); update(); };
      confirmations.append(node('label', 'tick', input, tr(...criteria[key])));
    }
    const basis = field(check.basis, true);
    basis.oninput = () => { check.basis = basis.value; mark(); update(); };
    panel.append(confirmations, label(tr('Public-safe basis', 'Justificativa para divulgação'), basis),
      rowOf(button(tr('Request changes', 'Pedir alterações'), () => requestChanges(check), 'flat')));
    result.append(panel);
  }
  return result;
}

show(worksheet ? checks : browse, false);
