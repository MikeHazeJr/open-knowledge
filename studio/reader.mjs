// Optional M2 host. The reader supplies only public navigation and resolved
// content. The private session and its dialogs never enter a reader frame.
import { button, el } from './dom.mjs';
import { indexPassages } from './passages.mjs';
import { createSession, storageKey } from './session.mjs';
import { mountStudio } from './studio.mjs';
import { copy } from './words.mjs';

function index(catalog, locale) {
  const view = catalog.view(locale);
  return indexPassages(catalog.data.records.map(row => view.read(row.id)));
}

export function readerStudio({ style, mountActivity } = {}) {
  const session = createSession();
  const editions = new Map();
  let current;
  let active;
  let group;
  let switching = false;
  const message = el('span', { role: 'alert' });
  const trigger = button('', () => {
    message.remove();
    if (!show()) {
      message.lang = trigger.lang;
      message.textContent = copy(current.locale).unavailable;
      trigger.after(message);
    }
  }, { id: 'studio-open', class: 'quiet', 'aria-haspopup': 'dialog', dir: 'ltr' });

  function status() {
    const w = copy(current.locale);
    const { recording, issue } = session.status();
    const detail = [recording && w.active, issue && w.checkStorage].filter(Boolean);
    trigger.lang = current.locale === 'pt-BR' ? 'pt-BR' : 'en';
    trigger.textContent = [w.menu, ...detail].join(' · ');
    trigger.title = [w.studio, ...detail].join(' · ');
  }

  window.addEventListener('storage', event => {
    if (!session.status().attached || (event.key !== null && event.key !== storageKey)) return;
    session.externalChange();
    if (active) active.ui.refreshStatus();
    else status();
  });

  function dismiss(reason) {
    if (!active) return;
    const { ui, root, origin } = active;
    active = null;
    group = ui?.destroy();
    for (const modal of [...root.querySelectorAll('dialog[open]')].reverse()) modal.close();
    root.host.remove();
    if (reason === 'navigate') return;
    if (reason === 'return' && current.returnToModel) return current.returnToModel();
    const passage = reason === 'return' && current.target && document.getElementById(current.target);
    (passage || (origin?.isConnected && origin) || trigger).focus();
  }

  function language(locale) {
    switching = true;
    try {
      current.language(locale);
      return current.locale === locale;
    } finally {
      switching = false;
    }
  }

  function open({ target, locale }) {
    if (locale !== current.locale || !editions.get(locale)?.has(target)) return false;
    dismiss('navigate');
    return current.open({ target, locale });
  }

  function show(project, origin = trigger) {
    if (active || !current || !trigger.isConnected) return false;
    const { catalog, target, locale } = current;
    if (project && project.returnTo !== target) return false;
    try {
      // Resolve only on intentional entry. Reading never pays for constructing
      // the notebook index and never consults private data for a destination.
      for (const tag of [...catalog.editions, locale]) {
        if (!editions.has(tag)) editions.set(tag, index(catalog, tag));
      }
      if (target && !editions.get(locale).has(target)) return false;
      const host = el('div', { id: 'studio-host', dir: 'ltr' });
      const root = host.attachShadow({ mode: 'open' });
      const panel = el('dialog', { id: 'studio-window', oncancel(event) {
        event.preventDefault();
        dismiss('cancel');
      } },
      el('div', { class: 'studio-header' },
        el('div', { class: 'mast wrap' },
          button('', () => dismiss('return'), { id: 'studio-return', class: 'link', autofocus: true }),
          el('div', { id: 'tools', class: 'row' })),
        el('div', { id: 'preview', class: 'wrap notice' }),
        el('div', { id: 'status', class: 'wrap', role: 'status' }),
        el('div', { id: 'issue', class: 'wrap warning', role: 'alert' })),
      el('div', { id: 'studio', class: 'wrap' }));
      root.append(el('style', {}, style), panel);
      active = { root, origin };
      document.body.append(host);
      active.ui = mountStudio({
        editions, session, open, initial: { target, locale, group },
        surface: {
          root, status, language, mode: catalog.data.mode, model: !!current.returnToModel,
          machine: catalog.data.translations.some(t => t.method.startsWith('machine') && t.editorial.state !== 'approved'),
        },
      });
      current.pausePlayback?.();
      panel.showModal();
      if (project) {
        if (!active.ui.onProject(project.target, { returnTo: target })) {
          dismiss('cancel');
          return false;
        }
        const editor = root.querySelector('.popup[open]');
        editor.addEventListener('close', () => {
          if (active?.root === root && !editor.returnValue) dismiss('cancel');
        }, { once: true });
      }
      return true;
    } catch {
      dismiss('cancel');
      return false;
    }
  }

  function onReader(route) {
    if (active && !switching) dismiss('navigate');
    current = route;
    const { menu, target, locale, reason } = route;
    if (!menu.contains(trigger)) menu.append(trigger);
    if (reason === 'visit' && target && session.status().recording && editions.get(locale)?.has(target)) {
      session.dispatch({ type: 'visit', target });
    }
    status();
  }

  // M4 retains its normal public route on refusal, unavailable Studio or
  // stale source. A project is saved only through the editor's own form.
  function activity(container, options) {
    return mountActivity(container, {
      ...options,
      onProject: (target, { returnTo }) => container.isConnected &&
        show({ target, returnTo }, container.querySelector('a[data-project]')),
    });
  }

  return { onReader, mountActivity: mountActivity && activity };
}
