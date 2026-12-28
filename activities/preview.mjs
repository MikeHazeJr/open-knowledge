// Internal static host. Run through python3 -m activities.preview.
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { gzipSync } from 'node:zlib'
import { html } from './html.mjs'
import { labCard, lesson, settingText, resultTable, inputChoices } from './labs.mjs'
import { objectCard, projectCard, controlNotice } from './objects.mjs'
import { leafPair } from './figures.mjs'
import { controls, simulationView } from './simulations.mjs'
import { languageFor } from './strings.mjs'

const asset = path => readFileSync(new URL(path, import.meta.url), 'utf8')
const style = (asset('activities.css') + asset('preview.css')).replace(/^ +/gm, '')
// Only fixed import-free code goes inside the module. No catalog fields are
// serialized into scripts. The same functions back the browser mount.
const script = (asset('simulations.mjs') + asset('player.mjs') + asset('preview-controls.mjs'))
  .replace(/^ +/gm, '')
if (/<\/script/i.test(script) || /<\/style/i.test(style)) throw new Error('Unexpected embedded closing tag')
const hash = value => createHash('sha256').update(value).digest('base64')
const editions = {
  en: ['index.html', 'English', 'ltr'],
  'pt-BR': ['pt-BR.html', 'Português do Brasil', 'ltr'],
  ar: ['ar.html', 'العربية', 'rtl'],
}
const paired = { en: 'pt-BR', 'pt-BR': 'en' }

function shell(locale, title, body, interactive, companion = '') {
  const { lang } = languageFor(locale)
  const rules = "default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'sha256-" + hash(style) + "'"
    + (interactive ? "; script-src 'sha256-" + hash(script) + "'" : '')
  const start = html`<!doctype html>
<html lang="${locale}" dir="${editions[locale][2]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="${rules}">
<title lang="${lang}">Open Knowledge · ${title}</title>`
  return String(start) + '<style>' + style + '</style></head><body>' + String(body) + companion
    + (interactive ? '<script type="module">' + script + '</script>' : '') + '</body></html>\n'
}

function languages({ requested, lang, ui }, target = '', data = false) {
  const contexts = {
    'learning-object:two-notes/reason': ui.notes, 'learning-object:two-checks/predict': ui.checks,
    'learning-object:seedling-stages/compare': ui.seedling, 'project:leaf-story': ui.project,
    interval: ui.timeline, string: ui.string, sources: ui.sources,
  }
  const label = target ? ui.language + ' · ' + contexts[target] : ui.language
  return html`<nav class="ok-languages" lang="${lang}" dir="ltr" aria-label="${label}"
    ${target && !data && html`data-section="${target}"`}>
    ${Object.entries(editions).map(([tag, [filename, name, dir]]) => {
      const href = (data ? 'data-' + tag + '.html' : filename) + (target ? '#' + target : '')
      return html`<a href="${href}" lang="${tag}" hreflang="${tag}" dir="${dir}"
        ${requested === tag && html`aria-current="page"`} ${!target && !data && html`data-switch`}>${name}</a>`
    })}
  </nav>`
}

function top(strings, data = false) {
  const [, name, dir] = editions[strings.requested]
  return html`<a class="ok-skip" href="#activities">${strings.ui.jump}</a>
    <header class="ok-top" id="top" tabindex="-1">
      <div class="ok-brand" lang="en" dir="ltr">Open Knowledge</div>
      <p data-current-language>${strings.ui.currentLanguage} · <bdi lang="${strings.requested}" dir="${dir}">${name}</bdi>
        ${strings.requested === 'ar' && html` · ${strings.ui.testEdition}`}</p>
      ${languages(strings, '', data)}
      ${!data && strings.requested === strings.lang && html`<p id="fresh-copy" class="ok-note" hidden>${strings.ui.freshLanguage}</p>`}
      ${controlNotice(strings)}
    </header>`
}

function navigation(strings, target) {
  return html`<div class="ok-nav">
    <a href="#top">${strings.ui.back}</a>
    ${target !== 'sources' && html`<a href="#sources">${strings.ui.sources}</a>`}
    ${languages(strings, target)}
  </div>`
}

