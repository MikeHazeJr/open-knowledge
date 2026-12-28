# From a string story to a trial and back

**Private inspection only.** The original reader follow-up started at
`95c427c8b1843441885dae4faa4749970a82621c` and changed only `reader/`. Its
M2 and M4 goal is an optional detour from the higher-note story or harmonic
series concept into the string model, with the same passage, language and
trial on return. The two accessibility fixes cover keyboard graph traversal
and native selectors at narrow widths.

## Try the draft

Use the project Python setup and Node.js. Run from the repository root
and choose a fresh private directory.

```sh
python3 -m reader.workshop NEW_PRIVATE_DIRECTORY
```

Open `index.html?lang=pt-BR#question:higher-note/change/model` in that
directory using a browser that permits local documents. Keep all six files
together. English is the default. No account, storage, prior steps, quiz
answer or connection to a service is required.

1. On **frequência fundamental**, press Space, Tab and Enter. The reader
   focuses **Por que números inteiros?** in the harmonic series concept.
2. Tab to **Experimente o modelo da corda** and press Enter. The same action
   is available directly below the story passage. The two routes remember
   different return addresses.
3. Keep mode 1, tension 40 N and mass per metre 4 g/m. Change only the
   vibrating length from 0.5 m to 1 m. The ideal model changes from 100 Hz
   and 10 ms to 50 Hz and 20 ms. Compare the highlighted row and the
   description. Switch languages below the table to focus the new result.
4. Return using either link in the workshop. In the nested journey the first
   return focuses the concept depth, and the next focuses the original term.
   Forward revisits the trial in the chosen language. Reset restores the
   model defaults.

A direct bookmark such as `#~workshop/concept:harmonic-series/deeper` also
offers the source return on first load. The URL identifies the source and
the language. A trial belongs to the current document. A new tab or reload
starts with the defaults. Denying the History API leaves the in-page
controls functional, though the address bar can stay at the initial URL.

**Without scripts**, choose a language on the entrance page. A workshop
bookmark offers the matching text links. The text story also links to the
workshop at both records, all six depths and all five inline terms. Native
links keep the source through a language switch. Expand length and tension
to compare the four mass settings, each with a table of four modes.
All 320 combinations per language are available this way. The static copy
does not run a trial or narrate. Its lesson, explanations, chapter captions,
transcript and feedback remain readable.

## How the pairing works

- [The inspection command](workshop.py) accepts one output directory.
  It validates the existing v1 pilot, checks its exact export and the
  lesson, simulation and figure digests, and resolves the source addresses
  with `Reader` in preview mode. The question is revision 2 and the concept
  is revision 1. The original `draft` catalog and pending decisions remain
  intact, including the exact `text/catalog.json` bytes. No schema, binding
  field, alternate catalog parameter or synthetic approval was added.
- [The paired cards](string-cards.mjs) use M4's `labCard`, `controls`,
  `simulationView` and `resultTable`. [The adapter](workshop.mjs) mounts
  `connectLesson` and `connectPlayer` only in this inspection. The same
  session translates the settings, preceding comparison, open disclosures,
  text choice and chapter. Navigation stops playback. Trial values stay out
  of URLs, browser history state and learner stores.
- Selecting text only hides the diagram with its own legend and reveals
  its detailed description. The numerical result, table and chapter captions
  remain. Missing SVG starts in text mode. If the controls cannot start,
  the source and static data links stay available.
- The [ordinary builder](__main__.py) and guest launcher still reject the
  draft. Their compiled script lacks the workshop adapter and lesson.
  The paired script has a separate content security policy digest.
  The fixed inspection passes its adapter separately from the guest
  activity options. This keeps the optional Studio preview's existing
  entry point intact.
  `reader.workshop`, `reader.tryString`, `reader.workshopText`,
  `reader.workshopUnavailable`, `reader.trialLifetime` and `reader.pilotDraft`
  are local UI drafts.
  English and Brazilian Portuguese are the two lesson editions. Other
  requested locales use an explicit preview and fallback notice.

## Include Studio

To inspect the same draft with the ordinary [Studio](../studio/README.md)
in the same document, run these commands in one checkout. Use a fresh
private folder and fictional work only. Keep the seven files together,
including the third-party notices. Do not distribute them.

```sh
npm --prefix studio ci --ignore-scripts --no-audit --no-fund
npm --prefix studio run build
python3 -m reader.workshop --studio NEW_PRIVATE_DIRECTORY
```

1. Open `index.html?lang=en#question:higher-note/change/model` or replace
   `en` with `pt-BR`. In **Studio** or **Ateliê**, history starts off.
   To try it, confirm **Record visits** and bookmark the term. Return
   to the passage. No account or saved browser copy is required.
2. Follow the definition to the concept and change the string length as
   above. Switch languages and try the two returns, then Forward twice.
   Opening Studio here pauses playback. **Return to model** focuses the
   result. Changing the language in Studio also keeps the trial.
3. Open Search, then Studio and **History**. Resume reopens the concept.
   Clear history to remove visits and Resume. The bookmark still opens the
   original term. Recording stays on until paused or the tab data is cleared.
