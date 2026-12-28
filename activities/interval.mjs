// Resolve the v1 boundary after catalog validation. This is not an importer.
// The original prompt, string cells and term runs must survive intact.
export const windowPaths = Object.freeze({
  notes: 'learning-object:two-notes/reason',
  table: 'learning-object:two-checks/predict',
  skill: 'skill:bound-an-event',
  project: 'project:leaf-story',
})

const slug = '[a-z][a-z0-9]*(?:-[a-z0-9]+)*'
const route = new RegExp('^(?:learning-object|concept|skill|project):' + slug + '(?:/' + slug + '){0,2}$')

export function canonical(target) {
  if (typeof target !== 'string' || !route.test(target)) throw new TypeError('Expected a canonical activity target')
  return target
}

function record(page, kind) {
  if (!page || !['example', 'draft', 'published'].includes(page.mode)
      || !canonical(page.id).startsWith(kind + ':') || page.id.includes('/')
      || canonical(page.target).split('/')[0] !== page.id || !page.levels?.length) {
    throw new TypeError('Expected a resolved ' + kind)
  }
  for (const level of page.levels) {
    if (!canonical(level.target).startsWith(page.id + '/') || !Array.isArray(level.body) || !level.body.length) {
      throw new TypeError('Expected a resolved passage')
    }
  }
  return page
}

function sameEdition(page, other) {
  return page.mode === other?.mode && page.label.requested === other?.label?.requested
}

export function learningObject({ page, skill, project }) {
  record(page, 'learning-object')
  const { objective, representation } = page.details
  if (!canonical(objective).startsWith('skill:') || objective.includes('/')) {
    throw new TypeError('Expected a skill ID')
  }
  if (representation?.kind === 'table') {
    const { origin, columns, rows } = representation
    if (origin !== 'fictional' || !Array.isArray(columns) || columns.length < 2
        || !Array.isArray(rows) || !rows.length
        || rows.some(row => !Array.isArray(row) || row.length !== columns.length
          || row.some(cell => typeof cell !== 'string'))) {
      throw new TypeError('Expected a rectangular fictional v1 table')
    }
  } else if (representation?.kind !== 'text') {
    throw new TypeError('Unsupported v1 representation')
  }
  return {
    page, representation, objective,
    skill: sameEdition(page, skill) && skill.id === objective ? record(skill, 'skill') : null,
    project: sameEdition(page, project) && project.details?.uses?.includes(page.id)
      ? record(project, 'project') : null,
  }
}

// The worked day-4/day-6 story belongs to this exact example. A different
// objective, revision or set of cells must never receive its derived feedback.
export function windowExample({ notes, table, skill, project }) {
  for (const [key, page] of Object.entries({ notes, table, skill, project })) {
    if (page?.target !== windowPaths[key] || page.mode !== 'example' || page.details.editorial.revision !== 1) {
      throw new TypeError('Expected the revision-1 observation example')
    }
  }
  const pair = [notes, table].map(page => learningObject({ page, skill, project }))
  if (pair.some(item => !item.skill || !item.project || item.objective !== windowPaths.skill)
      || pair[0].representation.kind !== 'text' || pair[1].representation.kind !== 'table'
      || JSON.stringify(pair[1].representation.rows) !== '[["4","2","0"],["6","2","1"]]'
      || !project.details.hints?.length) {
    throw new TypeError('Observation example changed. Review the model before reuse.')
  }
  return pair
}
