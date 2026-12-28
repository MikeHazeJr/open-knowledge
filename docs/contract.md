# Contract v1

The guest and learner wire formats use separate schemas and loaders. They share
canonical references. The catalog never reads a learner file. Losing a notebook
cannot remove access to a definition, example or deeper explanation.

## Catalog package

Use [catalog.schema.json](../schemas/catalog.schema.json) (JSON Schema
[2020-12](https://json-schema.org/draft/2020-12)) **and** the cross-record checks in
[`knowledge.catalog.validate`](../knowledge/catalog.py). A schema pass alone
cannot establish graph integrity, editorial review or factual truth.

| Editable input | Bundle field | Contract |
| --- | --- | --- |
| `manifest.json` | Top-level metadata | `format = open-knowledge.catalog/1`, `mode`, `access = free-unconditional`, `defaultLocale`, `sourceLocale`, `locales` and package `editorial` |
| `taxonomy.json` | `taxonomy` | Domain families and lenses with ID, label and scope, plus a localized relation type map |
| `rights.json` | `rights` | Ledger keyed by ID, including the separate treatment of citation pointers |
| `records.json` | `records` | Ordered records. The ID prefix determines the kind |
| `links.json` | `links` | Typed, explained relationships and claim evidence |
| `translations.json` | `translations` | Translator, method, rights, original and translation revisions and independent review per target and language |

The [example](../content/example/) is a complete input. Load only those six names.
The manifest cannot override a part. Ignore adjacent files, including local history.
A bundle contains the same JSON values, with UTF-8 strings, lexically sorted object
keys, compact separators, retained array order and one final LF. Duplicate object
keys, non-integer numbers and unknown fields fail. Table cells are strings.
Required text needs a letter, number, punctuation mark or symbol. Combining
marks and script-specific formatting may accompany it. Catalog fields reject
control characters. Never normalize the stored text for search or comparison.
No timestamp, build path, locale of the host or private data enters the export.
`unpack` restores those values to a new directory. It does not preserve whitespace
or original object key ordering.

```python
from knowledge.bundle import export, load
from knowledge.reader import Reader

catalog = load()                         # or load("path/to/catalog.json")
wire = export(catalog)                   # bytes, still in example mode
reader = Reader(catalog, preview=True)   # editorial fixture only
page = reader.read("which-leaves/compare", "es-MX")
word = page["levels"][0]["body"][1]
deep = reader.read(word["target"], "es-MX")
back = reader.read(word["returnTo"], "es-MX")
assert deep["summary"] == word["definition"]
assert back["levels"] == page["levels"]
```

`load`, `export`, `unpack` and `Reader` validate their inputs. The public constructor
is `Reader(catalog)`. Only `mode = published` is eligible there. Use `example` for
test data and `draft` for work in progress. `proof` is an internal inspection
command. Never expose a preview override in a public request. An approved package
is all-or-nothing on ingestion. There is no per-person eligibility mechanism.
Validate an update before switching to it. If validation fails, retain the last
approved copy unless it has been withdrawn. Never let a private import block
an otherwise usable catalog.
For invalid requests the CLI exits nonzero, writes the reason to stderr and
provides no fallback lesson. See [publication rules](editorial.md).

## Stable references and languages

- Assign a permanent `kind:slug` at creation. The slug is lower-case ASCII with
  optional internal digits and hyphens. A record's type, ID, published aliases,
  level keys and inline anchor keys are stable. Do not derive them from a title,
  translation, track, rank or taxonomy. Never recycle an old identity. For splits,
  keep the original as an explanatory pointer to new IDs while appropriate.
  Withdrawals need a correction notice and a replacement map in M7.
- Canonical links are `#kind:slug`, `#kind:slug/level` or
  `#kind:slug/level/anchor`. A globally unique bare alias may replace the record
  ID in any of these. Only canonical IDs appear in stored references. Never build
  a target by matching the first word in a label search.
- A level has a localized label and a localized array of text, term and isolated mixed-script runs.
  A term carries its visible `text`, a concept `target`, a `level` and a locally
  unique `anchor`. Translations may reorder runs but must preserve anchor-to-target
  mappings. The concept summary supplies the inline definition. The resolved term
  supplies a canonical `target` and `returnTo`. Render these as focusable controls,
  announce the term and its context, then restore focus to its anchor. Support
  ordinary back navigation and multiple nested detours without storing history.
  For repeated links to the same destination in one level, the resolved
  `occurrence` provides the ordinal, count and adjacent text. The inspection
  tool uses these to disambiguate the spoken controls and return links.
  Only the stable anchor identifies a particular occurrence across editions.
- Labels need not be unique. `Reader.meanings("root")` returns both
  `concept:plant-root` and `concept:polynomial-root` with their domains. Compare
  the two explicitly targeted “root” runs in `question:which-root/context`.
  Changing a display label cannot retarget a link. A concept alias is a durable
  routing token, distinct from a translated search synonym.
- See [Languages](languages.md) for original-language fields, regional lookup,
  translation revisions, the Brazilian and Arabic examples and locale formatting.
  The field resolution order is requested tag, parent tags, configured default,
  then the original. The development default is English. All displayed fallback
  languages must be identified. Preserve explicit language choice on navigation.
- The HTML proof uses document navigation for a deeper link, with a numeric
  `?view=` hint followed by the stable fragment. This avoids leaving focus on
  an offscreen link during native Back. The hint conveys no authority, is
  local to a build and can be discarded. Never put learner data there. A mirror
  must serve the same bytes for all view hints. This workaround can cause an
  extra read of the static file. The single-file proof has no scripts. Use
  explicit Return links there for exact keyboard focus, even on two nested
  detours. A browser may restore the scroll position and leave no focused
  control on Back. The selected passage then has a visible outline. Linked
  editions add one fixed, optional script that restores focus to the current
  target on history navigation. No authored text, private state or network
  calls enter that script. M2 owns production history and focus behavior.

## Records

Every record carries a localized `label` and `summary`, an `editorial` entry and
`sourceLocale`, optional stable `aliases` and optional localized `vocabulary`. The six learning kinds carry at least one `domain`
membership in `domains`, a lens in `lenses`, a claim ID in `claims` and a level
in `levels`. The summary is the shortest explanation. Levels are addressable in
any order, even if a recommended foundation is absent from a learner's history.

| ID prefix | Additional semantics |
| --- | --- |
| `concept:` | One meaning. Reuse it across domains and inline terms |
| `skill:` | `criterion` describes something a person could show voluntarily |
| `question:` | `about` names the concepts addressed by the answer |
| `learning-object:` | `objective` links to a skill. `representation.kind` is text or an explicitly fictional table with caption, headers and rectangular rows. Provide the same essential information in text |
| `project:` | `uses` refers to learning objects. Offer open choices and optional `hints` |
| `pathway:` | `optional = true`, ordered `steps` reference other learning kinds. No nested pathways or copied lessons |
| `claim:` | The summary states the proposition. `scope` bounds it. `kind` distinguishes definition, observation, causation, inference and hypothesis |
| `source:` | Bibliographic title, `publisher`, HTTPS `url`, `checked` date, optional `issued` date and `locatorRights`. Authoring the citation does not grant rights to the source |

## Graph and taxonomy

Each link has `from`, `to`, `type` and localized `why`. Show the explanation
also in a text list. Incoming edges keep their original direction and meaning.

| Type | Direction and constraints |
| --- | --- |
| `hard-prerequisite` | Learning record → suggested concept or skill. Strong background recommendation, `advisory = true`. Check the hard-only graph for cycles to avoid circular explanations |
| `soft-foundation` | Same direction, optional context, `advisory = true`. Mixed and soft cycles are valid |
| `application` | Concept or skill → skill, learning object or project using it |
| `association` | Two learning records. Symmetric, stored once. The relationship alone implies no causation |
| `causes` | Concept → concept. Name a causal `claim` carried by both concepts. Qualify the effect and its scope |
| `evidence` | Claim → source, with precise `locator` and `stance` of supports, qualifies or contradicts. At least one supporting source per claim |

Reject self-links, duplicate edges, dangling or mistyped references and duplicate
IDs within each namespace. Domain and lens IDs have distinct namespaces and can
be extended without changing the schema. The initial ten families are an
editorial starting point. They overlap. The first seven lenses adapt the
[National Academies framework, chapter 4](https://www.nationalacademies.org/read/13165/chapter/8).
Evidence, ethics and creative design extend the questions beyond science.
A new group needs a clear scope, a stable key, an overlap check and editorial
review. Adding a taxonomy entry makes no claim about subject coverage.

### Neighborhoods and curriculum plans

`Reader.neighborhood(target, locale=None, offset=0, limit=8)` selects the
canonical `target` and `center` plus one page of connected records. Pass
`offset` and `limit` by keyword. Display each neighbor's ID, title, domain
and the reason for the original link. `direction` describes the link relative
to this center (incoming, outgoing or symmetric). Follow `nextOffset` until
it is null. Preserve edge order for the corresponding linear list. Follow an
explicit causal claim to its evidence links and their source records. An
empty neighborhood is a valid reading destination. Search and direct links
remain available without graph rendering.

The [living curriculum plan](coverage.md) references this taxonomy and exact
passages for editorial tracking only. It does not ship in a catalog or
determine whether an item can be read.

## Private snapshot

Use [learner.schema.json](../schemas/learner.schema.json) and
[`knowledge.learner`](../knowledge/learner.py). This is an independent
`open-knowledge.learner/1` file with no account or network dependency.

```python
from knowledge import learner

state = learner.empty()                  # recording off
state["recordHistory"] = True            # only after a local opt-in
state = learner.visit(state, "concept:true-leaf/limits", "2026-12-28T01:00:00Z")
saved = learner.export(state)            # owner-requested UTF-8 bytes
restored = learner.restore(saved)        # validate before replacing local data
assert learner.resume(restored, "leaf") == "concept:true-leaf/limits"
cleared = learner.forget(restored)       # keep deliberate bookmarks and evidence
assert learner.resume(cleared) is None
```

- An event uses a canonical target and UTC `at` to the second. Array order tracks
  recording order. `find` matches canonical reference text newest first. M5 can
  join titles locally for richer search. Resume returns a target or `None`.
  A reference to an uninstalled module remains portable. Explain unavailability
  and offer to find that module. Never silently substitute a different lesson.
- `visits` record exposure only. `selfReports` store a reflection.
  `demonstrations` require an explanation, application or creation, a criterion
  and actual evidence supplied by the learner. Notes may span lines and scripts.
  Whitespace, combining marks or invisible controls alone do not count as
  evidence. These notes remain private and unverified. No automatic promotion,
  grading, credentials or content locks.
- Set `recordHistory` false to pause. `forget(state, target)` removes a record or
  passage and its descendants from history. `forget(state)` removes all visits.
  To reset everything replace the snapshot with `empty()` and erase its stored
  copies. Keep independent manual controls for bookmarks, reflections and evidence.
- The API operates in memory and exports **unencrypted** bytes only on request.
  A host must keep snapshots per local user outside the catalog, provide explicit
  save, deletion and reset, explain shared-device risks and warn about copies in
  downloaded exports. Never send private text, identifiers or visits to analytics,
  review, search indexing or publishing. Failure to load or save state may disable
  history only. Let the learner recover or discard the bad copy and continue reading.

## Change and interchange rules

For a JavaScript consumer, use a Draft 2020-12 implementation with date formats
and support for `unevaluatedProperties`. An independent M1 check used
`ajv/dist/2020` (Ajv 8.21.0) in strict mode with `ajv-formats` 3.0.1. These are
optional consumer tools. Keep the same semantic checks as the reference
validator at ingestion, including reference resolution and publication review.
Approval metadata belongs only on an approved revision. The original URL and
description of changes in a rights entry are specific to an adaptation.

Before approving an update, run `python3 -m knowledge compare PREVIOUS CANDIDATE`
with two valid catalog files or directories. The [comparison](../knowledge/revisions.py)
reports `changed` material and dependent `reviewImpact` IDs, distinguishing
originals from translations like `concept:plant-root@pt-BR`. It rejects
unversioned edits, decreasing revisions and changed destinations, including
lost records, aliases, levels, domain and lens keys, and inline term mappings.
A changed edition requires a fresh package decision even if the independent
translator review was already renewed. A change in either authored rights
or citation rights affects each referencing item and flows through claim,
record, term and translation references. Use an explicit migration or
withdrawal process for breaks. A direct comparison checks
the supplied snapshots only. M7 must retain prior releases and decisions.

Reject unsupported versions. Add a versioned schema, ID-preserving migration,
downstream compatibility tests and a rollback path before changing the wire shape.
Keep ordered steps, languages, term anchors, qualifications and rights through any
conversion. The two formats can evolve independently.

- [SKOS](https://www.w3.org/TR/skos-reference/) can model vocabulary with persistent
  concept URIs, language-tagged preferred labels, `skos:altLabel` for vocabulary, definitions and symmetric
  `skos:related` links between concepts. Domain membership need not imply a broader
  concept. Prerequisites, causal claims and evidence must retain their distinct types.
- [1EdTech CASE](https://standards.1edtech.org/case/) is a possible exchange layer
  for skills, competency statements and supported associations. Maintain a stable
  identifier crosswalk and document unmapped details before implementing an adapter.
  No claim of conformance, certification or lossless interchange with either standard.
