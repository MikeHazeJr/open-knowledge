// Included only by python3 -m reader.workshop. The normal reader has no
// workshop, draft entry point, trial import, or alternate catalog source.
function stringWorkshop() {
  let trial;
  let stopPlayer;

  let paths;
  function index(data) {
    if (data.mode !== 'draft') throw new Error('Expected the inspection pilot');
    paths = new Set(JSON.parse(document.getElementById('string-passages').textContent));
    return indexAtlas(data);
  }

  function player(...args) {
    // Leaving the route must stop both narration and animation immediately.
    // The M4 controller will detach again when translating on a later visit.
    let stop = connectPlayer(...args);
    stopPlayer = () => {
      stop?.();
      stop = null;
    };
    return stopPlayer;
  }

  function render(u) {
    const {el, heading, t, icon, frame, previous, position, view, link, field, language} = u;
    const path = frame.source;
    const item = view.read(path);
    const level = item.levels[0];
    const term = level.body.find(run => run.returnTo === path);
    const origin = previous.at(-1)?.path === path ? position - 1 : null;
    function back(id) {
      const label = path === item.id ? item.label : level.label;
      return link(path, {id, class: 'return-link', 'data-index': origin},
        icon('back', 'flip'), el('span', {}, t('returnTerm'), ' ',
          term && [u.raw(term.text, level.lang), ' ', t('at'), ' '], field(label, true)));
    }
    // Use the same parent locale as the passage and its text edition.
    const lang = u.catalog.supported.includes(u.locale.fallback) ? u.locale.fallback : 'en';
    const fallback = u.fallback({requested: u.lang, lang, fallback: lang !== u.lang});
    const host = el('div', {class: 'shell workshop'},
      el('div', {class: 'workshop-bar'}, heading('heading', t('workshop')), back('return-workshop')), fallback);
    const text = () => el('a', {class: 'quiet', href: 'text/string-' + lang + '.html#' + path,
      hreflang: lang}, t('workshopText'));
    const card = document.getElementById('string-' + lang)?.content.firstElementChild?.cloneNode(true);
    function unavailable() {
      card?.remove();
      host.append(el('p', {role: 'status'}, t('workshopUnavailable')), text());
    }
    const note = card?.querySelector('header .ok-kicker');
    if (!note) {
      unavailable();
      return host;
    }
    if (lang === 'pt-BR') note.append(' · ', el('span', u.controls, t('machine')));
    host.append(el('p', {id: 'trial-lifetime'}, t('trialLifetime')), card);
    u.defer(() => {
      try {
        if (trial) trial.translate(card);
        else trial = connectLesson(card, player);
        // Give each control the same focus address in the paired editions.
        // Neither input values nor answers enter Atlas navigation state.
        card.querySelectorAll('input,select,button,summary').forEach((control, i) => {
          control.id = 'trial-' + (control.dataset.input || i);
        });
        const check = card.querySelector('[data-text]');
        if (!u.graphics) {
          check.checked = true;
          check.closest('label').hidden = true;
        }
        const model = card.querySelector('[data-simulation]');
        const update = event => {
          // Only the diagram's own legend belongs to the hidden figure.
          // Keep descriptions, the table, captions and transcript available.
          model.querySelector('figure').hidden = check.checked;
          if (check.checked && (event || !u.graphics)) model.querySelector('[data-description]').open = true;
        };
        check.addEventListener('change', update);
        update();
        // At 200% the entire status can be taller than a phone viewport.
        // Focus the mode, frequency and period within it.
        const result = model.querySelector('.ok-result strong');
        result.id = 'trial-result';
        result.tabIndex = -1;
        model.after(el('div', {class: 'workshop-tools'},
          back('return-result'),
          language('trial-language', result.id), text()));
        return stopPlayer;
      } catch {
        stopPlayer?.();
        trial?.destroy();
        trial = null;
        unavailable();
      }
    });
    return host;
  }

  function studioActions(focus) {
    return {
      // Use the lesson's own pause control. Never start or resume playback
      // behind a modal or expose the player or trial to the notebook.
      pausePlayback() {
        document.querySelector('.workshop [data-player][data-state=playing] [data-play]')?.click();
      },
      returnToModel: () => focus('trial-result'),
    };
  }

  return {index, render, studioActions, matches: path => paths.has(path)};
}
