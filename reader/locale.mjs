// Initial and explicit language requests are independent of browser storage.
// Keep regional requests intact for field-by-field fallback and formatting.
export function atlasLocale(catalog, messages, requested) {
  const {data, tags} = catalog;
  let lang = 'en';
  if (requested?.length <= 128 && /^[a-z]{2,3}(?:-[a-z0-9]{2,8})*$/i.test(requested)) {
    try {
      lang = tags.get(requested.toLowerCase()) || Intl.getCanonicalLocales(requested)[0];
    } catch { /* malformed language request, use the configured default */ }
  }
  const declared = tags.get(lang.toLowerCase());
  const base = lang.split('-')[0];
  const ui = Object.hasOwn(messages, lang) ? lang : Object.hasOwn(messages, base) ? base : 'en';
  const fallback = catalog.candidates(lang)[0];
  const dir = data.locales[declared]?.dir || data.locales[tags.get(base)]?.dir ||
    new Intl.Locale(lang).textInfo?.direction || (ui === 'ar' ? 'rtl' : 'ltr');
  const uiDir = ui === 'ar' ? 'rtl' : 'ltr';
  const numberFormat = new Intl.NumberFormat(lang);
  const dateFormat = new Intl.DateTimeFormat(lang, {
    year: 'numeric', month: '2-digit', day: '2-digit', timeZone: 'UTC', calendar: 'gregory',
  });
  const name = tag => data.locales[tag]?.name || tag;
  const number = value => numberFormat.format(value);
  const date = value => dateFormat.format(new Date(value + 'T00:00:00Z'));
  function phraseFor(key) {
    const phrase = messages[ui]['reader.' + key];
    if (typeof phrase !== 'string') throw new Error('Missing reader UI key ' + key);
    return phrase;
  }
  const t = (key, values = {}) => phraseFor(key).replace(/\{(\w+)\}/g, (_, token) => values[token]);
  // The surrounding message and each autonym may be spoken in different
  // languages. Preserve the translator's token order with native text nodes.
  const parts = (key, values) => phraseFor(key).split(/\{(\w+)\}/g)
    .map((part, i) => i % 2 ? values[part] : part);
  return {lang, dir, ui, uiDir, fallback, t, parts, name, number, date};
}
