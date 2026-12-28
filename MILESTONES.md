# Open Knowledge — milestones and goals

**Vision:** Free, accessible education for anyone who wants it, organized around curiosity, evidence, interdisciplinary connections, and creative exploration. The product is an open knowledge atlas plus a creative learning workspace, not a mandatory linear school system.

Initial roadmap dated 2026-12-27. Track current status, evidence, audits and earned points in the [goal index](docs/goals/INDEX.md). The first stable build is a functioning, reviewed foundation with useful coverage across all initial domains.

**Free access at every depth.** Everyone can open every published item, explanation depth, example and pathway step directly at any time. No account, payment, previous track, prerequisite, test, grade, credential or progress record can unlock or restrict reading. Even a hard prerequisite describes suggested background only. Editorial checks happen before publication. Give vocabulary and concepts stable links, inline meanings, optional deeper explanations and a way back to the same passage, including by keyboard and screen reader.

**International from the start.** Anyone can author in their language. Keep IDs independent of wording, script and region. Track source revisions, translation provenance and human review separately. Disclose missing translations and the actual language shown. Preserve the same place and full access through language changes. Support Unicode, locale-sensitive search and formatting, right-to-left text and mixed scripts.

English opens the development preview. Honor the selected language on every route. For incomplete previews and exceptional legacy gaps, show and announce the actual fallback language. Try the requested locale, its parents, configured English and the original in order. A fallback never earns coverage.

**[Living curriculum inventory](docs/curriculum.md).** Track proposed knowledge separately from available materials and private visits. Give subdomains and cross-subject clusters durable IDs under the ten existing families. Describe desired depth, representations and languages. Keep planned, draft, reviewed and published evidence distinct, with links to the exact record revisions, sources, reviews and rights. Include entry points through advanced study for people of any educational background. This inventory can grow before and after the first stable release. A planned item confers no coverage or progress credit.

**Official languages.** English (`en`) and Brazilian Portuguese (`pt-BR`) are first-class launch languages. Arabic (`ar`) is a right-to-left test fixture with no launch designation. An author can start in any language. Before adding an official language, verify it across the entire published lesson catalog.

**Every published lesson.** For each revision, require a complete, natural edition in every officially supported language at every depth. Display the selected edition throughout the lesson, including the full body, vocabulary, definitions, examples, instructions, feedback, captions, transcripts and accessible media alternatives. Require independent, qualified language review of originals and translations, provenance and cleared rights for each edition. Competent Brazilian Portuguese speakers must review Brazilian usage. European Portuguese and unreviewed machine output cannot substitute for it.

