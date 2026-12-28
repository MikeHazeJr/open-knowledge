# Review guide · Guia de revisão

**Unreviewed M8.1 drafts.** The bilingual material and the local checks
were machine-authored. All examples can be read directly. The catalog
contains no sign-in, unlocks, learner history, score export, third-party
asset files or approvals.

## What to investigate

| Question or project | Expected reasoning | Limit to preserve |
| --- | --- | --- |
| `question:mpt-farther` and `project:mpt-race` | 120/3 gives 40 cm/s. 150/5 gives 30 cm/s. Together the trips give 270/8 = 33.75 cm/s. Compare 40, 40, 40 with 60, 60, 0 cm in successive seconds. | The totals do not identify the final speed. The arithmetic mean 35 cm/s gives the trips equal time. |
| `question:mpt-stop` and `project:mpt-energy` | For 2 kg at speeds 2, 1, 0 m/s, the kinetic energies are 4, 1, 0 J. The thermal increases are 0, 3, 4 J. A constant opposing 2 N over 2 m gives −4 J. | Use straight translation and a fixed support doing no work. End sliding friction at rest. The thermal split is unknown. If 1 J later leaves the pair, keep 3 J inside and count that other joule once. |
| `question:mpt-middle` and `project:mpt-compare` | The 149 cm reading differs by +49 cm from 100 cm and −1 cm from 150 cm. Under the guaranteed 2 cm bound only the latter fits. At half a second an abrupt change model gives 75 cm and the steadily slowing rule gives 87.5 cm. The intervals are [73, 77] and [85.5, 89.5] cm. A reading of 81 cm misses both. | Exact times and fixed predictions are assumptions. A standard uncertainty does not supply a maximum error. Other rules fit the three readings. One disk record cannot identify a cause. |
| `question:mpt-next` and `project:mpt-cards` | With boundaries included, cards 1, 2, 3, 6 and 7 score. Exclude the edges to leave 1, 2 and 6. Uniform two-hit probabilities are 25/64 with independent replacement and 20/56 without replacement. Giving each miss two copies lowers the single-draw chance to 5/11. | Keep the recorded fraction, random draw and next physical trial separate. A film of successes alone is a selected sample. |
| `question:mpt-moon` | Name the release conditions and the precision limit in the mission account. Trace the orbital result to the investigators and find both kinds of uncertainty. | No detected difference under the reported conditions. Exact equality at arbitrary precision remains beyond the observation. |
| `question:mpt-bars` | At 6 mg per box the whole strips have 8 and 6 boxes. Hiding 5 on both leaves 3 and 1. The gap stays 2 boxes, or 12 mg. The ratios are 4 to 3 and 3 to 1. | The cropped lengths compare excess over 30 mg. To answer the timing question use the [original fictional table and its assumptions](RECONCILIATION.md). |

## Reproduce the technical checks

From the repository root, use the project Python environment, Playwright
and a local Chromium executable. The browser tests use in-memory files
and a network-disabled context. Set `CHROMIUM_PATH` to the executable if
it is outside the system search path. The large joined proofs take longer
to open than the individual pages.

~~~sh
d=content/starter/math-physical-theory
make verify
python3 -m unittest discover -s "$d/checks" -v
python3 -m knowledge check "$d"
python3 -m knowledge export "$d" | sha256sum
python3 -m authoring inspect "$d" --target question:mpt-bars
python3 -m authoring inspect "$d" --target question:mpt-bars@en
python3 -m authoring library --catalog "$d"
python3 -m authoring coverage --catalog "$d"
python3 -m accessibility.publication --catalog "$d" --preview
python3 -m offline plan --catalog "$d" --preview
~~~

The bars question was drafted first in Brazilian Portuguese. Inspect the
canonical ID for that original and append `@en` for the translation.
An explicit language suffix in the authoring trace selects a translation
record. The reading command takes `--locale` for either language.

To check the exact local archive and round trip, choose new temporary
destinations. Keep the archive, journal, HTML and JSON outputs private.

~~~sh
umask 077
work=$(mktemp -d)
python3 -m offline pack "$work/draft.zip" --catalog "$d" --preview
python3 -m offline verify "$work/draft.zip" --catalog "$d" --preview
python3 -m offline restore "$work/draft.zip" "$work/reading" --catalog "$d" --preview
python3 -m accessibility.check_reader --catalog "$d" --archive "$work/draft.zip" --preview --require-native
python3 -m authoring start "$work/desk" "$d"
python3 -m authoring status "$work/desk"
python3 -m authoring export "$work/desk" "$work/export.json"
python3 -m knowledge export "$d" > "$work/direct.json"
cmp "$work/direct.json" "$work/export.json"
~~~

