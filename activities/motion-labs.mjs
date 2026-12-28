// Internal drafts only. The ordinary guest adapter never imports this module.
import { html, insert, table } from './html.mjs'
import { hints } from './objects.mjs'
import { activityStrings } from './strings.mjs'
import { motionArt } from './motion-art.mjs'
import { motionCopy, motionCues } from './motion-copy.mjs'
import { motionModels, connectMotion } from './motion-runtime.mjs'

export const motionPaths = Object.freeze({
  timing: Object.freeze(['concept:keyframe/idea', 'concept:interpolation/idea']),
  automaton: Object.freeze(['concept:period/idea', 'concept:displacement/idea']),
})

export function motionCard({ model, locale = 'en' }, { pilot } = {}) {
  const alternate = locale === 'en' ? 'pt-BR.html' : 'index.html'
  const cues = motionCues(model, locale)
  const ui = activityStrings[locale]
  const words = motionCopy[locale]
  const copy = words[model]
  const { initial, end, step } = motionModels[model]
  const cue = cues[initial / step]
  const arrow = (amount, name, symbol) => html`<button type="button" data-step="${amount}"
    aria-label="${name}"><span aria-hidden="true">${symbol}</span></button>`
  // The host owns its routes and headings. Only the standalone document
  // supplies real pilot passages, fixed fragment IDs and alternate files.
  return html`<article class="ok-activity ok-lab motion" data-lab="${model}" data-motion="${model}"
      lang="${locale}" dir="ltr" aria-label="${copy.name}" data-revision="1" data-origin="original" data-rights="pending">
    <header>
      <span class="ok-kicker">${ui.draft} · ${copy.name}</span>
      <h2 ${pilot && html`id="${model}-model" tabindex="-1"`}>${copy.title}</h2>
      <p class="motion-lead">${copy.lead}</p>
    </header>
    <div class="motion-layout" data-simulation="${model}">
      <figure>
        ${motionArt(model, copy, cue.visual)}
        <figcaption>${copy.legend}</figcaption>
      </figure>
      <div class="motion-console">
        <div data-live-controls hidden>
          <label class="motion-scale">
            <span>${copy.field}</span>
            <strong data-reading aria-hidden="true">${cue.row[0]}</strong>
            <input data-time type="range" min="0" max="${end}" step="${step}" value="${initial}"
              autocomplete="off" aria-valuetext="${cue.row[0]}">
          </label>
          <div class="motion-actions">
            ${arrow(-step, copy.less, '−')}
            ${arrow(step, copy.more, '+')}
            <button type="button" data-run class="ok-primary" data-play="${words.play}"
              data-pause="${ui.pause}" data-replay="${ui.replay}">${words.play}</button>
            <button type="button" data-reset>${ui.reset}</button>
          </div>
          <small data-stills hidden>${words.stills}</small>
          <small data-nearest hidden>${words.nearest}</small>
        </div>
        <noscript><p class="ok-guide">${words.static}</p></noscript>
        <div class="motion-result" role="status" aria-label="${ui.result} · ${copy.name}" aria-atomic="true">
          <span data-restored hidden>${ui.restored} </span>
          <strong data-result>${cue.summary}</strong>
          <span data-current-caption>${cue.caption}</span>
        </div>
        <label class="ok-text"><input type="checkbox" data-text autocomplete="off"> ${ui.textRoute}</label>
      </div>
    </div>
    <div class="motion-notes">
      <div>
        <details data-table><summary>${ui.data}</summary>
          ${table(copy.table, copy.columns, cues.map(item => item.row), copy.columns)}
        </details>
        <details data-description><summary>${ui.long}</summary><p>${cue.visual}</p></details>
        <details data-transcript><summary>${ui.transcript}</summary>
          <ol>${cues.map(item => html`<li><strong data-summary>${item.summary}</strong>
            <span data-caption>${item.caption}</span> <span data-visual>${item.visual}</span></li>`)}</ol>
        </details>
        <details data-assumptions><summary>${ui.assumptions}</summary>
          <p>${copy.assumptions}</p><p>${copy.formula}</p>
        </details>
      </div>
      <div class="motion-prompt">
        <h3>${ui.predict}</h3><p>${copy.ask}</p>
        ${hints(copy.hints, { ui })}
        <details data-answer><summary>${ui.check}</summary>
          <p>${copy.answer}</p><p><strong>${ui.transfer}</strong> · ${copy.try}</p>
        </details>
      </div>
    </div>
    ${pilot && html`<nav class="motion-links" aria-label="${words.concepts} · ${copy.name}">
      ${motionPaths[model].map((target, i) => html`<div><a href="#${target}">${pilot[target].name}</a>
        <p>${copy.reason[i]}</p></div>`)}
    </nav>
    <div class="motion-foot">
      <a href="#${model === 'timing' ? 'automaton' : 'timing'}-model">${words.other}</a>
      <a href="${alternate}#${model}-model" hreflang="${locale === 'en' ? 'pt-BR' : 'en'}">${ui.alternate}</a>
    </div>`}
  </article>`
}

export function mountMotionLab(container, options) {
  const { model } = options
  let root = insert(container, motionCard(options))
  let session = connectMotion(root)
  return {
    setLocale(locale) {
      if (!session || !Object.hasOwn(motionCopy, locale)) return false
      const selector = 'input, button, summary'
      const index = [...root.querySelectorAll(selector)].indexOf(container.ownerDocument.activeElement)
      const next = insert(container, motionCard({ model, locale }))
      session.translate(next)
      root = next
      if (index >= 0) root.querySelectorAll(selector)[index].focus()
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
