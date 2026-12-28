# Whose square is it? · De quem é a praça?

**Editorial draft for M8.4.** A fictional book fair in Praça das Mangueiras may
move to the afternoon. A box of reply cards, a museum plaque, a bench and a
notice board offer four ways in. Try any question, explanation or project
directly. No account, history, personal story or previous answer is needed.
The public records cited in the history strand are real. The fair, prices,
polls, scenes and creative texts were invented for this draft.

**Rascunho editorial da M8.4.** A feira do livro da Praça das Mangueiras
talvez passe para a tarde. Escolha uma entrada pela urna, pela placa, pelo
banco ou pelo mural. Abra qualquer pergunta, explicação ou projeto sem conta,
histórico, relato pessoal ou resposta anterior. Os documentos públicos citados
no percurso de história são reais. A feira, os preços, as enquetes, as cenas
e os textos literários foram criados para este rascunho.

The writing and translations in both languages were produced with AI. All
material awaits independent review and distribution permission. The optional
safety scene is for reading only. Skip it freely. No incident report, contact,
performance or rehearsal is part of the work.

A redação e as traduções nas duas línguas foram feitas com inteligência
artificial. Todo o material aguarda revisão independente e autorização para
distribuição. A cena sobre segurança é opcional e serve apenas para leitura.
Pode pular essa parte. Não é preciso relatar incidentes, procurar outra pessoa
nem representar a cena.

## Four invitations · Quatro convites

Start anywhere, or open `question:pcs-square/choose` for an overview.
Comece por onde quiser ou abra `question:pcs-square/choose` para conhecer a praça.

| Question · Pergunta | One way in · Uma entrada | Make or revise · Crie ou revise |
| --- | --- | --- |
| Did the whole neighborhood vote for a change? · O bairro inteiro pediu a mudança? | `question:pcs-poll/count` | `project:pcs-bulletin/make` · Two headlines · Duas manchetes |
| Whose voices reach the archive? · Que vozes chegam ao arquivo? | `question:pcs-archive/timeline` | `project:pcs-exhibit/make` · Pocket exhibition · Exposição de bolso |
| How many stories fit on a bench? · Quantas histórias cabem num banco? | `question:pcs-page/read` | `project:pcs-zine/make` · Tiny magazine · Revista de bolso |
| What could change the group's decision? · O que mudaria a decisão do grupo? | `question:pcs-turn/options` | `project:pcs-meeting/make` · Two budgets · Dois orçamentos |

- **Follow a word.** At `question:pcs-poll/count/selection`, open the
  definition and explore the sample. Try `concept:pcs-selection/look/frame`.
  Follow the link to framing, then return twice to the same two terms. The
  slips count replies. Changing “cards” to “residents” requires more evidence.
- **Siga uma palavra.** Em `question:pcs-poll/count/selection`, abra a definição
  e explore como a amostra foi formada. Em `concept:pcs-selection/look/frame`,
  siga a ligação para o enquadramento da notícia. Volte aos dois trechos.
  Que informação falta para trocar “fichas” por “moradores”?
- **Follow a date.** At `concept:pcs-recognition/probe`, try to shorten a
  description of the Casa Branca vote without changing what “first” means.
  Whose perspective is missing from two records issued by one institution?
- **Siga uma data.** Em `concept:pcs-recognition/probe`, resuma a votação
  sobre a Casa Branca sem mudar o sentido de “primeiro”. Que ponto de vista
  pode faltar em dois registros de uma mesma instituição?
- **Try another voice.** At `concept:pcs-line/probe`, move one line break and
  switch languages. Decide what happens to the image of a place or sound when
  “canto” becomes “corner”. Reading silently or describing the change works.
- **Experimente outra voz.** Em `concept:pcs-line/probe`, mude a quebra de
  verso e troque de língua. O que acontece com a ideia de lugar ou de som
  quando “canto” vira “corner”? Vale ler em silêncio ou descrever a diferença.

## Local inspection · Consulta local

Use the [project setup](../../../README.md) at the repository root. The first
commands inspect this draft. The last two open separate passages for comparison.
The [pilot](../../pilot/) owns the only copy of the fictional seedling table.

Na raiz do projeto, siga as [instruções de instalação](../../../README.md).
Os primeiros comandos consultam este rascunho. Os dois últimos abrem trechos
separados para comparar. A única cópia da tabela das plântulas fictícias está
no [piloto](../../pilot/).

```sh
lane=content/starter/people-culture-skills
python3 -m knowledge check "$lane"
python3 -m knowledge read --catalog "$lane" --preview --locale en question:pcs-square/choose
python3 -m knowledge meanings --catalog "$lane" --preview --locale pt-BR cronica
mkdir -p "$lane/dist"
work=$(mktemp -d "$lane/dist/read.XXXXXXXX")
python3 -m knowledge editions "$work/editions" --catalog "$lane"
python3 -m knowledge read --catalog "$lane" --preview --locale pt-BR learning-object:pcs-headline/test
python3 -m knowledge read --catalog content/pilot --preview --locale pt-BR learning-object:stage-data/compare
```

For a local reading copy, open `index.html` or `catalog-pt-BR.html` in the new
`editions` directory. Append a fragment such as `#question:pcs-archive/voices/origin`.
The two data tables have captions, column headers and equivalent worked text.
Citations link to outside resources that require a connection. Neither the
explanations nor the activities require fetching those resources.

Na nova pasta `editions`, abra `index.html` ou `catalog-pt-BR.html`. Para ir
direto a uma passagem, acrescente ao endereço, por exemplo,
`#question:pcs-archive/voices/origin`. As duas tabelas têm legendas,
cabeçalhos e explicações equivalentes em texto. As referências externas exigem
conexão. As explicações e atividades podem ser lidas sem consultar esses sites.

The [reconciliation proposals](reconciliation.json) stay separate from
the six [v1 inputs](../../../docs/contract.md). Cross-catalog links are
available only in a disposable test. See the [checks](checks/) for the
review procedure and the [curriculum](../../../docs/curriculum.md#people)
for wider aims.

As [propostas de conciliação](reconciliation.json) ficam fora dos seis
[arquivos do catálogo v1](../../../docs/contract.md). Os links entre os
catálogos funcionam apenas em um teste temporário. Consulte os
[testes](checks/) e o [mapa curricular](../../../docs/curriculum.md#people)
para ver o que ainda precisa ser investigado.
