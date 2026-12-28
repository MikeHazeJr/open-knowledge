# M8.3 editorial handoff

This directory proposes a first set of technology, creative production and
music lessons behind the existing M3 review gate. The goal is to let someone
test a simple rule, stage and describe a scene, and explain timing and sound
using a single fictional paper theatre. [Start in English or Brazilian
Portuguese](README.md). All records remain unreviewed drafts. No milestone
acceptance, distribution permission or work points are claimed.

| Boundary | Value |
| --- | --- |
| Parent | `e7b21ac5adec1538c974065f585e9b661c554bfa` |
| First material commit | `a494bf2c7d35e12680e314d98dbc22241a920377` on `m8/starter-technology-arts-music` |
| v1 export at revision 2 | 202,561 bytes, SHA-256 `5063e858a2b15b41a29961722f9884fc6c4b952ed1d5b915ef176a0fbb81301b` |
| Selection | 18 concepts, 5 questions, 3 optional paths, 4 skills, 8 exercises, 3 projects, 19 scoped claims and 17 sources |
| Direct access | 85 teaching passages and 69 inline occurrences, for 231 addresses per language including the 77 records |
| Relations | 41 associations, 26 applications, 9 advisory foundations and 23 evidence links. No mandatory prerequisites |
| Provenance | 45 English and 32 pt-BR original records. AI-assisted writing throughout, 78 machine translations including the package. Four original rights records pending |

## Reconciliation

The [manifest](manifest.json), [taxonomy](taxonomy.json), [rights](rights.json),
[records](records.json), [links](links.json) and [translations](translations.json)
are the entire [v1 input](../../../docs/contract.md). Use this directory
as a standalone selection. The `tam-` prefix applies to new permanent IDs
and rights keys. Existing domain, lens and relation keys keep the pilot's
wording. Every passage is available directly. Both text and table exercises
serve each skill, and each path reaches a project and the shared transfer
question. The example and pilot remain independent of this selection.

[Reconciliation notes](reconciliation.json) are for an integration editor.
The catalog loader ignores them. Their wording has the same machine draft
and pending rights status as the selection. The [reconciliation tests](checks/test_reconciliation.py)
use the real pilot revision 5 and the [inventory](../../inventory.json)
revision 2 with the [pilot proposal](../../pilot/checks/coverage_proposal.py).
They work entirely in memory.

- `pilotLinks` contains 12 proposed v1 associations with a reason in each
  language. In a disposable compilation each end resolves in both directions
  through `Reader.neighborhood`. The revision comparison changes only the
  compilation, its translation and the new records and translations. A pilot
  link inserted directly into this standalone catalog fails validation.
- `passages` proposes 16 passages across nine [curriculum clusters](../../../docs/curriculum.md).
  They fit 32 distinct language slots in the trial, all in draft. The
  quantization introduction leaves the existing pilot explanation of
  sensing and signals in place. No advanced, audio, video, simulation or
  diagram coverage is requested.
- `futureConnections` holds six ideas tied to planning keys for plotting,
  counterexamples, intervals, ratios, stories and verse. These need exact
  counterpart passages and review before they can become v1 links. The
  shared integration owner must reconcile the taxonomy, new compilation
  rights, safety tier, revisions, relationships and inventory after review.

| Planning keys | Representative material | Limit of the proposal |
| --- | --- | --- |
| `te01-a`, `te01-b` | Compare a code with a limit, distinguish reading time from code resolution | Idealized numbers. No circuit, device instructions, real component behavior or equipment |
| `te02-a`, `te02-b` | Trace an ordered decision and revise a two-state cue card with boundary tests | Hand execution. A matching log alone cannot identify an implementation |
| `ar01-b`, `ar02-a`, `ar02-b` | Choose what to frame, match a bow across a cut, describe a sound and plan two endings | Written production choices. Audience reactions and accessibility of a finished production need separate testing |
| `mu01-a`, `mu02-b` | Recount six beats, separate starts and durations, compare signed sample sums | Fixed pulse, simple meters and aligned mono samples. No score, recording or perceptual loudness claim |

## Source and art review

