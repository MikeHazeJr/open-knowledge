# G1c — Editorial integrity

Status: done
Completed: 2026-12-28
Depends on: G0
Started: 2026-12-28

## Objective

Make example claims traceable, distinguish evidence from illustration and require accountable editorial decisions.

## Acceptance criteria

- [x] M1.3 Establish source/claim provenance, review tiers, correction policy, original-content licensing rules, rights ledger, high-stakes review requirements and contribution safeguards. Keep public release and license selections explicit. (5) **Evidence** — See docs/editorial.md, the example ledger, claim records, evidence links and tests/test_editorial.py.
- [x] Show scoped claims, citations with locators and checked dates, authorship, review state, revisions and rights on an original, explicitly unreviewed example. Identify invented observations. **Evidence** — The example's 7 claims cite 8 sources with locators. EditorialTests checks fictional labels, missing evidence, impossible dates and draft-only status.
- [x] Document review, correction, withdrawal, contribution, privacy and high-stakes safeguards. Reject incomplete or stale review, unsuitable rights and insufficient specialist review for a published package. No license decision or publication in M1. **Evidence** — EditorialTests rejects unapproved and stale records, self-approval, missing qualifications, medical and safety tier failures and incomplete rights. Human decisions remain mandatory. EditorialTests checks evidence and package dates. RevisionTests follows changes to citation permissions through sources to dependent approvals.
- [x] Track translator, method, source language and revision, rights and review per translation. Reject stale or insufficiently reviewed translations in a published bundle, including machine output. Keep a source readable when a translation is absent. **Evidence** — TranslationChecks exercises all three methods, missing or stale revisions, independent approval, rights, withdrawals and fallback to the approved original. The Brazilian cotyledon translation rejects the same reviewer name in a canonically equivalent encoding.
- [x] Identify the Brazilian Portuguese drafts as unreviewed and require a language qualification for an approved translation. Reserve native usage review for competent speakers before launch. **Evidence** — The example translations remain machine drafts. Tests reject publication without an independent language qualification. The editorial guide specifies competent Brazilian Portuguese review. Both guest and coverage validation reject a zero-width qualification.
- [x] Keep proposed coverage separate from actual material. Check the language, exact record revision, evidence, review and rights behind advanced coverage states. No grades, prerequisite gates or implied readiness. **Evidence** — InventoryTests rejects fabricated credit, stale material, fallback credit and risk downgrades. Source, claim, translation, review and rights changes alter the derived status. InventoryTests rejects an approval of the interval claim before the cited evidence check, including in the guest constructor.

## Verification

Run `make verify`. Read the editorial guide, spot-check the cited university and NIST sources, and test pending, contradictory, stale and high-stakes cases on synthetic data. Human review and license selections remain external decisions.

Check translation ownership and revision independently of source approvals, language qualification, stale and missing translations, and publication versus preview.

Also run the language, inventory, network and browser checks through the same verify command. Review language provenance and the distinction between planned and available material.

Compare two valid snapshots in RevisionTests. Refuse unversioned edits, moved aliases, reassigned term anchors, changed evidence without claim revision and unchanged review on affected records.

## Plan

Read primary guidance, author a small source-backed example and validate editorial readiness separately from reading.

## Decisions

- 2026-12-28, project decision. Use original AI-assisted examples, fictional observations, direct source locators and pending rights. Separate source pointers from rights to copy. Require specialist review for safety and clinical material.
- 2026-12-28, project decision. Require independent versioned decisions for translations and Brazilian language competence before launch. Use only synthetic approvals in disposable tests. Include the Embrapa vegetable seedling reference and Portuguese original.
- 2026-12-28, project decision. Compare successive catalogs for unversioned wording, link, claim support and rights edits. Carry the same causal claim on both endpoints. Recheck affected dependencies and leave evidence sufficiency to qualified reviewers.
- 2026-12-28, project decision. Keep planned coverage separate from knowledge. Tie each draft to a language, level, representation and exact source revision, with independent translation revision where applicable.
- 2026-12-28, integration. Recheck the package decision after an individual revision, including translation-only changes. Require a migration for retired domain or lens keys.
- 2026-12-28, integration. Rebuild from the original main for the public repository. Retain the M1 criteria and estimates. Keep personal details and internal process material outside the public tree. No release.

