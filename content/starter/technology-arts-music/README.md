# A paper theatre · Um teatro de papel

**Editorial draft for M8.3.** A paper bird bows, a bell sounds from outside the
frame and a director finds an extra mark on the cue sheet. Explore the scene
as a designer, programmer or musician. You can do everything in words and
numbers, in any order, without equipment, a recording, a profile or a score.

**Rascunho editorial para a M8.3.** Um pássaro de papel faz uma reverência,
um sino toca fora de quadro e a direção encontra um sinal a mais na folha de
marcações. Explore a cena pela composição visual, pela programação ou pela
música. Dá para fazer tudo com palavras e números, na ordem que preferir,
sem equipamento, gravação, cadastro ou partitura.

The examples are fictional. AI assisted the original writing and the
translations. Independent subject, language, accessibility, rights, safety
and learner review are pending. Keep generated editions private.

Os exemplos são fictícios. A redação e a tradução tiveram auxílio de IA.
Ainda faltam revisões independentes de conteúdo, linguagem, acessibilidade,
direitos de uso e segurança, além de testes com participantes. Mantenha as
prévias geradas em ambiente privado.

## Choose a question · Escolha uma pergunta

| Start here · Comece aqui | Optional route · Percurso opcional | Make or revise · Crie ou revise |
| --- | --- | --- |
| Why did the bell get an extra cue? · Por que o sino recebeu um sinal a mais? `question:tam-echo/scene` | Technology and engineering · Tecnologia e engenharia `pathway:tam-control/map` | Change one limit on the cue card. · Mude um limite no cartão de sinais. `project:tam-control/revise` |
| Did the bell leave the stage? · O sino saiu do palco? `question:tam-hidden/scene` | Arts and media · Artes e produção criativa `pathway:tam-scene/map` | Describe two endings for the same sound. · Descreva dois finais para o mesmo som. `project:tam-stage/make` |
| Can six beats have two groupings? · É possível agrupar seis tempos de duas formas? `question:tam-count/scene` | Music and sound · Música e som `pathway:tam-music/map` | Fit a bow and a pause into three seconds. · Encaixe uma reverência e uma pausa em três segundos. `project:tam-timing/make` |
| Can two tracks cancel? · Duas faixas podem se anular? `question:tam-silence/scene` | Check a two-track mix · Confira a mixagem de duas faixas `skill:tam-balance/method` | Find two pairs that give the same sum. · Ache dois pares que dão a mesma soma. `project:tam-timing/revise` |

**Try a different route.** At `question:tam-transfer/plan` one line says
when the bell is due. What else would you need to know to infer what the
audience saw and heard? Follow any underlined term to explore a principle.
Each definition has a link to a longer explanation and a way back to the
same word. For a second attempt, try either version of the exercise.

**Experimente outro caminho.** Em `question:tam-transfer/plan` uma linha
indica quando o sino deve tocar. De que outras pistas você precisaria para
deduzir o que o público viu e ouviu? Abra um termo sublinhado para explorar
uma ideia. Cada definição dá acesso a uma explicação mais longa e permite
voltar à mesma palavra. Para tentar de novo, escolha uma das versões.

| Activity · Atividade | Prose · Texto | Table · Tabela |
| --- | --- | --- |
| Follow the cue rule · Acompanhe a regra dos sinais | `learning-object:tam-call-sheet/trace` | `learning-object:tam-call-log/trace` |
| Crop the view · Recorte a imagem | `learning-object:tam-view-notes/compare` | `learning-object:tam-view-chart/compare` |
| Count complete beats · Conte os tempos completos | `learning-object:tam-pulse-notes/compare` | `learning-object:tam-pulse-chart/compare` |
| Compare two mixes · Compare duas mixagens | `learning-object:tam-mix-notes/compare` | `learning-object:tam-mix-chart/compare` |

## Local review · Revisão local

Use the [project setup](../../../README.md#verify). From the repository
root, run these commands together in one shell. The only output directory
is temporary. Visiting an external citation requires a connection.

Siga as [instruções do projeto](../../../README.md#verify). Na raiz do
repositório, execute os comandos abaixo na mesma sessão do terminal.
As prévias ficam numa pasta temporária. Para abrir uma fonte externa,
é preciso ter acesso à internet.

```sh
umask 077
work=$(mktemp -d)
p=content/starter/technology-arts-music
python3 -m knowledge check "$p"
python3 -m knowledge read --catalog "$p" --preview --locale pt-BR question:tam-echo/trace/band
python3 -m knowledge meanings --catalog "$p" --preview --locale en "beat duration"
python3 -m knowledge meanings --catalog "$p" --preview --locale pt-BR "grafico de barras"
python3 -m knowledge editions "$work/editions" --catalog "$p"
python3 -m content.starter.technology-arts-music.framing "$work/framing"
python3 -m unittest discover -s "$p/checks" -v
```

Use a browser that permits local documents or a private test mirror.
In the private `editions` directory, start with `index.html` or
`catalog-pt-BR.html`. Append `#` and a passage ID from the tables above.
Every exercise also has a direct `/feedback` level. Keep each directory
together. Both editions work without scripting.

Use um navegador que permita abrir arquivos locais ou um ambiente privado
de testes. Na pasta `editions`, abra `catalog-pt-BR.html` ou `index.html`.
Acrescente `#` e o identificador de um trecho das tabelas acima ao endereço.
Cada exercício também tem um nível `/feedback` de acesso direto. Mantenha
os arquivos de cada pasta juntos. As duas versões funcionam sem scripts.

## What did the crop change? · O que o recorte mudou?

First compare the theatre props at `concept:tam-baseline/idea`. Then
open `framing/index.html`. Compare the lengths of the bars in A and B.
Follow the data link to find out whether the seedling with greater dry
mass had its first true leaf earlier. The table and the written explanation
work without the drawings. The review page reads the [pilot](../../pilot/)
record `learning-object:stage-data` directly and links back to that exercise.

Primeiro, compare os objetos do teatro em `concept:tam-baseline/idea`.
Depois abra `framing/catalog-pt-BR.html`. Compare os comprimentos das
barras em A e B. Consulte os dados para descobrir se a primeira folha
verdadeira surgiu antes na plântula de maior massa seca. A tabela e a
explicação por escrito bastam para acompanhar o raciocínio sem as figuras.
A prévia lê o registro `learning-object:stage-data` diretamente do
[piloto](../../pilot/) e oferece um link para o exercício original.

[Technical checks and open reviews · Verificações técnicas e revisões pendentes](HANDOFF.md)