Treat missing, partial, unreviewed or stale editions as drafts for coverage. Hold the proposed revision for editorial work before publication. Keep the last valid published revision freely readable at every depth unless withdrawn. No learner ever needs an account, progress, assessment or a language change to open published knowledge. See the [combined acceptance checks](docs/integration.md#published-lesson-checks).

**Interactive simulations.** Use a simple simulation where changing an input helps explain an idea. Make the effect clear, test the model against its sources and state what it leaves out. Provide an equivalent accessible way to investigate the same question.

**Portable public access.** Plan a standards-based site on a project-controlled domain, with replaceable hosting and storage, static mirrors and offline copies. A reader needs no platform account or proprietary runtime. Retain attribution and provenance. Hosting, domain, licensing and launch decisions remain open.

## Work-point baseline

Work points (WP) express relative scope and complexity. Estimates include research, implementation, content development and qualification. Review a milestone's acceptance goals before crediting points. The initial 220 WP estimate is provisional (rough range 170–300), to be re-estimated after M1 and M3. Report earned points separately from merely in-progress points. Document changes to scope before changing denominators.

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
- [x] M1.1 Define durable, version-controlled, human-readable concept, skill, question, learning object, source, claim, project and optional pathway records. Provide stable IDs and aliases, localized labels, typed relationships, inline definitions, deep links and return context. Every published depth is open independently of separate, optional private learner state. (5)
- [x] M1.2 Define ten initial domain families and interdisciplinary lenses, with causal, hard prerequisite, soft foundation, application, association and evidence links. Validate dangling links, duplicate IDs and hard prerequisite cycles. Both kinds of prerequisite are advisory only. (4)
- [x] M1.3 Establish source/claim provenance, review tiers, correction policy, original-content licensing rules, rights ledger, high-stakes review requirements and contribution safeguards. Keep public release and license selections explicit. (5)
- [x] M1.4 Establish test fixtures, repository layout, schema validation, reproducible exports, documentation, and ownership boundaries enabling parallel tracks. (4)

**Across M1.1–M1.4**

- Author and resolve localized titles, definitions, vocabulary and lesson passages using language-independent IDs, Unicode text, regional language tags and declared direction. Include an original without English, Brazilian Portuguese and Arabic. Expose the actual language and missing-translation fallback.
- Localize domain, lens and relationship labels and link reasons. Resolve homonyms by ID and domain across languages without duplicating graph identities.
- Track translator, method, source language and revision, rights and review per translation. Reject stale or insufficiently reviewed translations in a published bundle, including machine output. Keep a source readable when a translation is absent.
- Build portable multilingual static files and a lossless multilingual export locally. Exercise language switching by keyboard, bidirectional markup and transparent fallback without any hosted runtime, account, private data or network.

- Start development previews in English. Resolve the requested language, then a suitable parent, then the configured fallback where available, then the original. Show the actual language. Include a Portuguese-authored seedling lesson without an English body and test the same section after adding English.
- Track stable subdomain and cluster IDs across the ten families in an evolving curriculum inventory. Include the requested subject areas, multiple depths and representations, English and Brazilian Portuguese, plus typed, localized one-hop connections for later network exploration.
- Keep proposed coverage separate from actual material. Check the language, exact record revision, evidence, review and rights behind advanced coverage states. No grades, prerequisite gates or implied readiness.
- Validate a separate, portable inventory and report planned, draft, reviewed and published coverage. Exercise accentless germinacao lookup, both decimal conventions for a fictional measurement and keyboard return after two nested term visits.

**Acceptance:** A small sample concept cluster with sources, two domains, multiple formats and a project validates, exports and round-trips without data loss. No unresolved schema conflicts or hidden dependencies. Exercise all records and depths from cold links without an account or progress. Prove that a vocabulary link supplies an inline meaning, leads to a deeper explanation and returns to the same passage. Test keyboard access and accessible names. Clearing private history leaves all access intact. Follow a stable link across language changes, including an RTL view and a visible fallback, using the exported example. Demonstrate locale-aware lookup and formatting. Keep every depth open on the standalone local path. Demonstrate the pt-BR contract with a Brazilian Portuguese original, accent-aware discovery, localized text, a learning activity and keyboard language switching. No launch readiness claim. Exercise the evolving inventory against actual catalog records. Keep coverage, review and language independent of learner history. Demonstrate an English-default preview, Brazilian originals and retraceable guest navigation.

## M2 — Atlas reader, search and exploration (26 WP)
- [ ] M2.1 Implement responsive, guest-first browsing, subject navigation, question-led entrance, and locale-aware Unicode keyword and alias search over reviewed content. Show domain, language and translation status, including when matches share a name. (7)
- [ ] M2.2 Offer quick answers and direct links to every deeper explanation, examples, references, misconceptions and recommendations. Link terms by stable ID and aliases. Provide inline meanings, deeper dives and return to the same passage and focus, including keyboard and screen-reader equivalents. Include a language switcher that keeps concept, depth, passage and focus. (7)
- [ ] M2.3 Offer the interactive concept network alongside search and reading. Start at a selected concept with a manageable neighborhood. Support pan, zoom, expand, localized labels, explained typed edges, cross-domain bridges, stable deep links and resources. Provide an equivalent linear keyboard and screen-reader view, breadcrumbs, history and backtracking. All prerequisite detours are optional. (7)
- [ ] M2.4 Create and qualify optional structured pathways assembled from the same shared knowledge objects; avoid duplicate topic copies or enforced grade-based sequences. Test on mobile and desktop. (5)

**Acceptance:** A visitor can ask a question, read an answer without an account, follow a relevant link across domains and return to the starting point. Search returns real reviewed records. Navigation and links work without a graphics-capable device. With no history or progress, open any published depth or pathway step first. Test term lookup, drill-down and focus restoration with a keyboard and screen reader. No prerequisite or assessment may gate a result. Open every published lesson in the selected official language. Switch languages and regional variants without losing the current place. Search mixed-script terms by domain. Verify locale formatting and RTL reflow on a static mirror without sign-in or a vendor runtime. Check English and pt-BR controls, accent-aware search, homonyms and same-passage switching, including visible and audible fallback notices in previews and exceptional legacy cases. Check network and linear routes against the same record IDs. Drill down, return twice with visible focus and preserve language on Back. For an illustrative string-instrument route, distinguish physical vibration and frequency from applications in acoustics, mathematics, electronic sensing and music. Have reviewers verify each edge and source before use.

## M3 — Evidence-based cross-subject pilot (30 WP)
- [ ] M3.1 Research and author the core plant-development pilot: what causes a dry seed to germinate, open seed leaves and develop true leaves? Link anatomy, respiration, light, hormones, genetics, measurements, controls and uncertainty. (10)
- [ ] M3.2 Author contrasting pilot paths for music/physics (why instruments sound different) and technology/art (e.g. simulating a spacecraft) to validate reuse and links beyond biology. (8)
- [ ] M3.3 Produce introductory through advanced explanations and meaningful objectives, misconception checks, examples, exercises and original low-cost investigations with data/text alternatives. Rough target 30–50 linked concepts and 8–12 questions across pilot paths. (8)
- [ ] M3.4 Review evidence and rights; test comprehension and transfer on unfamiliar questions; record evidence, feedback and revisions. (4)

**Acceptance:** At least three genuinely connected journeys, all core claims sourced and reviewed, meaningful original exercises and a documented real learner pilot plan. Explain why greater biomass is not necessarily earlier developmental timing. Demonstrate transfer across domains. Claim outcomes only after evaluation. Prepare every pilot lesson and explanation depth in all official languages, with locally natural vocabulary, examples and language-specific evidence review. Identify questions where a simple simulation would clarify a relationship and provide the source and limits of the model.

## M4 — Multimedia learning and interactive activities (28 WP)
- [ ] M4.1 Implement structured reusable media/lesson runtime with text, accessible diagrams, original illustrations, chaptered animation/video, captioned narration and transcripts. (7)
- [ ] M4.2 Build a reusable framework and at least two simple, faithful interactive simulations where they aid understanding. Support labeled controls, units, assumptions, reset, keyboard operation and equivalent text and table output. (9)
- [ ] M4.3 Implement worked examples, gradual hints, recall, prediction, explain and compare exercises with actionable feedback; allow multiple equivalent representations and demonstrations. (7)
- [ ] M4.4 Media quality/rights checks, mobile performance and accessible alternatives; do not require rich media for core learning. (5)

**Acceptance:** Every pilot learning objective is reachable via an accessible route. For each simulation, demonstrate a prediction, a clear effect of changing an input and a reset. Verify consistent outputs, units, limits and reference cases against the documented model using the [simulation checks](docs/integration.md#simulation-checks). Assess the objective across formats. Verify media rights and complete localized controls, instructions, feedback, captions and accessible alternatives for every activity in every official language.

## M5 — Creative studio and personalized journeys (24 WP)
- [ ] M5.1 Create a private learning journal and collections with an optional browsable/searchable history of explored concepts, lessons and paths, resume points, bookmarks, personal questions, sketches/artifact references, sources, hypotheses and reflection; allow deletion and export/import without proprietary lock-in. Provide local history without requiring an account. (7)
- [ ] M5.2 Provide open-ended project templates, scaffolded starter challenges, optional hints and extensions; track investigation stages and artifacts without forcing uniform answers. (7)
- [ ] M5.3 Add optional personal learning progress based on observed explanations, applications and creations, distinguishing exposure (visited/read), self-reported understanding and demonstrated understanding; suggest meaningful next paths and spaced review without grades, degrees, credential requirements, compulsory streaks or intrusive profiling. (6)
- [ ] M5.4 Validate multiple learner-directed routes and privacy controls. Keep every published level, term link and pathway step equally accessible when history is off, empty, cleared or incomplete. Public sharing is optional. No open public posting until moderation and child safety are available. (4)

**Acceptance:** Learners can explore different subject paths, find and resume previously visited content, create a personal project, show evidence, export it and keep it private. Before and after disabling or clearing history, verify the same direct access to every published depth, optional detour and return link. All browsing remains free and account-free. Personal progress confers no credential or access privilege. Check English and pt-BR controls, dates and local search, including return to the same saved passage across editions.

## M6 — Accessibility, localization and offline delivery (22 WP)
- [ ] M6.1 WCAG 2.2 AA target with real keyboard/screen-reader tests, accessible graph and simulation alternatives, captions, contrast, typography, reduced motion, zoom and mobile layout. (8)
- [ ] M6.2 Qualify multilingual originals and separately reviewed translations. Check glossary consistency, locale-aware units, numbers, dates and search, regional fallback, RTL layout and bidirectional text. Verify all published lessons in every official language. Exercise Arabic separately as an RTL fixture. (5)
- [ ] M6.3 Downloadable/printable low-bandwidth modules and offline access with local persistence; verify no account or cloud service required to read core content. (6)
- [ ] M6.4 Test with different access needs, devices and connection conditions; fix blockers and document unresolved limitations. (3)

**Acceptance:** Verify complete selected-language content and accessible alternatives on phone and desktop. Ensure the core pilot works offline in accessible text. No essential interaction depends exclusively on a mouse, audio or visual graph. Compare every downloadable lesson with the same online revision for depth, language, activities, media alternatives and attribution. Check switching, reflow, pronunciation and mixed scripts with fluent participants and assistive technology. Test announced fallback on incomplete fixtures separately. Require competent Brazilian Portuguese speakers to review lesson wording and controls in context. Check Brazilian number, date and unit conventions.

## M7 — Content authoring, governance and integrity (22 WP)
- [ ] M7.1 Build a structured editor/importer for concepts, sources, learning objects, associations, translations and assets. Support editing and version comparisons. Allow authors to create and edit originals in any language. Queue stale translations for independent review and hold incomplete lesson revisions out of publication. (7)
- [ ] M7.2 Review and publication workflow: draft, review, revise, publish, correct; source provenance, claim-level evidence, qualifications and license metadata. No unchecked automatic fact publication. (6)
- [ ] M7.3 Author/reviewer roles with optional contribution and private state; design moderation, age safeguards, reporting, privacy and permission model before community features are enabled. (5)
- [ ] M7.4 Validate editorial export, link checking, duplicate detection, revision/rollback of content, and a documented reviewer process. (4)

**Acceptance:** A reviewer can inspect a new concept and its citations, correct it, approve a version, and restore an earlier version. Unreviewed material stays distinct. Public access remains free, with rights and provenance traceable. Trace each translation to its source revision, method and qualified review. Unreviewed machine text cannot publish. Keep a proposed revision in draft if a required field is missing, a translation is stale, rights are unclear or an independent language approval is absent. Test each case separately. Record the qualified review of each edition and revision, including Brazilian originals and translations. Verify unchanged guest access to the previous valid edition.

## M8 — Reviewed starter coverage across domains (30 WP)
After the pilot demonstrates the content model, expand the reviewed catalog using the editorial pipeline. Each domain receives an honest, accessible starter map and a usable question-led path; the later depth and breadth of each domain are ongoing work, not silently marked complete.
- [ ] M8.1 Math/reasoning, physical science and theoretical science: foundations, models, evidence, uncertainty; distinguish theoretical frameworks from speculative hypotheses. (7)
- [ ] M8.2 Life sciences, DNA/genetics, botany/horticulture, and medicine/health: introductory pathways, safe experiences, clinician or qualified reviewer gate for high-stakes medical content. (7)
- [ ] M8.3 Technology/engineering, arts, music, entertainment and creative production: hands-on paths linking skills to underlying principles. (7)
- [ ] M8.4 Human society, culture, history, philosophy, language and practical skills: perspectives, source evaluation, meaningful everyday application. (5)
- [ ] M8.5 Review domain coverage and crosscutting links; identify gaps, verify content rights and reviewer status, and publish an honest expansion backlog. (4)

**Acceptance:** each of the ten domain families defined in M1 has an accessible orientation and at least one meaningful path, with shared cross-domain links and traceable evidence. A proposed 100–150 concepts total is a planning target, not a quality substitute or exhaustive curriculum. Do not mark the health path released without appropriate specialist review. Check every starter lesson, map and vocabulary entry across the ten domains in all official languages. Compare the evolving subdomain inventory by depth, representation and locale with actual reviewed and published records. Keep gaps visible without claiming complete educational coverage.

## M9 — Combined qualification and public stable foundation (20 WP)
- [ ] M9.1 End-to-end combined qualification: browse/search/explore, rich learning, private studio, author/reviewer workflow, localization/offline and data export. (6)
- [ ] M9.2 Evaluate learning and usability with diverse consenting learners, assess transfer, accessibility, independent question selection and feedback; fix critical issues. Set acceptance measures before trials. (5)
- [ ] M9.3 Validate production readiness, performance, privacy/security, backups, content/source licenses, moderation policy, incident/correction process and operational cost model. (5)
- [ ] M9.4 Prepare reproducible release package, documented deployment, public-access verification, user review and approval before publication; separate public content from credentials or private learner records. (4)

**Acceptance:** a real, usable, free public foundation is ready for explicit launch approval, with results, known limitations and ongoing editorial ownership. Public launch is a separate authorized action. Require evidence for every lesson revision in every official language and the complete user experience, including qualified human sign-off and simulation fidelity checks. Count no fallback as coverage.

## Parallelization and integration

Use the [integration record](docs/integration.md#file-ownership) for the common base and file ownership. Apply the [shared checks](docs/integration.md#shared-acceptance-checks) to navigation across views, accessible visual aids and a reference library of free sources and open textbooks. Preserve a learner’s place when moving between them. Verify reuse rights separately for every work and illustration.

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
