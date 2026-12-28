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

**Local** identifies a candidate passage in this draft and a gap that remains.
**Future** proposes an optional connection by inventory key only. It gives the
existing departure point, with no assumed destination ID or availability.

**Local** indica um trecho candidato e uma lacuna. **Future** sugere uma
ligação futura pela chave do inventário. O endereço é sempre de um trecho
deste rascunho. Nenhum destino novo foi criado.

| Scope | Proposal | Cluster | Starter address | Interpretation · Leitura |
| --- | --- | --- | --- | --- |
| Local | `ls01-a` | `living-systems` | `concept:lph-cell/deeper` | Leaf, cell and chloroplast. Regulation remains open. · Folha, célula e cloroplasto. Falta abordar a regulação. |
| Local | `ls02-a` | `inheritance` | `question:lph-look-alikes/model` | One invented rule for a plant. Complex inheritance remains open. · Uma regra fictícia para uma planta. Falta estudar a herança complexa. |
| Local | `ls02-b` | `populations` | `concept:lph-web/deeper` | A feeding route can disappear. This diagram cannot predict population sizes. · Um caminho de alimentação pode desaparecer. O esquema não prevê tamanhos populacionais. |
| Local | `pl01-b` | `plant-roots` | `concept:lph-photosynthesis/idea` | Leaf gas exchange and carbon. Keep the pilot's root concept. Transport remains open. · Trocas gasosas e carbono na folha. Conserve o conceito de raiz do piloto. Falta tratar do transporte. |
| Local | `pl02-a` | `gardens` | `project:lph-shade/choices` | A paper garden. Real seasonal planning and local soil conditions remain open. · Horta de papel. Faltam planejamento sazonal e condições locais do solo. |
| Local | `mh01-a` | `body` | `question:lph-breathe/human` | One exchange surface. Homeostasis remains open. · Uma superfície de troca. Falta estudar a homeostase. |
| Local | `mh01-b` | `health-evidence` | `learning-object:lph-poll-table/feedback` | Percentages in a fictional clarity poll. No individual risk estimate. · Porcentagens numa enquete fictícia sobre clareza. Sem estimativa individual de risco. |
| Local | `mh02-a` | `animals` | `question:lph-breathe/carp` | A carp as one example. Species-specific care requires professional guidance. · A carpa é um exemplo. O cuidado de cada espécie requer orientação profissional. |
| Future | `ma04-a` | `chance` | `question:lph-sun/limits` | What can a test miss? · Que diferença pode passar despercebida num teste? |
| Future | `ma04-b` | `plotting` | `learning-object:lph-patch-table/try` | Compare plots of counts and densities. · Compare gráficos de contagem e de densidade. |
| Future | `ph01-d` | `optics` | `project:lph-shade/scene` | Draw the path of light to each bed. · Desenhe o caminho da luz até cada canteiro. |
| Future | `ph03-b` | `oceans` | `concept:lph-gill/deeper` | Ask about dissolved oxygen in a different habitat. · Investigue o oxigênio dissolvido em outro hábitat. |
| Future | `te05-b` | `images` | `skill:lph-compare/try` | How does a scale bar help? · Para que serve uma barra de escala? |
| Future | `pe04-a` | `news` | `project:lph-headline/check` | Compare two choices of headline. · Compare duas escolhas de manchete. |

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
