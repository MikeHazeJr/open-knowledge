# Reconciliation proposal · Proposta de integração

This starter uses the existing three domain IDs and a subset of the pilot's lenses.
All 82 new records and 24 rights entries use `lph-`. Preserve those identifiers
when changing labels or translating. The only shared translation target is
`catalog`. The only template text carried over is project taxonomy and locale
metadata. No evidence slots, inventory revisions or approvals are assigned here.

A proposta usa as três áreas e as perspectivas já cadastradas no projeto.
Os identificadores com `lph-` são estáveis nos dois idiomas. O alvo `catalog`
é comum aos catálogos. A tabela serve para discutir onde cada trecho se encaixa.
O inventário continua intacto e nenhuma área recebe crédito por este rascunho.

## Map to the [curriculum plan](../../../docs/curriculum.md) · Mapa curricular

**Local** covers eight passages. Seven match a planned slot in each of
`en` and `pt-BR` (14 candidate slots). One stays unmapped in both languages.
[Machine-readable proposals](checks/reconciliation.json) name the exact
depth, format and record revision. Use `translationRevision` only for the
language other than `sourceLocale`. **Future** rows are possible connections
only. They have no inventory assignments.

**Local** reúne oito trechos. Sete correspondem a uma combinação prevista
de nível e formato em cada idioma, `en` e `pt-BR` (14 possibilidades).
Um trecho fica sem correspondência nos dois idiomas. A revisão da tradução
se aplica apenas ao outro idioma. **Future** indica ligações futuras sem
atribuição de cobertura.

| Scope | Proposal | Cluster | Starter address | Depth and format · Nível e formato | Interpretation · Leitura |
| --- | --- | --- | --- | --- | --- |
| Local | `ls01-a` | `living-systems` | `concept:lph-cell/deeper` | `explanation` · `text` | Leaf, cell and chloroplast. Regulation remains open. · Folha, célula e cloroplasto. Falta abordar a regulação. |
| Local | `ls02-a` | `inheritance` | `question:lph-look-alikes/model` | `explanation` · `text` | One invented rule for a plant. Complex inheritance remains open. · Uma regra fictícia para uma planta. Falta estudar a herança complexa. |
| Local | `ls02-b` | `populations` | `concept:lph-web/deeper` | `explanation` · `text` | Removing one feeding link illustrates the limits of a model. · Retirar uma ligação alimentar mostra os limites do modelo. |
| Local | `pl01-b` | `plant-roots` | `concept:lph-photosynthesis/idea` | Unmapped · Sem correspondência | Keep the root and radicle selections. See the slot conflict below. · Preserve os trechos sobre raiz e radícula. Veja o conflito abaixo. |
| Local | `pl02-a` | `gardens` | `project:lph-shade/choices` | `explanation` · `project` | A paper garden. Real seasonal planning and local soil conditions remain open. · Horta de papel. Faltam planejamento sazonal e condições locais do solo. |
| Local | `mh01-a` | `body` | `question:lph-breathe/human` | `explanation` · `text` | The text explains gas movement between a human alveolus and blood. · O texto explica o movimento dos gases entre um alvéolo humano e o sangue. |
| Local | `mh01-b` | `health-evidence` | `learning-object:lph-poll-table/feedback` | `explanation` · `table` | Percentages in a fictional clarity poll. No individual risk estimate. · Porcentagens numa enquete fictícia sobre clareza. Sem estimativa individual de risco. |
| Local | `mh02-a` | `animals` | `question:lph-breathe/carp` | `orientation` · `text` | First look at a carp’s gill. Species-specific care requires professional guidance. · Primeiro contato com a brânquia de uma carpa. O cuidado de cada espécie requer orientação profissional. |
| Future | `ma04-a` | `chance` | `question:lph-sun/limits` | — | What can a test miss? · Que diferença pode passar despercebida num teste? |
| Future | `ma04-b` | `plotting` | `learning-object:lph-patch-table/try` | — | Compare plots of counts and densities. · Compare gráficos de contagem e de densidade. |
| Future | `ph01-d` | `optics` | `project:lph-shade/scene` | — | Draw the path of light to each bed. · Desenhe o caminho da luz até cada canteiro. |
| Future | `ph03-b` | `oceans` | `concept:lph-gill/deeper` | — | Ask about dissolved oxygen in a different habitat. · Investigue o oxigênio dissolvido em outro hábitat. |
| Future | `te05-b` | `images` | `skill:lph-compare/try` | — | How does a scale bar help? · Para que serve uma barra de escala? |
| Future | `pe04-a` | `news` | `project:lph-headline/check` | — | Compare two choices of headline. · Compare duas escolhas de manchete. |

