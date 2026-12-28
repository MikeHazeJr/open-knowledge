# Interface labels for the offline reader

These original, AI-assisted UI drafts have no human language approval or distribution decision.
The four UTF-8 dictionaries share flat keys. Treat values as plain text. Never interpolate HTML.
The [v1 language contract](../docs/languages.md) and `Reader` own all authored wording,
search matches, locale metadata and translations. The UI language must never overwrite a passage's language.

## Proposed handoff to M2 and M4

Bundle the dictionaries at build time. A network request at page load would break offline reading.
Use the matching named keys from [English](en.json), [Brazilian Portuguese](pt-BR.json),
[Arabic](ar.json) and [Spanish](es.json). Keep locally implemented controls until the
integration owner accepts a shared key set. No M2 or M4 imports are required here.

- **M2** can use `reader.skip`, `reader.search`, `reader.language`, `reader.connections`,
  `reader.graph`, `reader.list`, `reader.return` and `reader.fallback`. Append the actual autonym
  with its own language and direction after the fallback notice. Show domain context for homonyms.
- **M4** can use `activity.reset`, `activity.hint`, `activity.feedback`, `activity.data`,
  `activity.description`, `activity.caption`, `activity.captions` and `activity.transcript`.
  Keep the actual explanation, activity instructions, units and alternatives tied to the content revision.
- **M6** maintains `offline.*`. To request a key, specify the visible action, an example and
  the accessible context. Check all four editions before adding or retiring a key.

```js
import { controls } from './locales/controls.mjs';
// 'tables' maps canonical language tags to the corresponding JSON values.
const ui = controls('PT-br', tables);
button.lang = ui.lang;
button.dir = ui.dir;
button.textContent = ui.text('reader.search');
```

The optional module has no side effects. For a Python build use `from locales import controls`
and `controls('pt-BR').labels['reader.search']`. Either consumer defaults to English. Match the explicit
tag, then its parents, then English. Never map European Portuguese to Brazilian Portuguese.
When UI fallback occurs, mark its actual language and expose a notice in context.
Check the accessibility tree and natural wording in both required launch languages before sign-off.
