// Local display fixture. No history, storage, services, pointer-only actions or animation.
(() => {
  const panels = Array.from(document.querySelectorAll('[data-panel]'));
  const choices = document.querySelector('nav');
  const buttons = Array.from(choices.querySelectorAll('button'));
  let rows = 2, cols = 3;
  function render(panel) {
    panel.querySelector('.rows').value = String(rows);
    panel.querySelector('.cols').value = String(cols);
    const tiles = panel.querySelector('.tiles');
    tiles.style.setProperty('--cols', String(cols));
    tiles.replaceChildren(...Array.from({ length: rows * cols }, () => document.createElement('span')));
    for (const cell of panel.querySelectorAll('[data-pair]')) {
      if (cell.dataset.pair === rows + '-' + cols) cell.setAttribute('aria-current', 'true');
      else cell.removeAttribute('aria-current');
    }
    const status = panel.querySelector('output');
    status.textContent = status.dataset.pattern.replace('{rows}', rows)
      .replace('{cols}', cols).replace('{count}', rows * cols);
  }
  function language(lang) {
    document.documentElement.lang = lang;
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.lang === lang));
    for (const panel of panels) {
      panel.hidden = panel.lang !== lang;
      if (!panel.hidden) {
        document.title = panel.querySelector('h1').textContent;
        choices.setAttribute('aria-label', panel.querySelector('.language span').textContent);
        render(panel);
      }
    }
  }
  for (const panel of panels) {
    panel.querySelectorAll('.interactive').forEach(el => { el.hidden = false; });
    panel.addEventListener('change', () => {
      rows = Number(panel.querySelector('.rows').value);
      cols = Number(panel.querySelector('.cols').value);
      render(panel);
    });
    panel.querySelector('.controls button').addEventListener('click', () => {
      rows = 2;
      cols = 3;
      render(panel);
    });
  }
  buttons.forEach(button => button.addEventListener('click', () => language(button.lang)));
  language('en');
  choices.hidden = false;
})();
