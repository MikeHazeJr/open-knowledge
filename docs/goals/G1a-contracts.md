# G1a — Knowledge and private state

Status: done
Completed: 2026-12-28
Depends on: G0
Started: 2026-12-28

## Objective

Give people a stable route into any explanation, independent of who they are or what they have read.

## Acceptance criteria

- [x] M1.1 Define durable, version-controlled, human-readable concept, skill, question, learning object, source, claim, project and optional pathway records. Provide stable IDs and aliases, localized labels, typed relationships, inline definitions, deep links and return context. Every published depth is open independently of separate, optional private learner state. (5) **Evidence** — See the catalog and learner v1 schemas, docs/contract.md and tests/test_reader.py.
- [x] Accept localized examples of all eight record types and reject unknown access conditions, invalid identities and unsupported versions. **Evidence** — CatalogTests checked every kind, required fields, locale fallback, versions and rejected gates.
- [x] Resolve IDs and aliases at all depths without state, including direct entry to a later step. Preserve inline meaning and an exact return target accessible from the keyboard. **Evidence** — GuestTests covered the full route set and both Root meanings. OfflineBrowserTests checked deep entry, inline meaning, accessible names and return focus. GuestTests also follows each term after advice is removed.
- [x] Validate private state independently. Support opt-in history, find, resume, deletion and lossless export/import. Keep exposure, self-report and demonstrated evidence distinct. **Evidence** — PrivateTests checked opt-in, pause, find, save, restore, selective deletion, clear and separate evidence types. A Unicode regression checks private evidence and multiline notes.
- [x] Author and resolve localized titles, definitions, vocabulary and lesson passages using language-independent IDs, Unicode text, regional language tags and declared direction. Include an original without English, Brazilian Portuguese and Arabic. Expose the actual language and missing-translation fallback. **Evidence** — LanguageTests checks localized fields, lessons, missing text and the canonical ID of every route. A Portuguese-only bibliography fixture validates without English.
- [x] Resolve a Brazilian Portuguese original, a definition, a lesson and accented vocabulary under pt-BR. Preserve diacritics and distinguish pt-PT. **Evidence** — BrazilianExamples checks exact and secondary matches, the Portuguese original and a synthetic English counterpart. LanguageTests distinguishes pt-PT and checks the spelling of the resolved definition.
- [x] Start development previews in English. Resolve the requested language, then a suitable parent, then the configured fallback where available, then the original. Show the actual language. Include a Portuguese-authored seedling lesson without an English body and test the same section after adding English. **Evidence** — BrazilianExamples checks the initial English setting, script and language fallback, later English at the same term anchor and intentional pt-BR selection.

## Verification

Run `make verify`. Inspect the closed schema and guest API. Test every ID, alias and level on a synthetic published package and the HTML keyboard and accessibility-tree checks. Compare private round-trips, pause, clear, orphan references and access before and after deletion.

Check non-English originals, canonical and regional tags, normalized vocabulary, stable lesson targets and field-level fallbacks in the catalog and reader suites.

Also run the language, inventory, network and browser checks through the same verify command. Review language provenance and the distinction between planned and available material.

## Plan

Define the public envelope, typed records and navigation. Keep the private contract and operations separate. Verify both through consumer examples.

## Decisions

- 2026-12-28, project decision. Provide a stateless guest reader and a separate opt-in history snapshot. Neither invalid nor absent history can affect guest reading, term links, exports or depth availability.
- 2026-12-28, project decision. Distinguish biology and algebra by ID and domain despite shared words. Use stable aliases and term destinations across renames. Distinguish repeated terms with surrounding text and an ordinal.
- 2026-12-28, project decision. Add multilingual titles, definitions, vocabulary, lessons, language tags and direction. Include a Brazilian original with no English body and explicit English fallback where available. Support canonical spellings and secondary Brazilian accentless discovery.
- 2026-12-28, integration. Rebuild from the original main for the public repository. Retain the M1 criteria and estimates. Keep personal details and internal process material outside the public tree. No release.

