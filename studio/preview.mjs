// Fixture host only. No writes to M2 or M4. Never mount a draft in a public reader.
import fixture from './dist/fixture.json';
import { indexPassages } from './passages.mjs';
import { createSession, storageKey } from './session.mjs';
import { mountStudio } from './studio.mjs';

const editions = new Map(Object.entries(fixture).map(([lang, view]) => [lang, indexPassages(view.pages)]));
const session = createSession();
const studio = mountStudio({
  editions, session, initial: { target: 'question:first-leaves/compare', locale: 'en' },
  readerHref: (target, locale) => './reader/' + fixture[locale].file + '#' + target,
  open: request => studio.passage({ ...request, reason: 'visit' }),
});

addEventListener('storage', event => {
  if (event.key === storageKey || event.key === null) {
    session.externalChange();
    studio.refreshStatus();
  }
});
