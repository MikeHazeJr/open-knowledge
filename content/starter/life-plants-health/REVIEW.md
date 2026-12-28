# Evidence for review · Evidências para revisão

**M8.2 preparation only.** The starting revision is
`e7b21ac5adec1538c974065f585e9b661c554bfa`. This is one bounded v1 draft.
The [curriculum inventory](../../inventory.json), [pilot](../../pilot/)
and milestone status remain unchanged. No credit for human review,
learning outcomes or published coverage follows from these checks.

**Preparação para a M8.2.** Este rascunho usa o contrato v1 e cobre uma
parte inicial dos temas. O inventário, o piloto e a situação dos marcos
permanecem inalterados. Os testes não comprovam revisão humana,
aprendizagem nem cobertura publicada.

## What to inspect · O que conferir

- **Leaf patterns.** The two-copy plant and stripe rule are invented.
  Cards 411 and 412 both fit stripes. Only 412 contains two different
  versions. Never infer a real genotype, ancestry or human trait from this
  model. Check `claim:lph-pairs` and `claim:lph-traits`.
- **Real leaf evidence.** In [Mato Grosso](https://www.scielo.br/j/rod/a/KpWBr9BQ5DjpK39TY4pM9Kq/?lang=pt)
  the comparison was between two groups of 15 plants. The soil near the
  sunny lake edge was also wetter. Read the study area, table 1 and
  discussion together. In [Curitiba](https://www.scielo.br/j/babt/a/zTDRvMxJzSWrhZ8KZsLHmvB/?lang=en)
  the study included ten trees and compared leaves on sun and shade
  branches. Total thickness differed. The test did not establish a difference
  in stomatal density. The qualifying link on `claim:lph-sun-privet` explains
  why exact equality is still unknown.
- **Invented patches.** The independent calculations give 60 and 75 stomata
  per mm² on the lower surfaces. They are separate from the two studies.
  A count cannot measure pore width or show which bed supplied a leaf.
- **Gas exchange.** Check the distinction between the direction of net
  diffusion and the motion of individual particles. A human air sac and
  a carp gill illustrate two exchange surfaces. No animal handling, diagnosis,
  medical intervention or individual advice is part of these activities.
- **Poll.** The fictional illustrated version got 6 yes replies out of 30.
  Text alone got 8 out of 80. The shares are 20% and 10%, a gap of ten
  percentage points. Readers selected their format. A rating of clarity
  cannot establish comprehension or the effect of a format on learning.
  Keep the denominator and the wording visible.

**Pontos para a revisão em português do Brasil.** Confira se fica claro
que a regra das listras é inventada. Nas folhas reais, distinga densidade
estomática, abertura do poro e espessura da folha. O solo junto ao lago
também era mais úmido no estudo de Mato Grosso. Em Curitiba, o teste não
detectou diferença de densidade. Isso não demonstra igualdade. As contagens
dos exercícios são fictícias e dão 60 e 75 estômatos por mm². Na comparação
entre alvéolo e brânquia, verifique o sentido do fluxo de oxigênio e os limites
do desenho. Na enquete fictícia, 6 de 30 e 8 de 80 correspondem a 20% e 10%.
A diferença é de dez pontos percentuais. As pessoas escolheram o formato
e avaliaram a clareza. A enquete não mediu a aprendizagem.

## Sources and rights · Fontes e direitos

The 21 scoped claims lead to 23 freely readable references through 32
supporting links and one qualification. [Records](records.json) give both
language contexts and the checked URL. [Links](links.json) carry the
passage locator in the original language. [Rights](rights.json) gives the
bibliographic credit, edition or resource context, and observed restrictions.
Source checks are dated 2026-12-28. Omitted issue dates were not established
as exact publication dates. Translated titles help readers locate a source.
They do not indicate that the publisher offers that edition.

All external uses are **link-only**. The catalog includes bibliographic
references and original explanations. It carries no external datasets,
illustrations, textbook passages or media. In particular,
the Ligustrum article's attribution wording and linked
[BY-NC 4.0 deed](https://creativecommons.org/licenses/by-nc/4.0/) differ.
Resolve the notice before considering reuse. The current OpenStax web
editions carry BY-NC-SA notices with exceptions. The UK guideline is a
source about presenting comparisons. Its clinical scope does not transfer
to this activity. Follow the [reference workflow](../../../authoring/REFERENCES.md)
for per-source rights evidence in a private checkout. The original writing,
translations and selected taxonomy still need a distribution decision.

As 23 fontes externas são apenas referências. Os títulos traduzidos e as
explicações nos dois idiomas orientam a leitura. Os links indicam o idioma
do material externo. Confira as condições de cada obra antes de qualquer
reutilização, em especial a divergência entre o aviso de atribuição do artigo
sobre Ligustrum e a licença indicada pelo link. Faltam a análise individual
dos direitos e a autorização de distribuição do conteúdo original, das
traduções e da taxonomia.

## Technical checks and limits · Testes e limites

Use the [inspection commands](README.md) on the
exact revision under review. Keep diagnostics and generated editions local.

| Evidence | Scope |
| --- | --- |
| [Catalog checks](checks/test_catalog.py) | 38 learning records with 83 addressable levels, including 18 concepts, five questions, four paths, three skills, six exercises in pairs and two projects. 22 learning originals in Brazilian Portuguese and 16 in English. Exact returns from 88 term anchors in each language. Every concept is a destination. |
| [Pilot checks](checks/test_bridge.py) | The real v1 revision comparison, nine proposed associations in both directions, the day windows from the original fictional table and [map](RECONCILIATION.md) keys against the current plan. |
| [Edition checks](checks/test_editions.py) | Local author output in offline Chromium at 320 CSS pixels, both locale documents, 253 unique addresses per edition, all level bodies, three named tables with headers, language switch at a term, two keyboard detours and returns, emulated touch to a citation. |
| Accessibility and authoring | 487 localized fields per language. The catalog plus 82 records need review in each language. Removing Brazilian feedback or a caption, making a translation stale or inserting prose into a shared numeric cell must reveal gaps. Missing citation rights, lowering the clinical tier or changing the mode to published must fail. |

The author checks report `fieldsComplete` true and `nativeReviewsComplete`
false. The accessibility check reports `catalogReadyForRenderedChecks`
false. Adding `--require-complete` and `--require-ready`, respectively, must
give nonzero exit codes. The guest CLI and the public reader build must also
reject the draft. A successful local inspection cannot establish public
navigation or distribution rights.

**Still required.** Verify the claim and source chain with relevant specialists,
including a qualified clinician and veterinary reviewer for the health paths.
Check the complete original and translated experience independently with fluent
English and Brazilian Portuguese reviewers. Resolve all rights and moderation
questions. Test assistive technology, real devices, keyboard and offline
navigation on the integrated candidate. Learner participation needs separate
consent and real evidence. There is no review roster or learner history here.

**Ainda falta** conferir as afirmações e fontes com especialistas, inclusive
profissionais habilitados de saúde humana e medicina veterinária, e revisar
cada versão inteira com pessoas fluentes em inglês e português do Brasil.
Também faltam análise de direitos e moderação, testes de tecnologia assistiva,
teclado, uso sem conexão e dispositivos reais no conjunto integrado, além de
avaliação com participantes e consentimento. As prévias continuam restritas
à inspeção editorial.
