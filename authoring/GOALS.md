# M7 · Authoring, governance and integrity

Implementation in progress, awaiting independent audit. No credit claimed.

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
