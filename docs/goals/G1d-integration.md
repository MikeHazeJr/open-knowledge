# G1d — Reproducibility and ownership

Status: done
Completed: 2026-12-28
Depends on: G0
Started: 2026-12-28

## Objective

Give future owners one documented contract they can exercise locally.

## Acceptance criteria

- [x] M1.4 Establish test fixtures, repository layout, schema validation, reproducible exports, documentation, and ownership boundaries enabling parallel tracks. (4) **Evidence** — See README.md, docs/integration.md, Makefile, content/example and tests/test_bundle.py.
- [x] Validate editable fixtures, export deterministically, restore without data loss, and reject malformed input through the documented entry point. Leave the checkout clean. **Evidence** — BundleTests compares exports byte-for-byte, verifies the six restored values in full and rejects bad inputs and overwrites. OfflineBrowserTests runs actual CLI output.
- [x] Document commands, versioning, offline behavior and testable integration boundaries, including M2, M3, M4, M6 and M7. Identify open decisions and ownership. **Evidence** — The contract and integration guide identify exact APIs, extension rules, owner paths, next checks and open decisions for each proposed lane.
- [x] Build portable multilingual static files and a lossless multilingual export locally. Exercise language switching by keyboard, bidirectional markup and transparent fallback without any hosted runtime, account, private data or network. **Evidence** — BundleTests checks all language fragments and relative switches plus the complete machine-readable catalog. OfflineBrowserTests traverses those links from an in-memory nested mirror without scripts or a network.
- [x] Include a pt-BR inspection edition with Brazilian controls, stable switch links and an example of Brazilian number and date formatting. **Evidence** — The keyboard test checks Portuguese controls, dates and table headers. The optional browser adapter exercises Brazilian number and date conventions in a separate offline JavaScript context.
- [x] Validate a separate, portable inventory and report planned, draft, reviewed and published coverage. Exercise accentless germinacao lookup, both decimal conventions for a fictional measurement and keyboard return after two nested term visits. **Evidence** — InventoryTests covers all four states through real and synthetic metadata. The adapter finds germinação and formats 2.5 cm in both locales. Two browser Back actions restore the expected URL and visible focus in linked editions with the local enhancement. Explicit returns restore both terms with scripts off.

## Verification

Run `make verify`. Check entry-point exit codes, byte-for-byte exports from independent processes, import to a fresh directory, structural comparison and the offline proof. Compare git status before and after. Read the handoff against the commands and actual files.

Compare the language editions of the local proof through the CLI. Test keyboard switching and language, direction and fallback annotations with script execution and networking off.

Also run the language, inventory, network and browser checks through the same verify command. Review language provenance and the distinction between planned and available material.

## Plan

Check local documentation and goal records. Test packaging, navigation and invalid cases, then document consumer contracts and integration order.

## Decisions

- 2026-12-28, project decision. Use editable UTF-8 JSON and Draft 2020-12 schemas. Keep the translation ledger separate in the six-file input and include it in the single-file interchange.
- 2026-12-28, project decision. Build static inspection editions with relative links. The browser test uses the exact CLI files in memory, with scripts and network disabled. The optional locale adapter has its own offline script-enabled test.
- 2026-12-28, project decision. Add a portable coverage report, Brazilian formatting and search examples, and keyboard checks after two browser Back actions. A build-local numeric query triggers a document navigation. Permanent links remain fragments.
- 2026-12-28, project decision. Provide bounded public-repository verification using standard runners only. Keep CI independent of any private source. Treat automatic releases, deployments, credentials and hosted services as out of scope.
- 2026-12-28, browser verification. Native history traversal sometimes left focus on the body in two Chromium versions. Keep explicit returns and a highlighted target without scripts. Include one optional focus-only script in linked editions. Test both paths without a network.
- 2026-12-28, integration. Rebuild from the original main for the public repository. Retain the M1 criteria and estimates. Keep personal details and internal process material outside the public tree. No release.

