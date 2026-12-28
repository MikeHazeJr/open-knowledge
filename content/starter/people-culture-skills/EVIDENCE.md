# M8.4 editorial handoff

**Draft only.** This is preparatory research and writing while M3 review
remains open. No work points, catalog approval, learner outcome or
distribution authority follow from these checks.

**Somente para revisão.** O piloto da M3 ainda aguarda avaliação. As duas
edições são rascunhos feitos com inteligência artificial. As verificações
técnicas não comprovam aprendizagem, fluência, autorização para distribuir
o material nem conclusão da M8.4.

## Scope and provenance

- Base `e7b21ac5adec1538c974065f585e9b661c554bfa`.
  The [pilot](../../pilot/) is at revision 5 and the [inventory](../../inventory.json)
  at revision 2 on this base.
- The previous candidate on `m8/people-culture-skills` was
  `9394bf0960f9ae946ad81c07ce4dbdfd739e81e3`. Use the
  [local reading instructions](README.md) for the revised draft.
  All changes are confined to `content/starter/people-culture-skills/`.
  The shared [v1 contract](../../../docs/contract.md), pilot, inventory,
  reader, activities and approval records stay unchanged.
- The goal is to compare claims in context, follow sources, move between
  languages at the same idea and use those skills to revise something of
  one's own. The fictional fair supports four independent projects. No
  personal examples, submissions, sign-ups, tracking or contacts are needed.
- The [manifest](manifest.json) and five data files form a standalone draft.
  The taxonomy matches the pilot. New records, aliases and rights use `pcs-` in their
  local names. There are 6 questions, 4 optional pathways, 19 concepts,
  6 skills, 8 learning objects, 4 projects, 24 claims and 24 sources.
  The 92 relationships include 26 evidence links, 39 associations,
  25 applications and 2 advisory foundations.
- English is the default. Of 95 records, 54 start in English and 41 in
  Brazilian Portuguese. Both sets of originals and all translations are
  machine drafts. Five records, the catalog and their six translations are
  at revision 2. The remaining 90 records and their translations stay at revision 1.
  Source-language fields describe the catalog writing. For example, the
  Holy See link is a Portuguese edition and its explanatory notes are in
  English and Brazilian Portuguese.

## Revision 2

- In `learning-object:pcs-note/check`, the observation places the note on
  the bench at four. How and when it arrived remain unknown. Compare the
  new event and person introduced by the writer in the exercise.
- In `concept:pcs-register/probe`, the later start sounds settled. The
  speaker might be predicting a delay, reporting a decision or making a
  commitment. Keep the original uncertainty when translating the notice.
- In `concept:pcs-conscience` and `claim:pcs-inquiry`, the Bahá’í
  selection at 14.7–14.8 calls on seekers to set aside preconceived
  ideas and prejudices. The invitation to compare the arguments belongs
  to this lesson. In `claim:pcs-conscience` and the corresponding evidence
  link, section 2 of the Catholic declaration distinguishes a moral duty
  to seek truth from a right that persists when the duty goes unmet.
  Respect for a just public order qualifies the exercise of that right.
  Both passages were checked again in their cited editions. The sources
  and citation-only conditions are unchanged.

The v1 comparison with the previous candidate returned 12 changed items
and 20 additional items for review. The catalog revision covers the
updated evidence links. No translation or review received human approval.

## What to try

| Check | Evidence to inspect |
| --- | --- |
| Distinguish a count from an inference | `question:pcs-poll/weigh` compares equal weight per reply with equal weight per collection period. The text and numeric table describe the same two groups. `concept:pcs-selection/probe` changes who responded. |
| Separate testimony and suggestion | `concept:pcs-memory/probe` limits the finding to recognition in a study. Compare it with the invented leading question at `question:pcs-poll/check`. |
| Separate laws, experience and teaching | Compare the original provisions of 1824 and 1891 at `question:pcs-archive/timeline`. Inspect the gap in the fictional plaque and the distinct theological questions in `concept:pcs-conscience/probe`. |
| Check who speaks | At `concept:pcs-recognition/look`, the minutes catalog establishes a debate. The later Iphan account describes the vote. Both are institutional. Compare who helped document transmission in `concept:pcs-heritage/probe`. |
| Test two philosophical readings | `question:pcs-turn/ideas` asks about judgment and habit in a fictional meeting, with separate links to the interpretations of Epictetus and Confucius. |
| Change the form while preserving uncertainty | Try an invented note, a chair as narrator, a short crônica and the break in a two-line poem. Revise the degree of certainty at `project:pcs-zine/revise`. |
| Compare choices | At `learning-object:pcs-costs/plan` and `learning-object:pcs-prices/plan`, apply the same one-time delivery fee to two budgets. A sixth box changes the reserve. |
| Leave a discussion | `learning-object:pcs-exit/choose` is an optional, read-only scene. It allows distance, silence, leaving by an accessible route or asking for help. A blocked route changes the answer. There is no rehearsal or requirement to intervene. |

