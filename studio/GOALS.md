# M5 studio goals

**Status** · Optional Atlas interface for technical review. No M5 acceptance
or work points claimed.

## Import after local archive recovery

The [recovery check](tests/test_recovery.py) starts from
`74873f7004105633549d84f2e6b64ef4cd6455d8`. After [setup](README.md#run-the-checks)
and `npm --prefix studio run build`, run
`python3 -m unittest -v studio.tests.test_recovery` from the project root.

The [offline rehearsal](../accessibility/check_offline_recovery.py) rejects
an interrupted update and an incomplete folder. It preserves revision 5,
restores its backup separately and verifies synthetic revision 6 alongside it.
Both archives contain only the eight reading files. The test pairs the
restored revision 5 text with the matching private Studio and workshop in
memory. Revision 6 remains text only. Draft and rights checks still apply.

Offline Chromium 156.0.8078.79 imported two fictional pairs of files in
both English and Brazilian Portuguese with browser storage refused. One pair
came from Studio downloads and one from the rehearsal. Each confirmed import
kept the selected language. Bookmarks and Resume returned keyboard focus to
their exact targets. Both files re-exported byte for byte with recording still
paused. A written note retained the 50 Hz result. The new document opened
the model at 100 Hz. These are automated checks with mobile emulation.

## Private workshop inspection

The [combined check](../reader/WORKSHOP.md#include-studio) starts from
`ebdc7b8487d4541367eb389bd2141be98a8957be` and changes only `reader/` and
`studio/`. Its goal is one private document for the pinned M3 pilot,
M4 string model and normal optional Studio. The ordinary reader and
offline package still reject the draft. Original permissions and
independent editorial decisions remain pending. References stay citation-only.

Two builds using Node 24.22.3 and Python 3.12.14 matched across all seven
files. The entry measured 791,850 bytes (205,317 with gzip), compared with
685,054 bytes (170,014 with gzip) without Studio. All five files under
`text/` matched the workshop alone, including the 393,212-byte pilot export.
The seventh file contains the Studio dependency notices.

In [the combined journeys](tests/test_workshop.py), Chromium 156.0.8078.79
opened the same term in either language with storage refused. A length
change from 0.5 m to 1 m produced 100 to 50 Hz in the diagram, text and
table. Both language controls, nested returns and Forward kept the trial.
The export held the term and concept visits and the term bookmark, with
no reflection, demonstration or trial data. Resume reopened the concept.
Clearing history kept the bookmark. Clearing the tab left the model at
50 Hz. Reloading restored 100 Hz and the exact source return.

Opening Studio paused playback. The denied browser save warned and paused
recording. Both a failed dialog and a script-free return kept the source
reachable. The four combined [enlargement checks](../reader/tests/check_enlargement.py)
passed at 390 × 844 CSS pixels. These offline checks used in-memory files,
touch emulation and fictional work. WebKit, physical Safari, assistive
technology, human review and any distribution decision remain separate.

## Normal reader build

The [Atlas integration](design.md#atlas-integration) starts from
`36cd2de94164fd4c94987ee2c7024875d866a1e0`. Use the
[ordinary reader command](../reader/README.md#include-studio) with `--studio`.
The lightweight edition remains available. The earlier in-memory source
substitutions have been retired. Both builds keep the publication checks.

The [Atlas checks](tests/test_atlas.py) now run the standard entry point.
In addition to the journeys below, they exercise a temporary fictional
published catalog, reject a draft and a partial edition, and confirm guest
navigation when Studio cannot start. A paired check opens the same table
lesson directly, through Resume and after history erasure in both languages
with storage refused. It compares the passage, table, language, URL and
focus. Only the requested bookmark may remain after erasure.

On Chromium 151, both versions of the lesson opened at
`learning-object:two-checks/predict`. Resume worked while recording and
while paused. The first export had one visit and one bookmark, with no
reflection or demonstration. After clearing, only the bookmark remained.
All 196 cold example addresses opened with storage refused. The script
policy checks passed. The Studio entry measured 349,097 bytes (99,675
with gzip) and the smaller entry 230,373 bytes (62,010 with gzip).
The catalog and text files matched exactly.

After [setup](README.md#run-the-checks), run the focused checks from the
project root. The second command includes 392 same-tab openings after a
partial import and after clearing. All learner records are fictional.

```sh
npm --prefix studio run build
python3 -m unittest -v studio.tests.test_atlas
node --test studio/tests/*.test.mjs
python3 -m unittest -v reader.tests.test_build.Build.test_deterministic_closed_inputs_no_history_or_inventory reader.tests.check_workshop.Workshop.test_keyboard_story_concept_trial_return_and_forward
```

The tests grant no review or rights. Independent technical, language,
privacy, assistive-technology and device checks remain separate.

## Earlier local reader candidate

2026-12-28 · Branch `lane/m5-studio-reader-guest` on exact main
`95c427c8b1843441885dae4faa4749970a82621c`. Scope is `studio/` only.
The [adapter](reader.mjs), [example build](atlas.py) and [reader proposal](design.md#atlas-integration)
use the normal Atlas application and M4 activity card. The sole integration
owner retains the reader hooks, shared build, verification policy and
milestone decisions. No draft, learner input or approval is added to a catalog.

Run the [locked setup](README.md#run-the-checks) from the repository root.
The [nine new checks](tests/test_atlas.py) exercise the following cases.

- **M5.1 and M5.4** · Cold entry at all 98 example IDs, depths, occurrences
  and aliases per language, then the same 392 same-tab reads across both
  languages after partial import and after clearing. Refuse storage.
  Record, filter, clear, visit
  again, pause, take a detour, switch languages and Resume. Verify focus,
  the exact learner export and the independent bookmark. Check search,
  Back, Forward and opening the final pathway step first.
- **M5.2 and M5.3** · Open the linked project from the text and table
  activities in both languages. Cancel to restore the invoking control or
  save explicitly. Verify the notebook links both the project and the exact
  source. The learner snapshot stays empty. A failed dialog leaves the
  ordinary project readable, with Back focusing M4's source prompt.
- **M5.4** · Open an empty, malformed or denied browser copy. Verify both
  file downloads and independent imports, failed validation, selective
  clearing, erasure and preservation of an unrelated key. Erasing in a
  second tab pauses writes and live recording in the first. Check private
  strings against guest markup, URL and browser history. Compare all text
  files and the catalog to the ordinary build and verify the script hash.
- **Access** · The mobile tests use a 320 CSS pixel viewport. The menu
  must mount before final focus positioning. The dialog uses local control
  groups so it does not duplicate page banner and footer landmarks.
  Run the selected axe rules in both languages with the search and file
  controls, including forced colors, reduced motion and doubled root text.

The first complete local run passed 19 Node and 31 Python tests with
Node 24.22.3, Python 3.12.14, Playwright 1.62.0 and Chromium 156.0.8078.79.
The subsequent 392-read check passed separately and is now in the suite.
The project browser harness serves the real files in memory with external
networking disabled. A managed browser policy blocked a direct local-file
open before page load. Direct file use remains unverified. These are
fictional examples and automated checks. This earlier result covered the
example host only.
Qualified language and rights review, assistive technology, physical
devices and consented learner testing remain open.

## Previous history correction

**Base** · Integrated `main` revision `3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4`.
The held proposal `d7d2f3155cc121113faddbc35fbeb34debce25fe` comes from
the common M1 base `1422ee06655041d7c6c023522f31c4341f6bd27b`.
The review branch brings those parents together at
`b70ea874026a627ac63121dbdf684a884127bd3f`, with the held studio unchanged.

**Scope** · `studio/` on `m5/studio-history-recovery` only. Keep the
[roadmap](../MILESTONES.md), [shared contracts](../docs/contract.md),
example, inventory, shared goals, build, CI and other lanes unchanged.
See the [entry point](README.md) and [interface proposal](design.md).

## Acceptance work

| Roadmap goal | Local behavior to verify | Evidence | Still needed |
| --- | --- | --- | --- |
| M5.1 · 7 planned WP | Private questions, hypotheses, notes, sources and artifact references. Ordered collections, bookmarks, opt-in history, local dates, chronological and subject filters, optional resume, deletion, recovery and portable files | [Session tests](tests/session.test.mjs), [wire checks](tests/test_snapshot.py), [browser checks](tests/test_browser.py) | Agreed M2 routes and installed-edition lookup. Check shared-device behavior and storage limits on supported browsers |
| M5.2 · 7 planned WP | Free project, timeline and two-meaning prompts, optional hints and extensions, reversible stage choices and explicit artifact references. Opening an activity project draft makes no save | [Editors](editors.mjs), [passage checks](tests/passages.test.mjs), [combined project journeys](tests/test_combined.py) | Shared UI and M2 return route with the optional studio attached. Review project copy and alternatives |
| M5.3 · 6 planned WP | Distinct visits, self-reports and unverified demonstrations. Require a criterion, activity and evidence. Offer explained connections and user-chosen review intervals without grades or access consequences | [Private transitions](learner.mjs), [search and review](find.mjs), [negative cases](tests/test_snapshot.py) | Recheck against reviewed activities. Any judgment of learning or transfer requires separate evidence |
| M5.4 · 4 planned WP | Compare all example destinations, term meanings, returns and pathway references with storage absent, refused, malformed, saved or erased. Verify independent reader access and English and pt-BR controls | [Example checks](tests/test_fixture.py), [access matrix](tests/passages.test.mjs), [offline browser journeys](tests/test_browser.py) | Repeat on reviewed content in M2, M4 and M6, with real devices, assistive technology and qualified language review |

## History correction

The [integration record](../docs/goals/INDEX.md) held the original candidate
because clearing history left a hidden filter. In a fresh browser with
storage denied, record two visits, filter by `algebra` and the mathematics
subject, then clear. Without switching sections, open a different passage.
At `b70ea87` both English and pt-BR showed zero entries instead of one.

[The fix](studio.mjs) resets the view when the last visit disappears.
It leaves the learner data model, opt-in, guest routes and other records
unchanged. The [regressions](tests/test_browser.py) cover cancellation,
partial and final removals, empty results, a paused history and a saved
copy. In both languages the first new visit and Resume point at the same
passage. With recording paused for a detour, Resume returns to it and
the exported learner file contains just that visit. No browser storage
access is needed.

## Combined verification

2026-12-28 · History fix `76bb412ee28dc2ae3139da391dd8766f3e7808d5`
and bilingual test host `b19403f01f7f240c912e79b1e98371b4d8552069`.
Run from the review branch in a clean checkout with the locked studio
packages, Node 24.22.3, Python 3.12.14, Playwright 1.62.0 and headless
Chromium 156.0.8078.79.

```sh
npm --prefix studio ci --offline --ignore-scripts --no-audit --no-fund
npm --prefix studio test
make verify
python3 -m reader.tests.check_activity activities
python3 -m activities.tests.studio studio
python3 -m reader.tests.check_editions
python3 -m accessibility.check_activity activities
python3 -m accessibility.check_reader --preview
python3 -m activities.tests.inclusion
python3 -m unittest accessibility.test_offline -v
python3 -m unittest -v \
 reader.tests.test_guest.Journeys.test_each_cold_link_and_alias_and_step_without_storage \
 reader.tests.test_guest.Journeys.test_navigation_survives_history_api_denial_and_no_storage \
 reader.tests.test_guest.Journeys.test_optional_pathway_last_step_first_and_reusable_activity \
 reader.tests.test_guest.Journeys.test_nested_detours_language_back_forward_and_explicit_returns \
 activities.tests.test_workshop.Workshop.test_mounted_pages_navigation_and_deliberate_project_handoff \
 activities.tests.test_workshop.Workshop.test_studio_failure_does_not_take_away_the_readable_project
git status --porcelain
```

- **Studio** · 19 Node tests and 23 Python tests passed, including 16
  browser tests. The [combined test](tests/test_combined.py) exercises
  the table and text activities in English and pt-BR. After clearing a
  filtered history, each new visit survives a language switch with
  recording on, a paused detour, Resume in the other language and a
  switch back. The guest link, activity and offline link agree throughout.
  M2 resolves the object and passes it to M4. Cancelling a project returns
  focus to the link. Saving explicitly places the title and both source
  references in the notebook. The learner export contains one visit and
  no reflection or demonstration. Both Atlas and the restored edition
  open at the exact heading without the notebook title in the document,
  URL or browser history state.
- **Additional touch check** · In a 320 CSS pixel viewport with forced
  colors and reduced motion, import 26 fictional visits to the algebra
  passage. Filter by `algebra`, move to the second page and clear history.
  Keep storage disabled, read once while paused, then enable recording
  and open the table. Pause for a detour, resume, switch languages and
  switch back. In both directions the export contained only the table
  visit. No reads of local or session storage, IndexedDB or Cache Storage
  were observed. This separate browser check uses touch emulation.
- **Shared verification** · 83 tests, six goal records, 279 local links, 31
  example records and 14 relationships passed. `git status --porcelain` remained
  empty after each command.
- **Interfaces** · The reader and activity check and the three rendered
  edition checks passed. The M4 and M5 check opened and cancelled each
  project in both languages. A later refusal fell back to the guest route
  in all four cases. The activity check mapped ten common controls and
  checked 77 labels per language. Seven offline package tests passed,
  including verification before restore and preservation of prior data.
- **Guest access** · Six focused reader and activity tests passed.
  The reader's isolated bilingual test fixture checked 196 direct
  entries and aliases with storage refused. It also exercised nested
  returns, denied browser history and opening the final pathway step
  first. The activity checks covered project handoff and guest recovery
  after both a thrown exception and a rejected promise. The fixture
  establishes behavior only and confers no approval.
- **Offline** · Two local CLI packages were byte-identical at 91,972 bytes
  each. Verification and restore checked 12 files and 2,328 local links.
  Eight direct reads of the restored catalog kept their requested language
  and passage. The 50,924-byte example catalog matched across the studio,
  Atlas and offline edition. No fictional notebook marker or studio storage
  key appeared in the 18 Atlas and offline files. Of the 11 studio preview
  files, only `studio.js` changed from the held build.
- **Limits** · These are isolated example journeys. The offline check
  opened 19 depths per language and flagged four in English and 19 in
  pt-BR. The Brazilian table's objective still falls back to English.
  These results grant no language coverage, rights, publication or
  learning credit. The [test host](tests/combined.mjs) stays out of
  the guest builds. Physical devices, screen readers, direct local file
  handling and human review remain open.

## Remaining combined checks

- M2 resolves and renders the guest route before any private callback.
  Repeat two detours from search with the same selected term, visible
  focus, query, scroll, network or list state and language. Test direct
  entry and the final pathway step with the studio absent.
- Repeat the tested activity cancellation, fallback and explicit project
  save in the eventual shared UI with reviewed content. Preserve the
  selected source and keep any answers or evidence separate.
- M6 checks shared UI wording, actual fallback announcements, touch,
  keyboard, screen readers, zoom, slow connections and offline updates.
  The automatic checks cannot establish usability or translation quality.
- The integration owner must retest the exact combined revision and obtain
  independent review. No human trials, rights clearance, distribution,
  moderation, synchronization or public posting are part of this proposal.

## Earlier standalone verification

2026-12-28 · Implementation `d6d350a58d34c929106a009485eebd99c14d1845`.
A fresh detached checkout used Python 3.12.14, jsonschema 4.26.0,
Playwright 1.62.0, headless Chromium 156.0.8078.79, Node 24.22.3 and
npm 11.19.1. The locked packages were already cached.

```sh
npm --prefix studio ci --offline --ignore-scripts --no-audit --no-fund
npm --prefix studio test
make verify
git status --porcelain
```

The studio passed 19 Node tests and 19 Python tests, including 12 offline
browser journeys. The shared suite passed 83 tests. Its project and catalog
checks covered six goal records, 256 links, 31 records and 14 relationships.
Both commands left the checkout clean. All 32 local links in the studio
documentation were checked separately.

- **Portability.** In addition to boundary cases, 160 deterministic
  fictional learner files round-tripped byte for byte between the Python
  and JavaScript implementations. The two visible-text checks agreed for
  all 1,114,112 Unicode code points. Tests reject duplicate keys, invalid UTF-8,
  malformed instants, blank or invisible evidence and proposed extra fields.
  Browser downloads restored the learner file and notebook independently.
  Corrupt storage, unavailable storage, failed writes, changed copies and
  deletion failures were exercised separately.
- **Guest equivalence.** The isolated adapter exercised 57 canonical
  destinations in each of four editions, including 19 levels and seven
  inline anchors. The built M1 proof retained all 98 IDs including aliases
  per edition before saving, with storage attached and after erasure.
  Separate checks on the generated example resolved 392 direct requests,
  64 term detours and returns, 20 pathway-step reads, 576 same-file links
  and 684 cross-edition links. With storage refused, two keyboard detours
  and Back returned to the selected Portuguese term with visible focus.
  Closing the guest tab preserved the studio query, language, focus
  and scroll.
- **Access and layout.** Chromium checked 320, 375, 768 and 1280 CSS pixels,
  a simulated touch path with doubled root text, reduced motion and forced
  colors, English and pt-BR controls, local dates in São Paulo, accentless
  search, Arabic text direction and identified fallback. The selected
  axe-core rules reported no violations on the tested views. These results
  cannot certify accessibility or the language drafts.
- **Scale and build.** The 1,000-visit case searches the whole list and
  presents 12 entries at once. The clean and working builds matched byte
  for byte across 11 generated files totaling 824,706 bytes. The original
  50,924-byte example catalog was unchanged.
- **Search timing.** A separate offline Chromium check used 1,000 visits
  alternating between two terms at one fictional instant. Reusing comparisons
  within a search reduced the median time for `algebra` from 80 to 24 ms
  at 375 CSS pixels and from 65 to 24 ms at 1280. Each median covers
  five runs including layout. The baseline was `5949da5`.
  All 720 search result comparisons matched across four editions, three
  record groups, three subject filters and 20 queries. These observations
  give no performance guarantee for different histories or devices.
- **Limits.** Managed Chromium refused direct `file:` navigation. All
  browser checks used an in-memory route with networking off. M1 example
  pages and callback fixtures were used throughout. Neither a real M2/M4
  integration nor a published learning journey was exercised. No release,
  deployment, participation or rights decision is implied.
