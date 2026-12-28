# Open Knowledge — milestones and goals

**Vision:** Free, accessible education for anyone who wants it, organized around curiosity, evidence, interdisciplinary connections, and creative exploration. The product is an open knowledge atlas plus a creative learning workspace, not a mandatory linear school system.

Status: proposed initial roadmap, 2026-12-27. Research and roadmap preparation have been completed; implementation has not begun. The first stable build is a functioning, reviewed foundation with useful coverage across all initial domains, not the completion of all human knowledge.

## Work-point baseline

Work points (WP) express relative scope and complexity, not hours, money, token consumption, or guaranteed duration. Estimates include research, implementation, content development and qualification; review a milestone's acceptance goals before crediting points. The initial 220 WP estimate is provisional (rough range 170–300), to be re-estimated after M1 and M3. Report earned points separately from merely in-progress points. Changes to scope should be documented rather than silently changing denominators. All goals below are currently planned, with zero implementation points earned.

| Milestone | Scope | WP | Depends on |
| --- | --- | ---: | --- |
| M1 | Knowledge architecture and editorial foundation | 18 | — |
| M2 | Atlas reader, search and exploration | 26 | M1 data contract |
| M3 | Evidence-based cross-subject pilot | 30 | M1 schema |
| M4 | Multimedia learning and interactive activities | 28 | M1 learning-object contract |
| M5 | Creative studio and personalized journeys | 24 | M1 contracts; M2 reader |
| M6 | Accessibility, localization and offline delivery | 22 | M1 contracts; M2/M4 integration |
| M7 | Content authoring, governance and integrity | 22 | M1 source/review model |
| M8 | Reviewed starter coverage across domains | 30 | M3 pilot evidence; M7 editorial workflow |
| M9 | Combined qualification and public stable foundation | 20 | M1–M8 |
| **Total** | **Initial stable platform** | **220** | |

No fixed dates or release scheme are assumed. Proposed: publish verifiable numbered development checkpoints and reserve v1.0.0 for the qualified public foundation; decide release/channel mechanics before publishing. A project milestone is accepted only after its criteria and evidence are documented.

## M1 — Knowledge architecture and editorial foundation (18 WP)
- [ ] M1.1 Define a durable architecture: version-controlled human-readable concept, skill, question, learning object, source/claim, project and optional pathway records. Stable IDs, localized labels, typed relationships and separate private learner state. (5)
- [ ] M1.2 Define initial domain taxonomy and interdisciplinary lenses; hard prerequisite, soft foundation, application, relationship and evidence links. Validate dangling links, duplicate IDs and hard prerequisite cycles. (4)
- [ ] M1.3 Establish source/claim provenance, review tiers, correction policy, original-content licensing rules, rights ledger, high-stakes review requirements and contribution safeguards. Keep public release and license selections explicit. (5)
- [ ] M1.4 Establish test fixtures, repository layout, schema validation, reproducible exports, documentation, and ownership boundaries enabling parallel tracks. (4)

**Acceptance:** A small sample concept cluster with sources, two domains, multiple formats and a project validates, exports and round-trips without data loss. No unresolved schema conflicts or hidden dependencies.

## M2 — Atlas reader, search and exploration (26 WP)
- [ ] M2.1 Implement responsive, guest-first browsing, subject navigation, question-led entrance, and keyword/alias search over reviewed content. (7)
- [ ] M2.2 Concept detail: quick answer, progressively deeper explanations, terminology, examples, references, misconceptions and clear recommendations. (7)
- [ ] M2.3 Nearby concept graph with a meaningful explanation for each typed edge and equivalent accessible list; breadcrumbs, backtracking, and optional prerequisite detours rather than locks. (7)
- [ ] M2.4 Create and qualify optional structured pathways assembled from the same shared knowledge objects; avoid duplicate topic copies or enforced grade-based sequences. Test on mobile and desktop. (5)

**Acceptance:** A visitor can ask a question, read an answer without an account, follow a relevant link across domains and return to the starting point. Search returns real reviewed records; navigation and links work without a graphics-capable device.

## M3 — Evidence-based cross-subject pilot (30 WP)
- [ ] M3.1 Research and author the core plant-development pilot: what causes a dry seed to germinate, open seed leaves and develop true leaves? Link anatomy, respiration, light, hormones, genetics, measurements, controls and uncertainty. (10)
- [ ] M3.2 Author contrasting pilot paths for music/physics (why instruments sound different) and technology/art (e.g. simulating a spacecraft) to validate reuse and links beyond biology. (8)
- [ ] M3.3 Produce introductory through advanced explanations and meaningful objectives, misconception checks, examples, exercises and original low-cost investigations with data/text alternatives. Rough target 30–50 linked concepts and 8–12 questions across pilot paths. (8)
- [ ] M3.4 Review evidence and rights; test comprehension and transfer on unfamiliar questions; record evidence, feedback and revisions. (4)

