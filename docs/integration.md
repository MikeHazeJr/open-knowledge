# Integration and ownership

The common starting point for M2–M7 is the accepted M1 `main` revision
`1422ee06655041d7c6c023522f31c4341f6bd27b`. It records the independent G1
approval at `d9068ff`. The [goal index](goals/INDEX.md) tracks decisions,
evidence and earned work points. Assigning a lane earns no points.

## Inputs and outputs

| Boundary | Contract | Executable example |
| --- | --- | --- |
| Authoring | [Six-file input](../content/example/) and [catalog v1](../schemas/catalog.schema.json) | `python3 -m knowledge check content/example` |
| Validation | [Shape, links and hard cycles](../knowledge/catalog.py), [editorial checks](../knowledge/editorial.py) | `python3 -m unittest tests.test_graph tests.test_editorial` |
| Revision comparison | [Two snapshots](../knowledge/revisions.py), permanent routes and affected approvals | `python3 -m unittest tests.test_revisions` |
| Curriculum | [Separate inventory](coverage.md) and derived evidence report for proposed coverage | `python3 -m knowledge coverage --json` |
| Reader | [Reader](../knowledge/reader.py) resolves `ID[/level[/anchor]]`, aliases, language fallback and domain-qualified meanings | `python3 -m knowledge read --preview question:which-root/context` |
| Languages | [Originals, selection and review](languages.md), [browser locale adapter](../knowledge/intl.mjs) | `python3 -m unittest tests.test_languages` |
| Rendering | [Script-free inspection copy](../knowledge/proof.py), real input/output tested by [Chromium](../tests/test_browser.py) | `python3 -m unittest tests.test_browser` |
| Portability | [Load, export and unpack](../knowledge/bundle.py) never read other files in the source directory | `python3 -m unittest tests.test_bundle` |
| Local user | Independent [learner v1](../schemas/learner.schema.json) and [snapshot API](../knowledge/learner.py) | `python3 -m unittest tests.test_learner tests.test_reader` |

See the [contract](contract.md) for field semantics and [editorial guide](editorial.md)
for the human checks. Use `make verify` as the combined check even when a focused
test passes. Test data that pretends to be published lives only in temporary files
and memory during verification. Its approvals and permissions are explicitly
fictional. Never distribute those synthetic files or copy them into an authoring tool.

## Public access boundary

Use a project-controlled domain when the owner chooses one. Keep human-readable
deep links and redirect maps independent of hosts. A static mirror or CDN can
serve relative files without sign-in. Keep the six editable inputs, the
single JSON interchange and the full review and rights information. Replacing
a hosting provider, content store, search index or future notebook backend
must not change permanent IDs or require learners to enroll. The reference
reader needs only validated catalog bytes. No visual graph, server API, remote
font, service worker, analytics or cloud storage is required to read them.

The inspection bundle is small and checks offline behavior, including moving
the directory under another path. This is not a production distribution system.
Partition later modules with complete references, attribution and text alternatives.
Measure transfer and storage costs on real devices. Resolve the permanent
domain, hosting, access logs and retention, update policy and licenses separately.
No procurement, deployment or publication has taken place.

## File ownership

One integration owner maintains `knowledge/`, `schemas/`, `content/example/`,
`content/inventory.json`, root `tests/`, `tools/`, shared documentation,
`docs/goals/`, `MILESTONES.md`, dependencies, the build and CI. Only that
owner integrates changes into `main`. Each lane owns its directory or
directories below, including its own tests. Use the same v1 inputs throughout.

| Lane | Owned paths and responsibilities | First shared check |
| --- | --- | --- |
| M2 reader | `reader/`, guest routes, result list, search and navigation | Consume v1 bundles in a fixture-only preview. Start at any depth in a fresh session, find both roots with domain context, follow and return by keyboard and screen reader. Repeat with absent, refused and corrupt storage. Use the same typed edges for a primary interactive network and the equivalent linear list. Preserve focused context, language and return anchors on Back |
| M3 pilot | `content/pilot/`, scoped claims, sources and guided projects | Use new editorial inputs, reuse permanent IDs for the same meaning and run `check`. Compare seed stages with time and mass measures. Test transfer to music/physics and technology/art. Use original English and pt-BR writing as appropriate. Collect review and actual learner evidence separately |
| M4 activities | `activities/`, accessible renderers and future media proposals | Render the two learning objects for `skill:bound-an-event` and preserve both the table and text route. Propose versions for simulations, captions, transcripts, rights and downloads before adding fields. Test activities and feedback in English and Brazilian Portuguese |
| M5 studio | `studio/`, private journal design and fictional snapshot tests | Exercise optional history, search, resume, export, recovery and deletion independently. Keep visits, self-reports and demonstrated skills separate. Connect the studio only after M2 and M4 expose usable interfaces |
| M6 inclusion | `accessibility/`, `locales/`, `offline/`, shared acceptance scenarios | Start alongside M2–M4 using v1 language maps, typed return paths and deterministic bundles. Check original and translated English and pt-BR with fluent speakers, Arabic mixed-script examples, fallback and translated anchors, then keyboard, assistive technology, low bandwidth and offline updates on combined builds |
| M7 editorial | `authoring/`, source inspection, permissions, correction and moderation workflow | Exercise negative cases from `tests/test_editorial.py`. Verify actual credentials privately, version source and language approvals independently and keep preview data out of public ingestion |

