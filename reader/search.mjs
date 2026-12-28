// Labels refer to the citation URL or to a representation in this edition.
// A PDF suffix says nothing about reuse, the work's genre, or its language.
export function entryFormat(row) {
  if (!row.url) return row.representation?.kind || 'text';
  const path = row.url.split(/[?#]/, 1)[0].toLowerCase();
  if (path.endsWith('.pdf')) return 'pdf';
  if (path.endsWith('.epub')) return 'epub';
  if (/\.(mp4|webm|mov|ogv)$/.test(path)) return 'video';
  if (/\.(mp3|wav|ogg|flac|m4a)$/.test(path)) return 'audio';
  if (/\.(png|jpg|jpeg|webp|svg|avif)$/.test(path)) return 'image';
  return 'web';
}

export function atlasSearch(catalog) {
  const {rows, domains, taxa, citing, links, available} = catalog;
  const index = [];
  const segmenters = new Map();
  const stop = new Set(('a an the is are was were how what when why does do did of to i can my ' +
    'o os as um uma que é como por qual são de da do dos das quais ' +
    'el los las qué por cómo es un una en la del ' +
    'كيف ما هل في من').split(' '));

  // Search copies only. Do not normalize display strings, IDs or pasted URLs.
  function fold(value, lang) {
    const nfc = value.trim().normalize('NFC');
    return nfc.toLocaleLowerCase(lang).replaceAll('ß', 'ss').replaceAll('ς', 'σ').normalize('NFC');
  }
  function broad(value) {
    return value.normalize('NFD').replace(/\p{M}/gu, '').normalize('NFC');
  }
  function words(value, lang) {
    if (!Intl.Segmenter) return value.match(/[\p{L}\p{M}\p{N}]+/gu) || [];
    if (!segmenters.has(lang)) {
      segmenters.set(lang, new Intl.Segmenter(lang, {granularity: 'word'}));
    }
    return Array.from(segmenters.get(lang).segment(value)).filter(s => s.isWordLike).map(s => s.segment);
  }

  for (const row of rows.values()) {
    const id = row.id;
    const fields = [];
    function add(text, lang, weight, type, path = id) {
      const key = fold(text, lang);
      fields.push({text, lang, key, loose: lang === 'pt-BR' ? broad(key) : null, weight, type, path});
    }
    function translated(map, weight, type, path = id, owner = id) {
      for (const [lang, text] of Object.entries(map || {})) {
        if (available(owner, lang)) add(text, lang, weight, type, path);
      }
    }
    add(id, 'zxx', 4, 'alias');
    for (const alias of row.aliases || []) add(alias, 'zxx', 5, 'alias');
    translated(row.label, 9, 'label');
    for (const [lang, terms] of Object.entries(row.vocabulary || {})) {
      if (available(id, lang)) for (const term of terms) add(term, lang, 8, 'word');
    }
    translated(row.summary, 5, 'summary');
    translated(row.criterion, 4, 'detail');
    translated(row.scope, 4, 'detail');
    for (const hint of row.hints || []) translated(hint, 3, 'detail');
    for (const level of row.levels || []) {
      const path = id + '/' + level.id;
      translated(level.label, 6, 'depth', path);
      for (const [lang, runs] of Object.entries(level.body)) {
        if (!available(id, lang)) continue;
        add(runs.map(run => typeof run === 'string' ? run : run.text).join(''), lang, 4, 'body', path);
        for (const run of runs) {
          if (typeof run !== 'string' && run.anchor) add(run.text, lang, 5, 'term', path + '/' + run.anchor);
        }
      }
    }
    const rep = row.representation;
    if (rep?.kind === 'table') {
      translated(rep.caption, 4, 'detail');
      for (const col of rep.columns) translated(col, 3, 'detail');
    }
    if (row.publisher) {
      add(row.publisher, row.sourceLocale, 7, 'publisher');
      for (const link of links.get(id) || []) add(link.locator, row.sourceLocale, 4, 'locator');
    }
    for (const other of citing.get(id) || []) {
      const concept = rows.get(other);
      if (!other.startsWith('concept:')) continue;
      translated(concept.label, 3, 'related', id, other);
      for (const [lang, terms] of Object.entries(concept.vocabulary || {})) {
        if (available(other, lang)) for (const word of terms) add(word, lang, 3, 'related');
      }
    }
    for (const domain of domains.get(id)) {
      translated(taxa.domains.get(domain).label, 2, 'subject', id, 'catalog');
    }
    for (const lens of row.lenses || []) {
      translated(taxa.lenses.get(lens).label, 1, 'lens', id, 'catalog');
    }
    const languages = Object.keys(row.label).filter(tag =>
      Object.hasOwn(row.summary, tag) && available(id, tag));
    index.push({row, fields, languages, kind: id.split(':')[0], format: entryFormat(row)});
  }

  function search(view, {query = '', subject, language, format, kind, lens} = {}) {
    const phrase = query.trim().normalize();
    const cache = new Map();
    let direct;
    if (phrase) {
      try { direct = view.read(phrase); } catch (e) { if (!(e instanceof RangeError)) throw e; }
    }
    const tokens = words(phrase, view.requested);
    const significant = tokens.filter(token => !stop.has(fold(token, view.requested)));
    const terms = significant.length ? significant : tokens;
    const results = [];
    function match(field, piece) {
      const key = field.lang + '\n' + piece;
      if (!cache.has(key)) cache.set(key, fold(piece, field.lang));
      const needle = cache.get(key);
      const strict = field.key.includes(needle);
      const loose = !strict && field.loose && !/\p{M}/u.test(needle.normalize('NFD')) &&
        field.loose.includes(needle);
      if (!strict && !loose) return 0;
      const text = strict ? field.key : field.loose;
      const exact = text === needle;
      const sense = field.type === 'label' || field.type === 'word';
      return (exact && sense ? (strict ? 200 : 150) : 0) + field.weight * 5 +
        (exact ? 35 : text.startsWith(needle) ? 10 : 0) + (strict ? 8 : 0) +
        (field.lang.toLowerCase() === view.requested.toLowerCase() ? 3 : 0);
    }

    for (const entry of index) {
      const {row, fields, languages} = entry;
      if ((kind && kind !== entry.kind) || (language && !languages.includes(language)) ||
          (subject && !domains.get(row.id).includes(subject)) || (format && format !== entry.format) ||
          (lens && !row.lenses?.includes(lens))) continue;
      let score = 0;
      let hit;
      if (direct?.id === row.id) {
        score = 1000;
      } else if (phrase) {
        for (const field of fields) {
          const rank = match(field, phrase);
          if (rank > score) { score = rank; hit = field; }
        }
        if (!score && terms.length) {
          let sum = 0;
          let best = 0;
          for (const term of terms) {
            let top = 0;
            for (const field of fields) {
              const rank = match(field, term);
              if (rank > top) top = rank;
              if (rank > best) { best = rank; hit = field; }
            }
            if (!top) { sum = 0; break; }
            sum += top;
          }
          score = sum / terms.length * 0.72;
        }
        if (!score) continue;
      }
      const target = direct?.id === row.id ? direct.target : hit?.path || row.id;
      results.push({id: row.id, target, score, hit});
    }
    // Equal meanings, including homonyms, retain catalog order.
    return results.sort((a, b) => b.score - a.score);
  }
  return {search, formats: [...new Set(index.map(entry => entry.format))]};
}