**Acceptance:** At least three genuinely connected journeys, all core claims sourced and reviewed, meaningful original exercises and a documented real learner pilot plan. Explain why greater biomass is not necessarily earlier developmental timing. Demonstrate transfer across domains; do not claim outcomes until evaluated.

## M4 — Multimedia learning and interactive activities (28 WP)
- [ ] M4.1 Implement structured reusable media/lesson runtime with text, accessible diagrams, original illustrations, chaptered animation/video, captioned narration and transcripts. (7)
- [ ] M4.2 Implement simulation framework supporting controllable variables, units, assumptions, reset, data/table output and keyboard alternatives; create at least two useful interactive teaching simulations. (9)
- [ ] M4.3 Implement worked examples, gradual hints, recall, prediction, explain and compare exercises with actionable feedback; allow multiple equivalent representations and demonstrations. (7)
- [ ] M4.4 Media quality/rights checks, mobile performance and accessible alternatives; do not require rich media for core learning. (5)

**Acceptance:** Every pilot learning objective is reachable via an accessible route. Simulations yield consistent outputs and expose assumptions; exercises assess the objective rather than format preference. No unsupported media licensing.

## M5 — Creative studio and personalized journeys (24 WP)
- [ ] M5.1 Create a private learning journal and collections with an optional browsable/searchable history of explored concepts, lessons and paths, resume points, bookmarks, personal questions, sketches/artifact references, sources, hypotheses and reflection; allow deletion and export/import without proprietary lock-in. Provide local history without requiring an account. (7)
- [ ] M5.2 Provide open-ended project templates, scaffolded starter challenges, optional hints and extensions; track investigation stages and artifacts without forcing uniform answers. (7)
- [ ] M5.3 Add optional personal learning progress based on observed explanations, applications and creations, distinguishing exposure (visited/read), self-reported understanding and demonstrated understanding; suggest meaningful next paths and spaced review without grades, degrees, credential requirements, compulsory streaks or intrusive profiling. (6)
- [ ] M5.4 Validate multiple learner-directed routes and privacy controls. Public sharing is optional; no open public posting until moderation and child safety are available. (4)

**Acceptance:** Learner can explore different subject paths, find and resume previously visited content, create a personal project, show evidence, export it and keep it private. They can clear history without losing access. Core browsing remains account-free; progress is personal, not a credential or degree.

## M6 — Accessibility, localization and offline delivery (22 WP)
- [ ] M6.1 WCAG 2.2 AA target with real keyboard/screen-reader tests, accessible graph and simulation alternatives, captions, contrast, typography, reduced motion, zoom and mobile layout. (8)
- [ ] M6.2 Language and locale system with separate editable translation records, glossary consistency, units, text direction and reviewed pilot translations; demonstrate English plus one additional language as proposed initial proof, not a limitation. (5)
- [ ] M6.3 Downloadable/printable low-bandwidth modules and offline access with local persistence; verify no account or cloud service required to read core content. (6)
- [ ] M6.4 Test with different access needs, devices and connection conditions; fix blockers and document unresolved limitations. (3)

**Acceptance:** core pilot content works in accessible text and offline, on phone and desktop, and representative translated paths are usable; no essential interaction depends exclusively on a mouse, audio or visual graph.

## M7 — Content authoring, governance and integrity (22 WP)
- [ ] M7.1 Build a structured editor/importer for concepts, sources, learning objects, associations, translations and assets; support editing and version comparisons. (7)
- [ ] M7.2 Review and publication workflow: draft, review, revise, publish, correct; source provenance, claim-level evidence, qualifications and license metadata. No unchecked automatic fact publication. (6)
- [ ] M7.3 Author/reviewer roles with optional contribution and private state; design moderation, age safeguards, reporting, privacy and permission model before community features are enabled. (5)
- [ ] M7.4 Validate editorial export, link checking, duplicate detection, revision/rollback of content, and a documented reviewer process. (4)

**Acceptance:** A reviewer can inspect a new concept and its citations, correct it, approve a version, and restore an earlier version. Unreviewed material stays distinct. Public access remains free, with rights and provenance traceable.

