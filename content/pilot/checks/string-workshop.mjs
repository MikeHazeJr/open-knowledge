// Confirm the draft's examples against the same controls and values a reader sees.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { controls, simulationView, stringModes } from '../../../activities/simulations.mjs'

const records = JSON.parse(readFileSync(new URL('../records.json', import.meta.url), 'utf8'))
const question = records.find(row => row.id === 'question:higher-note')
const lengths = controls.string.find(field => field.key === 'length').values
const defaults = Object.fromEntries(controls.string.map(field => [field.key, field.initial]))

test('the pilot can halve, double and reset without exceeding the workshop limits', () => {
  assert.deepEqual(defaults, { length: 0.5, tension: 40, density: 4, mode: 1 })
  assert.equal(Math.min(...lengths), defaults.length / 2)
  assert.equal(Math.max(...lengths), defaults.length * 2)
  assert.throws(() => stringModes({ length: 2 }), RangeError)
  assert.deepEqual(stringModes(), stringModes(defaults))
})

for (const locale of ['en', 'pt-BR']) {
  const passage = level => question.levels.find(row => row.id === level).body[locale]
    .map(run => typeof run === 'string' ? run : run.text).join('')

  test(locale + ' · match the written example to the workshop readings and table', () => {
    const choice = passage('change')
    const answer = passage('check')
    const compare = passage('deeper')
    let cursor = 0
    for (const [length, period, hz] of [[0.5, 10, 100], [0.25, 5, 200], [1, 20, 50]]) {
      const model = stringModes({ length })
      const view = simulationView('string', { length }, locale)
      assert.equal(model.speed, 100)
      assert.equal(model.period, period)
      assert.equal(model.frequency, hz)
      assert.equal(model.wavelength, 2 * length)
      assert.equal(model.nodes, 2)
      assert.equal(view.selected, 0)
      const [mode, , frequency, time] = view.rows[view.selected]
      assert.deepEqual([mode, frequency, time], ['1', String(hz), String(period)])
      for (const term of view.values.settings.split(' · ')) assert.ok(choice.includes(term), term)
      for (const term of [view.values.length, time + ' ms', view.values.frequency]) {
        const position = answer.indexOf(term, cursor)
        assert.ok(position >= 0, 'missing reading in order · ' + term)
        cursor = position + term.length
      }
    }
    const initial = simulationView('string', {}, locale)
    assert.ok(answer.slice(cursor).includes(initial.values.length))
    assert.ok(answer.slice(cursor).includes(initial.values.frequency))
    const second = stringModes({ mode: 2 })
    const shorter = stringModes({ length: 0.25 })
    assert.deepEqual([second.frequency, shorter.frequency], [200, 200])
    assert.deepEqual([second.nodes, shorter.nodes], [3, 2])
    for (const state of [{ mode: 2 }, { length: 0.25 }]) {
      const { values } = simulationView('string', state, locale)
      assert.ok(compare.includes(values.length))
      assert.ok(compare.includes(values.frequency))
    }
  })
}
