# Reader interfaces for integration review

See the [integrated checks](VERIFICATION.md) for the follow-up at main
`3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4`. The original scope and
contract proposals follow.

The M2 lane adds only `reader/` on accepted base
`1422ee06655041d7c6c023522f31c4341f6bd27b`. It follows the later
[ownership and reference checks](https://github.com/MikeHazeJr/open-knowledge/blob/6afe5c5e1614d8519e10d9e140feff2eff729e93/docs/integration.md)
and [lesson edition checks](https://github.com/MikeHazeJr/open-knowledge/blob/6ef9feaeddb4323cff4e74c9b56d622414dad300/docs/integration.md#published-lesson-checks)
without moving the common base. Shared code, schemas, authoring inputs, CI
and milestone decisions remain with their respective owners.

## Inputs and access

[The builder](__main__.py) accepts the existing six input files or a
single catalog through `knowledge.bundle.load`. The ordinary publication
path requires `Reader(package)`, complete language maps and
`bundle.export(package)`. Guest controls have no alternate ingestion route.
The built-in `--example` path is the guest command's only inspection
exception. Build into a fresh directory and retain the prior validated
copy subject to withdrawals.
An update mechanism, authorization to distribute and a public host are separate
decisions.

- `en` is the default. `en` and `pt-BR` are the supported editions. A
  declared test language confers no additional support. Arabic exercises
  right-to-left layout. Spanish exercises partial and regional fallback.
  Only the example lists all declared editions. An explicit unsupported
  language request gets a language-preview notice. Fallback never counts
  as a complete lesson.
- The builder uses the field iterator from [v1 language checks](../knowledge/languages.py)
  to require both language keys on every supplied localized field, including
  taxonomy, explanations, tables, criteria, hints and terms. Optional synonym
  maps can be absent. If supplied, this reader displays them, so it checks
  both launch versions. V1 checks current translation approval and rights.
  The reader also requires original-language review declarations, matching
  launch directions and English default. It flags foreign teaching runs and
  alphabetic content in shared cells for editorial resolution before assembly.
  Use translated headings for units and isolated `zxx` runs for formulas.
  This conservative check can also flag proper names or units. It cannot
  establish fluency or detect mislabeled prose.
- The iterator `knowledge.languages._fields` is internal to the pinned v1
  implementation. Please expose one shared enumeration and one release policy
  after reconciling M6's optional synonym rules and M7's review decisions.
  Keep all admission checks at edition build time. Never filter individual
  guest routes by completion, progress or language availability.
- The embedded data block escapes literal less-than characters. Its decoded
  JSON matches the exported snapshot. `text/catalog.json` contains the exact
  exported bytes. The builder reuses `proof.editions` for the example and
  paired launch catalogs. If a published input declares additional test
  languages, it renders only the two official text files with `proof.render`.
  In that case choose the language in the reader or on the script-free
  entrance before opening the text file.
- [Routes](routes.mjs) resolve `ID[/level[/anchor]]` using the original
  record, taxonomy, ledger, locale and edge order. The map route prefixes
  that path with `~map/`. Search filters use the same IDs. The browser holds
  no approval override, alternate source registry, domain inventory,
  activity answer or journal.
- [Map labels](network.mjs) are buttons. Their explanations and the linear
  list show the authored direction, relationship, all subjects on the
  linked entry, reason and any advisory, claim or source locator. A
  compact node shows only the first subject. A single explanation can
  stay open through Back and language changes. In list-only mode, returning
  from a claim or destination focuses the corresponding list link.
  `reader.inspectEdge` explains how to open a relationship and
  `reader.backToMap` returns focus to that same label.

## M3 and M7 references

The reference library follows `record.claims → claim → evidence → source`.
The reverse index links citations back to their claims and concepts.
Direct concept subjects take priority when deriving a claim's subject
facets. A question comparing both meanings of “root” should not assign its
algebra citation to botany. The display keeps the authored stance, locator,
reason, publisher, issue date when known, check date and separate pointer
rights. A URL suffix labels the link format only. A title or summary language
never certifies the linked work's language. For a translated source,
`reader.originalTitle` labels the catalog's original title from
`label[sourceLocale]`. It keeps its authored language and direction, separate
from the chosen heading. No linked work is copied.

For an eventual music route, ask M3 for one reviewed neighborhood and
source trail per mechanism. The following are **inspection criteria** for
the proposed `strings-and-waves` cluster, with no catalog entries added here.

| Route to inspect | What the labels, evidence and list must distinguish |
| --- | --- |
| String motion and frequency | A physical vibration and a measure of how often it repeats. Use a descriptive relationship. |
| Acoustics | The bridge, body and air coupling in the specified instrument. Scope each causal claim. |
| Mathematics and music | The assumptions of an ideal string, frequency ratios, harmonics and applications such as tuning. |
| Sensing | A suitable string and pickup producing an electrical signal through the specified mechanism. |

Compare the diagram and list in both languages. Follow every causal claim
to its evidence. Reviewers must verify each edge, applicability and cited
section before use. A single causal chain through all those subjects would
misstate the relationships. No such reviewed path is present in M1.

### Proposed additions for the contract owner

V1 rejects these fields. [Negative tests](tests/test_build.py) exercise
each separately. The examples below illustrate possible **future** data
on one existing source, one additional relationship and one existing level.
They supply no rights or approval.

```json
{
  "resourceLocale": "pt-BR",
  "resourceKind": "textbook",
  "resourceFormat": "pdf",
  "edition": "2",
  "resourceRights": "licensed-edition"
}
```

```json
{
  "type": "further-reading",
  "from": "concept:true-leaf",
  "to": "source:wisconsin",
  "why": {"en": "Proposed relationship.", "pt-BR": "Relação proposta."}
}
```

```json
{"purpose": "misconception"}
```

An explicit resource rights ID would have to resolve to the actual edition
and approved scope of use, separately from citation-pointer rights.
A further-reading link would require a localized reason and could never
satisfy evidence for a claim. A level role would allow a dedicated example
or misconception filter. All existing level links work without such a role.
Keep new components, captions, transcripts, accessible explanations and
language reviews aligned with the M4 and M7 proposal before selecting a version.

For migration, preserve permanent IDs, serve old snapshots with the old
reader and promote each inspected source or level individually. Verify
provenance, permission, translation coverage, typed relationships and
round-trips before switching. Keep unknown metadata unknown. V1 readers
must reject incompatible files. Roll back to the prior eligible immutable
snapshot and matching reader, honoring withdrawals. Never strip fields to
make an incompatible revision appear valid.

## M4 activities and M5

The standalone build ends with `launchAtlas()`. With [`--studio`](README.md#include-studio),
the same builder adds M4's activity adapter, scoped styles and the local
Studio bundle. It hashes the full inline module for the content security
policy and copies the notices. No URL, query or external script can turn
this on. Failed initialization leaves the guest reader available.

[The adapter](activity.mjs) passes a copy of the resolved learning object,
selected locale, skill referenced by `details.objective` and a project
whose `details.uses` includes this object. The host handles
`onNavigate(target, {returnTo})`, verifies the exact term destination,
restores a matching `data-passage` and calls `destroy` on exit. The regular
passage and table remain available if mounting fails. The [optional test](tests/check_activity.py)
mounts a trusted checkout in a distinct in-memory browser harness. It
does not modify the standalone artifact.

- A project term embedded in an activity keeps the host passage in browser
  history. The current tab remembers the exact project occurrence for focus
  after Back or a language change. The return link also has a direct
  fragment for the canonical occurrence in the project.
- Reader table styles are scoped to the native table region. M4 controls
  its own header backgrounds. The native disclosure `reader.tableText`
  uses the same English and Brazilian Portuguese action as M4. Opening it
  renders each row using the resolved headings and literal v1 values.

```sh
python3 -m reader.tests.check_activity PATH_TO_TRUSTED_ACTIVITIES_DIRECTORY
```

The optional [Studio interface](../studio/design.md) receives a successful
passage through `onReader` before final focus positioning. The callback
can fail without interrupting guest navigation. Fresh opens, language
changes and Back deliver context only. Deliberately following an entry or
opening a term can record a visit only when the learner has enabled history.
Studio keeps private state outside reader frames. A project can return
to its source without saving. The regular project link remains available.

The [paired inspection](WORKSHOP.md) uses a separate entry point for the
fixed M3 draft and M4 string model. Keep M4's inspection labs out of the
guest reader. The string simulation has no approved v1 lesson binding.
A future binding needs a reviewed objective, sources, model limits and
the exact approved lesson revision. Preserve the selected passage when
entering or leaving it.
Require a text or table equivalent of the same changing result in each
language, including after reset.

## M6 controls and rendered checks

Four local UTF-8 dictionaries under `i18n/` use `reader.*` keys.
They are original, AI-assisted interface drafts awaiting human review.
The builder inlines them for offline use. The catalog determines content
languages separately from the UI. Placeholders are plain text. Notices
use language-marked autonyms and the heading and term expose their
associated fallback through `aria-describedby`.

- At M6 `c7dab0fdf16ff560b46f4c9fed45ab0faee4750e`, eight shared
  labels match across all four dictionaries. The optional test compares
  `reader.skip`, `reader.search`, `reader.language`, `reader.connections`,
  `reader.explore`, `reader.sources`, `reader.zoomIn` and `reader.zoomOut`.
  Retain local labels pending shared review.
- Five overlapping keys have distinct contexts. `reader.advice` explicitly
  makes background material optional. `reader.definition` continues the
  spoken name of a term. `reader.resetView` closes map branches as well
  as resetting the camera.
- Keep a short noun for `reader.graph` on small screens. `reader.list`
  changes mode and `reader.showMap` restores it. `reader.returnTerm`
  precedes the exact occurrence and level. `reader.missing` takes
  `{requested}` and `{actual}`. `reader.fallbackShort` is the visible
  abbreviation paired with the full accessible message. Check these
  contexts before replacing phrases with a shared key.
- Add a supported language only by an explicit decision. Update the
  builder, language controls, text routes, checks for direction, public
  language review and the complete lesson inventory together.

With the trusted M6 revision above on the Python path, run

```sh
python3 -m reader.tests.check_editions
```

[This check](tests/check_editions.py) compares the visible title, summary,
heading, passage, synonyms, hints, controls and native table for every
fixture depth against resolved v1 text and M6's matrix. It opens each
term to check the exact definition and deeper destination. Omitting a
Brazilian table caption or a term definition fails independently. The
actual partial example cannot qualify.
This fixture has no approved simulations, authored feedback, audio, video
or media alternatives. Before considering a real edition, supply a full
independent inventory, trigger every outcome and remove a Brazilian feedback
variant as a negative check. Rerun offline using the exact combined build
and perform the [human checks](../docs/verification.md).

The [pilot inspection](tests/check_pilot.py) uses the M6 route and
connection checks on the actual integrated draft. It opens every map
explanation and separately reads the linear list for both languages.
It also checks the draft's own feedback passages and the mounted M4
instructions. The shared release gate continues to reject these records.
