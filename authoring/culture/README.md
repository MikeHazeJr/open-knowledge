# A cultural library alongside the Atlas

**Private inspection · Consulta privada.** Browse [five proposed links](slate.json)
to plays, stories, art and historical scores. Inspect a specific edition,
follow a draft concept and return. No work, recording or translated edition
is included. The shelf adds no reviewed content or milestone credit. The
curriculum, guest search, public and offline builds and reader remain unchanged.

## Open the inspection

From the repository root generate a new private HTML file outside the checkout.
Use a private directory outside any web root. Each run needs a new filename.

```sh
desk=$(mktemp -d)
python3 -m authoring.culture.inspection "$desk/culture.html"
```

Open the file in a browser that permits local files. With JavaScript on,
select **PT-BR**, search for `referencial`, open **A grande onda de
Kanagawa**, then **Referencial**. The selected term is marked in its draft
paragraph. Return to the work and then to the same filtered list. Open
**Dados de referência** to inspect the source and policy. The archive links
open external sites in new tabs only on request. No accounts or history needed.

Without JavaScript, use **Português do Brasil** or **English** to move
between the two lists. Tab to a work and press Enter or Space to expand
the edition, rights, source links and draft concept. **Back to work**
returns focus to its title. Use the browser's Find command for text search.
Filters and live search require JavaScript.

Em **PT-BR**, filtre por categoria e por idioma ou notação. Experimente
`historias sem data` sem acentos. O ano da coletânea e o da edição digital
aparecem separadamente. A troca de idioma muda a interface e as explicações.
As obras permanecem nas línguas indicadas. As capas são ilustrações originais
da biblioteca. A análise de direitos continua pendente nos EUA e no Brasil.
Não há autorização para distribuir os materiais.

Sem JavaScript, escolha **Português do Brasil**. Use Tab para chegar ao
título e Enter ou Espaço para abrir ou fechar os detalhes. **Voltar à obra**
leva o foco de volta ao título. Para buscar, use a opção Localizar do navegador.

The [builder](inspection.py) accepts only the pinned slate, [display notes](notes.json)
and pilot digest. It writes a new owner-only file containing the five records,
the five bilingual concept excerpts and original [decorative motifs](motifs.svg).
The [native lists](fallback.py) and interactive shelf use the same snapshot
and [interface labels](labels.json). At narrow widths the search hint
shortens while the full accessible name stays the same.
It embeds no remote assets. Search and filters stay in memory. The local
fragment contains language and fixed IDs only. A browser can retain visited
addresses. The page never writes learner state or sends search terms.

## Entry proposal for the reader owner

This inspection builds against `9900644f6fd7adfad72f2a49a9f88c499857f68c`.
After independent review, a **private** Atlas inspection could offer a
separate “Cultural library · Draft” / “Biblioteca cultural · Rascunho” link
beside References. Use an explicitly supplied sibling `culture.html`, open
in a new tab with `rel="noopener noreferrer"`, announce the new tab, and
keep the exact reader passage, focus, query and language in the original tab.
Hide the entry when the sibling is absent. Do not include it in guest builds.

- Shelf entry uses `culture.html#en` or `culture.html#pt-BR`.
- Work and edition use `#pt-BR/work:hokusai-kanagawa/edition:met-jp1847`.
- To open the local concept excerpt append `/concept:reference-frame/idea/place`.
  Only the five exact work, edition and target combinations resolve. There is
  no caller-supplied return URL or external redirect.
- Each `exhibit` in the display notes has a proposed stable ID and two titles.
  The enclosing work, edition and pinned concept supply the prospective
  connections. No exhibit has a renderer, media, active link or permission.

M2 and the integration owner would check the handoff in both locales,
including the keyboard return and a blocked-storage session. Guest inclusion
requires separate rights, editorial, accessibility and owner decisions.

## First shelf for review

