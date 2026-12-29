# M2 reader goals and evidence

**Active.** These four candidates depend on accepted G1 at
`1422ee06655041d7c6c023522f31c4341f6bd27b`. They cover the
[M2 roadmap](../MILESTONES.md) inside `reader/` exclusively. The
[handoff](INTEGRATION.md) records the subsequent shared requirements,
version requests and proposed boundaries. Only the integration owner
updates shared contracts and milestone records. No work points, independent
approval, learner outcomes or release readiness are claimed here.

The [reader follow-up](WORKSHOP.md) on `95c427c` covers a bilingual
passage and trial return for M2 and M4, the enlarged graph focus fix and
the narrow WebKit reflow check. Its model pairing is for local inspection.

The [discovery follow-up](DISCOVERY.md) on `9900644` covers subject pages,
pathway navigation, direct graph and list access and accessible returns.
It uses the existing edition and keeps the pilot in private inspection.

## M2.1 · Guest discovery · 7 WP

Enable responsive subject, question and keyword browsing. Resolve stable
aliases and locale-aware Unicode input over reviewed records. Distinguish
shared names by subject, language and translation status.

- [Search](search.mjs) indexes the validated snapshot in memory. It ranks
  exact localized names and synonyms, follows stable aliases, uses Unicode
  normalization and word segmentation and gives a secondary unaccented
  match to Brazilian Portuguese. Query tokens may match different scripts.
  [Discovery](browse.mjs) shares this index across suggestions, results,
  references, subjects, lenses, questions and pathways. No proposed
  inventory topics enter the index.
- [Build tests](tests/test_build.py) cover the ingestion boundary, rights,
  source revision, translated fields, original-language review declarations,
  UI key parity and reproducibility. [Catalog tests](tests/test_catalog.py)
  cover both roots, accented minimal pairs, mixed-script queries, matching
  passages, aliases, missing terms and expired translations.
- **Open.** Search the actual reviewed pilot when available. Validate
  terminology and ranking with fluent readers. Exercise scale beyond the
  small v1 fixture and recheck subject facets on sources with multiple uses.

## M2.2 · Answers and passage returns · 7 WP

Offer quick answers, direct links to all depths, examples, references,
misconceptions and recommendations. Resolve vocabulary by stable ID or
alias. Provide inline definitions, deeper explanations and exact returns
by touch, keyboard and assistive technology. Keep the concept, passage,
depth and focus across language changes.

- [Entry rendering](entry.mjs) shows summaries, depth links, authored prose,
  activities, optional hints, related questions, evidence, source scope and
  revision credits. [Tab navigation](app.mjs) restores occurrences by
  anchor, even after reordering in translation. Native controls announce
  expansion and distinguish repeated occurrences. Fallback labels carry
  language and direction. The same descriptions attach to focused terms.
- [Guest tests](tests/test_guest.py) cover two nested detours by keyboard,
  exact returns and Forward, translation reorder, storage refusal, no
  History API, mobile language changes, dates, literal text, portable
  text editions and a rejected update with the prior edition intact.
- **Open.** A misconception or recommendation can be linked as an authored
  depth today. V1 has no separate role for automatic identification.
  Await reviewed examples, human language assessment and real screen-reader
  confirmation, including pronunciation, announcement timing and focus.

## M2.3 · Interactive network and equivalent list · 7 WP

Offer a manageable neighborhood around the selected idea. Support zoom,
pan, expansion, localized typed edges, cross-domain detours, resources,
stable links, breadcrumbs and backtracking. Keep both prerequisite types
advisory. Preserve the same destinations through a linear interface.

- [The network](network.mjs) starts with three neighbors per open branch,
  exposes the remainder on request, follows the catalog's edge order
  and prevents recursive expansion of cycles. The diagram and ordered
  list share one traversal. Both allow expansion and navigation.
  The list supplies labels, direction, explanations and evidence without
  requiring a line to be interpreted. A source disclosure on the map
  keeps citations within reach of the selected concept.
