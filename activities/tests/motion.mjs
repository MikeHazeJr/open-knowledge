import assert from 'node:assert/strict'
import { test } from 'node:test'
import { motionFrame, motionPlot } from '../motion-runtime.mjs'
import { motionCues, motionCopy } from '../motion-copy.mjs'
import { motionCard, motionPaths } from '../motion-labs.mjs'

function close(actual, expected, tolerance = 1e-10) {
  assert.ok(Math.abs(actual - expected) < tolerance, `${actual} against ${expected}`)
}

function point(transform) {
  return transform.slice('translate('.length, -1).split(' ').map(Number)
}

test('five exact keyframes, equal endpoints and a gentle departure and arrival', () => {
  const stills = [0,1,2,3,4].map(n => motionFrame('timing', n))
  assert.deepEqual(stills.map(item => item.steady), [2, 5, 8, 11, 14])
  assert.deepEqual(stills.map(item => item.eased), [2, 3.875, 8, 12.125, 14])
  let last = 0
  for (let hundredths = 0; hundredths <= 400; hundredths++) {
    const t = hundredths / 100
    const { steady, eased } = motionFrame('timing', t)
    const plot = motionPlot('timing', t)
    close(steady, 2 + 3 * t)
    // A cubic Bézier with repeated controls at 2 and 14, evaluated by
    // de Casteljau interpolation independently of the runtime polynomial.
    const blend = (a,b) => a + (b - a) * t / 4
    close(eased, blend(blend(2, steady), blend(steady, 14)))
    close(eased + motionFrame('timing', 4 - t).eased, 16)
    close(point(plot.steady)[0], 4 + steady * 32)
    close(point(plot.eased)[0], 4 + eased * 32)
    assert.ok(eased > last)
    last = eased
  }
})

test('every 30° sample agrees with exact triangle values and returns to the centre', () => {
  const d = 2 * Math.sqrt(3)
  const x = [0, 2, d, 4, d, 2, 0, -2, -d, -4, -d, -2, 0]
  x.forEach((right, i) => {
    const frame = motionFrame('automaton', i * 30)
    close(frame.offset, right)
    close(frame.height, x[(i + 3) % 12])
    if (!right) assert.equal(frame.offset, 0)
  })
  const away = motionFrame('automaton', 30)
  const back = motionFrame('automaton', 150)
  close(away.offset, back.offset)
  close(away.height, -back.height)
  close(motionFrame('automaton', 90).offset - motionFrame('automaton', 60).offset, 0.536, .0005)
})

test('pin stays in the vertical slot and on the same circle at intermediate angles', () => {
  for (let angle = 0; angle <= 360; angle += 0.5) {
    const parts = motionPlot('automaton', angle)
    const [x, y] = point(parts.pin)
    const [carriage, rise] = point(parts.carriage)
    assert.equal(x, carriage)
    assert.equal(rise, 0)
    assert.ok(126 <= y && y <= 270)
    close(Math.hypot(x - 260, y - 198), 72)
    assert.equal(parts.wheel, `rotate(${angle} 260 198)`)
    assert.ok(x - 139 >= 0 && x + 122 <= 520)
  }
})

test('unsupported studies, inputs and language fallbacks fail explicitly', () => {
  for (const model of ['timing', 'automaton']) {
    for (const value of [NaN, '1', undefined, -0.1, Infinity, model === 'timing' ? 4.01 : 361]) {
      assert.throws(() => motionFrame(model, value), RangeError)
    }
    for (const locale of ['ar', 'pt', 'pt-PT', '', 'unknown']) {
      assert.throws(() => motionCard({ model, locale }), RangeError)
    }
  }
  assert.throws(() => motionFrame('unknown', 1), RangeError)
  assert.throws(() => motionCard({ model: 'string' }), RangeError)
})

function compare(a, b) {
  if (typeof a === 'string') {
    assert.ok(a.trim() && typeof b === 'string' && b.trim())
    assert.notEqual(a, b)
  } else {
    assert.deepEqual(Object.keys(a), Object.keys(b))
    for (const key of Object.keys(a)) compare(a[key], b[key])
  }
}

test('each caption, alternative, calculation and instructional field has a paired draft', () => {
  compare(motionCopy.en, motionCopy['pt-BR'])
  for (const model of Object.keys(motionPaths)) {
    const en = motionCues(model, 'en')
    const br = motionCues(model, 'pt-BR')
    assert.equal(en.length, model === 'timing' ? 5 : 13)
    assert.equal(en.length, br.length)
    en.forEach(({ row, caption, visual }, i) => {
      assert.deepEqual(br[i].row, row.map(item => item.replace('.', ',')))
      compare({caption, visual}, {caption: br[i].caption, visual: br[i].visual})
      for (const cue of [en[i], br[i]]) {
        assert.doesNotMatch(cue.caption, /[a-z]\.[A-Z]/)
        for (const cell of cue.row) assert.ok(cue.summary.includes(cell))
        assert.ok(cue.visual.includes(cue.row.at(-1)))
      }
    })
  }
  assert.match(motionCues('automaton', 'pt-BR')[3].caption, /0,536 cm/)
  assert.match(motionCues('timing', 'pt-BR')[3].caption, /1,125 m/)
})

test('embedded cards give the host ownership of routing and never attach phantom links', () => {
  for (const model of Object.keys(motionPaths)) {
    for (const locale of Object.keys(motionCopy)) {
      const card = String(motionCard({ model, locale }))
      assert.doesNotMatch(card, /\s(?:href|id|src|style|on\w+)=/)
      assert.match(card, /data-origin="original"/)
      assert.match(card, /data-rights="pending"/)
      assert.equal(card.match(/type="range"/g).length, 1)
      assert.equal(card.match(/<tr>/g).length, motionCues(model, locale).length + 1)
    }
  }
})
