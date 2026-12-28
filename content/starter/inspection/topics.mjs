// Only the fixed inspection build appends this module to the Atlas source.
// Reuse its resolver, route transitions, localization and history. No model
// is bound to this selection, including on direct workshop links.
const topicInspection = {
  index(data) {
    if (data.mode !== 'draft' || data.editorial.revision !== 8 ||
        data.editorial.rights !== 'trial-compilation') throw new Error('Expected the fixed draft');
    return indexAtlas(data);
  },
  matches: () => false,
};

function topicMenu({menu, catalog, locale, open}) {
  const header = menu.closest('header');
  const notice = header.querySelector('.notice');
  const pt = locale === 'pt-BR';
  const lang = pt ? 'pt-BR' : 'en';
  const title = pt ? '122 conceitos' : '122 concepts';
  const machine = pt ? 'Tradução automática sem revisão' : 'Unreviewed machine translation';
  const status = (pt ? 'Rascunho privado · Não distribuir' : 'Private draft · Do not distribute') +
    ' · * ' + machine;
  const button = node('button', {type: 'button', id: 'all-topics', 'aria-haspopup': 'dialog'}, title);
  notice.classList.add('topic-notice');
  notice.firstElementChild.replaceWith(node('span', {lang}, status));
  // Inline term visits update the current return target without repainting
  // the header. The opener must use the latest navigation callback.
  const previous = notice.querySelector('#all-topics');
  if (previous) previous.replaceWith(button);
  else notice.append(button);
  button.addEventListener('click', () => {
    const view = catalog.view(lang);
    const compare = new Intl.Collator(lang);
    const groups = new Map([...catalog.taxa.domains.keys()].map(id => [id, []]));
    for (const id of catalog.rows.keys()) {
      if (!id.startsWith('concept:')) continue;
      const item = view.title(id);
      groups.get(item.domains[0].id).push(item);
    }
    const dialog = node('dialog', {id: 'topic-index', lang, closedby: 'any',
      'aria-labelledby': 'topic-title', 'aria-describedby': 'topic-status'});
    const close = node('button', {type: 'button', class: 'secondary', id: 'topic-close',
      click: () => dialog.close()}, pt ? 'Fechar' : 'Close');
    const selector = node('select', {id: 'topic-subject'},
      node('option', {value: ''}, pt ? 'Todas as áreas' : 'All subjects'));
    const list = node('div', {class: 'topic-groups'});
    for (const [id, items] of groups) {
      const subject = view.taxon('domains', id).text;
      selector.append(node('option', {value: id}, subject + ' (' + items.length + ')'));
      items.sort((a, b) => compare.compare(a.label.text, b.label.text));
      list.append(node('section', {'data-group': id},
        node('h3', {}, subject, node('span', {}, items.length)),
        node('ul', {}, items.map(item => {
          const label = item.label;
          const link = node('a', {href: '?lang=' + lang + '#' + item.id, 'data-topic': item.id},
            node('bdi', {lang: label.lang}, label.text),
            label.method === 'machine' && node('sup', {class: 'unreviewed', 'aria-hidden': 'true'}, '*'),
            node('span', {class: 'sr'}, ' · ', subject, label.method === 'machine' && [' · ', machine]));
          link.addEventListener('click', event => {
            if (event.button || event.altKey || event.metaKey || event.shiftKey || event.ctrlKey) return;
            dialog.close();
            if (open({target: item.id, locale: lang})) event.preventDefault();
          });
          return node('li', {}, link);
        }))));
    }
    selector.addEventListener('change', () => {
      for (const section of list.querySelectorAll('section')) {
        section.hidden = !!selector.value && section.dataset.group !== selector.value;
      }
    });
    list.append(node('button', {type: 'button', class: 'secondary', click: () => dialog.close()},
      pt ? 'Fechar' : 'Close'));
    dialog.append(node('div', {class: 'topic-tools'},
      node('h2', {id: 'topic-title'}, title), close,
      node('label', {}, pt ? 'Área principal' : 'Primary subject', selector)),
      node('p', {id: 'topic-status'}, status), list);
    dialog.addEventListener('close', () => dialog.remove(), {once: true});
    header.append(dialog);
    dialog.showModal();
  });
}

launchAtlas({onReader: topicMenu}, topicInspection);
