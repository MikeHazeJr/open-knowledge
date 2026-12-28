# Source and rights review notes · Notas sobre as fontes

**Checked 28 December 2026.** The 20 references are links to specific
public pages or documents. All 20 returned HTTP 200 in a direct check that
day. Five are Brazilian Portuguese works. The other 15 are in English.
Each source record has an original description in both languages naming
the language and whether the external item is a page or a PDF. All teaching
text and numerical examples can be used offline. Three links point to PDF
pages. If the viewer ignores the fragment, use the page numbers below.

**Consulta em 28 de dezembro de 2026.** As fontes são externas. Cinco estão em
português do Brasil e quinze em inglês. O texto de cada atividade, os dados
fictícios e as explicações estão disponíveis nos dois idiomas, sem precisar
abrir esses links. Uma página acessível hoje pode mudar. A equipe de revisão
ainda precisa conferir edição, autoria, contexto, direitos e acessibilidade.

Use [the v1 records](records.json) for bibliographic details and claim scopes,
[the evidence edges](links.json) for locators, stance and explanations in
both languages, and [the rights list](rights.json) for item credits. In the
tables below, prefix each source key with `source:mpt-` and each claim key
with `claim:mpt-`. **Q** indicates a qualification. The 39 evidence edges
include 34 supporting and five qualifying links. The support for a hypothesis
concerns its rationale and testable prediction. No observed surface comparison
is supplied.

## Standards, Brazilian sources and chart design

