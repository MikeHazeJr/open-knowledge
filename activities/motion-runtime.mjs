// The same equations and controller run in a host mount and the movable
// inspection document. No external clock, saved progress or measured data.
export const motionModels = Object.freeze({
  timing: Object.freeze({ initial: 1, step: 1, end: 4, duration: 4000 }),
  automaton: Object.freeze({ initial: 30, step: 30, end: 360, duration: 6000 }),
})

export function motionFrame(model, value) {
  if (!Object.hasOwn(motionModels, model) || !Number.isFinite(value)
      || value < 0 || value > motionModels[model].end) throw new RangeError('Invalid scene position')
  if (model === 'timing') {
    const u = value / 4
    // Compose the same linear position blend with two time functions.
    return { time: value, steady: 2 + 12 * u, eased: 2 + 12 * u * u * (3 - 2 * u) }
  }
  // Clockwise from the top. Positive mathematical height points up.
  const radians = value * Math.PI / 180
  const axis = n => Math.abs(n) < 1e-12 ? 0 : n
  return { angle: value, offset: axis(4 * Math.sin(radians)), height: axis(4 * Math.cos(radians)) }
}

export function motionPlot(model, value) {
  const frame = motionFrame(model, value)
  if (model === 'timing') {
    const along = x => `translate(${68 + (x - 2) * 32} 0)`
    return { steady: along(frame.steady), eased: along(frame.eased) }
  }
  // One centimetre is 18 drawing units in both directions. Keeping the
  // slot and pin on the same x coordinate is the sole kinematic constraint.
  const x = 260 + 18 * frame.offset
  return {
    wheel: `rotate(${value} 260 198)`,
    carriage: `translate(${x} 0)`,
    pin: `translate(${x} ${198 - 18 * frame.height})`,
  }
}

const activeMotion = new WeakMap()

export function connectMotion(root) {
  const model = root.dataset.motion
  const { initial, step, end, duration } = motionModels[model]
  const doc = root.ownerDocument
  const win = doc.defaultView
  const reduced = win.matchMedia('(prefers-reduced-motion: reduce)')
  let chosen = initial, stop, detach
  function bind() {
    const controller = new win.AbortController()
    const on = (element, type, listener) =>
      element.addEventListener(type, listener, { signal: controller.signal })
    const find = selector => root.querySelector(selector)
    const input = find('[data-time]')
    const text = find('[data-text]')
    const play = find('[data-run]')
    const status = find('[role=status]')
    const caption = find('[data-current-caption]')
    const description = find('[data-description] p')
    const detail = find('svg desc')
    const marks = [...root.querySelectorAll('tbody tr')]
    const script = [...root.querySelectorAll('[data-transcript] li')]
    const pieces = [...root.querySelectorAll('[data-motion-part]')]
    const controls = [...root.querySelectorAll('[data-step]')]
    let animation, playback, start

    function draw(value) {
      const pose = motionPlot(model, value)
      for (const node of pieces) node.setAttribute('transform', pose[node.dataset.motionPart])
    }

    function select(value, reset = false) {
      chosen = value
      const index = value / step
      const cue = script[index]
      const unitValue = marks[index].querySelector('bdi').textContent
      input.value = String(value)
      input.setAttribute('aria-valuetext', unitValue)
      find('[data-reading]').textContent = unitValue
      find('[data-restored]').hidden = !reset
      find('[data-result]').textContent = cue.querySelector('[data-summary]').textContent
      caption.textContent = cue.querySelector('[data-caption]').textContent
      description.textContent = detail.textContent = cue.querySelector('[data-visual]').textContent
      controls.forEach(button => {
        const next = value + Number(button.dataset.step)
        button.setAttribute('aria-disabled', String(next < 0 || next > end))
      })
      marks.forEach((row, i) => {
        row.toggleAttribute('data-selected', index === i)
        script[i].toggleAttribute('data-selected', index === i)
        if (index === i) row.setAttribute('aria-current', 'true')
        else row.removeAttribute('aria-current')
      })
      draw(value)
    }

    stop = () => {
      const wasPlaying = playback
      if (activeMotion.get(doc) === stop) activeMotion.delete(doc)
      win.cancelAnimationFrame(animation)
      playback = false
      root.removeAttribute('data-running')
      status.removeAttribute('aria-live')
      find('[data-nearest]').hidden = true
      // Announce the settled still once, after restoring polite status.
      if (wasPlaying) select(chosen)
      play.textContent = chosen === end ? play.dataset.replay : play.dataset.play
    }

    function still(value, reset) {
      stop()
      select(value, reset)
      play.textContent = chosen === end ? play.dataset.replay : play.dataset.play
    }

    function tick(time) {
      if (!playback) return
      const position = Math.max(0, Math.min(end, (time - start) * end / duration))
      if (position >= end) return still(end)
      // Numbers and captions describe the nearest marked still. Interpolate
      // the drawing with the model itself, never a linear tween of the SVG.
      const mark = Math.round(position / step) * step
      if (mark !== chosen) select(mark)
      draw(position)
      animation = win.requestAnimationFrame(tick)
    }

    function toggle() {
      if (playback) return stop()
      if (reduced.matches || text.checked) return
      activeMotion.get(doc)?.()
      activeMotion.set(doc, stop)
      status.setAttribute('aria-live', 'off')
      if (chosen === end) select(0)
      playback = true
      root.setAttribute('data-running', '')
      play.textContent = play.dataset.pause
      find('[data-nearest]').hidden = false
      start = win.performance.now() - duration * chosen / end
      animation = win.requestAnimationFrame(tick)
    }

    function display() {
      stop()
      const hidden = reduced.matches || text.checked
      if (hidden && doc.activeElement === play) input.focus()
      play.hidden = hidden
      find('[data-stills]').hidden = !hidden
      find('figure').hidden = text.checked
    }

    on(input, 'input', () => still(Number(input.value)))
    for (const button of controls) {
      on(button, 'click', () => {
        if (button.getAttribute('aria-disabled') !== 'true') still(chosen + Number(button.dataset.step))
      })
    }
    on(find('[data-reset]'), 'click', () => still(initial, true))
    on(play, 'click', toggle)
    on(reduced, 'change', display)
    on(text, 'change', () => {
      display()
      if (text.checked) {
        find('[data-description]').open = true
        find('[data-table]').open = true
      }
    })
    on(doc, 'visibilitychange', () => { if (doc.hidden) stop() })
    on(win, 'pagehide', stop)
    on(win, 'hashchange', stop)
    select(chosen)
    display()
    find('[data-live-controls]').hidden = false
    detach = () => { stop(); controller.abort() }
  }
  bind()
  return {
    translate(next) {
      if (next.dataset.motion !== model) throw new TypeError('Expected the same motion study')
      const panels = root.querySelectorAll('details')
      next.querySelectorAll('details').forEach((panel, i) => { panel.open = panels[i].open })
      next.querySelector('[data-text]').checked = root.querySelector('[data-text]').checked
      detach()
      root = next
      bind()
    },
    destroy() { detach() },
  }
}
