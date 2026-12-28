// Internal static host. Run through python3 -m activities.motion.
import { readFileSync } from 'node:fs'
import { editions, inspection, paired } from './inspection.mjs'
import { html } from './html.mjs'
import { motionCard, motionPaths } from './motion-labs.mjs'
import { motionCopy } from './motion-copy.mjs'
import { activityStrings } from './strings.mjs'

const shell = inspection(['activities.css', 'preview.css', 'motion.css'],
  ['motion-runtime.mjs'], 'connectMotion')
const languages = Object.keys(paired)
const sources = {
  timing: ['https://registry.khronos.org/SPIR-V/specs/unified1/GLSL.std.450.pdf#page=19',
    'Khronos · SPIR-V Extended Instructions for GLSL · SmoothStep (PDF)'],
  automaton: ['https://lipa.physics.oregonstate.edu/sec_circularHM.html',
    'Oregon State University · Relationship to Circular Motion'],
}

function workshop(locale, pilot) {
  const ui = activityStrings[locale]
  const words = motionCopy[locale]
  const alternate = editions[paired[locale]][0]
  const models = Object.keys(motionPaths)
  const body = html`<div class="ok-activity ok-shell motion-shell" lang="${locale}" dir="ltr">
    <a class="ok-skip" href="#activities">${ui.jump}</a>
    <header class="ok-top" id="top" tabindex="-1">
      <div class="ok-brand" lang="en">Open Knowledge</div>
      <nav class="ok-languages" aria-label="${ui.language}">
        ${languages.map(tag => html`<a lang="${tag}" hreflang="${tag}" data-switch
          href="${editions[tag][0]}" ${tag === locale && html`aria-current="page"`}>${editions[tag][1]}</a>`)}
      </nav>
      <p class="ok-note" id="fresh-copy" hidden>${ui.freshLanguage}</p>
    </header>
    <main id="activities" tabindex="-1">
      <div class="motion-heading">
        <h1>${words.title}</h1>
        <nav aria-label="${ui.labIndex}">${models.map((model, i) =>
          html`<a href="#${model}-model"><span aria-hidden="true">0${i + 1}</span> ${words[model].name}</a>`)}</nav>
      </div>
      ${models.map(model => motionCard({ model, locale }, { pilot }))}
      <section class="motion-pilot">
        <span class="ok-kicker">${ui.draft}</span><h2>${words.concepts}</h2>
        ${models.flatMap(model => motionPaths[model].map(target => {
          const { name, heading, body } = pilot[target]
          return html`<article>
            <h3 id="${target}" tabindex="-1">${name} · ${heading}</h3>
            <p>${body}</p>
            <div class="motion-foot">
              <a href="#${model}-model">${words.from} ${words[model].name}</a>
              <a href="${alternate}#${target}" hreflang="${paired[locale]}">${ui.alternate}</a>
            </div>
          </article>`
        }))}
      </section>
    </main>
    <footer>
      <h2>${words.readings}</h2><p>${words.online}</p>
      ${models.map(model => html`<p><a href="${sources[model][0]}" lang="en">${sources[model][1]}</a>
        <br>${words[model].source}</p>`)}
      <p class="ok-note">${words.drafts}</p>
      <div class="motion-foot"><a href="#top">${ui.back}</a></div>
    </footer>
  </div>`
  return String(body).replace(/\n +/g, '\n')
}

const pilot = JSON.parse(readFileSync(0, 'utf8'))
const bodies = Object.fromEntries(languages.map(lang => [lang, workshop(lang, pilot[lang])]))
const files = Object.fromEntries(languages.map(lang => [
  editions[lang][0], shell(lang, motionCopy[lang].title, bodies[lang], true, bodies[paired[lang]]),
]))
process.stdout.write(JSON.stringify(files))
