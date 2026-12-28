// The shape comes directly from schemas/learner.schema.json at build time.
// Additional invariants mirror knowledge.learner and knowledge.formats.
import shape from './dist/learner.cjs';

export const isTarget = value => shape.target(value);

export function requireValid(condition) {
  if (!condition) throw new Error('Invalid private data');
}

export function hasText(value) {
  return typeof value === 'string' && !/[\uD800-\uDFFF]/u.test(value)
    && /[\p{L}\p{N}\p{P}\p{S}]/u.test(value.replace(/[\u115f\u1160\u2800\u3164\uffa0]/gu, ''));
}

export function instant(value) {
  return shape.instant(value) && !value.startsWith('0000') && Number.isFinite(Date.parse(value))
    && new Date(value).toISOString() === value.slice(0, -1) + '.000Z';
}

export const now = () => new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');

export function empty() {
  return {
    format: 'open-knowledge.learner/1', recordHistory: false,
    visits: [], bookmarks: [], selfReports: [], demonstrations: [],
  };
}

export function validate(state) {
  requireValid(shape.learner(state));
  for (const key of ['visits', 'selfReports', 'demonstrations']) {
    for (const event of state[key]) {
      requireValid(instant(event.at));
      for (const field of ['reflection', 'criterion', 'evidence']) {
        if (Object.hasOwn(event, field)) requireValid(hasText(event[field]));
      }
    }
  }
  return state;
}

// In valid JSON every colon outside a string introduces one object member.
// Count those before JSON.parse can silently collapse repeated, even escaped,
// keys. The validated, flat v1 arrays make the surviving count unambiguous.
function keyCount(text) {
  let quoted = false;
  let count = 0;
  for (let i = 0; i < text.length; i++) {
    if (quoted && text[i] === '\\') i++;
    else if (text[i] === '"') quoted = !quoted;
    else if (!quoted && text[i] === ':') count++;
  }
  return count;
}

export function restore(text) {
  try {
    requireValid(typeof text === 'string');
    const state = validate(JSON.parse(text));
    let count = Object.keys(state).length;
    for (const key of ['visits', 'selfReports', 'demonstrations']) {
      for (const event of state[key]) count += Object.keys(event).length;
    }
    requireValid(count === keyCount(text));
    return state;
  } catch {
    throw new Error('Invalid private data');
  }
}

export function serialize(state) {
  validate(state);
  // Same compact UTF-8 JSON, sorted object keys, original array order and LF.
  return JSON.stringify(state, (_, value) => {
    if (!value || typeof value !== 'object' || Array.isArray(value)) return value;
    return Object.fromEntries(Object.keys(value).sort().map(key => [key, value[key]]));
  }) + '\n';
}

// Pure transitions. A visit has no code path to create a reflection or evidence.
export function change(state, action) {
  validate(state);
  const { target, at } = action;
  switch (action.type) {
    case 'record':
      return validate({ ...state, recordHistory: action.enabled });
    case 'visit':
      return !state.recordHistory ? state
        : validate({ ...state, visits: [...state.visits, { target, at }] });
    case 'forget': {
      requireValid(target === undefined || isTarget(target));
      const visits = target === undefined ? [] : state.visits.filter(event =>
        event.target !== target && !event.target.startsWith(target + '/'));
      return { ...state, visits };
    }
    case 'bookmark':
      if (state.bookmarks.includes(target)) return state;
      return validate({ ...state, bookmarks: [...state.bookmarks, target] });
    case 'reflect':
      return validate({ ...state, selfReports: [
        ...state.selfReports, { target, at, reflection: action.reflection },
      ] });
    case 'demonstrate': {
      const { activity, criterion, evidence } = action;
      return validate({ ...state, demonstrations: [
        ...state.demonstrations, { target, at, activity, criterion, evidence },
      ] });
    }
    case 'delete': {
      const { group, index } = action;
      requireValid(['bookmarks', 'selfReports', 'demonstrations', 'visits'].includes(group)
        && Number.isInteger(index) && index >= 0 && index < state[group].length);
      return { ...state, [group]: state[group].filter((_, i) => i !== index) };
    }
    default:
      throw new Error('Invalid private action');
  }
}

export function resume(state) {
  return validate(state).visits.at(-1)?.target ?? null;
}