- 2026-12-28, audit follow-up. Compare reviewer names using normalized copies and require visible text. Verify actual reviewer independence outside the catalog.
- 2026-12-28, audit follow-up. Check dates in relation to cited material and selected reviews even for an approved draft. Keep same-day reviews possible. Trace changed citation permissions and affected translations before signing off.

## Evidence log

2026-12-28. Ran the editorial, translation and inventory checks. Removing revision matching, a clinician check, language qualification, stale translation rejection or a rights check separately in disposable copies failed the associated tests. Checked the primary source locators in the editorial guide, including the two Penn State sections, the Utah polynomial definition on printed page 62 and Embrapa on printed page 116. None constitutes independent content or legal approval.

2026-12-28. Ran `python3 -m unittest tests.test_revisions` including a translation-only edit with a new translation approval and an unchanged package approval. The unchanged package decision was refused. The tests also check the effect of a source change on a claim, a project and a path.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. Targeted checks in isolated copies caught reassigned aliases, removed taxonomy keys, an unversioned translation, an unchanged final package approval and a missing effect-side causal claim check. No synthetic permission or review decision applies to the fixture.

2026-12-28. At f0388a8 the independent review found invalid publication decisions despite a passing suite. In a disposable copy the added editorial and revision tests failed on the old name, invisible text, chronology and permission checks. The coverage and guest regression separately reproduced all eight failures across both consumers. With the repairs these tests passed. The reviewer-name case uses the Brazilian cotyledon translation as well as an original source and the package. The rights case checks every referencing source, a claim, a learning record, a translated lesson and a project. In the CLI, `check` rejected the early package decision. With an early claim approval, `read`, `coverage` and `export` each exited with an error and no content. Approved draft packages also reject approvals that predate the included reviews.

2026-12-28. In two separate copies, ignoring locator rights failed the affected-source regression in RevisionTests. Skipping evidence dates failed the coverage and guest assertions in InventoryTests. Test decisions and permissions remain fictional.

## Audit

### Audit 1, 2026-12-28, commit f0388a8af3d2052ef96070d8a4830d40fa9577c0: REJECT

**AUDIT G1c @ f0388a8 — REJECT. Hold the 5 WP pending re-audit.**

`make verify` passed all 76 tests in 1,613.674 seconds, including nine offline browser tests. The checkout remained clean at the requested revision on `origin/m1/foundation`. Additional synthetic cases exposed four gaps.

