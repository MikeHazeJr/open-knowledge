# Open Knowledge

Start with a question and follow the connections that interest you. Every published
item, explanation depth and pathway step must be free to open directly. A learner
can explore anonymously, take an optional detour into a term and return to the
same sentence. No login, test, prerequisite, grade or progress record unlocks content.

This repository contains the **M1 data and editorial foundation**. The [example](content/example/)
is an original, AI-assisted development fixture with fictional observations and
unreviewed translations. It has no distribution license. There is no public site,
release, enrolled learner or claim of effectiveness. The local path uses portable
JSON and static HTML. No ChatGPT account, hosted Site or proprietary runtime is
needed for reading.

English starts the development preview. English and **Brazilian Portuguese**
are required launch languages. Authors may start in any language. The
[language contract](docs/languages.md) also includes Arabic and Spanish examples.

## Try the contract

Use Python 3.12 and run from the repository root. The only runtime dependency is
[jsonschema](requirements.txt). Set up a local environment once if needed.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Then try a direct question, a deeper explanation and a return to the term.

```sh
python3 -m knowledge check
python3 -m knowledge read --preview which-leaves/compare
python3 -m knowledge read --preview seed-leaf/inside --locale es
python3 -m knowledge read --preview question:first-leaves/compare/seed-leaf
python3 -m knowledge read --preview question:which-root/context
python3 -m knowledge meanings --preview --locale pt-BR raiz
python3 -m knowledge meanings --preview --locale pt-BR germinacao
python3 -m knowledge read --preview --locale pt-BR learning-object:seedling-stages/compare
python3 -m knowledge read --preview --locale ar question:which-root/context
```

`--preview` lets editors inspect unpublished source data. Without that flag the
guest resolver accepts only a validated published catalog. It has no parameter
for learner state. To try the same data with native links, generate an inspection
copy and open it locally in a browser that allows local HTML.

```sh
mkdir -p dist
python3 -m knowledge proof > dist/proof.html
python3 -m knowledge proof --locale pt-BR > dist/brasil.html
python3 -m knowledge editions dist/editions
```

Start at `#question:first-leaves/compare`. Tab to “cotyledon”, press Space, then
Tab and Enter to explore. Tab and Enter again to return to the word. Text,
tables and internal links work without scripts or networking. The source links
lead outside the file only when followed. The inspection tool uses a numeric
query on deeper links to create a fresh browser navigation. The permanent
identity is always the fragment. A static file reader must serve the same
file with or without that query. With scripts off, use the named Return
links for exact keyboard focus. A browser's own Back action can leave focus
on the document even when the right passage is highlighted.

For the linked version choose a **new** output directory, then start at
`dist/editions/index.html`. The whole directory can move together. Switch at a
heading or inside an open term. These editions include a small optional
inline script to restore keyboard focus on Back. It uses no storage or network. At `#learning-object:seedling-stages/compare`
the English view explicitly shows the Portuguese original. Choose “Português
do Brasil” to keep the same passage and use Brazilian controls. The neighboring
`catalog.json` retains sources, review and rights. These files are internal
inspection copies. Distribution needs separate clearance.

## Export and restore

The source is six UTF-8 JSON files. The portable form is a single JSON document.
Choose a **new** directory for each restore. Export preserves the source's
editorial status and does not publish it.

```sh
mkdir -p dist
python3 -m knowledge export > dist/catalog.json
python3 -m knowledge check dist/catalog.json
python3 -m knowledge unpack dist/catalog.json dist/restored
python3 -m knowledge export dist/restored > dist/repacked.json
cmp dist/catalog.json dist/repacked.json
python3 -m knowledge compare content/example dist/repacked.json
```

## Inspect the evolving curriculum

[Browse the subject map](docs/curriculum.md) or run
`python3 -m knowledge coverage`, optionally with `--locale pt-BR`, for a
summary. Use `--json` for every planned combination and its evidence. The
[coverage guide](docs/coverage.md) explains how to add subdomains and clusters
and distinguish drafts from reviewed and published material. The plan
has no role in reading or evaluating learners.

## Verify

For the complete suite, install the [test dependencies](requirements-dev.txt)
and use Make with Chromium. Set `CHROMIUM_PATH` to its executable if necessary.
Without a system `chromium`, install Playwright's browser once with
`python3 -m playwright install chromium` on a supported host with its OS libraries.

```sh
python3 -m pip install -r requirements-dev.txt
make verify
```

Verification starts with local documentation links and project goal records. It exercises the actual CLI,
guest resolver, separate private state, graph and editorial checks, and the
CLI-generated HTML with scripts disabled in an offline browser. Separate
offline checks enable JavaScript for Back focus and the optional locale adapter. No keys, account, server or database
are required. No step fetches live citations. Source verification belongs to
editorial review. See [verification details](docs/verification.md) for installation,
CI boundaries and the remaining human checks.

## Where to work

- [Catalog, routes and learner data](docs/contract.md) and [JSON Schemas](schemas/).
- [Authoring, evidence, review and rights](docs/editorial.md).
- [Integration handoff and ownership](docs/integration.md).
- [Roadmap](MILESTONES.md) and [goal status, evidence and audits](docs/goals/INDEX.md).
