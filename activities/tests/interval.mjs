import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { test } from 'node:test'
import { activityStrings, mountActivity } from '../index.mjs'
import { windowExample, windowPaths, learningObject } from '../interval.mjs'
import { objectCard } from '../objects.mjs'
import { languageFor } from '../strings.mjs'

function read(target, locale = 'en') {
  return JSON.parse(execFileSync('python3', [
    '-m', 'knowledge', 'read', '--preview', target, '--locale', locale,
  ], { encoding: 'utf8' }))
}

function fixture(locale) {
  return Object.fromEntries(Object.entries(windowPaths).map(([key, path]) => [key, read(path, locale)]))
}

const en = fixture('en')
const br = fixture('pt-BR')
const card = opts => String(objectCard(opts))

test('compare two real CLI prompts, shared objective and separately resolved hints', () => {
  for (const edition of [en, br]) {
    const previous = structuredClone(edition)
    const pair = windowExample(edition)
    for (const options of pair) {
      const markup = card(options)
      assert.ok(markup.includes(options.page.levels[0].body[0]))
      assert.ok(markup.includes(edition.skill.details.criterion.text))
      for (const hint of edition.project.details.hints) assert.ok(markup.includes(hint.text))
    }
    assert.ok(!card(pair[0]).includes('<table>'))
    const markup = card(pair[1])
    assert.ok(markup.includes(edition.table.details.representation.caption.text))
    assert.equal(markup.match(/scope="col"/g).length, 3)
    assert.equal(markup.match(/scope="row"/g).length, 2)
    assert.deepEqual(edition, previous)
  }
  assert.equal(typeof mountActivity, 'function')
})

test('preserve source fallback and visible language, with no regional substitution', () => {
  assert.match(card({ page: br.notes }), /Idioma solicitado pt-BR. Texto em en/)
  assert.match(card({ page: br.table }), /Tradução sem revisão/)
  assert.match(card({ page: read('learning-object:seedling-stages/compare') }), /Requested en. Showing pt-BR/)
  assert.equal(languageFor('pt-PT').lang, 'en')
  assert.equal(languageFor('PT-br').lang, 'pt-BR')
  assert.equal(languageFor('pt').lang, 'en')
  assert.deepEqual(Object.keys(activityStrings.en), Object.keys(activityStrings['pt-BR']))
  for (const ui of Object.values(activityStrings)) assert.ok(Object.values(ui).every(value => value.trim()))
  const arabic = card({ page: read(windowPaths.table, 'ar') })
  assert.match(arabic, /lang="ar" dir="rtl"/)
  assert.match(arabic, /Controls in en for this ar view/)
})

test('render arbitrary string cells and runs as inert text', () => {
  const page = structuredClone(en.table)
  page.details.representation.rows[0][0] = '04'
  page.details.representation.rows[0][1] = '"><img src=x>'
  page.levels[0].body.push('<script>sample</script>', { text: 'x − 3', dir: 'ltr', lang: 'zxx' })
  const markup = card({ page })
  assert.match(markup, /<bdi>04<\/bdi>/)
  assert.match(markup, /&quot;&gt;&lt;img/)
  assert.doesNotMatch(markup, /<(script|img)/)
  assert.match(markup, /<bdi lang="zxx" dir="ltr">x − 3<\/bdi>/)
})

test('reject changed worked examples but leave unrelated v1 learning objects independent', () => {
  for (const mutate of [
    data => { data.table.details.objective = 'skill:other' },
    data => { data.project.details.uses = [data.table.id] },
    data => { data.skill.details.editorial.revision += 1 },
    data => { data.table.details.representation.rows[1][2] = '0' },
    data => { data.notes.mode = 'draft' },
    data => { data.project.details.hints = [] },
  ]) {
    const data = structuredClone(en)
    mutate(data)
    assert.throws(() => windowExample(data), TypeError)
  }
  const page = structuredClone(en.table)
  page.details.objective = 'skill:other'
  const { skill, project } = learningObject({ page, skill: en.skill, project: br.project })
  assert.equal(skill, null)
  assert.equal(project, null)
  assert.ok(card({ page }).includes('href="#skill:other"'))
  assert.ok(!card({ page }).includes('day 5 check and by'))
})

test('unsupported or malformed representations cannot masquerade as v1', () => {
  for (const mutate of [
    rep => { rep.kind = 'simulation' }, rep => { rep.rows[0].pop() },
    rep => { rep.origin = 'observed' }, rep => { rep.rows[0][1] = 2 },
  ]) {
    const page = structuredClone(en.table)
    mutate(page.details.representation)
    assert.throws(() => card({ page }), TypeError)
  }
  const page = read('learning-object:seedling-stages/compare')
  page.levels[0].body[1].target = 'other:bad'
  assert.throws(() => card({ page }), TypeError)
})
