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
  onProject(target, { returnTo }) { return studio.onProject(target, { returnTo }) },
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

## Focus and optional services

Call `view.focus(target)` after mounting to restore a canonical heading or
term. It returns false for a missing passage and does not move focus to a
substitute. A host can keep its own DOM IDs. The mount marks elements with
`data-passage` and queries only its own subtree. The standalone host uses
the same renderer with canonical IDs. Preserve M2's selected query, language,
scroll position, focused term and network state in M2 on a detour.
Use `view.destroy()` on departure. Repeating it is safe.

Omit `onProject` to use normal reading. If a supplied callback returns
false, throws or rejects while the activity is still mounted, the canonical
project opens via `onNavigate` or its fragment. Successful project callbacks
need no return value. M5 owns any follow-up discussion of saving, resuming
or deleting a project. The control never passes learner answers.

At M5 revision `d7d2f3155cc121113faddbc35fbeb34debce25fe`, set the studio's
current passage and edition via its initial context or a successful
`studio.passage({ target, locale, reason: 'context' })` call. A different
current passage makes the studio decline the project. Return its boolean
result to the activity so the host can open the guest project instead.
Only one component should handle the fallback.

For the optional [project test](tests/studio.py), use a trusted local copy
of that M5 revision with `M5` set to its repository root. Use the M5 setup
and build in that directory first. Then run this command in the M4 checkout.

```sh
python3 -m activities.tests.studio "$M5/studio"
```

The temporary test host bundles both source entry points with M5's locked
development tool and uses its unchanged example and reader files. It runs
in offline Chromium. The generated bundle exists only in memory. No studio
source, dependency, learner file or generated distribution belongs in M4.

The M6 proposal at `85c27dc4d4c234f7242056d9f81d872518c5750c` offers ten
overlapping controls. The `activityKeys` export maps its `activity.*` keys
to local keys in `activityStrings[lang]`. The mapped suffixes are `reset`,
`hint`, `feedback`, `data`, `caption`, `captions`, `transcript`, `description`,
`pause` and `resume`. Descriptions use the local key `long`. Keep M6 in
charge of the eventual shared wording. The shared caption, pause and resume
actions have matching wording in both launch languages. Keep the longer
reset and description labels specific to these models. The inspection pages
show the current language in words and flag the Arabic test edition.
When the language changes, the inspection host preserves the linked passage.
It does not transfer model settings or practice responses to another file.

From this checkout, with `M6` set to a trusted local checkout of that revision,
run these optional checks. They read the other lane without writing its sources.

```sh
PYTHONPATH="$M6" python3 -m activities.tests.inclusion
PYTHONPATH="$M6" python3 -m accessibility.check_activity activities
PYTHONPATH="$M6" python3 -m accessibility.check_activity activities --require-native
```

The [first check](tests/inclusion.py) inventories visible parts on each of
four chapters of both example lessons in both launch languages. It uses
M6's `required_parts`, `visible_parts` and `check_rendered`. The other two
inspect the actual catalog table in the generic component. Expect the
last command to exit 1 on the M1 fixture. Its pt-BR table still references
the English skill label and criterion. This is an outstanding content gap.
Retest against exact reviewed translations in the integrated browser.

Use [the language report](language_review.py) for the rendered v1 fields in
this example. M6's catalog-wide language coverage remains separate. For each
supported language, M3 and the editorial owner should verify a complete,
current, independently reviewed version of every proposed lesson and activity
before publication. Include UI, instructions, model output, worked examples,
feedback, alternatives, captions, transcripts and credits. Show incomplete
drafts only during inspection. A visible fallback in the v1 reader preserves
access and does not satisfy launch coverage. Keep the last valid publication
available at every depth unless withdrawn. M4 has no approved publication
to exercise that transition. The negative checks in this lane work only
on temporary copies of the draft.

## Example-only integration

Do not expose the [inspection lessons](labs.mjs) to a guest. M2 can inspect
them separately in a local test build. Use explicit imports there.

```js
import { mountExampleLab } from './activities/labs.mjs'

const example = { notes, table, project, skill }
const observations = mountExampleLab(first, { model: 'interval', example, locale: 'pt-BR' })
const waves = mountExampleLab(second, { model: 'string', locale: 'pt-BR' })
// On leaving this local inspection view
observations.destroy()
waves.destroy()
```

Use `Reader.read()` for each field of `example` with the exact four targets
exported in [windowPaths](interval.mjs). Supply the same requested edition
for all four. The first example verifies mode, revision, objective, project
and table cells. If the data change, stop using that worked example and
review its calculations. The localized example notebook repeats the original
six numeric cells under its own teaching labels. It has separate prompts
and feedback and leaves every catalog field intact. The generic v1 component
remains independent.
The separate physics draft has no production record binding. M3 should
propose a scoped objective and source-backed claims before one is assigned.

The [static host](preview.py) puts fixed controller code and style in each
inspection page, with content hashes and relative links to data and the
M1 proof. Only the user can open an external reading link. The companion
data pages contain no scripts. No history APIs or learner snapshots enter
the build. Keep these inspection copies out of M6's public downloads.

## Future catalog proposal for the integration owner

No wire change is required for this branch. In a future catalog revision,
consider optional enhancements attached to the existing learning object.
Retain the original v1 text or fictional table and all of its anchors as a
complete fallback. These fragments illustrate the request for discussion.
They are invalid in v1.

| Addition | Minimal example or requirement |
| --- | --- |
| Simulation | `"simulation": {"model":"event-window","revision":1}`. Resolve a reviewed model and parameter set through an allowlist. Pin units, ranges, assumptions, equation revision, accessible table, manual method, test vectors and localized control names. Never execute code from content |
| Media | `"media": {"chapters":[{"caption":{"en":"Example"}}]}` demonstrates the failing field. A complete proposal needs stable chapter keys, ordered start and end times in integer milliseconds, localized titles, narration language, captions, transcript, audio description or descriptive transcript, labeled stills and long descriptions |
| Rights | Reference a reviewed ledger item and exact revision for every original, adaptation, translated script, illustration, recorded performance and embedded component. Carry credits and notices with each representation. If fields are inadequate, hold that representation for further review |
| Download | `"downloads":[{"type":"text/html"}]` demonstrates the failing field. Require approved local files only, media type, byte count, content digest, language, dependency and rights manifest, accessible base edition and withdrawal or update instructions |

The [negative CLI check](tests/test_contract.py) inserts those three minimal
examples independently into a temporary copy. All fail catalog v1 validation.
The [consumer check](tests/interval.mjs) also rejects an unsupported
representation kind and mismatched rows.

1. Have the integration owner agree a version, validation rules, controlled
   renderer IDs and review dependencies first. Keep the learner format intact.
2. Migrate by retaining IDs, field languages, level anchors, rights and
   translation revisions. Existing records need no enhancement. Support
   lossless round trips and explicit v1 rejection of the new version.
3. Require ordinary guest access to the base lesson with media missing,
   unsupported or disabled. Recheck derivatives and translated alternatives
   on every source, parameter, script or rights change. Verify digest,
   timings, selection, direction, captions, attribution and accessible
   equivalence before distribution.
4. For rollback retain the last independently approved, non-withdrawn v1
   package, including its original rights and metadata. Do not downgrade by
   stripping fields from a new package. Recheck deep links on both versions.