### One conflict · Um conflito

The inventory already uses `concept:plant-root/functions` for introductory
text in `plant-roots`. The [M3 proposal](../../pilot/checks/coverage_proposal.py)
selects `concept:radicle/idea` for explanatory text in both languages.
Keep both selections. The short photosynthesis passage describes carbon and
light. A drawing prompt alone supplies neither a diagram nor advanced inquiry.

O inventário já usa `concept:plant-root/functions` na introdução em texto
de `plant-roots`. A proposta da M3 seleciona `concept:radicle/idea` para
a explicação em texto nos dois idiomas. Preserve as duas escolhas. O trecho
sobre fotossíntese descreve carbono e luz. A sugestão de desenhar não fornece
um diagrama nem uma investigação avançada.

The [reconciliation test](checks/test_bridge.py) checks only a disposable
copy against the pilot proposal. The shared inventory still has 765 planned
and 15 draft slots. Its separate M3 proposal still has 722 planned and 58
draft slots. Both have zero reviewed and zero published slots. Original
writing, translations and sources still need rights and independent review.
The health and animal passages retain clinical and veterinary review requirements.

O teste usa uma cópia temporária. O inventário mantém 765 combinações
planejadas e 15 em rascunho. Na proposta da M3, são 722 planejadas e 58 em
rascunho. Em ambos os casos, não há combinações revisadas ou publicadas.
Ainda faltam análise de direitos e revisão independente dos originais,
das traduções e das fontes, inclusive revisão clínica e veterinária.

## Proposed pilot detours · Conexões propostas com o piloto

[The nine v1 associations](checks/pilot-links.json) live outside the six catalog
files. The [check](checks/bridge.py) loads the [pilot](../../pilot/) and this
starter, requires matching taxonomy entries and constructs a draft in memory.
It retains every pilot record, keeps both sets of rights, increments the
candidate catalog and translation revisions, carries the medical review tier
and runs `knowledge.revisions.compare`. The script prints addresses and reasons
only. It creates no bundle or inventory entries. Confirm the links and
recheck the combined catalog's rights and bilingual metadata before integration.

As nove associações ficam fora do catálogo. O teste reúne os dois rascunhos
só na memória, compara as revisões e conserva os endereços, as exigências de
revisão clínica e os registros de direitos. A saída lista cada ligação uma vez.
O teste confere os dois sentidos de leitura.
A integração ainda exige revisão dos termos de uso e das duas versões.

- Try `question:lph-sun` → `learning-object:stage-data/compare`. The link
  itself targets the record. Read the day intervals under the pilot's
  assumptions about reliable checks and persistent visibility of the first
  true leaf. Plant 102 reached that stage earlier even though it had less
  dry mass on day 9. These fictional observations cannot establish cause.
  The [test](checks/test_bridge.py) computes the ordering from the original
  table and checks both explanations against it.
- Experimente `question:lph-sun` → `learning-object:stage-data/compare`.
  A ligação aponta para o registro. Considere as hipóteses das fichas sobre
  o horário, o ângulo e a visibilidade contínua da primeira folha verdadeira.
  A planta 102 atingiu esse estádio antes da 101, embora tivesse menor massa
  seca no dia 9. Os dados fictícios não revelam a causa da diferença.

Other links connect inherited variation, the observation window, respiration,
biomass, light cues, observation spacing, confounding and plant roots.
Keep unresolved destinations in the table until an owner can reconcile the
meaning, identity, language versions, review tier and evidence of each record.

As demais ligações tratam de variação hereditária, intervalo de aparecimento,
respiração, biomassa, sinais de luz, intervalo entre observações, fatores de
confusão e raízes. Mantenha os destinos futuros como propostas até conferir
o significado, os identificadores, as versões, a revisão e as evidências.