- [Network tests](tests/test_network.py) compare record IDs, directions,
  all six relation types and localized reasons. They cover both senses of
  root, causal evidence, advisory markers, an empty neighborhood, added
  neighbors, keyboard controls, touch drag and pinch, recentering, camera
  restoration and the no-graphics path.
- **Open.** The approved M1 interface contains no reviewed string-instrument
  neighborhood. M3 and M7 must supply and verify each source and edge.
  The [inspection criteria](INTEGRATION.md) separate physical vibration
  and frequency from acoustics, mathematical models, sensing and music.
  Recheck graph and list on real phones and with assistive technology.

## M2.4 · Optional pathways · 5 WP

Assemble and qualify pathways from the same shared objects with free
choice of the first step. Test on phone-sized and desktop views without
grades, prerequisite checks or private records.

- The pathway page links to the original IDs. Each member can show previous,
  next and all steps, with a choice of associated pathways. A visitor may
  open the last project first or enter a step by a direct link.
- [The pathway journey](tests/test_guest.py) starts with the last project
  on both viewport sizes, expands a hint, opens the original activity
  table, switches languages and selects a different step. The
  [timing exercise](tests/measure.py) traverses question, term, network,
  project, activity and citation with storage blocked and no network after
  initial load, then retraces the route.
- **Open.** Qualify actual pathways, educational intent and comprehension
  with reviewed content and consenting participants. The M1 example
  contains one five-step pathway. Its proposed lessons have no approval.

## Verification record

2026-12-28. Development checks used Python 3.12, Playwright and headless
Chromium on Linux. Tests use the project entry points in the [walkthrough](README.md).
The example includes 31 records, 19 lesson depths, 14 typed edges and
eight citations. The synthetic bilingual test variant exercises structure
with fictional tokens and approval metadata in temporary test inputs.
It cannot establish real language coverage.

### Live enlargement of a focused term

On the Studio candidate `80b2553abe715663f09047be2f32f48bdbe32b10`,
WebKit 26.5 kept focus on `question:higher-note/change/model` while doubling
the text moved the term below the viewport. The [reader](app.mjs) now tracks
the size and visibility of the focused inline term. It reuses the existing
scroll behavior when the text size changes and the term was fully visible.
It stops tracking on blur. Reflow does not open a passage or record a visit.

The [regression checks](tests/check_enlargement.py) use 390 × 844 CSS pixels,
touch emulation, reduced motion, offline interaction and denied storage.
Run `python3 -m reader.tests.check_enlargement webkit` and repeat with
`chromium`. Add `--studio` after [building Studio](../studio/README.md)
to check a bookmark, visit count and return in the ordinary example.
The private pilot and the example remain separate.

At 200% root text in Brazilian Portuguese, the pilot term moved from
24 px to 2,740 px below the viewport origin before the fix. With the fix,
its top was at 684 px and bottom at 796 px after 1.2 seconds. Cold entry
at 200% placed its top at 48 px. Chromium 151 retained its original result
of 647 px after live enlargement. Scrolling away first kept the page at
the top. Physical Safari, system text settings and VoiceOver need separate
checks.

### Observed engineering checks

The implementation at `654ecb401201109b270562456b0f83450da9c86d`
passed `make verify` (83 tests, six goal records and 256 local links) and
`python3 -m unittest discover -s reader/tests -v` (34 tests) in a clean
checkout. The second suite made 196 fresh document requests across all
98 fixture targets and aliases in both supported languages with storage
denied at 320 CSS pixels. It also exercised repeated terms, returns within
one concept, invalid links, an empty map and rejected updates.

`8b9a728750c63fbcfa3e42b628dd7941ad83a631` adds the
[cross-engine check](tests/check_browsers.py) and an updated contract
proposal with no runtime changes. Playwright 1.62 ran that check in
Chromium 156, Firefox 153 and WebKit 26.5. Each engine passed at 1366
and 320 CSS pixels. Each loaded a single document over loopback, then
finished offline with storage refused. The check follows a search
suggestion, takes two vocabulary detours, switches to Brazilian Portuguese,
returns twice, expands a map branch, opens the equivalent list destination
and checks right-to-left layout in the example.

