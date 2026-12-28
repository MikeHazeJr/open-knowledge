import assert from 'node:assert/strict'
import { test } from 'node:test'
import { compareInstants, controls, interval, possibleDays, stringModes, simulationView, stringPath } from '../simulations.mjs'

// Calculations use binary64. Allow absolute round-off far below one displayed
// unit. Printed numbers may differ by half of the third decimal place.
const epsilon = 1e-9
const close = (x, y) => assert.ok(Math.abs(x - y) < epsilon, `${x} != ${y}`)

test('all nine fictional check scenarios narrow the correct side of the window', () => {
  let count = 0
  for (const day of [4.5, 5, 5.5]) {
    for (const finding of ['unknown', 'absent', 'present']) {
      count++
      const state = { day, finding }
      const result = interval(state)
      const { lower, upper, width } = result
      assert.ok(lower < upper && lower >= 4 && upper <= 6)
      assert.equal(width, upper - lower)
      // Exhaust a separate set of candidate times including both endpoints.
      for (let t = 3.75; t <= 6.25; t += 0.125) {
        const consistent = t > 4 && t <= 6 && (finding === 'unknown' || (t <= day) === (finding === 'present'))
        assert.equal(t > lower && t <= upper, consistent)
      }
      const { plot, rows, selected, values } = simulationView('interval', state, 'en')
      assert.deepEqual(rows[selected].slice(1), [lower, upper, width].map(String))
      assert.equal(plot.start.cx, 40 + 160 * (lower - 4))
      assert.equal(plot.end.cx, 360 - 160 * (6 - upper))
      assert.equal(plot.band.width, plot.end.cx - plot.start.cx)
      assert.equal(plot.band.x, plot.start.cx)
      assert.ok(values.description.includes('excluded') && values.description.includes('included'))
    }
  }
  assert.equal(count, 9)
  assert.deepEqual(interval().rows.map(r => r.width), [2, 1, 1])
})

test('all 320 string settings conserve wave speed and period identities, including after formatting', () => {
  let count = 0
  const [lengths, tensions, densities, modes] = controls.string.map(field => field.values)
  for (const length of lengths) for (const tension of tensions) {
    for (const density of densities) for (const mode of modes) {
      const input = { length, tension, density, mode }
      const result = stringModes(input)
      assert.deepEqual(result, stringModes(input))
      close(result.speed ** 2 * density, 1000 * tension)
      close(result.period * result.frequency, 1000)
      close(result.wavelength * result.frequency, result.speed)
      close(result.wavelength / 2 * mode, length)
      close(result.frequency / mode, result.rows[0].frequency)
      assert.equal(result.nodes, mode + 1)
      const { rows, selected, plot } = simulationView('string', input, 'en')
      assert.ok(Math.abs(Number(rows[selected][2].replaceAll(',', '')) - result.frequency) <= 0.0005 + epsilon)
      assert.equal(Object.values(plot).filter(node => node.visibility === 'visible').length, mode + 1)
      const { x1, x2 } = plot.baseline
      close(x2 - x1, length * 344)
      close(x1 + x2, 400)
      close(plot.left.x + 16, x1)
      close(plot.right.x, x2)
      for (let i = 0; i <= mode; i++) close(plot['node' + i].cx, x1 + i * 344 * length / mode)
      for (const path of [plot.current, plot.opposite]) {
        assert.ok(path.d.startsWith('M' + x1 + ',84 '))
        assert.ok(path.d.endsWith('L' + x2 + ',84'))
      }
      count++
    }
  }
  assert.equal(count, 320)
  close(stringModes().speed, 100)
  close(stringModes().frequency, 100)
  for (const settings of [{ length: 0.25 }, { tension: 160 }, { density: 1 }, { mode: 2 }]) {
    close(stringModes(settings).frequency, 200)
  }
})

test('reference string doubles in length at fixed tension and mass per metre, with exact limits', () => {
  // 40 N divided by 0.004 kg/m gives a squared speed of 10,000 m²/s².
  // Half a metre in mode 1 spans half a wave. A metre spans half a longer wave.
  const start = stringModes()
  const doubled = stringModes({ length: 1 })
  assert.equal(doubled.speed, 100)
  assert.equal(doubled.frequency, 50)
  assert.equal(doubled.frequency / start.frequency, 0.5)
  assert.equal(doubled.period, 20)
  assert.equal(doubled.wavelength, 2)
  assert.deepEqual(stringModes(), start)
  // Lowest frequency. At 10 N and 8 g/m the wave speed is 25√2 m/s.
  const low = stringModes({ length: 1, tension: 10, density: 8, mode: 1 })
  close(low.frequency, 12.5 * Math.SQRT2)
  close(low.period, 40 * Math.SQRT2)
  // Highest frequency. Four half-wavelengths fill 0.25 m at 400 m/s.
  const high = stringModes({ length: 0.25, tension: 160, density: 1, mode: 4 })
  close(high.frequency, 3200)
  close(high.period, 0.3125)
})