- 2026-12-28, audit follow-up. Repeat the interchange and offline checks after the shared editorial changes. Keep the review draft and its human qualification scenarios local.

- 2026-12-28, handoff. Name the resolved activity fields explicitly. The two prompts come from lesson bodies. Hints belong to the linked project.

## Evidence log

2026-12-28. Ran the CLI, browser and bundle tests. In disposable copies omitting the last exported record or removing a language switch broke the corresponding round-trip or edition check. Tested a fresh restore and byte comparison. The initial snapshot comparison exposed order-dependent label traversal. Sorting relation keys fixed that false difference and the CLI regression passed.

2026-12-28. Ran `python3 -m unittest tests.test_browser` on Chromium 156 and the history, return and edition regressions on Chrome 151. Tested the documented commands, exports, Python API examples and locale adapter in a clean source archive. The two exports matched byte for byte. Ajv in strict Draft 2020-12 mode independently compiled and checked all three schemas. In disposable copies the project checker rejected a missing file, a broken anchor, inconsistent status, a bad goal ID and unearned roadmap progress.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. Ran the full suite in a clean Python 3.12 environment with the hash-pinned wheels and Playwright Chromium headless shell. Replayed the documented commands from an archive and compared both exports. Scratch checks caught both a dropped record and omitted language links.

2026-12-28. The public CI run `52213078776` at e8b2a25 passed the pinned tool installation, project checks and test suite without private inputs or saved artifacts. The integration guide names proposed first files for each lane. Checked both proposed activity routes against their exported skill ID.

2026-12-28. At f0388a8 the independent reviewer compared the restored editable values with the original six files, including language and review metadata. The public CI run `52213307468` verified that revision. In an isolated copy the stricter editorial validation preserved the original portable example byte for byte. The CLI rejected invalid decisions on check, guest read, coverage and export.

2026-12-28. Read both activity routes from a freshly exported example with the guest API in explicit preview mode. The body, representation type, shared skill, table caption, headings, row lengths, project references and hints matched the handoff under each of the four language requests. This checks reference resolution, including fallback. Human language review remains open.

## Audit

### Audit 1, 2026-12-28, commit f0388a8af3d2052ef96070d8a4830d40fa9577c0: APPROVE

**AUDIT G1d @ f0388a8 — APPROVE**

All six criteria passed at `f0388a8af3d2052ef96070d8a4830d40fa9577c0`. Credit **4 WP for M1.4**. This verdict covers G1d only.

1. **Fixtures, validation and ownership — PASS.** `make verify` exited 0 with 76 tests, 256 local links, 6 goal records, 31 example records and 14 links. The [matching CI run](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52213307468) passed and uploaded no artifacts.
2. **Reproducible interchange — PASS.** All six restored JSON values matched. Independent exports were byte-identical across changed hash seeds, time zones and corrupt adjacent history. The 50,924-byte export had SHA-256 `1fb5942bc8bb581a35cc319afa7d57d91acc27d7c8547406bac420006485a748`. Removing the Embrapa source made `check`, `export`, `editions` and `unpack` reject the broken catalog without writing output.
3. **Integration handoff — PASS.** The documented M2, M3, M4, M6 and M7 boundaries identify owner paths, checks and unresolved decisions. Both M4 examples resolve to `skill:bound-an-event`. Their prompts are in `levels[].body`, with optional hints on `project:leaf-story`.
4. **Offline multilingual access — PASS.** Four HTML editions and the complete JSON catalog were generated locally. Offline Chromium exercised keyboard switching, fallback announcements, bidirectional markup and corrupt or absent history. The fixture has 98 routes including aliases, with 684 language-switch links across the four editions.
5. **Brazilian Portuguese — PASS.** Brazilian controls, headings, dates, measurement formatting and same-passage switching passed. `PT-br` lookup of `germinacao` found `germinação`.
6. **Coverage and return navigation — PASS.** The separate inventory has 47 subdomains and 63 clusters. Of 780 slots, 765 are planned and 15 draft, with 9 English and 6 Brazilian Portuguese examples. None are reviewed or published. Synthetic tests exercised both higher states. Nested Back focus passed with the optional enhancement and two explicit returns passed without scripts.

