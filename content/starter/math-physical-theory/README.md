# How far did the disk go? · Até onde o disco foi?

**M8.1 · Machine-authored drafts for editorial inspection.** A disk that travels
120 cm in 3 seconds can beat one that travels 150 cm in 5 seconds on average
speed. Would a photo at the finish line tell you which one moved faster during
the last second? Try the race, look inside a measurement or leave the track for
a real test of free fall.

**M8.1 · Rascunhos gerados por máquina para revisão.** Um disco que percorre
120 cm em 3 segundos pode ter uma rapidez média maior que outro que percorre
150 cm em 5 segundos. Uma foto na chegada mostraria qual deles foi mais rápido
no último segundo? Explore a corrida, investigue uma medida ou saia da pista
para conhecer um teste real de queda livre.

Both languages have complete draft fields. All records, translations and
rights decisions still need independent review. This preparatory slice
earns no milestone credit. Formal expansion depends on the pilot review
in [the roadmap](../../../MILESTONES.md).

Os textos em inglês e português do Brasil ainda precisam de revisão por
pessoas fluentes em cada idioma e por especialistas. A publicação continua
bloqueada. A análise de direitos, os testes com pessoas e a avaliação do
piloto seguem pendentes.

## Pick any question · Escolha uma pergunta

| Start anywhere · Comece por onde quiser | Try this · Experimente | Optional map · Mapa opcional |
| --- | --- | --- |
| `question:mpt-farther` | Compare the two trips per second. Compare os dois percursos por segundo. | `pathway:mpt-measure` |
| `question:mpt-bars` | Count the visible boxes and uncover the rest. Conte os quadrinhos visíveis e descubra os que ficaram escondidos. | `pathway:mpt-measure` |
| `question:mpt-stop` | Follow four joules as the disk stops. Acompanhe quatro joules até a parada do disco. | `pathway:mpt-motion` |
| `question:mpt-middle` | Choose when to take a third picture. Escolha quando tirar uma terceira foto. | `pathway:mpt-evidence` |
| `question:mpt-moon` | Compare the lunar demonstration with an orbital measurement. Compare a demonstração na Lua com uma medida em órbita. | `pathway:mpt-evidence` |
| `question:mpt-next` | Draw a card or predict the next slide. Sorteie um cartão ou faça uma previsão para a próxima jogada. | `pathway:mpt-chance` |

Each map has `/map` and `/branch`. The maps introduce mathematics,
physical science, theoretical science and probability.
Open `/look`, `/compare` or `/deeper` directly on any question. Try
`question:mpt-bars/blocks` by speaking or sketching and
`concept:mpt-acceleration/position` to derive the half-second prediction.
There are no required steps, accounts, saved scores or equipment.

Os mapas apresentam matemática, ciências físicas, ciências teóricas e
probabilidade. Você pode ir direto a qualquer trecho. Em
`question:mpt-middle/compare/gap`, abra “resíduos”, siga até “critério de
comparação” e volte pelas duas definições até a palavra de partida.
A troca de idioma mantém o endereço do trecho. Você pode fazer os desafios
em voz alta ou no papel, sem cadastro, pontuação ou pré-requisito.

## Work it out · Hora de experimentar

Each row offers the same problem and feedback in a short account and a table.
Use either `/try` or `/feedback`. The corresponding project offers `/make`,
`/extend` and two hints. A skill states what to explain.

Em cada linha, o relato e a tabela trazem o mesmo problema e a mesma
devolutiva. Escolha o formato, confira sua resposta e experimente mudar
uma condição. Cada projeto traz duas dicas e um desafio extra.

| Investigation · Investigação | Account · Relato | Table · Tabela | Project · Projeto |
| --- | --- | --- | --- |
| Two ways to finish · Duas narrações | `learning-object:mpt-race-notes` | `learning-object:mpt-race-table` | `project:mpt-race` |
| Four energy tokens · Quatro fichas de energia | `learning-object:mpt-energy-notes` | `learning-object:mpt-energy-table` | `project:mpt-energy` |
| Test a rule · Teste uma regra | `learning-object:mpt-compare-notes` | `learning-object:mpt-compare-table` | `project:mpt-compare` |
| Two captions · Duas legendas | `learning-object:mpt-cards-notes` | `learning-object:mpt-cards-table` | `project:mpt-cards` |

The slides, cards and seedling comparison are fictional. The Apollo 15 and
MICROSCOPE accounts describe reported observations. The explanation about
switching surfaces is still a hypothesis. Its proposed comparison has no
experimental results here.

Os dados das jogadas, dos cartões e das plântulas são fictícios. A Apollo 15
e a missão MICROSCOPE fornecem observações reais com limites de precisão.
A explicação sobre a troca de superfície é uma hipótese. Não há resultados
experimentais dessa comparação aqui.

## Local inspection · Inspeção local

Use the [repository environment](../../../README.md#verify) from the root.
To compare the two editions privately, open `index.html` and
`catalog-pt-BR.html` in the new directory. Only source links need a network
connection. The ordinary published reader refuses these drafts.

A partir da raiz do repositório, use os comandos abaixo. Abra os arquivos
HTML no diretório temporário para comparar as versões sem conexão.
Apenas os links para as fontes externas dependem da internet. Mantenha as
cópias de revisão fora do repositório.

~~~sh
d=content/starter/math-physical-theory
python3 -m knowledge check "$d"
python3 -m knowledge read question:mpt-middle/compare/gap --catalog "$d" --preview --locale pt-BR
python3 -m knowledge meanings "prediction difference" --catalog "$d" --preview --locale en
python3 -m knowledge meanings "vies de selecao" --catalog "$d" --preview --locale pt-BR
umask 077
work=$(mktemp -d)
python3 -m knowledge editions "$work/editions" --catalog "$d"
~~~

The six standard JSON inputs follow the [v1 contract](../../../docs/contract.md).
English is the default. The source language is recorded per item, with
46 originals in each language and a separate machine translation of every
item and of the catalog. No field represents human approval.

Consulte o [mapa de integração](RECONCILIATION.md) para as ligações propostas,
as [notas sobre fontes](SOURCES.md) para a origem das afirmações e os
[exercícios de revisão](CHECKS.md) para conferir as contas e os testes.
These notes also identify the outstanding human checks.