Evidence observed on 2026-12-28 at [this project revision](https://github.com/MikeHazeJr/open-knowledge/commit/bf81a67a046fba77447b00f21bbee65ffa8e65c8).
Each link points to an institutional page. No works or media were imported.
The evidence is a starting point for a rights reviewer.

| Work and exact object | What the record establishes | Open check |
| --- | --- | --- |
| [Shakespeare, First Folio](https://www.folger.edu/explore/shakespeare-in-print/first-folio/bookreader-68/), London, 1623 | Folger copy 68, STC 22273 Fo.1 no.68. [WDL at the Library of Congress](https://www.loc.gov/item/2021666879/) identifies the same copy and reports no known restrictions. | Match the actual image to its provider. Verify image, engraving and transcription rights separately. The Folger reader crops pages. [Modern Folger texts have separate terms](https://www.folger.edu/copyright-policy/). |
| [Beethoven, Op. 10 No. 3](https://www.loc.gov/item/2023826698/), LCCN 2023826698 | Oliver Ditson, Boston, 1876. The item's Rights & Access statement identifies the sheet music collection as public domain. | Verify this imprint, editor, marks, missing leaves and digital copy. |
| [Beethoven, Op. 31 No. 2](https://www.loc.gov/item/2023826834/), LCCN 2023826834 | A distinct 1876 Boston printing by Oliver Ditson with the same collection notice on its own record. | Check the exact pages and additional contributors independently. No performance or recording is included. |
| [Hokusai, Under the Wave off Kanagawa](https://www.metmuseum.org/art/collection/search/45434), JP1847 | The Met marks this impression public domain. Its [Open Access policy](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access) applies CC0 to eligible images and basic data. | Match a specific open image and the museum credit before selection. Exclude site essays, audio and other impressions. |
| [Machado de Assis, Histórias sem data](https://www.gutenberg.org/ebooks/33056), eBook 33056 | The [Brazilian Academy of Letters](https://www.academia.org.br/academicos/machado-de-assis/bibliografia) dates the collection to 1884. The 2010 Portuguese eBook, updated in 2021, carries a US public-domain notice. | Identify the source printing and retain production credits. Check [territorial and trademark limits](https://www.gutenberg.org/policy/permission.html). Use the [canonical landing page](https://www.gutenberg.org/policy/linking.html). |

The three Library of Congress notices were read in indexed copies of the
institution's item records. Direct metadata requests returned HTTP 403.
`indexed-record` preserves this limitation. `record` denotes inspection of
the institutional page. Neither establishes future availability, access to the
entire work or file rights. An observation date is never a signed link check.

## What a record means

- Group results by stable `work`. Select each `edition.id` independently.
  Here each work has one candidate. `identifier` is the holding institution's
  identifier. Keep its title, edition statement, provenance, date precision,
  language, credit, record link and item-specific notice together. The country
  refers to this edition or object. A US-hosted eBook can contain Brazilian
  literature. The print has an approximate range in `issue` and no exact year.
- For a manuscript, distinguish an autograph, a copy and a later printing.
  Record repository, shelfmark, folio or page, hand or attribution and uncertainty,
  custody, publication history, scan provider and stable manifest or image ID.
  For scores also capture opus, part, arranger, editor, plate and imprint.
  For art distinguish the object, impression, photographer and reproduction.
  Leave unverified details unresolved. This shelf contains no manuscript.
- A translation gets a new edition ID, source edition and revision, target locale,
  translator, method, date, changes, separate terms, evidence and review.
  Preserve original spelling. `pt` describes the Portuguese source. `zxx` marks
  instrumental notation. Check words and inscriptions separately. English and
  Brazilian Portuguese labels, prompts and proposed alternatives are unreviewed
  machine drafts. They do not establish translated editions or accessible files.

## Further discovery work

Show an optional library view with a keyboard-operable list. Search title
variants, creator, collection identifier and opus. Offer filters for form,
language, date, accessible format and verified availability. Distinguish
original language from interface language. Keep accented text for display
and support searches such as `primeiro folio` in Brazilian Portuguese.
List the source, edition, limitations and required connection before a visit.
Open external sources only by choice, without embedding, tracking or prefetch.

A `connection` is a suggested detour with a reason in each language. It supplies
no evidence for a lesson claim. Preserve the exact selected edition, language,
lesson ID, depth, inline anchor, search position and keyboard focus on return,
even with history off. For example, the second sonata could lead back to the
term at `concept:timbre/idea/shape`. The five destinations are pinned to a
draft pilot digest. A later guest implementation must resolve each destination
against the approved catalog, hiding unpublished links. The library must
remain useful on its own.

## Before any guest listing or download

1. **Reconcile identities.** Match existing [M7 references](../REFERENCES.md)
   by identifier, URL and edition. Reuse an exact source ID. Request a new
   contract from the integration owner for distinct cultural objects and
   derivatives. Keep proposals outside v1 and the curriculum inventory.
2. **Review rights privately.** Record the rights holder or term basis,
   territory, publication and death evidence, law and date consulted, notice,
   exceptions, attribution, intended use and decision for each layer. Check
   work, edition, translation, arrangement, scan, metadata, descriptions and
   files separately. Revisit foreign publication, restoration, co-authorship,
   anonymous and posthumous material with a qualified reviewer.

   In 2026 the [US Copyright Office](https://www.copyright.gov/what-is-copyright/)
   identifies works published in the US before 1931 as public domain. Use
   this screen for the two 1876 Boston prints. Keep [recordings separate](https://www.copyright.gov/engage/musicians/).
   For Brazil, [Law 9.610](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html)
   arts. 14, 24 and 41–45 cover derivatives, attribution and integrity,
   the ordinary economic term of 70 years from January 1 after the author's
   death and special cases. The named creators' dates are leads for that
   screen. All US and Brazilian determinations remain pending. Assess every
   additional jurisdiction independently.

3. **Limit use.** All five proposals are link-only, pending live citation
   review. Hold reuse, redistribution, adaptation, caching and downloads.
   Uncertain permissions keep files out. For any future music rendering
   use only a clearly identified public-domain score edition at least
   95 years old or authorized user-supplied material. Inspect the actual
   pages and any editorial additions first. Never infer recording rights
   from the score. No music is fetched or rendered here.
4. **Check the experience.** Require independent subject and native language
   review in English and Brazilian Portuguese, including original metadata,
   source-revision alignment and equivalent alternatives. Test each proposed
   alternative with keyboard and assistive technology. Identify the language
   actually available at an archive. A published lesson still needs both full
   native versions. No external work is required to use a lesson.
5. **Gate each channel.** Follow [M7 governance](../GOVERNANCE.md) for conflicts,
   moderation and qualified review. For any future file, separately verify
   authorized bytes, SHA-256, format, size, accessibility, attribution, notices,
   restrictions and compatibility with the exact online or offline package.
   Require a separate owner decision for the exact revision, bytes, territory
   and channel. A changed source, grant or file triggers a hold and fresh
   review. Withdraw a disputed file from new bundles, preserve its history
   privately and publish a correction through the authorized process.

## Reproduce the planning checks

Run from the repository root.

```sh
python3 -m unittest discover -s authoring/culture -v
python3 -m unittest authoring.tests.test_library -v
python3 -m knowledge check content/pilot
```

Ten offline checks cover the pinned slate, guest and offline rejection, M7
citation holds, ten language-specific lesson resolutions, search examples
and thirteen rejected plan changes. The four inspection tests check projection,
eight additional mutations, script-free markup and private output.
The temporary M7 projection describes English
record pages with unknown file rights. It writes no source or review record.

With the development requirements, Chromium and Playwright WebKit installed,
run the [browser exercise](check_ui.py) against the generated bytes.

```sh
python3 -m authoring.culture.check_ui --screenshots "$desk/screens"
```

Omit `--screenshots` for checks alone. Use `--engine chromium` or
`--engine webkit` to isolate one engine. The test supplies the one HTML
response in memory, rejects other requests and verifies the addresses
without contacting the archives. It exercises desktop and mobile Chromium
and touch-enabled WebKit, including 320 CSS pixels, search, language,
filters, focus, concept anchors and territorial holds. At 320 CSS pixels
it measures both hints and checks keyboard navigation and the exact source
links with JavaScript disabled in both engines. It cannot establish
real-device behavior, assistive technology quality or direct file support.
Live source checks, rights, native language review, actual alternatives and
release remain open.
