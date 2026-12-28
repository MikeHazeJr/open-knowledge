// Static inspection host only. Keep native links, including when scripts
// are off. Preserve a known fragment on a language switch and on Back.
for (const root of document.querySelectorAll('[data-simulation]')) connectSimulation(root)
for (const root of document.querySelectorAll('[data-player]')) connectPlayer(root, stringPath)

function syncPassage() {
  const target = document.getElementById(location.hash.slice(1))
  for (const link of document.querySelectorAll('[data-switch]')) {
    link.hash = target ? target.id : ''
  }
  if (!target) return
  target.focus({ preventScroll: true })
  target.scrollIntoView({ block: 'start' })
}

addEventListener('hashchange', syncPassage)
addEventListener('pageshow', syncPassage)
