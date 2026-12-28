# Save and check a local reading edition

This is a local inspection tool for [v1 catalogs](../docs/contract.md). The supplied
example is unpublished. Its original content, interface labels and translations
await human review and distribution decisions. Keep generated output local.

The report and reader show the selected language. English and Brazilian
Portuguese are required. Arabic and Spanish are identified as test editions.
An incomplete preview must never count as a complete published lesson. Run the
[native edition checks](../accessibility/native-editions.md) on the candidate
and its actual rendered states before any publication decision.

## Try it

From the repository root with the [verification environment](../docs/verification.md),
choose an unused destination. The following commands exercise the author path.

```sh
work=$(mktemp -d)
python3 -m offline inspect "$work/before.html" --locale pt-BR --preview
python3 -m offline plan --preview
python3 -m offline pack "$work/reading.zip" --preview
python3 -m offline verify "$work/reading.zip" --preview
python3 -m offline restore "$work/reading.zip" "$work/edition" --preview
python3 -m knowledge check "$work/edition/catalog.json"
python3 -m knowledge read --catalog "$work/edition/catalog.json" --preview --locale pt-BR learning-object:seedling-stages/compare/folha
```

1. Review `before.html` before saving. It stands alone. It lists both sizes, catalog revision,
   rights status, language totals and every missing required field with its actual language.
   `plan` emits JSON. Use `--catalog PATH` for another trusted v1 file or six-file directory.
   Use the same catalog and build throughout. Without `--preview` the normal guest path
   rejects the example, including its report. Never expose this flag in a guest interface.
2. Move the **whole** edition directory. Open `guide.html` for connections and data,
   `index.html` for English or `catalog-pt-BR.html` for Brazilian Portuguese in a browser
   that permits local files. Select a term, a new language and a return link. Each edition
   is a complete static document. Direct fragments, the links inside disclosures and explicit
   returns work without scripts in the browser fixture. The small v1 history script improves
   browser Back focus where allowed. Browser file policies and local file handling vary.
3. Print the reader and guide separately. Expect continuous paragraphs, a glossary,
   citations with URLs, attribution, revision, captions, numeric labels and the original
   data table. External articles require a connection. No source pages, external fonts,
   recordings, interactive labs or learner history are bundled.
4. For an update pass `--previous "$work/edition/catalog.json"` and the trusted new
   `--catalog` to each command. Choose new output paths. Check every old alias, direct
   depth, return and language before adopting the new copy. Keep the old directory intact.
   A failed write can leave a partial **new** file or directory. Verify again with a fresh
   destination. Do not assume printed or disconnected copies can be recalled.

## What is checked

- The [builder](package.py) validates v1 inputs, preserves the canonical catalog bytes,
  compares revisions on request and refuses stale translation material or withdrawn records.
  The reference reader continues to resolve originals independently. A maintainer can
  prepare a corrected catalog omitting unavailable translations through the editorial workflow.
  The packager never rewrites editorial records.
- Only known filenames are emitted. ZIP order, modes and time are fixed. Verification compares
  every byte with a trusted local rebuild before writing files. Changing code, Python or zlib
  can change the archive. This is a consistency check. It cannot establish who supplied a
  catalog, prove authenticity or grant permission. Use trusted inputs and a new private
  directory. There is no remote updater, signing service or archive extractor.
- [Link checks](links.py) enumerate each record, alias, depth and term, require matching
  per-passage switches and compare source citations with the catalog. They assume the
  project templates and CSS. They do not sanitize arbitrary websites. The generated HTML
  adapter intentionally stops on incompatible v1 navigation or citation markup.
- [Coverage](coverage.py) counts a shared field once. It includes labels, explanations,
  relation reasons, scopes, criteria, hints, level titles and bodies, captions and column
  headings. Optional synonyms, identifiers, source addresses, literal cells and interface
  wording are outside that denominator. Presence can include unreviewed machine text.
  Consult `catalog.json` for exact originals, methods, source and translation revisions,
  decisions and attributions. `availability.json` carries the gap summary and rights flags.
- The [guide](guide.py) draws only the known fictional seedling count table at source
  revision 1. Both series show exact values on a shared scale starting at zero. Other tables stay
  tables. Each new visual requires an explicit semantic and rights check.

## Acceptance before distribution

- [ ] Supply a cleared public catalog and reviewed UI. Confirm every source, component,
      license, required credit, derivative change and language decision with the editorial owner.
      The plan always reports distribution unauthorized at this checkpoint.
- [ ] Compare the actual M2 guest view, M4 alternatives and M3 pilot against a moved copy.
      Confirm sizes and missing translations before download in the combined UI.
      Complete the [reader checks](../accessibility/reader-checks.md) in airplane mode.
- [ ] Exercise extraction, low storage, interruptions, updates, rollback, direct file access,
      printing, stale and withdrawn items on real phones and desktops. Agree how corrections
      reach owners of old downloads. This build holds one whole module in memory.
- [ ] Agree a future media manifest with the integration owner before bundling assets.
      Require per-asset permission, byte count, revision, alternatives and locale coverage.
      Preserve a complete linked text route when media is omitted. Use links only for
      citation-only material. Keep rights in the existing source of record.
