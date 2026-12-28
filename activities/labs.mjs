// The two original lessons are for internal inspection only. The guest
// renderer in index.mjs never imports these drafts.
import { html, insert, table } from './html.mjs'
import { windowExample } from './interval.mjs'
import { observationLesson } from './interval-lesson.mjs'
import { stringLesson } from './string-lesson.mjs'
import { hints } from './objects.mjs'
import { fill, languageFor } from './strings.mjs'
import { leafPair, modelFigure } from './figures.mjs'
import { connectPlayer } from './player.mjs'
import { controls, connectLesson, numberText, possibleDays, simulationView } from './simulations.mjs'

export function lesson(model, lang) {
  if (model === 'interval') return observationLesson[lang]
  if (model === 'string') return stringLesson[lang]
  throw new RangeError('Unknown example lesson')
}

// Local inspection fragments stay separate from catalog routes. Embedded
// views leave anchor names and the current location to the host.
function anchor(prefix, part) {
  return prefix && html`id="${prefix}-${part}" tabindex="-1"`
}

function player(model, copy, { lang, ui, prefix }) {
  const { chapters } = copy
  return html`<section class="ok-player" lang="${lang}" data-player="" aria-label="${copy.chapterTitle}"
      data-asset="${model}-chapters" data-origin="original" data-rights="pending" data-revision="1">
    <h3 ${anchor(prefix, 'chapters')}>${copy.chapterTitle}</h3>
    <div data-player-controls hidden>
      <div class="ok-buttons" role="group" aria-label="${ui.chapters}">
        ${chapters.map((chapter, i) => html`<button type="button" data-chapter>${i + 1}. ${chapter.title}</button>`)}
      </div>
      <div class="ok-play">
        <button type="button" class="ok-primary" data-play data-start="${ui.play}" data-playing="${ui.pause}"
          data-paused="${ui.resume}" data-done="${ui.replay}">${ui.play}</button>
        <label hidden><input type="checkbox" data-narrate autocomplete="off"> ${ui.narration}</label>
        <small data-voice-missing hidden>${ui.voiceMissing}</small>
        <small data-voice-failed role="status" hidden>${ui.voiceFailed}</small>
      </div>
    </div>
    <div data-captions role="group" aria-label="${ui.captions}" aria-atomic="true">
      ${chapters.map((chapter, i) => {
        const scene = chapter.scene === 'plant'
          ? leafPair(chapter.alt, copy.day, chapter.visual)
          : modelFigure(model, copy.diagram, simulationView(model, chapter.settings, lang), true)
        // Silent captions run at no more than two words per second. Local
        // narration advances on sentence completion, not on a fixed timer.
        const duration = Math.max(6500, chapter.caption.split(/\s+/).length * 500)
        return html`<figure data-frame data-duration="${duration}">
          ${scene}
          <figcaption>
            <span class="ok-kicker">${i + 1} / ${chapters.length} · ${chapter.title}</span>
            <span class="ok-sr">${ui.caption}. </span><span data-caption>${chapter.caption}</span>
            <span class="ok-scene">${chapter.visual}</span>
          </figcaption>
        </figure>`
      })}
    </div>
    <details data-transcript>
      <summary>${ui.transcript}</summary>
      <ol>${chapters.map(chapter => html`<li>
        <strong>${chapter.title}</strong>
        <p>${chapter.caption}</p><p class="ok-scene">${chapter.visual}</p>
      </li>`)}</ol>
    </details>
  </section>`
}

function exercise(kind, copy, { ui, prefix }) {
  const task = copy[kind]
  return html`<section class="ok-check" data-exercise="${kind}">
    <h3 ${anchor(prefix, kind)}>${ui[kind]}</h3>
    <p>${task.question}</p>
    <p class="ok-guide">${ui.instructions}</p>
    ${task.answers.map(([answer, feedback]) => html`<details>
      <summary>${answer}</summary><p><span class="ok-sr">${ui.feedback}. </span>${feedback}</p>
    </details>`)}
  </section>`
}

export function settingText(value, unit, copy, lang) {
  if (typeof value === 'string') return copy.controls[value]
  return numberText(value, lang) + (unit ? ' ' + unit : '')
}