## Reconcile without importing

[The map](reconciliation.json) is an editorial proposal outside the bundle.
The [local check](checks/reconcile.py) uses the project's loaders, validators,
coverage report and reader. It writes a summary to standard output. It
cannot update either input or publish a combined package.

1. **Planning.** The map pairs each of the 15 `people` clusters
   (`pe01`–`pe05`) with one candidate passage, depth, representation and
   record revision. The `pe02-c` and `pe03-c` proposals now point to
   revision 2. For each translated slot the check reads the revision of
   the corresponding translation and rejects a missing or stale edition.
   Each topic has a specific gap in both languages. The test
   evaluates these slots in isolation on a disposable plan. It sets aside
   M1 example evidence because those records belong to another catalog.
   This yields 30 proposed draft slots, zero reviewed and zero published.
   The shared plan keeps all its original evidence.
2. **Existing records.** Seven proposed v1 association edges in `pilotLinks`
   name real pilot records and revisions. Passage IDs describe where to
   compare the material. The edges themselves operate at record level.
   The trial checks both directions in both languages, reuses the common
   taxonomy, keeps one catalog translation and validates 257 records in
   memory. A changed pilot revision requires reconciliation.
3. **The fictional headline.** `learning-object:pcs-headline/test` asks
   whether an accurate day 9 dry-mass chart establishes which seedling
   reached the first true leaf earlier. The standalone exercise can test
   that inference with no chart file. Its pilot reference is a reading
   suggestion. For a direct comparison use the two commands in the
   [reading guide](README.md). Only the joint trial adds the graph link to
   `learning-object:stage-data/compare` and the three existing pilot
   claim IDs under `claimUse`. The pilot retains its one table and its
   evidence. For reliable, same-hour observations from the same viewpoint,
   assuming the leaf stays visible, the lighter seedling's window ends
   before the heavier seedling's window starts. The headline reverses that
   order. Neither the precise moment nor a cause follows. Swapping masses
   or changing the Portuguese measure in a disposable copy fails the check.
4. **Unassigned records.** Six future questions refer only to planning
   clusters for sampling, plots, models, musical form, design and units.
   There are no speculative graph targets. Recheck the map when stable
   destinations and revisions are available.

### M7 check for the combined headline

The standalone six files are unchanged from
`38f2a0185897363849a5dadfbd5d31e7e8cd64a9`. In the original trial, adding
the three pilot claims without revising the headline failed v1 comparison
against that draft. Use the [M7 handoff](../../../authoring/HANDOFF.md)
from `4c8608e78eeceb622973f4d3dff2f2cdf5b2b297` for this check.

For a larger inspection copy, assemble the records, rights, translations
and proposed links first. Call `attach_headline_claims(draft, proposal)`
from [reconcile.py](checks/reconcile.py) once, in place of appending IDs
by hand. The function changes only the following pair in that copy.

- `learning-object:pcs-headline` advances from revision 1 to 2 in Brazilian
  Portuguese. Its two local claims stay in place. The additions are
  `claim:mass-and-stage`, `claim:dry-mass` and `claim:event-window` from
  `learning-object:stage-data`.
- `learning-object:pcs-headline@en` advances from revision 1 to 2 and points
  to source revision 2. Both texts, their authorship, rights and draft status
  stay intact. The pilot remains the sole owner of its table and citations.

The two-input trial separately advances the catalog to 6 and its Brazilian
Portuguese translation to 4, based on source 6. The owner of any larger
selection must version its own catalog and translated links. Compare that
selection against each input. In M8.4 the additional review impact covers
`pathway:pcs-verify` and `project:pcs-bulletin` and their translations.
Recheck sources, languages, access and coverage before any decision.

The [workflow check](checks/test_workflow.py) runs `authoring inspect`
against each previous catalog and compares the actual evidence edges.
These nine targeted checks also exercise stale and repeated edits, the
fictional table, and a touch visit and return in each language.

```sh
lane=content/starter/people-culture-skills
PYTHONPATH=".:$lane/checks" python3 -B -m unittest -v test_connections \
  test_workflow.Workflow.test_combined_headline_matches_m7_from_both_inputs \
  test_browser.Inspection.test_trial_touches_the_actual_pilot_table_and_returns
```

## References and permissions

On 28 December 2026 the draft authoring pass checked the relevant passages
against the linked works. [Records](records.json) give localized descriptions,
publisher, locator URL and check date. [Evidence edges](links.json) give the
section and reason in context. [Rights](rights.json) records a separate
pointer for each external work, including limits and terms when established.
Only descriptive citations travel. No external lesson, translated excerpt,
artwork, recording, community material, source PDF or learner data is bundled.

- Sixteen source URLs returned HTTP 200 to a direct read. Eight returned
  HTTP 403 in this environment. For `source:pcs-` IDs ending in
  `frames`, `memory`, `selection`, `tone`, `chronicle`, `verse`,
  `distance` and `withdraw`, the check used indexed renderings of the
  same URLs. Recheck access, editions, changes and terms before reuse.
  A successful request alone cannot establish rights.
