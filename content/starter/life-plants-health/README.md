# A leaf, a breath and a headline · Uma folha, uma respiração e uma manchete

**Editorial draft.** All writing, including the originals in both languages,
used AI assistance. Translations are machine drafts. No independent fluency,
subject, clinical, veterinary, rights, device or learner review is claimed.
Every published lesson will need complete, independently reviewed English
and Brazilian Portuguese editions. This draft cannot be published.

**Rascunho editorial.** A redação original nos dois idiomas teve auxílio de
inteligência artificial. As traduções são automáticas. Ainda faltam revisão
independente de linguagem e conteúdo, análise clínica e veterinária, conferência
de direitos, testes em dispositivos reais e avaliação com participantes.
Cada aula precisa de versões completas e revisadas de forma independente em
inglês e português do Brasil antes da publicação.

## Pick a question · Escolha uma pergunta

| Try a question · Experimente | Map · Mapa | A place to start · Um ponto de partida |
| --- | --- | --- |
| Can two different pairs explain the same stripes? · Dois pares diferentes podem explicar as mesmas listras? | `pathway:lph-living/map` | `question:lph-look-alikes/look` |
| Does every sun leaf have more pores per area? · Toda folha de sol tem mais poros por área? | `pathway:lph-garden/detour` | `question:lph-sun/studies` |
| Does a food web show where shade falls? · A teia alimentar mostra onde bate a sombra? | `pathway:lph-garden/map` | `question:lph-garden/scene` |
| How does oxygen reach blood in a human and a carp? · Como o oxigênio chega ao sangue de uma pessoa e de uma carpa? | `pathway:lph-exchange/map` | `question:lph-breathe/carp` |
| Which group’s share of yes responses was twice the other’s? · Em qual grupo a proporção de respostas “sim” foi o dobro da observada no outro? | `pathway:lph-news/map` | `question:lph-twice/answers` |

Start at any depth. Follow a term for a definition, read the linked
explanation and return to the same word. No account, score, prior activity,
saved history or external reference is needed for a lesson. The suggested
order and five background links are optional. The plant, poll and physiology
activities use imagined scenes, pictures described in words or fictional
numbers. No living specimens or personal information are needed.

Comece em qualquer trecho. Abra uma definição, siga a ligação para saber
mais e volte à palavra de origem. Não é preciso ter conta, nota, histórico
nem acesso a fontes externas para acompanhar a aula. O percurso e as cinco
sugestões de leitura são opcionais. Use cenas imaginadas, descrições em
palavras e dados fictícios. As atividades dispensam seres vivos e dados pessoais.

| Choose either form · Escolha um formato | Text · Texto | Table · Tabela |
| --- | --- | --- |
| Inheritance · Herança | `learning-object:lph-stripe-cards` | `learning-object:lph-stripe-table` |
| Leaf surface · Superfície da folha | `learning-object:lph-patch-cards` | `learning-object:lph-patch-table` |
| Health literacy · Informação em saúde | `learning-object:lph-poll-cards` | `learning-object:lph-poll-table` |

Open `try` or `feedback` directly. Each pair has a common objective and the
same feedback. Captions decode the numeric rows. All diagrams are original
descriptions with a verbal route through each scene. There are no embedded
images, media or simulations. The optional projects are
`project:lph-shade/choices` and `project:lph-headline/edit`.

Abra `try` para explorar o desafio ou `feedback` para conferir o raciocínio.
Os dois formatos têm o mesmo objetivo e a mesma explicação da resposta.
As legendas identificam os códigos numéricos. Os esquemas são descritos
em palavras, sem imagens, gravações ou simulações incorporadas.
Experimente desenhar a horta ou reescrever a manchete.

## Check the draft · Confira o rascunho

Run from the repository root with the project development dependencies.
Use a new temporary directory for inspection copies. The public reader
intentionally refuses this draft. The commands below use editorial previews.

Na raiz do repositório, use as dependências de desenvolvimento do projeto.
Guarde as cópias de inspeção num diretório temporário novo. O leitor público
recusa o rascunho. Os comandos abaixo abrem prévias editoriais.

```sh
lane=content/starter/life-plants-health
work=$(mktemp -d)
python3 -B -m knowledge check "$lane"
python3 -B -m knowledge read question:lph-sun/count/dots --locale pt-BR --catalog "$lane" --preview
python3 -B -m knowledge meanings guelras --locale pt-BR --catalog "$lane" --preview
python3 -B -m knowledge editions "$work/editions" --catalog "$lane"
python3 -B -m authoring inspect "$lane" --target question:lph-sun
python3 -B -m authoring library --catalog "$lane"
python3 -B -m accessibility.publication --catalog "$lane" --preview
python3 -B -m authoring coverage --catalog "$lane"
python3 -B -m offline plan --catalog "$lane" --preview
PYTHONPATH=. python3 -B "$lane/checks/bridge.py" --locale pt-BR
python3 -B -m knowledge read learning-object:stage-data/compare --catalog content/pilot --locale pt-BR --preview
python3 -B -m unittest discover -s "$lane/checks" -v
```

See [how the pilot links work](RECONCILIATION.md) and the
[scope of the evidence and human checks](REVIEW.md).
Consulte o [mapa de integração](RECONCILIATION.md) e as
[verificações pendentes](REVIEW.md).
