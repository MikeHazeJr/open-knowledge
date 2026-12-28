# Private studio design and handoff

The [M1 guest contract](../docs/contract.md) and
[learner API](../knowledge/learner.py) stay independent. The optional studio
consumes public, locally resolved passages after a successful guest read.
A studio failure may affect private work. It cannot make a guest request
ineligible. [The fixture host](preview.mjs) is an inspection tool for the
example. The [Atlas adapter](reader.mjs) connects the notebook to the
ordinary reader when the builder selects `--studio`.

## Atlas integration

[Build both components](README.md#try-studio-inside-the-atlas) from the same
checkout. Atlas owns publication checks, routes, focus and the script-free
alternative. Studio owns the private session, dialogs and exports. The
[reader builder](../reader/__main__.py) embeds the local `guest.js` from
[build.mjs](build.mjs), includes the activity styles, copies the third-party
notices and hashes the complete inline script. No source substitutions are
needed. The small build omits the bundle and its build dependencies.

The [reader](../reader/app.mjs) calls the optional `onReader` after rendering
and mounting the activity, before positioning the last focused control.
[Opening a definition](../reader/entry.mjs) updates its canonical occurrence.
The callback receives `{menu, catalog, target, locale, reason, open, language}`.
An exception leaves the guest page available. The
[fixed private pilot](../reader/WORKSHOP.md#include-studio) can opt into
the same observer at build time. Its catalog retains the draft marker.

- `menu` is the current navigation element. `catalog` resolves the validated
  snapshot. `target` is an entry, depth, occurrence or null. Never
  send a query, answer, filter, private note or browser frame to Studio.
- `visit` marks deliberate entry navigation and opening a definition. Only an
  active opt-in records the target and UTC instant. Cold loads, Back, Forward,
  closing a definition, language changes and repaint use `context`.
  Home, search, maps and missing pages supply no passage to record.
- `open({target, locale})` checks the current language and a canonical
  destination before using Atlas navigation. `language(tag)` switches the
  current passage. Escape closes the dialog and restores its invoker.
  Return to passage restores the exact destination.
- In the private workshop, `target` is null. Two optional callbacks pause
  playback on entry to Studio and focus the result on explicit return.
  Studio cannot bookmark the trial or record it as a visit. Bookmark the
  source term or concept instead. Trial settings and answers remain in
  the current document. Reloading starts the model from its defaults.
- [Integration tests](tests/test_atlas.py) exercise the ordinary CLI with
  the example, a temporary fictional publication and rejected drafts.
  They also check storage refusal, clearing, partial imports, private
  exports and a failed optional startup. Separate human, device, privacy
  and rights reviews remain open.

The menu and the dialog share a single in-memory session. The adapter
indexes public pages on first use. Dismissing the panel removes private
DOM, file controls and resize handlers while keeping saved tab work.
Entering Studio is never consent to open a browser copy. An external
change or erasure pauses saving and recording without rewriting the copy.
Shadow DOM separates styles and control IDs. Any script allowed at the
same origin still needs to be trusted.

## Passage lookup and standalone preview

[The passage adapter](passages.mjs) indexes already validated, resolved
`Reader.read(id, locale)` pages. Each edition supplies complete pages
including their levels, inline `returnTo` anchors, vocabulary, domains,
language metadata, links and details. Keep catalog validation, alias
resolution, editorial eligibility and guest rendering with the reader.
Resolve aliases before notifying the studio. No title, search match or
history item chooses a different meaning for an existing ID.

| Direction | Standalone preview call | Behavior |
| --- | --- | --- |
| Reader to studio | `studio.passage({target, locale, reason: 'context'})` | Acknowledge the current canonical passage and explicit requested edition. Use on initial attachment, focus restoration or language changes. No visit |
| Reader to studio | `studio.passage({target, locale, reason: 'visit'})` | Once after a successful, deliberate passage open. Only a locally enabled session adds a target and UTC instant |
| Studio to reader | `open({target, locale})` | Deliberate activation of a known local destination. Only those two public values cross the boundary |
| Studio to static reader | `readerHref(target, locale)` | Construct a relative edition link from the same canonical passage and edition. No search query, note, timestamp or learner identifier |

These are synchronous local notifications. A host should first finish the
guest action, then invoke the optional callback without depending on its
result. A false return indicates an unavailable studio action. An asynchronous
reader can dispatch its route and call `passage` only on success. Avoid
recording failed attempts, preview renders or every reflow. The fixture
chooses a passage inside the studio, with the independent M1 guest reader
available as an ordinary link even if studio script execution fails. Visits
to the separate M1 file do not feed back to the studio.

A stored target may refer to an uninstalled module. Keep it visible,
searchable and exportable. Show the missing ID and a local check for
installed editions. The owner chooses any switch explicitly. Never send
a private list to a service for resolution or silently resume somewhere else.
M2 owns native Back, exact term focus, network/list camera and scroll
context. A language change preserves the selected target, query, filters
and requested edition in this tab. A bookmark opens in the current edition.
Learner v1 carries no per-visit language or persistent view state.

## Activity boundary for M4

The [activity callback](../activities/INTEGRATION.md) takes a project target
and an exact source passage. A host can omit it for ordinary reading or
pass back the studio's decision. M4 requests the guest route on refusal.

```js
function onProject(target, { returnTo }) {
  return studio?.onProject(target, { returnTo }) ?? false
}
```

The studio binds its current edition internally. It accepts an installed
project only if its `details.uses` includes the current source object's
canonical ID, and `returnTo` names the exact current passage. The sample
`project:leaf-story` works from either `learning-object:two-notes/reason`
or `learning-object:two-checks/predict`. Opening shows a private draft with
both links and optional hints. Cancelling restores the invoking control.
Only an explicit save adds a notebook project. The host must retain an
ordinary guest route when the callback is absent or declines.

The separate studio action for evidence reads the localized criterion of
`skill:bound-an-event` from the edition. Its input is blank. It accepts
no exercise answer, completion signal, grade or evaluation from M4.
A saved demonstration requires a deliberate explanation, application or
creation, an explicit criterion and visible learner-supplied evidence.
Evidence is self-supplied and unverified. Quality and understanding cannot
be inferred from text being present. Neither a visit nor a reflection
creates a demonstration. No action unlocks or restricts content.

## Combined inspection

The [temporary host](tests/combined.mjs) resolves the same example with
M2's `atlasCatalog`. A deliberate open uses `view.read`, then M2's
`attachActivity` for a learning object, with M4's `mountActivity` and
the studio's `onProject`. Only after that does the host notify the studio
of the canonical visit. It never passes a session to either component.
When the studio changes the language, this host resolves the same
canonical passage again, updates the offline link and remounts the
activity in the selected edition. It sends no extra visit and does
not transfer an activity answer between editions.

The [browser test](tests/test_combined.py) builds the unchanged Atlas and
separately saves, verifies and restores the [M6 edition](../offline/package.py).
Both open the exact passage in separate tabs without an opener. The test
compares their catalog bytes with the studio example and checks that a
fictional project title stays in the notebook. All three builds stay local.
This isolated host remains available for interface tests. The
[ordinary Atlas build](../reader/README.md#include-studio) includes Studio
when built with `--studio`. The [reader tests](tests/test_atlas.py) exercise
that build directly. The standalone studio still links to the M1 inspection copy.

## Private files and recovery

[The session](session.mjs) starts in memory with no storage read, no
automatic import and no live recording. A separate local opt-in can
attach a browser copy. There is one unencrypted copy per origin and
browser profile under `open-knowledge.studio.preview`. It stores the two
text files as a pair in a single browser write. This is a local storage
detail. It never enters a catalog or a shared contract.

- [Learner JSON](learner.mjs) uses the original schema compiled by Ajv
  Draft 2020-12, followed by the reference's UTC, Unicode and visible-text
  checks. The local build compiles the Python reader's visible characters
  into a regular expression. Browsers with newer Unicode tables could
  otherwise accept an evidence field that the reader considers empty.
  Reject invalid UTF-8 and duplicate JSON keys. Preserve ordering
  and spelling and export compact sorted JSON with a final LF. Preserve
  the file's `recordHistory` preference on a lossless round trip. A new
  live opt-in is still required after import, opening a copy or detachment.
- [Notebook Markdown](notebook.mjs) keeps personal work separate from
  learner events. Each local page has a kind heading, named sections and
  indented literal values. Titles, times, references, notes, questions,
  hypotheses, sources, artifact descriptions and project choices are plain
  text. Keep the section names and order for re-import. The importer reads
  this editor's output, including LF or CRLF line endings. It is not a
  general Markdown importer. External files stay with the owner. No URL or
  embedded markup in private text is executed, rendered as HTML or fetched.
- Import validates the selected file before confirmation and changes
  only that component. Opening an existing browser copy validates both
  parts first. A malformed copy can be downloaded for manual recovery or
  removed while preserving tab work. A raw recovery download may itself
  contain damaged data and must be protected like any other private copy.
- Writes compare against the last observed browser value, write once and
  check the result. On denial, quota failure or an observed conflicting
  change, stop saving, pause live recording and keep tab work available
  for export. Older durable data may remain. This is a single-editor
  preview. No concurrency lock, transaction across tabs or merge is
  claimed.
- Delete individual entries, forget a passage and its descendants or clear
  visits alone. The full erase resets tab work and checks removal of only
  the studio key. It warns if browser removal cannot be confirmed.
  Other tabs, browser navigation history and downloads are independent.
  This is no guarantee of secure disk erasure. No analytics, remote sync,
  public sharing or browser-profile isolation within one profile exists.

## Contract decision

No shared shape change is requested. The
[compatibility probes](tests/test_snapshot.py) show that v1 rejects an
extra `projects` array or a `locale` on a visit. The editor keeps
documents outside that file and uses the active reader language for
navigation. It never stores Markdown as a reflection or evidence. If
cross-application notebook exchange later requires a new format, take
the probes and an explicit version proposal to the integration owner.
Preserve the original v1 bytes and independent documents for rollback,
try any migration on a separate copy, validate both directions and agree
on older-reader behavior before switching consumers. No migration runs here.

## Navigation, inclusion and review

The [private search view](find.mjs) joins local labels, vocabulary,
canonical IDs, subject context, private text and local dates. Inline terms
use the selected meaning's domains. Compare normalized search copies and
use a secondary Brazilian Portuguese accentless match only for unaccented
input when no exact-spelling match exists. Newest means recorded last,
including after a clock change. The resume action uses the newest matching
visit regardless of list order. Twelve entries render at a time after
filtering the full set. Dates use the browser's time zone.

Clearing history, forgetting the last passage or deleting the final visit
also clears the hidden search, subject, sort and page position. The next
recorded visit appears with Resume. Cancelling a deletion or leaving any
visits in the history preserves visible filters. Clearing does not change
the recording preference or create a visit.

An on-demand review prompt uses the latest reflection or demonstration
per passage and a chosen interval of 1, 7 or 30 days. There are no timers,
scores, reminders, inferred abilities, obligations or streaks. Optional
next passages use the existing application and association explanations.
The two original decorative diagrams accompany text prompts usable without
the drawings. The local [draft controls](words.mjs) cover English and
Brazilian Portuguese. Spanish and Arabic fixture passages use identified
English controls. M6 owns shared keys and human checks. The integration
owner can propose the actions `studio.choose`, `studio.start`,
`studio.pause`, `studio.erase` and `studio.files` using their existing
wording and the button and dialog contexts in this preview.

## Build boundary

[The fixture generator](fixture.py) validates only the M1 example, keeps
its full catalog and editions together, and supplies a reduced local view
for the studio. The generated files stay ignored. The handwritten SVG
art and interface text are original project drafts. Locked npm packages
are development dependencies. The generated preview keeps local MIT
notices for Ajv, fast-deep-equal and esbuild. The BSD-3-Clause fast-uri
package is a build dependency. The MPL-2.0 axe-core test tool is only
loaded in a disposable test context. No third-party source package,
activity, media, textbook or generated catalog is added to this branch.
Separate review and distribution decisions remain open.
