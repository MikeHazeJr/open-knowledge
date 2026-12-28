import { button, confirmAction, el, field, hint, popup, row } from './dom.mjs';
import { readFile } from './session.mjs';

function download(filename, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type: type + ';charset=utf-8' }));
  const link = el('a', { href: url, download: filename });
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function privacyPanel({ w, session, refresh }) {
  const state = session.snapshot();
  let selection = 0;
  const warning = el('p', { role: 'alert', class: 'warning' });
  const finish = message => {
    dialog.close();
    refresh(message);
  };
  const action = (key, tip, fn, message, danger = false) => button(w[key],
    () => confirmAction(w, w[key], w[tip], () => {
      const ok = fn();
      finish(ok === false ? '' : w[message]);
    }, danger), { class: danger ? 'warn-link' : 'secondary' });

  function upload(kind) {
    const learner = kind === 'learner';
    const input = el('input', {
      type: 'file', accept: learner ? '.json' : '.md',
      async onchange() {
        const file = input.files[0];
        input.value = '';
        if (!file) return;
        const current = ++selection;
        try {
          const bytes = await file.arrayBuffer();
          readFile(kind, bytes);
          if (!dialog.open || selection !== current) return;
          confirmAction(w, w.replace, learner ? w.replaceLearner : w.replacePages, () => {
            session.importFile(kind, bytes);
            finish(w.restored);
          }, true);
        } catch {
          if (selection === current) warning.textContent = w.badFile;
        }
      },
    });
    return field(learner ? w.loadLearner : w.loadPages, input);
  }

  const dialog = popup(w, w.files, el('div', {},
    el('p', {}, w.privacy),
    state.issue && el('p', { class: 'warning' }, w[state.issue]),
    el('h3', {}, state.attached ? w.device : w.tab),
    !state.attached && row(action('saveCopy', 'saveTip', session.saveCopy, 'saved'),
      action('openCopy', 'openTip', session.openCopy, 'restored')),
    el('h3', {}, w.transfer), hint(w.copyWarning),
    row(button(w.downloadLearner, () => download('records.learner.json', session.exportFile('learner'),
      'application/json')), button(w.downloadPages, () => download('notebook.md',
      session.exportFile('pages'), 'text/markdown'))),
    ['corrupt', 'changed', 'writeFailed'].includes(state.issue) && button(w.recovery, () => {
      const raw = session.recoveryText();
      if (raw === null) warning.textContent = w.readFailed;
      else download('browser-copy.txt', raw, 'text/plain');
    }, { class: 'link' }),
    hint(w.importPrivacy), upload('learner'), upload('pages'), warning,
    (state.attached || state.issue) && action('removeCopy', 'removeTip', session.removeCopy, 'deleted', true),
    el('hr'), row(action('closeTab', 'closeTip', session.closeTab, 'deleted', true),
      action('erase', 'eraseTip', session.erase, 'deleted', true))));
}
