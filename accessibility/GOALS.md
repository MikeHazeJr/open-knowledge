# M6 inclusion, localization and offline delivery

**Status** Active. First implementation checkpoint, pending independent and combined review.
No milestone credit, publication, release or human qualification is claimed.

Starting point [1422ee0](https://github.com/MikeHazeJr/open-knowledge/commit/1422ee06655041d7c6c023522f31c4341f6bd27b).
Read the later [ownership and navigation record](https://github.com/MikeHazeJr/open-knowledge/blob/6afe5c5e1614d8519e10d9e140feff2eff729e93/docs/integration.md)
without changing that common base. Lane paths are `accessibility/`, `locales/` and `offline/`.
Only the integration owner updates shared contracts, milestones and goals.

| [Roadmap goal](../MILESTONES.md) | Evidence at this checkpoint | Remaining acceptance |
| --- | --- | --- |
| M6.1 | [Browser checks](test_browser.py) exercise roles, names, keyboard, touch emulation, two detours and returns, visible focus, reflow, motion preference, print and table alternatives. The visible guide list matches all 112 incident edge rows over four languages. | M2 network and list together. M4 playback, simulation and alternatives on the combined build. Real screen readers and input devices. |
| M6.2 | [Locale checks](test_locales.py) exercise English default, native pt-BR originals and terms, regional lookup, normalization and homonyms. The browser checks numbers, dates, units, mixed RTL and same-term switching. | Competent speakers review English and pt-BR core content, UI, glossary, search and activities. Test representative Arabic passages and fallback pronunciation. |
| M6.3 | [Offline checks](test_offline.py) cover pre-save gaps, pending rights, refusal of guest access to unpublished data, complete catalog equality, local link tests, revision checks, tamper detection and separate directories. | Approved catalog and asset rights, integrated pre-download UI, distribution and correction policies. Direct local-file and print tests on target devices. |
| M6.4 | [Scenarios](reader-checks.md) and [walkthrough](../offline/edition-checks.md) specify replay paths and limitations. Local Chromium measures delayed loads without a server. | Consenting people using assistive technology, slow connections, phones and desktops. Fix and retest blockers. |

## First checkpoint on 2026-12-28

Implementation history includes [UI labels](https://github.com/MikeHazeJr/open-knowledge/commit/7d398300ae4ed50e9fe58ddfe58160e3eb41653c),
the [portable reader and acceptance fixtures](https://github.com/MikeHazeJr/open-knowledge/commit/de1d3712cc639ac826a98338a33b073bcf4bb009)
and [direct list returns and chart comparisons](https://github.com/MikeHazeJr/open-knowledge/commit/f8100470ff9e3d9bdc2ce1c84ae7fa9342baa762).
The exact implementation with localized rights and byte counts is [fe3c7e1](https://github.com/MikeHazeJr/open-knowledge/commit/fe3c7e121ec85b33422b08377fbee431e605f518).
Python 3.12.14, jsonschema 4.26.0, Playwright 1.62.0, Chromium 156.0.8078.79 and zlib 1.3.2.

- `make verify` passed 83 shared tests, project links and v1 example validation.
  An isolated compatibility check with the later documentation at `6afe5c5` also passed
  project links, example validation and byte verification of the same archive.
- `python3 -m unittest discover -s accessibility -v` passed 28 checks. The author CLI packed,
  verified and restored the unpublished example. The guest entry correctly refused it.
  The 12-file ZIP was 91,142 bytes and the files totaled 789,732 bytes. All 2,328 local links
  resolved. The 98 accepted path spellings cover 57 destinations per language.
- Of 174 required translatable fields, 13 English, 99 pt-BR, 113 Arabic and 110 Spanish fields
  use another language. All resolved fields in this example are drafts. The original Brazilian
  passage is readable even where there is no English edition of that field. All four UI
  drafts have 62 keys. Static byte counts match the browser’s locale formatting in the
  sampled cases. Interface wording still requires human review.
- The measured minimum text contrast was 6.91 to 1 across 16 normal and enlarged 320-pixel views.
  The Portuguese term opened in 1,458 ms including two imposed 100 ms response delays.
  Opening its definition required zero additional requests. This is a single host observation.
- `python3 -m accessibility.check_activity PATH/activities` passed against the separate
  [M4 component](https://github.com/MikeHazeJr/open-knowledge/commit/19a45aab3d49e4119c03c1cdff21134f521de440).
  Both dictionaries have 58 keys. Caption, pause and resume match the [shared proposal](../locales/README.md).
  The activity preserves the Portuguese term and exact return path. The inline
  “folha verdadeira” target was 22 CSS pixels high. It worked by simulated touch and keyboard.
  Treat this in-sentence exception as a real-phone follow-up.
- Chromium A4 print output retained all eight source addresses in all four readers.
  Checked with `pdftotext -layout` and `pdftotext -raw` after ignoring line breaks.
  The chart uses one common zero-based scale. Direction, caption, prose, table and values
  were checked. No generated document is published.
- Direct `file://` loading was blocked by managed browser policy. The tests use restored bytes
  at a nested in-memory URL with external traffic disabled. No real device, public guest catalog,
  language sign-off, screen reader or learning outcome was verified.

## Handoffs

Every published lesson must have a complete, reviewed version in every officially
supported language. English and Brazilian Portuguese are required. Arabic and Spanish
are test editions here. No partial preview counts toward complete publication.

- **M2** should compare visible network and linear results with [contracts.py](contracts.py).
  The fixture includes a failing example for an invisible neighbor and swapped switch links.
  No M2 build was available at the time of this check. Live graph parity, query and camera restoration and key adoption remain open.
- **M3 and M7** should verify pilot originals, independent language reviews, licensing,
  corrections and per-asset provenance. Recompute gaps on the exact proposed module.
- **M4** keeps activity-specific wording and placeholder messages. Test controls, images,
  captions, transcripts, descriptions, input and output equivalence on the actual lab.
- **Integration** should run all three commands after combining the lanes. No shared schema
  change is required. The local adapter verifies the v1 edition template before adding navigation.
  If markup changes, retest generated headings, source warnings and the guide round trip.
  Keep archives, generated reports, participant data and private review records out of Git.
