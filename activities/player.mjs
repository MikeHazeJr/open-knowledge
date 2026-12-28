// Captions are the narration script. No recording, remote voice, microphone,
// external media or learner input is used. Narration is always opt-in.
const activePlayers = new WeakMap()

export function localNarrator(voices, lang) {
  const local = voices.filter(voice => voice.localService === true)
  const sameTag = local.find(voice => voice.lang.toLowerCase() === lang.toLowerCase())
  if (sameTag) return sameTag
  return lang === 'en' ? local.find(voice => /^en-/i.test(voice.lang)) : undefined
}

export function connectPlayer(root, stringPath, chapter = 0) {
  const doc = root.ownerDocument
  const win = doc.defaultView
  const controls = root.querySelector('[data-player-controls]')
  const frames = [...root.querySelectorAll('[data-frame]')]
  const chapters = [...root.querySelectorAll('[data-chapter]')]
  const transcript = [...root.querySelectorAll('[data-transcript] li')]
  const captions = root.querySelector('[data-captions]')
  const play = root.querySelector('[data-play]')
  const narration = root.querySelector('[data-narrate]')
  const missing = root.querySelector('[data-voice-missing]')
  const error = root.querySelector('[data-voice-failed]')
  const textOnly = root.closest('[data-lab]').querySelector('[data-text]')
  const reduced = win.matchMedia('(prefers-reduced-motion: reduce)')
  let synth, voice
  let index = chapter, state = 'start', elapsed = 0, began = 0
  let timer, animation, speaking
  let generation = 0

  function voicesChanged() {
    try {
      voice = localNarrator(synth?.getVoices() || [], root.lang)
    } catch {
      voice = undefined
    }
    narration.closest('label').hidden = !voice
    if (!voice) narration.checked = false
    missing.hidden = Boolean(voice)
  }

  function show() {
    frames.forEach((frame, i) => {
      frame.hidden = index !== i
      if (i === index) chapters[i].setAttribute('aria-current', 'step')
      else chapters[i].removeAttribute('aria-current')
      transcript[i].toggleAttribute('data-selected', index === i)
    })
    root.dataset.state = state
    play.textContent = play.dataset[state]
    captions.setAttribute('aria-live', speaking ? 'off' : 'polite')
  }

  function draw(time, still = false) {
    if (textOnly.checked) return
    const frame = frames[index]
    const wave = frame.querySelector('[data-wave]')
    if (wave) {
      // One cycle in 3.2 s at 100 Hz and 1.6 s at 200 Hz. This is a
      // constant slow-down, not a real-time rendering at audio frequency.
      const phase = still ? 0 : time / 3200 * 2 * Math.PI * Number(wave.dataset.ratio)
      wave.setAttribute('d', stringPath(Number(wave.dataset.wave), phase, Number(wave.dataset.length)))
    }
    for (const stroke of frame.querySelectorAll('[data-trace]')) {
      const length = stroke.getTotalLength()
      stroke.setAttribute('stroke-dasharray', length)
      stroke.setAttribute('stroke-dashoffset', still ? 0 : length * Math.max(0, 1 - time / 1500))
    }
  }

  function motion() {
    win.cancelAnimationFrame(animation)
    if (textOnly.checked) return
    if (reduced.matches) {
      draw(0, true)
      return
    }
    if (state !== 'playing') return
    const time = elapsed + win.performance.now() - began
    draw(time)
    // A completed leader line needs no redraws while its caption stays up.
    if (time < 1500 || frames[index].querySelector('[data-wave]')) {
      animation = win.requestAnimationFrame(motion)
    }
  }

  function stopCue() {
    generation++
    win.clearTimeout(timer)
    win.cancelAnimationFrame(animation)
    if (speaking) {
      speaking.onend = speaking.onerror = null
      speaking = undefined
      synth.cancel()
    }
    if (activePlayers.get(doc) === pause) activePlayers.delete(doc)
  }

  function pause() {
    if (state !== 'playing') return
    elapsed += win.performance.now() - began
    stopCue()
    state = 'paused'
    show()
  }

  function finish() {
    stopCue()
    draw(0, true)
    elapsed = 0
    if (index === frames.length - 1) {
      state = 'done'
      show()
    } else {
      index++
      begin()
    }
  }

  function begin() {
    // At most one player in this document can be speaking or advancing.
    activePlayers.get(doc)?.()
    activePlayers.set(doc, pause)
    const current = ++generation
    state = 'playing'
    began = win.performance.now()
    const frame = frames[index]
    const text = frame.querySelector('[data-caption]').textContent.trim()
    const duration = Number(frame.dataset.duration)
    function fallback() {
      if (current !== generation) return
      stopCue()
      narration.checked = false
      error.hidden = false
      elapsed = 0
      begin()
    }
    if (narration.checked && voice) {
      // A resumed narration repeats the current sentence. Avoid globally
      // cancelling someone else's speech when this player does not own it.
      if (synth.speaking || synth.pending) return fallback()
      elapsed = 0
      try {
        speaking = new win.SpeechSynthesisUtterance(text)
        speaking.lang = voice.lang
        speaking.voice = voice
        speaking.onend = () => {
          if (current !== generation) return
          speaking = undefined
          finish()
        }
        speaking.onerror = fallback
        timer = win.setTimeout(fallback, duration * 3)
        show()
        motion()
        synth.speak(speaking)
      } catch {
        fallback()
      }
    } else {
      show()
      motion()
      timer = win.setTimeout(finish, Math.max(0, duration - elapsed))
    }
  }

  function toggle() {
    if (state === 'playing') return pause()
    if (state === 'done') index = 0
    begin()
  }

  function jump(event) {
    const button = event.target.closest('[data-chapter]')
    if (!button || !root.contains(button)) return
    const wasPlaying = state === 'playing'
    stopCue()
    index = chapters.indexOf(button)
    elapsed = 0
    state = 'start'
    show()
    draw(0, true)
    if (wasPlaying) begin()
  }

  function switchVoice() {
    error.hidden = true
    if (state === 'playing') {
      stopCue()
      elapsed = 0
      begin()
    }
  }

  function visibility() {
    if (doc.hidden) pause()
  }

  try {
    if (win.SpeechSynthesisUtterance) synth = win.speechSynthesis
  } catch {
    // Core playback and every chapter remain available without the service.
  }
  const abort = new win.AbortController()
  const options = { signal: abort.signal }
  synth?.addEventListener('voiceschanged', voicesChanged, options)
  reduced.addEventListener('change', motion, options)
  textOnly.addEventListener('change', motion, options)
  play.addEventListener('click', toggle, options)
  narration.addEventListener('change', switchVoice, options)
  controls.addEventListener('click', jump, options)
  doc.addEventListener('visibilitychange', visibility, options)
  win.addEventListener('pagehide', pause, options)
  voicesChanged()
  show()
  controls.hidden = false
  return () => {
    stopCue()
    state = 'start'
    abort.abort()
  }
}
