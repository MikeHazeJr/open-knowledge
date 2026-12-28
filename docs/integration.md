# M1 handoff

Start from the [goal index](goals/INDEX.md) for the audited revision, status,
work points and limitations. Use the matching commit of all files below. Only
the integration owner changes the shared formats, reference code and fixture.
Later lanes are proposals and have no assigned owners in M1.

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

## Proposed independent lanes after G1 approval

| Lane | Proposed ownership | First shared check |
| --- | --- | --- |
| M2 reader | `reader/`, guest routes, result list, search and navigation | Consume v1 bundles in a fixture-only preview. Start at any depth in a fresh session, find both roots with domain context, follow and return by keyboard and screen reader. Repeat with absent, refused and corrupt storage. Use the same typed edges for a primary interactive network and the equivalent linear list. Preserve focused context, language and return anchors on Back |
| M3 pilot | `content/pilot/`, scoped claims, sources and guided projects | Use new editorial inputs, reuse permanent IDs for the same meaning and run `check`. Compare seed stages with time and mass measures. Test transfer to music/physics and technology/art. Use original English and pt-BR writing as appropriate. Collect review and actual learner evidence separately |
| M4 activities | `activities/`, accessible renderers and future media proposals | Render the two learning objects for `skill:bound-an-event` and preserve both the table and text route. Propose versions for simulations, captions, transcripts, rights and downloads before adding fields. Test activities and feedback in English and Brazilian Portuguese |
| M6 inclusion | `accessibility/`, `locales/`, `offline/`, shared acceptance scenarios | Start alongside M2–M4 using v1 language maps, typed return paths and deterministic bundles. Check original and translated English and pt-BR with fluent speakers, Arabic mixed-script examples, fallback and translated anchors, then keyboard, assistive technology, low bandwidth and offline updates on combined builds |
| M7 editorial | `authoring/`, source inspection, permissions, correction and moderation workflow | Exercise negative cases from `tests/test_editorial.py`. Verify actual credentials privately, version source and language approvals independently and keep preview data out of public ingestion |

M5 follows usable M2 and M4 interfaces. It owns the eventual journal UI and
storage, rich local search, recovery and deletion. Reading must finish even if
that subsystem is unavailable. M6 and M2 share the cold-link and focus tests.
M8 expansion and M9 qualification remain separate. No follow-on work is
authorized by this document.

## Suggested first files

After G1 approval, fetch the integrated `main`, record its full revision once
and branch every lane from that same revision. The [goal index](goals/INDEX.md)
identifies the separately audited integration commit. Confirm that its tested
contracts match the selected base. The following are proposed new files,
with no framework or hosting commitment.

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
- **M6** can own `accessibility/reader-checks.md`, `locales/pt-BR.json`
  and `offline/edition-checks.md`. Compare English, pt-BR and Arabic routes
  with the generated editions. Coordinate UI keys with M2 and M4 before
  adding strings. Keep real participant notes and review credentials private.
- **M7** can start in `authoring/review.py` and
  `authoring/tests/test_review.py`. Exercise `bundle.load`,
  `revisions.compare(previous, candidate)` and `inventory.report(plan, catalog)`
  with proposed corrections. Require independent approval and a separate
  authorization to distribute. Never expose an editor preview to a guest.

Keep `knowledge/`, `schemas/`, `content/example/`, `content/inventory.json`,
`tests/`, `docs/goals/`, `MILESTONES.md`, the build and CI under one integration
owner. A lane can propose changes with a minimal failing example and its own
compatibility check. Avoid simultaneous edits to shared contracts or status.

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

1. Fetch the latest `main`. Verify the M1 gate and the exact base before
   creating branches. Record one owner per lane. Do not edit other lanes or
   generate a parallel schema. Preserve intervening work.
2. Bring any cross-lane schema request to one integration owner with a minimal
   example, migration and rollback, old-reader behavior and failing test. Agree
   a new version before any producer or consumer switches. Keep local data and
   content migrations independent.
3. Integrate approved contract changes first, then small compatible producers
   and consumers. Re-run `make verify`, affected lane checks and the guest,
   accessibility and editorial scenarios on the combined revision. Re-audit
   affected goals when behavior changes. Review all changes as public source.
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