## M8 — Reviewed starter coverage across domains (30 WP)
After the pilot demonstrates the content model, expand the reviewed catalog using the editorial pipeline. Each domain receives an honest, accessible starter map and a usable question-led path; the later depth and breadth of each domain are ongoing work, not silently marked complete.
- [ ] M8.1 Math/reasoning, physical science and theoretical science: foundations, models, evidence, uncertainty; distinguish theoretical frameworks from speculative hypotheses. (7)
- [ ] M8.2 Life sciences, DNA/genetics, botany/horticulture, and medicine/health: introductory pathways, safe experiences, clinician or qualified reviewer gate for high-stakes medical content. (7)
- [ ] M8.3 Technology/engineering, arts, music, entertainment and creative production: hands-on paths linking skills to underlying principles. (7)
- [ ] M8.4 Human society, culture, history, philosophy, language and practical skills: perspectives, source evaluation, meaningful everyday application. (5)
- [ ] M8.5 Review domain coverage and crosscutting links; identify gaps, verify content rights and reviewer status, and publish an honest expansion backlog. (4)

**Acceptance:** each of the ten domain families defined in M1 has an accessible orientation and at least one meaningful path, with shared cross-domain links and traceable evidence. A proposed 100–150 concepts total is a planning target, not a quality substitute or exhaustive curriculum. Do not mark the health path released without appropriate specialist review.

## M9 — Combined qualification and public stable foundation (20 WP)
- [ ] M9.1 End-to-end combined qualification: browse/search/explore, rich learning, private studio, author/reviewer workflow, localization/offline and data export. (6)
- [ ] M9.2 Evaluate learning and usability with diverse consenting learners, assess transfer, accessibility, independent question selection and feedback; fix critical issues. Set acceptance measures before trials. (5)
- [ ] M9.3 Validate production readiness, performance, privacy/security, backups, content/source licenses, moderation policy, incident/correction process and operational cost model. (5)
- [ ] M9.4 Prepare reproducible release package, documented deployment, public-access verification, user review and approval before publication; separate public content from credentials or private learner records. (4)

**Acceptance:** a real, usable, free public foundation is ready for explicit launch approval, with results, known limitations and ongoing editorial ownership. Public launch is a separate authorized action.

## Parallelization and integration

1. M1 first: agree on contracts, IDs, sample data, interfaces, integration and review protocols. Do not have different sessions invent competing schemas.
2. Once contracts are frozen, M2 (reader), M3 (content pilot), M4 (media/activity runtime), and M7 (authoring/review) can begin independently using fixtures and coordinated shared contracts. M6 accessibility/localization work starts alongside these, not afterward; offline integration follows stable content/reader formats.
3. M5 can design notebook and project records early, then attach to M2 and M4 once their interfaces are usable. M8 domain expansion starts after the M3 editorial validation, with independent domain researchers/reviewers and one integration owner.
4. M9 verifies the exact combined revision, not isolated demonstrations. Maintain meaningful receipts, preserve unrelated work, merge in a controlled order, and re-run integrated tests. Every milestone requires actual evidence, not a session's percentage estimate.

## Research anchors and design rationale

- [US Institute of Education Sciences: Organizing Instruction and Study](https://ies.ed.gov/ncee/WWC/PracticeGuide/1/Published) — retrieval, distributed review, worked examples, graphics with explanation, deep questions.
- [CAST Universal Design for Learning](https://udlguidelines.cast.org/) and [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) — flexible teaching and measurable web accessibility.
- [MIT Creative Learning](https://www.media.mit.edu/projects/creative-learning/overview/) and [Lazonder & Harmsen inquiry meta-analysis](https://journals.sagepub.com/doi/10.3102/0034654315627366) — meaningful projects, playful exploration, guidance.
- [National Academies science framework](https://nap.nationalacademies.org/resource/13165/interactive/) — disciplinary ideas, practices and crosscutting concepts.
- [W3C SKOS](https://www.w3.org/TR/skos-reference/) and [1EdTech CASE](https://standards.1edtech.org/case/) — interoperable knowledge and competency references.
- [UNESCO open educational resources](https://www.unesco.org/en/open-educational-resources), [Creative Commons BY 4.0](https://creativecommons.org/licenses/by/4.0/), [Kolibri](https://learningequality.org/kolibri/about-kolibri/) — openness, license provenance and offline access.
- [Penn State seed and seedling biology](https://extension.psu.edu/seed-and-seedling-biology), [Wisconsin Fast Plants](https://fastplants.org/2026/01/15/when-to-plant-fast-plants/), [eSoil study](https://doi.org/10.1073/pnas.2304135120) — pilot source examples; distinguish stage timing from biomass.

## Ongoing development after v1.0.0

Expand the atlas indefinitely with deeper subject matter, languages, independent educator contributions, validated projects, new simulations and periodic source corrections. Add a safe, optional collaborative layer only when moderation and privacy safeguards are established. The stable release does not freeze knowledge, imply a complete curriculum, or authorize expansion without resource and reviewer planning.
