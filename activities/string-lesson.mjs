// Original model examples. Frequencies are calculated, never sampled from a recording.
export const stringLesson = {
  en: {
    title: 'What changes a string’s frequency?',
    lead: 'Two strings can vibrate at the same frequency for different reasons. Start with one ideal string and change a single setting at a time.',
    goal: 'Predict how one change affects a mode. Use frequency, period or a labeled sketch to explain your reasoning and say what the model leaves out.',
    diagram: 'Standing wave on a string with two fixed ends',
    chapterTitle: 'Three ways to see 200 Hz',
    chapters: [
      {
        title: 'Start at 100 Hz',
        settings: {},
        caption: 'This half-metre string vibrates a hundred times per second in its first mode. Each end stays still.',
        visual: 'One curved section moves between two fixed points called nodes. The dashed line marks the opposite extreme. Motion is slowed for inspection throughout.',
      },
      {
        title: 'Change the mode',
        settings: { mode: 2 },
        caption: 'Keep the string as it is. Its second mode has a still point in the middle and a frequency of two hundred hertz.',
        visual: 'Two curved sections move in opposite directions. Three dots mark nodes at the ends and centre. The length remains 0.5 m.',
      },
      {
        title: 'Halve the length',
        settings: { length: 0.25 },
        caption: 'Return to the first mode and halve the vibrating length. We reach two hundred hertz again, with just one curved section.',
        visual: 'The label now reads 0.25 m. The sketch fits each string to the same frame. Only the two ends are nodes.',
      },
      {
        title: 'Change tension',
        settings: { tension: 160 },
        caption: 'Restore the original length. Four times the original tension also gives two hundred hertz. Frequency alone cannot tell us what changed.',
        visual: 'One curved section spans 0.5 m again. Tension changed from 40 to 160 newtons. The drawing shows a mode shape, not force.',
      },
    ],
    assumptions: 'This mathematical model uses a uniform, perfectly flexible string with fixed ends, constant tension and small sideways vibrations. It leaves out damping, stiffness and the instrument body. It predicts individual mode frequencies. It cannot tell us the loudness or full tone colour of an instrument.',
    instructions: 'Begin with a 0.5 m string, 40 newtons (N) of tension and 4 grams per metre (g/m). Select a mode and compare its row with the first. One hertz (Hz) is one cycle per second. The period is the time for one cycle, here in milliseconds (ms).',
    controls: { length: 'Vibrating length', tension: 'Tension', density: 'Mass per length', mode: 'Mode number' },
    legend: 'Dots mark nodes that stay still. The solid and dashed lines show opposite extremes of motion. Each length fills the frame.',
    table: 'First four ideal modes, rounded to three decimal places where needed',
    columnKey: 'λ is the wavelength, f the frequency and P the period.',
    columns: ['Mode', 'Wavelength (m)', 'Frequency (Hz)', 'Period (ms)'],
    manual: 'To calculate another case, divide grams per metre by 1,000 for μ in kg/m. With tension T in N, speed v = √(T / μ) in m/s. For length L in m and mode n, wavelength λ = 2L / n. Frequency f = v / λ. Period in ms = 1,000 / f.',
    worked: [
      'With 4 g/m, the mass per length is 0.004 kg/m. At 40 N the wave speed is √(40 / 0.004) = 100 m/s.',
      'For a length of 0.5 m the first mode fits half a wavelength. Its wavelength is 1 m. Dividing 100 m/s by 1 m gives 100 Hz. Each cycle takes 10 ms.',
      'At the same speed, halving the length halves the first wavelength. Dividing 100 m/s by 0.5 m gives 200 Hz. The period falls to 5 ms.',
    ],
    hints: [
      'Keep tension and mass per metre fixed. Look at the gap between neighbouring nodes.',
      'A gap is half a wavelength. What happens to the wavelength if the length halves in the same mode?',
      'Divide the same speed by a smaller wavelength. Check your prediction with the period column.',
    ],
    recall: {
      question: 'What does a node on this ideal string do?',
      answers: [
        ['It stays still in the selected mode', 'Yes. Count both ends and any still points between them. The second mode has three nodes.'],
        ['It moves the farthest', 'Find a point midway between two nodes. That is where this mode has its largest motion.'],
      ],
    },
    predict: {
      question: 'Keep the first mode and all initial settings except tension. How does 160 N compare with 40 N?',
      answers: [
        ['Four times the frequency', 'That assumes a direct proportion. Speed depends on the square root of tension. Try taking the square root of four.'],
        ['Twice the frequency', 'Yes. Four times the tension doubles wave speed. With the same wavelength, 100 Hz becomes 200 Hz.'],
        ['No change', 'The nodes stay in place but the wave speed changes. Compare 10 ms per cycle at 40 N with 5 ms at 160 N.'],
      ],
    },
    compare: {
      question: 'One model shows 200 Hz in mode 2 at 0.5 m. Another shows 200 Hz in mode 1 at 0.25 m. Tension and mass per metre match. Which evidence distinguishes the two?',
      answers: [
        ['Compare periods', 'Both periods are 5 ms. Try counting the points that stay still instead.'],
        ['Look for a node in the middle', 'Yes. In mode 2 the centre stays still. In mode 1 it moves the farthest. You can also compare the lengths.'],
        ['Decide that both instruments sound identical', 'A single frequency leaves out the strength of the other modes and how sound changes over time. Compare only what this model predicts.'],
      ],
    },
    explain: 'Choose a new combination that gives 200 Hz. Explain it aloud, label a diagram or show your arithmetic. Describe a measurement that could distinguish it from a different combination.',
    rubric: 'One solution keeps 0.5 m, 40 N and mode 1, but uses 1 g/m. Wave speed becomes 200 m/s and wavelength remains 1 m. Check your units and compare one variable at a time. Other combinations can work.',
    transfer: 'A fictional camera takes a frame every 10 ms. Two ideal strings start at maximum displacement in mode 1, one at 100 Hz and one at 200 Hz. Can the frames alone distinguish their rates if you look only at the centre position?',
    transferAnswer: 'No. In 10 ms the first completes one cycle and the second completes two. Each returns to its own starting position. Add a frame at 5 ms. The first is at the opposite extreme and the second is back at its start.',
  },
  'pt-BR': {
    title: 'O que muda a frequência de uma corda?',
    lead: 'Duas cordas podem vibrar na mesma frequência por motivos diferentes. Comece com uma corda ideal e mude um ajuste de cada vez.',
    goal: 'Preveja como uma mudança afeta um modo de vibração. Use a frequência, o período ou um desenho com legendas para explicar o raciocínio. O que fica de fora do modelo?',
    diagram: 'Onda estacionária numa corda com as duas pontas fixas',
    chapterTitle: 'Três maneiras de chegar a 200 Hz',
    chapters: [
      {
        title: 'Comece em 100 Hz',
        settings: {},
        caption: 'No primeiro modo, esta corda de meio metro vibra cem vezes por segundo. As duas pontas ficam paradas.',
        visual: 'Um trecho curvo se move entre dois pontos fixos, chamados nós. A linha tracejada marca o extremo oposto. O movimento é mostrado em câmera lenta ao longo de toda a animação.',
      },
      {
        title: 'Mude o modo',
        settings: { mode: 2 },
        caption: 'Mantenha a mesma corda. No segundo modo, o ponto central fica parado e a frequência é de duzentos hertz.',
        visual: 'Dois trechos curvos se movem em sentidos opostos. Três pontos marcam os nós nas pontas e no centro. O comprimento continua sendo 0,5 m.',
      },
      {
        title: 'Reduza à metade',
        settings: { length: 0.25 },
        caption: 'Volte ao primeiro modo e reduza o comprimento vibrante à metade. Voltamos a duzentos hertz, agora com um só trecho curvo.',
        visual: 'A marcação indica 0,25 m. O desenho ajusta cada corda à mesma moldura. Só as duas pontas são nós.',
      },
      {
        title: 'Mude a tensão',
        settings: { tension: 160 },
        caption: 'Volte ao comprimento inicial. Quadruplicar a tensão também resulta em duzentos hertz. Só a frequência não revela o que mudou.',
        visual: 'Um trecho curvo volta a ocupar 0,5 m. A tensão passou de 40 para 160 newtons. O desenho mostra a forma do modo de vibração e não a força.',
      },
    ],
    assumptions: 'O modelo matemático considera uma corda uniforme e perfeitamente flexível, com pontas fixas, tensão constante e pequenas vibrações laterais. Ele desconsidera o amortecimento, a rigidez e o corpo do instrumento. Prevê frequências de modos individuais. Não determina a intensidade do som nem o timbre completo do instrumento.',
    instructions: 'Comece com uma corda de 0,5 m, tensão de 40 newtons (N) e massa de 4 gramas por metro (g/m). Selecione um modo e compare a linha dele com a primeira. Um hertz (Hz) corresponde a um ciclo por segundo. O período é o tempo de um ciclo, aqui em milissegundos (ms).',
    controls: { length: 'Comprimento vibrante', tension: 'Tensão', density: 'Massa por comprimento', mode: 'Número do modo' },
    legend: 'Os pontos indicam os nós, que ficam parados. As linhas contínua e tracejada mostram os extremos opostos do movimento. Cada comprimento ocupa toda a moldura.',
    table: 'Primeiros quatro modos ideais, com arredondamento para até três casas decimais',
    columnKey: 'λ é o comprimento de onda, f é a frequência e P é o período.',
    columns: ['Modo', 'Comprimento de onda (m)', 'Frequência (Hz)', 'Período (ms)'],
    manual: 'Para testar outro caso, divida a massa em gramas por metro por 1.000 e obtenha μ em kg/m. Com a tensão T em N, a velocidade v = √(T / μ) em m/s. Para o comprimento L em m e o modo n, o comprimento de onda é λ = 2L / n. Frequência f = v / λ. Período em ms = 1.000 / f.',
    worked: [
      'Com 4 g/m, a massa por comprimento é 0,004 kg/m. A 40 N, a velocidade da onda é √(40 / 0,004) = 100 m/s.',
      'Para 0,5 m de corda, o primeiro modo acomoda meia onda. O comprimento de onda é 1 m. Dividindo 100 m/s por 1 m, obtemos 100 Hz. Cada ciclo dura 10 ms.',
      'Com a mesma velocidade, reduzir a corda à metade reduz à metade o comprimento de onda do primeiro modo. Dividindo 100 m/s por 0,5 m, obtemos 200 Hz. O período cai para 5 ms.',
    ],
    hints: [
      'Mantenha a tensão e a massa por metro. Observe a distância entre nós vizinhos.',
      'Entre dois nós vizinhos cabe meia onda. O que acontece com o comprimento de onda se a corda ficar com metade do comprimento no mesmo modo?',
      'Divida a mesma velocidade por um comprimento de onda menor. Confira a previsão na coluna do período.',
    ],
    recall: {
      question: 'O que faz um nó nessa corda ideal?',
      answers: [
        ['Fica parado no modo escolhido', 'Isso. Conte as duas pontas e os pontos parados entre elas. O segundo modo tem três nós.'],
        ['É o ponto que mais se move', 'Procure o meio do caminho entre dois nós vizinhos. É ali que o movimento tem maior amplitude nesse modo.'],
      ],
    },
    predict: {
      question: 'Mantenha o primeiro modo e todos os valores iniciais, exceto a tensão. O que muda ao passar de 40 N para 160 N?',
      answers: [
        ['A frequência quadruplica', 'Essa previsão supõe uma proporção direta. A velocidade depende da raiz quadrada da tensão. Experimente calcular a raiz quadrada de quatro.'],
        ['A frequência dobra', 'Isso. Quadruplicar a tensão dobra a velocidade da onda. Com o mesmo comprimento de onda, passamos de 100 Hz para 200 Hz.'],
        ['Nada muda', 'Os nós ficam no mesmo lugar, mas a velocidade da onda muda. Compare os 10 ms por ciclo a 40 N com os 5 ms a 160 N.'],
      ],
    },
    compare: {
      question: 'Um modelo indica 200 Hz no modo 2 com 0,5 m. Outro indica 200 Hz no modo 1 com 0,25 m. A tensão e a massa por metro são iguais. Que evidência permite distinguir os dois?',
      answers: [
        ['Comparar os períodos', 'Os dois períodos são de 5 ms. Experimente contar os pontos que ficam parados.'],
        ['Procurar um nó no meio', 'Isso. No modo 2 o centro fica parado. No modo 1 é o ponto que mais se move. Também dá para comparar os comprimentos.'],
        ['Concluir que os instrumentos têm som idêntico', 'Uma única frequência não revela a intensidade dos outros modos nem como o som muda ao longo do tempo. Compare só o que o modelo permite prever.'],
      ],
    },
    explain: 'Escolha outra combinação que resulte em 200 Hz. Explique em voz alta, faça um desenho com legendas ou mostre as contas. Que medida ajudaria a diferenciar sua combinação de outra?',
    rubric: 'Uma solução mantém 0,5 m, 40 N e o modo 1, mas usa 1 g/m. A velocidade da onda passa a 200 m/s e o comprimento de onda continua em 1 m. Confira as unidades e compare uma variável de cada vez. Há outras soluções.',
    transfer: 'Uma câmera fictícia registra uma imagem a cada 10 ms. Duas cordas ideais começam no deslocamento máximo do modo 1, uma a 100 Hz e a outra a 200 Hz. Só pelas posições dos centros nas imagens, dá para distinguir as frequências?',
    transferAnswer: 'Não. Em 10 ms a primeira completa um ciclo e a segunda completa dois. Cada uma volta à posição inicial. Acrescente uma imagem em 5 ms. A primeira está no extremo oposto e a segunda já voltou ao início.',
  },
}
