# Pilot detours and coverage proposals

**Preparatory M8.1 review only.** The parent is
`e7b21ac5adec1538c974065f585e9b661c554bfa`. The starter is a closed v1
draft. The [pilot](../../pilot/README.md) remains separate. The
[proposed associations](checks/bridges.json) are excluded from its six
inputs and from the starter's six inputs. Only the disposable combination
below resolves them together.

**Proposta para revisão.** O catálogo deste diretório funciona por conta
própria. As relações com o piloto só aparecem na cópia temporária combinada.
É possível percorrê-las nos dois sentidos. A seleção de trechos para testar
a cobertura não altera o inventário comum nem concede aprovação.

## Stable identities

- All 92 new canonical IDs use `kind:mpt-…`. All 16 aliases, the original
  rights entry and the 20 separate citation entries start with `mpt-`.
  The package and its Brazilian Portuguese translation are at revision 2.
  The translation refers to source revision 2. Three link explanations
  now distinguish speed from energy, give the full kinetic energy rule
  and ask the reader to add columns to the time and speed table.
  Five records and their translations remain at revision 2.
  The race and comparison tables changed for narrow screens.
  The acceleration definition, the next-slide question and the two-draw
  claim have more explicit language about units and selection.
  The Brazilian Portuguese translation of `concept:mpt-model` is now
  revision 2 against English source revision 1. Its `/idea/slowing`
  anchor still leads to `concept:mpt-acceleration/idea`. All remaining
  item revisions are 1. Aliases resolve with applicable level and
  vocabulary suffixes.
- Locales, default, access policy and taxonomy match the pilot. Reuse the
  existing domain, lens and relationship IDs unchanged. Common names like
  `catalog` and `catalog@pt-BR` refer to the assembly. Keep one copy of each.
  The revised trial advances the combined catalog from revision 6 to 7
  and its Brazilian Portuguese entry from revision 4 to 5, bound to
  revision 7. These numbers apply only to the disposable trial. Compare
  against the actual previous edition when integrating a new selection.
- The pilot's exact canonical export has SHA-256
  `b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0`.
  The starter export has SHA-256
  `f349a3e6511ea7f32e14f322b673dfb1c8bacbf3f0017aed76ca075b63b69db8`.
  [The helper](checks/reconcile.py) refuses changes on either side,
  including item-only revisions and any review decisions.
  It preserves pilot records, links, rights and
  item translations as supplied. It validates each assembly and runs the
  revision comparison. Both original-content rights still await permission.
- The temporary trial export includes 254 records, 332 links and 255
  translations. Its 126 learning records have 270 passages. The other
  records are sources or claims. Its canonical SHA-256 is
  `8b6176bb78b7c4c003ea6800b61eb4eb94466f9430d0de9e57a8df78cf9a3645`.
  These counts describe only the two catalogs in this comparison.
- A source title, locator or rights change needs editorial review. Preserve
  item-specific rights and distinct source languages. Repeat identity, URL,
  vocabulary, claim and translation checks across all pending starters
  before choosing a canonical destination. This trial covers only this pair.

## Two-way navigation

Each row proposes a symmetric `association` with its own English and
Brazilian Portuguese explanation in [bridges.json](checks/bridges.json).
There is no proposed cross-catalog cause, prerequisite or required order.

| Starter ID | Existing pilot ID | What to check in both directions |
| --- | --- | --- |
| `question:mpt-bars` | `learning-object:stage-data` | Reconstruct the actual ratio from the two fictional day 9 masses. |
| `question:mpt-bars` | `question:more-mass` | Return from a chart to the independent question of leaf timing. |
| `question:mpt-bars` | `concept:biomass` | Identify the full seedling, quantity and unit on the axis. |
| `concept:mpt-speed` | `concept:velocity` | Compare distance with displacement after a return trip. |
| `concept:mpt-acceleration` | `concept:reference-frame` | Choose the frame and positive sense of the axis. |
| `concept:mpt-free-fall` | `concept:gravity` | Contrast a short fall with changing direction in orbit. |
| `concept:mpt-model` | `concept:model-assumption` | Identify which features a motion rule leaves out. |
| `question:mpt-middle` | `question:in-between` | Ask what an extra observation could distinguish. |
| `project:mpt-compare` | `concept:interpolation` | Compare two animations that fit the same endpoints. |
| `concept:mpt-hypothesis` | `concept:comparison-control` | Hold starting speed fixed when changing the surface. |
| `concept:mpt-selection` | `concept:confounding` | Distinguish selective inclusion from a second variable that changes with the first. |
| `concept:mpt-relative-frequency` | `concept:frequency` | A proportion is dimensionless. Cycles per second measure a rate. |
| `concept:mpt-ratio` | `question:higher-note` | Name what is counted in a rate. |
| `project:mpt-race` | `learning-object:flight-data` | Separate fixed positions from invented intermediate motion. |

