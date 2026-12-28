# G1a — Knowledge and private state

Status: active
Depends on: G0
Started: 2026-12-28

## Objective

Give people a stable route into any explanation, independent of who they are or what they have read.

## Acceptance criteria

- [x] M1.1 Define durable, version-controlled, human-readable concept, skill, question, learning object, source, claim, project and optional pathway records. Provide stable IDs and aliases, localized labels, typed relationships, inline definitions, deep links and return context. Every published depth is open independently of separate, optional private learner state. (5) **Evidence** — See the catalog and learner v1 schemas, docs/contract.md and tests/test_reader.py.
- [x] Accept localized examples of all eight record types and reject unknown access conditions, invalid identities and unsupported versions. **Evidence** — CatalogTests checked every kind, required fields, locale fallback, versions and rejected gates.
- [x] Resolve IDs and aliases at all depths without state, including direct entry to a later step. Preserve inline meaning and an exact return target accessible from the keyboard. **Evidence** — GuestTests covered the full route set and both Root meanings. OfflineBrowserTests checked deep entry, inline meaning, accessible names and return focus.
- [x] Validate private state independently. Support opt-in history, find, resume, deletion and lossless export/import. Keep exposure, self-report and demonstrated evidence distinct. **Evidence** — PrivateTests checked opt-in, pause, find, save, restore, selective deletion, clear and separate evidence types.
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

## Evidence log

2026-12-28. Ran the guest, private, language and offline browser tests. In disposable copies removing opt-in, shortening a return path, dropping a homonym, removing locale normalization, skipping the configured fallback and hiding fallback metadata each failed a targeted test. The keyboard regression also exercises distinct names and a return to the second occurrence.

2026-12-28. The multilingual keyboard scenarios in `python3 -m unittest tests.test_browser` passed in Chromium 156. Tested direct entry with no local data and with invalid local data. A named Return link restores the second repeated term in the Brazilian example.

2026-12-28. At 024c461, `make verify` passed all 76 tests with clean status before and after. Repeated a guest read of every canonical and alias fragment for each declared language plus PT-br, es-MX, pt-PT, zh-Hant-TW and ar-EG. After removing advice, only advisory links differed. This comparison now runs in GuestTests.

## Audit

## Summary
