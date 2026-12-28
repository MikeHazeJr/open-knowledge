# G1b — Taxonomy and links

Status: done
Completed: 2026-12-28
Depends on: G0
Started: 2026-12-28

## Objective

Let a question lead across subjects through meaningful, inspectable relationships.

## Acceptance criteria

- [x] M1.2 Define ten initial domain families and interdisciplinary lenses, with causal, hard prerequisite, soft foundation, application, association and evidence links. Validate dangling links, duplicate IDs and hard prerequisite cycles. Both kinds of prerequisite are advisory only. (4) **Evidence** — CatalogTests exercised the taxonomy, typed edge rules, reference checks and advisory semantics.
- [x] Seed ten extensible domain families and crosscutting lenses. Allow multiple memberships and new families without a schema rewrite. **Evidence** — test_example_coverage_and_open_taxonomy verified the ten IDs, several memberships and new domain and lens entries.
- [x] Check directed edge semantics and claims. Detect unknown references, duplicate identities and hard cycles. Allow valid soft cycles and preserve open navigation. **Evidence** — test_hard_cycles_fail_soft_and_mixed_cycles_pass and test_longer_hard_cycle_and_self_link distinguish hard cycles from valid detours. GuestTests compares every route with and without advice. The same test compares the returned level after every term detour.
- [x] Localize domain, lens and relationship labels and link reasons. Resolve homonyms by ID and domain across languages without duplicating graph identities. **Evidence** — LanguageTests compares the complete domain, lens and relation vocabularies and checks actual localized and fallback explanations.
- [x] Present Brazilian Portuguese domain and relation names and both meanings of “raiz” with localized context. **Evidence** — Both “raiz” results have their own Portuguese domain, target and definition. The CLI and the optional browser search each return both senses.
- [x] Track stable subdomain and cluster IDs across the ten families in an evolving curriculum inventory. Include the requested subject areas, multiple depths and representations, English and Brazilian Portuguese, plus typed, localized one-hop connections for later network exploration. **Evidence** — InventoryTests checks subdomain and cluster membership, all ten families, each planned language and depth. NetworkTests compares paged localized neighbors to every actual edge. A label and ordering regression compares IDs and all recorded evidence.

## Verification

Run `make verify`. Inspect taxonomy and direction rules. Mutate IDs, types, domain and lens references, edge endpoints, supporting evidence and cycles. Compare guest access with and without recommendations.

Check localized relation labels and reasons, graph fallback, and separate targets for the same visible word in different subjects.

Also run the language, inventory, network and browser checks through the same verify command. Review language provenance and the distinction between planned and available material.

## Plan

Name the initial domains and lenses, define the direction and meaning of each link and validate references before traversal.

## Decisions

- 2026-12-28, project decision. Retain ten extensible families. Add causal links and require explicit advice markers. Reject cycles only in the hard prerequisite subgraph. Keep guest access the same with or without advice.
- 2026-12-28, project decision. Localize labels and reasons independently, and include both meanings of raiz with their own subject context. Make directed and symmetric relationships traversable without inferring unsupported causation.
- 2026-12-28, project decision. Connect the curriculum proposals to stable subdomain and cluster keys. Multiple desired depths, forms and language editions track opportunities, without promising coverage. The reader exposes one bounded neighborhood for M2.
- 2026-12-28, integration. Rebuild from the original main for the public repository. Retain the M1 criteria and estimates. Keep personal details and internal process material outside the public tree. No release.

- 2026-12-28, audit follow-up. Clarify the manual cycle exercise by retaining the first hard edge and adding a reverse edge. Repeat independent review after the shared validation changes.

## Evidence log

2026-12-28. Ran the graph, guest, inventory and neighborhood tests. Disabling cycle detection, duplicate checking, reference resolution or incoming direction in separate disposable copies failed the corresponding assertion. Treating empty slots as published failed the inventory check. Each proposed cluster maps to a stable inventory key.

2026-12-28. Checked the inventory and bilingual topic links with InventoryTests. The example report currently has only planned and draft material. The map and its structured plan share proposal keys. RevisionTests rejects dropping a domain or lens key even after retargeting every membership.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. The real example has 31 records and 14 typed links. The derived report for 63 clusters under 47 overlapping subdomains counts 765 planned combinations and 15 draft combinations. These are 9 English and 6 Brazilian Portuguese drafts. No reviewed or published material.

2026-12-28. At f0388a8 the independent review accepted the graph. After the shared validator changes, ran GuestTests and InventoryTests in a disposable copy. The nine-language comparison now checks each embedded definition against its destination and returns to the original level without advice. Reordering the plan and changing Brazilian labels kept subject, cluster and evidence keys intact. In a disposable example, adding the reverse hard edge to the existing recommendation made `python3 -m knowledge check` report the two-concept cycle. Changing the added edge to a soft foundation passed.

2026-12-28. In a disposable copy deriving a cluster ID from the Portuguese label failed the new reordering and label regression in InventoryTests.

## Audit

### Audit 1, 2026-12-28, commit f0388a8af3d2052ef96070d8a4830d40fa9577c0: APPROVE

