// Separate editable Markdown documents, never extra learner properties or
// disguised self-reports. Literal indented text keeps user headings and links inert.
import { hasText, instant, isTarget, requireValid } from './learner.mjs';

export const templates = ['open', 'interval', 'roots'];
const fields = {
  note: ['question', 'hypothesis', 'notes', 'sources', 'artifact'],
  collection: ['notes'],
  project: ['template', 'stage', 'question', 'hypothesis', 'notes', 'sources', 'artifact'],
};

export function newPage(kind, targets = []) {
  requireValid(Object.hasOwn(fields, kind));
  const page = { kind, title: '', targets: [...targets] };
  for (const field of fields[kind]) page[field] = field === 'template' ? 'open' : '';
  return page;
}

function keys(kind) {
  requireValid(Object.hasOwn(fields, kind));
  return ['title', 'at', 'targets', ...fields[kind]];
}

function check(page) {
  const names = keys(page.kind);
  requireValid(Object.keys(page).length === names.length + 1 && hasText(page.title)
    && !page.title.includes('\n') && instant(page.at) && Array.isArray(page.targets)
    && new Set(page.targets).size === page.targets.length && page.targets.every(isTarget));
  for (const key of names) {
    if (key === 'targets') continue;
    requireValid(typeof page[key] === 'string' && !/[\r\uD800-\uDFFF]/u.test(page[key]));
  }
  if (page.kind === 'project') requireValid(templates.includes(page.template));
}

export function updatePages(pages, index, page, at) {
  requireValid(index === undefined || (Number.isInteger(index) && index >= 0 && index < pages.length));
  const next = pages.filter((_, i) => i !== index);
  if (page) {
    const updated = { ...page, targets: [...page.targets], at };
    check(updated);
    next.push(updated);
  }
  return next;
}

const heading = '# Open Knowledge';

export function markdown(pages) {
  const lines = [heading];
  for (const page of pages) {
    check(page);
    lines.push('', '## ' + page.kind);
    for (const key of keys(page.kind)) {
      const value = key === 'targets' ? page.targets.join('\n') : page[key];
      lines.push('', '### ' + key);
      for (const line of value.split('\n')) lines.push('    ' + line);
    }
  }
  return lines.join('\n') + '\n';
}

export function parseMarkdown(raw) {
  const lines = raw.replaceAll('\r\n', '\n').split('\n');
  requireValid(lines[0] === heading && lines.at(-1) === '');
  const pages = [];
  let i = 1;
  while (i < lines.length - 1) {
    requireValid(lines[i++] === '' && lines[i]?.startsWith('## '));
    const page = { kind: lines[i++].slice(3) };
    for (const key of keys(page.kind)) {
      requireValid(lines[i++] === '' && lines[i++] === '### ' + key);
      const parts = [];
      while (lines[i]?.startsWith('    ')) parts.push(lines[i++].slice(4));
      requireValid(parts.length > 0);
      page[key] = key === 'targets' ? (parts[0] || parts.length > 1 ? parts : []) : parts.join('\n');
    }
    check(page);
    pages.push(page);
  }
  return pages;
}
