# Exploring the atlas

This reader follow-up starts at `9900644f6fd7adfad72f2a49a9f88c499857f68c`.
It covers guest discovery, passage returns and graph or list navigation in
[M2](GOALS.md). It changes only the reader. The shared catalog, inventory,
activity implementations, Studio and publication checks are unchanged.

## What a visitor can do

- Search immediately or choose a pathway from the first three in the
  current edition. The drawings are decorative. Each link has its own
  title and step count in text.
- Open **Pathways** to search all paths, browse their subjects or follow
  any step directly. The shared last step keeps the chosen route in that
  tab. On a path, the step count jumps to its list. Summaries can be
  expanded without turning long paragraphs into one large focus target.
- Open **Subjects** to compare scopes and counts. Entries include claims
  and sources. A record can count in several subjects. The totals for
  concepts and sources count unique records. An empty taxonomy category
  appears separately under **Planned subjects**. It offers no sample
  lesson and contributes no search results.
- Open a subject to see its scope, search within it or start with a path,
  question, activity or project that carries that subject. Where possible,
  the concept panel favors concepts whose first subject matches, then the
  number of actual connections. Catalog order breaks ties. The deeper
  link opens the last authored level. These are suggestions, never steps
  to unlock content. New passage links put the heading near the top with
  room to start reading. Back and Forward preserve the return position.
- Choose **Map** or **Connection list** to focus the corresponding view of
  the same neighborhood. Both use the existing map address. Opening the
  link in another tab opens that shared map. Choosing **List only** hides
  the graph shortcut until the diagram is shown again. A return to a
  hidden shortcut focuses its list equivalent.
- On a concept, follow a related concept or a vocabulary term. The map
  shortcuts follow the selected occurrence. Change languages and use Back
  to return to it. The tab retains focus, disclosures and search filters
  without putting the search text in the URL.

## Inspect the pilot

Build a fresh local [workshop](WORKSHOP.md) from the repository root with
`python3 -m reader.workshop NEW_PRIVATE_DIRECTORY`. Keep it private. The
pinned draft has 3 pathways, 47 concepts and 45 sources across 8 populated
subjects. Two other taxonomy subjects are empty. These are counts from
the current file. They measure neither completion nor the proposed
curriculum. Nothing here imports the inventory.

Try `index.html?lang=pt-BR#~subject/music`. Choose **Aprofunde-se** in the
harmonic series panel. Switch to English and use Back. Choose **Connection
list**, visit the standing wave and return twice. Open the music pathway,
choose its last step and follow **Previous step** to the sound portrait. The
entries are accessible without an account, learner history or a prediction.

The directory distinguishes an unpublished example, a draft awaiting review
and a validated published edition. Individual labels and passages retain
their language, fallback and translation notices. The draft cannot be used
as a guest catalog. Only a test fixture simulates a reviewed edition in
these checks. English and Brazilian Portuguese remain the launch languages.
The Spanish controls and Arabic right-to-left fixture add no catalog editions.

## Later integrations

### Motion models

The current [workshop action](entry.mjs) and [controller](workshop.mjs)
recognize only the fixed string model. The independent motion candidate
`5fa119a911ca2b4a4004a6d6e71a1fd883579c5e` documents a future private
inspection in `activities/MOTION.md`. Its `motionPaths` export maps the
following passages.

| Passages | Model | Local fragment |
| --- | --- | --- |
| `concept:keyframe/idea`, `concept:interpolation/idea` | `timing` | `#timing-model` |
| `concept:period/idea`, `concept:displacement/idea` | `automaton` | `#automaton-model` |

A future combined inspection could pair the same pinned draft with
`python3 -m activities.motion NEW_PRIVATE_DIRECTORY` and link to the
fragment in `index.html` or `pt-BR.html` inside that separate directory.
For an embedded version, the inspection builder would include
`activities/activities.css`, `activities/motion.css` and the controller
from `activities/motion-labs.mjs`. The reader would resolve a model from
the level, render a localized action and keep the full original passage or
term for the return. Use `mountMotionLab(container, {model, locale})` and
`setLocale` on that instance to retain a trial across language changes.
Call `destroy()` on departure. A fresh mount resets the trial. Carrying
it across departures would need a separate, agreed interface. No motion
files, routes or trial records are bundled here.

### Cultural library

The references page continues to use validated source records and their
concept links. The separate proposal in `authoring/culture/README.md` at
`c4254ff1d6e29bae583a5fda6ac9b0a04cae545c` covers five link-only records
with rights pending. This reader imports none of the records, works,
illustrations or exhibit metadata. It adds no links to the public reader.

After independent review, the combined private inspection owner could
supply a sibling `culture.html` from
`python3 -m authoring.culture.inspection PRIVATE_DIRECTORY/culture.html`.
Only an explicit build-time inclusion of that local file should enable an
entry beside **References** in [the menu](views.mjs). Omit the entry when
the file is absent. Avoid any background probe or external fetch.

