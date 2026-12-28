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

The M6 proposal at `c7dab0fdf16ff560b46f4c9fed45ab0faee4750e` offers ten
overlapping controls. The `activityKeys` export maps its `activity.*` keys
to local keys in `activityStrings[lang]`. The mapped suffixes are `reset`,
`hint`, `feedback`, `data`, `caption`, `captions`, `transcript`, `description`,
`pause` and `resume`. Descriptions use the local key `long`. Keep M6 in
charge of the eventual shared wording. The shared caption, pause and resume
actions have matching wording in both launch languages. Keep the longer
reset and description labels specific to these models. The inspection pages
show the current language in words and flag the Arabic test edition.
From the integrated checkout, use the real reader mount, pilot and
accessibility checks. These commands leave the supplied inputs intact.

```sh
work=$(mktemp -d)
python3 -m activities.preview "$work/workshop"
python3 -m reader.tests.check_activity activities
python3 -m reader.tests.check_editions
python3 -m knowledge check content/pilot
python3 -m unittest discover -s content/pilot/checks -v
python3 -m accessibility.check_workshop "$work/workshop"
python3 -m activities.tests.inclusion
python3 -m accessibility.check_activity activities
python3 -m accessibility.check_activity activities --require-native
```

The [inclusion check](tests/inclusion.py) inventories visible parts on each of
four chapters of both example lessons in both launch languages. It uses
M6's `required_parts`, `visible_parts` and `check_rendered`. The final two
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

