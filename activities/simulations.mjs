// This import-free module also runs in local, single-file inspection editions.
// Machine values use days, metres, newtons and grams per metre. Keep full
// precision in the model. Format only at the text and table boundary.
const control = (key, initial, values, unit = '') =>
  Object.freeze({ key, initial, values: Object.freeze(values), unit })

export const controls = Object.freeze({
  interval: Object.freeze([
    control('day', 5, [4.5, 5, 5.5]),
    control('finding', 'unknown', ['unknown', 'absent', 'present']),
  ]),
  string: Object.freeze([
    control('length', 0.5, [0.25, 0.5, 0.75, 1], 'm'),
    control('tension', 40, [10, 20, 40, 80, 160], 'N'),
    control('density', 4, [1, 2, 4, 8], 'g/m'),
    control('mode', 1, [1, 2, 3, 4]),
  ]),
})

function settings(key, changes) {
  if (!Object.hasOwn(controls, key)) throw new RangeError('Unknown activity model')
  const fields = controls[key]
  if (Object.keys(changes).some(name => !fields.some(field => field.key === name))) {
    throw new RangeError('Unknown model control')
  }
  return Object.fromEntries(fields.map(({ key, initial, values }) => {
    const value = Object.hasOwn(changes, key) ? changes[key] : initial
    if (!values.includes(value)) throw new RangeError('Unsupported model setting')
    return [key, value]
  }))
}

// Reliable checks on one persistent event. Absence excludes that instant.
// Presence includes it. No probability distribution over the gap is assumed.
export function interval(changes = {}) {
  const { day, finding } = settings('interval', changes)
  const rows = controls.interval[1].values.map(state => {
    const lower = state === 'absent' ? day : 4
    const upper = state === 'present' ? day : 6
    return { state, lower, upper, width: upper - lower }
  })
  return { day, finding, rows, ...rows.find(row => row.state === finding) }
}

export function stringModes(changes = {}) {
  const { length, density, tension, mode } = settings('string', changes)
  const speed = Math.sqrt(tension / (density / 1000))
  const rows = controls.string[3].values.map(n => {
    const wavelength = 2 * length / n
    const frequency = speed / wavelength
    return { mode: n, wavelength, frequency, period: 1000 / frequency, nodes: n + 1 }
  })
  return { length, density, tension, speed, rows, ...rows[mode - 1] }
}

// A metre always spans 344 drawing units. Centre each string and exaggerate
// vertical displacement. The model does not predict an amplitude.
function dimensions(length) {
  if (!controls.string[0].values.includes(length)) throw new RangeError('Expected a model length')
  const span = 344 * length
  return { left: 200 - span / 2, right: 200 + span / 2, span }
}

export function stringPath(mode, phase = 0, length = 1) {
  if (!controls.string[3].values.includes(mode) || !Number.isFinite(phase)) {
    throw new RangeError('Expected one of the four modes and a finite phase')
  }
  const { left, span } = dimensions(length)
  const points = []
  for (let step = 0; step <= 96; step++) {
    const u = step / 96
    const y = 84 - 44 * Math.sin(mode * Math.PI * u) * Math.cos(phase)
    points.push(`${step ? 'L' : 'M'}${+(left + span * u).toFixed(2)},${+y.toFixed(2)}`)
  }
  return points.join(' ')
}

function intervalPlot({ day, lower, upper }) {
  const x = value => 40 + (value - 4) * 160
  return {
    band: { x: x(lower), width: x(upper) - x(lower) },
    start: { cx: x(lower) }, end: { cx: x(upper) },
    check: { transform: `translate(${x(day)} 0)` },
  }
}

function stringPlot({ mode, length }) {
  const { left, right, span } = dimensions(length)
  const plot = {
    left: { x: left - 16 }, right: { x: right }, baseline: { x1: left, x2: right },
    ruler: { d: `M${left} 134v12 M${left} 140H${right} M${right} 134v12` },
    current: { d: stringPath(mode, 0, length) }, opposite: { d: stringPath(mode, Math.PI, length) },
  }
  for (let i = 0; i <= 4; i++) {
    plot['node' + i] = i <= mode ? { cx: left + span * i / mode, visibility: 'visible' }
      : { cx: left, visibility: 'hidden' }
  }
  return plot
}

export function numberText(value, lang) {
  return new Intl.NumberFormat(lang, { maximumFractionDigits: 3 }).format(value)
}

