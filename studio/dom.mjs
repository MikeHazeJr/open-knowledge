import { hasText } from './learner.mjs';
import { languages } from './words.mjs';

// Plain DOM construction. All user and catalog strings enter as text.
export function el(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attributes)) {
    if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
    else if (value != null && value !== false) node.setAttribute(key, value === true ? '' : value);
  }
  node.append(...children.flat().filter(v => v != null && v !== false));
  return node;
}

export const button = (text, click, attrs = {}) =>
  el('button', { type: 'button', onclick: click, ...attrs }, text);
export const row = (...children) => el('div', { class: 'row' }, ...children);
export const hint = (...children) => el('p', { class: 'hint' }, ...children);
export const details = (summary, ...body) => el('details', {}, el('summary', {}, summary), ...body);
export const literal = text => el('bdi', { dir: 'auto', class: 'literal' }, text);
export const field = (label, input, hidden = false) =>
  el('label', {}, el('span', { class: hidden ? 'sr' : '' }, label), input);

export function select(items, value, attrs = {}) {
  const input = el('select', attrs);
  for (const [id, title] of items) input.append(el('option', { value: id, selected: id === value }, title));
  return input;
}

export function textBox(value, rows, attrs = {}) {
  const input = el(rows ? 'textarea' : 'input', {
    dir: 'auto', autocomplete: 'off', spellcheck: 'false', autocorrect: 'off', rows, ...attrs,
  });
  input.value = value;
  return input;
}

export function localText(field, words) {
  const text = el('bdi', { lang: field.lang, dir: field.dir }, field.text);
  return field.fallback ? [text, el('span', { class: 'fallback' },
    words.fallback + ' ', el('bdi', { lang: field.lang, dir: field.dir },
      languages.get(field.lang) ?? field.lang))] : [text];
}

export function localizedOption(option, field, words) {
  option.lang = field.lang;
  option.dir = field.dir;
  if (field.fallback) option.text += ' · ' + words.fallback + ' ' + (languages.get(field.lang) ?? field.lang);
}

// The reader keeps its own document and controls. Keep every nested dialog,
// including file confirmations, in the same tree as its invoking Studio.
export function dialogs(host) {
  return {
    popup: popup.bind(null, host),
    confirmAction(words, label, explanation, done, danger = false) {
      popup(host, words, label, el('p', {}, explanation), { accept: label, done, danger });
    },
  };
}

function popup(host, words, title, content, { accept, run, done, danger = false } = {}) {
  const feedback = el('p', { role: 'alert', class: 'warning' });
  const cancel = button(accept ? words.cancel : words.close, () => dialog.close(), { class: 'secondary' });
  const form = el('form', { autocomplete: 'off', novalidate: true, onsubmit(event) {
    event.preventDefault();
    if (!accept) return;
    const required = [...form.querySelectorAll('[required]')];
    for (const input of required) {
      if (hasText(input.value)) input.removeAttribute('aria-invalid');
      else input.setAttribute('aria-invalid', 'true');
    }
    const invalid = form.querySelector('[aria-invalid=true]');
    if (invalid) {
      feedback.textContent = words.invalid;
      invalid.focus();
      return;
    }
    try {
      run?.();
    } catch {
      feedback.textContent = words.invalid;
      feedback.scrollIntoView({ block: 'nearest' });
      return;
    }
    dialog.close('accepted');
    done?.();
  } }, el('h2', {}, title), content, accept && feedback, el('div', { class: 'row popup-actions' }, cancel,
    accept && el('button', { type: 'submit', class: danger ? 'danger' : 'primary' }, accept)));
  const dialog = el('dialog', { class: 'popup', 'aria-label': title, onclose: () => dialog.remove() }, form);
  host.append(dialog);
  dialog.showModal();
  return dialog;
}
