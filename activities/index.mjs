import { insert } from './html.mjs'
import { objectCard } from './objects.mjs'

export { activityStrings } from './strings.mjs'

// This entry point has no access to the example labs or to a private store.
// The host owns routes and may call focus() after Back or a locale switch.
export function mountActivity(container, { page, locale, skill, project, onNavigate, onProject }) {
  const root = insert(container, objectCard({ page, locale, skill, project }))

  function route(event) {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey
        || event.shiftKey || event.altKey) return
    const link = event.target.closest('a[data-target]')
    if (!link || !root.contains(link)) return
    const open = link.hasAttribute('data-project') ? onProject ?? onNavigate : onNavigate
    if (typeof open !== 'function') return
    event.preventDefault()
    open(link.dataset.target, { returnTo: link.dataset.return })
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