function intervalView(changes, lang) {
  const data = interval(changes)
  const number = n => numberText(n, lang)
  const [day, low, high, width] = [data.day, data.lower, data.upper, data.width].map(number)
  const br = lang === 'pt-BR'
  const findings = br
    ? { unknown: 'Sem observação', absent: 'Folha ausente', present: 'Folha visível' }
    : { unknown: 'No check', absent: 'Leaf absent', present: 'Leaf visible' }
  const widthUnit = br ? (data.width < 2 ? 'dia' : 'dias') : (data.width === 1 ? 'day' : 'days')
  const bounds = br
    ? `Depois da observação do dia ${low} e até a do dia ${high}, inclusive. Intervalo de ${width} ${widthUnit}.`
    : `After the day ${low} check and up to and including the day ${high} check. The window spans ${width} ${widthUnit}.`
  const reason = br ? {
    unknown: 'Sem uma nova observação, qualquer instante nesse intervalo ainda é possível.',
    absent: 'A folha ainda não era visível. A nova observação substitui o limite inicial.',
    present: 'A folha já era visível. A nova observação substitui o limite final.',
  } : {
    unknown: 'Without another check, any instant in this window still fits.',
    absent: 'The leaf was still absent. Move the earlier limit to the new check.',
    present: 'The leaf was already visible. Move the later limit to the new check.',
  }
  return {
    values: {
      day, settings: (br ? 'Dia ' : 'Day ') + day + ' · ' + findings[data.finding],
      bounds, reason: reason[data.finding],
      description: br
        ? `O tempo avança da esquerda para a direita, do dia 4 ao dia 6. No dia ${day} temos a opção “${findings[data.finding]}”. O trecho possível vai do círculo vazio em ${low} (instante excluído) ao círculo cheio em ${high} (instante incluído). A linha não marca o instante exato.`
        : `Time runs left to right from day 4 to day 6. The day ${day} setting is “${findings[data.finding]}”. A band joins an open circle at ${low} (excluded) to a solid circle at ${high} (included). The line does not identify an exact instant.`,
    },
    rows: data.rows.map(row => [findings[row.state], ...[row.lower, row.upper, row.width].map(number)]),
    selected: data.rows.findIndex(row => row.state === data.finding),
    plot: intervalPlot(data),
  }
}

// Compare one adjustment against the immediately preceding state. Reset
// and initial render have no prior state. This text is never stored.
function effect(data, previous, lang) {
  if (!previous) return ''
  const before = stringModes(previous)
  const changed = controls.string.map(field => field.key).filter(key => before[key] !== data[key])
  if (changed.length !== 1) return ''
  const br = lang === 'pt-BR'
  const from = numberText(before.frequency, lang) + ' Hz'
  const rise = data.frequency > before.frequency
  const direction = br ? (rise ? 'Subiu de ' : 'Caiu de ') : (rise ? 'Up from ' : 'Down from ')
  const explanations = br ? {
    length: ['A corda mais curta reduz o comprimento de onda.', 'A corda mais longa aumenta o comprimento de onda.'],
    mode: ['Com mais nós, o comprimento de onda diminui.', 'Com menos nós, o comprimento de onda aumenta.'],
    tension: ['A tensão maior aumenta a velocidade da onda.', 'A tensão menor diminui a velocidade da onda.'],
    density: ['Com menos massa por metro, a onda viaja mais rápido.', 'Com mais massa por metro, a onda viaja mais devagar.'],
  } : {
    length: ['A shorter string fits a shorter wavelength.', 'A longer string fits a longer wavelength.'],
    mode: ['More nodes mean a shorter wavelength.', 'Fewer nodes mean a longer wavelength.'],
    tension: ['Higher tension makes the wave travel faster.', 'Lower tension makes the wave travel more slowly.'],
    density: ['Less mass per metre makes the wave travel faster.', 'More mass per metre makes the wave travel more slowly.'],
  }
  return direction + from + '. ' + explanations[changed[0]][rise ? 0 : 1]
}

