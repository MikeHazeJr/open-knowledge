# G1c — Editorial integrity

Status: active
Depends on: G0
Started: 2026-12-28

## Objective

Make example claims traceable, distinguish evidence from illustration and require accountable editorial decisions.

## Acceptance criteria

- [x] M1.3 Establish source/claim provenance, review tiers, correction policy, original-content licensing rules, rights ledger, high-stakes review requirements and contribution safeguards. Keep public release and license selections explicit. (5) **Evidence** — See docs/editorial.md, the example ledger, claim records, evidence links and tests/test_editorial.py.
- [x] Show scoped claims, citations with locators and checked dates, authorship, review state, revisions and rights on an original, explicitly unreviewed example. Identify invented observations. **Evidence** — The example's 7 claims cite 8 sources with locators. EditorialTests checks fictional labels, missing evidence, impossible dates and draft-only status.
- [x] Document review, correction, withdrawal, contribution, privacy and high-stakes safeguards. Reject incomplete or stale review, unsuitable rights and insufficient specialist review for a published package. No license decision or publication in M1. **Evidence** — EditorialTests rejects unapproved and stale records, self-approval, missing qualifications, medical and safety tier failures and incomplete rights. Human decisions remain mandatory.
- [x] Track translator, method, source language and revision, rights and review per translation. Reject stale or insufficiently reviewed translations in a published bundle, including machine output. Keep a source readable when a translation is absent. **Evidence** — TranslationChecks exercises all three methods, missing or stale revisions, independent approval, rights, withdrawals and fallback to the approved original.
- [x] Identify the Brazilian Portuguese drafts as unreviewed and require a language qualification for an approved translation. Reserve native usage review for competent speakers before launch. **Evidence** — The example translations remain machine drafts. Tests reject publication without an independent language qualification. The editorial guide specifies competent Brazilian Portuguese review.
- [x] Keep proposed coverage separate from actual material. Check the language, exact record revision, evidence, review and rights behind advanced coverage states. No grades, prerequisite gates or implied readiness. **Evidence** — InventoryTests rejects fabricated credit, stale material, fallback credit and risk downgrades. Source, claim, translation, review and rights changes alter the derived status.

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

## Evidence log

2026-12-28. Ran the editorial, translation and inventory checks. Removing revision matching, a clinician check, language qualification, stale translation rejection or a rights check separately in disposable copies failed the associated tests. Checked the primary source locators in the editorial guide, including the two Penn State sections, the Utah polynomial definition on printed page 62 and Embrapa on printed page 116. None constitutes independent content or legal approval.

2026-12-28. Ran `python3 -m unittest tests.test_revisions` including a translation-only edit with a new translation approval and an unchanged package approval. The unchanged package decision was refused. The tests also check the effect of a source change on a claim, a project and a path.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. Targeted checks in isolated copies caught reassigned aliases, removed taxonomy keys, an unversioned translation, an unchanged final package approval and a missing effect-side causal claim check. No synthetic permission or review decision applies to the fixture.

## Audit

## Summary
