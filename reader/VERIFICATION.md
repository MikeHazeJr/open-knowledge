# Integrated atlas checks

This reader-only follow-up starts at
`3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4`, including the original
atlas merge `1b2d10b9cf26195fe6595930ed63a34f5f3b5785`. The
[integration index](../docs/goals/INDEX.md) records the earlier split
browser results. Each run below uses a single checkout and browser build.

The follow-up addresses discovery, passage returns, the network and the
three draft pathways in the [M2 scope](GOALS.md). All executable changes
and new checks on this branch are under `reader/`. The integrated M3,
M4 and M6 sources stay at the base revision. No shared format, publication
decision or learner state changes.

During verification, main advanced to
`04410b243906871e16ee1b5ce97f8adbe261324a`. Only the separate studio
and the shared goal index changed. The lane kept its requested parent.
A local Git merge check found no conflicts. No studio or learner history
feature was attached to the reader.

## Run method

On 2026-12-28 the final executable revision was
`00d1335fc9325b023a4bb0390c63e85c53d8bed9`. The system ran Python
3.12.14 and Playwright 1.62.0 on Linux. An early development run
overlapped a change to interface text and failed the repeatable build
comparison. Subsequent runs used clean detached checkouts, with the
revision recorded and the working tree checked before and after each
command. Only documentation changed after this revision.

All 34 original reader tests remain in the suite. The six new cases
cover initial connectivity, search resizing, wide tables, keyboard
returns and two ways to inspect map labels. Each final result covers
one complete command on one browser. No partial runs are combined.

| Browser on Linux | Reader suite | Elapsed | M3, M4 and M6 checks | Elapsed |
| --- | ---: | ---: | ---: | ---: |
| Playwright Chromium headless shell 151.0.7922.34 | 40 of 40 | 206.407 s | 15 of 15 | 736.612 s |
| System Chromium 156.0.8078.79 | 40 of 40 | 335.464 s | 15 of 15 | 587.449 s |

Every named test appears once with a passing result in each log.
Parallel component checks shared the machine, so suite durations are
useful for scheduling and cannot measure interaction speed.

`make verify` passed all 83 shared tests, six goal records and 279
project links. A separate pass resolved 50 local links in the reader
notes and checked both GitHub references against the pinned revisions.
All 19 M4 JavaScript tests passed. They use the unchanged activities
directory from the integrated base.

The offline walkthrough passed in Chromium 156, Firefox 153 and
WebKit 26.5. At 1366 and 320 CSS pixels the walkthrough loads one
example document, takes the browser offline and refuses storage. It
checks search, nested terms, a language change, two returns, branch
expansion, an explanation and its Escape return, the list route and
the RTL fixture. Firefox used a narrow viewport. Chromium and WebKit
also emulated mobile browsers.

## Reproduce

Use the [project setup](../README.md). On Linux with both the Playwright
Chromium build and a system Chromium installed, run from the repository
root. Point the second command at your system executable.

```sh
CHROMIUM_PATH="" python3 -m unittest discover -s reader/tests -v
CHROMIUM_PATH=/usr/bin/chromium python3 -m unittest discover -s reader/tests -v
CHROMIUM_PATH="" python3 -m unittest -v reader.tests.check_activity reader.tests.check_editions reader.tests.check_pilot
CHROMIUM_PATH=/usr/bin/chromium python3 -m unittest -v reader.tests.check_activity reader.tests.check_editions reader.tests.check_pilot
python3 -m reader.tests.measure
make verify
```