function stringView(changes, lang, previous) {
  const data = stringModes(changes)
  const number = n => numberText(n, lang)
  const [length, speed, frequency, wavelength, period] = [
    data.length, data.speed, data.frequency, data.wavelength, data.period,
  ].map(number)
  const { mode, nodes } = data
  const br = lang === 'pt-BR'
  return {
    values: {
      settings: length + ' m · ' + number(data.tension) + ' N · ' + number(data.density) + ' g/m',
      length: length + ' m', metres: data.length, frequency: frequency + ' Hz', mode, ratio: data.frequency / 100,
      bounds: br
        ? `Modo ${mode} · ${frequency} Hz · ${period} ms por ciclo`
        : `Mode ${mode} · ${frequency} Hz · ${period} ms per cycle`,
      effect: effect(data, previous, lang),
      reason: br
        ? `Velocidade da onda ${speed} m/s · Comprimento de onda ${wavelength} m`
        : `Wave speed ${speed} m/s · Wavelength ${wavelength} m`,
      description: br
        ? `Uma corda de ${length} m vibra no modo ${mode}. Há ${nodes} nós igualmente espaçados, contando as duas pontas fixas. Entre dois nós consecutivos cabe meia onda. A linha contínua e a tracejada mostram os extremos opostos do movimento. A altura do desenho é exagerada.`
        : `A ${length} m string vibrates in mode ${mode}. There are ${nodes} equally spaced nodes including both fixed ends. Each gap between nodes fits half a wavelength. Solid and dashed curves show opposite extremes of motion. The vertical scale is exaggerated.`,
    },
    rows: data.rows.map(row => [row.mode, row.wavelength, row.frequency, row.period].map(number)),
    selected: mode - 1,
    plot: stringPlot(data),
  }
}

export function simulationView(model, changes, lang, previous) {
  if (model === 'interval') return intervalView(changes, lang)
  if (model === 'string') return stringView(changes, lang, previous)
  throw new RangeError('Unknown model')
}


// Voluntary feedback on the notebook prompt. Test membership of each instant
// independently. No response is retained on reset or sent to a host.
export const possibleDays = Object.freeze(Array.from({ length: 10 }, (_, i) => 4 + i / 4))

export function compareInstants(changes, first, second, lang) {
  const { lower, upper } = interval(changes)
  const br = lang === 'pt-BR'
  if (first === null || second === null) {
    return br ? 'Escolha dois instantes para comparar ou consulte o exemplo resolvido.'
      : 'Choose two instants to compare or read the worked example.'
  }
  if (![first, second].every(value => possibleDays.includes(value))) {
    throw new RangeError('Choose an instant from the example')
  }
  const results = []
  for (const value of new Set([first, second])) {
    const day = numberText(value, lang)
    if (value <= lower) {
      results.push(br
        ? `No instante ${day} ainda não podia haver uma folha visível. Tente um instante depois de ${numberText(lower, lang)}.`
        : `Day ${day} is too early. Try an instant strictly after ${numberText(lower, lang)}, the last check without a visible leaf.`)
    } else if (value > upper) {
      results.push(br
        ? `O instante ${day} é tarde demais. A folha já estava visível em ${numberText(upper, lang)}. Esse limite pode entrar na resposta.`
        : `Day ${day} is too late. The leaf was visible by ${numberText(upper, lang)}. That endpoint itself can count.`)
    }
  }
  if (results.length) return results.join(' ')
  if (first === second) {
    return br ? 'Esse instante serve. Experimente outro dentro do intervalo para mostrar que há mais de uma possibilidade.'
      : 'That instant fits. Try a different second instant inside the window to show why there is more than one possibility.'
  }
  return br ? 'Os dois instantes cabem no intervalo. As observações não permitem escolher um dos dois. Que nova observação ajudaria?'
    : 'Both instants fit. These checks cannot distinguish them. What extra observation could help?'
}

function practice(root, trial) {
  const panel = root.querySelector('[data-practice]')
  if (!panel) return null
  const choices = [...panel.querySelectorAll('select')]
  const response = panel.querySelector('[role="status"]')
  const button = panel.querySelector('button')
  let state
  choices.forEach((choice, i) => { choice.value = trial.times?.[i] ?? '' })
  function compare() {
    trial.compared = true
    const [first, second] = choices.map(choice => choice.value === '' ? null : Number(choice.value))
    response.textContent = compareInstants(state, first, second, root.lang)
  }
  function revise() {
    trial.times = choices.map(choice => choice.value)
    if (trial.compared) compare()
  }
  button.addEventListener('click', compare)
  choices.forEach(choice => choice.addEventListener('change', revise))
  panel.hidden = false
  return {
    update(settings, reset) {
      state = settings
      if (reset) {
        choices.forEach(choice => { choice.value = '' })
        trial.times = []
        trial.compared = false
        response.textContent = ''
      } else revise()
    },
    destroy() {
      button.removeEventListener('click', compare)
      choices.forEach(choice => choice.removeEventListener('change', revise))
    },
  }
}

