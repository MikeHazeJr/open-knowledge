// Original vector illustrations. The plants compare two fictional checks.
// No photographs, fonts, tracing, remote references or animation libraries.
import { html } from './html.mjs'

function seedling(later) {
  return html`<g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cy="194" rx="70" ry="8" fill="#d5dccc"/>
    <path d="M-55 151 L-43 191 Q0 202 43 191 L55 151Z" fill="#c66139"/>
    <path d="M-39 158 L-31 188 Q-19 192 9 191 L8 158Z" fill="#df8553"/>
    <rect x="-59" y="145" width="118" height="15" rx="4" fill="#9c4527"/>
    <ellipse cy="145" rx="59" ry="9" fill="#f0915c"/>
    <ellipse cy="145" rx="51" ry="6" fill="#573e31"/>
    <path d="M-28 145h5 M24 144h5 M13 147h2 M-13 143h2" stroke="#bd9165" stroke-width="2.5"/>
    <path d="M-2 146 Q6 122 -1 102" stroke="#155542" stroke-width="7"/>
    <path d="M-2 146 Q3 122 -2 102" stroke="#93b45b" stroke-width="3"/>
    <path d="M0 108 Q-7 96 -27 90 M0 107 Q8 95 27 91" stroke="#397140" stroke-width="4"/>
    <g stroke="#195e42" stroke-width="2">
      <path d="M-13 96 C-41 112 -67 98 -67 81 C-67 64 -37 63 -19 79 Q-12 85 -13 96Z" fill="#77a952"/>
      <path d="M13 96 C41 112 67 98 67 81 C67 64 37 63 19 79 Q12 85 13 96Z" fill="#89b45e"/>
      <path d="M-55 81 Q-40 84 -13 96 M55 81 Q40 84 13 96"/>
    </g>
    ${later && html`<g stroke="#105442" stroke-width="2">
      <path d="M0 104 Q10 81 1 67" stroke-width="4"/>
      <path d="M3 77 Q-15 74 -21 62 L-17 62 L-27 49 L-23 50 L-25 36 L-20 38 L-16 25 L-13 29 L-5 15 L4 27 L5 23 L15 35 L18 31 L22 45 L25 43 L23 56 L27 55 Q18 73 3 77Z" fill="#228064"/>
      <path d="M3 76 Q1 53 -5 24 M0 57 L-15 48 M2 66 L-12 60 M-1 46 L-13 37 M0 57 L14 41 M2 67 L15 56" stroke="#cae3ac"/>
    </g>`}
  </g>`
}

function label(x, y, value) {
  return html`<circle cx="${x}" cy="${y}" r="14" fill="#133e36"/>
    <text x="${x}" y="${y + 6}" text-anchor="middle" font-size="17" font-weight="700" fill="#fff">${value}</text>`
}

export function leafPair(alt, day, description) {
  return html`<svg class="ok-graphic" viewBox="0 0 400 250" role="img" aria-label="${alt}"
      data-asset="seedling-pair" data-origin="original" data-rights="pending" data-revision="1"
      xmlns="http://www.w3.org/2000/svg" dir="ltr">
    <desc>${description}</desc>
    <path d="M200 20v210" stroke="#859d8e" stroke-dasharray="3 5"/>
    <g transform="translate(100 4)">${seedling(false)}</g>
    <g transform="translate(300 4)">${seedling(true)}</g>
    <g fill="none" stroke="#143e36" stroke-width="2.4" stroke-linecap="round">
      <path data-trace="" d="M100 43 L100 54 L61 77 M100 54 L139 77"/>
      <path data-trace="" d="M356 32 L343 32 L318 46"/>
    </g>
    ${label(100, 32, 'A')}${label(365, 32, 'B')}
    <g text-anchor="middle" font-size="20" font-weight="650" fill="#143e36">
      <text x="100" y="232">${day} 4</text><text x="300" y="232">${day} 6</text>
    </g>
  </svg>`
}

