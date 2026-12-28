// Isolated test host only. Keep the public Atlas and saved editions unmodified.
import { atlasCatalog } from '../../reader/routes.mjs';
import { attachActivity } from '../../reader/activity.mjs';
import { mountActivity } from '../../activities/index.mjs';
import catalogData from '../dist/preview/reader/catalog.json';
import fixture from '../dist/fixture.json';
import { indexPassages } from '../passages.mjs';
import { createSession } from '../session.mjs';
import { mountStudio } from '../studio.mjs';

const catalog = atlasCatalog(catalogData);
const editions = new Map(Object.keys(fixture).map(lang => {
  const view = catalog.view(lang);
  return [lang, indexPassages(catalogData.records.map(row => view.read(row.id)))];
}));

const activity = document.createElement('section');
const offline = document.createElement('a');
offline.id = 'offline';
offline.textContent = 'Offline';
offline.target = '_blank';
offline.rel = 'noopener noreferrer';
document.getElementById('studio').before(offline, activity);
let dispose;

function open({ target, locale }) {
  const view = catalog.view(locale);
  const page = view.read(target);
  dispose?.();
  dispose = undefined;
  offline.href = './edition/' + fixture[locale].file + '#' + page.target;
  if (page.details.objective) {
    dispose = attachActivity(
      (root, options) => mountActivity(root, { ...options, onProject: studio.onProject }),
      activity, page, { catalog, view, lang: locale, go: id => open({ target: id, locale }) },
    );
  }
  // Notify only after a successful, deliberate read. The reader receives
  // neither the session nor private fields, filters or export bytes.
  studio.passage({ target: page.target, locale, reason: 'visit' });
}

const studio = mountStudio({
  editions, session: createSession(), initial: { target: 'question:first-leaves/compare', locale: 'en' },
  readerHref: (target, locale) => './atlas/index.html?lang=' + encodeURIComponent(locale) + '#' + target,
  open,
});
