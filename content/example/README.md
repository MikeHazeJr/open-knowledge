# Two versions of the seedling example

Both catalogs are local inspection material. Keep the original fixture and
the new draft side by side. Neither has publication approval.

| Path from the repository root | Purpose | Missing required English fields | Missing required pt-BR fields |
| --- | --- | ---: | ---: |
| [`content/example`](manifest.json) | Four-language fixture for fallback and right-to-left checks. This remains the default. | 13 | 99 |
| [`content/example/bilingual`](bilingual/manifest.json) | Draft for direct English and Brazilian Portuguese reading and review | 0 | 0 |

**Para conferir em português do Brasil**, abra a atividade
[`Da germinação às primeiras folhas`](bilingual/records.json) no rascunho
com o comando abaixo. Compare as observações de segunda e quarta-feira.
O valor de 2,5 cm é fictício. Ao mudar de idioma, confira se a mesma
expressão continua em foco. A revisão por falantes de português do Brasil
e por especialistas no assunto ainda está pendente.

## Inspect the draft

Use the [project setup](../../README.md) from the repository root.
The preview flag is for local editorial inspection. No account, history
or completed activity is needed. These commands leave the inputs untouched.

```sh
draft=content/example/bilingual
work=$(mktemp -d)
python3 -m knowledge check "$draft"
python3 -m knowledge compare content/example "$draft"
python3 -m knowledge read --preview --catalog "$draft" --locale pt-BR learning-object:seedling-stages/compare/folha
python3 -m knowledge meanings --preview --catalog "$draft" --locale en germination
python3 -m knowledge meanings --preview --catalog "$draft" --locale pt-BR germinacao
python3 -m offline pack "$work/example.zip" --catalog "$draft" --previous content/example --preview
python3 -m offline verify "$work/example.zip" --catalog "$draft" --preview
python3 -m offline restore "$work/example.zip" "$work/edition" --catalog "$draft" --preview
python3 -m accessibility.check_reader --catalog "$draft" --preview --archive "$work/example.zip" --require-native
python3 -m unittest discover -s content/example/checks -v
```

The [keyboard test](checks/test_keyboard.py) opens the draft without scripts
at a width of 320 CSS pixels. It follows the definition of *true leaf*,
returns to the same term, changes languages, and repeats the trip with
*folha verdadeira*. The [catalog tests](checks/test_bilingual.py) also
remove a body and make a translation stale in separate in-memory copies.
Both must be flagged even when a fallback can be displayed.

The ordinary atlas and workshop previews still use the original fixture.
Pass the draft explicitly to the inspection commands above. The reader
builder refuses unreviewed input. The existing M4 activity fields can be
checked against this draft separately from the workshop UI and media.

## Evidence for independent review

The starting point is [`3e9ac2e`](https://github.com/MikeHazeJr/open-knowledge/commit/3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4).
The [six-file v1 catalog](../../docs/contract.md) preserves the example’s
31 records, 14 links, aliases, term destinations, original passages and
source locators. The canonical draft export has 67,936 bytes and SHA-256
`0f4eb901e5f6fa31dc8a1291f4b7bde6e6d5cc9c437824fa862660671b2eedca`.
The separate [pilot](../pilot/README.md) has its own revision history.
Compare each draft to the original fixture, never to the other draft.

- The draft supplies all 174 required text maps and four optional vocabulary
  maps in both launch languages. It retains the partial Arabic and Spanish
  text as test material. Neither is a launch language.
- The [translation ledger](bilingual/translations.json) adds 24 machine
  drafts. Four existing Portuguese translations advance to revision 2 for
  the catalog, the first-leaves question, cotyledons and true leaves.
  The new English search synonym *plant root* advances that concept’s
  original to revision 2. Its three translations still have their previous
  text and now reference that exact revision as drafts. The other new
  English vocabulary list belongs to the Portuguese seedling activity.
- Two of the 24 new translations now have draft revision 2. Both still
  refer to source revision 1. The English `claim:seedling-milestones`
  selects three successive milestones from Embrapa’s four-stage production
  cycle. The pt-BR `claim:water-swelling` limits the example to an early
  change. [Missouri Extension](https://extension.missouri.edu/news/germination-101)
  connects water uptake to swelling in the second bullet under *Water*.
  The example makes no claim about viability, rate or when leaves emerge.
- [Claim links](bilingual/links.json) keep the original titles, citations and
  locators associated with the [source records](bilingual/records.json).
  Translated titles help readers identify a work. They do not imply that
  the publisher offers it in that language. See Embrapa, *Produção de Mudas
  de Hortaliças*, [printed page 116, PDF page 117](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1050963/1/Producao-de-Mudas-de-Hortalicas.pdf#page=117)
  for the order of seedling stages. The example days and heights are
  fictional. The [Wisconsin Fast Plants description](https://fastplants.org/2026/01/15/when-to-plant-fast-plants/)
  applies to the program’s own plants.
- The [shared inventory](../inventory.json) references the original
  revisions. The [comparison plan](checks/inspection_plan.py) adjusts
  only the Portuguese first-leaves reference and both plant-root references
  in a temporary copy. It preserves 15 draft entries and 1,275 planned entries.
  It adds no curriculum coverage.

```sh
python3 -m content.example.checks.inspection_plan > "$work/plan.json"
python3 -m knowledge coverage "$work/plan.json" --catalog "$draft" --json
```

Run each strict check separately. Both should exit 1. M6 should report
no missing or stale launch text, with 32 targets per language still
needing review. M7 should report complete fields and no completed native
reviews. The [original rights](bilingual/rights.json) remain pending.

```sh
python3 -m accessibility.publication --catalog "$draft" --preview --require-ready
python3 -m authoring coverage --catalog "$draft" --require-complete
```

Independent M6 and M7 reviewers should verify the exact candidate, including
the previous fixture’s fallback behavior, the new rendered passages and the
publication refusals. Qualified subject and language review, source and
rights checks, integrated media, real devices and assistive technology remain
open. [Goal status](../../docs/goals/INDEX.md) is unchanged.
