// One browser profile can explicitly attach one local copy at this origin.
// The catalog has no reference to the session or its storage key.
import { change, empty, now, requireValid, restore, serialize } from './learner.mjs';
import { markdown, parseMarkdown, updatePages } from './notebook.mjs';

export const storageKey = 'open-knowledge.studio.preview';
const blank = () => ({ learner: empty(), pages: [] });

export function readFile(kind, bytes) {
  try {
    const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
    if (kind === 'learner') return restore(text);
    if (kind === 'pages') return parseMarkdown(text);
  } catch {
    // A parser diagnostic can include file contents.
  }
  throw new Error('Invalid private file');
}

// Store the two independent text files in a single atomic browser write.
// The pair is a storage implementation detail. Only the individual files travel.
function unpack(raw) {
  const pair = JSON.parse(raw);
  requireValid(Array.isArray(pair) && pair.length === 2 && pair.every(s => typeof s === 'string'));
  return { learner: restore(pair[0]), pages: parseMarkdown(pair[1]) };
}

export function createSession({ storage = () => window.localStorage, clock = now } = {}) {
  let data = blank();
  let baseline = null;
  let issue = '';
  let recording = false; // Never inherit consent from an import or a shared device.

  function detach(reason) {
    recording = false;
    baseline = null;
    issue = reason;
    return false;
  }

  function persist() {
    try {
      const store = storage();
      // Never silently overwrite a damaged, changed or externally erased copy.
      if (store.getItem(storageKey) !== baseline) return detach('changed');
      const raw = JSON.stringify([serialize(data.learner), markdown(data.pages)]);
      store.setItem(storageKey, raw);
      if (store.getItem(storageKey) !== raw) return detach('writeFailed');
      baseline = raw;
      issue = '';
      return true;
    } catch {
      return detach('writeFailed');
    }
  }

  function commit(next) {
    data = next;
    if (baseline !== null) persist();
  }

  function dispatch(action) {
    if (action.type === 'visit' && !recording) return;
    const learner = change(data.learner, { ...action, at: clock() });
    if (action.type === 'record') recording = learner.recordHistory;
    commit({ ...data, learner });
  }

  function removeCopy() {
    detach('');
    try {
      const store = storage();
      store.removeItem(storageKey);
      if (store.getItem(storageKey) === null) return true;
    } catch {
      // Do not report successful browser deletion if it cannot be confirmed.
    }
    return detach('removeFailed');
  }

  const status = () => ({ recording, attached: baseline !== null, issue });
  return {
    status,
    snapshot: () => ({ ...structuredClone(data), ...status() }),
    dispatch,
    edit(index, page) {
      commit({ ...data, pages: updatePages(data.pages, index, page, clock()) });
    },
    exportFile(kind) {
      if (kind === 'learner') return serialize(data.learner);
      if (kind === 'pages') return markdown(data.pages);
      throw new Error('Unknown file');
    },
    importFile(kind, bytes) {
      const parsed = readFile(kind, bytes); // Validate before mutating either component.
      if (kind === 'learner') recording = false;
      commit({ ...data, [kind]: parsed });
    },
    saveCopy: persist,
    openCopy() {
      let raw;
      try {
        raw = storage().getItem(storageKey);
      } catch {
        return detach('readFailed');
      }
      if (raw === null) return detach('missing');
      try {
        const parsed = unpack(raw);
        data = parsed;
        baseline = raw;
        issue = '';
        recording = false;
        return true;
      } catch {
        return detach('corrupt');
      }
    },
    recoveryText() {
      try {
        return storage().getItem(storageKey);
      } catch {
        return null;
      }
    },
    externalChange() {
      if (baseline === null) return;
      try {
        if (storage().getItem(storageKey) === baseline) return;
      } catch {
        // The last durable copy can no longer be verified.
      }
      detach('changed');
    },
    closeTab() {
      data = blank();
      detach('');
    },
    removeCopy,
    erase() {
      data = blank();
      return removeCopy() || detach('eraseFailed');
    },
  };
}