- 2026-12-28, audit follow-up. Apply the same substantive-text check to private evidence and public labels while allowing multiline notes. Repeat the audit because the public and private validators changed.

## Evidence log

2026-12-28. Ran the guest, private, language and offline browser tests. In disposable copies removing opt-in, shortening a return path, dropping a homonym, removing locale normalization, skipping the configured fallback and hiding fallback metadata each failed a targeted test. The keyboard regression also exercises distinct names and a return to the second occurrence.

2026-12-28. The multilingual keyboard scenarios in `python3 -m unittest tests.test_browser` passed in Chromium 156. Tested direct entry with no local data and with invalid local data. A named Return link restores the second repeated term in the Brazilian example.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. Repeated a guest read of every canonical and alias fragment for each declared language plus PT-br, es-MX, pt-PT, zh-Hant-TW and ar-EG. After removing advice, only advisory links differed. This comparison now runs in GuestTests.

2026-12-28. At f0388a8 the independent reviewer matched all guest routes after history deletion. A separate follow-up reproduced a private demonstration containing only a zero-width character. The new PrivateTests check rejects invisible-only reflections, criteria and evidence through both export and import, while preserving an Arabic and Brazilian Portuguese multiline note. GuestTests now also checks a round trip through each available term after removing advice in every tested locale.

2026-12-28. In a disposable copy disabling the private text check made the new PrivateTests regression fail. The original implementation also accepted an invisible demonstration. The corrected export and restore reject it without echoing any private text.

## Audit

### Audit 1, 2026-12-28, commit f0388a8af3d2052ef96070d8a4830d40fa9577c0: APPROVE

**AUDIT G1a @ f0388a8 — APPROVE**

All seven criteria passed. G1a qualifies for **5 WP**. The full M1 integration verdict remains separate.

Verified exact commit `f0388a8af3d2052ef96070d8a4830d40fa9577c0` on `origin/m1/foundation`. `make verify` passed all 76 tests, 256 documentation links and validation of 31 records and 14 links. The working tree remained clean.

| Criterion | Verdict and evidence |
|---|---|
| 1. Durable public and private contracts | PASS. Inspected both schemas, the stateless reader, independent learner operations and revision comparison. |
| 2. Eight localized record types and validation | PASS. All eight kinds present. Tests reject unsupported versions, invalid identities, access conditions and missing kind-specific fields. |
| 3. Guest routes and exact returns | PASS. Independently compared 98 routes across nine language requests before and after clearing visits. All 882 responses matched. Offline Chromium verified inline definitions, homonyms, repeated terms, keyboard returns and nested Back behavior. |
| 4. Optional private history | PASS. Verified two independent snapshots, opt-in, pause, recording order, resume, selective and subtree deletion, round-trip and separate evidence types. |
| 5. Multilingual identity and fallback | PASS. Every edition contained all 98 route IDs. Tests exercised mixed-script direction, independent translation review, missing translations and a Portuguese-only catalog. |
| 6. Native Brazilian Portuguese examples | PASS. `PT-br` and accentless `germinacao` resolved to the original `germinação`. Tests distinguish `pt-PT`, preserve spelling and format the fictional measurement as `2,5 cm` and `2.5 cm`. |
| 7. English preview and stable original | PASS. The default English view explicitly identifies the Portuguese fallback. Adding a synthetic English body preserved the `compare/folha` anchor and deliberate pt-BR selection. |

**Criteria history and test strength.** G0 is baseline. No criterion changed after introduction. In disposable copies, bypassing opt-in failed one check, shortening return anchors failed seven, and skipping English fallback failed one.

