# Curate a reference without copying the work

The canonical reference library is a view of the selected v1 `source:`
records, their authored and locator rights, and the evidence edges that
point to them. Run `python3 -m authoring library --catalog content/example`.
With `--store STORE` the same view includes local rights evidence. A
source with an empty evidence list supports no claim in the package.
There is no public library feed in this lane.

## One item at a time

1. Select a useful freely readable resource. Inspect the exact edition,
   language, title, identifier, version, publisher and passage. A link
   can still lead to a paywall, a changed edition or an inaccessible file.
   Check it manually. Record the current date only after doing the check.
2. Search the v1 sources first. Reuse a matching ID. Distinguish other
   editions, translations and individual figures. Compare a suspected
   duplicate by identifier, title and scope. The offline checks flag
   URLs with equivalent hosts and fragments, DOI variants, and shared
   labels. They do not merge distinct meanings.
3. Create or edit a v1 source with a public-safe title, original summary,
   publisher, HTTPS URL, dates, public author alias, authored rights and
   separate `reference` / `citation-only` locator rights. Cite a precise
   section on a claim's `evidence` link only if it bears on that proposition.
   Give its stance and explain the limits. Keep supporting, qualifying and
   contradictory material visible together. A broken or restricted source
   goes back for correction. Use a stable public URL. The local checks reject
   embedded credentials and common signed-link or personal parameters.
   Inspect every link manually for other private information.
4. Attach evidence for **every source**, including pointers, in `references`
   in the private checkout. `status` lists missing entries under
   `sourcesAwaitingEvidence`. Final review waits for a deliberate use decision
   for each. Use the exact work's notice and the current terms URL. Record
   exceptions, components, provenance and credit. Check every image,
   caption, translation, dataset and excerpt separately. Never mark
   permissions on the strength of free access, a catalog badge, a search
   result, a website footer or a machine summary.
5. A rights reviewer must check authority, attribution, notices, evidence,
   scope and compatibility for this particular use. A moderator checks
   privacy, age suitability, independence and third-party rights. An owner
   makes a separate decision on a specific reviewed selection. No software
   or project content license has been chosen by this lane.

## Discovery and worked examples

