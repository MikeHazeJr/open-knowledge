# Open Knowledge atlas reader

Start with a question, follow a term into another subject, or open a specific
passage directly. Every route is available to a guest. The reader asks for
no account, learner record, quiz or completed prerequisite.

## Build a local copy

Use the [project setup](../README.md) and run from the repository root.
Choose a new output directory for each build.

```sh
python3 -m reader --example dist/reader-example
```

The example is **for local inspection only**. It shows the unreviewed M1
fixture, including incomplete translations. Never deploy or distribute it.
Open `dist/reader-example/index.html` in a local browser that permits local
documents, or use a private static mirror. Keep the whole directory together.
The main document embeds its styles, script, controls, original drawings and
exact catalog. It needs no additional request for search, navigation or reading.

The text edition starts at `text/index.html` in English and
`text/catalog-pt-BR.html` in Brazilian Portuguese. It works without JavaScript.
The portable interchange file `text/catalog.json` preserves the complete
validated snapshot and credit ledger. Links to the cited works themselves
need a connection. The reader never fetches them automatically.

For an independently reviewed v1 **published** package, use the other input
mode. Supply the catalog JSON file or its directory of authoring files.

```sh
python3 -m reader --catalog PATH_TO_CATALOG dist/reader-candidate
```

The builder calls [bundle.load](../knowledge/bundle.py) and the
[reference Reader](../knowledge/reader.py) before writing anything.
It checks language completeness, source review declarations and the
restrictions of shared v1 table cells described in the
[integration notes](INTEGRATION.md). A failed candidate leaves the previous
directory intact. There is no preview parameter for an arbitrary input.
A successful build cannot certify language quality, rights or release approval.

For the [private string workshop inspection](WORKSHOP.md), use the
separate fixed draft command. It connects the pilot story to the actual
model in English and Brazilian Portuguese. It accepts no caller catalog.

## Include Studio

Build the optional tools from this same checkout with Node 24, npm and
the [locked Studio setup](../studio/README.md). Choose a new directory.

```sh
npm --prefix studio ci --ignore-scripts --no-audit --no-fund
npm --prefix studio run build
python3 -m reader --example --studio dist/reader-studio
```