[Source records](records.json) include an HTTPS citation, source language,
publisher, checked date and an original title or localized title with a
reading guide. Each evidentiary [link](links.json) identifies a passage,
stance and bilingual rationale. Publisher names and locators retain the
reference language. The item-specific [ledger](rights.json) limits all
17 external works to citations. For each of the following groups, verify
the identified passages, exceptions and link terms again before a decision.

| Source ID suffixes after `source:tam-` | Basis checked on 2026-12-28 | Rights question |
| --- | --- | --- |
| `adc`, `threshold`, `machine`, `branch`, `testing` | Analog Devices 20.2, TI comparator overview, NIST state transitions, Brazilian Python 3.14 section 8.1, NC State boundary values | Check institutional terms and the NIST entry's third-party notice. Keep hardware files, diagrams, code and sample tests out |
| `space`, `emphasis`, `shots`, `cut` | Getty's design guides, Ohio State's chapter 8 on shot distance and glossary on match on action | No museum images, clips or stills. The film book's noncommercial notice has exceptions |
| `captions`, `transcript`, `guide` | W3C WAI caption and transcript guidance, Brazilian Ministry of Culture guide section 2.1.3 in the 2016 PDF | Review the specific document and edition. No excerpts, captions from films or third-party examples imported |
| `metre`, `glossary`, `audio` | Open Music Theory definitions of pulse, meter, tempo and rhythm, W3C Web Audio 1.20 and 4 | Review share-alike exceptions and dated W3C terms. No music, performance or notation imported |
| `bars`, `ibge` | UK Analysis Function module 5 on zero baselines, IBGE Educa on axes and consistent bars | No source graphics or source datasets. Check the image exclusions and item permissions independently |

[The comparison script](framing.py) and [styles](framing.css) are an
original AI-assisted local teaching aid with distribution rights pending.
It draws bars from the existing fictional `learning-object:stage-data`
at record revision 2. The canonical record digest binds the labels,
assumptions and data together. Any change calls for a fresh check in both
languages. No second plant dataset, image, remote dependency, new v1 kind
or shared asset is introduced. The generated review directory contains
unaltered pilot and starter proofs for direct local links. This aid stays
outside the catalog and its offline archive.

For each plant the mark by the code gives whole-seedling dry mass on day
9. Keep the physical distance per milligram the same. Panel A starts at
zero. Panel B masks the first 30 mg and labels that omission. The total
ratio is four thirds, the visible excesses have a three-to-one ratio and
the difference stays at 12 mg. Both panels have text and the same source
table with the measurements as row headers. Separately, compare the last
absence and first presence of each first true leaf, assuming persistent
visibility and reliable checks from the same angle and at the same hour.
The lighter seedling's interval comes first. Neither the mass ranking nor
the order of events alone supplies a cause.

## Verification on the first material commit

On 2026-12-28, a clean archive passed `make verify` (83 tests) and the
[starter suite](checks/) (19 tests). The latter uses the project setup,
Python 3.12.14, Playwright 1.62.0 and headless Chromium 156.0.8078.79.
Repeat from the root with a new, private temporary directory.

```sh
umask 077
work=$(mktemp -d)
p=content/starter/technology-arts-music
make verify
python3 -B -m unittest discover -s "$p/checks" -v
python3 -m knowledge export "$p" > "$work/catalog.json"
python3 -m knowledge unpack "$work/catalog.json" "$work/editable"
python3 -m knowledge compare "$p" "$work/editable"
python3 -m authoring inspect "$p" --target source:tam-bars
python3 -m authoring library --catalog "$p"
python3 -m authoring start "$work/desk" "$p"
python3 -m authoring status "$work/desk" --target claim:tam-baseline
python3 -m authoring export "$work/desk" "$work/from-desk.json"
cmp "$work/catalog.json" "$work/from-desk.json"
python3 -m authoring coverage --catalog "$p"
python3 -m accessibility.publication --preview --catalog "$p"
python3 -m offline plan --catalog "$p" --preview
python3 -m offline pack "$work/draft.zip" --catalog "$p" --preview
python3 -m offline verify "$work/draft.zip" --catalog "$p" --preview
python3 -m offline restore "$work/draft.zip" "$work/restored" --catalog "$p" --preview
cmp "$work/catalog.json" "$work/restored/catalog.json"
```

- The v1 round trip reported zero changes. Both comparisons returned
  identical bytes. The private offline preview had eight files, 3,314
  checked local links and `distributionAuthorized` set to false.