The [Open Textbook Library discovery policy](https://open.umn.edu/opentextbooks/discovery)
dedicates its **bibliographic records** under CC0. For one already selected
record, use its canonical page plus `.json`, for example
[Biology 2e metadata](https://open.umn.edu/opentextbooks/textbooks/biology-2e.json).
Run `python3 -m authoring library --otl FILE` on a local single-record
response. The importer allowlists basic facts and the record link. It
ignores reviews, descriptions, download formats and the catalog's item
license assertion. Keep the raw response out of the project. Batch responses
are refused. The output always starts at unverified, link-only.
For record 167 the title is `Biology` and the edition statement is `2e`.
The importer preserves both separately. The raw language code `eng` is a
cataloging clue. Verify the selected work and choose the appropriate v1
language tag on the item form.

Run `python3 -m authoring library --examples` or add `--examples` when
generating a private desk. [These six intake exercises](examples/intake.json)
were checked against the linked notices on 2026-12-28. They have no
project IDs, imported files, grants, human approvals or course placements.
Their conditions are leads to recheck. The intended default is a link.
The exercises give institutional credits and point to individual credits
on the item pages. Confirm the actual creator, attribution wording and
required notices privately before reuse. A credit pointer alone is insufficient.

| Item | What to verify | Handling in this lane |
| --- | --- | --- |
| [Biology 2e, OTL 167](https://open.umn.edu/opentextbooks/textbooks/biology-2e) | The index lists Attribution. The current [publisher preface](https://openstax.org/books/biology-2e/pages/preface) states BY-NC-SA 4.0 and additional notices. | Keep just the citation. Resolve differences against the exact edition and proposed use. |
| [College Physics 2e](https://openstax.org/books/college-physics-2e/pages/preface) | The current publisher preface states BY-NC-SA 4.0. Follow the edition's art credits and [publisher guidance](https://help.openstax.org/s/article/Openstax-textbook-licensing-and-customization). | Link only. Do not include art, covers or book files. |
| [Produção de sementes e mudas florestais, cap. 12](https://books.scielo.org/id/8xvf4/pdf/almeida-9788574554402-12.pdf) | Front matter of this 2016 chapter specifies BY 4.0 with exceptions. [SciELO Livros](https://books.scielo.org/faq/) indexes commercial and open titles. | Verify each passage and any exceptions before considering a text adaptation. |
| [Cordel on plants, eduCAPES 601014/2](https://educapes.capes.gov.br/bitstream/capes/601014/2/Cordel_As%20plantas_nossas_e_de_todo_mundo.pdf#page=3) | This Portuguese work specifies BY-NC 4.0 on its own pages. | Link only. A repository entry cannot establish unrestricted reuse. |
| [Apollo 11 Command Module, Smithsonian 3D](https://3d.si.edu/object/3d/command-module-apollo-11:d8c6457e-4ebc-11ea-b77f-2e728ce88125) | The selected model identifies CC0 and an asset-specific public-domain notice. Check the precise file and [other rights](https://www.si.edu/openaccess/faq). | Record credit and identity. Keep the media out of v1. |
| [Navy bean germination photograph](https://commons.wikimedia.org/wiki/File:Navy_Bean_Seed_to_Seedling_Germination.jpg) | Match the 2021-02-01 file revision and photographer to the BY-SA 4.0 notice. [Commons reuse guidance](https://commons.wikimedia.org/wiki/Commons:Reuse) requires checking each file. | Link only. The file's rights differ from the structured metadata. |

## Optional string references

Run this [offline inspection](string_links.py) from the repository root.
It pins the six pilot files at `36cd2de94164fd4c94987ee2c7024875d866a1e0`
by their combined catalog digest. The script creates a temporary M7 journal,
edits a copy and prints the two proposed cards and remaining holds. It removes
the journal on exit. The [reader check](tests/check_string_links.py) also
needs the project's Chromium test setup.

~~~sh
python3 -m authoring.string_links
python3 -m unittest -v authoring.tests.check_string_links
~~~

The [two intake examples](examples/string-links.json) use provisional IDs
only in that copy. Neither URL matches an existing pilot source. Preserve
`source:strings` and its four UNSW evidence links. The existing
`source:phase` points to *University Physics Volume 1*, a different book.

- **Brazilian Portuguese** · `source:ufmg-corda-2024` points to the
  [UFMG lab note](https://www.fisica.ufmg.br/ciclo-basico/wp-content/uploads/sites/4/2024/11/Ondas_Estacionarias_em_uma_corda-atualizado_2024.pdf#page=1),
  2024 update, page 1, equations (1)–(3) and figure 1. No reuse grant
  was verified for the note or its figure.
- **English** · `source:openstax-physics-13-3` points to
  [OpenStax Physics, section 13.3](https://openstax.org/books/physics/pages/13-3-wave-interaction-superposition-and-interference),
  *Standing Waves*, figures 13.15 and 13.16. The [preface](https://openstax.org/books/physics/pages/preface)
  mentions BY 4.0. The attribution notice specifies noncommercial and
  ShareAlike conditions for OpenStax material including art. Individual
  captions and rights need separate checks. No blanket license was assigned.

On 2026-12-28 the indexed pages identified these locators. HTTP HEAD
returned 200 for the two items and the preface. That check does not
establish ongoing access, accessibility, permission or scientific review.
Both cards describe the language and connection requirement in English
and Brazilian Portuguese. They carry citation-only locator rights, unknown
item rights and pending rights for the draft notes. No external file,
figure or textbook passage is included.

For local inspection start at `concept:standing-wave/deeper/rates`.
Follow the term to the harmonic series, open References and search for a
card by title. Back returns to the matching result and then the harmonic
series. The term return restores the original anchor. The test uses the
reader's in-memory example envelope with the draft decisions intact. It
opens only local cards, leaving the external links untouched.

The temporary catalog has 47 sources and the same 206 links. Both new
cards have empty evidence lists. v1 has no optional reading relation,
so no association, claim or lesson was added. The 45 existing sources
still need their own item forms in this journal. Link checks, rights,
independent subject and language review, and a separate owner decision
remain open. There is no coverage credit, guest edition or offline release.

## Private evidence form

Only the selected v1 `source` ID identifies an item in the project.
`references` is a local list of rights checks. This example shows the
shape for a fictitious link with unknown work rights. Never use its
metadata as evidence. Fill it from the real work. A changed title, URL,
publisher or source revision requires correcting the binding.

~~~json
{
  "source": "source:card",
  "revision": 1,
  "use": "link-only",
  "resource": {
    "kind": "chapter",
    "title": "Card",
    "edition": "Test edition",
    "identifier": "Fictional chapter 1",
    "publisher": "Fictional desk",
    "locale": "en",
    "url": "https://example.org/card",
    "credit": "Fictional desk, Card, test edition",
    "metadata": {
      "source": "https://example.org/card",
      "license": "citation-only",
      "evidence": "https://example.org/card"
    },
    "rights": {
      "license": "unknown",
      "evidence": "https://example.org/card",
      "locator": "Test notice",
      "exceptions": "No reuse rights established",
      "checked": "2025-01-01"
    }
  }
}
~~~

If no numbered edition exists, describe the precise page or version and
its checked date. When an item lacks a clear grant, record where you
looked and the unresolved limitation. Keep the use at link-only.
The dates and identifiers in the form are claims to inspect. A verified
license identifier needs the exact `rights.terms` URL. Unconfirmed terms
stay `unknown` or `restricted`. A metadata CC0 claim here is limited to OTL
discovery records. The `resource.credit` is a starting attribution, subject
to checking the original credit line and all notices. Keep actual contributor
permissions and sensitive records elsewhere.

| Proposed `use` | Local handling |
| --- | --- |
| `link-only` | A pointer and original commentary only. No component, file or adaptation grant. |
| `reuse` | Describe the exact private use in `scope`. Keep the selection on hold for distribution. |
| `redistribute` | Identify the unmodified component in `scope`. v1 has no complete file or reprint contract. Keep on hold. |
| `remix` | Describe changes in `scope`. For text, `right` must name an individual v1 adaptation used by the resulting entry. Match exact credit, original URL, changes and supported terms. Media stays on hold. |

For proposed media beyond a link, add an `asset` descriptor with
`sha256` for the exact externally held file and `alternative` as a
language-to-text map. Audio and video need a `transcript` map. Video also
needs a `captions` map. Cover both officially supported languages, English
and Brazilian Portuguese. Never attach the file here. Actual equivalence, timing and
permissions require human checks and the shared media contract. To proceed
with a citation alone, remove the copied component from the material,
return the binding to link-only, remove unused adaptation grants, and
repeat review.

## Compatibility policy

The display separates a summary of license conditions from this project's
narrow v1 policy. Only exact [BY 4.0](https://creativecommons.org/licenses/by/4.0/)
and [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) are
representable for cleared v1 material. Preserve source, credit, relevant
notices and change history. A dedication cannot establish control of
someone else's rights.

Review the actual conditions for [BY-SA](https://creativecommons.org/licenses/by-sa/4.0/),
[BY-NC](https://creativecommons.org/licenses/by-nc/4.0/),
[BY-NC-SA](https://creativecommons.org/licenses/by-nc-sa/4.0/),
[BY-ND](https://creativecommons.org/licenses/by-nd/4.0/) and
[BY-NC-ND](https://creativecommons.org/licenses/by-nc-nd/4.0/).
ShareAlike, NonCommercial and NoDerivatives each raise distinct questions
for translations, combinations and distribution. v1 holds those proposed
uses. Never downgrade terms, confuse a collection with an adaptation or
assume an educational use satisfies every condition. Ask the designated
rights reviewer to resolve any uncertainty before further use.