export function inputChoices(model, copy, { lang, ui }) {
  return html`<div class="ok-ranges" data-ranges>
    ${ui.inputChoices}
    <ul>${controls[model].map(({ key, values, unit }) => html`<li>
      <strong>${copy.controls[key]}</strong> · ${values.map(v => settingText(v, unit, copy, lang)).join(' · ')}
    </li>`)}</ul>
  </div>`
}

export function resultTable(caption, copy, rows) {
  const compact = copy.columnShort || [copy.columns[0], 'λ (m)', 'f (Hz)', 'P (ms)']
  const columns = copy.columns.map((text, i) => {
    if (!copy.columnKey || !i) return text
    return html`<span class="ok-wide-label">${text}</span><span class="ok-short" aria-hidden="true">${compact[i]}</span>`
  })
  return table(caption, columns, rows, compact)
}

function input({ key, initial, unit, values }, copy, lang) {
  if (typeof initial === 'string') {
    // Full text choices must wrap even at large text sizes. A narrow native
    // select can otherwise clip longer translated choices.
    return html`<fieldset class="ok-options" data-input="${key}">
      <legend>${copy.controls[key]}</legend>
      ${values.map(v => html`<label><input type="radio" value="${v}" autocomplete="off"
        ${v === initial && html`checked`}>${copy.controls[v]}</label>`)}
    </fieldset>`
  }
  return html`<label>${copy.controls[key]}
    <select data-input="${key}" autocomplete="off">
      ${values.map(v => html`<option value="${v}" ${v === initial && html`selected`}>${settingText(v, unit, copy, lang)}</option>`)}
    </select>
  </label>`
}

function simulation(model, copy, { lang, ui, prefix }, dataLink) {
  const initial = simulationView(model, {}, lang)
  const fields = controls[model]
  const main = model === 'string' ? [fields[0], fields[3]] : fields
  const value = name => html`<span data-value="${name}">${initial.values[name]}</span>`
  const caption = html`<span class="ok-sr">${ui.data}. </span>${copy.table}${model === 'interval' && html` ${value('day')}`}`
  return html`<section class="ok-model" lang="${lang}" data-simulation="${model}" aria-label="${copy.title}">
    <h3 ${anchor(prefix, 'model')}>${ui.model} · ${model === 'interval' ? ui.timeline : ui.string}</h3>
    <p>${copy.try}</p>
    ${dataLink && html`<noscript><p><a href="${dataLink}#${model}">${ui.noScript}</a></p></noscript>`}
    <div class="ok-lab-grid">
      <fieldset data-live-controls hidden>
        <legend>${ui.parameters}</legend>
        ${main.map(field => input(field, copy, lang))}
        ${model === 'string' && html`<details class="ok-adjust">
          <summary>${copy.more}</summary>
          ${fields.slice(1, 3).map(field => input(field, copy, lang))}
        </details>`}
        <button type="button" data-reset>${ui.reset}</button>
      </fieldset>
      <div>
        <div class="ok-result" role="status" aria-label="${ui.result}" aria-atomic="true">
          <span data-restored hidden>${ui.restored} </span>
          <span class="ok-setting">${value('settings')}</span>
          <strong>${value('bounds')}</strong>
          ${model === 'string' && value('effect')}
          ${value('reason')}
        </div>
        <figure>
          ${modelFigure(model, copy.diagram, initial)}
          <figcaption>${copy.legend}</figcaption>
        </figure>
        <details data-description>
          <summary>${ui.long}</summary>
          <p>${value('description')}</p>
        </details>
      </div>
    </div>
    ${copy.columnKey && html`<p class="ok-small-key">${copy.columnKey}</p>`}
    ${resultTable(caption, copy, initial.rows)}
    <details data-assumptions>
      <summary>${ui.assumptions}</summary>
      <p>${copy.assumptions}</p>
      <p>${copy.instructions}</p>
      ${inputChoices(model, copy, { lang, ui })}
      <p>${copy.manual}</p>
    </details>
    ${copy.practice && html`<fieldset class="ok-practice" data-practice hidden>
      <legend>${copy.practice.title}</legend>
      <p>${copy.practice.instruction}</p>
      <div>
        ${copy.practice.labels.map(label => html`<label>${label}
          <select autocomplete="off">
            <option value="">—</option>
            ${possibleDays.map(day => html`<option value="${day}">${numberText(day, lang)}</option>`)}
          </select>
        </label>`)}
        <button type="button">${copy.practice.action}</button>
      </div>
      <p role="status" aria-label="${ui.feedback}" aria-atomic="true"></p>
    </fieldset>`}
    ${dataLink && html`<p><a href="${dataLink}#${model}">${ui.allData} · ${copy.title}</a></p>`}
  </section>`
}