To repeat the layout and detour checks, use the same local archive and
browser engines available on the inspection machine. The check first
verifies the ZIP against the trusted build. It allows requests only to
the in-memory edition files. Chromium also runs with simulated offline
status. Firefox and WebKit can reject that simulation before the request
reaches the local route, so their runs rely on request isolation alone.

~~~sh
tool=content.starter.math-physical-theory.checks.portability
python3 -m "$tool" --archive "$work/draft.zip" --engine chromium
python3 -m "$tool" --archive "$work/draft.zip" --engine firefox
python3 -m "$tool" --archive "$work/draft.zip" --engine webkit
~~~

For the optional two-catalog trial follow [the reconciliation guide](RECONCILIATION.md).
Run the following checks separately. Each must refuse an unapproved draft.
The normal reader must leave its output absent.

~~~sh
python3 -m knowledge read question:mpt-middle --catalog "$d"
python3 -m reader "$work/guest" --catalog "$d"
python3 -m offline plan --catalog "$d"
python3 -m accessibility.publication --preview --catalog "$d" --require-ready
python3 -m authoring coverage --catalog "$d" --require-complete
~~~

## What remains for people

- **Subject specialists** should verify units, axis signs, the fixed-support
  energy boundary, time sampling, model assumptions, interval interpretation,
  selection and replacement, the scope of both experiments, and the
  [evidence for every claim](SOURCES.md). Check that the activity feedback
  rewards a sound argument even when a learner invents a different valid motion.
- **Fluent reviewers in each language** should read from both starting
  languages, including the 78 vocabulary occurrences, labels, captions, help,
  feedback, source descriptions, bilingual link explanations and the proposed
  pilot detours. Check how the signs, decimal marks and squared units sound.
- **Rights and editorial reviewers** should recheck links and corrections,
  evaluate suitability and accessibility of the external material, confirm
  permissions for the original draft and taxonomy, and follow
  [the independent review process](../../../authoring/GOVERNANCE.md).
- **Device and assistive technology reviewers** should inspect both screen
  reader and keyboard reading orders, voice choice, row headers, number
  pronunciation, language switching inside an expanded definition, focus at
  reflow, return on Back and Forward, touch, forced colors and large text.
  Compare the account with the table without relying on sight.
- **Learner evidence remains absent.** Only after appropriate authorization
  and consent, try unseen tasks, observe what is misunderstood, revise and
  repeat the affected review. Keep participant details and any individual
  responses out of the repository.

### Transfer prompts · Perguntas para verificar a compreensão

These are proposed checks. No responses have been collected.

1. A disk covers 96 cm in 3 s and another 144 cm in 6 s. Which has greater
   average speed? What would you need to know to compare the last second?
   **Em português** · Um disco percorre 96 cm em 3 s e outro, 144 cm em 6 s.
   Qual tem maior rapidez média? O que falta saber para comparar o último
   segundo? Look for 32 and 24 cm/s and a request for intermediate readings.
2. Two bars start at 10 units. The visible bars have lengths 2 and 1.
   What ratio compares the whole values?
   **Em português** · Duas barras começam em 10 unidades. Os trechos visíveis
   medem 2 e 1 unidades. Qual é a razão entre os valores completos?
   Look for 12 to 11 and an explanation of the shifted baseline.
3. Two rules predict 8 and 11 cm. The reading is 10 cm, with an error of at
   most 2 cm. Which pass? Could that reading prove which force acted?
   **Em português** · Duas regras preveem 8 e 11 cm. A leitura é de 10 cm,
   com erro de no máximo 2 cm. Quais passam no teste? Dá para descobrir a
   força só com essa leitura? Both pass, including the boundary case.
4. A clip shows six hits. What would you ask before estimating how often the
   disk scored in the whole session?
   **Em português** · O vídeo mostra seis acertos. O que você perguntaria
   antes de estimar a frequência de acertos em toda a sessão? Ask for the
   denominator, recording and selection rules, and whether conditions changed.

**Roteiro para a equipe de revisão.** Verifiquem as contas e os limites dos
modelos, em especial a diferença entre rapidez e velocidade vetorial, entre
limite de erro e incerteza e entre hipótese e teoria. Confiram se a leitura
em voz alta preserva unidades, vírgulas decimais, sinais e cabeçalhos.
Testem a troca de idioma, a ampliação, o toque, o teclado e o retorno ao
trecho de origem em aparelhos reais. Nenhum teste automático substitui a
revisão de direitos, a avaliação por especialistas e pessoas fluentes nos
dois idiomas ou uma experiência autorizada com participantes.

