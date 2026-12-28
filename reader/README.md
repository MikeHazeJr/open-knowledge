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

## Try a route

- Type `root`, `raiz` or `جذر`. The plant and mathematical meanings have
  distinct subject labels. Use the arrow keys to choose a suggestion,
  Escape to close suggestions, or Enter from the search field for full results.
  An unaccented `germinacao` also finds the Brazilian activity in the example.
- Choose the question about the first leaves. Its short answer comes first.
  Go straight to any listed depth. Select the underlined term “true leaf”,
  read the definition, then explore its explanation. Follow “seed leaves”
  from there. Switch the passage to Português do Brasil. Use Back twice to
  revisit the exact terms or use the explicit return links.
- In **Concept map**, choose a center. Expand a branch with +, follow the
  linked title, or recenter from the list. Drag or use the arrow keys on
  the map to pan. Pinch, use the controls or press + and − to zoom.
  Press 0 to fit. Reset closes the branches. All displayed relationships
  also appear as text with their direction, rationale and supporting links.
  “List only” keeps the diagram hidden as you continue in this tab.
- Choose **Pathways** and start with the last step. Follow the project to
  its observations or return to any other step. The steps reference the same
  records as search and the map.
- In **References**, search a title, concept or publisher. Filter by
  subject, the language of the catalog title and summary, or link format.
  Expand the explanation for the source's role and locator. Each citation
  links back to its claim. The language, rights and edition of an external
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
| `#~subject/plants` | Entries in this subject |
| `#~search`, `#~subjects`, `#~questions` | Discovery tools |
| `#~paths`, `#~references` | Pathways and reference library |
| `#learning-object:two-checks/predict` | Table activity, reachable directly |

The URL records the chosen language and destination. The browser can retain
these in ordinary history. The reader keeps a tab's search text, filter
choices, scroll positions, expanded branches, camera and focus in memory.
It writes only a numeric position to browser history state. It does not read
or write a learner store, cookies or analytics. With the History API disabled,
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

See [goals and evidence](GOALS.md) for observed results and remaining human
checks. See [integration notes](INTEGRATION.md) for the optional checks
against the activity and inclusion modules.