| Reader language | Private entry label | Sibling destination |
| --- | --- | --- |
| en | Cultural library · Draft (opens in a new tab) | `culture.html#en` |
| pt-BR | Biblioteca cultural · Rascunho (abre em nova aba) | `culture.html#pt-BR` |

Use an ordinary link with `target="_blank"` and `rel="noopener noreferrer"`.
Keep the passage, query, focus and locale in the original tab. Never pass
a search, personal state or return URL to the sibling. Check keyboard
return in both languages with storage blocked. The library keeps its own
allowlisted work, edition and excerpt addresses. Exhibit ideas have no
renderer or permission yet. A guest catalog would require separate rights,
editorial, accessibility and integration decisions.

## Verification

Run the [reader checks](README.md#verify) and the two offline discovery
walks from the same checkout.

```sh
python3 -m reader.tests.check_discovery chromium -v
python3 -m reader.tests.check_discovery webkit -v
```

[These checks](tests/check_discovery.py) use the ordinary workshop command
and intercepted local responses. Scripted journeys refuse storage, take
the browser offline after the initial load and verify one request each.
The journey with scripts disabled allows just the entry page and the two
local text documents. The checks cover keyboard and touch, English and
Portuguese, RTL fallback, hidden graphics, denied history, live search,
shared steps, language changes and returns. The narrow check uses a 320 CSS pixel
viewport with 200% text and additional spacing. Focus assertions retain
the reader's 80% minimum visibility and visible indicator. For the two
deeper links in the keyboard and touch walks, the first two lines of the
passage must also be visible at ordinary text size.

### Local measurements

The same pinned workshop input was built before and after the change.
The text catalog was byte-identical. The entry page grew from 686,379 to
714,460 bytes, or 171,611 to 178,807 bytes at gzip level 6. Pathway art
has no separate files or requests.

These are median milliseconds on a shared Linux host. Each cell shows
the base and the candidate. Each engine and viewport had one warm-up
pair followed by eight measured pairs in alternating order. Every run
used a fresh context with reduced motion and refused storage. The local
document was intercepted, then the browser went offline. The desktop
was 1366 × 900 in English and the touch viewport 390 × 844 in pt-BR.

| Action | Chromium 151 desktop | Chromium touch | WebKit 26.5 desktop | WebKit touch |
| --- | ---: | ---: | ---: | ---: |
| Open | 283 → 299 | 291 → 302 | 2845 → 3211 | 2728 → 2714 |
| Subjects | 32 → 36 | 35 → 38 | 314 → 451 | 323 → 365 |
| Music and sound | 88 → 97 | 101 → 86 | 391 → 667 | 419 → 330 |
| First search input | 45 → 49 | 53 → 44 | 331 → 341 | 339 → 334 |
| Frequency | 102 → 130 | 152 → 123 | 1655 → 1124 | 670 → 578 |
| Deeper passage | 50 → 51 | 49 → 52 | 156 → 748 | 117 → 336 |
| Graph | 73 → 60 | 66 → 64 | 241 → 270 | 1399 → 1472 |
| First neighbor | 60 → 55 | 61 → 72 | 132 → 134 | 155 → 173 |
| Change language | 116 → 88 | 78 → 91 | 717 → 749 | 632 → 696 |
| Back to list | 72 → 72 | 67 → 56 | 566 → 616 | 390 → 419 |
| Pathways | 53 → 43 | 42 → 30 | 146 → 157 | 105 → 157 |

Opening starts at navigation. Other times start at the control event.
Both end at the second animation callback after the reader updates the DOM.
The search entered `frequency` or `frequencia` within music. The walk also
opened a concept, its deeper passage, the graph and the first list
neighbor, switched language and returned before opening Pathways.

A second walk started at home, opened the string pathway and its music
subject, then followed the harmonic series to `concept:harmonic-series/deeper`.
It took six activations on the base and three here in both languages and
engines. This counts link and button activations, excluding scrolling and
Tab. The candidate also opened the list and standing wave. Five Back
actions returned to the five originating links.

Both engines showed three complete pathway links on desktop and two on
mobile, up from zero. All 640 focus checks in the matched walks found
the expected target and a visible indicator. Each target's full height
was in view. Timing varies with host load and font setup.
Both touch runs opened the music subject and first concept faster.
On WebKit, opening the deeper passage and showing the graph took longer
on both widths. The first desktop render was also slower in both engines.
Check those transitions on physical devices before drawing conclusions
about perceived speed.

These automated checks cannot establish accessibility on physical devices,
screen reader usability, language quality, subject accuracy or rights.
Those reviews and testing with actual learners remain open.