function workshop(locale, { example, catalogFile, sources }) {
  const strings = { ...languageFor(locale), catalogFile }
  const { lang, ui } = strings
  const { notes, table: checks, stages, skill, project } = example
  const plant = lesson('interval', lang)
  const dataLink = 'data-' + locale + '.html'
  function links(model) {
    const tag = paired[locale]
    const alternate = tag && html`<a href="${editions[tag][0]}#${model}-model" hreflang="${tag}">${ui.alternate}</a>`
    return { dataLink, alternate }
  }
  const body = html`<div class="ok-activity ok-shell" lang="${lang}" dir="ltr">
    ${top(strings)}
    <main id="activities" tabindex="-1">
      <div class="ok-intro">
        <div>
          <span class="ok-kicker">${ui.lab} · ${ui.preview}</span>
          <h1>${ui.pageTitle}</h1>
          <p>${ui.lead}</p>
          <nav class="ok-choices" aria-label="${ui.labIndex}">
            <a href="#interval">${ui.timeline}</a>
            <a href="#string">${ui.string}</a>
          </nav>
        </div>
        <figure>
          ${leafPair(plant.chapters[0].alt, plant.day, plant.chapters[0].visual)}
          <figcaption>${plant.chapters[0].visual}</figcaption>
        </figure>
      </div>
      <nav class="ok-index" aria-label="${ui.within}">
        <a href="#${notes.target}">${ui.notes}</a><a href="#${checks.target}">${ui.checks}</a>
        <a href="#${stages.target}">${ui.seedling}</a><a href="#${project.id}">${ui.project}</a>
        <a href="${dataLink}">${ui.allData}</a><a href="#sources">${ui.sources}</a>
      </nav>
      <section class="ok-book" id="interval" tabindex="-1">
        ${labCard({ model: 'interval', locale, example }, links('interval'))}
        ${navigation(strings, 'interval')}
      </section>
      <section class="ok-book" id="string" tabindex="-1">
        ${labCard({ model: 'string', locale }, links('string'))}
        ${navigation(strings, 'string')}
      </section>
      <section class="ok-records">
        <h2>${ui.examples}</h2>
        <p>${ui.partial}</p>
        <div class="ok-record-pair">
          ${[notes, checks, stages].map(page => html`<div class="ok-record">
            ${objectCard({ page, skill, locale }, { anchors: true, catalogFile })}
            <a href="${catalogFile}#${page.target}">${ui.depth}</a>
            ${languages(strings, page.target)}
          </div>`)}
        </div>
      </section>
      <section class="ok-record">
        ${projectCard(project, checks.target, strings, true)}
        ${navigation(strings, project.id)}
      </section>
    </main>
    <footer id="sources" tabindex="-1">
      <h2>${ui.sources}</h2>
      <p>${ui.original}</p>
      <p><a href="${catalogFile}">${ui.catalog}</a></p>
      <p>${ui.connection}</p>
      <h3>${ui.evidence}</h3>
      <ul>${sources.map(source => {
        const link = source.links.find(edge => edge.type === 'evidence' && edge.to === source.id)
        return html`<li lang="${source.label.lang}" dir="${source.label.dir}">
          <a href="${catalogFile}#${source.id}">${source.label.text}</a>
          · ${source.details.publisher} · ${source.details.issued}
          <p>${link.locator}. <bdi lang="${link.why.lang}" dir="${link.why.dir}">${link.why.text}</bdi></p>
        </li>`
      })}</ul>
      <h3>${ui.reading}</h3>
      <ul>
        <li><a lang="en" href="https://openstax.org/books/university-physics-volume-1/pages/16-key-equations">OpenStax · University Physics, Volume 1 · Chapter 16, Key equations</a>
          <p>${ui.stringReference}</p></li>
        <li><a lang="en" href="https://www.phys.unsw.edu.au/jw/strings.html">UNSW · Strings, standing waves and harmonics · Harmonics and modes</a>
          <p>${ui.modesReference}</p></li>
      </ul>
      ${navigation(strings, 'sources')}
    </footer>
  </div>`
  return String(body).replace(/\n +/g, '\n')
}

