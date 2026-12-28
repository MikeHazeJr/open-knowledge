// Keep the visible workshop and its other launch edition in this document.
// The static language links still work without scripts and in new tabs.
let workshop = document.querySelector('.ok-shell')
const companion = document.querySelector('template[data-edition]')
const editions = new Map()
if (companion) editions.set(workshop.lang, workshop.cloneNode(true))
const lessons = new Map([...workshop.querySelectorAll('[data-lab]')].map(root =>
  [root.dataset.lab, attachLab(root)]))

document.addEventListener('change', ({ target }) => {
  if (target.matches('[data-text]:checked')) {
    target.closest('[data-lab]').querySelector('[data-description]').open = true
  }
})

async function prepareEdition(template) {
  if (!globalThis.DecompressionStream) return false
  const bytes = Uint8Array.from(atob(template.content.textContent), c => c.charCodeAt(0))
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  // Only the builder's second static workshop goes here. It has no script,
  // style or learner data. Never read markup from navigation or history.
  template.innerHTML = await new Response(stream).text()
  const copy = template.content.firstElementChild
  if (!copy?.matches('.ok-shell') || copy.lang !== template.dataset.edition) return false
  editions.set(copy.lang, copy)
  return true
}

function linkPassage(target) {
  function point(link, id) {
    const file = link.getAttribute('href').split('#')[0]
    link.setAttribute('href', file + (id ? '#' + id : ''))
  }
  for (const link of workshop.querySelectorAll('[data-switch]')) {
    point(link, target?.id)
  }
  for (const nav of workshop.querySelectorAll('.ok-languages[data-section]')) {
    const id = nav.dataset.section
    const section = document.getElementById(id)
    const inside = target?.id.startsWith(id + '/') || section?.contains(target)
    for (const link of nav.querySelectorAll('a')) point(link, inside ? target.id : id)
    const alternate = section?.querySelector('.ok-index a[hreflang]')
    if (alternate) point(alternate, inside ? target.id : id + '-model')
  }
}

function syncPassage(hash = location.hash) {
  // A native fragment link can start a new entry with automatic scroll
  // restoration. Keep Back from scrolling to its language menu.
  if (companion) {
    try { history.scrollRestoration = 'manual' } catch { /* Optional. */ }
  }
  const target = document.getElementById(hash.slice(1))
  linkPassage(target)
  if (!target) return
  target.focus({ preventScroll: true })
  target.scrollIntoView({ block: 'start' })
  return target
}

function showEdition(lang) {
  if (lang !== workshop.lang && editions.has(lang)) {
    const next = editions.get(lang).cloneNode(true)
    const terms = workshop.querySelectorAll('.ok-term[open] > summary[id]')
    // Only the example catalog uses the record helper from simulations.mjs.
    if (workshop.querySelector('.ok-record')) {
      retainDetails(workshop, next, '.ok-record .ok-data details, .ok-record .ok-project > details')
    }
    workshop.replaceWith(next)
    workshop = next
    document.documentElement.lang = lang
    document.querySelector('title').lang = lang
    document.title = 'Open Knowledge · ' + next.querySelector('h1').textContent
    for (const term of terms) {
      const summary = document.getElementById(term.id)
      if (summary?.matches('.ok-term > summary')) summary.parentElement.open = true
    }
    for (const root of next.querySelectorAll('[data-lab]')) {
      lessons.get(root.dataset.lab).translate(root)
    }
  }
}

if (companion) {
  const ready = prepareEdition(companion).catch(() => false)
  ready.then(available => {
    if (available) return
    document.getElementById('fresh-copy').hidden = false
    for (const link of workshop.querySelectorAll('a[hreflang]:not([aria-current])')) {
      link.setAttribute('aria-describedby', 'fresh-copy')
    }
  })
  let writable = true
  function remember(edition, hash) {
    try { history.replaceState({ edition }, '', hash || location.href) }
    catch { /* A working history is optional. */ }
  }
  function visit(lang, hash) {
    showEdition(lang)
    const target = syncPassage(hash)
    if (!hash) document.getElementById('top').focus()
    // Swapping editions replaces the :target node. WebKit can also keep
    // the previous target on a same-language traversal. Reapply only a
    // missing target so a resulting popstate never repeats the navigation.
    if (target && !target.matches(':target')) {
      location.replace(hash)
      // Firefox can clear the entry's language during fragment navigation.
      if (writable) remember(lang, hash)
    }
  }
  // Follow a direct interaction even without a fragment. Simply tabbing
  // through other chapters and prompts to reach a link keeps the passage.
  function usedPassage(event) {
    const heading = event.target.closest('[data-passage][id]')
      || event.target.closest('[data-motion]')?.querySelector('h2[id]')
      || event.target.closest('[data-lab] section')?.querySelector(':scope > h3[id]')
      || event.target.closest('[data-lab] header')?.closest('.ok-book')
      || event.target.closest('.ok-record details')?.closest('.ok-record').querySelector('h3[id]')
    if (heading) linkPassage(heading)
  }
  document.addEventListener('change', usedPassage)
  document.addEventListener('click', usedPassage)
  document.addEventListener('click', async event => {
    const link = event.target.closest('a[hreflang]')
    if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey
        || event.shiftKey || event.altKey || !['en', 'pt-BR'].includes(link.hreflang)) return
    event.preventDefault()
    if (!await ready) return location.assign(link.href)
    const { hreflang: lang, hash, href } = link
    if (writable && (lang !== workshop.lang || hash !== location.hash)) {
      // History receives only the public language and passage. Local files
      // may forbid even a sibling filename, or all History API writes.
      const state = { edition: lang }
      remember(workshop.lang, hash)
      try { history.pushState(state, '', href) }
      catch {
        try { history.pushState(state, '', hash || '#top') }
        catch { writable = false }
      }
    }
    visit(lang, hash)
  })
  addEventListener('popstate', event => {
    const lang = event.state?.edition
    if (writable && editions.has(lang)) visit(lang, location.hash)
  })
}

addEventListener('hashchange', () => syncPassage())
addEventListener('pageshow', () => syncPassage())