M2 owns reader behavior. M6 checks it independently and owns shared interface
translations. M3 proposes coverage changes with evidence. The integrator updates
the inventory. M8 expansion and M9 qualification retain their
[roadmap dependencies](../MILESTONES.md#parallelization-and-integration).

## Suggested first files

- **M2** can start in `reader/index.html`, `reader/routes.mjs` and
  `reader/tests/guest.mjs`. Consume the exported `catalog.json` with the
  [reader contract](../knowledge/reader.py) as the reference. Compare
  canonical targets, vocabulary meanings, neighborhood directions and
  return anchors. Keep planned topics out of guest search.
- **M3** can own `content/pilot/manifest.json`, `taxonomy.json`, `rights.json`,
  `records.json`, `links.json` and `translations.json` together in that
  directory. Begin with one original plant question and a scoped evidence
  trail. Run `python3 -m knowledge check content/pilot`. Propose inventory
  evidence separately for integration. Never copy a synthetic approval.
- **M4** can start in `activities/interval.mjs` and
  `activities/tests/interval.mjs`. Compare `learning-object:two-notes/reason`
  with `learning-object:two-checks/predict`. In each resolved page, take the
  prompt from `levels[0].body` and check that `details.objective` points to
  `skill:bound-an-event`. Read the table caption, columns and rows from
  `details.representation` when its kind is `table`. Resolve `project:leaf-story`
  separately for `details.hints`. Keep a complete text route available.
- **M5** can start in `studio/design.md` and `studio/tests/test_snapshot.py`.
  Use [learner v1](../schemas/learner.schema.json) and
  [the local API](../knowledge/learner.py) unchanged. Propose migrations
  separately. Reading must work without a studio or valid local data.
- **M6** can own `accessibility/reader-checks.md`, `locales/en.json`, `locales/pt-BR.json`
  and `offline/edition-checks.md`. Compare English, pt-BR and Arabic routes
  with the generated editions. Coordinate UI keys with M2 and M4 before
  adding strings. Keep real participant notes and review credentials private.
- **M7** can start in `authoring/review.py` and
  `authoring/tests/test_review.py`. Exercise `bundle.load`,
  `revisions.compare(previous, candidate)` and `inventory.report(plan, catalog)`
  with proposed corrections. Require independent approval and a separate
  authorization to distribute. Never expose an editor preview to a guest.

## Shared acceptance checks

**Navigation.** Start with a question on both phone and desktop. Move between
search, reading, a term, its network or list, an activity and a source.
Make the current location and next choices clear. Return twice without losing
the query, selected meaning, passage, language, scroll position or visible
focus. Repeat by touch, keyboard and screen reader, including zoom and reduced
motion. Try English and Brazilian Portuguese with storage blocked. Check a
slow connection and an offline copy. No progress, account or prior visit may
be necessary. Record observed delays, broken transitions and untested devices.

**Visual aids and references.** M3 selects useful free references for each
pilot, including primary sources, public information and open textbooks.
M2 makes this library reachable from the relevant concepts. Show the title,
language, edition when known, relevant section and why the reference helps.
Distinguish supporting evidence from optional further reading. M4 supplies
original or cleared visuals with equivalent explanations or data tables.
M6 checks these routes in both launch languages. Verify that the reader
flags links that need a connection and the core explanation works offline.

M7 checks provenance, revision, credit and [rights](editorial.md#rights-privacy-and-contribution)
for each source and component. A work can be free to read and still require
permission to reuse. Use a citation and link when copying rights are unclear.
Verify the specific license, permission or public-domain basis before adapting,
translating or bundling any text or image. Propose extensions separately if v1
cannot describe an item. Do not create a second source registry or imply approval.

### Published lesson checks

For each candidate revision, compare the full set of lesson IDs and depths
against **every officially supported language**. Start with English (`en`)
and Brazilian Portuguese (`pt-BR`). Arabic (`ar`) exercises RTL and mixed
scripts only. A locale in a fixture or manifest confers no official status.

1. **M3 and M4** identify each lesson's complete body, vocabulary, definitions,
   examples, activities, instructions, hints, feedback, simulation controls,
   labels, captions, transcripts and accessible media alternatives. Include
   optional depths and less common outcomes such as a retry after an error.
2. **M7** checks the exact original and localized revisions, provenance,
   permissions and independent human language review for each edition.
   Check subject accuracy separately. A missing field, stale translation,
   unresolved right or absent approval keeps the proposed revision in draft.
   A successful v1 validation or inventory entry alone cannot prove completeness.
3. **M2 and M6** open each published route as a guest in each official
   language. Confirm that the selected edition supplies every applicable
   field without fallback. Switch at a term and inside an activity, go back,
   then reopen a deep link. Preserve the meaning, depth, anchor and focus.
   Repeat with storage unavailable and check downloaded editions offline.
4. **Negative check.** In a test copy remove just the Brazilian feedback or
   a caption, then separately change the source without updating its translation.
   Repeat with missing rights or language approval. Detect each gap before
   publication. Verify the prior valid edition remains
   open without an account, a progress record or a language change. Exercise
   labeled fallback separately in a preview and an exceptional legacy case.
   Neither earns coverage. Never use a completeness check to filter guest routes.

### Simulation checks

Choose a question where changing an input helps explain a relationship.
Keep the controls simple. Let a learner predict, change one variable, inspect
the effect and reset without a graded step. State which quantities stay fixed,
the units, assumptions, valid range and limits of the model. Distinguish
simulated results from measurements.

M3 supplies a source and a reference case. M4 compares outputs with independently
calculated expectations, including a boundary, a change of input and reset.
Justify any numerical tolerance. M6 checks that keyboard and screen-reader
users can make the same comparison through labeled controls, text or tables.
Check every supported language. Presentation and rounding can vary by locale,
but the underlying result must agree across views.

For example, use the [UNSW model of an ideal string fixed at both ends](https://www.phys.unsw.edu.au/jw/strings.html).
Hold tension and mass per unit length constant. Doubling the vibrating length
halves the fundamental frequency. Check the trend and the ratio numerically
and in the accessible output. This is an illustrative test, with no claim of
an implemented or reviewed simulation.

## Network acceptance example for M2

Start with the [neighborhood API](contract.md#neighborhoods-and-curriculum-plans)
and the two existing meanings of root. Render a small selected neighborhood,
let the user expand or backtrack, and test identical targets and explanations
in a list. Preserve the selected term, language, camera context and visible
focus through zoom, pan, expansion and Back. Resource links must be reachable
without interpreting a drawn line. Make all hidden neighbors discoverable.

The `strings-and-waves` cluster is a **proposal**, pending M3 authoring and
review. A plucked string vibrates. Frequency describes a repeating vibration.
Treat the frequency connection as descriptive. For mathematics and music,
compare harmonics in an idealized string model and discuss tuning. For acoustic
instruments, trace the coupling through the bridge and body to sound in air.
In electronics, a magnetic pickup can turn suitable string motion into an
electrical signal. These are distinct mechanisms and applications. Avoid a
single causal chain through all the subject names. Source leads include
[UNSW on strings](https://www.phys.unsw.edu.au/jw/strings.html),
[UNSW on guitar acoustics](https://www.phys.unsw.edu.au/music/guitar/guitarintro.html)
and [Penn State on pickup mechanisms](https://www.acs.psu.edu/drussell/guitars/pickups.html).
Create and review a scoped claim for each causal edge before including it.

## Integration procedure

1. Verify the common base above. Each lane hands off its exact
   commit, changed paths, entry point, commands, results, open issues and any
   required interfaces. Include public-safe evidence for each affected goal.
   Fetch current `main` and preserve intervening work.
2. Bring any cross-lane schema request to one integration owner with a minimal
   example, migration and rollback, old-reader behavior and failing test. Agree
   a new version before any producer or consumer switches. Keep local data and
   content migrations independent.
   For lesson coverage or simulation proposals, reconcile M3 content, M4 activity
   data, M2 rendering, M6 language and offline checks and M7 approvals together.
   Keep v1 unchanged until a compatible shared proposal has been reviewed.
3. Integrate one change at a time, starting with approved contracts, then
   compatible producers and consumers. Re-run `make verify`, affected lane checks and the guest,
   accessibility and editorial scenarios on the combined revision. Re-audit
   affected goals when behavior changes. Review all commits and attribution
   as public source before pushing. A lane push alone may have no
   [CI run](verification.md#public-ci-boundary).
4. Document exact tested revisions and unresolved issues in the shared Goals
   workflow. No automated releases or deployments. Distribution requires a
   separate owner decision after content, safety, rights and launch review.

## Open decisions

- Separate licenses for software and original content, authorized approvers,
  compensation and attribution terms if contributions begin. No license chosen.
- Permanent public URI base and redirect stewardship, translation workflow,
  versioned external mappings, and offline package update and withdrawal policy.
- Consenting learner pilot, qualified subject and language reviewers, assistive
  technology and device matrix, privacy and moderation safeguards.
- Revisit the provisional 220 WP baseline against M3 evidence. M1 establishes
  interfaces only. It does not measure authoring throughput or learner outcomes.