| Source key · external item | Claim keys | Passage and limit |
| --- | --- | --- |
| [si](https://www.gov.br/inmetro/pt-br/assuntos/metrologia-cientifica/recursos-para-a-comunidade/publicacoes/documentos-tecnicos-em-metrologia/si_versao_final.pdf#page=35) · Inmetro and IPQ, Brazilian SI brochure, 2025 | `scale` | §3, table 7, PDF p. 35. The centi factor and powers of prefixed units anchor the length and area exercises. |
| [count](https://portaldaobmep.impa.br/uploads/material_teorico/c2fd8cb3r7woo.pdf#page=5) · Portal da OBMEP, IMPA | `uniform`, `draws` | §4, printed p. 4, PDF p. 5. Counting possible results requires equally likely outcomes. The card counts here are original. |
| [inmetro](https://www.gov.br/inmetro/pt-br/centrais-de-conteudo/publicacoes/dicionario-linguagem-simples/de-a-a-z/i/incerteza-de-medicao) · plain-language dictionary | `spread` | First paragraph, updated 28 December 2023. Several values can fit the information available. Use the formal VIM entry for the technical definition. |
| [display](https://jcgm.bipm.org/vim/en/4.15.html) · JCGM, VIM3 | `digits` | Entry 4.15 concerns the smallest distinguishable indication change on a display. |
| [uncertainty](https://jcgm.bipm.org/vim/en/2.26.html) · JCGM, VIM3 | `spread`, `digits` Q, `middle` Q | Entry 2.26 and notes 1–3. Several contributions enter a measurement. A stated standard uncertainty and the exercise’s guaranteed error bound have different meanings. |
| [free](https://canal.cecierj.edu.br/122016/d582e72bc964830cba8ecd1d8938bc96.pdf#page=26) · Fundação Cecierj, Física, Módulo 1, 6th revised edition, 2015 | `fall`, `height` Q | Chapter 4 introduction and item i, p. 26. Negligible air resistance and rounded local gravitational acceleration are modeling choices. |
| [bars](https://service-manual.ons.gov.uk/data-visualisation/chart-types/bar-charts) · UK Office for National Statistics | `baseline` | Bar chart, Axis section. Start length comparisons at zero. The cropped chart is a deliberate counterexample. |
| [ibge](https://educa.ibge.gov.br/professores/educa-recursos/20773-tipos-de-graficos-no-ensino.html) · IBGE Educa, Professores | `baseline` | Resource 20773, column graphs, scale and questions on axes and breaks. The exercise applies that reading strategy to horizontal bars. |

The masses and event observations belong to the existing fictional
[plant exercise](RECONCILIATION.md). Neither statistical office supplied
those records. The 30 mg crop and equal-box comparison are local calculations.

## Observed events

| Source key · external item | Claim keys | Passage and limit |
| --- | --- | --- |
| [lunar](https://science.nasa.gov/resource/the-apollo-15-hammer-feather-drop/) · NASA Science | `drop`, `fall` Q | The resource cites the Apollo 15 mission account, NASA SP-289, p. 2-11. The release timing limits how precisely an observer can judge simultaneous arrival. The video is optional. |
| [orbit](https://arxiv.org/abs/2209.15487) · MICROSCOPE investigators | `alloys` | arXiv 2209.15487v1, abstract, 30 September 2022. Titanium and platinum alloys in orbit, electrostatic comparison, reference pair and separate statistical and systematic uncertainties. No violation of the weak equivalence principle detected within this test. |

The arXiv date identifies the cited manuscript record. The corresponding
journal article is *Physical Review Letters* **129**, 121102, DOI
`10.1103/PhysRevLett.129.121102`. The journal abstract and Crossref metadata
agree on the article, with online publication on 14 September 2022.
Crossref returned no update relation in this check. Check current corrections
directly with the journal and the repository before editorial clearance.
The two experiments have different instruments and precision. Neither
establishes exact equality for every pair of materials.

## Open textbook pointers

The following items link to particular sections or chapter summaries of
the named second editions. The learner-facing cases, numbers, prompts and
feedback were written for this draft.

| Source key · external item | Claim keys | Passage and limit |
| --- | --- | --- |
| [ratio](https://openstax.org/books/prealgebra-2e/pages/5-6-ratios-and-rate) · Prealgebra 2e | `rate`, `baseline` | §5.6, ratios, common units and unit rates. |
| [sample](https://openstax.org/books/introductory-statistics-2e/pages/1-2-data-sampling-and-variation-in-data-and-sampling) · Introductory Statistics 2e | `selection` | §1.2, sampling bias and critical evaluation. A film containing only successful slides is a selected record. |
| [frequency](https://openstax.org/books/introductory-statistics-2e/pages/1-3-frequency-frequency-tables-and-levels-of-measurement) · Introductory Statistics 2e | `share` | §1.3, table 1.11, relative frequency and its denominator. |
| [draw](https://openstax.org/books/introductory-statistics-2e/pages/3-chapter-review) · Introductory Statistics 2e | `draws` | Chapter 3 review, §§3.2–3.3. Replacement changes the pool for the second draw. |
| [residual](https://openstax.org/books/introductory-statistics-2e/pages/12-3-the-regression-equation) · Introductory Statistics 2e | `difference`, `middle` | §12.3, figure 12.10. Use the observed-minus-predicted convention. Here predictions come from fixed rules and the fictional data were never fitted. |
| [physics](https://openstax.org/books/college-physics-2e/pages/1-1-physics-an-introduction) · College Physics 2e | `model`, `framework`, `surface` Q | §1.1, scope of classical physics, models, theories and hypotheses. A proposed cause requires a separate test. |
| [motion](https://openstax.org/books/college-physics-2e/pages/2-section-summary) · College Physics 2e | `pace`, `change`, `kinematics`, `middle` | §§2.2–2.5, reference axes, velocity, acceleration and constant-acceleration position. In the slowing rule, stop the calculation at rest. |
| [force](https://openstax.org/books/college-physics-2e/pages/4-section-summary) · College Physics 2e | `push`, `slip`, `fall` | §§4.2–4.3, Newton’s first two laws and free fall. Use a constant positive mass and an inertial frame. |
| [sliding](https://openstax.org/books/college-physics-2e/pages/5-section-summary) · College Physics 2e | `slip`, `surface` | §5.1, kinetic friction and normal force. The coefficient belongs to a pair of materials under stated conditions. No ranking of the fictional surfaces follows. |
| [energy](https://openstax.org/books/college-physics-2e/pages/7-section-summary) · College Physics 2e | `energy`, `work`, `height`, `balance`, `surface` | §§7.1–7.3 and 7.5–7.6, work, kinetic and potential energy, friction and energy conservation. The thermal allocation assumes an energy boundary and no other changes. |

## What the notices allow us to conclude

All 20 locator rights are `reference` and `citation-only`. The original
project material has a distinct pending entry, `mpt-original`. These are
provisional editorial notes. No rights to reprint, adapt, translate an
external work, cache it for distribution or embed media have been granted
by this inspection.

- The SI brochure has a CC BY 3.0 IGO notice and the joint translation has
  a credit condition on PDF pages 3–4. Recheck both for the exact edition.
  The OBMEP handout had no clear reuse grant or full issue date.
- The Inmetro dictionary footer mentions CC BY-ND 3.0. The
  [BIPM terms](https://www.bipm.org/en/copyright) mention CC BY 4.0 with exceptions.
  Check the JCGM entries and annotations individually. The Cecierj copyright
  notice on PDF p. 2 reserves reproduction rights.
- The ONS page links to the [Open Government Licence v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
  with exceptions. [General IBGE terms](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html) did not establish
  reuse rights for that resource's text or charts. The draft contains no
  publisher chart or chart extract.
- NASA's [media guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/) includes credit, identifiers,
  endorsement and third-party material. The [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)
  addresses the repository's use. Check article and journal rights separately.
- The ten OpenStax pages display [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
  and additional notices including generative AI, asset and trademark
  restrictions. Only bibliographic pointers and original commentary are
  included here. No third-party text passages, examples, illustrations,
  media, fonts, downloads or extracted tables accompany the catalog.

The [reference workflow](../../../authoring/REFERENCES.md) keeps the
item evidence and actual decisions private. Recheck each locator, version,
terms, credit, local context and accessibility before any use decision.
A separate local intake exercise used only unknown or restricted item
rights. No private form or decision entered this catalog.

As fontes externas servem para consulta. As observações inventadas, os
cálculos e as perguntas são identificados separadamente na revisão.
Confirme cada licença e exceção antes de reutilizar qualquer material.
A decisão sobre os direitos do conteúdo do projeto continua pendente.
