import assert from 'node:assert/strict'
import { test } from 'node:test'
import { stringFigure } from '../figures.mjs'
import { simulationView } from '../simulations.mjs'

test('static string lines keep the supports, nodes and peaks within 0.1 drawing units', () => {
  // A sine of amplitude 44 has linear interpolation error at most
  // 44 × (π/24)² / 8 per segment, plus at most 0.005 per rounded coordinate.
  for (const length of [0.25, 0.5, 0.75, 1]) for (const mode of [1, 2, 3, 4]) {
    const view = simulationView('string', {length, mode}, 'en')
    const markup = String(stringFigure('Standing wave', view, true))
    for (const [curve, sign] of [['current', -1], ['opposite', 1]]) {
      const match = markup.match(new RegExp('data-plot="' + curve + '"[^>]* d="([^"]+)"'))
      const points = match[1].slice(1).split('L').map(pair => pair.split(',').map(Number))
      const count = points.length - 1
      assert.ok(count >= 24 * mode)
      assert.equal(points.filter(([, y]) => y === 84).length, mode + 1)
      assert.equal(points.filter(([, y]) => Math.abs(y - 84) === 44).length, mode)
      for (let i = 0; i < count; i++) {
        const [x0, y0] = points[i]
        const [x1, y1] = points[i + 1]
        for (let sample = 0; sample <= 16; sample++) {
          const fraction = sample / 16
          const u = (i + fraction) / count
          const x = 200 + 344 * length * (u - 0.5)
          const y = 84 + sign * 44 * Math.sin(u * mode * Math.PI)
          assert.ok(Math.hypot(x0 + (x1 - x0) * fraction - x, y0 + (y1 - y0) * fraction - y) <= 0.1)
        }
      }
    }
  }
})