- The accessibility check found 501 translatable fields, with no missing,
  fallback or mixed shared cells. Vocabulary lookup covered 68 English
  and 69 pt-BR terms. The editorial desk counted 78 unreviewed targets
  per language. Removing a translated header and adding a word to a
  shared numeric cell each failed field coverage. An invalid source revision
  failed v1 validation.
- Normal `knowledge read` without preview and `reader --catalog` both
  rejected the draft. The published reader produced no site.
  `authoring coverage --require-complete` and
  `accessibility.publication --preview --require-ready` each exited 1.
  No approval or permission was added for testing.
- The script-free proofs matched the ordinary `knowledge editions`
  output. The browser compared displayed headings, body, term names and
  definitions, hints, table captions, headers, cells and feedback against
  the authored wording in both editions. The M6 matrix covered 170 passage views.
  Keyboard navigation opened two terms, switched language, then returned
  twice to the exact words. A touch-emulated route opened mix feedback,
  switched to English and followed the skill to its project.
- Checks independently recomputed the first surplus cue at 500 ms,
  the four crops and their visible squares, six beats ending at 3,000 ms
  at 120 beats per minute, and signed mono sums of 0, 3, 0 versus 3, 5, −1.
  The paired chart checks covered scale, source drift, keyboard links,
  header roles and narrow reflow at 320 CSS pixels with 200% text and
  forced colors.

The five browser tests also passed on Playwright Chromium 151.0.7922.34.
As a separate layout check, the generated HTML with the same CSS placed
inline in memory preserved the four bar lengths, narrow widths and table
roles in Chromium 151 and WebKit 26.5. This covered English and pt-BR
at 1,000 and 320 CSS pixels with a second 320-pixel pass at 200% text.
WebKit rejected navigation with its offline flag set. A separate WebKit
run intercepted every page request in memory and served only the original
generated HTML and CSS. Tapping through to the pilot comparison and to
the starter baseline worked in both languages, with no unexpected page
requests. The complete navigation suite ran in Chromium. Firefox 153.0
failed during sandbox startup before opening a test page. Direct local-file
navigation, physical devices and screen readers remain unverified.

## Revision 2 corrections

Compared with `befc2da8eb827f0f130c7c9703b0f519c2f67816`, the v1 comparison
identifies four changes. The Portuguese original of `concept:tam-captions`
and its English translation now explicitly synchronize captions with audio.
The English catalog and its Portuguese translation distinguish contributions
of 3 and −3 from two zero inputs on the advisory link from
`question:tam-silence` to `concept:tam-mix`. All four revisions advance to 2.
The 14 dependent items identified for review remain drafts.

The separate chart explanation says that each bar in B omits the first
30 mg. Both languages convey this even when forced colors hide the pattern.
The four targeted checks passed for caption timing and cancellation,
revision tracking, signed sums and the bilingual chart at 320 CSS pixels
with enlarged text and forced colors. The pilot table, source citations
and rights holds are unchanged.

## Decisions still needed

1. Keep the M3 and M8 review gates open. Have independent subject
   reviewers check the electronics model, program traces, film and design
   terminology, accessibility guidance and musical assumptions. Fourteen
   records plus the package carry the safety tier. Review the idealized
   comparator and its links with an appropriately qualified specialist.
2. Arrange independent English and Brazilian Portuguese review for both
   originals and translations, including vocabulary, chart explanations,
   claims, source descriptions, controls, captions and feedback. Verify
   the citation and compilation rights, the chart, pilot dependencies and
   proposed links through the [editorial workflow](../../../authoring/README.md).
   Keep evidence of decisions in the authorized private process.
3. Test with assistive technology and real devices. In a separately
   authorized learner review, check whether people can explain the extra
   cue, distinguish a hidden prop from an absent one and give the same
   reasoning in words or a table. Check how learners interpret the
   truncated baseline and the open-ended revisions. No participant
   testing or independent review is represented here.
4. Revisit deeper electronics, other production techniques, meter across
   traditions and additional accessible media with qualified editors.
   Any future publication or integration needs a fresh review of the
   actual assembly, all changed dependencies and the outstanding pilot
   requirements. No inventory, release or publication state has changed.