function resultIndex(model, copy, lang) {
  if (model !== 'string') return
  const [length, tension] = controls.string
  return html`<details class="ok-directory">
    <summary id="settings">${copy.controls.length} · ${copy.controls.tension}</summary>
    ${length.values.map(metres => html`<div class="ok-choices">
      <strong>${settingText(metres, length.unit, copy, lang)}</strong>
      ${tension.values.map(force => html`<a href="#values-${metres * 100}-${force}">
        ${settingText(force, tension.unit, copy, lang)}
      </a>`)}
    </div>`)}
  </details>`
}

function dataEdition(locale) {
  const strings = languageFor(locale)
  const { lang, ui } = strings
  const home = editions[locale][0]
  const body = html`<div class="ok-activity ok-shell" lang="${lang}" dir="ltr">
    ${top(strings, true)}
    <main id="activities" tabindex="-1">
      <span class="ok-kicker">${ui.preview}</span>
      <h1>${ui.allData}</h1>
      <nav class="ok-index" aria-label="${ui.within}">
        <a href="${home}">${ui.back}</a>
        <a href="#interval">${ui.timeline}</a><a href="#string">${ui.string}</a>
      </nav>
      ${['interval', 'string'].map(model => {
        const copy = lesson(model, lang)
        // The final field selects a row within each table. Enumerate every
        // combination of the remaining fields in the same order as the UI.
        const settings = controls[model].slice(0, -1)
        const combinations = settings.reduce((rows, field) =>
          rows.flatMap(row => field.values.map(value => ({ ...row, [field.key]: value }))), [{}])
        return html`<section id="${model}" class="ok-book" tabindex="-1">
          <h2>${copy.title}</h2>
          <p>${copy.assumptions}</p>
          ${inputChoices(model, copy, strings)}
          <p>${copy.manual}</p>
          ${copy.columnKey && html`<p class="ok-small-key">${copy.columnKey}</p>`}
          <p><a href="${home}#${model}-model">${ui.back} · ${copy.title}</a></p>
          ${languages(strings, model, true)}
          ${resultIndex(model, copy, lang)}
          ${combinations.map(values => {
            const caption = settings.map(({ key, unit }) =>
              copy.controls[key] + ' ' + settingText(values[key], unit, copy, lang)
            ).join(' · ')
            const result = resultTable(caption, copy, simulationView(model, values, lang).rows)
            if (model !== 'string') return result
            const densities = controls.string[2].values
            return html`
              ${values.density === densities[0] && html`<h3 id="values-${values.length * 100}-${values.tension}" tabindex="-1">
                ${settingText(values.length, 'm', copy, lang)} · ${settingText(values.tension, 'N', copy, lang)}
              </h3>`}
              ${result}
              ${values.density === densities.at(-1) && html`<p><a href="#settings">${copy.controls.length} · ${copy.controls.tension}</a></p>`}
            `
          })}
          <a href="#top">${ui.allData}</a>
        </section>`
      })}
    </main>
    <footer>${ui.original}</footer>
  </div>`
  return shell(locale, ui.allData, body, false)
}

const pages = JSON.parse(readFileSync(0, 'utf8'))
const files = {}
const workshops = Object.fromEntries(Object.keys(editions).map(locale => [locale, workshop(locale, pages[locale])]))
for (const [locale, [filename]] of Object.entries(editions)) {
  // Bundle the exact other launch edition as inert markup. No request,
  // learner state or executable code is needed to supply the translation.
  const other = paired[locale]
  const companion = other ? html`<template data-edition="${other}">${gzipSync(workshops[other], { level: 9 }).toString('base64')}</template>` : ''
  files[filename] = shell(locale, languageFor(locale).ui.pageTitle, workshops[locale], true, companion)
  files['data-' + locale + '.html'] = dataEdition(locale)
}
process.stdout.write(JSON.stringify(files))
