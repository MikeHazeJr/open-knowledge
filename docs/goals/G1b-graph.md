# G1b — Taxonomy and links

Status: active
Depends on: G0
Started: 2026-12-28

## Objective

Let a question lead across subjects through meaningful, inspectable relationships.

## Acceptance criteria

- [x] M1.2 Define ten initial domain families and interdisciplinary lenses, with causal, hard prerequisite, soft foundation, application, association and evidence links. Validate dangling links, duplicate IDs and hard prerequisite cycles. Both kinds of prerequisite are advisory only. (4) **Evidence** — CatalogTests exercised the taxonomy, typed edge rules, reference checks and advisory semantics.
- [x] Seed ten extensible domain families and crosscutting lenses. Allow multiple memberships and new families without a schema rewrite. **Evidence** — test_example_coverage_and_open_taxonomy verified the ten IDs, several memberships and new domain and lens entries.
- [x] Check directed edge semantics and claims. Detect unknown references, duplicate identities and hard cycles. Allow valid soft cycles and preserve open navigation. **Evidence** — test_hard_cycles_fail_soft_and_mixed_cycles_pass and test_longer_hard_cycle_and_self_link distinguish hard cycles from valid detours. GuestTests compares every route with and without advice.
- [x] Localize domain, lens and relationship labels and link reasons. Resolve homonyms by ID and domain across languages without duplicating graph identities. **Evidence** — LanguageTests compares the complete domain, lens and relation vocabularies and checks actual localized and fallback explanations.
- [x] Present Brazilian Portuguese domain and relation names and both meanings of “raiz” with localized context. **Evidence** — Both “raiz” results have their own Portuguese domain, target and definition. The CLI and the optional browser search each return both senses.
- [x] Track stable subdomain and cluster IDs across the ten families in an evolving curriculum inventory. Include the requested subject areas, multiple depths and representations, English and Brazilian Portuguese, plus typed, localized one-hop connections for later network exploration. **Evidence** — InventoryTests checks subdomain and cluster membership, all ten families, each planned language and depth. NetworkTests compares paged localized neighbors to every actual edge.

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

## Evidence log

2026-12-28. Ran the graph, guest, inventory and neighborhood tests. Disabling cycle detection, duplicate checking, reference resolution or incoming direction in separate disposable copies failed the corresponding assertion. Treating empty slots as published failed the inventory check. Each proposed cluster maps to a stable inventory key.

2026-12-28. Checked the inventory and bilingual topic links with InventoryTests. The example report currently has only planned and draft material. The map and its structured plan share proposal keys. RevisionTests rejects dropping a domain or lens key even after retargeting every membership.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. The real example has 31 records and 14 typed links. The derived report for 63 clusters under 47 overlapping subdomains counts 765 planned combinations and 15 draft combinations. These are 9 English and 6 Brazilian Portuguese drafts. No reviewed or published material.

## Audit

## Summary
