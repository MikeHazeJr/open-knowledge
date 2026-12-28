# M3 checkpoint evidence

This record covers the earlier pilot at catalog revision 4. See the
[integrated checks for revision 5](CORRECTIONS.md) for the updated tables,
workshop comparison and publisher check.

**Draft for independent review.** No human approvals, learner results,
publication, distribution permission or work points are claimed.

## Revisions and scope

- Base `1422ee06655041d7c6c023522f31c4341f6bd27b`. The lane preserves this
  parent. The later shared guidance at `6ef9feaeddb4323cff4e74c9b56d622414dad300`
  was read separately.
- Tested implementation `4688713563ee04bd4e171d7b0d49e244c62439cd`. Changes are confined to `content/pilot/`.
  The [entry point](README.md), [review plan](review.md) and
  [integration examples](handoff.md) describe how to inspect it.
- The catalog loader reads only the six v1 JSON files. There are no bundled external
  assets or changes to shared code, examples, goals, inventory, tests or CI.
  All commit authorship uses the existing non-routable project identity from
  the common base. Public checks cover paths, attribution, private data,
  review status, source references and rights.

## Reproducible checks

Checks ran from the repository root with Python 3.12.14, Playwright 1.62.0 and
Chromium 156.0.8078.79 on Linux. Each recorded run began and ended with an
empty `git status --porcelain` at the tested revision. The [README](README.md)
shows the main CLI commands and local filenames. Elapsed times describe this
shared environment, including startup, validation and browser waits.

| Check | Result at the tested implementation |
| --- | --- |
| `make verify` | Project documentation checks passed for 6 goal records and 256 local links. The shared example validated. All 83 tests passed in 2,740.030 s. |
| `python3 -B -m unittest discover -s content/pilot/checks -p test_pilot.py -v` | 14 passed in 207.839 s. Includes all 150 term addresses in each language and each skill’s text and table alternatives. |
| `python3 -B -m unittest discover -s content/pilot/checks -p test_editions.py -v` | 5 passed in 1,119.217 s. Used Chromium offline with the CLI’s actual linked editions. |
| `knowledge check` and `compare` against `content/example` | Draft, 162 records and 206 links. The comparison lists 366 changes and no prior approvals to revisit. The example’s permanent routes still resolve. |
| Temporary coverage proposal and v1 `knowledge coverage --json` | 11 clusters with 29 draft slots per language. The other 722 slots are planned. No reviewed or published slots. |
| `python3 -B -m content.pilot.checks.edition_inventory --rows` | 514 edition rows including 348 depth rows. No missing fields, stale translations or unknown rights IDs. All 514 retain rights and review holds. |
| [Unsupported-field example](handoff.md) | Expected v1 rejection of an added `resourceLicense` field. The unmodified ledger keeps `citation-only` and describes the resource’s terms separately. |

The author CLI checks, coverage report and metadata rejection took 401 seconds
as a group. The deterministic bundle has 390,875 bytes. Its SHA-256 digest is
`af2a6ff55606588bd162e3290b62f64f82582ede471a5775a3ffb635d43f39aa`.
Export, unpack and re-export reproduced the same bytes.
The inventory proposal is an optional input for the owner. Draft slot counts
do not estimate or certify curriculum completeness.

## What the checks cover

| Area | Observed scope |
| --- | --- |
| M3.1 | Follow first leaves → visible true leaf → seed leaf and return to each exact occurrence. Compare day 15 dry mass in the cited barley study with the independent fictional timing counterexample. The activity distinguishes an open lower bound from an inclusive upper bound and handles a missing observation. |
| M3.2 | Walk the connected set of 47 concepts. Check the separate descriptive frequency edge, two physical signal paths and links between periodic sampling, a sound envelope and animated frames. M4 can compare the ideal string, visibility and flight examples against the [reference cases](handoff.md). |
| M3.3 | Resolve every level and term in both languages without stored history. Compare both root meanings, aliases, graph pages, disclosures and exact returns. Recalculate the five table examples and ideal string boundary and reset values. These are expected model results. Runtime simulation and learning outcomes remain untested here. |
| M3.4 | Trace each of 37 scoped claims to at least one supporting passage. Inspect 59 supporting and 9 qualifying links across 45 references. Each external locator resolves to a citation-only credit. Sections of the same work can share a credit. Detect a missing caption, missing feedback, stale translation and missing rights in disposable copies. All original and translated decisions are pending. |

The standard guest reader rejected the unpublished catalog. The author preview returned
the requested Brazilian Portuguese passage. In a 320 CSS pixel viewport each
edition contained the expected 620 distinct route IDs, including aliases, and
150 term disclosures. No horizontal document overflow or fallback marker
appeared. All five tables exposed their localized captions, headers and cells.
The 45 external links matched the source URLs, including three PDF fragments.

The offline keyboard test followed two definitions and returned to the exact
terms without scripts. With scripts enabled, switching at the music term
preserved the anchor in Portuguese. Following it and going Back recovered the
same term. Emulated touch opened the Portuguese interpolation rule and followed
the barley claim to the source card. The tests permitted only the two local
HTML documents and observed no publisher request. These checks cover Chromium
behavior and selected accessible names. A physical touchscreen and a screen
reader have yet to be tested.

## Revisions prompted by checks

- The sensing and signals inventory slot rejected the initial standard tier.
  The magnetic conversion claim, all dependent records and translations now
  require specialist review. The proposal preserves the sample’s existing
  slots and fills the three missing language counterparts.
- The day 4 and day 6 activity preserves the two visible seed leaves in each
  row. Its changing count is the separate true-leaf count. In the sound
  exercise the wording distinguishes relative amplitude from musical pitch.
- The initial browser check counted three publisher PDF page fragments as
  internal passage IDs. The revised check compares local fragments to
  the rendered route set and compares external URLs, including page numbers,
  to the source records. A diagnostic run took roughly 145 seconds to load
  one English file and 36 seconds for the subsequent Portuguese file under
  concurrent load. The first run hit a 60-second navigation timeout. A touch
  transition also exceeded its initial focus wait. The tests now allow up
  to five minutes for a step and retain the focus checks.
  These timings cannot predict phone or network performance.

## Limits and next decisions

- The CLI guest boundary rejects unpublished input. Editorial preview checks
  do not establish a published experience or availability of a previous valid
  edition. The owner must repeat the full guest checks on an integrated,
  independently approved candidate. No synthetic approvals were added.
- The source inspection is preliminary. A repeat retrieval of the barley
  abstract encountered a browser challenge. Recheck the cited passages and
  license notices directly at review time. Some references support only
  abstract-level claims. Do not reuse publisher content on that basis.
- Qualified reviewers must check scientific reasoning, safety scope and
  rights separately. Independent native reviewers must check the complete
  English and Brazilian Portuguese editions, including source context,
  vocabulary, activities, controls and alternatives. Hold publication until
  every official edition is ready. No learner is locked out by a prerequisite.
- Test on actual devices, with screen readers and native speakers, reduced
  bandwidth, interrupted downloads and blocked storage. The standalone
  inspection pages do not exercise the combined reader or activity runtime.
  The [learner pilot](review.md) requires separate authorization and consent.
  No one was recruited, and no private feedback was collected.
