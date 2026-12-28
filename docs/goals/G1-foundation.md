# G1 — M1 integration

Status: done
Completed: 2026-12-28
Depends on: G0
Started: 2026-12-28

## Objective

Establish one portable, editor-checkable knowledge contract and a separate private
state contract for the free public platform described in [the brief](../BRIEF.md).

## Acceptance criteria

- [x] **G1a is done** (5 WP for M1.1) **Evidence** — Independent approval at 26f80e8 in G1a.
- [x] **G1b is done** (4 WP for M1.2) **Evidence** — Independent approval at 26f80e8 in G1b.
- [x] **G1c is done** (5 WP for M1.3) **Evidence** — Independent approval at 26f80e8 in G1c.
- [x] **G1d is done** (4 WP for M1.4) **Evidence** — Independent approval at 26f80e8 in G1d.
- [x] A small sample concept cluster with sources, two domains, multiple formats and a project validates, exports and round-trips without data loss. No unresolved schema conflicts or hidden dependencies. **Evidence** — CatalogTests and BundleTests validated the example, restored all six source values and compared independent exports. The walkthrough reproduced the original bytes.
- [x] Exercise all records and depths from cold links without an account or progress. Prove that a vocabulary link supplies an inline meaning, leads to a deeper explanation and returns to the same passage. Test keyboard access and accessible names. Clearing private history leaves all access intact. **Evidence** — GuestTests exercised every route in a synthetic published catalog. PrivateTests and BundleTests checked deletion and unusable local history. OfflineBrowserTests checked the exact focused term and accessible names.
- [x] Follow a stable link across language changes, including an RTL view and a visible fallback, using the exported example. Demonstrate locale-aware lookup and formatting. Keep every depth open on the standalone local path. **Evidence** — LanguageTests and OfflineBrowserTests exercised a stable passage across editions, mixed scripts and explicit fallbacks. The locale adapter compared localized dates, numbers and search.
- [x] Demonstrate the pt-BR contract with a Brazilian Portuguese original, accent-aware discovery, localized text, a learning activity and keyboard language switching. No launch readiness claim. **Evidence** — BrazilianExamples and OfflineBrowserTests exercised germinação, its accentless lookup, a Portuguese-only lesson, a later English translation at the same anchor and the Brazilian controls.
- [x] Exercise the evolving inventory against actual catalog records. Keep coverage, review and language independent of learner history. Demonstrate an English-default preview, Brazilian originals and retraceable guest navigation. **Evidence** — InventoryTests checked each proposed combination against the catalog. GuestTests, BundleTests and OfflineBrowserTests exercised direct reading and returns with no inventory or private state input.

## Verification

Run `make verify`. Confirm the verdicts and revisions for each sub-goal.
Inspect the exported and restored fixture, programmatic guest reads, independent
private-state tests and keyboard traversal of the same data through the CLI.
Screen reader usability and translation quality require later human qualification.

Use the exported JSON to verify the same passage in different languages. Check the offline language links, search and formatting examples, and reading with no learner state.

## Plan

Audit G1a–G1d on the same pushed revision where possible. Recheck any changed
dependencies. Audit the integrated result and hand off only M1.

## Decisions

- 2026-12-28, project decision. Split M1 into G1a (M1.1, 5 WP), G1b (M1.2, 4 WP), G1c (M1.3, 5 WP) and G1d (M1.4, 4 WP). Keep the original combined round-trip scenario here. G0 preserves the roadmap baseline.
- 2026-12-28, project decision. Retain the original combined check and add unconditional access, deep links, keyboard return and history independence. Treat every hard prerequisite as structural advice.
- 2026-12-28, project decision. Extend integration checks with multilingual originals, visible fallback, RTL, native Brazilian Portuguese examples and an English-default development view. Preserve selected languages. Use portable static files for local verification.
- 2026-12-28, project decision. Require an evidence-based inventory that evolves independently of launch. Add a typed neighborhood contract for the M2 network and its accessible list. M1 ships no visual graph or curriculum.
- 2026-12-28, integration. Rebuild from the original main for the public repository. Retain the M1 criteria and estimates. Keep personal details and internal process material outside the public tree. No release.

## Evidence log

2026-12-28. Confirmed the original roadmap on main at ae05393. The sub-goals and final integration require their own independent approvals. No follow-on work or publication is implied.

2026-12-28. At 26f80e8 the four sub-goals passed fresh independent reviews. The shared validation repairs preserve earlier routes and catalog bytes. The public CI run `52221560034` completed `make verify` with 83 tests, 256 local links, 31 records and 14 typed links. The recorded run uploaded no artifacts. The CLI walkthrough and independent Draft 2020-12 consumer checked a clean archive of the same tree. The editable restore re-exported byte for byte. The example still has 765 planned and 15 draft combinations and no reviewed or published material. Only disposable tests use simulated publication metadata.