export function labCard({ model, locale, example }, { dataLink, alternate } = {}) {
  const pair = model === 'interval' && windowExample(example)
  if (dataLink && !/^data-(?:en|pt-BR|ar)\.html$/.test(dataLink)) throw new TypeError('Expected local data')
  const prefix = dataLink ? model : null
  const strings = { ...languageFor(locale ?? example?.table?.label?.requested), prefix }
  const { ui, lang, requested } = strings
  const copy = lesson(model, lang)
  return html`<article class="ok-activity ok-lab" lang="${lang}" dir="ltr" data-lab="${model}">
    ${requested.toLowerCase() !== lang.toLowerCase()
      && html`<small class="ok-note" data-fallback="true">${fill(ui.lessonFallback, strings)}</small>`}
    <header>
      <span class="ok-kicker">${ui.draft} · ${model === 'interval' ? ui.timeline : ui.string}</span>
      <h2>${copy.title}</h2>
      <p class="ok-lead">${copy.lead}</p>
      ${pair && html`<details data-notebook>
        <summary>${copy.observations.title}</summary>
        <p>${copy.observations.notes}</p>
        ${table(copy.observations.caption, copy.observations.columns, pair[1].representation.rows)}
        <p>${copy.observations.prompt}</p>
      </details>`}
      <p><strong>${ui.objective}.</strong> ${copy.goal}</p>
      <label class="ok-text"><input type="checkbox" data-text autocomplete="off"> ${ui.textRoute}</label>
    </header>
    ${prefix && html`<nav class="ok-index" aria-label="${copy.title}">
      ${['model', 'chapters', 'predict', 'worked', 'explain'].map(key =>
        html`<a href="#${prefix}-${key}">${ui[key]}</a>`)}
      ${alternate}
    </nav>`}
    ${simulation(model, copy, strings, dataLink)}
    ${player(model, copy, strings)}
    <div class="ok-pair">
      ${exercise('recall', copy, strings)}
      ${exercise('predict', copy, strings)}
    </div>
    <div class="ok-pair">
      <section>
        <h3 ${anchor(prefix, 'worked')}>${ui.worked}</h3>
        <p>${copy.example}</p>
        ${hints(copy.hints, strings)}
        <details data-solution>
          <summary>${ui.solution}</summary>
          <ol>${copy.worked.map(step => html`<li>${step}</li>`)}</ol>
        </details>
      </section>
      ${exercise('compare', copy, strings)}
    </div>
    <section class="ok-project">
      <h3 ${anchor(prefix, 'explain')}>${ui.explain}</h3>
      <p>${copy.explain}</p>
      <details><summary>${ui.check}</summary><p>${copy.rubric}</p></details>
      ${[copy.project, copy.size].filter(Boolean).map(task => html`<details data-variant>
        <summary>${task.title}</summary>
        <p>${task.prompt}</p>
        ${task.hints && hints(task.hints, strings)}
        <details><summary>${ui.check}</summary><p>${task.feedback}</p></details>
      </details>`)}
      <h3>${ui.transfer}</h3>
      <p>${copy.transfer}</p>
      <details><summary>${ui.check}</summary><p>${copy.transferAnswer}</p></details>
    </section>
    <p class="ok-guide">${ui.original}</p>
  </article>`
}

export function mountExampleLab(container, options) {
  const { model } = options
  let root = insert(container, labCard(options))
  let session = connectLesson(root, connectPlayer)
  return {
    setLocale(locale, example) {
      if (!session || !['en', 'pt-BR'].includes(locale)) return false
      if (model === 'interval' && example?.table?.label?.requested !== locale) return false
      // Validate the new pages before disturbing the current lesson.
      const fragment = labCard({ model, locale, example })
      const controls = 'select, input, button, summary'
      const index = [...root.querySelectorAll(controls)].indexOf(container.ownerDocument.activeElement)
      const next = insert(container, fragment)
      session.translate(next)
      root = next
      if (index >= 0) root.querySelectorAll(controls)[index]?.focus()
      return true
    },
    destroy() {
      session?.destroy()
      session = null
      root?.remove()
      root = null
    },
  }
}
