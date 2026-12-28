import { html, table } from './html.mjs'
import { canonical, learningObject } from './interval.mjs'
import { fill, languageFor } from './strings.mjs'

export function controlNotice({ requested, lang, ui }) {
  return requested.toLowerCase() !== lang.toLowerCase()
    && html`<small class="ok-note" data-fallback="true" lang="${lang}" dir="ltr">${fill(ui.controls, { requested, lang })}</small>`
}

function machineDraft(field) {
  return field.method?.startsWith('machine') && field.review !== 'approved'
}

function notice(field, { ui, lang, disclosed }) {
  const machine = machineDraft(field) && !disclosed?.has(field)
  return (field.fallback || machine) && html` <small class="ok-note" lang="${lang}" dir="ltr"
    ${field.fallback && html`data-fallback="true"`}>${[
    field.fallback && fill(ui.fallback, field), machine && ui.machine,
  ].filter(Boolean).join(' · ')}</small>`
}

function field(value, strings) {
  if (typeof value?.text !== 'string') throw new TypeError('Expected resolved text')
  return html`<bdi lang="${value.lang}" dir="${value.dir}">${value.text}</bdi>${notice(value, strings)}`
}

function destination(target, anchors) {
  return html`data-passage="${canonical(target)}" ${anchors && html`id="${target}"`}`
}

function link({ catalogFile = '' }, target, returnTo, label, project = false) {
  if (catalogFile && !/^catalog\/(?:index|catalog-(?:pt-BR|ar))\.html$/.test(catalogFile)) {
    throw new TypeError('Expected a local inspection edition')
  }
  return html`<a href="${catalogFile}#${canonical(target)}" data-target="${target}" data-return="${canonical(returnTo)}"
    ${project && html`data-project`}>${label}</a>`
}

function run(item, level, strings, anchors) {
  if (typeof item === 'string') return item
  if (!item.target) return field(item, strings)
  if (!canonical(item.target).startsWith('concept:') || !canonical(item.returnTo).startsWith(level.target + '/')) {
    throw new TypeError('Expected a concept and a return anchor in this passage')
  }
  const { ui, lang } = strings
  return html`<details class="ok-term">
    <summary ${destination(item.returnTo, anchors)}>${item.text}<span class="ok-sr" lang="${lang}" dir="ltr">
      · ${ui.definition} · ${item.domains.map(domain => field(domain, strings))}
      ${item.occurrence && fill(ui.occurrence, item.occurrence)}
    </span></summary>
    <div lang="${lang}" dir="ltr">${field(item.definition, strings)}
      ${link(strings, item.target, item.returnTo, html`${ui.goDeeper} ${field(item.label, strings)}`)}
    </div>
  </details>`
}

function passage(level, strings, anchors) {
  return html`<section>
    <h3 ${destination(level.target, anchors)} tabindex="-1" lang="${level.label.lang}" dir="${level.label.dir}">${field(level.label, strings)}</h3>
    <div class="ok-prompt" lang="${level.lang}" dir="${level.dir}">${level.body.map(
      item => run(item, level, strings, anchors)
    )}${notice(level, strings)}</div>
  </section>`
}

function dataTable(rep, strings) {
  const { ui } = strings
  const columns = rep.columns.map(value => field(value, strings))
  return html`<div class="ok-data" lang="${rep.caption.lang}" dir="${rep.caption.dir}">
    ${table(field(rep.caption, strings), columns, rep.rows)}
    <details lang="${strings.lang}" dir="ltr">
      <summary>${ui.tableText}</summary>
      ${rep.rows.map((row, index) => html`<p><strong>${ui.row} ${index + 1}.</strong>
        ${row.map((value, i) => html`${columns[i]} <bdi>${value}</bdi>. `)}
      </p>`)}
    </details>
  </div>`
}

export function hints(values, { ui }) {
  return values.map((value, index) => html`<details><summary>${ui.hint} ${index + 1}</summary>
    <p>${value}</p></details>`)
}

export function projectCard(project, from, strings, anchors = false) {
  const { ui } = strings
  return html`<section class="ok-project">
    <h3 ${anchors && destination(project.id, true)} tabindex="-1">${ui.project} · ${field(project.label, strings)}</h3>
    <p lang="${project.summary.lang}" dir="${project.summary.dir}">${field(project.summary, strings)}</p>
    ${project.levels.map(level => passage(level, strings, anchors))}
    ${hints((project.details.hints || []).map(hint => field(hint, strings)), strings)}
    <p>${link(strings, project.target, from, ui.openProject, true)}</p>
  </section>`
}

// Host pages own their IDs. Only the standalone inspector emits fragment
// targets. data-passage works even with two views mounted side by side.
export function objectCard(options, { anchors = false, catalogFile } = {}) {
  const { page, objective, representation, skill, project } = learningObject(options)
  // One review notice covers the translated fields on this record. Keep
  // fallback notices at the individual fields, including mixed-language tables.
  const ownFields = [page.label, page.summary, ...page.levels.flatMap(level => [level.label, level])]
  if (representation.kind === 'table') ownFields.push(representation.caption, ...representation.columns)
  const disclosed = new Set(ownFields.filter(machineDraft))
  const strings = { ...languageFor(options.locale ?? page.label.requested), catalogFile, disclosed }
  const { ui, lang } = strings
  return html`<article class="ok-activity ok-object" lang="${lang}" dir="ltr">
    ${controlNotice(strings)}
    <header>
      <span class="ok-kicker">${ui.activity}${page.mode !== 'published' && html` · ${ui.draft}`}</span>
      ${disclosed.size > 0 && html`<small class="ok-note">${ui.machine} · ${[
        ...new Set([...disclosed].map(item => item.lang)),
      ].join(', ')}</small>`}
      <h2 ${destination(page.id, anchors)} tabindex="-1" lang="${page.label.lang}" dir="${page.label.dir}">${field(page.label, strings)}</h2>
      <p lang="${page.summary.lang}" dir="${page.summary.dir}">${field(page.summary, strings)}</p>
    </header>
    ${representation.kind === 'table' && dataTable(representation, strings)}
    ${page.levels.map(level => passage(level, strings, anchors))}
    <p class="ok-objective">
      ${skill && html`<strong>${ui.objective}</strong> ${field(skill.details.criterion, strings)} `}
      ${link(strings, objective, page.target, skill ? field(skill.label, strings) : ui.skill)}
    </p>
    ${project && projectCard(project, page.target, strings)}
  </article>`
}