2026-12-28. Two concurrent local reviews reached the Chromium navigation timeout on direct entry. The unchanged test passed with absent and malformed history when run separately. A full local review and hosted CI passed on the same revision. Use a single browser suite for the final local check. A follow-up request for the Embrapa source succeeded, and the PDF matched the earlier copy byte for byte. Confirmed the reference on PDF page 117. These are technical checks only.

## Audit

### Audit 1, 2026-12-28, commit d9068ff312063fd0b01be09f1cfd72c2164c68c0: APPROVE

**AUDIT G1 @ d9068ff — APPROVE**

All nine criteria passed at `d9068ff312063fd0b01be09f1cfd72c2164c68c0`. The M1 integration gate passes with **18 of 18 provisional WP** from the four sub-goals. G1 adds no points.

Verified the exact clean checkout on `origin/m1/foundation` after fetching. `make verify` passed all 83 tests in 1,435.879 seconds, with six goal records, 256 local links, 31 catalog records and 14 relationships. [GitHub Actions run 52229920080](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52229920080) passed all 83 tests on the same revision and uploaded no artifacts. The checkout remained clean.

| Criterion | Verdict and evidence |
|---|---|
| 1. G1a | PASS. Approved at `26f80e8`, 5 WP. |
| 2. G1b | PASS. Approved at `26f80e8`, 4 WP. |
| 3. G1c | PASS. Approved at `26f80e8`, 5 WP. The earlier editorial rejection has regression coverage. |
| 4. G1d | PASS. Approved at `26f80e8`, 4 WP. Only roadmap and goal records changed afterward. |
| 5. Integrated example | PASS. All six restored JSON values matched. The 50,924-byte export was byte-identical after restore. The text and table activities shared a skill and linked project across four language requests. |
| 6. Unconditional access | PASS. Removing advice preserved 882 guest reads and 504 term detours and returns. Independent snapshots, deletion and corrupt history left access and export intact. Offline Chromium verified accessible names and exact keyboard returns. |
| 7. Multilingual navigation | PASS. Each edition contained 98 unique destinations. All 576 local links and 684 language switches resolved. Keyboard switching, RTL, mixed scripts, visible fallback and locale formatting passed. |
| 8. Brazilian Portuguese | PASS. The Portuguese-only original remained readable, discoverable and exportable. `PT-br`, combining accents and `germinacao` found `germinação`. A synthetic English counterpart retained `compare/folha`. The same measurement displayed as `2,5 cm` and `2.5 cm`. |
| 9. Evolving inventory | PASS. Verified 47 subdomains, 63 clusters, 765 planned combinations and 15 drafts, including nine English and six Brazilian Portuguese. None were reviewed or published. Coverage remained independent of history. |

**Criteria history and test strength.** G0 is an ancestor. The original combined scenario remains intact, and recorded decisions cover the added criteria. In disposable copies, seven deliberate defects triggered failures covering approval, roadmap status, exact return anchors, opt-in history, accentless discovery, rights and export completeness.

**Draft and package.** The review draft accurately describes outstanding qualification. Four HTML editions and the catalog contained no private material identified in inspection. Source spot checks supported the scoped examples for [plant roots](https://extension.oregonstate.edu/catalog/em-9904-vegetative-plant-parts), [polynomial roots](https://www.math.utah.edu/~bertram/courses/4030/Roots.pdf), [elapsed time](https://www.nist.gov/how-do-you-measure-it/how-do-you-measure-second) and [seedling stages](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1050963/1/Producao-de-Mudas-de-Hortalicas.pdf#page=117).

**Remaining limits.** Offline Chromium used CLI-generated bytes delivered in memory. Without scripts, native Back may leave focus on the document body. Explicit Return links restored both exact terms. Real devices, direct file handling, screen readers, competent Brazilian Portuguese review, subject expertise and rights clearance remain unqualified. No release or deployment was authorized or performed. No G1 blocker remains.

## Summary

M1 passed at `d9068ff` with the v1 contracts approved at `26f80e8`.
Use `docs/integration.md` for M2, M3, M4, M6 and M7 ownership and interfaces.
M5 can draft a private studio design and migration proposals in `studio/design.md`
and test fictional snapshots in `studio/tests/test_snapshot.py` against
`schemas/learner.schema.json` and `knowledge.learner`. Connect to M2 and M4
when their interfaces exist. One integrator owns shared schema changes and acceptance.
Keep guest reading independent of local data. See `docs/verification.md` for
human review, assistive technology, direct file and device checks still needed.
The examples are drafts. No release, license or deployment was approved.
