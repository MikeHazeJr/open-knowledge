// Optional browser consumer for already resolved Reader pages. No network or DOM.
export function displayFor(locale) {
  const numbers = new Intl.NumberFormat(locale, { maximumFractionDigits: 20 });
  const dates = new Intl.DateTimeFormat(locale, {
    year: 'numeric', month: '2-digit', day: '2-digit', calendar: 'gregory', timeZone: 'UTC',
  });
  const collators = new Map();

  function matches(field, query, broad) {
    const { lang, text } = field;
    if (broad && (lang !== 'pt-BR' || /\p{M}/u.test(query.normalize('NFD')))) return false;
    const key = lang + ':' + broad;
    if (!collators.has(key)) {
      collators.set(key, new Intl.Collator(lang, {
        usage: 'search', sensitivity: broad ? 'base' : 'accent',
      }));
    }
    return collators.get(key).compare(text.trim().normalize(), query.trim().normalize()) === 0;
  }

  return {
    numberLocale: numbers.resolvedOptions().locale,
    dateLocale: dates.resolvedOptions().locale,
    number: value => numbers.format(value),
    measurement: (value, unit) => new Intl.NumberFormat(locale, {
      style: 'unit', unit, unitDisplay: 'short', maximumFractionDigits: 20,
    }).format(value),
    // Input is a validated date-only catalog field. Do not shift it to the viewer's time zone.
    date: iso => dates.format(new Date(iso + 'T00:00:00Z')),
    meanings(pages, word) {
      const find = broad => pages.filter(page =>
        [page.label, ...page.vocabulary].some(field => matches(field, word, broad)));
      const exact = find(false);
      return exact.length ? exact : find(true);
    },
  };
}