test('standing modes have all expected stationary nodes and opposite extrema at every length', () => {
  for (const length of controls.string[0].values) for (let mode = 1; mode <= 4; mode++) {
    const points = phase => stringPath(mode, phase, length).slice(1).split('L').map(p => p.split(',').map(Number))
    const a = points(0)
    const b = points(Math.PI)
    const rest = points(Math.PI / 2)
    assert.equal(a.length, 97)
    close(a.at(-1)[0] - a[0][0], 344 * length)
    for (let i = 0; i <= 96; i++) {
      close(rest[i][1], 84)
      close(a[i][1] + b[i][1], 168)
      assert.equal(a[i][1] === 84, (i * mode) % 96 === 0)
    }
  }
})

test('each single adjustment explains both directions in the requested language', () => {
  for (const { key, values } of controls.string) {
    for (const before of values) for (const after of values) {
      const change = lang => simulationView('string', { [key]: after }, lang, { [key]: before }).values.effect
      const lower = ['length', 'density'].includes(key) ? after > before : after < before
      if (before === after) {
        assert.equal(change('en'), '')
        assert.equal(change('pt-BR'), '')
      } else {
        assert.match(change('en'), lower ? /^Down from .* Hz\./ : /^Up from .* Hz\./)
        assert.match(change('pt-BR'), lower ? /^Caiu de .* Hz\./ : /^Subiu de .* Hz\./)
        assert.match(change('en'), ['mode', 'length'].includes(key) ? /wavelength/ : /travel/)
        assert.match(change('pt-BR'), ['mode', 'length'].includes(key) ? /comprimento de onda/ : /viaja|velocidade/)
      }
    }
  }
  assert.equal(simulationView('string', {}, 'en').values.effect, '')
  assert.equal(simulationView('string', { mode: 2, length: 0.25 }, 'en', {}).values.effect, '')
})

test('Brazilian results retain decimal comma and numeric precision is independent of UI', () => {
  const pt = simulationView('interval', { day: 4.5, finding: 'present' }, 'pt-BR')
  assert.match(pt.values.bounds, /dia 4,5/)
  assert.deepEqual(pt.rows[2].slice(1), ['4', '4,5', '0,5'])
  assert.equal(simulationView('string', {}, 'pt-BR').rows[2][1], '0,333')
  assert.equal(simulationView('string', {}, 'en').rows[2][1], '0.333')
})

test('reject out-of-range values, unknown keys and units hidden inside strings', () => {
  for (const bad of [{ day: 4 }, { day: 6 }, { finding: 'yes' }, { timing: 5 }]) {
    assert.throws(() => interval(bad), RangeError)
  }
  for (const bad of [
    { length: 0 }, { tension: -1 }, { density: '4 g/m' }, { length: '0,5' },
    { density: NaN }, { mode: Infinity }, { mode: 1.5 }, { unknown: 10 },
  ]) {
    assert.throws(() => stringModes(bad), RangeError)
  }
  assert.throws(() => simulationView('other', {}, 'en'), RangeError)
  assert.throws(() => stringPath(0), RangeError)
  assert.throws(() => stringPath(1, 0, -1), RangeError)
})

test('all 900 time pairs use the current check and distinct plausible instants', () => {
  let checked = 0
  for (const day of [4.5, 5, 5.5]) for (const finding of ['unknown', 'absent', 'present']) {
    for (const first of possibleDays) for (const second of possibleDays) {
      const fits = t => t > 4 && t <= 6 && (finding === 'unknown' || (t <= day) === (finding === 'present'))
      const response = compareInstants({ day, finding }, first, second, 'en')
      assert.equal(response.startsWith('Both instants fit'), first !== second && fits(first) && fits(second))
      checked++
    }
  }
  assert.equal(checked, 900)
  assert.throws(() => compareInstants({}, '5', 6, 'en'), RangeError)
})