For the plant detour, the source of observations stays
`learning-object:stage-data` revision 2. The starter contains the arithmetic
of cropping a chart and a spoken box exercise. There is no second plant
table. With the fictional records and the pilot's visibility assumptions,
the observation interval for seedling 102 ends before that for seedling 101
begins. The smaller day 9 dry mass belongs to the seedling with the earlier
recorded event window. The bars alone could never yield that ordering.

Na cópia combinada, abra `question:mpt-bars/blocks`, procure a tabela
original, volte às barras e siga para `question:more-mass`. Confira se
as observações são confiáveis, no mesmo horário e ângulo, e suponha que
a folha continue visível depois de aparecer. O intervalo da plântula 102
termina antes de começar o da 101. As barras de massa sozinhas não dão
essa informação. Um resultado com duas plântulas fictícias não estabelece
uma relação causal.

## Inventory comparison

Start with [the shared plan](../../inventory.json) revision 2. Apply
[the pilot's inspection proposal](../../pilot/checks/coverage_proposal.py)
in memory, preserving its 58 draft slots. The next temporary plan,
revision 4, adds the following 15 examples in each language. The
[cluster codes](../../../docs/curriculum.md) are planning references.
These choices indicate what a reviewer can inspect, with no implication
that a cluster is complete.

| Cluster | Orientation, text | Explanation, text | Additional sample and format |
| --- | --- | --- | --- |
| `numbers` · ma01-a | `concept:mpt-unit/idea` | `question:mpt-farther/compare` | Advanced text `question:mpt-farther/deeper` |
| `chance` · ma04-a | `question:mpt-next/look` | `concept:mpt-selection/idea` | Advanced text `concept:mpt-probability/deeper` |
| `plotting` · ma04-b | `question:mpt-bars/look` | `question:mpt-bars/compare` | Explanation table `learning-object:mpt-cards-table/try` |
| `heat` · ph01-e | `question:mpt-stop/look` | `concept:mpt-conservation/idea` | Explanation table `learning-object:mpt-energy-table/try` |
| `models` · ts01-a | `question:mpt-middle/look` | `question:mpt-middle/compare` | Advanced text `concept:mpt-model/deeper` |

The `models` selection at `concept:mpt-model/deeper` keeps source
revision 1. Its Portuguese evidence now points to translation revision
2 because the translation covers both passages of the concept.

The pilot already supplies the three text depths for `motion` (ph01-a).
Leave them selected. The disk exercises offer alternate examples.
The text-and-table pair about motion is useful even where a planning slot
expects a simulation. Only existing formats are counted. Diagram, simulation
and other unsampled slots remain gaps.

The inspection result is **692 planned, 88 draft, 0 reviewed, 0 published**.
The original plan receives no new evidence.

## Proposals for other subject editors

These are candidate destinations by existing **inventory cluster**, pending
real record IDs. No external slug is reserved and no unresolved edge enters
the catalog or trial. Check terminology and evidence with each subject editor.

| Starting point | Candidate cluster | Question to connect · Pergunta de ligação |
| --- | --- | --- |
| `concept:mpt-display/deeper` | `measurements` · te05-a | Can two readings agree despite a moved zero? Duas leituras podem coincidir mesmo com o zero deslocado? |
| `concept:mpt-unit/deeper` | `materials` · te04-a | How does a scale change affect the area in a drawing? Como uma mudança de escala afeta a área no desenho? |
| `project:mpt-compare/extend` | `film` · ar01-b | Can two paths agree on key frames and differ between them? Duas trajetórias podem coincidir nos quadros principais e divergir entre eles? |
| `question:mpt-bars/blocks` | `news` · pe04-a | Which headline fits the full scale? Que manchete condiz com a escala completa? |
| `concept:mpt-probability/idea` | `inheritance` · ls02-a | Which outcomes does a simple plant model treat as equally likely? Quais resultados um modelo simples de herança em plantas considera equiprováveis? |

## Reproduce privately

Run at the repository root. The default helper prints totals and writes no
files. These optional outputs stay outside the checkout.

~~~sh
module=content.starter.math-physical-theory.checks.reconcile
python3 -m "$module"
umask 077
work=$(mktemp -d)
python3 -m "$module" --trial > "$work/trial.json"
python3 -m "$module" --proposal > "$work/plan.json"
python3 -m knowledge check "$work/trial.json"
python3 -m knowledge compare content/pilot "$work/trial.json"
python3 -m knowledge coverage "$work/plan.json" --catalog "$work/trial.json" --locale pt-BR
python3 -m knowledge editions "$work/joined" --catalog "$work/trial.json"
sha256sum "$work/trial.json"
python3 -m offline plan --catalog "$work/trial.json" --preview
python3 -m accessibility.check_reader --catalog "$work/trial.json" --preview --require-native
~~~

The browser check opens every passage separately in both languages.
Reserve a quiet run for this step. It takes considerably longer than
the structural and link checks. Record page timeouts separately from
any missing language fields.

The sole integration owner decides how to reconcile later versions,
assemble any candidate, update the shared plan and record review evidence.
Do not transfer the disposable files into those paths.
