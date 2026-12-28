# Private studio design and handoff

The [M1 guest contract](../docs/contract.md) and
[learner API](../knowledge/learner.py) stay independent. The optional studio
consumes public, locally resolved passages after a successful guest read.
A studio failure may affect private work. It cannot make a guest request
ineligible. [The fixture host](preview.mjs) is an inspection tool for the
example. The [Atlas adapter](reader.mjs) brings the same interface to a
separate copy of the actual reader. No shared module is changed.

## Atlas integration proposal

Base `95c427c8b1843441885dae4faa4749970a82621c`. The normal Atlas owns
eligibility, rendering, routes, browser history and the text alternative.
Studio owns the opt-in session, dialog and downloads. No private route,
new field, account, backend or public posting is needed.

After the [local build](README.md#try-studio-inside-the-atlas), inspect
the two proposed reader changes from the repository root.

```sh
python3 -B -m studio.atlas --hooks
python3 -B -m studio.atlas --hooks | git apply --check -
```

The [example builder](atlas.py) uses the same proposed changes in memory
on M2's built-in example output. It checks that each insertion point is
unique and recalculates the inline script hash. It accepts no catalog,
approval override, URL switch or private input. It leaves the ordinary
reader and its text files intact. This source substitution is for local
inspection only. Incorporate the reviewed hooks directly in M2 before
building a combined edition.

**For the reader owner**

1. Add the optional `onReader` callback shown by `--hooks` to
   [app.mjs](../reader/app.mjs). Invoke it after a successful view and
   deferred components, before final scrolling and focus. Mounting the
   menu after positioning can push the focused heading off a narrow screen.
   Contain exceptions so an absent or failed enhancement leaves guest
   reading and the script-free alternative available.
2. Send `{menu, catalog, target, locale, reason, open, language}`. The menu
   is the current navigation element. The catalog is Atlas's validated
   public resolver. Use a canonical ID, depth or occurrence for an entry
   and null on every other screen. Never send a query, answer, filter,
   private draft, frame, scroll offset or identifier for a person.
3. Use `visit` for deliberate successful entry navigation and opening an
   inline definition in [entry.mjs](../reader/entry.mjs). Use `context`
   for cold entry, language changes, closing a definition, native history,
   explicit returns and repaint. Only an active opt-in records the target
   and UTC instant. Home, search, map and missing pages record nothing.
4. `open({target, locale})` checks the active language and canonical target
   before invoking Atlas navigation. It retains the source occurrence for
   Back. `language(tag)` uses M2's same-passage switch. The menu button
   opens a native modal. Escape restores its invoker. Return to passage
   restores the exact destination. A notebook from a non-entry screen
   can start with no passage. Dismissal keeps the selected section and
   clears the search and filter controls.
5. [build.mjs](build.mjs) creates the self-contained `studio/dist/guest.js`.
   It wraps M4's ordinary `mountActivity` and embeds the Studio styles and
   original illustrations. Include that local bundle in the same module
   scope as Atlas and call `launchAtlas(StudioGuest.options())` with the
   initialization fallback shown in [atlas.py](atlas.py). Include M4's
   scoped `activities/activities.css` and the generated third-party notices.
   Keep the M2 content and publication checks, content security policy,
   hash of the final script, and standalone text routes. A build without
   Studio can continue to call `launchAtlas()`.
6. Rebuild and rerun [these journeys](tests/test_atlas.py) against the
   combined artifact. Retire the example-only substitutions once the
   shared build owns the hooks. Verify both launch languages and each
   installed destination with storage refused, restored and cleared.
   Keep real devices, assistive technology and independent editorial,
   privacy and rights review as separate requirements.

The menu and the dialog share a single in-memory session. The adapter
indexes public pages on first use. Dismissing the panel removes private
DOM, file controls and resize handlers while keeping saved tab work.
Entering Studio is never consent to open a browser copy. An external
change or erasure pauses saving and recording without rewriting the copy.
Shadow DOM separates styles and control IDs. Any script allowed at the
same origin still needs to be trusted.

## Reader boundary for M2

[The passage adapter](passages.mjs) indexes already validated, resolved
`Reader.read(id, locale)` pages. Each edition supplies complete pages
including their levels, inline `returnTo` anchors, vocabulary, domains,
language metadata, links and details. Keep catalog validation, alias
resolution, editorial eligibility and guest rendering with the reader.
Resolve aliases before notifying the studio. No title, search match or
history item chooses a different meaning for an existing ID.

| Direction | Proposed call | Behavior |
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
This isolated host remains available for interface tests. The proposed
Atlas preview additionally exercises actual M2 navigation. The ordinary
Atlas still requires its owner's hook integration, and the standalone
studio continues to link directly to the M1 inspection copy.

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