## Technical evidence · Evidências técnicas

### Corrected draft · Rascunho corrigido

The canonical starter export is 242,157 bytes. Its SHA-256 is
`f349a3e6511ea7f32e14f322b673dfb1c8bacbf3f0017aed76ca075b63b69db8`.
Compare it with `b0757edd1a3a5e8b705b128726af49679f386219`.
The starter and the [temporary pilot combination](RECONCILIATION.md)
each report exactly three changes in `knowledge compare`. They affect
`catalog`, `catalog@pt-BR` and `concept:mpt-model@pt-BR`.

- For each interval, multiply half the mass by the difference between
  the squares of the initial and final speeds to find the kinetic
  energy lost. The same 1 m/s drop gives a loss of 3 J from 2 to 1 m/s
  and 1 J from 1 to 0 m/s for this 2 kg disk.
- The supplied columns are time and speed. Add the kinetic energy
  and the increase in thermal energy since the start as two new
  columns. The pairs in joules are (4, 0), (1, 3) and (0, 4).
- At `concept:mpt-model/idea/slowing`, 2 m/s is the initial speed.
  The Portuguese draft places it before the term for constant
  acceleration. The definition opens `concept:mpt-acceleration/idea`
  and returns to the same anchor in both languages.

**Em português** · A rapidez cai 1 m/s em cada intervalo, mas a perda
de energia cinética é de 3 J no primeiro e de 1 J no segundo. Acrescente
à tabela uma coluna para a energia cinética e outra para o aumento de
energia térmica desde o início. Na comparação dos modelos, 2 m/s é a
rapidez inicial do disco.

To reproduce the revision comparison from the repository root, extract
only the previous starter into a temporary directory.

~~~sh
d=content/starter/math-physical-theory
previous=$(mktemp -d)
git archive b0757edd1a3a5e8b705b128726af49679f386219 "$d" | tar -x -C "$previous"
python3 -m knowledge compare "$previous/$d" "$d"
~~~

All 31 starter tests passed in two groups with Python 3.12.14,
Playwright 1.62.0 and Chrome Headless Shell 151.0.7922.34. The 24
catalog, worked example and reconciliation tests include the new checks
for equal speed drops, the two supplied table headers, the acceleration
link and the Portuguese evidence revision. The seven browser tests
cover both activity editions, keyboard and touch detours, language
switching, layout and the guest boundary. The earlier device and layout
measurements below apply only to the earlier files.

The two review gates still report 93 unreviewed targets per language.
All 584 required fields are present in each edition. The guest reader
and the offline planner both reject this draft without explicit preview.
The original rights hold `mpt-original` remains in force.

### Earlier checks · Verificações anteriores

These measurements describe the earlier version only. The exact
content and test revision was
`950ea779dae37f6c7e88b0cb32eb8e6aaf32b3cd`.
Its canonical starter export was 241,709 bytes, SHA-256
`56caf1f72df6ebc1c2a5eac2228ebbbbe0288ec4954fefe1631f3f8105db7a88`.
All checks concern technical behavior of a draft. This work leaves the
shared catalog, plan, schemas, tests and project goal records untouched.

- **Structure.** The validator accepts 92 records, 112 typed links,
  21 rights entries and 93 translation entries. The 46 learning records
  include 20 concepts, six questions, four optional pathways, four
  skills, eight learning objects and four projects. The rest comprise
  26 claims and 20 sources. There are 96 teaching passages, 78 inline
  occurrences, 266 canonical addresses and 366 addresses including alias
  forms. In the starter, 54 associations, 16 applications, two advisory
  foundations and one evidenced cause accompany the 39 evidence links.
- **Local suite.** All 29 starter tests passed in a complete run on
  Chromium 156.0.8078.79 and again on Chromium 151.0.7922.34 with
  Python 3.12.14 and Playwright 1.62.0. The checks include both
  language directions, numeric examples, rejected mutations, ordinary
  v1 commands, keyboard and touch returns, the activities and the
  proposed pilot associations.
- **Offline copies.** The 222,442-byte starter ZIP passed the package,
  verification and restore commands with eight files and 3,832 local
  links. Both editions have 584 directly supplied draft fields. The
  temporary two-catalog plan checked 10,842 local links and 1,553 draft
  fields per language. Neither plan reported missing fields or fallbacks.
  Both report `distributionAuthorized` as false. The catalog JSON matched
  across direct export, the HTML inspection copy and the restored package.
  The offline pages add navigation and connection notices. Excluding
  just those additions, all 92 articles in each language matched the
  corresponding inspection copy byte for byte.