**AUDIT G1b @ f0388a8 — APPROVE (4 WP)**

Clean checkout before and after verification. Fetched `origin` and confirmed `origin/m1/foundation` contains `f0388a8af3d2052ef96070d8a4830d40fa9577c0`. G0 is baseline. `make verify` passed all 76 tests, six goal records and 256 local links.

1. **PASS — Taxonomy and typed links.** The example contains ten domain families, ten lenses and all six relationship types. The first seven lenses align with the [National Academies framework](https://www.nationalacademies.org/read/13165/chapter/8).
2. **PASS — Extensibility.** `CatalogTests` adds a domain and lens to a record with multiple memberships. `RevisionTests` rejects losing stable taxonomy keys.
3. **PASS — Integrity and ungated access.** Eleven malformed examples were rejected independently. Disabling cycle detection caused the expected `Invalid not raised` test failure. Removing both advisory link types preserved guest content across 98 routes and nine language requests, totaling 882 comparisons. The causal example matches its [Missouri Extension source](https://extension.missouri.edu/news/germination-101).
4. **PASS — Localization and identity.** Independently checked 252 endpoint views for direction, target, localized label and reason. Fallback, homonyms, aliases and rename-safe links passed.
5. **PASS — Brazilian Portuguese.** CLI and offline browser searches returned distinct plant and polynomial roots. The meanings match the cited [Oregon State](https://extension.oregonstate.edu/catalog/em-9904-vegetative-plant-parts) and [Utah](https://www.math.utah.edu/~bertram/courses/4030/Roots.pdf) references.
6. **PASS — Inventory and network.** Verified 47 subdomains, 63 clusters, 126 proposal links and paged neighborhoods. Inventory reports 765 planned slots, nine English drafts, six Brazilian Portuguese drafts and zero reviewed or published slots.

Criteria history is clean. The draft and verification guide preserve human review requirements. No release or private data appeared in the generated package. One minor clarification for the manual cycle exercise is to **add a reverse hard edge while keeping the original**. Swapping the only hard edge alone does not form a cycle.

Human language quality, screen-reader usability and editorial judgment remain unverified. No G1b blocker remains.

### Audit 2, 2026-12-28, commit 26f80e8b81b9d461c7981a658e2ba4039cffa6c8: APPROVE

**AUDIT G1b @ 26f80e8 — APPROVE (4 WP)**

Verified clean `HEAD` and remote `origin/m1/foundation` at `26f80e8b81b9d461c7981a658e2ba4039cffa6c8`. G0 is baseline. The checkout remained clean.

The [GitHub Actions job](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52221560034/job/161488446360) passed all 83 tests, six goal records and 256 local links on this revision. Local `make verify` passed 82 tests with one 60-second Chromium navigation timeout at `tests/test_browser.py:73` during concurrent runs. The unchanged test passed separately with both absent and malformed history.

1. **PASS — Taxonomy and links.** Ten domain families, ten lenses and all six link types are present. The first seven lenses reflect the [National Academies framework](https://www.nationalacademies.org/read/13165/chapter/8).
2. **PASS — Extensibility.** Multiple memberships and new domains and lenses validate without schema changes. Revision comparison rejects removal of stable taxonomy keys.
3. **PASS — Integrity and open navigation.** Eleven malformed examples were rejected. A reverse hard link produced the expected cycle error. A soft reverse link passed. Disabling cycle detection in a disposable copy failed `tests/test_graph.py:140` with `Invalid not raised`. Removing advice preserved 882 guest reads and 504 definition detours and returns. The causal example matches [Missouri Extension](https://extension.missouri.edu/news/germination-101).
4. **PASS — Localized identity.** Independently verified 252 endpoint views for target, direction, localized label, reason and fallback. Alias and term-destination checks passed.
5. **PASS — Brazilian Portuguese.** The CLI and offline browser returned distinct plant and polynomial roots for `raiz`. The definitions match [Oregon State](https://extension.oregonstate.edu/catalog/em-9904-vegetative-plant-parts) and [University of Utah](https://www.math.utah.edu/~bertram/courses/4030/Roots.pdf).
6. **PASS — Inventory and network.** Verified 47 subdomains, 63 clusters, 126 proposal links, stable IDs after label and ordering edits, and paged neighborhoods. The inventory reports 765 planned combinations, nine English drafts, six Brazilian Portuguese drafts and zero reviewed or published combinations.

Criteria history is clean. The review draft records remaining human checks. The restored package contained only the six catalog files. Human language quality, screen-reader usability and editorial assessment of relationship quality remain unverified. No G1b blocker remains.

## Summary

The validator checks typed links and causal evidence. It rejects hard prerequisite
cycles. All prerequisites are advisory. The taxonomy is extensible. M2 can consume the
bounded neighborhood from `knowledge.reader` for a visual network and a linear
view. The plan in `content/inventory.json` connects to `docs/curriculum.md`.
The manual cycle check is in `docs/verification.md`. M3 and M7 own content fit
and future subject review. The inventory records editorial coverage only.
