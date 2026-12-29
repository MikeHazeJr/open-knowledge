# Activities review record

- Status: active
- Depends on: G1
- Base: `1422ee06655041d7c6c023522f31c4341f6bd27b` on `main`
- Scope: `activities/` on `m4-activities`

The [roadmap](../MILESTONES.md) assigns 28 provisional WP to M4.
Technical checks below apply to specific drafts. M4 remains open with zero
earned points and no release.
The M1 [index](../docs/goals/INDEX.md) records G1 approval at
`d9068ff312063fd0b01be09f1cfd72c2164c68c0`.
At branch creation the fetched main and checkout matched the base above.
The G1 and base trees agree for `knowledge/`, `schemas/`, `content/` and
`tests/`. No shared files are owned here.

## Acceptance criteria

- M4.1 (7 WP). A reusable renderer consumes resolved v1 learning objects,
  with complete text and table routes. Supply original labeled illustrations,
  explanatory diagrams and a chaptered animation with captions, narration
  support, a transcript and long descriptions.
- M4.2 (9 WP). Two keyboard-operated models let someone change variables,
  read assumptions and units, compare reproducible outputs in text and tables
  and restore the initial conditions.
- M4.3 (7 WP). Offer worked examples, independent hints, recall, prediction,
  explanation and comparison with an opportunity to revise. Test the reasoning
  in different forms. Nothing requires an answer to proceed.
- M4.4 (5 WP). Trace each asset to its source and alternatives, keep rights
  pending until cleared, test reflow, reduced motion, print, local access,
  English and Brazilian Portuguese. Collect performance evidence and identify
  untested devices and human checks.

## Review boundary

These materials are internal examples of the [v1 contract](../docs/contract.md).
Only the integration owner can amend it or record acceptance. No production
catalog ingestion, user history, real participant data or publishing logic
belongs here. New teaching material, UI and translations are AI-assisted
drafts. Subject, accessibility, language, rights and distribution decisions
require separate review. Test with consenting participants only in a separately
authorized pilot.

## Implementation submitted for review on 2026-12-28