- **Rendered starter.** The local accessibility checker verified the
  exact archive, opened 96 of 96 passages in English and 96 of 96 in
  Brazilian Portuguese, and flagged no gaps. It compared 408 components
  in each language against the resolved catalog. These checks use the
  offline edition at a width of 1,024 CSS pixels with scripts disabled.
- **Rendered trial.** The same checker opened all 270 passages and
  compared 1,134 components per language in a single run on the final
  temporary combination. It found no flagged gaps. Two attempts on an
  earlier combination timed out on different pilot passages while
  other browser jobs were running. The affected paths were
  `question:in-between/transfer` and `question:string-to-signal/deeper`.
  The final run kept the 15-second page timeout and all assertions.
  Performance on real devices still needs separate testing.
- **Portable layout.** Chromium 156.0.8078.79, Firefox 153.0 and WebKit
  26.5 each passed in both languages at 320 and 1,366 CSS pixels. Each
  of the 12 visits checked normal type and 200% type with added line,
  letter, word and paragraph spacing. No page overflow or split digit
  was detected in the revised set of 32 numeric data cells. After
  enlargement, a detour from the prediction difference to its definition
  returned to the same occurrence. The check blocked local storage,
  session storage and IndexedDB and found no cookies.
- **Reader compatibility.** Seven additional local checks used the reader
  at `990276603e20ec48a8f094a953cd27319c1d0ab2` with the temporary
  [two-catalog trial](RECONCILIATION.md). This reader is newer than the
  starter's branch point. The normal guest command and reader rejected the
  draft. The existing pilot test harness can render a validated example
  envelope in memory. Restoring the mode yielded the exact original data,
  including every draft marker and permission hold. No such envelope was
  saved. Chromium 156 ran these checks in isolated browser contexts.
  - Both languages passed the reader matrix across 270 passages, including
    228 vocabulary occurrences and 19 feedback passages. The list and map
    gave matching explanations in both directions for all 332 links.
  - All 366 starter addresses, including aliases, reached the expected
    title, summary and focus in each language. Each source pointed to its
    catalog URL with the expected check date and original title where needed.
  - At 320 CSS pixels, a touch journey from the cropped bars opened the
    original pilot observations, switched language, returned to the same
    passage and followed the plant question. The eight starter activities
    showed both instructions and feedback in each language. The four
    embedded projects and their exercises retained the return destination
    through 12 term detours. The exercise used no stored progress or
    student data.
- **Editorial boundary.** A fresh authoring import reports 93 unreviewed
  targets per language, 20 sources awaiting private evidence and the hold
  `mpt-original`. Both the fresh import and a separate private trial with
  20 provisional link-only entries exported byte-identical v1 data. Both
  retained the original permission hold with zero decisions. No private
  material belongs to the six inputs.
- **Revisions.** Comparing the first local draft `a465dd62e6`
  with `950ea779dae` finds five changed originals, their five translations
  and 59 dependent review targets. Comparing the pilot to the temporary
  join gives 186 changed targets, all new starter items or translations
  plus the two assembly entries. No existing pilot record or item
  translation changes.
- **Corrections.** Initial activity checks treated row headers as ordinary
  cells and tried to focus a heading that already had focus after a
  stylesheet change. The checks now inspect both row and column headers,
  verify focus retention and exercise the next keyboard stop and return.
  Chromium can still leave a previously focused heading outside the
  viewport immediately after dynamic text enlargement. Test that behavior
  on devices. At 320 CSS pixels with enlarged text, eight of the original
  40 numeric cells split across lines. Two revised tables carry the same
  information in a caption or adjacent summary and two columns. The checks
  inspect the digit layout separately from overall page overflow.
- **Limits.** The portable checks exercise the exact edition bytes in
  memory. Managed Chromium blocked direct `file://` navigation and WebKit
  reported a local navigation error. Opening a restored folder directly
  on real devices remains unverified. Browser automation cannot establish
  pronunciation, fluency, learner understanding, scientific validity,
  rights or approval. The ordinary guest reader and non-preview offline
  planner reject the draft, as do the two review-required checks.

As verificações técnicas não autorizam publicação. Os campos estão
preenchidos nos dois idiomas. Ainda faltam análise do conteúdo e dos
direitos, revisão humana de cada idioma e testes de acesso e compreensão.
