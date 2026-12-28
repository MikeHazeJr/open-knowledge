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
python3 -m offline verify-copy "$work/edition" --preview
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

## Check an update and recover from an interruption

Keep the prior folder, ZIP and trusted source until the replacement works.
If you use [Studio](../studio/README.md#privacy-and-portability), export
`records.learner.json` and `notebook.md` to a separate private location.
Both are unencrypted. Reading a module never needs these files. Restoring
a module does not import them, start recording or move a browser profile.

For a local exercise, continue in the same shell after **Try it**. The next
source is the bilingual draft of the example. Stop at the first failure.
Review the plan for coverage and space for the ZIP **and** its extracted
files, in addition to the previous copy.

```sh
previous="$work/edition/catalog.json"
source=content/example/bilingual
python3 -m offline plan --catalog "$source" --previous "$previous" --preview
python3 -m offline pack "$work/edição local.zip" --catalog "$source" --previous "$previous" --preview
python3 -m offline verify "$work/edição local.zip" --catalog "$source" --previous "$previous" --preview
python3 -m offline restore "$work/edição local.zip" "$work/updated" --catalog "$source" --previous "$previous" --preview
python3 -m offline verify-copy "$work/updated" --catalog "$source" --previous "$previous" --preview
```

`restore` reads back every generated file before reporting success.
After a move, run `verify-copy` with the new path and the same trusted
source and build. It reads only the expected files. It leaves extra files
alone and cannot certify the folder for sharing. Use the original source
for comparison, even if the copy contains its own `catalog.json`.

| If this happens | What to do |
| --- | --- |
| ZIP missing, incomplete or for a different revision | Keep using the prior edition. Get a complete matching archive or rebuild it at a fresh path. Run `verify` before restoring. |
| Disk fills or `verify-copy` fails | Leave the partial folder alone. Free enough space and repeat `restore` and `verify-copy` with an unused directory. Do not mix files from two revisions. |
| Compatibility check fails | Keep the prior copy. Reconcile revision history and stable addresses with the editor before retrying. |

To recover the original example independently in the same shell, use a new
folder. This does not install an older revision over a newer one.

```sh
python3 -m offline restore "$work/reading.zip" "$work/recovered" --preview
python3 -m offline verify-copy "$work/recovered" --preview
python3 -m knowledge read --catalog "$work/recovered/catalog.json" --preview --locale pt-BR learning-object:seedling-stages/compare/folha
```

**Se a cópia falhar**, continue usando a edição anterior. Confira o arquivo
ZIP e o espaço disponível. Restaure a edição em uma pasta nova e verifique
os arquivos com `verify-copy`. Guarde as duas exportações do Estúdio em
outro local privado.

### Rehearse the pilot revision change

```sh
CHROMIUM_PATH="" python3 -m accessibility.check_offline_recovery --preview
CHROMIUM_PATH="" python3 -m unittest -v accessibility.test_offline_recovery
```

The [diagnostic](../accessibility/check_offline_recovery.py) labels a
synthetic update in both languages, keeps draft decisions and rejects
the old workshop pairing. It saves an already generated text ZIP from a
keyboard-operated test link in offline Chromium, moves and renames the
archive, and compares it with a trusted rebuild. It checks a stopped
transfer, a partial folder, recovery of both revisions and the same passage
from a fictional learner export. Notebook bytes are opaque. The diagnostic
deletes its own temporary copies and prints only aggregate fixture results.
The [tests](../accessibility/test_offline_recovery.py) also simulate a full
disk. The browser uses an in-memory Blob. Hosted delivery, direct file
opening, Studio import and physical storage limits need separate evidence.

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

## Inspect the combined reader and media

Use the repository's Python and Chromium setup, plus Node as described in
the [workshop instructions](../activities/README.md). From the project root,
run the [diagnostic](../accessibility/check_offline_media.py). It prints a
JSON report and removes its temporary copies. It takes no learner files,
media URLs or arbitrary catalogs.

```sh
python3 -m accessibility.check_offline_media --preview
python3 -m unittest -v accessibility.test_offline_media
```

1. The [input checks](inspection.py) pack the [bilingual draft](../content/example/README.md)
   for local inspection. They verify and restore the ZIP, reload the restored
   catalog and rebuild a byte-identical archive. The guest builder must refuse it.
   The reader check compares every launch-language depth with that catalog without scripts.
2. Atlas and the generic activity component read the restored records through
   the [reader test host](../reader/tests/check_activity.py). The in-memory
   example mode preserves the draft warning, wording, revisions and decisions.
   No Atlas document is saved. Both tables and both linear readings must
   pair each column label with the same value. A definition detour returns
   to the exact term before a language switch.
3. The [worked workshop](../activities/INTEGRATION.md) still requires the
   original example. The observation tables must match between fixtures.
   Check both models in English and Brazilian Portuguese, including captions,
   transcripts, descriptions, silent reduced-motion playback, linear data,
   keyboard interaction, touch simulation, language changes and Back.
   Arabic exercises a separate test page. The [five original visuals](../activities/ASSETS.md)
   have pending rights. Keep them and their scripts outside the text ZIP.
   A citation authorizes no copying. No part of this check grants distribution rights.

Add `--probe-files` to check direct opening of the restored reader where
permitted. If policy blocks it, leave that policy in place. The report
distinguishes the block from a missing or broken file and gives terminal
commands in both languages. For example, to read the same passage without a browser,
use one of these local commands.

```sh
python3 -m knowledge read --preview --catalog content/example/bilingual --locale en learning-object:seedling-stages/compare/folha
python3 -m knowledge read --preview --catalog content/example/bilingual --locale pt-BR learning-object:seedling-stages/compare/folha
```

**Para ler sem navegador**, mantenha a política de segurança e use o segundo
comando. A saída em JSON inclui o texto do trecho, a definição de *folha
verdadeira* e o endereço de retorno. O conteúdo ainda aguarda revisão.

Use `--require-files` when a policy block must fail the run. Without a probe
the report says `not-tested`. A nonempty `findings` list also returns status 1.
Check the specific routes and browser in the report. A failure before all
checks finish leaves no complete report.

With compatible Playwright engines installed, add `--browser webkit` or
`--browser firefox`. All page requests are restricted to exact in-memory
responses. The diagnostic starts no web server. Only direct probes use
file URLs. Keep generated reports outside Git.

### Verify the offline transition

`browser.configuredOfflineAtStart` records the context option. Chromium
starts with this option enabled. Other engines may reject even intercepted
requests in that mode, so they load the in-memory response first.
`atlasActivity.reportedOnlineAtLoad` records each Atlas document's initial
`navigator.onLine` value, before any correction. Chromium 151 can report
online even when the browser blocks real requests.

If a document in the offline context reports online, the harness switches
the context online and back offline while the in-memory route stays closed
to outside requests. Every opening must then report exactly `false` before
interaction. This is the guarantee recorded by `browser.offlineFrom`.
The activity also checks the flag during each language and return path.

To compare the pinned headless shell with a system Chromium, use the
project's Playwright version and substitute the local executable if needed.
Check the engine version in each report.

```sh
python3 -m playwright install --only-shell chromium
CHROMIUM_PATH="" python3 -m unittest -v accessibility.test_offline_media
CHROMIUM_PATH="" python3 -m accessibility.check_offline_media --preview
CHROMIUM_PATH=/usr/bin/chromium python3 -m unittest -v accessibility.test_offline_media
CHROMIUM_PATH=/usr/bin/chromium python3 -m accessibility.check_offline_media --preview
```

The [transport regression test](../accessibility/test_offline_media.py)
uses a separate page and one loopback-only URL. Chromium must refuse it
with `ERR_INTERNET_DISCONNECTED` at startup and after each fixture opening.
The listener must receive exactly one request when the test enables the
online control. This verifies browser emulation. Direct file access,
physical disconnection and assistive technology require separate checks.

## Reopen the pilot with its string workshop

This is a **private draft inspection**. It accepts only the fixed
[pilot and workshop pairing](../reader/WORKSHOP.md). Use the verification
environment with Node and Playwright. From the repository root run

```sh
python3 -m accessibility.check_pilot_offline --preview --manifest-only
CHROMIUM_PATH="" python3 -m accessibility.check_pilot_offline --preview
python3 -m accessibility.check_pilot_offline --preview --browser webkit
python3 -m unittest -v accessibility.test_pilot_offline
```

The [builder](pilot.py) verifies and restores the text ZIP, imports its
catalog and reproduces the archive byte for byte. The ZIP stays text-only.
Both ordinary builders must refuse the draft. Only a temporary copy gains
the workshop entrance, local links and two text alternatives. The builder
moves that copy to a different directory with spaces and an accented name,
then reopens every file against the trusted in-memory manifest. The JSON
lists file sizes and SHA-256 digests, lesson and translation revisions,
paired source digests, expected trial settings and 13 return addresses.
No workshop asset has distribution permission. The command keeps no output
directory or learner state.

The [browser check](../accessibility/check_pilot_offline.py) runs a fresh
390-pixel-wide context per interactive journey. It refuses storage, accepts
only the moved bytes in memory and checks offline state before interaction.
It follows `question:higher-note/change/model` to the deeper concept, changes
0.5 m to 1 m, compares 100 and 50 Hz, changes languages twice and follows
both returns and Forward. A fresh context must start at 100 Hz. The
script-free route checks all 320 data rows and four caption/transcript pairs
per language. A keyboard path opens the 1 m, 40 N, 4 g/m row.

Read `cold` separately from `afterLoad`. A failed cold navigation returns
status 1 even if loaded documents work offline. In that case the text pages
are tested individually and `linkedOfflineReturn` remains false. See the
[transport check](#verify-the-offline-transition) for Chromium's initial
online reading. This emulation does not establish device or file support.

Add `--probe-files` to a browser run for **one** direct `file:` opening of
the moved pt-BR term, last. A policy block returns `blocked-by-policy` and
status 1. Keep the policy in place. To read the source term locally without
a browser, use either command below. These return the draft text in JSON.

```sh
python3 -m knowledge read --preview --catalog content/pilot --locale en question:higher-note/change/model
python3 -m knowledge read --preview --catalog content/pilot --locale pt-BR question:higher-note/change/model
```

**Para ler sem navegador**, use o segundo comando. O trecho inclui a
definição de *frequência fundamental*. O conteúdo ainda aguarda revisão.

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
