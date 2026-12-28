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

  // Fold search copies only. English, pt-BR and nonlinguistic IDs use
  // Unicode default casing. Other editions may need locale-specific rules.
  function fold(value, lang) {
    const text = value.trim();
    const standard = lang === 'en' || lang === 'pt-BR' || lang === 'zxx';
    if (standard && !/[^\x00-\x7f]/.test(text)) return text.toLowerCase();
    const nfc = text.normalize('NFC');
    const lower = standard ? nfc.toLowerCase() : nfc.toLocaleLowerCase(lang);
    return lower.replaceAll('ß', 'ss').replaceAll('ς', 'σ').normalize('NFC');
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

  // Many sources repeat the same concept, domain and lens terms. Share
  // just their search keys, keeping every hit's text, weight and target.
  const forms = new Map();
  function keys(text, lang) {
    let byText = forms.get(lang);
    if (!byText) {
      byText = new Map();
      forms.set(lang, byText);
    }
    let pair = byText.get(text);
    if (!pair) {
      const key = fold(text, lang);
      pair = {key, loose: lang === 'pt-BR' ? broad(key) : null};
      byText.set(text, pair);
    }
    return pair;
  }

  for (const row of rows.values()) {
    const id = row.id;
    const fields = [];
    function add(text, lang, weight, type, path = id) {
      const {key, loose} = keys(text, lang);
      fields.push({text, lang, key, loose, weight, type, path});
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

  const tags = [...forms.keys()];
  forms.clear();

  function search(view, {query = '', subject, language, format, kind, lens} = {}) {
    const phrase = query.trim().normalize();
    let direct;
    if (phrase) {
      try { direct = view.read(phrase); } catch (e) { if (!(e instanceof RangeError)) throw e; }
    }
    const tokens = words(phrase, view.requested);
    const significant = tokens.filter(token => !stop.has(fold(token, view.requested)));
    const terms = significant.length ? significant : tokens;
    const results = [];

    // Fold each query part once per indexed language. These spellings
    // live only for this call.
    const requested = phrase && view.requested.toLowerCase();
    function prepare(piece) {
      const variants = new Map();
      for (const lang of tags) {
        const needle = fold(piece, lang);
        const allowLoose = lang === 'pt-BR' && !/\p{M}/u.test(needle.normalize('NFD'));
        variants.set(lang, {needle, allowLoose, bonus: lang.toLowerCase() === requested ? 3 : 0});
      }
      return variants;
    }
    const whole = phrase && prepare(phrase);
    // A second scan cannot change a miss if tokenization gave us the same phrase.
    const parts = terms.length === 1 && terms[0] === phrase ? [] : terms.map(prepare);
    function match(field, variants) {
      const {needle, allowLoose, bonus} = variants.get(field.lang);
      const strict = field.key.includes(needle);
      if (!strict && (!allowLoose || !field.loose.includes(needle))) return 0;
      const text = strict ? field.key : field.loose;
      const exact = text === needle;
      const sense = field.type === 'label' || field.type === 'word';
      return (exact && sense ? (strict ? 200 : 150) : 0) + field.weight * 5 +
        (exact ? 35 : text.startsWith(needle) ? 10 : 0) + (strict ? 8 : 0) + bonus;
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
          const rank = match(field, whole);
          if (rank > score) { score = rank; hit = field; }
        }
        if (!score && parts.length) {
          let sum = 0;
          let best = 0;
          for (const part of parts) {
            let top = 0;
            for (const field of fields) {
              const rank = match(field, part);
              if (rank > top) top = rank;
              if (rank > best) { best = rank; hit = field; }
            }
            if (!top) { sum = 0; break; }
            sum += top;
          }
          score = sum / parts.length * 0.72;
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