**History and checkout.** G0 is an ancestor. No criteria were weakened or removed. The exact fetched revision remained clean before and after verification. A disposable copy correctly rejected a broken documentation link and premature M1.4 credit.

**Remaining limits.** The review draft accurately describes the outstanding human checks. Screen-reader usability, native Brazilian Portuguese review and physical-device file handling remain unverified. Without scripts, native Back may leave focus on the document body. Explicit Return links restore focus. No private material appeared in the generated package. No release or deployment was performed.

### Audit 2, 2026-12-28, commit 26f80e8b81b9d461c7981a658e2ba4039cffa6c8: APPROVE

**AUDIT G1d @ 26f80e8 — APPROVE**

All six criteria passed at `26f80e8b81b9d461c7981a658e2ba4039cffa6c8`. **4 WP earned for M1.4.** This verdict covers G1d only.

1. **Fixtures, validation and ownership — PASS.** `make verify` passed all 83 tests, 256 local links, 6 goal records, 31 example records and 14 links. [GitHub Actions run 52221560034](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52221560034) independently passed all 83 tests and uploaded no artifacts.
2. **Reproducible interchange — PASS.** All six restored JSON values matched. Exports remained byte-identical across hash seeds, time zones and corrupt adjacent history. The 50,924-byte export had SHA-256 `1fb5942bc8bb581a35cc319afa7d57d91acc27d7c8547406bac420006485a748`. Missing sources and stale package approvals failed cleanly without output.
3. **Integration handoff — PASS.** `docs/integration.md` identifies proposed files, interfaces, checks and open decisions for M2, M3, M4, M6 and M7. Both M4 activities resolved to `skill:bound-an-event` under four language requests, including fallback. Prompts, table fields and project hints matched the documented API.
4. **Offline multilingual access — PASS.** Four HTML editions and the complete catalog retained 98 routes, 57 canonical destinations and 684 language switches. Offline Chromium verified keyboard switching, Arabic direction, mixed-script isolation, visible fallback and guest access with absent or corrupt history.
5. **Brazilian Portuguese — PASS.** Brazilian controls, headings, dates and same-passage switching passed. `PT-br` lookup of `germinacao` returned `germinação`. The fictional measurement formatted as `2,5 cm` and `2.5 cm`. The Portuguese original remained readable before adding an English counterpart. Its source locator matches [Embrapa’s description of seedling stages](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1050963/1/Producao-de-Mudas-de-Hortalicas.pdf#page=117).
6. **Coverage and return navigation — PASS.** The inventory contains 47 subdomains and 63 clusters. Of 780 slots, 765 are planned and 15 draft, including 9 English and 6 Brazilian Portuguese examples. None are reviewed or published. Synthetic tests verified both higher states. Two nested Back actions restored visible focus with the optional enhancement. Explicit Return links restored both terms with scripts disabled.

**History and checkout.** G0 is an ancestor. No acceptance criterion changed or disappeared. The fetched revision remained clean before and after verification. Disposable copies caught a dropped record, missing language switches, a broken handoff link and premature M1.4 credit.

**Release draft and remaining limits.** The local review draft accurately describes the outstanding checks. No private material appeared in the generated package. Real-device file handling, screen-reader usability and competent Brazilian Portuguese review remain unverified. With scripts disabled, native Back may focus the document body. The explicit Return links work. No release or deployment occurred.

## Summary

Use the CLI in `README.md`, the schema and export notes in `docs/contract.md`
and the proposed ownership boundaries in `docs/integration.md`. `make verify`
runs locally and in bounded public CI. Linked editions include optional Back
focus restoration. Use explicit Return links for keyboard focus without scripts.
M2 and M6 own real-device, assistive technology and offline qualification
listed in `docs/verification.md`. No release or deployment.