- Use the original publication views of the historical constitutions.
  For Casa Branca use the catalog summary for the meeting and the 2024
  announcement for the vote. The scope excludes the scanned minutes and
  claims about the founding of a community. The Bahá’í anthology and Catholic
  declaration are attributed teachings. The philosophy entries are scholarly
  interpretations. The budget reference is the Banco Central do Brasil
  workbook, 2nd edition, 2026, printed page 25. The fair prices are invented.
- All 24 pointers are `citation-only`. Project writing, translations, tables
  and shared taxonomy stay on the `pending` hold. The library test supplies
  link-only bindings in memory, using three work-specific CC notices supported by the tool
  and leaving other reuse unresolved. It imports no media and records no
  permission, reviewer or approval.

## Reproduce from the repository root

Follow [project setup and browser dependencies](../../../README.md).
The lane checks use disposable files under the ignored lane `dist/` directory.
They need no network or private journal.

```sh
lane=content/starter/people-culture-skills
make verify
python3 -m knowledge check "$lane"
python3 -m unittest discover -s "$lane/checks" -v
python3 -m content.starter.people-culture-skills.checks.reconcile
python3 -m accessibility.check_reader --catalog "$lane" --preview --require-native
python3 -m authoring inspect "$lane" --target learning-object:pcs-headline@en
python3 -m authoring inspect "$lane" --target concept:pcs-recognition
python3 -m authoring inspect "$lane" --target concept:pcs-conscience
python3 -m authoring coverage --catalog "$lane"
python3 -m authoring library --catalog "$lane"
python3 -m offline plan --catalog "$lane" --preview
```

### Local evidence on 28 December 2026

Python 3.12.14, jsonschema 4.26.0, Playwright 1.62.0 and headless Chromium
156.0.8078.79 on Linux. The earlier revision 2 run covered 83 project tests
and 27 lane tests, including the note and notice, the attributed teachings
and a translation change independent of its original. The M7 comparison
above adds three tests and leaves the standalone export unchanged.

| Check | Observed result |
| --- | --- |
| v1 validation and portability | 95 records and 92 edges. The revision 2 export has 237,857 bytes and SHA-256 `2c3e5c2887ce2d2f12b745815909977f1b8448a906977201a374a3a7ac63428e`. |
| Entry and language | 299 paths per language including aliases, 263 canonical destinations and 78 inline term anchors. Direct entry, both optional foundations, accentless Portuguese lookup, nested detours and two returns were exercised. |
| Rendered offline text | The project check opened all 90 depths and made 372 source comparisons per language. Neither language had a flagged view. |
| Guide and text sizing | At 320 CSS pixels with reduced motion and scripts off, normal and 200% text with extra spacing passed the project's surface checks in both guides and both editions. Each guide exposed 184 visible relationship entries, one for each endpoint of 92 edges. |
| Reader interactions | Keyboard passage switch and source trace with storage access rejected. Touch navigation to the pilot’s fictional seedling table and back in the temporary joint draft. Captions and headers matched the data. No automatic outside request was allowed. |
| Offline commands | Plan, pack, verify and restore in preview mode checked 8 files, 3,626 local links, 24 citation warnings per edition and identical restored JSON. Both languages had 554 draft fields, zero missing and zero fallbacks. Distribution was disabled. |
| Authoring | Inspection traced the English translation of the plant headline and the sources behind the Casa Branca comparison. All 96 items per language were unreviewed. The authoring preflight reported complete fields and incomplete independent language reviews. |
| Refusals | Guest read, atlas build, regular offline pack and a publication flag alone failed. Negative fixtures also detected stale revisions, missing translations, text added to shared numeric cells, missing targets, altered source bindings and unsafe risk downgrades. |

The checks use offline Chromium with local test routing. The language and
surface checks measure specific rendered components. They cannot establish
translation accuracy, learner comprehension or WCAG conformance.

## Decisions still required

- Independent subject specialists must check the history, psychology,
  interpretation of beliefs, cultural representation, philosophy, writing,
  media literacy and civic and budget examples. The Brazilian cases are a
  narrow start. Wider geography, change within traditions and accounts
  shared by affected communities need separate, authorized work.
- Eight records, their translations and the catalog carry the safety tier.
  A qualified local violence-prevention reviewer must check language,
  non-contact options, disability access and emergency-help context.
  Workplace sources from Britain and the US cannot establish local practice.
- Independent English and Brazilian Portuguese educators must verify the
  original writing, translations, sources, vocabulary, register, literary
  choices, feedback and accessibility. Rights review and the project's own
  distribution decision remain open.
- The atlas builder correctly rejects this draft. Use only editorial
  inspection paths. Full combined reader and activity testing, real devices,
  screen readers, real-world network conditions and appropriately consented
  learner work are still pending. No participant data was collected.
  Keep M3 and M8 acceptance and any public release separate from this work.
