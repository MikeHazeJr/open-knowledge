# Open Knowledge goals

[M1](../../MILESTONES.md) has a provisional 18 WP within the 220 WP baseline.
Count each sub-goal only on independent approval. G1 adds no points and gates
the next lanes. This index is the status record.

| ID | Goal | Status | Depends on | Evidence commit | Summary |
|---|---|---|---|---|---|
| G0 | [Roadmap](G0-roadmap.md) | baseline | none | ae05393 | Planning only, no implementation credit |
| G1 | [M1 integration](G1-foundation.md) | done | G0 | d9068ff (audit APPROVE 2026-12-28) | 18 of 18 provisional WP from G1a–G1d. M1 integration passed. No release |
| G1a | [M1.1 Knowledge and private state](G1a-contracts.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 5 WP. Direct guest access, stable meanings and independent opt-in history |
| G1b | [M1.2 Taxonomy and links](G1b-graph.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 4 WP. Ten overlapping families, advisory links and an evolving inventory |
| G1c | [M1.3 Editorial integrity](G1c-editorial.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 5 WP. Traceable claims, rights and independent review decisions |
| G1d | [M1.4 Reproducibility](G1d-integration.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 4 WP. Reproducible CLI, offline editions, public CI and ownership boundaries |

The evolving curriculum inventory is a planning artifact. It earns no credit for unwritten material.

## Foundation checkpoints on 2026-12-28

**18 of 220 provisional WP earned.** M2–M7 remain open at zero earned WP.
Each merge adds only the named component. The linked CI runs cover the 83
shared tests. The component records and merge messages describe separate
local checks, their limits and the remaining acceptance criteria.

| Component | Candidate | Main checkpoint | Evidence and next check |
| --- | --- | --- | --- |
| [M2 Atlas](../../reader/VERIFICATION.md) | [1364bad](https://github.com/MikeHazeJr/open-knowledge/commit/1364bad55d5b75896c32977bc3ff3ec37bdb0f67) | [20bd8de](https://github.com/MikeHazeJr/open-knowledge/commit/20bd8deee72071648b45938df8de3d54e3d62197) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52319627968) | 40 reader and 15 integration tests passed on the combined tree, including 196 cold routes with storage blocked. Firefox and WebKit passed offline. Chromium 156 confirmed the keyboard return, Portuguese prompt and 8.41:1 table header contrast. The Studio test host passed. See the [later Studio integration](#studio-in-the-standard-reader). |
| [M3 Pilot](../../content/pilot/CORRECTIONS.md) | [e08344c](https://github.com/MikeHazeJr/open-knowledge/commit/e08344c9b4d15bd7c38486286914ac2126058b9a) | [e7b21ac](https://github.com/MikeHazeJr/open-knowledge/commit/e7b21ac5adec1538c974065f585e9b661c554bfa) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52299764389) | 23 pilot tests, 17 editorial checks and 11 model tests passed. Both editions kept all 620 addresses and 150 term returns. The ideal string example uses the workshop’s 0.25–1 m range. The 58 proposed inventory entries remain separate. Recheck the PubMed locator and item rights before release. |
| [M4 Activities](../../activities/INTEGRATION.md) | [eada923](https://github.com/MikeHazeJr/open-knowledge/commit/eada923753db75a09d9b9ca841c25c7a1fd3f7b3) | [ffd5d01](https://github.com/MikeHazeJr/open-knowledge/commit/ffd5d01de11bc6599a79feebe54a228bd80b06c4) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52298419793) | 20 Node and 35 Python tests passed. Both languages matched 329 settings. Two trials survived 20 switches from each language with storage refused. Without gzip support the workshop warns before starting fresh. Firefox and the inclusion check needed longer waits. Narration, accessibility and independent reviews remain open. |
| [M5 Studio](../../studio/GOALS.md) | [04b811a](https://github.com/MikeHazeJr/open-knowledge/commit/04b811af79d5120ba2ac5adb705b44ceaf76aaed) | [7ada028](https://github.com/MikeHazeJr/open-knowledge/commit/7ada0284f940e4f79d4e9891cff7a28ee1a25b63) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52288666507) | 42 Studio tests and seven offline checks passed. One of six guest tests needed a longer navigation wait for the 196 routes. The first visit and Resume reappear after clearing filtered history in both languages. A test host connects the reader, activities and offline edition. The [preview](#studio-in-the-atlas-example) preceded the [standard reader integration](#studio-in-the-standard-reader). Device review remains open. |
| [M6 Access and offline use](../../accessibility/GOALS.md) | [c7dab0f](https://github.com/MikeHazeJr/open-knowledge/commit/c7dab0fdf16ff560b46f4c9fed45ab0faee4750e) | [60e2419](https://github.com/MikeHazeJr/open-knowledge/commit/60e2419a0fb56bdd96e19e7cbfbed55bc5923639) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52273744586) | 43 checks and three reader tests passed. The example archive reproduced exactly with 2,328 local links. The [bilingual draft](#bilingual-seedling-draft) fills the gaps separately. The four-language example still exercises fallback. |
| [M7 Authoring](../../authoring/GOALS.md) | [8bb7a23](https://github.com/MikeHazeJr/open-knowledge/commit/8bb7a231cbd589d624b6af42e22bab81c60aede3) | [c58525c](https://github.com/MikeHazeJr/open-knowledge/commit/c58525c69b7701362725eb3ad8d530b177973d76) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52274191152) | 61 tests and two atlas checks passed. The desk exported the draft unchanged. Only fictional approvals were exercised. Verify reviewer authority and rights for each source and original. |

The pilot remains an inspection copy. Its 6,872 local links resolved.
After offline restoration, all 174 depths per language opened with
JavaScript disabled. All 1,452 comparisons with source text passed.
The guest builder and standard offline planner rejected the draft. Both
languages now use the same seven numeric keys with localized captions in
`stage-data`, `signal-map` and `tone-data`. M6 and M7 found no missing
table text. Both still flagged untranslated words and units in negative
tests. All 163 targets per language await independent review.
The 45 references are citation-only.
The [primary paper](https://www.pnas.org/doi/10.1073/pnas.2304135120)
supports a dry mass comparison. Its figures 3E and 4C do not give dates
for the first leaf.

English and Brazilian Portuguese need independent subject and language
review, rights checks and complete accessible media.
Real devices, assistive technology and a consented learner study remain open.
No release is authorized. Published reading remains independent of accounts,
progress and local history.

### String comparison on the combined draft

At [20bd8de](https://github.com/MikeHazeJr/open-knowledge/commit/20bd8deee72071648b45938df8de3d54e3d62197), the [workshop](../../activities/README.md)
opened directly at `#string-model` in offline Chromium. In text mode with
reduced motion and no audio, the status and first table row agreed.
Mode 1, tension 40 N and mass per length 4 g/m stayed fixed. At 100 m/s the
round trip takes twice as long when the length doubles, so the prediction
was half the frequency.

| Step | Length | Frequency | Period |
| --- | --- | --- | --- |
| Open in English | 0.5 m | 100 Hz | 10 ms |
| Change only length | 1 m | 50 Hz | 20 ms |
| Switch to pt-BR and revisit the tab | 1 m | 50 Hz | 20 ms |
| Reset in pt-BR | 0,5 m | 100 Hz | 10 ms |

The separate [pilot](../../content/pilot/handoff.md) used the Atlas test host
with the original draft decisions. On “frequência fundamental”, Space opened
the definition. Tab and Enter opened `concept:harmonic-series/deeper`.
The return control restored focus to `question:higher-note/change/model`
in pt-BR. Both the standalone proof and the linked offline draft restored
the same term with JavaScript disabled. The workshop and pilot
remain separate views. The workshop lacks a direct link to this passage.
Text mode still shows the hidden diagram’s caption.
These observations cover the interface and idealized calculation only.

### Bilingual seedling draft

The independent M6 and M7 checks approved [24bcb75](https://github.com/MikeHazeJr/open-knowledge/commit/24bcb75b2153f6d7a551259637e316580a3a70e1)
against [9902766](https://github.com/MikeHazeJr/open-knowledge/commit/990276603e20ec48a8f094a953cd27319c1d0ab2)
for **technical draft integration only**. [2e2d676](https://github.com/MikeHazeJr/open-knowledge/commit/2e2d67628caa95b4bbbcb62ac25283a8041b5fcd)
adds the [inspection instructions, separate catalog and checks](../../content/example/README.md).
The six original files remain unchanged so the default example still exercises
fallback, Arabic and Spanish. The pilot and shared inventory are unchanged.

- The draft fills 13 English and 99 Brazilian Portuguese fields. All 174 required
  text maps and four vocabulary maps have both languages. Its 72 translations
  are marked as machine drafts. The English seedling claim selects three
  milestones from a four-stage account. The Portuguese swelling claim preserves
  the original limits. Both translations are revision 2 against source revision 1.
- The combined preview matched the earlier 93,675-byte offline ZIP byte for byte.
  Packing, verifying and restoring it checked 12 files and 2,328 local links.
  The earlier reading check on these same bytes opened 19 depths per
  language and matched 158 source comparisons across the two editions.
  The combined catalog had no missing, stale or fallback fields in either
  launch language. These checks cover the offline reading pages only.
- [Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52329038620) passed all 83 shared tests.
  Eight local example tests and 17 M6/M7 publication tests passed.
  In Chromium 151 at 320 CSS pixels with scripts off, focus returned to
  the same term in both languages, including after a language switch.
  M7 reported two timeouts with system Chromium. The unchanged suite
  passed with the CI browser and the keyboard case passed on retry.
  The cause of those timeouts remains open.
- Both strict publication commands refused the draft. Each language still
  has 32 targets awaiting qualified review. The eight citation-only sources
  need individual rights evidence, and permission to distribute the original
  work is pending. At that checkpoint, revision 2 had 15 draft entries and
  765 planned, with none reviewed or published. Earned WP were 18 of 220.

### Studio in the Atlas example

[b8ac1d4](https://github.com/MikeHazeJr/open-knowledge/commit/b8ac1d4d782ee88b230a4056358844aaa54a3f10)
added a [local Studio preview](https://github.com/MikeHazeJr/open-knowledge/blob/b8ac1d4d782ee88b230a4056358844aaa54a3f10/studio/README.md) under `studio/` only.
At that checkpoint the preview applied two proposed reader changes in memory.
The proposal passed `git apply --check` without changing `reader/app.mjs` or
`reader/entry.mjs`. The ordinary reader ran without Studio.
Its catalog and all four text pages matched
the preview byte for byte. Both script hashes verified. The guest builder
refused the bilingual draft.

- [Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52339467214)
  covered the 83 shared tests. Separate integration review passed 19 Node tests,
  seven fixture and snapshot checks, seven [Atlas journeys](../../studio/tests/test_atlas.py)
  and three standalone browser checks. The [lane record](../../studio/GOALS.md)
  reports 196 cold routes and 392 later reads after partial import or clearing.
- With storage refused, both languages kept the exact word on return.
  Clearing filtered history left bookmarks intact. A later visit could be
  resumed. Cancelling a project returned focus. A failed dialog left
  the guest project readable. A second tab's erasure paused recording.
  Invalid imports left both exports intact.
- M5 remains open at zero earned WP. Verify the integrated reader on actual
  devices with assistive technology and qualified language and privacy review.
  Keep history and browser persistence separate and opt-in.

### Workshop history correction

[ac4a355](https://github.com/MikeHazeJr/open-knowledge/commit/ac4a355369572a78cf21fcaed85b3161dadd5c14)
landed in [d76f2b5](https://github.com/MikeHazeJr/open-knowledge/commit/d76f2b59e5687ee24195ac1b1a7431bc08bf629d).
[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52341653031)
passed all 83 shared tests. The integrated workshop passed 20 Node tests.
Chromium 151 and WebKit 26.5 each passed both [offline journeys](../../activities/tests/check_switch.py)
in English and Brazilian Portuguese. At 320 CSS pixels with normal and doubled
text, Back and Forward kept the language, both trials, passage and visible focus.
Tab reached the length control. Neither journey accessed learner storage.

M6 independently verified 28 of 28 workshop checkpoints in both engines,
up from 12 in WebKit. All six workshop findings cleared. The pt-BR reader
still overflowed by 9 CSS pixels in WebKit at that revision.
M4 remains open at zero earned WP.

### Combined offline inspection

[6cebda7](https://github.com/MikeHazeJr/open-knowledge/commit/6cebda7ae2bcb859562113cf8656e7ae9ea5ef68)
landed in [e46bc89](https://github.com/MikeHazeJr/open-knowledge/commit/e46bc89f1eda340d586728549a3e881dbbf14ed5).
[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52350778512)
passed 83 shared tests. Chromium 151 and 156 each passed the six
[focused checks](../../accessibility/test_offline_media.py) and the
[combined inspection](../../offline/edition-checks.md).
On both Atlas openings Chromium 151 initially reported online and 156 reported offline.
Both blocked real loopback requests and confirmed offline status before interaction.
An extra check rejected an online activity. That check and the WebKit run
each timed out once during concurrent navigation and finished separately
with unchanged limits.

Before the M2 update, WebKit 26.5 exited **1** with two findings at 320 CSS pixels.
In pt-BR, `learning-object:two-checks/predict` and
`learning-object:seedling-stages/compare/folha` each overflowed by 9 pixels.
Both models retained their settings. In all three completed reports,
the four workshop returns restored the fragment, target and visible focus.

All three reports matched on 38 reading views, 158 source comparisons,
658 data rows, 16 caption and transcript pairs and a reproducible text ZIP
with 2,328 links. The guest builder refused the draft. Media with pending
rights stayed outside the archive. Direct files, physical devices, assistive
technology and qualified reviews remain unverified. M2 and M6 remain open at zero WP.

### Reader, string workshop and standalone captions

M2 [161b756](https://github.com/MikeHazeJr/open-knowledge/commit/161b756a7a5e7ffb711b0aad7a27dd309cd0762c)
landed in [822dcaf](https://github.com/MikeHazeJr/open-knowledge/commit/822dcaf230f8cd1f8c4e47a3169240537d744965).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52352562064)
passed 83 shared tests. All 17 focused checks passed. The corrected M6
`check_atlas` measured **zero overflow** on both earlier routes in English
and pt-BR in WebKit 26.5 and Chromium 151 and 156. Keyboard map focus and
the language selector stayed visible with enlarged text.

The [fixed draft inspection](../../reader/WORKSHOP.md) linked the story to
the model. Doubling the vibrating length from 0.5 m to 1 m at fixed tension,
linear density and mode changed 100 Hz to 50 Hz. Switching to Portuguese,
returning to the exact word and going Forward preserved the result.
The live and script-free tables matched all 320 settings per language.
The ordinary guest builder continued to reject the pilot.

M4 [95d223b](https://github.com/MikeHazeJr/open-knowledge/commit/95d223bda9ed366e1f2724f9afc52b9aa70f1e70)
landed in [62c3cb1](https://github.com/MikeHazeJr/open-knowledge/commit/62c3cb176b8e63cca90d65c0805802476b270ae8).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52353483182)
passed 83 shared tests. Four standalone Chromium checks and two WebKit
history checks passed. Both models hide the diagram legend in text mode,
keeping descriptions, tables, chapter captions and transcripts available.
These draft corrections earn no additional WP.

### Studio in the standard reader

M6 independently approved [80b2553](https://github.com/MikeHazeJr/open-knowledge/commit/80b2553abe715663f09047be2f32f48bdbe32b10)
for technical integration. [fb3d29b](https://github.com/MikeHazeJr/open-knowledge/commit/fb3d29bcf51097acb0c5aa8a574c73842b00f067)
keeps the lightweight build and adds [`--studio`](../../reader/README.md).
[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52359603432)
passed all 83 shared tests.
Recording visits and saving a browser copy are separate choices, both off
by default. Visited and Saved help find a passage again. Neither counts as
mastery or changes access.

The [component checks](../../studio/GOALS.md) passed
19 Node, 12 Studio–reader and two reader tests, including 196 cold routes
with storage refused and 392 reads after partial import or clearing.
Independent review repeated 11 Studio–reader tests, all 196 cold routes
and a sample of 16 later reads. Chromium 151 and WebKit 26.5 kept the
same passage, language and visible focus in English and Brazilian Portuguese
on guest entry, Resume and reopening after erasure. The bookmark survived.
Draft and incomplete catalogs remained ineligible for publication.
M5 remains open at zero WP pending privacy, language, device and accessibility review.

### Optional string references

M7 [ae5778b](https://github.com/MikeHazeJr/open-knowledge/commit/ae5778b14863bd4e9bbed4ea325d913b8d1a3d33)
landed in [4f9ad4a](https://github.com/MikeHazeJr/open-knowledge/commit/4f9ad4ad8d828a16cca2d1b050fa817034d81e4d)
after independent technical review. The [inspection](../../authoring/REFERENCES.md)
adds UFMG and OpenStax cards only to a temporary journal. The pilot files
and inventory stayed byte-identical. All 206 links, including the four
UNSW evidence links, remained unchanged.

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52360684839)
passed 83 shared tests. Five reference, two Atlas and two guide checks
passed separately on the combined tree.
Chromium returned to the exact term in both languages. Guest and offline
builds rejected the draft. Both cards are citation-only and support no claims.
Item rights and qualified review remain open. M7 earns no additional WP.

### Live enlargement in the reader

M2 [d171722](https://github.com/MikeHazeJr/open-knowledge/commit/d171722c162471781809e909108c5e6c14ce77a5)
landed in [3018822](https://github.com/MikeHazeJr/open-knowledge/commit/3018822ccda4432491e95a6e2f424c34c88b5335).
Only the [emulated focus finding](https://github.com/MikeHazeJr/open-knowledge/blob/7c1064e45a24ec35a83b8fe619699646b7610e8a/qualification/README.md#private-route-rehearsal-and-open-focus-finding-for-m2)
is closed. At 390 × 844 with touch emulation, doubling text mid-passage
had moved the Portuguese term’s top from 24 to 2,740 CSS pixels. Independent
review measured the whole term at 684–796 px in WebKit 26.5 after the fix.

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52363472581)
passed all 83 shared tests.
All 16 [enlargement checks](../../reader/tests/check_enlargement.py) passed
on the combined revision across WebKit and Chromium 151, in the private
workshop and the Studio example. Focus stayed on the same element without
changing the route or recording another visit. Scrolling away was respected.
The [Resume check](../../studio/tests/test_atlas.py) preserved the passage
and bookmark after clearing history in both languages. Chromium started
offline. WebKit rejected the in-memory navigation before load when started
offline. Its check passed with offline status confirmed after document load
and before interaction. M2 remains open at zero WP.

### Moved pilot and string workshop

M6 [7784647](https://github.com/MikeHazeJr/open-knowledge/commit/77846477bd2ec9d5eeb512a78d63e1ac0d865bbd)
landed in [5d9a0af](https://github.com/MikeHazeJr/open-knowledge/commit/5d9a0af6f41eb2c5a31ec0a6228a10b809b54a1f).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52370913033)
passed 83 shared tests. All 19 focused checks passed. The [private inspection](../../offline/edition-checks.md)
rebuilt the 384,086-byte pilot text ZIP byte for byte and checked 6,872 links.
The 11-file temporary copy paired catalog revision 5 with the pinned workshop
at 13 addresses per language. Media stayed out of the ZIP. Both ordinary
builders refused the draft.

Integration reproduced the Chromium 151 journeys from cold and loaded
contexts. The independent review also covered 156. Version 151 needed
the offline transition before interaction.
Both languages retained the 50 Hz trial and focus through returns with zero
storage attempts. A fresh start restored 100 Hz. The script-free pages matched
640 calculated rows and eight caption and transcript pairs.
In the independent review WebKit 26.5 failed before its first cold response.
Loaded pages worked offline
but the linked offline return remains unverified. Managed policy blocked the
direct-file probe in the original check. Integration did not repeat it.

### Editorial and qualification planning

M3 [188f40e](https://github.com/MikeHazeJr/open-knowledge/commit/188f40ed220f530fb2b0ecf63272d4afd7a6cbef)
landed in [715d439](https://github.com/MikeHazeJr/open-knowledge/commit/715d439c20fd79087a816fbcb515a025bb5a911a).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52371166116)
passed 83 shared tests. Five [packet checks](../../content/pilot/review-packet/README.md)
passed and 992 local links resolved. The index maps 163 targets in two
languages to 730 planned checks. Ten safety targets need specialists in
both languages. Original rights and 45 source-use decisions remain open.
The packet records no approvals and leaves the pilot and inventory unchanged.

M9 [7c1064e](https://github.com/MikeHazeJr/open-knowledge/commit/7c1064e45a24ec35a83b8fe619699646b7610e8a)
landed in [1e22768](https://github.com/MikeHazeJr/open-knowledge/commit/1e22768767fa9b52f9524c484b61ca9ade649fa5).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52371347972)
passed 83 shared tests.
The [plan validator](../../qualification/README.md) checked 36 case definitions
and separate touch and VoiceOver instructions. All cases remain open.
These technical and planning checkpoints earn no additional WP.

### Local archive recovery

M6 [a87e74f](https://github.com/MikeHazeJr/open-knowledge/commit/a87e74f47ee9a63098b6684c87c58eeb2f98f89b)
landed in [7520d4e](https://github.com/MikeHazeJr/open-knowledge/commit/7520d4e0f8e2c23c14037756f93f3a731dded72d).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52376824671)
passed 83 shared tests. Twelve [offline and recovery checks](../../offline/edition-checks.md)
passed. The pilot and synthetic update each retained 620 addresses and
6,872 local links. A truncated ZIP, wrong revision, mixed copy and simulated
full disk left the prior edition intact. The separate fictional exports
stayed unchanged. `verify-copy` checked the generated files after a move.
Chromium saved an in-memory ZIP by keyboard. The guest reader and offline
builder refused both drafts.

### Studio with the string workshop

M5 [a33f1ff](https://github.com/MikeHazeJr/open-knowledge/commit/a33f1ffa1d5923162645b488cfa1331f263b47da)
landed in [f5b0a75](https://github.com/MikeHazeJr/open-knowledge/commit/f5b0a75541297282357e60595f4bf03b98290671).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52377654098)
passed 83 shared tests. The [private seven-file build](../../reader/WORKSHOP.md)
passed four combined tests in Chromium 151 and eight enlargement checks
across Chromium 151 and WebKit 26.5. WebKit used its headless WPE runner
and went offline after loading. Both languages kept the 50 Hz trial
through language changes, Studio and passage returns. Reload restored
100 Hz. Recording started off. After opt-in, Resume found the concept and
clearing history preserved the term bookmark. Trial settings stayed out
of the export. These draft inspections earn no additional WP.

### First search in Atlas

M2 [d6d679a](https://github.com/MikeHazeJr/open-knowledge/commit/d6d679a284cf37357935223534d10eccc88831ff)
landed in [1813ffa](https://github.com/MikeHazeJr/open-knowledge/commit/1813ffa22f2d9f9013c77f5842132970a1a62e4d).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52379430645)
passed 83 shared tests. Search still builds its index on demand. It now
reuses spellings within each language and prepares each query part once
per indexed language. Query spellings are local to one lookup.

The independent review matched 7,399 complete result lists, including
4,778 direct lookups. On the integrated tree, 1,843 pilot result lists and
52 rendered suggestion lists matched the previous search. The latter
covered both languages and both draft sizes with storage refused. Seven
reader checks passed, including accent distinctions, keyboard return,
source filters and refusal of the draft by the guest builder.

The [paired check](../../reader/tests/check_search.py) compares the
[previous search](https://github.com/MikeHazeJr/open-knowledge/blob/ebdc7b8487d4541367eb389bd2141be98a8957be/reader/search.mjs)
with the new module in otherwise identical pages. It measures the first
keystroke in “dry mass” or “massa seca” through two animation frames.
Each group discards a warm-up pair and alternates build order. Times below
are medians in milliseconds, before → after. The 508-record fixture was
used only for inspection.

| Records · concepts | Language | First input, independent Chromium 156 | First input, Chromium 151 rerun | Page ready, rerun | Repeat input, rerun |
| --- | --- | ---: | ---: | ---: | ---: |
| 162 · 47 | en | 66.1 → 31.4 | 221.8 → 183.3 | 940.8 → 1143.2 | 68.2 → 68.8 |
| 162 · 47 | pt-BR | 66.9 → 60.4 | 380.0 → 142.6 | 1439.7 → 1211.1 | 14.2 → 103.3 |
| 508 · 122 | en | 107.1 → 54.7 | 847.9 → 586.9 | 2511.8 → 2073.5 | 30.3 → 83.8 |
| 508 · 122 | pt-BR | 102.6 → 64.0 | 932.8 → 559.1 | 1923.6 → 1943.3 | 140.2 → 24.6 |

First input improved in 20 of 24 independent pairs (six per group).
The original commit contains the harness without timing results. The
Chromium 151 columns report a fresh run of `d6d679a` with four pairs per
group. First input improved in 12 of 16 pairs and repeat input in 7 of 16.
One optimized pt-BR pilot input took 1,947.6 ms. Compare builds within
each run, as conditions and browser versions differ. Cold readiness varied
and a later independent check found no consistent delay. These small
samples establish neither startup parity nor performance on a physical
device. The drafts remain unpublished. M2 stays open at zero WP.

### Studio import after offline recovery

M5 [4465f03](https://github.com/MikeHazeJr/open-knowledge/commit/4465f03ae0a25c1238b1d4f8c1fc3116de5a94bb)
landed in [18fe2c2](https://github.com/MikeHazeJr/open-knowledge/commit/18fe2c27c0ea075fadeb6341f1c4e0fafb105ffb).
[CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52382281247)
passed 83 shared tests. The merge adds a regression test and its evidence
note only. The separate [Studio recovery test](../../studio/tests/test_recovery.py)
passed all four cases on the merged tree in offline Chromium 151. Independent
technical review also passed on Chromium 156 at the candidate revision.

After an interrupted update, the prior copy stayed intact. The test paired
a separately restored revision 5 with the matching workshop in memory.
Synthetic revision 6 stayed text only. The test imported two fictional
JSON and Markdown pairs in both English and Brazilian Portuguese with
storage refused. Import left recording paused and retained the exported
history preference. Bookmarks and Resume restored focus at the exact
addresses in the selected language. Both files re-exported byte for byte.
The note kept the 50 Hz observation while a fresh trial started at 100 Hz.
The restored text link opened at the same term. The guest reader and
offline builder refused both drafts. M5 remains open at zero WP.

### Optional cultural library planning

After independent technical review, [8161dc9](https://github.com/MikeHazeJr/open-knowledge/commit/8161dc90b25622e1dd35026fa032fcaf402b02f6)
landed in [52ae63a](https://github.com/MikeHazeJr/open-knowledge/commit/52ae63a72f7458955eb3e08d74a7e5afb55dad8b).
The [M7 plan](../../authoring/culture/README.md) proposes five links to
specific editions or objects. It adds no works, media or translated editions.
The pilot export retained its digest, 162 records, 206 links and 45 sources.

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52405106803)
passed 83 shared tests. Six planning checks and nine library tests passed
locally. All five draft passage links resolved in English and Brazilian
Portuguese without fallback. Nine command-line checks refused the proposal
file across catalog validation, reading, lookup, export, guest and offline
builds. None produced an edition or catalog.

Direct requests for three Library of Congress records returned HTTP 403
during research. Only indexed notices were available for those records.
Live citation checks, independent language and accessibility review, and
rights decisions for each proposed use in the US and Brazil remain open.
Other territories are unassessed. Distribution remains blocked.
M7 earns no points. The total remains 18 of 220 provisional WP.

### Curriculum inventory revision 3

[11756ef](https://github.com/MikeHazeJr/open-knowledge/commit/11756ef4023d5f81fce3246ad1a6b8512134bcb5)
landed in [34acc6a](https://github.com/MikeHazeJr/open-knowledge/commit/34acc6acefc0d8ae6c51078b595f4cd3e1fa2c29)
after independent technical review. The [map](../curriculum.md) keeps all
ten subject families. Subdomains grew from 47 to 69, topic groups from
28 to 34 and clusters from 63 to 91. All 63 original pairs of links
remain, with 81 new pairs. The [quantum paths](../curriculum.md#quantum-paths)
are optional. Stellar fusion and hypothetical civil power generation have
separate safety reviews pending. Neither proposal includes operating procedures.

The [inventory](../coverage.md) preserved all 780 prior slots and their
15 draft evidence entries. Each language gained 255 planned slots,
85 at each depth. The two reports below use different catalogs.
The separate compiler comparison contributes no credit to the default report.

| Coverage report | Planned before | Planned now | Drafts unchanged | Reviewed | Published |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default example | 765 | 1,275 | 15 | 0 | 0 |
| Independent check of unmerged drafts | 616 | 1,126 | 164 | 0 | 0 |

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52408478880)
passed 84 shared tests. A focused run passed nine of those inventory tests
and three checks for the example, pilot and authoring tool. The inspection
plans resolved 15 example and 58 pilot entries without fallback. The guest
reader and offline builder refused both unpublished catalogs. The new
bilingual planning labels still require qualified review. No M8 material
entered the catalog. Earned credit remains 18 of 220 provisional WP.

### Motion studies for private inspection

[5fa119a](https://github.com/MikeHazeJr/open-knowledge/commit/5fa119a911ca2b4a4004a6d6e71a1fd883579c5e)
landed in [97d32b7](https://github.com/MikeHazeJr/open-knowledge/commit/97d32b73f89da432f752726d02d76c0959124f3a)
after independent technical review. The [motion workshop](../../activities/MOTION.md)
compares steady and eased animation timing and models a mechanical bird.
At 3 seconds the two positions were 11 m and 12.125 m. At 30° and 150°
the bird was 2 cm right of centre while its pin was at different heights.
Each language has 18 readings. At a width of 320 CSS pixels in Chromium,
all four direct model links and all eight returns from pilot passages kept
the selected language, exact fragment and visible focus with storage refused.

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52412031579)
passed 84 shared tests. Locally, all 26 Node tests passed. Chromium 151
and WebKit 26.5 each passed seven motion checks and two existing workshop
checks. Chromium opened the motion studies offline. WebKit loaded the
local copy before switching offline. Both engines passed checks for keyboard
and emulated touch input, independent resets, focus after switching languages,
reduced motion and script-free tables. The guest reader and offline packer
rejected the draft pilot without producing files.

The studies remain separate from the reader. The motion studies section of
the [asset record](../../activities/ASSETS.md) lists the original illustrations
and draft translations. Language, subject and rights reviews remain open.
Physical devices, assistive technology and consented learner checks remain
open. M4 earns no points. The total remains 18 of 220 provisional WP.

## Integration checkpoints on 2026-12-29

### Subject and pathway discovery

After independent technical review, [ce96d91](https://github.com/MikeHazeJr/open-knowledge/commit/ce96d9168770e5d18dabd1de07f35b6071f6415e)
landed in [c3ae9ec](https://github.com/MikeHazeJr/open-knowledge/commit/c3ae9ecba17ce3e19db02d1e30ea1be342865a65).
The [Atlas](../../reader/DISCOVERY.md) offers all three pathways on the
home page. Subject pages link directly to a deeper explanation, the map
and its linear list. With the pinned draft, 8 subjects contain entries
and 2 are marked planned. The 162 records include 47 concepts and 45
sources. The separate revision 3 inventory still counts 1,275 planned
slots and 15 drafts, with none reviewed or published.

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52421307760)
passed 84 shared tests. Locally, Chromium 151 and WebKit 26.5 each
passed eight discovery checks. Chromium passed seven paired string
workshop tests and one embedded activity check. The 640 model comparisons
across both languages matched the live and script-free tables.

With other browser checks running, the standalone workshop exceeded
the 12-second page load limit once in Chromium and three times in WebKit.
Those timeouts preceded interaction. In separate runs with the original
limit, both engines passed the two standalone workshop tests.

All 1,843 search result lists matched the reference, including 620 direct
addresses per language. The private build preserved the pilot export and
all 13 string workshop returns per language. All 4,472 local links in
the five HTML documents resolved. The guest reader and offline packer
refused the draft without writing an edition. These checks exclude the
separate motion studies and proposed cultural library.

From the Atlas home page, the music pathway led to the deeper harmonic
series passage in three activations, down from six. In Chromium, five
native Back actions restored the originating links in each language.
Doubling the string length from 0.5 m to 1 m changed 100 Hz to 50 Hz.
Switching languages preserved the trial. Returning restored focus to
the same passage. Each walk used one document with storage refused.

An independent comparison used four pairs per configuration and found
visible focus at 320 checkpoints. Median WebKit time for the shorter route
went from 1,596 to 1,233 ms on desktop and from 1,301 to 984 ms with
touch emulation.
First opening was modestly slower. Switching languages on WebKit desktop
took 888 ms, up from 729 ms. The [original eight-pair measurements](../../reader/DISCOVERY.md)
also show slower individual transitions. These small local samples cannot
establish device performance or an overall speed improvement.

M2 remains open. Qualified language, subject and rights review, physical
devices, assistive technology and consented learner checks are pending.
No credit change. The total remains 18 of 220 provisional WP.

### Private cultural library inspection

After independent technical review, [c4254ff](https://github.com/MikeHazeJr/open-knowledge/commit/c4254ff1d6e29bae583a5fda6ac9b0a04cae545c)
and its follow-up [513482b](https://github.com/MikeHazeJr/open-knowledge/commit/513482be37a1220a85b1b04ac4ca56da90646ff6)
landed in [3140f82](https://github.com/MikeHazeJr/open-knowledge/commit/3140f823ae2b83efa6f94fbc49e4bcfc660befdb).
The [inspection command](../../authoring/culture/README.md) created one
89,044-byte HTML file with owner-only permissions outside the checkout.
It includes the five link proposals, original decorative graphics and
ten localized pilot excerpts. The Atlas has no shelf entry. The build
includes no archived works, recordings or translated editions. The CLI
and both browser checks produced the same file digest (SHA-256)
`73afa43c0230afa5ec148abb75dfce1a9a44b4e3d046f08c342a3fa920f57d69`.

[Hosted verification](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52424721060)
passed 84 shared tests. Ten cultural checks and nine tests of the
reference library passed locally. The five records kept the exact edition,
evidence and policy URLs in each language. All 30 link placements matched the
pinned plan. The guest reader and offline packer refused the plan, notes
and generated HTML without producing an edition. The inspection command
refused to overwrite a file or write inside the checkout.

Chromium 151 and WebKit 26.5 passed the keyboard, touch and script-free
checks. At 320 CSS pixels, the English search hint used 92 of 244 pixels.
The Portuguese hint used 126 in Chromium and 121 in WebKit. Both retained
the full accessible name. All 130 earlier labels were unchanged.

After loading the private file from memory, both engines went offline
with storage refused. Searching for `referencial`, opening the work and
its draft concept, changing languages and returning restored focus to
the selected work in the filtered list. Each walk requested one document.
Cold offline loading, direct file opening and Atlas integration remain
untested for this shelf.

Three Library of Congress notices still rely on indexed records after
HTTP 403 responses. No archive was contacted during integration. Live
citations, item rights in the US and Brazil, qualified editorial and
language review, accessible alternatives, assistive technology and device
checks remain open. Other territories remain unassessed. Distribution
stays blocked. M7 earns no points. The total remains 18 of 220 provisional WP.

### Remaining integration checks

- Check cold WebKit startup and linked offline returns. Verify direct files
  where authorized. Repeat live enlargement on physical Safari with system
  text settings and VoiceOver.
- Verify a hosted URL download and local extraction on a device with
  limited storage. Check size, language coverage, interruptions and recovery
  with an authorized package. Repeat Studio import through the device’s
  file picker. The automated check used a local Blob and in-memory pages.
- Keep technical checks separate from qualified language, subject and safety
  review, item permissions, real-device and assistive-technology checks and
  a consented learner study. M8 drafts remain outside this integration.

## Open for the user

- Credentials for qualified subject and language reviewers, and consent for a future learner pilot. No reviewer appointments or trials in M1.
- Separate software and content licenses, permission to distribute, domain, independent hosting and long-term release channel. These remain open.
- Re-estimate after contract and pilot evidence. Planned curriculum growth continues independently of release numbering.

## Procedure

Use the [project agreements](PROJECT.md), the [verification guide](../verification.md)
and each goal’s evidence. Only an independent reviewer can approve a pushed
candidate. The four sub-goals carry M1's provisional points. G1 checks that
they work together. G1 passed. Use the [integration record](../integration.md#file-ownership)
for the common base and the M2–M7 ownership boundaries. The
[shared checks](../integration.md#shared-acceptance-checks) apply when those
lanes come together.

For future goal reviews, attach [lesson and simulation evidence](PROJECT.md#acceptance-evidence-after-m1)
to each affected candidate revision. The M1 approvals and earned points remain unchanged.