The [cross-engine walkthrough](README.md#verify) uses the same example.
The integrated components also provide these separate checks.

```sh
python3 -m knowledge check content/pilot
node --test activities/tests/*.mjs
python3 -m accessibility.check_activity activities
python3 -m accessibility.check_reader --catalog content/pilot --preview
```

To confirm the draft is ineligible, run this read-only check separately.
At this revision the expected result is exit code 1 and an incomplete
catalog diagnostic.

```sh
python3 -m accessibility.publication --catalog content/pilot --preview --require-ready
```

## Reader changes

| Revision | Reader change |
| --- | --- |
| `5e1cb5c` | Resize the Portuguese prompt and distinguish the cold-load browser state from a live offline transition. |
| `bcc3520` | Exercise the real pilot in both languages, preserve the source title and restore table contrast and row reading. |
| `ca2ad0f` | Return to the exact term inside an embedded project instead of the activity heading. |
| `06007ea` | Open map explanations by touch and keyboard, use the rendered expansion labels as accessible names and verify M6 connection parity. |
| `00d1335` | Retain the selected passage when keyboard users move through subject links to the header. |

### Offline behavior

The [offline source tests](tests/test_guest.py) distinguish an intercepted
cold load from a connectivity change inside a document. In a context created
offline, both Chromium builds reported offline on the blank page. After
Playwright supplied the local document, Chromium 151 reported online and 156
reported offline. Both 151 headless shell and full Chrome for Testing showed
the same change. Reapplying the existing offline setting alone left 151
reporting online.

The cold source test compares the initial live status with the browser's
reported state. The citation journey separately changes a loaded, isolated
context from online to offline **before** opening the source. It requires the
Portuguese offline message at first render, then tests reconnection. The
permanent external-connection advice remains present in both states.
The tests never override `navigator.onLine`. It cannot establish whether a
particular publisher is reachable. The reader makes no reachability probe.

The [local mirror](tests/browser.py) rejects unlisted requests. Page actions
have a 60-second limit and reader assertions a 30-second limit, matching
the shared browser suite. Failure to navigate stops the cold sweep at the
original request. A complete run must serve all 196 cold targets and aliases
plus the initial document.

### Search, tables and returns

- The old home page retained a 310-pixel Portuguese prompt after a resize
  left 181 pixels for text. The field now measures its space and chooses
  the full prompt, a short prompt or a wrapping label. The 320-pixel home
  view used a 146-pixel hint. Tests independently measure the browser's
  placeholder font, check the full accessible name and preserve the query,
  selection and focus through a resize. Home, results and references all
  exercise the change.
- The three featured questions supply distinct suggested terms when
  available. Pilot searches covered botany, music and animation, both
  senses of root, the corresponding Portuguese queries and filtered
  source discovery. At phone widths, suggestion types and citation labels
  have their own lines. A source keeps its localized heading and the
  original catalog title in the original language.
- A reader header background extended into mounted activity tables.
  M6's contrast check measured 1.13 to 1 on the three header labels of
  `learning-object:two-checks/predict`. With the reader table styles
  scoped to their region, the minimum measured text ratio in the same
  mounted table was 8.41 to 1. Native wide tables allow keyboard scrolling
  and offer an equivalent row-by-row disclosure that stays open through a
  language change.
- A vocabulary link in a project embedded in an activity previously lost
  its explicit return link. Back focused the activity heading. The host
  now validates both the term and destination, restores focus at the
  exact project occurrence and preserves the learning object's address.
- When the History API was blocked, reaching Back with Shift+Tab and
  then using Forward could focus the first subject link. The reader
  now keeps the passage when crossing subject or depth links to reach
  header controls. The regression check exercises both history modes
  and verifies that deliberately following a subject restores that link.
- Map labels used to expose reasons only on hover or through the
  accessible name of an adjacent link. Touch, keyboard and pointer users
  can now open the full explanation from the label. The new interaction
  tests follow a claim or source, switch languages, return in list-only
  mode and restore focus to the original label without resetting the map.
- The pan and zoom toolbar now sits explicitly above clipped branches.
  On two Portuguese questions the hit test probes every CSS pixel in
  the central 32 by 32 area of all eight 44-pixel controls. It also
  taps both pan directions, focuses an initially clipped expansion
  control and verifies that a tap opens that branch.

## Integrated draft inspection

[The pilot test](tests/check_pilot.py) loads the actual M3 catalog through
v1 and compares the UI with `Reader(package, preview=True)`. The ordinary
CLI must reject the draft without writing an edition. The browser must
also reject the original draft if embedded directly.

To inspect those records in a browser, the test changes only the outer
`mode` from `draft` to `example` on a copy held in memory. It validates the
copy and checks equality with the original after restoring the single
marker. All source records, translations, rights and decisions are unchanged.
The unpublished warning and unreviewed translation marks remain visible.
The separate M4 harness mounts the real `mountActivity` with local modules
and styles. Neither harness is a guest build option.

The [M6 check](tests/check_editions.py) compares the visible headings, body,
summaries, synonyms, hints, criteria, tables, row text and term definitions
with the selected edition. Removing a Portuguese feedback body, caption or
term definition from the corresponding observations must fail. A rendered
text check alone cannot detect mistranslation or certify language coverage.

| Actual pilot input | Browser checks |
| --- | --- |
| 162 records, 174 depths, 150 term anchors and 134 alias forms | 620 addresses in each language. Compare with M6's route inventory, resolve the exact canonical fragment and check visible focus. These are same-document visits, separate from the cold-load test. |
| 174 teaching depths | Read all 348 language and depth combinations against M6's matrix. Open all 300 localized definitions and check their deeper destinations. |
| 206 connections | Inspect both endpoints in each language. Read all 824 results separately from the list and the map, opening each map label. Compare order, subjects, direction, relation, rationale, languages, advisory, claim, stance and locator with M6. |
| 45 source records | Check localized titles, original catalog titles, links and recorded check dates. Follow the barley claim to the source, its locator and credit while offline. |
| 11 learning objects | Check instruction and feedback passages in both languages for 44 mounted M4 views. Five objects include tables. Verify 23 vocabulary detours across the activities and their three embedded projects. |
| 3 pathways | Enter the shared final step directly in each pathway and retain the chosen route through a language change. |

The standalone M6 activity check uses the incomplete M1 example. It found
77 M4 labels in both languages, ten shared controls and a minimum measured
text ratio of 7.24 to 1. It also flagged the Portuguese objective in
`learning-object:two-checks/predict`. The integrated test separately
checks the resolved skill criterion in each mounted M3 view.

In the separate M6 script-free pilot inspection, Chromium 151 opened
174 depths and compared 726 displayed fields with the catalog in each
language.
The browser reported no gaps in the inspected reading components.
The draft still failed the separate catalog readiness check.

## Delivery measurements

The [slow mirror](tests/measure.py) used the 225,444-byte example,
60,612 bytes with gzip. After a single loopback response with 200 ms
latency and 64 KiB/s throttling, each browser finished offline and
returned through seven destinations. Times below are milliseconds.

| Chromium | Locale and input | Load event | Actions | Median to next frame callback | Maximum |
| --- | --- | ---: | ---: | ---: | ---: |
| 151 | English keyboard, 1366 px | 1300 | 16 | 17.5 | 109.8 |
| 151 | Brazilian Portuguese touch, 390 px | 1248 | 17 | 41.1 | 86.4 |
| 156 | English keyboard, 1366 px | 1329 | 16 | 28.2 | 104.2 |
| 156 | Brazilian Portuguese touch, 390 px | 1334 | 17 | 55.7 | 118.7 |

Callbacks run before the completed paint. These local measurements
cannot establish a performance target for a learner's device.

## Additional measurements

The following exploratory checks use local test tools. They are
separate from the repeatable suite totals. Layout and color measurements
used `06007ea`. The final focus change in `00d1335` left layout, styles
and translations unchanged.

- On `00d1335`, a separate pilot walk used an intercepted in-memory
  document, then turned the browser offline and kept storage blocked.
  It covered 27 actions across search, a definition, a map explanation,
  a citation, a pathway and table rows. The inspection copy was 565,407
  bytes, or 144,796 with gzip. These measurements use one browser at a
  time. The first exploratory run, concurrent with other checks, reached
  349 ms for a single action.

  | Browser | English pointer, 1366 px, median / max | Portuguese touch, 320 px, median / max |
  | --- | ---: | ---: |
  | Chromium 151 | 29.3 / 240.9 ms | 38.0 / 151.8 ms |
  | Chromium 156 | 16.6 / 180.0 ms | 49.4 / 228.4 ms |

  A second probe selected the first suggested term, opened the first
  result and returned twice, six times in the same document.
  Across both browsers and languages the first suggestion and result
  took 162–350 ms each to the next frame callback. Later visits to
  those two controls took 36–140 ms. First-use latency needs review
  on representative devices.
- A Chromium 151 reflow sweep exercised 11 views in each of five editions.
  These were the English, Brazilian Portuguese and RTL Arabic M1 fixtures,
  plus English and Brazilian Portuguese on the M3 copy. The 1,155 checks
  combined 320, 390, 729, 768, 951, 1024 and 1440 CSS pixels with root
  sizes of 16, 24 and 32 pixels. No page overflow occurred. The 315 search
  surfaces had room for the rendered placeholder or showed a wrapping label.
- M6's [browser checks](../accessibility/browser.py) sampled 12 pilot
  views in English at 1366 and 320 pixels and Brazilian Portuguese at
  320 pixels. The 72 checks covered standard and enlarged, spaced text.
  The lowest measured text contrast was 5.40 to 1.
- A separate axe-core 4.14.1 scan of 24 pilot states covered the same
  12 routes on English desktop and narrow Brazilian Portuguese views.
  No violations were reported. Contrast checks were inconclusive on 16
  views. A follow-up probe brought the flagged text into view, checked
  that the center of each fragment hit that element or a descendant and
  compared the computed foreground with the nearest opaque background.
  All 206 measured targets were unobscured at those points. The lowest
  measured ratio was 6.45 to 1. CSS color and hit tests cannot establish
  perceived contrast or conformance.
- On the focus fix, 12 pilot detours exercised `question:first-leaves`,
  `question:two-voices` and `question:draw-a-flight`. Each started once
  in each language on a 1366-pixel keyboard route and a 320-pixel touch
  route, switched languages and used Back, Forward and the explicit
  return. The browser was offline after loading, with storage and the
  History API unavailable, reduced motion and forced colors.

## Still open

M6 reports the pilot ineligible. All 163 targets in each language still
need review. A right is pending and seven alphabetic cells are shared
across languages in `stage-data`, `signal-map` and `tone-data`. The tests
check the current authoring inputs, so resolving a cell or a pending right
does not require retaining the previous warning. The
[pilot handoff](../content/pilot/handoff.md) still needs independent
source checks including `source:esoil`. The citation test follows internal
links and displays the recorded locator and credit offline. It does not
open any external work.

This review covers the generic activity host and read-only project cards.
M5 stays separate. The inspection labs have no approved guest binding.
The proposed 2 m string case remains outside the model's 1 m limit. No
release, approval or milestone credit follows from these tests.

### Human verification

Repeat the [human checks](../docs/verification.md) on physical phones
and desktops in English and Brazilian Portuguese. The following routes
are for a private, authorized inspection of the draft.

- On `question:first-leaves/compare/next-leaf`, listen for the sense
  and expansion of the term. Follow the two definitions, switch languages,
  then return twice. Check pronunciation, reading position and announcement
  order with a screen reader.
- On `~map/concept:string-vibration`, compare a causal connection with
  a two-way one. Inspect each label and its list entry. Try a keyboard,
  touch gestures and an assistive input device. Check focus on a clipped
  branch, the Escape return and the list-only route at high zoom and
  with forced colors.
- On `learning-object:tone-data/feedback`, compare the spoken table with
  the row text and mounted activity. Fluent readers must check the actual
  terminology, units, unresolved row codes and instructions.
- On `source:esoil`, verify that the original title, locator and credit
  remain understandable offline. Check the reading order of the offline
  advice and the announcement on reconnection.

Direct local-file use, deployment performance and learner outcomes remain
unqualified.