// A single path drives the diagram, description, result and table. Native
// selects expose all values to keyboard, switch and pointer users alike.
let groupNumber = 0
export function connectSimulation(root) {
  return attachSimulation(root, {})
}

function attachSimulation(root, trial) {
  const model = root.dataset.simulation
  const fields = controls[model]
  const task = practice(root, trial)
  const inputs = fields.map(({ key }) => {
    const element = root.querySelector(`[data-input="${key}"]`)
    if (element.matches('fieldset')) {
      const group = 'ok-activity-choice-' + ++groupNumber
      for (const radio of element.querySelectorAll('input')) radio.name = group
    }
    return element
  })
  const reset = root.querySelector('[data-reset]')
  function update(action) {
    const restoring = action === 'reset'
    const state = {}
    fields.forEach(({ key, values, initial }, index) => {
      const input = inputs[index]
      const value = restoring ? initial : trial.current?.[key] ?? initial
      if (input.matches('fieldset')) {
        if (action !== 'change') {
          for (const choice of input.querySelectorAll('input')) choice.checked = choice.value === value
        }
        state[key] = input.querySelector('input:checked').value
      } else {
        if (action !== 'change') input.value = String(value)
        state[key] = values.find(v => String(v) === input.value)
      }
    })
    // Changing edition is neither an adjustment nor a reset. Recompute
    // even the last cause and effect in the requested language.
    if (action === 'change') trial.before = trial.current
    if (restoring) trial.before = undefined
    trial.current = state
    const view = simulationView(model, state, root.lang, trial.before)
    task?.update(state, restoring)
    for (const element of root.querySelectorAll('[data-value]')) {
      element.textContent = view.values[element.dataset.value]
    }
    for (const element of root.querySelectorAll('[data-plot]')) {
      const attributes = view.plot[element.dataset.plot]
      for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value)
    }
    root.querySelectorAll('tbody tr').forEach((row, i) => {
      row.toggleAttribute('data-selected', i === view.selected)
      if (i === view.selected) row.setAttribute('aria-current', 'true')
      else row.removeAttribute('aria-current')
      row.querySelectorAll('bdi').forEach((cell, j) => { cell.textContent = view.rows[i][j] })
    })
    root.querySelector('[data-restored]').hidden = !restoring
  }
  const refresh = () => update('change')
  const restore = () => update('reset')
  inputs.forEach(input => input.addEventListener('change', refresh))
  reset.addEventListener('click', restore)
  root.querySelector('[data-live-controls]').hidden = false
  update('mount')
  return () => {
    inputs.forEach(input => input.removeEventListener('change', refresh))
    reset.removeEventListener('click', restore)
    task?.destroy()
  }
}

// Both views use the same ordered disclosures from a fixed lesson.
function retainDetails(root, next, selector = 'details') {
  const source = root.querySelectorAll(selector)
  next.querySelectorAll(selector).forEach((panel, i) => { panel.open = source[i]?.open })
}

// Keep a single trial private to this mount. Only renderers for the same
// lesson and revision can share it. No serialized answers or host callbacks.
export function connectLesson(root, connectPlayer) {
  const trial = {}
  let detachControls, detachPlayer
  function attach(chapter) {
    detachControls = attachSimulation(root.querySelector('[data-simulation]'), trial)
    detachPlayer = connectPlayer(root.querySelector('[data-player]'), stringPath, chapter)
  }
  function detach() {
    detachPlayer()
    detachControls()
  }
  attach(0)
  return {
    translate(next) {
      if (next.dataset.lab !== root.dataset.lab) throw new TypeError('Expected the same lesson')
      // The paired editions have the same ordered chapters and disclosures.
      // Stop sound and movement. The translated chapter waits for Play.
      const chapter = [...root.querySelectorAll('[data-chapter]')].findIndex(el => el.hasAttribute('aria-current'))
      retainDetails(root, next)
      next.querySelector('[data-text]').checked = root.querySelector('[data-text]').checked
      detach()
      root = next
      attach(Math.max(0, chapter))
    },
    destroy: detach,
  }
}