4. **Clear this tab only** removes Studio work and turns recording off.
   It leaves the model alone. Reloading or opening a new tab resets the
   model to 0.5 m and 100 Hz. The model sends no settings or answers to Studio.

With storage refused, Studio works in memory. Only an explicit browser
copy action needs storage. A refused save warns that work remains in the
tab and pauses recording. Browser navigation history is separate. Clearing
Studio leaves the address, browser history and downloaded files alone.
See [privacy and portability](../studio/README.md#privacy-and-portability).
The [combined evidence](../studio/GOALS.md#private-workshop-inspection)
records the base, sizes, checks and limits of this follow-up.

## Verification

```sh
make verify
python3 -m unittest discover -s reader/tests -v
python3 -m unittest -v reader.tests.check_activity reader.tests.check_editions reader.tests.check_pilot reader.tests.check_workshop
python3 -m reader.tests.check_browsers chromium
python3 -m reader.tests.check_browsers firefox
python3 -m reader.tests.check_browsers webkit
node --test activities/tests/*.mjs
```

After building Studio, exercise the [combined inspection](../studio/tests/test_workshop.py)
and the [live text-size checks](tests/check_enlargement.py) separately.

```sh
python3 -m unittest -v studio.tests.test_workshop
python3 -m reader.tests.check_enlargement chromium --studio --workshop
python3 -m reader.tests.check_enlargement webkit --studio --workshop
```

The [workshop checks](tests/check_workshop.py) build through the private
command, exercise keyboard, touch, native history, blocked history, denied
storage, language changes, missing controls and the script-free links.
They compare the selected row for every setting with the static tables and
independently compute wave speed, wavelength, frequency and period to the
displayed precision.

The [map regression](tests/check_pilot.py) follows Tab and Shift+Tab at
320 × 805 CSS pixels with 200% text and increased spacing. Native scrolling
could target the old position before the map moved. The camera now checks
the focused element after panning. Pointer gestures and branch expansion
keep their own positions. The test keeps the 80% visibility check, verifies
full containment and compares each destination with the linear list.

The [cross-browser regression](tests/check_browsers.py) checks both the
passage and the map. Long selections can wrap in WebKit. The full label
and the native control share the same target area. Keyboard focus,
contrast, touch target size and 320 px document width are checked at both
text sizes.

### Measurements

Two builds at `5c4b7c28cc90bfaf43c8f3e7a5397be0960cce9d` produced
identical files. The entry document measured 681,697 bytes, or 168,940
bytes with gzip. The pilot export is 393,212 bytes with SHA-256
`b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0`.
The in-document detour needs no extra request. The text links open
separate local files. These checks use local mirrors. The managed browser
blocked direct `file:` navigation before loading any lesson.

The optional `python3 -m studio.atlas --hooks` check from `dbccf49`
initially rejected the changed guest entry point. After separating the
inspection argument, the check produced the proposed diff and the
resulting example script passed a syntax check. The subsequent
[Studio build](README.md#include-studio) uses the reader's optional observer
directly. This draft workshop continues to run without it.

| Local observation | Result |
| --- | --- |
| All 13 source addresses per language | In Chromium 156, 13 English desktop and 13 Portuguese touch returns restored the exact fragment and focus. Each language kept the same 50 Hz trial with storage refused and one initial document request. |
| Portuguese map at 320 × 805 and enlarged text | Before the fix, only 5.7% of `map-link-0-1` was visible at `~map/question:more-mass/compare`. A separate read-only check of the math draft at `b0757ed` found 16.9% for `map-link-0-2` at `~map/question:mpt-middle/compare`. Both targets became fully visible. No starter data was added. |
| WebKit 26.5 Portuguese passage | The document occupied 329 px by default and 422 px with enlarged text in a 320 px viewport. Both now measure 320 px. The same width held with the M4 example mounted on the two-check and seedling activities. |
| Return with history and storage denied | The 1 m string at 160 N and 1 g/m in mode 4 stayed at 800 Hz and 1.25 ms. Switching from Brazilian Portuguese to English on the passage preserved the trial and changed the displayed decimal separator. |
| Text and data only | In Chromium 156, the Portuguese model at 320 px rendered identically before leaving and after Forward. The open description and table remained visible, with no diagram legend. |

An additional local axe-core 4.10.3 scan covered the concept, workshop,
text-only setting and static tables in each launch language. It reported
no violations across those eight samples. Contrast remained incomplete on
the concept and graphical workshop in both languages. The separate M6
surface checks measured at least 6.6 to 1 for visible header text.
Independent contrast and assistive-technology review are still needed.

## Review handoff

Keep [M3 editorial decisions](../content/pilot/handoff.md) and
[M4 asset revision 1](../activities/ASSETS.md) together in any comparison
with an offline copy. The independent M4 preview still needs its own
text-mode caption correction. Its files and the Studio and offline builds
are outside this change. Recheck the fixed pairing after any input revision.

This is technical evidence only. Subject and language review, rights and
permissions, real devices, assistive technology, local narration and
consented learner evaluation remain open. No release or milestone credit
is asserted.
