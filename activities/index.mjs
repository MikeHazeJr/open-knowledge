import { insert } from './html.mjs'
import { objectCard } from './objects.mjs'

export { activityKeys, activityStrings } from './strings.mjs'

// This entry point has no access to the example labs or to a private store.
// The host owns routes and may call focus() after Back or a locale switch.
export function mountActivity(container, { page, locale, skill, project, onNavigate, onProject }) {
  const root = insert(container, objectCard({ page, locale, skill, project }))

  function route(event) {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey
        || event.shiftKey || event.altKey) return
    const link = event.target.closest('a[data-target]')
    if (!link || !root.contains(link)) return
    const target = link.dataset.target
    const returnTo = link.dataset.return
    if (!link.hasAttribute('data-project') || typeof onProject !== 'function') {
      if (typeof onNavigate !== 'function') return
      event.preventDefault()
      onNavigate(target, { returnTo })
      return
    }
    // If a studio cannot start, the canonical project is still readable.
    // Ignore late failures after a host has moved to a different view.
    function readProject() {
      if (!root.isConnected) return
      if (typeof onNavigate === 'function') onNavigate(target, { returnTo })
      else root.ownerDocument.defaultView.location.hash = target
    }
    event.preventDefault()
    let result
    try {
      result = onProject(target, { returnTo })
    } catch {
      readProject()
      return
    }
    Promise.resolve(result).then(value => {
      if (value === false) readProject()
    }, readProject)
  }

  root.addEventListener('click', route)
  return {
    focus(target = page.target) {
      const node = [...root.querySelectorAll('[data-passage]')].find(el => el.dataset.passage === target)
      if (!node || !root.isConnected) return false
      node.focus()
      return node.ownerDocument.activeElement === node
    },
    destroy() {
      root.removeEventListener('click', route)
      root.remove()
    },
  }
}
