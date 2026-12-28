// Playwright locator.evaluate predicate. Operates on a rendered surface, never on a listener.
// Report unmeasurable colors for inspection. Do not declare success on an image or blend.
(root, { targets, graphics, reduced, focus, inline }) => {
  const metrics = { text: 0, targets: 0, graphics: 0, lowestText: 21, inline: [], issues: [] };
  const style = element => getComputedStyle(element);
  const identify = element => element.id || element.localName + (element.className ? '.' + element.className : '');
  const flag = (element, message) => metrics.issues.push(identify(element) + ' ' + message);
  const displayed = node => node.checkVisibility({ visibilityProperty: true, opacityProperty: true });
  function brightness(value) {
    const match = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(value);
    if (!match) return null;
    const [r,g,b] = match.slice(1).map(coordinate => {
      const v = Number(coordinate) / 255;
      return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
    });
    return r * .2126 + g * .7152 + b * .0722;
  }
  const cache = new Map();
  function paper(node) {
    if (!node) return 1; // default opaque white browser canvas for the light fixture
    if (cache.has(node)) return cache.get(node);
    const css = style(node);
    let result = css.backgroundColor === 'rgba(0, 0, 0, 0)' ? paper(node.parentElement)
      : brightness(css.backgroundColor);
    if (css.backgroundImage !== 'none' || css.opacity !== '1' || css.mixBlendMode !== 'normal'
        || css.filter !== 'none') result = null;
    cache.set(node, result);
    return result;
  }
  function compare(node, color, surface, minimum, kind) {
    const ink = brightness(color);
    const backing = paper(surface);
    if (ink === null || backing === null) {
      flag(node, kind + ' contrast needs inspection');
      return;
    }
    const ratio = (Math.max(ink, backing) + .05) / (Math.min(ink, backing) + .05);
    if (ratio < minimum) flag(node, kind + ' contrast ' + ratio.toFixed(2) + ' below ' + minimum);
    if (kind === 'text') metrics.lowestText = Math.min(metrics.lowestText, ratio);
    if (kind === 'focus') metrics.focusContrast = ratio;
  }
  const doc = document.documentElement;
  if (!doc.lang) flag(doc, 'missing document language');
  if (doc.scrollWidth > doc.clientWidth) flag(doc, 'horizontal overflow ' + (doc.scrollWidth - doc.clientWidth));
  if (reduced && !matchMedia('(prefers-reduced-motion: reduce)').matches) flag(doc, 'motion setting not applied');
  for (const node of [root, ...root.querySelectorAll('*')]) {
    if (!displayed(node)) continue;
    const css = style(node);
    if (reduced && (css.scrollBehavior === 'smooth' ||
        [css.animationDuration, css.transitionDuration].some(v => v.split(',').some(t => parseFloat(t) > .001)))) {
      flag(node, 'motion remains enabled');
    }
    if ([...node.childNodes].some(n => n.nodeType === 3 && n.data.trim())) {
      const size = parseFloat(css.fontSize);
      const large = size >= 24 || (size >= 56 / 3 && Number(css.fontWeight) >= 700);
      compare(node, css.color, node, large ? 3 : 4.5, 'text');
      metrics.text++;
    }
    if (node.matches('img:not([alt])')) flag(node, 'missing alt attribute');
    if (node.matches('summary') && !node.innerText.trim() && !node.getAttribute('aria-label')
        && !node.getAttribute('aria-labelledby')) flag(node, 'empty disclosure');
    if (targets && node.matches(targets)) {
      const box = node.getBoundingClientRect();
      if (box.width < 24 || box.height < 24) {
        // Use the inline exception only for a caller-identified term in running prose.
        const parent = node.parentElement;
        const inText = inline && node.matches(inline) && css.display === 'inline' &&
          style(parent).display === 'inline' && [parent.previousSibling, parent.nextSibling]
            .some(n => n && n.nodeType === Node.TEXT_NODE && n.textContent.trim());
        if (inText) metrics.inline.push([identify(node), box.width, box.height]);
        else flag(node, 'target below 24 CSS pixels');
      }
      metrics.targets++;
    }
    if (graphics && node.matches(graphics)) {
      compare(node, css.backgroundColor, node.parentElement, 3, 'graphic');
      metrics.graphics++;
    }
  }
  if (focus) {
    const current = document.activeElement;
    const css = style(current);
    const box = current.getBoundingClientRect();
    if (!displayed(current) || box.bottom <= 0 || box.top >= innerHeight || box.right <= 0 || box.left >= innerWidth) {
      flag(current, 'focus outside viewport');
    }
    if (css.outlineStyle === 'none' || parseFloat(css.outlineWidth) < 2) flag(current, 'missing focus outline');
    else compare(current, css.outlineColor, current.parentElement, 3, 'focus');
  }
  return metrics;
}
