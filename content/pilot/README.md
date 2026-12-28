# Three questions to explore

**Editorial preview only.** All text, activities, sources, claims and translations
are drafts. The authoring process used AI, including for original writing in
both languages. No independent subject, language, safety, rights or learner
review has taken place. Project permission to distribute the content is
pending. There is no learner data here.

**Prévia editorial.** O material está em rascunho. Usamos inteligência artificial
na redação e na tradução. Ainda faltam revisões independentes de conteúdo,
linguagem, segurança e direitos de uso. Não houve teste com participantes.
Explore em qualquer ordem. Nenhuma resposta, conta ou atividade anterior é
necessária para abrir um texto, uma explicação mais detalhada ou um projeto.

| Start anywhere · Comece por onde quiser | Question · Pergunta | Optional project · Projeto opcional |
| --- | --- | --- |
| How does a dry seed reach its first true leaves? · Como uma semente seca chega às primeiras folhas verdadeiras? | `question:from-seed/look` | `project:leaf-story/make` |
| Why do instruments sound different on the same note? · Por que dois instrumentos soam diferentes ao tocar a mesma nota? | `question:two-voices/notice` | `project:tone-portrait/make` |
| Can two drawings suggest a spacecraft’s flight? · Como dois desenhos podem sugerir o voo de uma nave? | `question:draw-a-flight/scene` | `project:flight-strip/make` |

Try `question:in-between/transfer` from any route. A leaf that stays visible
can bracket an event. A repeating motion can return to the same position
between observations. Explain which assumption changed.

Experimente `question:in-between/transfer` em qualquer percurso. Se a folha
continua visível, dá para delimitar quando ela apareceu. Entre duas observações,
um objeto em movimento periódico pode voltar à mesma posição. Qual hipótese
mudou?

## Inspect a local copy

From the repository root, use the [project setup](../../README.md). Run the
following commands in one shell. Only the temporary directory receives output.

```sh
work=$(mktemp -d)
python3 -m knowledge check content/pilot
python3 -m knowledge compare content/example content/pilot > "$work/changes.json"
python3 -m knowledge read --catalog content/pilot --preview --locale pt-BR question:from-seed/explain
python3 -m knowledge meanings --catalog content/pilot --preview --locale en root
python3 -m knowledge meanings --catalog content/pilot --preview --locale pt-BR raiz
python3 -m knowledge editions "$work/editions" --catalog content/pilot
python3 -m unittest discover -s content/pilot/checks -v
node --test content/pilot/checks/string-workshop.mjs activities/tests/models.mjs
```

Open `index.html` or `catalog-pt-BR.html` from the new `editions` directory.
Try appending `#question:first-leaves/compare/next-leaf` to the local address.
Open the term, follow the deeper explanation, inspect the linked seed leaf
and return to each exact occurrence. Try the other language while focused on
a term. The copies use relative links and require no server. Claims and source
context work offline. Visiting a publisher requires a connection. The normal
guest reader rejects this draft. The explicit preview is for editorial work.

The six JSON files are the sole [v1 authoring input](../../docs/contract.md).
The example stays separate. Revisions preserve its permanent IDs, aliases,
original languages, levels and term destinations. The two editions share a
catalog. English is the initial development view. The source language on each
record identifies the original wording and native bibliographic title. Both
languages have original and translated records. No fallback counts as coverage. The [integration examples](handoff.md) cover
reader behavior, activity checks, inclusion and source review.

## What to examine

See the [integrated pilot review](CORRECTIONS.md) for the numeric keys,
workshop limits, source check and remaining reviews. The [first checkpoint](EVIDENCE.md)
records the earlier draft and its tests.

| M3 work | Reviewable draft | Still open |
| --- | --- | --- |
| 3.1 Plant development | `pathway:looking-for-leaves` connects reserves and respiration, dormancy, light, genetic variation, the shoot apex, event windows and controls. `question:more-mass` separates dry mass at a given age from timing. | Botanical and statistical review, including species, causal scope and the visibility criterion |
| 3.2 Contrasting journeys | `pathway:hearing-a-string` separates frequency from mechanical coupling and magnetic conversion. `pathway:drawing-a-flight` contrasts animation rules with modeled orbital motion. | Acoustics, specialist signal review, mechanics, animation and art review |
| 3.3 Learning design | 47 concepts, 11 questions, 5 skills, 11 learning objects, 3 projects and 3 optional paths. Every learning record has two or more directly reachable levels. | Verify reading load, alternate representations, misconceptions, explanations and transfer with people in each language |
| 3.4 Evidence | 37 claims with scopes, 45 source records and 68 evidence links. See the [review and learner plan](review.md). | Qualified independent reviewers, rights decisions, a consented pilot, corrections and new independent review of changed revisions |

### Five ways to investigate without equipment

Use either representation, skip to feedback or make your own version. All
numbers in these tables are invented. They are separate from reported results.
The extra diary `learning-object:seedling-stages` starts in Brazilian Portuguese.
Use the prefixes `skill:` and `learning-object:` with the names below.

| Skill | Text | Table | Ask the reader to change one detail |
| --- | --- | --- | --- |
| `bound-an-event` | `two-notes` | `two-checks` | Replace the clear day 5 view with an unreadable one. Which bounds survive? |
| `compare-outcomes` | `stage-cards` | `stage-data` | Swap just the masses. Does the order of appearance change? |
| `trace-a-signal` | `signal-sketch` | `signal-map` | Label the missing part, then place the rate beside a repeating motion. |
| `compare-timbre` | `tone-cards` | `tone-data` | Find one pair sharing the attack and a different pair sharing the listed spectrum. |
| `model-flight` | `flight-notes` | `flight-data` | Keep both endpoints. Change the pause or the camera and describe the middle. |

## Coverage proposal for the integration owner

```sh
python3 -m content.pilot.checks.edition_inventory
python3 -m content.pilot.checks.edition_inventory --rows > "$work/editions.json"
python3 -m content.pilot.checks.coverage_proposal > "$work/proposal.json"
python3 -m knowledge coverage "$work/proposal.json" --catalog content/pilot --locale pt-BR
python3 -m knowledge coverage "$work/proposal.json" --catalog content/pilot --json > "$work/report.json"
```

The edition inventory lists each depth in both languages plus the supporting
claim, source and catalog records. Inspect field names, missing language
entries, source and translation revisions, rights gaps and review holds.
This local diagnostic checks authoring data. Human reviewers must judge
accuracy, fluency and the actual experience of using each representation.

The optional coverage proposal is specific to inventory revision 3 and pilot revision
5. The proposal recomputes draft evidence references, preserves the original
slot choices, fills their three missing language counterparts and adds twenty
more slots per language. It covers selected targets only. Inspect the evidence
for every new slot before changing any shared plan. Textual descriptions of
visuals, sounds and motion receive no credit for delivered diagrams, recordings
or simulations. Only the integration owner can change the shared inventory.

Every published lesson must be natural and complete in **each** official
language. At launch this means English and Brazilian Portuguese. Review the
entire lesson and its dependencies in each language, including vocabulary,
explanations, examples, activities, hints, feedback, captions, equivalent
descriptions and evidence context. Review the original independently too.
Arabic is a directionality test elsewhere. Draft completeness checks cannot
establish native quality. The inventory is an editorial planning tool. A
person’s reading order, prior knowledge, answers and private history have
no effect on access or publication status.