| Criterion | Verdict | Evidence |
|---|---|---|
| 1. Editorial policy and safeguards | PASS | `docs/editorial.md` defines review tiers, correction, withdrawal, privacy, contributions, licensing and separate distribution decisions. |
| 2. Traceable example | PASS | Seven scoped claims cite eight sources with locators and checked dates. The examples identify fictional observations and pending rights. Spot checks confirmed the cited passages in [NIST](https://www.nist.gov/how-do-you-measure-it/how-do-you-measure-second), [Wisconsin](https://fastplants.org/2026/01/15/when-to-plant-fast-plants/), [Utah](https://www.math.utah.edu/~bertram/courses/4030/Roots.pdf) and [Embrapa](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1050963/1/Producao-de-Mudas-de-Hortalicas.pdf#page=117). |
| 3. Reject incomplete and stale review | FAIL | Canonically identical reviewer names, impossible approval chronology and unchanged source approvals after citation-rights edits were accepted. |
| 4. Independent translation approval | FAIL | `bundle.export()` accepted self-approval on the `concept:cotyledon` Brazilian translation when the same name used different Unicode encodings. The existing stale-revision, method and absent-translation tests passed. |
| 5. Brazilian Portuguese review | FAIL | All eight Brazilian translations are correctly labeled machine drafts. A synthetic approval containing only U+200B in `languageQualification` still passed publication validation. |
| 6. Evidence-based coverage | FAIL | The real example correctly yielded 765 planned, 15 draft and zero reviewed or published slots. A synthetic approval for `claim:interval` dated 2020-01-01, before its sole source was issued in 2025, still counted eight dependent slots as published. |

**Required fixes**

- In `knowledge/editorial.py:34–42,89–93`, compare normalized Unicode author and reviewer names. Reject invisible-only reviewer, basis and qualification fields. Preserve meaningful multilingual text.
- In `knowledge/editorial.py:69–76`, check claim decisions against their cited evidence dates and final package decisions against included approvals. The CLI accepted a package decision dated 2019 with all member approvals dated 2026.
- In `knowledge/revisions.py:127–137`, include `locatorRights` dependencies. Changing the citation ledger’s `basis` and renewing package and catalog-translation revisions and approvals produced `reviewImpact: []` despite all eight sources referencing that entry.
- Add regression tests for these cases, including coverage and guest publication, then rerun verification and independent audit.

**History and package** — G0 is baseline. The only subsequent goal-file change added evidence. No criteria were weakened. In a disposable copy, removing the clinical and language checks failed both corresponding tests. The local inspection build contained four HTML editions and `catalog.json` in example mode, with no private material found. The review draft identifies outstanding subject, language, safety, rights and assistive-technology checks. Its review-rejection claims need qualification until these gaps are fixed. No repository changes or publication occurred.

### Audit 2, 2026-12-28, commit 26f80e8b81b9d461c7981a658e2ba4039cffa6c8: APPROVE

**AUDIT G1c @ 26f80e8 — APPROVE (5 WP)**

The clean checkout matched `26f80e8b81b9d461c7981a658e2ba4039cffa6c8` on `origin/m1/foundation`. G0 is a confirmed ancestor. No acceptance criteria were weakened.

| Criterion | Verdict | Evidence |
|---|---|---|
| 1. Editorial safeguards | PASS | `docs/editorial.md` covers evidence, correction, withdrawal, risk, moderation, privacy, licensing and separate release authorization. |
| 2. Traceable examples | PASS | Checked all eight cited passages supporting seven scoped claims, including [NIST](https://www.nist.gov/how-do-you-measure-it/how-do-you-measure-second), [Wisconsin](https://fastplants.org/2026/01/15/when-to-plant-fast-plants/), [Utah](https://www.math.utah.edu/~bertram/courses/4030/Roots.pdf) and [Embrapa](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1050963/1/Producao-de-Mudas-de-Hortalicas.pdf#page=117). Invented observations are labeled. |
| 3. Review and rights | PASS | Rejected early approvals, missing specialist review and unsuitable rights. A citation-permission correction affected 76 entries, including all eight sources and 45 translations. Unchanged dependent approvals failed. |
| 4. Translation independence | PASS | Machine, machine-assisted and human methods have independent revision and approval checks. Stale, withdrawn and self-approved translations failed. Missing translations preserved original access. |
| 5. Brazilian Portuguese | PASS | All eight translations remain unreviewed machine drafts. Invisible qualifications and canonically equivalent reviewer names failed. Competent human review remains mandatory before launch. |
| 6. Evidence-based coverage | PASS | Reproduced 765 planned, 15 draft and zero reviewed or published slots. Invalid approvals could not confer coverage or guest access. |

**Verification.** Local `make verify` ran 83 tests in 3,192.899 seconds. One Chromium navigation timed out at `tests/test_browser.py:73` during concurrent browser runs. The exact test passed independently with absent and malformed history in 311.570 seconds. [GitHub Actions](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52221560034) passed all 83 tests at the pinned revision. All 30 supplemental rejection checks passed. Removing five safeguards in a disposable copy triggered seven expected assertion failures.

**Package and remaining checks.** Four HTML editions and the exact example export contained no private material identified in inspection. The review draft appropriately defers human subject, language, safety, legal and assistive-technology checks. No release or license was approved. The checkout remained clean and unchanged.

## Summary

Review rules in `docs/editorial.md` are backed by `knowledge.editorial`,
`knowledge.revisions` and `knowledge.inventory`. Check the selected package,
its sources, rights and dependent reviews after each change. A valid file
cannot verify expertise, authorship, consent, rights or truth. M3, M6 and M7
must obtain real subject, language and rights review before distribution.
The example remains unapproved and no license was chosen.
