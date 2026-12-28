# Private topic inspection

This local review copy opens the 47 pilot concepts and 75 starter concepts
in the Atlas and the editorial desk. Both editions are drafts. All 509
targets per language, including the catalog, still need review. Keep the
generated files private. No distribution, publication or M8 credit is authorized.

## Build the reader

Start at the repository root on this branch. Use the
[project setup](../../../README.md#verify) and Git with `--no-lazy-fetch`.
The branch combines main `9900644f6fd7adfad72f2a49a9f88c499857f68c` and the
[compiler](../compilation/README.md) at
`f8cc9e7ed5ec9cca3365800d2e0258efda56557e`. A full clone needs the five
commits in its [manifest](../compilation/manifest.json). In a shallow or
single-branch clone, fetch each missing pin from the project remote first.
The build reads the local Git objects and accepts no supplied catalog.

```sh
umask 077
work=$(mktemp -d)
python3 -m content.starter.inspection --private "$work/atlas"
catalog="$work/atlas/text/catalog.json"
python3 -m knowledge check "$catalog"
python3 -m knowledge read --preview --catalog "$catalog" --locale pt-BR learning-object:pcs-headline/check/frame
printf '%s\n' "$work/atlas/index.html"
```

Keep the directory together. Open `index.html` locally where permitted.
The text editions are `text/index.html` and `text/catalog-pt-BR.html`.
The separate `inspection.json` records the input revisions, draft digest,
evidence counts, shared citation and rights holds. The v1 file has SHA-256
`fe16b77b1dabfb772eeba9b345155549d824817e47e96506d71049cc265232b2`.

- **English.** Open **122 concepts**, choose a primary subject, or use
  **Search** to look for “root”. The botanical and mathematical entries
  have different subject labels. Open **References** and search for
  “IBGE” to inspect how two separate claims use one external page.
- **Português do Brasil.** Escolha **122 conceitos** e filtre pela área
  principal. Na busca por “raiz”, compare os sentidos da palavra na
  botânica e na matemática. Em **Referências**, busque “IBGE” e abra as
  explicações para comparar os dois usos da mesma página.

Try `index.html?lang=en#learning-object:pcs-headline/check/frame`.
Press Space on “headline”, follow the explanation, switch to Português do
Brasil and return to “manchete”. The same address then opens in
`text/catalog-pt-BR.html` from the text edition link. Citation links point
outside the copy. The reader never fetches those works automatically.

## Inspect the same selection in the editor

Use a fresh [private journal](../../../authoring/README.md) outside the
reader directory. The desk has its own snapshot identifier. Choose
**Record type** or **Tipo de registro** and select `concept`. The filtered
list contains 122 entries. Search for `concept:mpt-unit` to compare the
Portuguese original and its English translation.

```sh
python3 -m authoring start "$work/journal" "$catalog"
python3 -m authoring desk "$work/journal" "$work/desk-en.html" --locale en
python3 -m authoring desk "$work/journal" "$work/desk-pt-BR.html" --locale pt-BR
python3 -m authoring export "$work/journal" "$work/export.json"
cmp "$catalog" "$work/export.json"
```

## Integration contract

Only [this builder](__main__.py) includes the [topic index](topics.mjs).
It verifies the compiler, manifest and output pins before using
`reader.__main__.shell`, `atlas_script` and `knowledge.proof.editions`.
The second argument to `launchAtlas` selects the existing inspection
resolver. Its `index` accepts the draft selection and `matches` always
returns false. No workshop, Studio, external media or learner store is
included. The normal guest resolver and builders are unchanged.

The `onReader` callback receives the current menu, catalog, locale and
`open` function. It refreshes the opener after inline term changes.
The dialog lists each concept once under its first authored domain, uses
the selected language and keeps homonyms distinguishable by subject.
Ordinary Atlas search retains all subject associations. The links have
native destinations and call `open({target, locale})` for same-tab reading.
Changing these interfaces, input pins or rights needs a fresh check.

The two [quantum and materials outlines](quantum-materials.outlines.json)
start from `quantum` and `matter` in inventory revision 2. The `materials`
cluster covers design in wood and metal. Revision 3 adds possible connections
to `atomic-transitions` and `structure-properties`. Only the outline test
needs that later planning commit, `5a897bc8d4159f6a72c656fc5c0073582f410097`.
Fetch it separately if absent. Publisher metadata was checked through Crossref.
The two papers concern semiconductor crystals. An atomic comparison requires
its own evidence. These proposals reserve no IDs, add no claims and never
enter the generated files.

## Verify

```sh
python3 -m unittest discover -s content/starter/compilation -v
python3 -m unittest discover -s content/starter/inspection -v
python3 -m content.starter.inspection.check_terms -v
make verify
git status --porcelain
```

The [focused checks](test_inspection.py) run the ordinary CLI commands,
compare two builds and exercise both languages through the project's
offline, in-memory Chromium mirror. The [longer check](check_terms.py)
follows all 463 inline terms per language and checks exact return focus.
The mirror uses isolated browser contexts with storage refused.
External source availability and interpretation, language and subject
quality, clinical and safety review, reuse rights, physical devices and
assistive technology need independent checks.