The implementation, local inspection host and tests are at
`cf1501850f26792b73f802d66946fdcfac557270`. The branch
retains the original common base. The integration guidance on main at
`6afe5c5e1614d8519e10d9e140feff2eff729e93` and the [updated lesson and
simulation checks](https://github.com/MikeHazeJr/open-knowledge/blob/6ef9feaeddb4323cff4e74c9b56d622414dad300/docs/integration.md#published-lesson-checks)
were read separately. Those changes affect documentation only.

| Goal | Implementation | Observed evidence |
| --- | --- | --- |
| M4.1 | [Resolved object mount](index.mjs), [lessons](labs.mjs), [original figures](figures.mjs) and [chapter player](player.mjs) | Mounted real text and table records. Followed a term and a nested definition, then returned twice by keyboard. Four chapters in each lesson support direct selection, pause, replay, captions and a descriptive transcript. The silent animation and stills work without a voice |
| M4.2 | [Two finite models](simulations.mjs), settings, results, labeled tables and manual methods | Both models passed keyboard prediction, change and reset in text mode. The browser sweep compared all 329 selected rows with the script-free data edition in each language. The independent numerical checks are below |
| M4.3 | [Observation tasks](interval-lesson.mjs) and [standing wave tasks](string-lesson.mjs) | Opened independent hints, solutions and alternative-specific feedback. Compared 900 pairs of possible instants, including repeated guesses and both endpoints. The feedback changes with the evidence. A two-voice project, signal log and camera frames invite a different demonstration |
| M4.4 | [Rights and alternatives](ASSETS.md), [language report](language_review.py), [ordinary build](preview.py) and [browser checks](tests/test_workshop.py) | All five assets have original, revision and pending-rights metadata. Every SVG has a short name and description. Fresh archived output matched the unchanged v1 catalog byte for byte. The six activity and data pages each stayed below 144 KiB uncompressed |

### Reference cases

Both models calculate examples. They make no claim about measured growth,
an instrument's actual sound or learner performance. Only listed settings
are offered. See [sources and scope](ASSETS.md#what-the-sources-support).

**When did a true leaf appear?** An extra check helps distinguish what an
absence or a presence can rule out. The original v1 observations have two
seed leaves at both checks and zero then one true leaf. Reliable observations
of one persistent change imply `4 < t ≤ 6`. The lower endpoint cannot be
included because the leaf was absent at that instant. The upper endpoint
can be included. The example supplies no probability distribution.

| Extra evidence | Independently expected | Observed in both languages |
| --- | --- | --- |
| None | After 4 through 6, width 2 days | 4 excluded, 6 included, 2 days |
| Visible at 4.5 | After 4 through 4.5, width 0.5 day | Upper marker moved to 4.5, width 0.5 day |
| Absent at 5.5 | After 5.5 through 6, width 0.5 day | Lower marker moved to 5.5, width 0.5 day |
| Reset | Original two days and no extra observation | Same bounds, original row and cleared guesses |

The [model tests](tests/models.mjs) enumerate all nine settings and
independently check each possible event time on an eighth-day grid.
These binary fractions and widths are exactly representable.

**How does vibrating length affect frequency?** Compare one control at a
time. The [fixed-end model](https://www.phys.unsw.edu.au/jw/strings.html)
has uniform mass per metre, constant tension and small vibrations. Damping,
stiffness, loudness and the instrument body are outside its scope. The
initial speed is √(40 N / 0.004 kg/m) = 100 m/s. In the first mode one
half-wavelength fills the length. Doubling length at fixed speed must halve
the frequency. This is an independent test of the direct and inverse effects.

| Length, tension, mass per metre, mode | Expected frequency and period | Observed table values in English and Brazilian Portuguese |
| --- | --- | --- |
| 0.5 m, 40 N, 4 g/m, 1 | 100 Hz, 10 ms | 100 Hz, 10 ms in both |
| 1 m, 40 N, 4 g/m, 1 | 50 Hz, 20 ms | 50 Hz, 20 ms in both. The live result identifies the previous 100 Hz |
| 0.25 m, 40 N, 4 g/m, 1 | 200 Hz, 5 ms | 200 Hz, 5 ms in both |
| 1 m, 10 N, 8 g/m, 1 | 12.5√2 Hz, 40√2 ms | 17.678 Hz, 56.569 ms and 17,678 Hz, 56,569 ms |
| 0.25 m, 160 N, 1 g/m, 4 | 3200 Hz, 0.3125 ms | 3,200 Hz, 0.313 ms and 3.200 Hz, 0,313 ms |
| Reset | Initial controls, 100 Hz, 10 ms | Initial values restored in both. No prior adjustment message remains |

For the 320 string settings the tests check wavelength, wave speed,
period, node count and scale. The absolute tolerance of `1e-9` covers
floating-point round-off well below the displayed precision. Frequency
text may differ by half a unit in the last displayed decimal place
(`0.0005 Hz` plus that tolerance). Calculations use the unrounded values.

### Verification and findings

Use the [ordinary commands](README.md#verify) from the repository root.
Python 3.12.14, Node 24.22.3, Playwright 1.62.0 and Chromium 156.0.8078.79
were used for this run.

- `make verify` passed all 83 shared tests. The Node suite passed 19.
  The activity build and browser suite passed 24. The ordinary inspection
  command and a fresh archive each produced the six local views plus
  the five unchanged M1 proof files. Rebuilding into an existing destination
  was rejected without overwriting it.
- Offline Chromium read the actual built bytes under a moved path. Tests
  covered refusal of storage, scripts off, keyboard and touch, reduced motion,
  forced colors, print, 320–1280 CSS pixels, locale switches and cold reopen
  at the same passage. Arabic test headings and summaries now follow the
  passage direction independently of English fallback controls.
  A managed browser policy prevented a direct `file:`
  smoke test here. Verify opening a copied folder on the intended devices.
- The original narrow table could split numbers at twice the text size.
  A compact layout now repeats labels beside unbroken values. The browser
  checked all 987 numeric cells per language at 100%, 125%, 150%, 175%
  and 200% text size at 320 CSS pixels. It retained full row and column
  names. Print emulation exposed all eight transcript entries, six solution
  steps and 17 answer explanations.
- A separate axe-core 4.14.1 scan reported no violations on the English,
  Brazilian Portuguese and Arabic workshop samples and the English data
  edition. Color contrast remained incomplete on the three workshops.
  [Authored color tests](tests/lessons.mjs) check informative strokes and
  labels separately. These tests cannot certify conformance or usability.
- [The timing check](tests/measure.py) used three fresh 375 × 740 mobile
  Chromium contexts per page, 4× CPU slowdown, 250 ms latency and 400 kbit/s
  download on loopback. Each included touch navigation, mode selection and
  reset. English was 131,217 bytes, 29,950 compressed, with loads of
  2,302 / 1,615 / 1,778 ms. Brazilian Portuguese was 137,098 bytes,
  30,983 compressed, with loads of 1,755 / 1,673 / 1,860 ms. The medians
  were 1,778 and 1,755 ms respectively. Real device and network checks remain.

### Edition and interface checks

Both example lessons are revision 1. Their `interval` and `string` fragments
and the model, chapter, recall, prediction, worked, comparison and explanation
sections are local inspection destinations. They are independent of the
following v1 records, which remain at their original revisions.

| Catalog target at revision 1 | Actual language finding in example catalog revision 3 |
| --- | --- |
| `learning-object:two-notes/reason` | Four fields fall back to English for pt-BR |
| `learning-object:two-checks/predict` | Brazilian prompt, caption and column labels are machine drafts. The linked skill has a separate gap |
| `learning-object:seedling-stages/compare/folha` | Four fields fall back to Brazilian Portuguese for English. The inline meaning has separate language metadata |
| `skill:bound-an-event` | Skill label and criterion fall back to English for pt-BR |
| `project:leaf-story/make` | Six fields, including both hints, fall back to English for pt-BR |

The activity report found 28 displayed fields needing review in each
edition, including four English and twelve Brazilian Portuguese fallback
fields. One empty compact label was corrected. Tests separately removed a
Brazilian caption, description and feedback, changed an original without
updating its translation and removed rights metadata. The checks detected
the gaps. No approvals were inserted. There is no prior approved publication
in this fixture on which to test a real withdrawal or rollback.

The optional [interface checks](INTEGRATION.md) ran against separate
checkouts. They did not change another lane's sources.

- M6 `85c27dc4d4c234f7242056d9f81d872518c5750c` observed 65 visible parts
  of the observation lesson and 58 of the string lesson on each of four
  chapter selections per language. This checks presence and language tags.
  The component check reported 77 scoped keys in each launch edition and
  a lowest measured text ratio of 7.24 to 1. Added inline padding corrected
  the earlier 22-pixel glossary target. No sampled inline target remained
  below 24 CSS pixels. The strict catalog check intentionally exited 1
  on the pt-BR table's English skill objective.
- M5 `d7d2f3155cc121113faddbc35fbeb34debce25fe` opened the actual project
  dialog from both source activities in both languages. Only the project ID
  and exact return passage crossed the callback. Escape returned focus.
  A subsequent refusal after a context change opened the original guest
  project in the requested edition. No session change, browser save,
  cookie or outside request was observed.

### Outstanding dependencies

- M2 and the integration owner need to exercise real guest navigation,
  network and list returns, deep links and localized activity mounting
  on the combined revision. M5 and M6 need another pass there.
- M3 must verify the examples, scope the physics objective and claims,
  supply the missing catalog translations and map all pilot objectives.
  M7 must independently review each subject, source, original and localized
  revision, component right and proposed edition. No distribution is authorized.
- Human review of both full language editions, learning transfer, screen
  readers, real devices, printed copies and local pronunciation is pending.
  No matching on-device voice was available in this browser. The narration
  test used a controlled speech interface to check opt-in, caption sequence,
  exact language, errors and fallback. It supplies no audible evidence.

## Motion studies

Work on `lane/m4-motion-studies` starts from
`9900644f6fd7adfad72f2a49a9f88c499857f68c` and changes only `activities/`.
The goal is to compare two ways of filling the time between keyframes and
show how a rotating pin moves a carriage sideways. The [inspection guide](MOTION.md)
gives the questions, assumptions, calculations, exact anchors and M2 interface.
All four pilot passages are read from the pinned draft. The two new models
are local examples outside the catalog and the first workshop.

### Technical evidence on 2026-12-28

- The [numerical checks](tests/motion.mjs) passed for both studies.
  At 1 s, A was at 5 m and B at 3.875 m. At 3 s the positions were
  11 m and 12.125 m. At 30° and 150° the carriage was 2 cm to the
  right of centre with different pin heights. Reset restored 1 s or 30°
  independently. Both languages matched the expected 5 and 13 rows.
- The [seven focused checks](tests/test_motion.py) passed in Chromium
  151.0.7922.34 and WebKit 26.5 with Python 3.12 and Node.js 24.22.3.
  They rebuilt and moved the files, checked the hashes, paired markup,
  native passages, draft hold and all caption and transcript entries.
  Both passed keyboard, touch emulation, text-only mode, script-disabled
  comparisons, bilingual Back and Forward, exact passage return, refused
  storage and history writes, live reduced motion, playback, independent
  reset and disposal in a right-to-left host. The WebKit test now waits
  until the live motion preference actually makes Play visible before
  pressing Enter. Previously the key reached the slider.
- The browser harness supplied the moved HTML from memory. Chromium
  started offline. WebKit loaded from the closed local fixture first
  and went offline before interaction. Each standalone journey requested
  a single document. No test used the managed local-file route.
  The English and pt-BR files measured 73,509 and 74,673 bytes,
  respectively, or 24,897 and 25,017 bytes with gzip on this host.
- Screenshot inspection at 320–1316 CSS pixels prompted changes to the
  position marks, rotation arrow, a caption space and the Portuguese table
  headings. A regression check keeps Ângulo and Tempo whole. WebKit logged
  a blocked inline style during screenshot capture. Its ordinary page
  load and interactions showed no such event. Both engines passed the
  normal and doubled text checks, including the script-disabled tables.
  A separate local axe-core 4.14.1 check reported zero violations in
  Chromium at 320 pixels in each edition with the initial page, open
  disclosures, text mode and enlarged text. Automated checks cannot
  establish assistive-technology or language quality.
- The earlier workshop passed both history journeys in both engines.
  Its M6 check matched all 329 settings per edition, eight caption pairs,
  17 feedback choices and six hints. The M2 activity mount passed.
  The reader's string inspection built unchanged. The ordinary guest
  reader and offline pack rejected the draft pilot without writing output.

### Subsequent technical review

After the checks above, [5fa119a](https://github.com/MikeHazeJr/open-knowledge/commit/5fa119a911ca2b4a4004a6d6e71a1fd883579c5e)
passed independent technical review for standalone inspection. The
[integration record](../docs/goals/INDEX.md#motion-studies-for-private-inspection)
documents the merge and tests. M2 still owns the Atlas links and returns
to source passages. Both motion studies need that integration and testing.

The [asset holds](ASSETS.md#motion-studies) remain in force. Subject,
language and rights review of both editions, physical devices, assistive
technology and consented learner checks remain open. No publication,
deployment or earned points.
