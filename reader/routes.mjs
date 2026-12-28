// Ingestion, including the publication boundary, belongs to knowledge.bundle
// and knowledge.reader. Only a fixed, validated snapshot reaches this module.
export function atlasCatalog(data) {
  if (!['published', 'example'].includes(data.mode)) throw new Error('Invalid edition');
  return indexAtlas(data);
}

// The fixed pilot inspection can share the same resolver without changing
// its draft marker or admitting a draft to the guest entry point.
function indexAtlas(data) {
  if (data.format !== 'open-knowledge.catalog/1' || data.access !== 'free-unconditional') {
    throw new Error('Invalid edition');
  }
  const rows = new Map(data.records.map(row => [row.id, row]));
  const byName = new Map(rows);
  const links = new Map();
  const usedBy = new Map();
  const translations = new Map(data.translations.map(t => [t.target + '@' + t.locale, t]));
  const tags = new Map(Object.keys(data.locales).map(tag => [tag.toLowerCase(), tag]));
  const taxa = {};
  for (const key of ['domains', 'lenses']) {
    taxa[key] = new Map(data.taxonomy[key].map(term => [term.id, term]));
  }

  function add(index, key, value) {
    if (!index.has(key)) index.set(key, []);
    index.get(key).push(value);
  }
  for (const row of rows.values()) {
    for (const alias of row.aliases || []) byName.set(alias, row);
    for (const prop of ['claims', 'about', 'steps', 'uses']) {
      for (const item of row[prop] || []) add(usedBy, item, row.id);
    }
    if (row.objective) add(usedBy, row.objective, row.id);
  }
  for (const link of data.links) {
    add(links, link.from, link);
    add(links, link.to, link);
  }

  // A claim or source has no authored domains. Derive discovery facets from
  // exactly the learning records that carry the claim, preserving all stances.
  const citing = new Map();
  const domains = new Map();
  const sources = new Map();
  for (const row of rows.values()) {
    const id = row.id;
    const claims = id.startsWith('claim:') ? [id] : row.claims || [];
    if (row.domains) {
      domains.set(id, row.domains);
    } else {
      const supported = id.startsWith('source:')
        ? (links.get(id) || []).map(edge => edge.from) : claims;
      const users = [...new Set(supported.flatMap(key => usedBy.get(key) || []))];
      citing.set(id, users);
      // Prefer direct concept subjects per claim. A question comparing two
      // homonyms should not tag an algebra reference as a botany resource.
      const relevant = supported.flatMap(key => {
        const entries = usedBy.get(key) || [];
        const concepts = entries.filter(other => other.startsWith('concept:'));
        return concepts.length ? concepts : entries;
      });
      domains.set(id, [...new Set(relevant.flatMap(key => rows.get(key).domains))]);
    }
    sources.set(id, claims.flatMap(key => links.get(key) || []));
  }

  function candidates(requested) {
    const result = [];
    let lookup = requested.toLowerCase();
    while (lookup) {
      if (tags.has(lookup)) result.push(tags.get(lookup));
      const cut = lookup.lastIndexOf('-');
      lookup = cut < 0 ? '' : lookup.slice(0, cut);
    }
    result.push(data.defaultLocale);
    return result;
  }

  function available(target, language) {
    const owner = target === 'catalog' ? data : rows.get(target);
    if (language === owner.sourceLocale) return true;
    const item = translations.get(target + '@' + language);
    return item?.sourceRevision === owner.editorial.revision && item.editorial.state !== 'withdrawn';
  }

  function view(requested = data.defaultLocale) {
    const order = candidates(requested);
    const pages = new Map();
    const titles = new Map();
    const labels = new Map();

    function field(target, values) {
      const owner = target === 'catalog' ? data : rows.get(target);
      const sourceLocale = owner.sourceLocale;
      const lang = order.find(tag => Object.hasOwn(values, tag) && available(target, tag)) || sourceLocale;
      const item = lang === sourceLocale ? owner : translations.get(target + '@' + lang);
      return {
        requested, lang, dir: data.locales[lang].dir, fallback: lang.toLowerCase() !== requested.toLowerCase(),
        sourceLocale, sourceRevision: owner.editorial.revision, method: item.method || 'original',
        review: item.editorial.state, revision: item.editorial.revision, text: values[lang],
      };
    }

    function taxon(group, id) {
      const key = group + ':' + id;
      if (!labels.has(key)) labels.set(key, {id, ...field('catalog', taxa[group].get(id).label)});
      return labels.get(key);
    }

    function title(id) {
      if (!titles.has(id)) {
        const row = rows.get(id);
        titles.set(id, {
          id, label: field(id, row.label),
          domains: (row.domains || []).map(key => taxon('domains', key)),
          lenses: (row.lenses || []).map(key => taxon('lenses', key)),
        });
      }
      return titles.get(id);
    }

    function resolveLevel(id, level) {
      const target = id + '/' + level.id;
      const {text: runs, ...meta} = field(id, level.body);
      const groups = new Map();
      const body = runs.map((run, i) => {
        if (typeof run === 'string' || !run.target) return run;
        const path = run.target + '/' + run.level;
        add(groups, path, i);
        return {
          ...title(run.target), text: run.text,
          definition: field(run.target, rows.get(run.target).summary),
          target: path, returnTo: target + '/' + run.anchor,
        };
      });
      for (const indexes of groups.values()) {
        if (indexes.length < 2) continue;
        indexes.forEach((i, ordinal) => {
          const before = runs[i - 1];
          const after = runs[i + 1];
          body[i].occurrence = {
            number: ordinal + 1, total: indexes.length,
            before: typeof before === 'string' ? Array.from(before).slice(-40).join('') : '',
            after: typeof after === 'string' ? Array.from(after).slice(0, 40).join('') : '',
          };
        });
      }
      return {target, label: field(id, level.label), ...meta, body};
    }

    function resolveEdge(edge) {
      return {
        ...edge, label: field('catalog', data.taxonomy.relations[edge.type]),
        why: field('catalog', edge.why),
      };
    }

    const pageFields = new Set(['id', 'label', 'summary', 'domains', 'lenses', 'vocabulary', 'levels']);
    function resolveRecord(row) {
      const {id, summary, vocabulary, levels} = row;
      const details = Object.fromEntries(Object.entries(row).filter(([key]) => !pageFields.has(key)));
      for (const key of ['scope', 'criterion']) {
        if (details[key]) details[key] = field(id, details[key]);
      }
      if (details.hints) details.hints = details.hints.map(hint => field(id, hint));
      const rep = details.representation;
      if (rep?.kind === 'table') {
        details.representation = {
          ...rep, caption: field(id, rep.caption), columns: rep.columns.map(col => field(id, col)),
        };
      }
      const terms = vocabulary && field(id, vocabulary);
      return {
        mode: data.mode, target: id, ...title(id), summary: field(id, summary),
        vocabulary: (terms?.text || []).map(text => ({...terms, text})),
        levels: (levels || []).map(level => resolveLevel(id, level)), details,
        links: (links.get(id) || []).map(resolveEdge),
      };
    }

    // Same paths, occurrence context, directions and metadata as Reader.read.
    // An unknown alias, level or anchor is an error, never a different lesson.
    function read(path) {
      const [name, ...tail] = path.replace(/^#/, '').split('/');
      const row = byName.get(name);
      if (!row || tail.length > 2) throw new RangeError('Unknown target');
      if (!pages.has(row.id)) pages.set(row.id, resolveRecord(row));
      const page = pages.get(row.id);
      if (!tail.length) return page;
      const target = [row.id, ...tail].join('/');
      const level = page.levels.find(item => item.target === row.id + '/' + tail[0]);
      if (!level) throw new RangeError('Unknown depth');
      if (tail.length === 2 && !level.body.some(run => run.returnTo === target)) {
        throw new RangeError('Unknown anchor');
      }
      return {...page, target, levels: [level]};
    }

    function neighborhood(target, offset = 0, limit = 8) {
      if (!Number.isInteger(offset) || offset < 0 || !Number.isInteger(limit) || limit < 1) {
        throw new RangeError('Invalid page');
      }
      const page = read(target);
      const items = page.links.slice(offset, offset + limit).map(link => {
        const incoming = link.to === page.id;
        return {
          record: title(incoming ? link.from : link.to),
          direction: link.type === 'association' ? 'symmetric' : incoming ? 'incoming' : 'outgoing',
          link,
        };
      });
      const total = page.links.length;
      const end = offset + items.length;
      return {target: page.target, center: title(page.id), items, total, nextOffset: end < total ? end : null};
    }

    return {requested, read, neighborhood, title, taxon, field, resolveEdge};
  }

  return {data, rows, byName, links, usedBy, citing, sources, domains, translations, tags, taxa,
    candidates, available, view};
}
