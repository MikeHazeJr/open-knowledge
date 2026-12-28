# M7 · Authoring, governance and integrity

Implemented for independent review. No acceptance points claimed.

This lane starts at `1422ee06655041d7c6c023522f31c4341f6bd27b` (verified against remote
`main`). The only changes since the accepted G1 evidence at
`d9068ff312063fd0b01be09f1cfd72c2164c68c0` are its two goal records.
This branch owns only `authoring/`. It consumes the six-file v1 catalog,
revision comparison and inventory report. Changes to shared formats, the
build and milestone status belong to the integration owner.

## Acceptance criteria

The [roadmap](../MILESTONES.md) allocates 22 provisional points. This lane
also follows [the revised M7 acceptance checks](https://github.com/MikeHazeJr/open-knowledge/blob/6ef9feaeddb4323cff4e74c9b56d622414dad300/MILESTONES.md#m7--content-authoring-governance-and-integrity)
without moving its base. Keep these criteria open through independent
review of the pushed implementation.

- [ ] M7.1 Build a structured editor/importer for concepts, sources, learning objects, associations, translations and assets. Support editing and version comparisons. Allow authors to create and edit originals in any language. Queue stale translations for independent review and hold incomplete lesson revisions out of publication. (7)
- [ ] M7.2 Review and publication workflow from draft through review, revision, publication decision and correction. Include source provenance, claim-level evidence, qualifications and license metadata. No unchecked automatic fact publication. (6)
- [ ] M7.3 Author/reviewer roles with optional contribution and private state. Design moderation, age safeguards, reporting, privacy and permission model before community features are enabled. (5)
- [ ] M7.4 Validate editorial export, link checking, duplicate detection, revision/rollback of content, and a documented reviewer process. (4)

A reviewer must be able to inspect a new concept and citations, request and
verify a correction, approve an exact version and restore earlier material.
Trace every translation to method, source revision and qualified review.
Require separate subject and language decisions for originals and translations
including Brazilian Portuguese. Keep the public reading path free and isolated
from the private workflow. Unreviewed machine material cannot pass.

## Additional evidence required

- Require full native English and Brazilian Portuguese editions for every
  published lesson, including linked material, mixed-language runs and
  media alternatives. Check revision, method, terminology, subject matter
  and locale-specific approval. Allow missing-translation fallback in draft
  preview and explicitly labeled legacy gaps only. Arabic remains a fixture.
  Test missing feedback, missing captions, stale text, unresolved rights
  and incomplete language review separately. Check that the last valid
  publication stays open without a learner prerequisite unless withdrawn.
- Distinguish a bibliographic record from its subject. Separate link-only
  use, reuse, redistribution and remix for a specific edition or asset.
  Check attribution, changes, license compatibility, provenance and rights
  evidence independently of the distribution decision.
- Exercise ordinary local entry points, negative cases and an accessible
  editing path. Keep all simulated decisions in disposable tests. No
  contributor credentials, private notes, raw submissions, third-party files
  or learner records belong here.
- Document the M2/M3 handoff and outstanding decisions. A local test cannot
  grant rights, verify a person's credentials, count as human review,
  release a catalog or establish accessibility conformance.

## Implementation and checks

Implementation commit `0cda58fd76f6c3bb47228bf1a6405a03289167d5` was tested
from the repository root on 2026-12-28 UTC. This lane depends on the M1
catalog, revision and language projections. It keeps the v1 wire format,
guest code and shared project files unchanged. Only `authoring/` changed.

| Goal | Implementation | Repeatable evidence |
| --- | --- | --- |
| M7.1 | [Structured offline desk](README.md), six-file and bundle import, record and passage editing, translation queue, scoped assets and change comparison | [Editor checks](tests/test_desk.py) and [revision tests](tests/test_editing.py) cover a Portuguese original, translations at the same anchor, typed links, search, a new citation and stale revisions. |
| M7.2 | [Author and reviewer procedure](GOVERNANCE.md), source and claim traces, separate language, subject, link, rights, moderation and owner decisions | [Ordinary commands](tests/test_flow.py) add a concept, trace a claim, return the submission, correct it, simulate independent decisions, inspect the v1 draft and restore earlier wording as a fresh draft. [Language tests](tests/test_native.py) cover fallback, tables, provenance and independent review. |
| M7.3 | Custodian-only local history, role expiry, scope, independent checks and a design for consent, reporting and withdrawal | [Role tests](tests/test_review.py) refuse self-review, inadequate language and specialty roles, stale or altered forms, tampered histories, competing writes and reused approvals. No real appointment, posting or collection of learner data occurred. |
| M7.4 | [Reference intake](REFERENCES.md), duplicate findings, offline link validation, human reachability queue, draft export and rollback | [Library checks](tests/test_library.py) separate discoverable metadata from work-specific rights. Tests also cover incomplete or incompatible grants, attribution, adaptation changes, stable destinations, withdrawal and restoration. |

### Observations

- `python3 -m authoring verify` passed 61 tests, including 8
  offline Chromium tests. `make verify` passed project consistency, v1
  validation and 83 tests. The checkout stayed clean. The [operator guide
  tests](tests/test_docs.py) exercised the actual private JSON examples and
  confirmed that the proposed public fields still fail v1.
- [The Atlas handoff check](tests/check_atlas.py) passed both cases against
  the [M2 reader](https://github.com/MikeHazeJr/open-knowledge/tree/5dd37ce696349f201b0129352bea37bbec645df7/reader)
  in isolated temporary storage. The actual builder refused the raw and
  reviewed drafts without writing an edition. Its complete fictional build
  preserved the catalog byte for byte and both direct language levels.
  A non-English initial locale and an embedded language change each held
  both the local owner form and Atlas build. Offline Chromium opened
  `concept:marker/spot` at 320 CSS pixels in both languages, displayed
  the expected native passage and locator, and followed the citation by
  keyboard to `source:card` without a fallback or storage access.
- The example has 31 records plus the catalog. `python3 -m authoring coverage
  --require-complete` returned 1, as required. English had 5 incomplete and
  27 unreviewed targets. Brazilian Portuguese had 24 incomplete and 8
  unreviewed targets. No example counted as a reviewed or published lesson.
  The shared inventory still reports 15 draft slots of 765 planned.
- In [disposable component checks](tests/test_components.py), the prior
  `concept:marker/spot` revision 1 remained directly readable in `en` and
  `pt-BR` with no fallback, account, progress or language change. Each
  separate candidate failed when missing Brazilian retry feedback, missing
  one Brazilian caption, changing the source without refreshing its translation,
  leaving permission pending or omitting independent language review.
  The prior guest bytes stayed unchanged. All positive decisions and the prior
  edition in this exercise were simulated in temporary storage or memory.
- The legacy case in [the language tests](tests/test_native.py) used the
  disposable `bilingual()` fixture from [test support](tests/support.py).
  It simulated the review and made a private proof. To reproduce an
  exceptional old v1 shape in memory, it set the mode to published and
  removed just `body.pt-BR` from `concept:marker/spot`. M1's ordinary
  `Reader` kept that exact route open with requested language `pt-BR`,
  actual language `en` and
  `fallback` true. The M7 report failed field and review completeness.
  Draft import refused the legacy approval. No owner decision, guest
  file or public distribution resulted. The preview case exercises
  fallback in the reverse direction on `question:seed-outline/sketch`.
- The source exercises cover six selected items and include links to the
  specific rights notices. The single-record OTL import for 167 preserved
  title and edition separately and left item rights unverified, link-only.
  Raw bibliographic responses and third-party files are absent from the branch.
- Keyboard and offline checks used generated HTML bytes at an intercepted
  test origin with no outside requests. They covered 320 and 1280 CSS pixels,
  reduced motion, storage refusal, mixed RTL and LTR text, search, focus and
  two returns, private downloads and Brazilian Portuguese review controls.
  Managed Chromium blocked direct `file://` navigation. Opening the file from
  disk on an unrestricted browser remains unverified.

### Pilot integration check

I used only the six v1 files from the [M3 draft](https://github.com/MikeHazeJr/open-knowledge/tree/73bc7e194fd36d3ffbe41cb03a33c37ca81fe006/content/pilot)
in a temporary directory. The [pilot inspection](HANDOFF.md#check-the-m3-draft)
and private `start`, `desk --locale pt-BR`, `coverage --store`, `library --store`
and `export` used the ordinary entry point. No roster or review was supplied.

- The importer kept 162 draft records and 163 draft translations. The desk
  traced `question:more-mass` through `claim:barley-mass` revision 1 to
  `source:esoil` revision 1 with a supporting locator and the `cite-esoil`
  reference credit. The shelf retained 59 supporting and 9 qualifying
  evidence links. It left all 45 sources link-only, awaiting specific
  item checks. Original rights remain pending. No decisions were recorded.
- Both duplicate warnings were label matches between `concept:plant-root`
  and `concept:polynomial-root`, one per language. Keep their distinct
  meanings and IDs. Verify that a reader can distinguish them in search.
- All 1,049 localized maps enumerated by v1 had both language keys.
  Both editions still reported 160 unreviewed targets and 3 with missing
  native coverage. The additional checks concern seven shared cells with
  letters. They appear to identify rows. Their meaning and use in related
  passages require an explicit decision.
- I ran [M6's publication check](https://github.com/MikeHazeJr/open-knowledge/blob/c7dab0fdf16ff560b46f4c9fed45ab0faee4750e/accessibility/publication.py)
  against that same draft in isolation. `python3 -m accessibility.publication
  --preview --catalog content/pilot --require-ready` returned 1. M6 counted
  80 records with levels, 174 depths and 1,001 required maps. The remaining
  48 maps are vocabulary, checked separately in M6. The seven exact cells
  and the set of 163 targets awaiting language review matched M7 in each
  language. Three of those targets also lack native coverage and so appear
  under missing in the M7 totals. Both checks held the draft.
- The strict coverage check returned 1. The Brazilian Portuguese desk
  built locally. Export matched M1's canonical draft byte for byte.
  The ordinary guest command refused that draft as unpublished.
- At 320 CSS pixels in offline Chromium the Portuguese desk retained the
  selected language from question to claim and source. Two keyboard
  returns recovered focus, scroll, language and search. Both the queue
  and reference view fit the viewport. Browser storage was blocked.
- On the earlier desk at `e665f6a0ed4c5018ccd5bf841e741ad3591acd8a`,
  navigation plus the first layout check took 22.15 seconds. A second run
  in one managed Chromium session measured navigation alone. A blank
  document took 8.09 seconds, a blank padded to the earlier desk's
  size 11.67, the earlier desk 12.72 and
  the revised desk 11.58. The earlier desk switched the claim and source
  back to English. The revised desk kept both in Brazilian Portuguese.
  Its separate full pilot run took 17.97 seconds through the first layout
  check. These are isolated cloud observations. Repeat on target devices before
  drawing conclusions about performance.

| Revision 1 target | Levels to inspect | First column of shared rows, starting at row 0 |
| --- | --- | --- |
| `learning-object:stage-data` | `compare`, `feedback` | `A`, `B` |
| `learning-object:signal-map` | `trace`, `feedback` | `A`, `B` |
| `learning-object:tone-data` | `match`, `feedback` | `A`, `B`, `C` |

The integration owner should coordinate this with M2, M3, M6 and M7.
One option is to use numeric row identifiers and update all referring
passages, answers and feedback in both editions, then repeat review.
If retaining the letters, first agree on how to verify language-neutral
identifiers across the editor, reader and accessibility checks. Test
that ordinary words and units in shared cells still fail. No exception
was made in this lane. No pilot file was changed or included.

### Outstanding evidence and ownership

- An independent auditor must replay both commands at the exact pushed
  revision. This record assigns no acceptance points.
- Real authorship, consent, conflict checks, reviewer competence, live link
  and edition checks, item permissions, license compatibility, factual accuracy
  and fluent human review of every original and translation remain required.
  No automated result establishes these facts.
- Follow [the integration handoff](HANDOFF.md) for M2, M3, M4 and M6. The
  shared owner must reconcile every guest route, level, component, language,
  simulation, alternative and right on the actual online and offline builds.
  A local draft or checklist cannot demonstrate that the inventory is exhaustive.
  A selection containing private activity workpapers cannot authorize a v1
  distribution. Check [the M4 activity proposals](https://github.com/MikeHazeJr/open-knowledge/blob/642b58ac927d113fadaed6f13833e1a1c2625986/activities/INTEGRATION.md#future-catalog-proposal-for-the-integration-owner)
  before defining a shared model or media interface. Test touch, screen
  readers, real devices and language quality separately. Accessibility
  conformance and educational outcomes remain open.
- Keep unresolved, stale or withdrawn material out of publication. A real
  release requires separate owner authorization and combined qualification.
  This lane did not publish lessons, open a service or contact participants.
