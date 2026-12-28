// Only trusted, static templates may supply markup. All interpolated catalog
// strings, including table cells, remain text. Never put interpolations in
// tag names, script, style or event handlers.
class Fragment {
  constructor(value) { this.value = value }
  toString() { return this.value }
}

const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }

function escaped(value) {
  if (value instanceof Fragment) return value.value
  if (Array.isArray(value)) return value.map(escaped).join('')
  if (value == null || value === false) return ''
  if (typeof value !== 'string' && typeof value !== 'number') {
    throw new TypeError('Expected plain text')
  }
  return String(value).replace(/[&<>"']/g, c => entities[c])
}

export function html(parts, ...values) {
  return new Fragment(parts.reduce((str, part, i) => str + escaped(values[i - 1]) + part, ''))
}

export function insert(container, fragment) {
  if (!(fragment instanceof Fragment)) throw new TypeError('Expected a rendered activity')
  const template = container.ownerDocument.createElement('template')
  template.innerHTML = String(fragment)
  const root = template.content.firstElementChild
  container.replaceChildren(template.content)
  return root
}

export function table(caption, columns, rows, compact = null) {
  const label = i => compact && html` data-k="${compact[i]}"`
  return html`<table${compact && html` class="ok-matrix"`}>
    <caption>${caption}</caption>
    <thead><tr>${columns.map(col => html`<th scope="col">${col}</th>`)}</tr></thead>
    <tbody>${rows.map(row => html`<tr>${row.map((cell, index) => index === 0
      ? html`<th scope="row"${label(index)}><bdi>${cell}</bdi></th>`
      : html`<td${label(index)}><bdi>${cell}</bdi></td>`)}</tr>`)}</tbody>
  </table>`
}
