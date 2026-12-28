import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { activityKeys, activityStrings } from '../index.mjs'
import { labCard, lesson } from '../labs.mjs'
import { localNarrator } from '../player.mjs'
import { controls, stringModes } from '../simulations.mjs'

function compare(en, br, path = 'lesson') {
  if (typeof en === 'string') {
    assert.ok(en.trim() && typeof br === 'string' && br.trim(), path)
    const placeholders = text => (text.match(/\{\w+\}/g) ?? []).sort()
    assert.deepEqual(placeholders(br), placeholders(en), path)
    return
  }
  if (typeof en !== 'object') return assert.equal(en, br, path)
  assert.deepEqual(Object.keys(en), Object.keys(br), path)
  for (const key of Object.keys(en)) compare(en[key], br[key], path + '/' + key)
}

test('both lesson languages cover the same actions, reasoning and chapters', () => {
  compare(activityStrings.en, activityStrings['pt-BR'])
  for (const model of ['interval', 'string']) {
    const en = lesson(model, 'en')
    const br = lesson(model, 'pt-BR')
    compare(en, br)
    for (const copy of [en, br]) {
      for (const setting of controls[model]) assert.ok(copy.controls[setting.key].trim())
      assert.equal(copy.chapters.length, 4)
      for (const chapter of copy.chapters) {
        assert.ok(chapter.caption.trim() && chapter.visual.trim() && chapter.title.trim())
      }
      assert.equal(copy.hints.length, 3)
      assert.ok(copy.rubric && copy.explain && copy.transferAnswer)
      for (const task of ['recall', 'predict', 'compare']) {
        assert.ok(copy[task].answers.length > 1)
        for (const [answer, feedback] of copy[task].answers) {
          assert.ok(answer.trim() && feedback.trim())
        }
      }
    }
    for (let i = 0; i < en.chapters.length; i++) {
      assert.deepEqual(en.chapters[i].settings, br.chapters[i].settings)
      assert.notEqual(en.chapters[i].caption, br.chapters[i].caption)
      assert.notEqual(en.chapters[i].visual, br.chapters[i].visual)
      assert.notEqual(en.chapters[i].title, br.chapters[i].title)
    }
    assert.notEqual(en.diagram, br.diagram)
    for (const kind of ['recall', 'predict', 'compare']) {
      assert.notEqual(en[kind].question, br[kind].question)
      for (const [i, [label, response]] of en[kind].answers.entries()) {
        assert.notEqual(label, br[kind].answers[i][0])
        assert.notEqual(response, br[kind].answers[i][1])
      }
    }
  }
  for (const ui of Object.values(activityStrings)) {
    for (const key of Object.values(activityKeys)) assert.ok(ui[key]?.trim())
  }
})

test('one missing Brazilian caption, alternative or feedback is detected independently', () => {
  for (const model of ['interval', 'string']) {
    const en = lesson(model, 'en')
    const br = lesson(model, 'pt-BR')
    for (const [path, remove] of [
      ['chapters/1', copy => { delete copy.chapters[1].caption }],
      ['chapters/3/visual', copy => { copy.chapters[3].visual = ' ' }],
      ['predict/answers/2/1', copy => { copy.predict.answers[2][1] = '' }],
    ]) {
      const changed = structuredClone(br)
      remove(changed)
      assert.throws(() => compare(en, changed), new RegExp(path))
      compare(en, br)
    }
  }
})

test('all narrated 200 Hz examples agree with the calculation', () => {
  for (const lang of ['en', 'pt-BR']) {
    const { chapters } = lesson('string', lang)
    assert.deepEqual(chapters.map(ch => stringModes(ch.settings).frequency), [100, 200, 200, 200])
    assert.deepEqual(chapters.map(ch => stringModes(ch.settings).nodes), [2, 3, 2, 2])
  }
})

test('local narration refuses remote voices and does not substitute European Portuguese', () => {
  const options = [
    { localService: false, lang: 'pt-BR' }, { localService: true, lang: 'pt-PT' },
    { localService: true, lang: 'pt' }, { localService: true, lang: 'en-GB' },
  ]
  assert.equal(localNarrator(options, 'pt-BR'), undefined)
  assert.equal(localNarrator(options, 'en'), options[3])
  options.push({ localService: true, lang: 'pt-br' })
  assert.equal(localNarrator(options, 'pt-BR'), options[4])
  assert.equal(localNarrator([], 'en'), undefined)
})

test('the guest component and preview remain separate and unknown examples cannot mount', () => {
  const entry = readFileSync(new URL('../index.mjs', import.meta.url), 'utf8')
  assert.doesNotMatch(entry, /(?:labs|preview|player|simulations|lesson)\.mjs/)
  assert.throws(() => labCard({ model: 'interval', locale: 'en' }), TypeError)
  assert.throws(() => labCard({ model: 'unknown', locale: 'en' }), RangeError)
  assert.throws(() => labCard({ model: 'string' }, { dataLink: 'https://outside.test' }), TypeError)
  assert.match(String(labCard({ model: 'string', locale: 'ar' })), /lesson, controls and narration are in en/)
})

// The SVG colors cannot all be inferred by an automated DOM scan. Check
// authored foreground/background pairs explicitly, including the A/B keys.
test('diagram labels and informative lines retain contrast on their intended fills', () => {
  const svg = readFileSync(new URL('../figures.mjs', import.meta.url), 'utf8')
  const styles = readFileSync(new URL('../activities.css', import.meta.url), 'utf8')
  function luminance(hex) {
    const [r, g, b] = hex.match(/../g).map(value => parseInt(value, 16) / 255)
      .map(v => v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
    return r * 0.2126 + g * 0.7152 + b * 0.0722
  }
  function ratio(first, second) {
    const [low, high] = [luminance(first), luminance(second)].sort((a, b) => a - b)
    return (high + 0.05) / (low + 0.05)
  }
  assert.ok(styles.includes('#f5f7eb'))
  assert.ok(svg.includes('#133e36') && svg.includes('fill="#fff"'))
  assert.ok(ratio('ffffff', '133e36') >= 4.5)
  for (const color of ['143e36', '873817', '07574b', '9b451f', '18775f', '103f38', '486559']) {
    assert.ok(svg.includes('#' + color))
    assert.ok(ratio(color, 'f5f7eb') >= 4.5)
  }
})
