// Search a private in-memory view. Indices refer back to original arrays,
// so deleting one filtered item cannot remove another event by mistake.
function describe(entry, passages) {
  const terms = [];
  const domains = new Map();
  for (const target of entry.targets) {
    const item = passages.get(target);
    if (!item) continue;
    const { page, level, term } = item;
    // At an inline anchor the selected meaning can be narrower than its
    // containing question (the plant and algebra senses of “root”).
    const subjects = term?.domains ?? page.domains;
    for (const d of subjects) domains.set(d.id, d);
    terms.push(page.label, ...page.vocabulary, ...subjects, level?.label);
    if (term) terms.push(term.label, { text: term.text, lang: level.lang });
  }
  return { ...entry, terms: terms.filter(Boolean), domains: [...domains.values()] };
}

export function destinations(passages) {
  return [...passages.keys()].map(target => describe({ targets: [target], data: { target } }, passages));
}

export function entries(snapshot, group, passages) {
  const records = group === 'pages' ? snapshot.pages : snapshot.learner[group];
  return records.map((value, index) => {
    const data = typeof value === 'string' ? { target: value } : value;
    return describe({ group, index, data, targets: data.targets ?? [data.target] }, passages);
  }).reverse();
}

export function dateFormat(locale, timeZone) {
  return new Intl.DateTimeFormat(locale, {
    year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', timeZone,
  });
}

function key(text, locale) {
  return text.normalize().toLocaleLowerCase(locale).normalize();
}

export function find(list, { locale, query = '', subject = '', kind = '' }) {
  const filtered = list.filter(item =>
    (!kind || item.data.kind === kind) && (!subject || item.domains.some(d => d.id === subject)));
  query = query.trim();
  if (!query) return filtered;
  const dates = dateFormat(locale);
  const exact = [];
  const broad = [];
  const accentless = !/\p{M}/u.test(query.normalize('NFD'));
  // History can contain many visits to the same passages. Compare a given
  // label, subject or date only once per search. Retain nothing after it.
  const comparisons = new Map();
  const formatted = new Map();
  function match(text, lang) {
    if (!comparisons.has(lang)) comparisons.set(lang, { word: key(query, lang), seen: new Map() });
    const { word, seen } = comparisons.get(lang);
    if (!seen.has(text)) {
      const candidate = key(text, lang);
      if (candidate.includes(word)) seen.set(text, 'exact');
      else if (accentless && lang.toLowerCase() === 'pt-br'
        && candidate.normalize('NFD').replace(/\p{M}/gu, '').includes(word)) seen.set(text, 'broad');
      else seen.set(text, null);
    }
    return seen.get(text);
  }
  for (const item of filtered) {
    const privateText = Object.values(item.data).filter(v => typeof v === 'string');
    const { at } = item.data;
    if (at) {
      if (!formatted.has(at)) formatted.set(at, dates.format(new Date(at)));
      privateText.push(formatted.get(at));
    }
    const fields = [
      ...item.terms,
      ...[...privateText, ...item.targets].map(text => ({ text, lang: locale })),
    ];
    let secondary = false;
    for (const { text, lang } of fields) {
      const result = match(text, lang);
      if (result === 'exact') {
        exact.push(item);
        break;
      }
      if (result === 'broad') secondary = true;
    }
    if (secondary) broad.push(item);
  }
  return exact.length ? exact : broad;
}

// On demand only. Use explicit reflection/work dates, never visits or inferred
// ability. One later entry suppresses an earlier prompt for the same passage.
export function reviewTargets(learner, days, at = Date.now()) {
  const latest = new Map();
  for (const event of [...learner.selfReports, ...learner.demonstrations]) {
    latest.set(event.target, Math.max(latest.get(event.target) ?? -Infinity, Date.parse(event.at)));
  }
  return [...latest].filter(([, time]) => at - time >= days * 86400000)
    .sort((a, b) => a[1] - b[1]).map(([target]) => target);
}
