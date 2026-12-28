# Activity interfaces for integration review

The browser boundary is a **resolved page**, produced by
[`Reader.read`](../knowledge/reader.py) from an already validated catalog.
It never accepts an unchecked catalog, a publication override, a learner
snapshot or a media URL. All calls are local.

## Reader and studio

Load `activities/activities.css` once. The component root is
`.ok-activity`. Give it its own empty element.

```js
import { mountActivity } from './activities/index.mjs'

const view = mountActivity(container, {
  page, locale, skill, project,
  onNavigate(target, { returnTo }) { reader.open(target, { returnTo }) },
  onProject(target, { returnTo }) { studio.open(target, { returnTo }) },
})
// When leaving this page
view.destroy()
```

- M2 owns resolution, route changes, language choice, Back and focus.
  `page` is a learning object at its canonical ID, level or term.
  `locale` defaults to the page's requested language. Optional `skill` and
  `project` are separate resolved pages from the same edition. Match
  `details.objective` and the project's `details.uses` by ID. Unrelated
  pages are never used as guidance. Optional links default to canonical
  fragments. Ordinary activation can be handled in the host via `onNavigate`.
  Preserve the exact term's `returnTo` on detours.
- M5 may supply `onProject` for an explicit project action. It takes the
  canonical project target and the source passage only. It receives no
  answers, timestamps, evidence or learner IDs. Opening a project implies
  no save, enrollment or demonstration. Keep ordinary reading available
  if the studio is absent.
- M3 can supply v1 text and fictional tables, independently resolved skill
  criteria and optional project hints. The example uses
  `learning-object:two-notes/reason`, `learning-object:two-checks/predict`,
  `skill:bound-an-event` and `project:leaf-story`. Never infer an experiment
  from a label or parse numbers out of an unrelated table.
- M6 can consume the named `activityStrings` export, keyed by `en` and
  `pt-BR`. Keep keys scoped to the activity UI. Preserve per-field
  `lang`, `dir`, `requested`, `fallback` and the native control names.
  Localized examples remain separate from reviewed catalog coverage.

Only the integration owner changes shared contracts, CI and milestone records.
Test the exact combined revision again after integration. No other lane has to
adopt the inspection host.