**Package and remaining checks.** Four HTML editions and `catalog.json` were generated. The catalog matched the CLI export byte for byte. No learner-state fields or private process material appeared. The draft accurately records limitations. The sample botanical sequence agrees with [Embrapa, PDF page 117](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1050963/1/Producao-de-Mudas-de-Hortalicas.pdf#page=117), and the proposed symmetric association mapping agrees with the [W3C SKOS reference](https://www.w3.org/TR/skos-reference/).

Human screen-reader, real-device and competent Brazilian Portuguese review remain open. Browser checks used offline, in-memory document delivery. Script-free native Back may leave focus on the document body, while explicit Return links restore the exact occurrence. Private exports are plaintext and persistent storage belongs to the future host. No G1a blocker found.

### Audit 2, 2026-12-28, commit 26f80e8b81b9d461c7981a658e2ba4039cffa6c8: APPROVE

**AUDIT G1a @ 26f80e8 — APPROVE**

All seven criteria passed. **G1a qualifies for 5 WP.** M1 integration requires its own verdict.

Verified clean `HEAD` at `26f80e8b81b9d461c7981a658e2ba4039cffa6c8` on `origin/m1/foundation` after fetching. The roadmap baseline is an ancestor. `make verify` passed all 83 tests, 256 local links, 31 records and 14 relationships. The working tree remained clean.

| Criterion | Verdict and evidence |
|---|---|
| 1. Durable records and independent state | PASS. Inspected both v1 schemas, the guest resolver, private operations and revision comparison. |
| 2. Eight localized record kinds | PASS. Tests exercised every kind and rejected gates, missing fields, invalid identities and unsupported formats. |
| 3. Guest access and return context | PASS. Independently compared 98 routes across nine language requests after clearing history. All 882 responses matched. Offline Chromium checked both meanings of “root,” inline definitions, repeated terms, nested returns and Back focus. |
| 4. Private state | PASS. Verified independent snapshots, opt-in, pause, find, resume, subtree deletion, clear, lossless round-trip, multiline Unicode evidence and rejection of invisible-only entries. Visits, reflections and demonstrations remain distinct. |
| 5. Multilingual resolution | PASS. All four editions contained 98 unique targets and 315 resolving internal links each. Tests covered Arabic direction, mixed scripts, field-level fallbacks, Portuguese-only originals and translation review. |
| 6. Brazilian Portuguese | PASS. `PT-br` selected `pt-BR`. Canonical and accentless searches found `germinação`. Tests distinguished `pt-PT` and verified `2,5 cm` and `2.5 cm`. |
| 7. English preview and stable switching | PASS. The English view disclosed the Brazilian original. A synthetic English counterpart preserved `compare/folha` and deliberate Portuguese selection. |

**Criteria history and test strength.** G0 is baseline. The seven criteria remained unchanged. In disposable copies, bypassing opt-in caused one failure, accepting invisible evidence caused 15, shortening return links caused seven, and skipping the configured fallback caused one.

**Draft and package.** The draft describes the tested behavior and limitations accurately. The four generated HTML editions and `catalog.json` contained no private-state fields or private process material. The catalog matched the CLI export byte for byte. The documented language lookup and symmetric association mapping agree with [RFC 4647](https://www.rfc-editor.org/rfc/rfc4647.html#section-3.4) and the [W3C SKOS reference](https://www.w3.org/TR/skos-reference/#mapping). The plant-root example agrees with [Oregon State University Extension](https://extension.oregonstate.edu/catalog/em-9904-vegetative-plant-parts). I could not independently retrieve the Embrapa PDF during this audit.

**Remaining checks.** Human screen-reader, real-device and competent Brazilian Portuguese review remain open. Chromium used offline, in-memory document delivery. Native Back without scripts can leave focus on the document body. Explicit Return links restored the exact term. Private exports are plaintext, with durable storage and erasure left to the host. No G1a blocker found.

## Summary

Catalog v1 and learner v1 have separate schemas and APIs. Use `knowledge.reader`
for canonical routes, vocabulary and locale-aware definitions and `knowledge.learner`
for the opt-in, plaintext snapshot. M2 and M6 must qualify focus, actual assistive
technology and language quality. M5 owns local persistence, shared-device
controls and recovery. See the human checks in `docs/verification.md`.
