# M9 qualification plan

**All M9 cases are open.** Planning snapshot
[822dcaf230f8cd1f8c4e47a3169240537d744965](https://github.com/MikeHazeJr/open-knowledge/commit/822dcaf230f8cd1f8c4e47a3169240537d744965).
The [roadmap](../MILESTONES.md) and [goal ledger](../docs/goals/INDEX.md)
remain authoritative. This plan awards no points and grants no permission to
recruit, collect data, distribute drafts or launch.

## First run

1. Freeze one private build that includes both Studio and the paired
   lesson in the regular reader. Record its exact commit and package digest, then
   start with the [physical iPhone route](matrix.md#iphone-first).
   A separate example, a proposed hook or a missing control leaves the case open.
2. Run the [combined checks](matrix.md) on that same build. Before any learner
   session, obtain the separate permissions in the [pilot plan](pilot.md).
   Formal M9 qualification requires M1–M8 acceptance, including M3 qualified
   editorial review and verified M8 paths across all ten families.
3. From the repository root, check the plan or print one linear iPhone guide.
   These commands read local files only. They never run a trial or record results.

```sh
python3 -m qualification.check
python3 -m qualification.check --iphone touch
python3 -m qualification.check --iphone voiceover
```

## Evidence to keep privately

Copy one blank receipt per technical case, revision, language, environment
and input method. Use actual build values, even if the plan names older ones.

```text
Case ___   Date ___   Full commit ___   Build digest ___
Catalog ___   Record and revision ___   Assets and versions ___
Entry path ___   Selected language ___   Rendered language ___
Device and OS ___   Browser version ___   AT version or off ___   Voice ___
Input ___   Viewport ___   Text scale ___   Motion and contrast ___
Connection ___   Storage ___   Visit history ___   Browser history ___
Steps ___   Expected ___   Observed ___   Outcome ___   Severity ___
Responsible role ___   Correction ___   Retest receipt ___
```

Use **open** for missing prerequisites, **blocked** when execution cannot
finish, **fail** for an observed mismatch and **pass** only with direct evidence.
Preserve initial failures and retries separately. Repeat affected cases after
any change and rerun the full release checks on the final combined bytes.
Keep consent, personal details, recordings, private exports and raw reports
out of the repository and release. Publish only approved, disclosure-safe summaries.

## Automated evidence at the planning snapshot

Local checks on 2026-12-28 used Python 3.12.14, the [CI lock](../requirements-ci.txt),
Playwright 1.62.0 and Node 24.22.3. Reproduce from the snapshot in a clean
checkout. Use fresh private directories for outputs. Each row covers only
its stated build and fixture.

| Entry and scope | Observed result |
| --- | --- |
| `python3 -m reader.workshop NEW_DIRECTORY` twice, pilot catalog revision 5 | Six identical files per build. Entry SHA-256 `a03603294d369ae4517e3e0619edb8ff86ab9af4ee6907723509b536d0831939`. The ordinary `python3 -m reader --catalog content/pilot NEW_DIRECTORY` refused the draft with exit 2 and no output directory. |
| `CHROMIUM_PATH="" python3 -m unittest -v reader.tests.check_workshop` | Chromium 151.0.7922.34 passed [seven tests](../reader/tests/check_workshop.py) in memory, including the nested return, touch emulation, switching, reset, denied storage, script-free links and the 320 string settings per language. |
| `python3 -m accessibility.check_offline_media --preview --browser webkit` | WebKit 26.5 passed the [separate seedling and workshop diagnostic](../offline/edition-checks.md). Both formerly overflowing pt-BR routes measured 0 px excess at 320 px. The 38 reading views used restored bytes in memory. Offline state was confirmed before interaction. Direct files were untested. |
| `python3 -m studio.atlas --hooks` and `git apply --check` on its output | The proposal applied cleanly in a dry run. The [earlier Studio receipt](../docs/goals/INDEX.md#studio-in-the-atlas-example) covers [b8ac1d4](https://github.com/MikeHazeJr/open-knowledge/commit/b8ac1d4d782ee88b230a4056358844aaa54a3f10) and an example host only. |
| `python3 -m authoring coverage --catalog content/pilot --require-complete` and `python3 -m knowledge coverage --json` | Strict review exited 1. Each language has 163 unreviewed targets despite complete fields. The separate inventory reports 765 planned and 15 draft entries, zero reviewed or published. |

### Private route rehearsal at the planning snapshot

In a separate Playwright rehearsal, Chromium 151 and WebKit 26.5 loaded
the private paired build at 390 × 844 with touch emulation, reduced motion,
storage refused and 200% root text from startup. After the in-memory entry
loaded, both confirmed offline state. I3–I9 through reset took one document
request total per engine. Switching retained 50 Hz, chapter three and its
transcript. Both returns landed on the intended targets. Forward and reopening
kept the trial. Studio was absent.

**Mid-passage enlargement failed at that snapshot.** At the I1 term with default
text, wait for fonts, then set the root font size to 200% without moving
focus. After 1.2 seconds the focused term's top moved from 24 to 2,740 CSS
pixels in WebKit while the document stayed 390 pixels wide. Tab then Shift+Tab
brought it back. Chromium kept it visible at 647 pixels. Repeat I2 on actual
Safari. A CSS override cannot establish iOS text or VoiceOver behavior.

## Later technical checks

The [standard reader](../reader/README.md#include-studio) now offers Studio.
The [paired draft](../reader/WORKSHOP.md) still runs separately. The
[moved pilot inspection](../offline/edition-checks.md#reopen-the-pilot-with-its-string-workshop)
checked that draft in Chromium. In WebKit, loaded pages worked offline,
but cold navigation failed before a response and the linked return remains
unverified. The [enlargement fix](../docs/goals/INDEX.md#live-enlargement-in-the-reader)
passed emulated checks only. The [M3 packet](../content/pilot/review-packet/README.md)
lists the outstanding editorial work. All 36 cases remain open.