// timeline() works as a static chapter or a model whose plotted coordinates
// and alternative description change together.
export function timeline(alt, view, animated = false) {
  const { plot, values } = view
  return html`<svg class="ok-graphic" viewBox="0 0 400 158" role="img" aria-label="${alt}"
      data-asset="event-window" data-origin="original" data-rights="pending" data-revision="1"
      xmlns="http://www.w3.org/2000/svg" dir="ltr">
    <desc data-value="description">${values.description}</desc>
    <path d="M16 75H383 M373 68L383 75L373 82" fill="none" stroke="#486559" stroke-width="2.5"/>
    <path d="M40 55v42 M360 55v42" fill="none" stroke="#486559" stroke-width="2"/>
    <rect data-plot="band" x="${plot.band.x}" y="67" width="${plot.band.width}" height="16" rx="7" fill="#18775f"/>
    <g data-plot="check" transform="${plot.check.transform}">
      <path d="M0 42v66" fill="none" stroke="#8d3f1b" stroke-dasharray="4 4" stroke-width="2"/>
      <path d="M-7 39h14L0 48Z" fill="#8d3f1b"/>
      <text data-value="day" x="0" y="29" text-anchor="middle" fill="#873817" font-size="21" font-weight="700">${values.day}</text>
    </g>
    <circle data-plot="start" cx="${plot.start.cx}" cy="75" r="11" stroke="#103f38" stroke-width="5" fill="#fffefa"/>
    <circle data-plot="end" cx="${plot.end.cx}" cy="75" r="12" fill="#103f38"/>
    <g text-anchor="middle" font-size="23" font-weight="600" fill="#143e36">
      <text x="40" y="126">4</text><text x="360" y="126">6</text>
    </g>
    ${animated && html`<path data-trace="" d="M${plot.start.cx} 141 H${plot.end.cx}" stroke="#9b451f" stroke-width="4" stroke-linecap="round"/>`}
  </svg>`
}

export function stringFigure(alt, view, animated = false) {
  const { plot, values } = view
  const { mode, length, metres, frequency } = values
  // Keep every node and extremum in the static drawing. At least 24
  // segments per half-wave bound the interpolation error to 0.1 drawing
  // units, including rounding. Interactive paths retain all 96 segments.
  const stride = Math.floor(4 / mode)
  const still = path => path.d.split(' ').filter((_, i) => i % stride === 0).join(' ')
  return html`<svg class="ok-graphic" viewBox="0 0 400 176" role="img" aria-label="${alt}"
      data-asset="string-modes" data-origin="original" data-rights="pending" data-revision="1"
      xmlns="http://www.w3.org/2000/svg" dir="ltr">
    <desc data-value="description">${view.values.description}</desc>
    <rect data-plot="left" x="${plot.left.x}" y="37" width="16" height="94" rx="5" fill="#886040"/>
    <rect data-plot="right" x="${plot.right.x}" y="37" width="16" height="94" rx="5" fill="#886040"/>
    <line data-plot="baseline" x1="${plot.baseline.x1}" x2="${plot.baseline.x2}" y1="84" y2="84" stroke="#486559" stroke-width="2"/>
    <path fill="none" data-plot="opposite" d="${still(plot.opposite)}"
      stroke="#9b451f" stroke-width="2.8" stroke-dasharray="6 5"/>
    <path fill="none" data-plot="current" ${animated && html`data-wave="${mode}" data-ratio="${values.ratio}" data-length="${metres}"`}
      d="${still(plot.current)}" stroke="#07574b" stroke-width="4"/>
    ${[0, 1, 2, 3, 4].map(i => {
      const node = view.plot['node' + i]
      return html`<circle data-plot="node${i}" visibility="${node.visibility}" cx="${node.cx}" cy="84"
        r="6" stroke="#143e36" stroke-width="3" fill="#fffefa"/>`
    })}
    <path data-plot="ruler" d="${plot.ruler.d}" stroke="#42665e" fill="none" stroke-width="2"/>
    <g font-weight="650" font-size="21" text-anchor="middle" fill="#143e36">
      <text x="200" y="24" data-value="frequency">${frequency}</text>
      <text x="200" y="165" data-value="length">${length}</text>
    </g>
  </svg>`
}

export function modelFigure(key, alt, view, animated = false) {
  return key === 'interval' ? timeline(alt, view, animated) : stringFigure(alt, view, animated)
}
