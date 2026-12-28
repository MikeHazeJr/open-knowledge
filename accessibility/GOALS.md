# M6 inclusion, localization and offline delivery

**Status** Active. Portable reader and workshop checks are ready for combined review.
No milestone credit, publication, release or human qualification is claimed.

Starting point [1422ee0](https://github.com/MikeHazeJr/open-knowledge/commit/1422ee06655041d7c6c023522f31c4341f6bd27b).
Read the later [ownership and navigation record](https://github.com/MikeHazeJr/open-knowledge/blob/6afe5c5e1614d8519e10d9e140feff2eff729e93/docs/integration.md)
without changing that common base. Lane paths are `accessibility/`, `locales/` and `offline/`.
Only the integration owner updates shared contracts, milestones and goals.

| [Roadmap goal](../MILESTONES.md) | Evidence at this checkpoint | Remaining acceptance |
| --- | --- | --- |
| M6.1 | [Browser checks](test_browser.py) exercise roles, names, keyboard, touch emulation, two detours and returns, focus, reflow, reduced motion, print and table alternatives. The guide list matches 112 incident edge rows over four languages. [M4 preview checks](check_workshop.py) cover silent playback, simulations and transcripts. | Compare the M2 network with its list. Check the combined reader and activities with real screen readers and input devices. |
| M6.2 | [Locale checks](test_locales.py) exercise English default, native pt-BR originals and terms, regional lookup, normalization and homonyms. The browser checks numbers, dates, units, mixed RTL and same-term switching. | Competent speakers review English and pt-BR core content, UI, glossary, search and activities. Test representative Arabic passages and fallback pronunciation. |
| M6.3 | [Offline checks](test_offline.py) cover pre-save gaps, pending rights, refusal of guest access to unpublished data, complete catalog equality, local link tests, revision checks, tamper detection and separate directories. | Approved catalog and asset rights, integrated pre-download UI, distribution and correction policies. Direct local-file and print tests on target devices. |
| M6.4 | [Scenarios](reader-checks.md) and [walkthrough](../offline/edition-checks.md) specify replay paths and limitations. Local Chromium measures delayed loads without a server. | Consenting people using assistive technology, slow connections, phones and desktops. Fix and retest blockers. |

## M6.3 update and recovery on 2026-12-28

From [ebdc7b8](https://github.com/MikeHazeJr/open-knowledge/commit/ebdc7b8487d4541367eb389bd2141be98a8957be),
the [rehearsal](check_offline_recovery.py) starts at pilot revision 5 and
changes one heading in both languages for **synthetic revision 6**. Both
drafts retain 620 addresses including aliases, 6,872 local links, and
1,001 fields per language with no fallback. Both ordinary builders refuse
them. The synthetic revision cannot reuse the original workshop pairing.

| Text ZIP | Archive bytes | Extracted bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Pilot 5 | 384,086 | 2,920,276 | `c412c716fd4bdd34d3c70e9e718d378f9bc46bdfa1ab4c07e152c019c11ccbdd` |
| Local test 6 | 384,190 | 2,920,429 | `c3276059fd6896c640b86ce3ace0e5c2f166a95e15b8d845b15ca957cd23dad8` |

The [recovery steps](../offline/edition-checks.md#check-an-update-and-recover-from-an-interruption)
work on the local Linux filesystem. A stopped transfer, a mixed copy and
a [simulated full disk](test_offline_recovery.py) leave the previous copy
available. Recovery uses a new folder. A fictional Learner v1 export
resumes the same term in both languages. The separate Markdown file stays
byte-identical. No Studio import is claimed.

Headless Chromium 151 and 156 saved a locally generated Blob by keyboard
with storage refused and offline emulation. An initial URL-based download
experiment in offline Chromium 151 was canceled before the intercepted
request reached the test handler. Hosted downloads remain unverified.
The earlier managed direct-file block and WebKit cold-start failure below
remain open. No policy retry, physical device or assistive technology test
was part of this checkpoint.

## Moved pilot inspection on 2026-12-28

Starting at [e74f3af](https://github.com/MikeHazeJr/open-knowledge/commit/e74f3af0f78ab02c42b02f9924526d4e405afe95),
the [local check](check_pilot_offline.py) uses the existing private reader
and string workshop. [Reproduction steps](../offline/edition-checks.md#reopen-the-pilot-with-its-string-workshop)
and [regression tests](test_pilot_offline.py) cover this fixed draft only.

- **M6.3** · Catalog revision 5 pairs question revision 2 and concept
  revision 1 with the reader's three pinned workshop sources. The 384,086-byte
  text ZIP checks 6,872 local links and reproduces SHA-256
  `c412c716fd4bdd34d3c70e9e718d378f9bc46bdfa1ab4c07e152c019c11ccbdd`
  after import. The temporary linked copy has 11 files and 13 return addresses
  per language. The original archive excludes pending media.
- **M6.1 and M6.2** · A 390-pixel viewport exercises both languages,
  storage refusal, exact returns, visible focus, chapter and trial retention,
  a fresh 100 Hz start, 640 script-free rows and eight caption/transcript
  pairs. Browser emulation leaves fluent speaker review and assistive
  technology testing open.
- **M6.4** · Chromium 151.0.7922.34 and 156.0.8078.79 each opened the
  moved bytes in a fresh offline context and followed native text links
  without a server. Version 151 needed the offline transition below.
  WebKit 26.5 failed cold before its first response with
  `WebKit encountered an internal error`. It returned status 1.
  The loaded documents worked offline in both languages. Cold WebKit,
  direct opening, real devices, rights and production delivery remain open.

## Offline state check on 2026-12-28

At [dce5e80](https://github.com/MikeHazeJr/open-knowledge/commit/dce5e802635b570e7752b700238b9845272e872b),
Chromium 151 blocked a loopback request but reported online after navigation.
The [transition check](../offline/edition-checks.md#verify-the-offline-transition)
now records the initial reading and requires offline confirmation before interaction.
Both Atlas openings initially reported online on Chromium 151.0.7922.34
and offline on 156.0.8078.79. Both passed the transport test and combined
inspection. Neither run probed direct files.

At that checkpoint WebKit 26.5 exited 1 for both findings below.
The [separate M4 correction](https://github.com/MikeHazeJr/open-knowledge/commit/ac4a355369572a78cf21fcaed85b3161dadd5c14)
passed an independent history check. M2 reflow was still open at that point.

## Combined offline inspection on 2026-12-28

The [combined check](check_offline_media.py) builds on
[95c427c](https://github.com/MikeHazeJr/open-knowledge/commit/95c427c8b1843441885dae4faa4749970a82621c).
[Run it locally](../offline/edition-checks.md#inspect-the-combined-reader-and-media)
to reproduce the measurements. Only the original and corrected example
fixtures are in scope. The two products still have distinct input policies.

- **M6.1 and M6.2** · Chromium 156 and WebKit 26.5 matched 38 script-free
  views in 158 source comparisons without launch-language fallback.
  Both checked the combined Atlas activity table, both linear readings,
  Brazilian decimal formatting and the return to `compare/folha`. The
  worked workshop separately retained all four changed model settings.
  It supplied 658 checked data rows, 16 caption and transcript pairs,
  34 feedback choices, 12 hints and four solutions across the two languages.
- **M6.3** · The 93,675-byte local text ZIP contained 12 files and 2,328
  local links. Its SHA-256 was
  `585b050256f3d4414ae522b75cf29eab5fa9af8a936854dc9805724f287e9262`
  after both export and reimport. The guest builder refused the draft.
  Five workshop assets at revision 1 retain pending rights and stay outside
  the ZIP. The [regression cases](test_offline_media.py) cover changed
  dependencies, rights, missing files, browser policy and the combined mount.
- **M6.4** · Chromium passed the in-memory run. Managed Chromium blocked
  direct file navigation. WebKit received only intercepted local responses
  before offline interaction. It reported the issues below. Firefox 153
  launched but failed to create a usable page here. None of these runs
  establishes device, assistive technology, fluent language, rights or
  learner qualification.

### Findings for integration

1. **M2** · In WebKit at 320 CSS pixels, select Português do Brasil on
   `learning-object:two-checks/predict` or the returning Brazilian term.
   The page becomes 329 pixels wide. This also occurs with the unmodified
   example on the table route, even with the activity panel closed.
   The language label measures 104 pixels across with 129 pixels of
   scrollable content. Check [the compact selector](../reader/style.css)
   and its [label](../reader/ui.mjs). English stayed at 320 pixels.
2. **M4** · Open the interval model, adjust the day, switch languages
   and go Back. In the same document, follow the link to the string model,
   adjust the length, switch languages and go Back again. In WebKit
   the second heading holds focus but lies outside the viewport. This
   also reproduced at normal text size. A fresh visit to the string
   model alone kept the heading visible. All four returns kept the
   expected fragment while CSS `:target` matched no element. Recheck
   [history and scroll restoration](../activities/preview-controls.mjs)
   after the browser finishes restoring the second entry.

Both findings need owner follow-up and repeat checks on the corrected
products. Keep the original four-language fallback example available.

## Reader and workshop checkpoint on 2026-12-28

[Checking the portable reader and workshop](https://github.com/MikeHazeJr/open-knowledge/commit/8caa6fe3391dc51c6e0bfc1e5be06337380a69ab)
and [comparing each visible passage with its source](https://github.com/MikeHazeJr/open-knowledge/commit/e3f89bcb478bc5226505175deddee85ec4cb32a8)
exercise the [expanded requirements](https://github.com/MikeHazeJr/open-knowledge/blob/6ef9feaeddb4323cff4e74c9b56d622414dad300/docs/integration.md).
Use the [reader scenarios](reader-checks.md), [native edition commands](native-editions.md)
and [offline walkthrough](../offline/edition-checks.md) to reproduce these checks.

- At `e3f89bc`, **the M6 suite passed 43 checks** and
  `make verify` passed 83 shared tests. The lowest text contrast ratio among 16
  reflow views was 6.91 to 1. The Portuguese reader opened in 2,219 ms on this
  host during concurrent checks. Five additional runs of
  `test_delayed_local_responses_and_steady_passage_navigation` after the suite
  gave a median of 1,153 ms and a range of 1,037 to 1,563 ms. Each loaded
  124,672 bytes with two 100 ms delays. Opening the definition needed no new
  request. This measures a local fixture, with real device and network work still
  outstanding. The enlarged text check verifies 32 CSS pixels at the root and
  computed spacing.
- With `--support ar --support es` added for testing,
  `python3 -m accessibility.check_reader --preview --require-native` checked
  all 19 depths per language with the verified ZIP supplied via `--archive`.
  **All four editions matched the resolved catalog** in 79 text and data
  comparisons per edition. Negative checks detected a changed heading
  with the correct language tag and a changed cell. Matching the source still
  preserves its language gaps. The strict reader, catalog and activity checks
  each exited 1 as expected.
- The [catalog report](publication.py) finds 13 missing
  English and 99 missing pt-BR fields among 174. The broader reading inventory
  now includes every supporting paragraph, return, claim and skill link, plus
  14 opened term definitions across both launch languages. It flags **4 of 19
  English views and 19 of 19 pt-BR views**. Two English bodies and ten Portuguese
  bodies need attention. Claim links show fallback on every pt-BR depth.
  The table at `learning-object:two-checks/predict` shows the Portuguese caption
  and headers. Its `skill:bound-an-event` and claim labels use English. Returning
  from `concept:true-leaf` to the Brazilian original flags both English depths.
  Supply and review the missing fields before publication. No human language
  approval or valid prior public edition was available for testing.
- At [M4 642b58a](https://github.com/MikeHazeJr/open-knowledge/commit/642b58ac927d113fadaed6f13833e1a1c2625986),
  both activity dictionaries expose 77 labels and **map all ten shared controls**.
  The component's lowest sampled text contrast was 7.24 to 1. No tested inline
  disclosure fell below 24 CSS pixels in this revision. M4's inclusion check
  passed 984 component observations over both languages and models.
  The [independent M6 check](check_workshop.py) verified 658 script-free data
  rows, 16 caption and transcript pairs, 34 feedback choices, 12 hints and
  four worked solutions. Keyboard changes, touch reset, text-only access,
  silent reduced-motion playback, selected language, exact model anchor
  and focus after Back passed with storage refused. The separate inspection
  files reset 1 m to 0.5 m and day 5.5 to day 5 on a switch. M2 and M4 should
  retain the learner's active comparison in the combined view. No narration or
  actual assistive technology was tested.
- The 12 files and 2,328 links were unchanged. The **91,972-byte
  archive rebuilt identically**. Each printed reader preserved all eight source
  addresses. An isolated compatibility run with `6ef9fea` passed project links,
  v1 validation and byte verification. These local inspection copies stay
  outside Git. Rights remain pending. No distribution is authorized.

The workshop and print checks ran at `8caa6fe`. The later code revision changes
only the portable reader check, its tests and documentation. Direct `file://`
navigation remains blocked by managed Chromium policy. Tests use restored bytes
in offline Chromium under a nested address. No network service is required.

## Native edition checkpoint on 2026-12-28

The [earlier implementation](https://github.com/MikeHazeJr/open-knowledge/commit/85c27dc4d4c234f7242056d9f81d872518c5750c)
adds [complete edition checks](native-editions.md) and a bilingual simulation fixture.
Run the same verification commands listed below on this revision.

- **The M6 suite passed 37 checks** and `make verify` passed 83 shared tests.
  The measured minimum text ratio across 16 reflow views was 6.91 to 1. The pt-BR
  opening took 1,037 ms on this host, including two 100 ms delays. The term opened
  without another request.
- **All four UI dictionaries have 66 keys.** The reader, offline guide
  and pre-save report display the selected language. Arabic and Spanish are test editions.
  `python3 -m accessibility.publication --preview --require-ready` exited 1 as expected.
  Across the 174 required catalog fields, 13 lack English and 99 lack pt-BR. Reading each
  of the 19 actual depths in both launch languages flagged 2 of 19 English views and
  10 of 19 pt-BR views for mixed or fallback text in the sampled reading components.
  No view has human qualification. Zero lessons are credited as publication complete.
- **The M4 component check passed for the preview** at `19a45aa`.
  Adding `--require-native` exited 1 as expected. On the Portuguese
  `learning-object:two-checks/predict` view the linked skill `skill:bound-an-event`
  still supplies an English objective. This is a concrete publication blocker for
  content and review owners. A correctly localized table cannot fill this gap.
- **All 50 simulation states** across two languages and 25 grid settings matched
  the text output, diagram and marked data cell. The checks cover keyboard, touch,
  reduced motion, preserved settings on language change and script-free data. This
  example is separate from M4 lesson content.
- **The current 12 files total 792,878 bytes.** The 91,972-byte archive
  rebuilt identically with the previous catalog supplied. All 2,328 local links resolved.
  The four printed readers each retained eight source addresses. An isolated compatibility
  check with the later documentation at `6afe5c5` passed project links, v1 validation
  and byte verification of the current local edition. No external source,
  participant file, rendered page or ZIP was added to the repository.

The integration owner should require direct-language coverage and the rendered
component inventory for every supported language before promotion. Continue to
keep guest reading independent of review workflow and personal state. Real review,
assistive technology, device testing, M2 network parity and the full M4 lab were
open at this checkpoint. The earlier measurements below identify the first checkpoint.

## First checkpoint on 2026-12-28

Implementation history includes [UI labels](https://github.com/MikeHazeJr/open-knowledge/commit/7d398300ae4ed50e9fe58ddfe58160e3eb41653c),
the [portable reader and acceptance fixtures](https://github.com/MikeHazeJr/open-knowledge/commit/de1d3712cc639ac826a98338a33b073bcf4bb009)
and [direct list returns and chart comparisons](https://github.com/MikeHazeJr/open-knowledge/commit/f8100470ff9e3d9bdc2ce1c84ae7fa9342baa762).
The exact implementation with localized rights and byte counts is [fe3c7e1](https://github.com/MikeHazeJr/open-knowledge/commit/fe3c7e121ec85b33422b08377fbee431e605f518).
Python 3.12.14, jsonschema 4.26.0, Playwright 1.62.0, Chromium 156.0.8078.79 and zlib 1.3.2.

- `make verify` passed 83 shared tests, project links and v1 example validation.
  An isolated compatibility check with the later documentation at `6afe5c5` also passed
  project links, example validation and byte verification of the same archive.
- `python3 -m unittest discover -s accessibility -v` passed 28 checks. The author CLI packed,
  verified and restored the unpublished example. The guest entry correctly refused it.
  The 12-file ZIP was 91,142 bytes and the files totaled 789,732 bytes. All 2,328 local links
  resolved. The 98 accepted path spellings cover 57 destinations per language.
- Of 174 required translatable fields, 13 English, 99 pt-BR, 113 Arabic and 110 Spanish fields
  use another language. All resolved fields in this example are drafts. The original Brazilian
  passage is readable even where there is no English edition of that field. All four UI
  drafts have 62 keys. Static byte counts match the browser’s locale formatting in the
  sampled cases. Interface wording still requires human review.
- The measured minimum text contrast was 6.91 to 1 across 16 normal and enlarged 320-pixel views.
  The Portuguese term opened in 1,458 ms including two imposed 100 ms response delays.
  Opening its definition required zero additional requests. This is a single host observation.
- `python3 -m accessibility.check_activity PATH/activities` passed against the separate
  [M4 component](https://github.com/MikeHazeJr/open-knowledge/commit/19a45aab3d49e4119c03c1cdff21134f521de440).
  Both dictionaries have 58 keys. Caption, pause and resume match the [shared proposal](../locales/README.md).
  The activity preserves the Portuguese term and exact return path. The inline
  “folha verdadeira” target was 22 CSS pixels high. It worked by simulated touch and keyboard.
  Treat this in-sentence exception as a real-phone follow-up.
- Chromium A4 print output retained all eight source addresses in all four readers.
  Checked with `pdftotext -layout` and `pdftotext -raw` after ignoring line breaks.
  The chart uses one common zero-based scale. Direction, caption, prose, table and values
  were checked. No generated document is published.
- Direct `file://` loading was blocked by managed browser policy. The tests use restored bytes
  at a nested in-memory URL with external traffic disabled. No real device, public guest catalog,
  language sign-off, screen reader or learning outcome was verified.

## Handoffs

Every published lesson must have a complete, reviewed version in every officially
supported language. English and Brazilian Portuguese are required. Arabic and Spanish
are test editions here. No partial preview counts toward complete publication.

- **M2** should compare visible network and linear results with [contracts.py](contracts.py).
  The fixture includes a failing example for an invisible neighbor and swapped switch links.
  No M2 build was available at the time of this check. Live graph parity, query
  and camera restoration and key adoption remain open.
- **M3 and M7** should verify pilot originals, independent language reviews, licensing,
  corrections and per-asset provenance. Recompute gaps on the exact proposed module.
- **M4** keeps activity-specific wording and placeholder messages. Preserve the shared
  five simulation slots. Check each additional prediction, range and explanation where
  shown. Retest model settings, voice availability and alternatives in the combined reader.
- **Integration** should run the [native edition commands](native-editions.md) and
  [browser checks](reader-checks.md) after combining the lanes. No shared schema
  change is required. The local adapter verifies the v1 edition template before adding navigation.
  If markup changes, retest generated headings, source warnings and the guide round trip.
  Keep archives, generated reports, participant data and private review records out of Git.
