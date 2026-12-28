# M2 reader goals and evidence

**Active.** These four candidates depend on accepted G1 at
`1422ee06655041d7c6c023522f31c4341f6bd27b`. They cover the
[M2 roadmap](../MILESTONES.md) inside `reader/` exclusively. The
[handoff](INTEGRATION.md) records the subsequent shared requirements,
version requests and proposed boundaries. Only the integration owner
updates shared contracts and milestone records. No work points, independent
approval, learner outcomes or release readiness are claimed here.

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
