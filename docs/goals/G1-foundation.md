# G1 — M1 integration

Status: active
Depends on: G0
Started: 2026-12-28

## Objective

Establish one portable, editor-checkable knowledge contract and a separate private
state contract for the free public platform described in [the brief](../BRIEF.md).

## Acceptance criteria

- [ ] **G1a is done** (5 WP for M1.1)
- [ ] **G1b is done** (4 WP for M1.2)
- [ ] **G1c is done** (5 WP for M1.3)
- [ ] **G1d is done** (4 WP for M1.4)
- [ ] A small sample concept cluster with sources, two domains, multiple formats and a project validates, exports and round-trips without data loss. No unresolved schema conflicts or hidden dependencies.
- [ ] Exercise all records and depths from cold links without an account or progress. Prove that a vocabulary link supplies an inline meaning, leads to a deeper explanation and returns to the same passage. Test keyboard access and accessible names. Clearing private history leaves all access intact.
- [ ] Follow a stable link across language changes, including an RTL view and a visible fallback, using the exported example. Demonstrate locale-aware lookup and formatting. Keep every depth open on the standalone local path.
- [ ] Demonstrate the pt-BR contract with a Brazilian Portuguese original, accent-aware discovery, localized text, a learning activity and keyboard language switching. No launch readiness claim.
- [ ] Exercise the evolving inventory against actual catalog records. Keep coverage, review and language independent of learner history. Demonstrate an English-default preview, Brazilian originals and retraceable guest navigation.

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

## Audit

## Summary