The separate [motion inspection interface](MOTION.md#reader-handoff) lists
the two standalone fragments, pilot returns, draft-only mount and lifecycle.
It does not extend the catalog or the guest adapter.

## Example-only integration

Do not expose the [inspection lessons](labs.mjs) to a guest. M2 can inspect
them separately in a local test build. Use explicit imports there.

```js
import { mountExampleLab } from './activities/labs.mjs'

const example = { notes, table, project, skill }
const observations = mountExampleLab(first, { model: 'interval', example, locale: 'pt-BR' })
const waves = mountExampleLab(second, { model: 'string', locale: 'pt-BR' })
// Resolve the same four observation pages in English as englishExample.
observations.setLocale('en', englishExample)
waves.setLocale('en')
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

Use `setLocale(locale, example)` on the same inspection mount to change the
active language. It returns true on success. It returns false for an
unsupported language, a destroyed view or a missing or mismatched requested
edition of the observation table. Validation of a changed source throws before
replacing the existing lesson. The string exercise needs only the locale.
The embedded view preserves focus on the corresponding control when it owns
focus. The standalone workshop restores the active passage heading or term.

The [static host](preview.py) puts fixed controller code and style in each
inspection page, with content hashes and relative links to data and the
M1 proof. Only the user can open an external reading link. The companion
data pages contain no scripts. Keep these inspection copies out of M6's
public downloads.

## Language switch and model checks

Scope is limited to `activities/` on integrated base
`3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4`. Reproduce a switch with a
non-default model setting in each direction, then compare the active
controls, cause, translated result, diagram, long description and selected
table row. The original workshop returned day 5.5 to day 5 and 1 m to 0.5 m.

- Each launch file includes the other workshop as compressed inert markup.
  The [build test](tests/test_contract.py) checks it byte for byte against
  the separately inspected body. The build keeps the existing page budget,
  local links, script and style hashes, and script-free tables. Browsers
  without the gzip API show a localized notice before opening a fresh trial
  through the static links.
- A [lesson controller](simulations.mjs) keeps the current inputs and the
  preceding adjustment in the active document. It recalculates the effect,
  optional comparison, selected row and description from the numbers in the
  new language. Each reset clears only that trial. On switching, narration
  and movement stop and the translated chapter waits for an explicit start.
- The [workshop controller](preview-controls.mjs) uses public edition and
  passage information for browser navigation. Adjusting a model or opening
  guidance sets the active passage. Tabbing past other controls on the way
  to a language link leaves it in place. Scrolling to a different activity
  and opening the notebook, linear table or project hint updates the switch
  destination and keeps that panel open. No inputs, answers or results
  go into addresses, history state, storage, logs or requests. Local file
  restrictions may leave the original filename in the address bar. If
  history writes fail, the on-page language controls remain usable.
- The [geometry check](tests/figures.mjs) tests both static string curves
  at all four modes and lengths, including fixed ends, nodes and extrema.
  With at least 24 segments per half-wave the interpolation error is bounded
  by `44 × (π / 24)² / 8` plus coordinate rounding, within 0.1 drawing unit.
  The live model still uses 96 segments across the string.

The [browser tests](tests/test_language_state.py) use the ordinary build
and direct local mounts. They include keyboard navigation, touch emulation,
blocked storage, restricted history, Back and Forward, still chapters,
explicit reset and a new load. The integrated M6 check reports retained
inputs on all four switches. The local mount also checks every setting after
translation against the script-free tables and M6's independent equations.

The [cross-browser walkthrough](tests/check_switch.py) uses the reader's
focus check and loopback mirror. Each run gets exactly one document per
width. It switches languages while offline at 1200 and 320 CSS pixels with
storage refused and motion reduced. Firefox 153 and WebKit 26.5 initially
returned focus to a heading outside the viewport on Back. Firefox also
cleared the language on Forward during fragment navigation. The workshop
now scrolls to the actual heading and reapplies the public language after
updating the fragment. Both checks passed in those engines and Chromium 156.
The narrow pass emulates touch, with mobile mode in WebKit and Chromium.

| Test case | Observed in English and Brazilian Portuguese |
| --- | --- |
| Day 4.5, visible leaf | After day 4 through day 4.5 inclusive, width 0.5 day. The two proposed instants 4.25 and 4.5 both fit. |
| Day 5.5, absent leaf | After day 5.5 through day 6 inclusive, width 0.5 day. An unsubmitted choice stays unsubmitted. |
| Mode 1 at 40 N and 4 g/m | From 0.5 m to 1 m, frequency drops from 100 Hz to 50 Hz and period rises from 10 ms to 20 ms. Reset restores 100 Hz. |
| Mode 4 at 0.25 m, 160 N and 1 g/m | 3,200 Hz with a period of 0.3125 ms displayed to three decimals. Brazilian Portuguese displays `3.200 Hz` and `0,313 ms`. |

The nine observation rows agree exactly. For 320 string rows in each
direction M6 allows half the last displayed place plus floating-point noise
(`0.000500000001` absolute tolerance). The localized rows also match their
static equivalents exactly. These checks use fictitious settings.

At this base the M3 proposal for `question:higher-note/check` assumes
200 m/s and includes 2 m. The workshop's default wave speed is 100 m/s
and its length choices span 0.25 m through 1 m. Keep those cases separate
until M3 reconciles the reference and both lanes retest it. The pilot's
observation table can use the ordinary v1 component. Its revision and draft
status exclude it from the fixed M1 example. Neither route grants review
or distribution permission. Physical-device, assistive-technology, language,
subject and rights reviews are still outstanding.

## Back and Forward through both models

This correction covers the standalone workshop on
`95c427c8b1843441885dae4faa4749970a82621c`. The M6 diagnostic at
`dce5e802635b570e7752b700238b9845272e872b` reproduced four missing
CSS targets in WebKit on that base. Both returns to the string model
also put the focused heading outside the viewport. A normal fragment
link could restore automatic scrolling on the new history entry.
Changing languages replaced the heading that the fragment had targeted.

The [controller](preview-controls.mjs) now requests manual scroll
restoration for each passage. On a language change or history traversal,
it reapplies the fragment only if the heading is missing its target
state. The browser still owns Back and Forward. History state contains
only the edition. Model adjustments stay in the open document.

Run `python3 -m activities.tests.check_switch webkit` and repeat with
`chromium` and `firefox`. The [regression test](tests/check_switch.py)
sets an absent leaf on day 5.5, switches languages, goes Back, follows
the string model link and repeats with a length of 1 m. At 320 CSS
pixels with ordinary and doubled text, it checks the URL, edition,
focused target, full heading visibility and both result rows through
Back and Forward. It also checks history length and the next Tab stop.
The offline walkthrough passed in WebKit 26.5, Chromium 156 and Firefox 153.

M6's unchanged offline diagnostic passed all four workshop returns in
WebKit and Chromium from English and Brazilian Portuguese. The combined
WebKit run still reported 9 CSS pixels of overflow in the Brazilian
Portuguese reader on `learning-object:two-checks/predict` and
`learning-object:seedling-stages/compare/folha`. That separate M2 finding
remains open on the tested base. Physical devices, assistive technology
and human review remain unverified.

## Standalone text and data mode

On `4c8608e78eeceb622973f4d3dff2f2cdf5b2b297`, both models hid the
drawing but left its legend visible in English and Brazilian Portuguese.
The standalone preview now hides the model figure and legend together.
Selecting text mode opens the detailed description when scripts run.
Without scripts, open it with the keyboard. Chapter captions, transcripts,
results and tables remain available. Clearing the checkbox brings back
the labeled diagram. The reader adapter and shared activity styles are unchanged.

The [workshop checks](tests/test_workshop.py) exercised both languages
in Chromium with ordinary and reduced motion and with scripts disabled.
WebKit touch emulation at 320 CSS pixels also covered both models,
language switching, Back, doubled text and a separate script-free run.
These checks provide no physical device or assistive technology review.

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
