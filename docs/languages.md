# Languages in the v1 contract

A concept keeps one ID across languages and across changes in wording.
Authors may originate any record in their own language. English and Brazilian
Portuguese are both required for launch. The M1 examples exercise the contract.
The partial language editions and their controls have **no human linguistic
approval**. They cannot count toward launch coverage.

The [publication checks](integration.md#published-lesson-checks) apply to
every lesson and depth in every official language. At launch these are
`en` and `pt-BR`. Arabic tests right-to-left layout. Adding a language tag
to a development manifest does not designate an official language.
Show the complete edition in the selected language. Never count a fallback,
an untranslated field or an outdated version as completed support.

## Author a record

1. Declare the language in [the manifest](../content/example/manifest.json).
   Use a UTF-8 autonym such as “Português do Brasil” and a base direction of
   `ltr` or `rtl`. The v1 [BCP 47](https://www.rfc-editor.org/rfc/rfc5646)
   subset is a two- or three-letter lower-case language, optional title-case
   script, optional region (two capitals or three digits) and optional
   lower-case variants. Examples include `pt-BR`, `ar`, `es-419`,
   `zh-Hant-TW` and `sl-rozaj`. Use canonical editorial spelling, no repeated
   variants and at most 128 characters. The validator checks shape, not the
   live language registry or linguistic appropriateness. Extensions and
   private-use subtags are outside this first storage profile.
2. Set the record's `sourceLocale`. Supply that language on every label,
   summary, level title, body, table caption and header, criterion, hint and
   scope that applies. The package's own `sourceLocale` plays the same role
   for domains, lenses, relationship labels and link explanations. The
   package's `defaultLocale` sets the initial view only. Neither value
   dictates the original language of individual records.
3. Keep link aliases short, globally unique and permanent. Add optional
   `vocabulary` maps for Unicode search synonyms. They can differ between
   languages, can name several concepts and need no equivalent in the
   original language. Use the concept ID and domain to disambiguate.
4. Keep the same level and term anchors across versions. A body is an
   ordered list of plain strings, inline concept references and optional
   isolated expressions. A term may move in the sentence. Its anchor, target
   ID and depth must stay together. For an embedded name or expression use a
   separate run such as `{"text":"x − 3","lang":"zxx","dir":"ltr"}`.
   Here `zxx` denotes non-linguistic material. Do not use markup in prose.

See `question:seed-outline/sketch` in [records.json](../content/example/records.json)
for a Portuguese original with no English version. The plant and algebra senses
of “raiz” and “جذر” use the same two IDs as the English senses of “root”.
The original lesson
`learning-object:seedling-stages/compare` is indexed under “germinação”.
Its fictional measurement of 2.5 cm is written “2,5 cm”. The English view
labels the missing counterpart. Adding an English translation does not change
the route or the term anchor `folha`.
The table activity `learning-object:two-checks/predict` includes a Brazilian
prompt and column headings, an Arabic version and fictional observations.
Its numeric cells are strings for lossless interchange. Carry units in headings
and keep machine values separate from formatted output in future simulations.

## Translate and review

For every non-original language present on any field, add exactly one entry
per `(target, locale)` to [translations.json](../content/example/translations.json).
Use the permanent record ID or `catalog` for the taxonomy and links. The v1
format can represent partial translations for development. The entry covers
every field of that target in the specified language, including vocabulary.
Metadata without matching text, text without metadata and a translation of
an original into itself fail.

- Name the exact `sourceLocale` and `sourceRevision` and the method
  (`human`, `machine-assisted` or `machine`). Keep the translator or public
  role as `editorial.author`. Track separate rights, revision, review
  state and approval. Preserve the original's risk tier.
- On a translation edit, advance its revision and remove its approval.
  On an original edit, advance the original revision and reset dependent
  translations for review. A source update cannot silently renew an old
  translation. Never claim a machine draft is reviewed because the source is.
- Recheck against the exact original. Require an independent reviewer,
  a public-safe `approval.languageQualification` and the normal subject
  qualifications for the tier. Verify people and their competence outside
  the catalog. The format verifies declared metadata only. See the
  [review procedure](editorial.md#review-and-corrections).
- Keep unapproved contributions in private drafts. Authors may continue
  working on an original in any language. Hold a proposed lesson revision
  until every required edition is complete, current, independently reviewed
  and cleared for use. Omitting a required translation and its ledger entry
  cannot satisfy publication review. Keep drafts out of public search, mirrors
  and caches. Published packages containing unapproved, withdrawn or stale
  translations fail ingestion. The last valid publication remains open to
  everyone unless withdrawn.

## Read and switch

In development previews and exceptional legacy gaps, label and announce any
fallback and keep the requested language selected for further navigation.
Leave every published level open without a learner eligibility check.

`Reader.read(target, locale)` resolves each field separately. It tries a
case-insensitive exact tag, then removes the rightmost subtag successively,
then tries the configured default, then this field's original. This is a deliberately small
[lookup policy](https://www.rfc-editor.org/rfc/rfc4647.html#section-3.4).
It does not guess a different region. In preview, stale or withdrawn translations
are skipped. Current drafts are identified as such. For optional vocabulary
with no applicable entries the result is an empty list.

For example, `es-MX` can select `es` for a title and `pt-BR` for its body.
A `pt-PT` request does not automatically select a Brazilian translation.
A Brazilian original remains readable with an explicit fallback notice.
Show the requested and actual languages, including for the explanation of
an edge, a definition inside another language or an untranslated table.

Each selected text has `text`, `requested`, `lang`, `dir`, `fallback`,
`sourceLocale`, `sourceRevision`, `method`, `review` and `revision`.
Levels carry these metadata alongside `body`. A linked term inherits the
body language for its spelling and has independently localized `definition`,
`label` and subject context. `details` contains the remaining fields with
localized text resolved. `links` includes stable types plus localized `label`
and `why`. Use the full bundle, never a reader response, for lossless editing.

Use [page and passage languages](https://www.w3.org/International/questions/qa-html-language-declarations),
[base direction](https://www.w3.org/International/questions/qa-html-dir) and
[bidirectional isolation](https://www.w3.org/International/articles/inline-bidi-markup/).
The offline proof uses native links, autonyms, `hreflang`, `lang`, `dir`,
`bdi`, localized visible notices and ordinary fragment focus. A switch
points to the corresponding canonical heading, level or term in the other file.
A term's switch links are inside its disclosure. The source language, any
fallback and the return destination should be understandable without color,
hover or an account. M2 must preserve context on nested detours and provide an
equivalent accessible language control. M6 must test actual pronunciation,
reading order, high zoom, devices, offline caches and human comprehension.
The inspection tool has draft controls for four languages. Other originals
can use a parent language for controls or labeled English controls.

## Find and format

`Reader.meanings(word, locale)` compares complete resolved labels and synonyms
using [Unicode normalization](https://www.unicode.org/reports/tr15/), case
folding and the Turkic dotted-I distinction. In Brazilian Portuguese,
accentless typing such as “cotiledone” can retrieve “Cotilédone”. Exact
matches take precedence. Only accentless input can trigger the secondary
match, so “avó” and “avô” stay distinct. Preserve
spelling in display, IDs and exports. Return every matching sense with its
domain in catalog order. Full-text ranking and linguistic segmentation
belong to M2.

The optional [browser adapter](../knowledge/intl.mjs) uses the standard
[ECMAScript Internationalization API](https://tc39.es/ecma402/). It consumes
resolved pages in the chosen locale. Its collation and presentation depend
on the host's locale data. Verify supported locales and do not persist
formatted strings as data. The static files require no script.

```js
import { displayFor } from './knowledge/intl.mjs'
const br = displayFor('pt-BR')
console.log(br.measurement(2.5, 'centimeter'))       // 2,5 cm
console.log(br.number(1234.5), br.date('2026-12-28'))  // 1.234,5 28/12/2026
// With Reader pages in pt-BR, br.meanings(pages, 'raiz') returns both senses.
```

Dates here are date-only catalog values, formatted in UTC. Personal instants
in a journal need the learner's own time zone. M6 should use
[Unicode locale data](https://unicode.org/reports/tr35/) to qualify
numbers, units, dates and region-sensitive presentation. M3, M4 and M7
must include originals and localized explanations, navigation, activities,
feedback and alternatives in human language review. Check Brazilian usage
with competent Brazilian Portuguese speakers. A flag, a generic Portuguese
label or fallback text cannot certify that coverage.
