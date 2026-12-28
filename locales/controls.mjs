// Pass dictionaries in from the build. No file reads, network, account or storage.
export function controls(locale, tables) {
  const requested = (locale || 'en').toLowerCase();
  const tags = new Map(Object.keys(tables).map(tag => [tag.toLowerCase(), tag]));
  let candidate = requested;
  while (candidate && !tags.has(candidate)) {
    candidate = candidate.includes('-') ? candidate.slice(0, candidate.lastIndexOf('-')) : '';
  }
  const lang = tags.get(candidate) || 'en';
  if (!Object.hasOwn(tables, lang)) throw new Error('Missing English UI dictionary');
  const labels = tables[lang];
  return {
    lang,
    dir: lang === 'ar' ? 'rtl' : 'ltr',
    fallback: lang.toLowerCase() !== requested,
    text(key) {
      if (!Object.hasOwn(labels, key) || typeof labels[key] !== 'string' || !labels[key].trim()) {
        throw new Error('Missing UI label: ' + key);
      }
      return labels[key];
    },
  };
}