### Delivery and accessibility probes

The run of `python3 -m reader.tests.measure` at `6a688ef` used the 216,892-byte
example document (58,265 bytes with gzip). The local Chromium connection
was set to 64 KiB/s with 200 ms latency. The first response was followed
by an offline question-to-source journey and seven returns in each case.

| Input and viewport | Load event | Clicks | Median to next frame callback | Maximum |
| --- | ---: | ---: | ---: | ---: |
| English keyboard, 1366 × 900 | 1,346 ms | 16 | 46.8 ms | 153.6 ms |
| Brazilian Portuguese touch, 390 × 844 | 1,325 ms | 17 | 68.1 ms | 131.4 ms |

Callbacks precede the completed paint. These local samples describe two
runs on virtual viewports. Repeat with a representative catalog and
physical devices before setting a performance target.

Additional local checks used separate diagnostic tools.

- M6's spacing probe first flagged translucent tags and skip controls
  that changed size on focus. At `6a688efaa8a5a076d3bce6f039cacfe7915a044a`
  tags have an opaque background and the skip controls retain their
  dimensions on focus. A rerun on 11 views in desktop English and
  narrow English and Brazilian Portuguese, at default size and 200%
  with additional line, paragraph, letter and word spacing, returned
  no flags across 66 combinations. The lowest measurable text contrast
  was 5.9 to 1. The optional test checks both skip destinations by
  keyboard at 320 pixels in both languages.
- A reflow sweep of 11 views in three languages, at five widths from 320
  to 1440 CSS pixels and three root text sizes up to 200%, showed no
  document-wide horizontal overflow across 495 combinations. The map and
  wide tables can still scroll within their own regions.
- axe-core 4.10.3 reported no violations across 21 views and left color
  contrast unresolved on ten. A separate probe with disclosures open
  checked computed foreground and background colors and the visible
  midpoint of each element. The lowest sampled ratios were 8.11 to 1
  for 20 arrows and 8.19 to 1 for 82 fallback labels. Inspect overlaps,
  forced colors and non-text contrast again on real screens.
- Guidepup Virtual Screen Reader 0.35.0 navigated the plant and algebra
  senses of “root” and the fallback to Portuguese on the seedling
  comparison. This exposed run-together names and a repeated translation
  notice. The corrected check reported the separate word and definition
  labels, opened the inline meaning and found the deeper link. Chromium
  keyboard navigation and Back then restored each original occurrence.
  This models accessible names and reading order only.
- The inspection environment blocked direct `file:` navigation before
  the page opened. The checks cover local mirrors and offline browser
  contexts. Opening a downloaded directory directly still needs a
  permitted host and browser test.

### Optional integration runs

- [Activity handoff](tests/check_activity.py) passed against M4
  `642b58ac927d113fadaed6f13833e1a1c2625986`. The separate mobile
  harness mounted the real activity, checked translated table headings
  and values, opened the project, and restored a term and its selected
  language. It used only the M1 fixture.
- [Edition matrix](tests/check_editions.py) passed against M6
  `c7dab0fdf16ff560b46f4c9fed45ab0faee4750e`. It examined 19 depths
  per language, opened all 14 inline term occurrences across the two
  variants and checked 13 displayed synonyms and four hints. A missing
  Portuguese caption and a missing Portuguese definition each failed
  independently. The real partial example also failed. Eight shared UI
  actions matched in all four dictionaries. Both runs require the
  trusted companion modules as described in the [handoff](INTEGRATION.md).

### Additional checks requiring people or equipment

Test the actual published candidate with competent English and Brazilian
Portuguese speakers on their devices. Repeat term lookup, both kinds of
return, diagram and list traversal, a path taken out of order, a cold
offline start and a rejected update. Use real assistive technology,
magnification, keyboard, touch and low-bandwidth conditions. Verify the
spoken language of each fallback, exact expansion and return announcements,
focus visibility after resizing and the equivalence of all media alternatives.
Validate content, references, permission, editorial qualifications and
withdrawal handling before any distribution decision. Keep personal notes
and identities out of this repository.