Open **Studio** or **Ateliê** from a passage. Work starts in this tab.
Recording visits and keeping a browser copy require separate choices.
The [privacy guide](../studio/README.md#privacy-and-portability) covers
export, deletion, recovery and shared devices. Reading works with both off.

The same `--studio` flag works with `--catalog` under all the usual
publication and language checks. Keep the generated third-party notices
with the local files. Rebuild Studio before compiling a changed checkout.
Omit the flag for a smaller reader with no Node build step. Both variants
retain the same text files and catalog.

For a [private inspection with the string workshop](WORKSHOP.md#include-studio),
use `python3 -m reader.workshop --studio NEW_PRIVATE_DIRECTORY` after the
same Studio build. Only that command pairs Studio with the fixed draft.
It accepts no external catalog. Keep the output private and use fictional data.

## Try a route

- Start on a pathway cover or choose **Subjects**. A subject page offers a
  concept, deeper reading, connected material and a search within that
  subject. The [discovery guide](DISCOVERY.md) explains the counts,
  review labels and the private pilot walkthrough.
- Type `root`, `raiz` or `جذر`. The plant and mathematical meanings have
  distinct subject labels. Use the arrow keys to choose a suggestion,
  Escape to close suggestions, or Enter from the search field for full results.
  An unaccented `germinacao` also finds the Brazilian activity in the example.
- Choose the question about the first leaves. Its short answer comes first.
  Go straight to any listed depth. Select the underlined term “true leaf”,
  read the definition, then explore its explanation. Follow “seed leaves”
  from there. Switch the passage to Português do Brasil. Use Back twice to
  revisit the exact terms or use the explicit return links. With a keyboard,
  Shift+Tab back through the subject and depth links to the header. Using
  Back, Forward or Language there keeps the selected passage.
- In **Concept map**, choose a center. Expand a branch with +, follow the
  linked title, or recenter from the list. Drag or use the arrow keys on
  the map to pan. Pinch, use the controls or press + and − to zoom.
  Press 0 to fit. Select a relationship label to see the subjects, reason
  and any supporting links. Press Escape inside the explanation or choose
  **Back to map** to return to that label. Reset closes the branches.
  The connection list also gives the direction and details of each link.
  “List only” keeps the diagram hidden as you continue in this tab.
- Choose **Pathways** and open **Choose a step** under any path to start at
  the last step. Or open the path, jump from its step count to the full
  list and select **Show summaries**. The steps reference the same records
  as search and the map. A shared step keeps the pathway you chose.
- At a wide table, focus its region and use the arrow keys, or swipe across
  the columns. **Read each row as text** pairs each value with its column
  heading. It stays open when you switch languages.
- In **References**, search a title, concept or publisher. Filter by
  subject, the language of the catalog title and summary, or link format.
  Expand the explanation for the source's role and locator. Each citation
  links back to its claim. A translated reference shows the original entry
  title below the summary. The language, rights and edition of an external
  work can differ from the catalog entry.

## Shareable locations

Append a fragment to the same `index.html`. An explicit language selection
goes before the fragment, for example
`index.html?lang=pt-BR#question:which-root/context/algebra`.
English is the starting language. Aliases resolve to stable IDs. Unknown
locations offer a search route without substituting another lesson.

| Location in this example | Destination |
| --- | --- |
| `#question:first-leaves` | Question, quick answer and links to each depth |
| `#seed-leaf/inside` | Alias for `#concept:cotyledon/inside` |
| `#question:first-leaves/compare/next-leaf` | Exact term occurrence |
| `#~map/concept:plant-root/functions` | Network with a passage as its center |
| `#~subject/plants` | Subject guide and filtered entries |
| `#~search`, `#~subjects`, `#~questions` | Discovery tools |
| `#~paths`, `#~references` | Pathways and reference library |
| `#learning-object:two-checks/predict` | Table activity, reachable directly |

The URL records the chosen language and destination. The browser can retain
these in ordinary history. The reader keeps a tab's search text, filter
choices, scroll positions, expanded branches, camera and focus in memory.
It writes only a numeric position to browser history state. Reading never
consults a learner store. Studio can keep an explicitly requested local
copy. Neither build uses cookies or analytics. With the History API disabled,
in-page Back and Forward still work. The address bar may stay on the initial
URL. Use the links themselves to open another copy. Reloading starts a new
in-memory trail.

## Verify

```sh
make verify
python3 -m unittest discover -s reader/tests -v
python3 -m reader.tests.measure
```

The lane suite uses the project's Playwright and Chromium setup. The timing
exercise serves only the built-in example from memory on an ephemeral loopback
port and turns the browser offline after the first response. No persistent
service or public URL is created. Temporary synthetic publication and language
decisions are confined to tests and confer no approval.

For a shorter offline walk across engines, run each available Playwright
browser from the same checkout. The Firefox check uses a narrow viewport.
WebKit and Chromium also enable mobile emulation. These tests need their
own compatible browser builds and system libraries. The default suite
requires only the project's Chromium setup.

```sh
python3 -m reader.tests.check_browsers chromium
python3 -m reader.tests.check_browsers firefox
python3 -m reader.tests.check_browsers webkit
```

For the integrated checkout with the draft pilot, activities and accessibility
modules, run the additional inspection from the repository root.

```sh
python3 -m unittest -v reader.tests.check_activity reader.tests.check_editions reader.tests.check_pilot
python3 -m unittest -v reader.tests.check_workshop
python3 -m reader.tests.check_discovery chromium -v
python3 -m reader.tests.check_discovery webkit -v
```

The [inspection](tests/check_pilot.py) checks that a guest build refuses the
pilot, then uses an unpublished, in-memory example to exercise the actual
records and their review warnings. It writes no pilot edition. See the
[integrated checks](VERIFICATION.md), [original scope](GOALS.md) and
[interfaces](INTEGRATION.md) for results and remaining human checks.
