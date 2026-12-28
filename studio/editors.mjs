import { newPage, templates } from './notebook.mjs';
import { button, details, el, field, hint, literal, localizedOption, localText, row, select, textBox } from './dom.mjs';

function passagePicker(w, passages, targets) {
  const list = el('ol', { class: 'links' });
  const choices = select([...passages].map(([target, { page }]) =>
    [target, page.label.text + ' · ' + target]));
  for (const option of choices.options) localizedOption(option, passages.get(option.value).page.label, w);
  const add = button(w.add, () => {
    if (choices.value && !targets.includes(choices.value)) targets.push(choices.value);
    render();
    choices.focus();
  });
  function move(i, delta) {
    const [target] = targets.splice(i, 1);
    if (delta !== 0) targets.splice(i + delta, 0, target);
    render();
    const index = Math.min(i + delta, targets.length - 1);
    const item = list.children[index];
    (item?.querySelector('button:not(:disabled)') ?? choices).focus();
  }
  function render() {
    list.replaceChildren(...targets.map((target, i) => {
      const control = (name, step, disabled) => button(name, () => move(i, step), {
        disabled, class: 'link', 'aria-label': name + ' · ' + target,
      });
      return el('li', {}, literal(target), row(
        control(w.moveUp, -1, i === 0), control(w.moveDown, 1, i === targets.length - 1),
        control(w.unlink, 0, false)));
    }));
    for (const option of choices.options) option.disabled = targets.includes(option.value);
    choices.selectedIndex = [...choices.options].findIndex(o => !o.disabled);
    add.disabled = choices.selectedIndex === -1;
  }
  render();
  return el('fieldset', {}, el('legend', {}, w.passages), list,
    row(field(w.add, choices, true), add));
}

export function pageEditor({ w, passages, session, target, saved, popup }, { index, page, kind, project, template = 'open' }) {
  const starter = {
    interval: ['learning-object:two-notes/reason', 'learning-object:two-checks/predict', 'project:leaf-story/make'],
    roots: ['concept:plant-root/functions', 'concept:polynomial-root/substitute'],
  }[template];
  const targets = project ? [project.target, project.returnTo]
    : starter?.filter(id => passages.has(id)) ?? (target ? [target] : []);
  const draft = page ? structuredClone(page) : newPage(kind, targets);
  if (project?.target === 'project:leaf-story') template = 'interval';
  const inputs = {};
  const input = (key, rows, attrs) => {
    inputs[key] = textBox(draft[key], rows, attrs);
    return field(w[key], inputs[key]);
  };
  const content = el('div', {}, hint(w.optional), input('title', null, { required: true, autofocus: true }));
  if (draft.kind === 'project') {
    if (project) {
      const item = passages.get(project.target).page;
      content.append(el('strong', {}, localText(item.label, w)), el('p', {}, localText(item.summary, w)));
      for (const [i, text] of (item.details.hints ?? []).entries()) {
        content.append(details(w.hint + ' ' + (i + 1), hint(localText(text, w))));
      }
    }
    const prompts = el('div', { class: 'prompt' });
    const update = () => {
      const id = inputs.template.value;
      prompts.replaceChildren(el('p', {}, w[id + 'Prompt']), details(w.hint, hint(w[id + 'Hint'])),
        details(w.extension, hint(w[id + 'More'])));
    };
    inputs.template = select(templates.map(id => [id, w[id]]), page ? draft.template : template, { onchange: update });
    update();
    content.append(field(w.template, inputs.template), prompts,
      input('stage', null, { list: 'stages' }), hint(w.stageTip),
      el('datalist', { id: 'stages' }, w.stages.split('|').map(option => el('option', { value: option }))));
  }
  if (draft.kind !== 'collection') content.append(input('question', 2), input('hypothesis', 2));
  content.append(input('notes', 4));
  if (draft.kind !== 'collection') content.append(input('sources', 2), input('artifact', 2), hint(w.textOnly));
  content.append(passagePicker(w, passages, draft.targets));
  const title = page ? w.edit + ' · ' + w[draft.kind]
    : { note: w.newNote, project: w.newProject, collection: w.newCollection }[kind];
  return popup(w, title, content, {
    accept: w.save,
    run() {
      for (const [name, control] of Object.entries(inputs)) draft[name] = control.value;
      session.edit(index, draft);
    },
    done: () => saved('pages'),
  });
}

export function addToCollection(scope) {
  const { w, session, target, saved, popup } = scope;
  const options = session.snapshot().pages.map((page, index) => ({ page, index }))
    .filter(({ page }) => page.kind === 'collection' && !page.targets.includes(target));
  if (!options.length) return pageEditor(scope, { kind: 'collection' });
  const choices = select(options.map(({ page, index }) => [String(index), page.title]));
  const dialog = popup(w, w.addTo, el('div', {}, literal(target), field(w.collection, choices),
    button(w.newCollection, () => {
      dialog.close();
      pageEditor(scope, { kind: 'collection' });
    }, { class: 'link' })), {
    accept: w.save,
    run() {
      const index = Number(choices.value);
      const page = session.snapshot().pages[index];
      page.targets.push(target);
      session.edit(index, page);
    },
    done: () => saved('pages'),
  });
}

export function reflect({ w, session, target, saved, popup }) {
  const reflection = textBox('', 5, { required: true, autofocus: true });
  popup(w, w.reflect, el('div', {}, literal(target), hint(w.aboutReports), field(w.reflection, reflection)), {
    accept: w.save,
    run: () => session.dispatch({ type: 'reflect', target, reflection: reflection.value }),
    done: () => saved('selfReports'),
  });
}

export function demonstrate({ w, session, target, saved, popup }, offer = {}) {
  const activity = select(['explain', 'apply', 'create'].map(k => [k, w[k]]), offer.activity);
  const criterion = textBox(offer.criterion?.text ?? '', 3, { required: true,
    lang: offer.criterion?.lang, autofocus: !offer.criterion });
  const evidence = textBox('', 6, { required: true, autofocus: !!offer.criterion });
  const reference = offer.target ?? target;
  popup(w, w.evidence, el('div', {}, literal(reference), hint(w.aboutWork), field(w.activity, activity),
    field(w.criterion, criterion), offer.criterion?.fallback && hint(localText(offer.criterion, w)),
    field(w.work, evidence)), {
    accept: w.save,
    run: () => session.dispatch({ type: 'demonstrate', target: reference, activity: activity.value,
      criterion: criterion.value, evidence: evidence.value }),
    done: () => saved('demonstrations'),
  });
}
