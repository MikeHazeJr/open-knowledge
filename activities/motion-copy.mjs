// Paired AI-assisted drafts, revision 1 in each language. No fallback or
// third-party text. The cues and tables share the very same formatted values.
import { numberText } from './simulations.mjs'
import { motionFrame, motionModels } from './motion-runtime.mjs'

export const motionCopy = {
  en: {
    title: 'Motion workshop',
    drafts: 'Original models and drawings made with AI assistance. Both editions await subject, language, accessibility and rights review.',
    concepts: 'Ideas from the pilot',
    other: 'Try the other model',
    from: 'Return to',
    readings: 'Model references',
    online: 'Only these optional references need a connection. The activities work offline.',
    play: 'Play', stills: 'Step through the stills with the slider or the two buttons.',
    nearest: 'The readings follow the nearest mark. Pause to hold that still.',
    static: 'Use the table and the descriptive transcript below to explore every setting without playback.',
    timing: {
      name: 'Animation timing',
      title: 'Can two flights share a start and finish but feel different?',
      lead: 'Both ships fly from 2 m to 14 m in four seconds. Move the clock to compare their positions.',
      field: 'Scene time', less: 'Back one second', more: 'Forward one second',
      legend: 'A moves steadily. B speeds up, then slows down. Circles and squares mark positions one second apart.',
      alt: 'Two spacecraft on parallel tracks with a shared metre scale',
      a: 'Steady', b: 'Eased', columns: ['Time', 'A · Steady', 'B · Eased'],
      table: 'Five stills, one second apart',
      ask: 'At 3 s, which ship is ahead?',
      hints: ['Check the gap at 1 s. Has B been catching up by 2 s?', 'Compare the distances left to travel at 3 s. Both must reach 14 m at 4 s.'],
      answer: 'B is ahead by 1.125 m. From 2 to 3 s it moves 4.125 m while A moves 3 m. B then covers just 1.875 m in the final second, so they finish together.',
      try: 'Sketch the five positions for each ship. Which spacing would you use to show a gentle departure? Explain why.',
      assumptions: 'The camera is fixed. Read the centre of each window from left to right in metres. The two tracks separate the drawings. The ships have no modelled size. These are editing choices for a fictional scene, with no forces or real flight data.',
      formula: 'Divide elapsed seconds by 4 to get the fraction u, from 0 to 1. Position in metres is 2 + 12 × u for A and 2 + 12 × u² × (3 − 2u) for B. At 1 s, u = 0.25. A has covered 3 m and B has covered 1.875 m. Add the initial 2 m to each.',
      source: 'The smoothstep polynomial sets the timing of B. The two endpoints and the steady comparison come from the fictional pilot.',
      reason: ['Choose the two states that stay fixed.', 'Rebuild the steady track one step at a time.'],
    },
    automaton: {
      name: 'Mechanical bird',
      title: 'How can a turning wheel move a bird in a straight line?',
      lead: 'Turn the wheel clockwise. A pin slides in the vertical slot. Only its sideways motion carries the bird along the rail.',
      field: 'Wheel angle', less: 'Turn back 30 degrees', more: 'Turn forward 30 degrees',
      legend: 'The round pin stays in the slot. The pointer below the wheel shows the bird’s position relative to the centre.',
      alt: 'A toy bird on a horizontal carriage linked to a wheel by a slotted arm',
      pin: 'Pin', slot: 'Slot', columns: ['Angle', 'Time', 'Bird position'],
      table: 'One turn in steps of 30°',
      ask: 'Do equal turns move the bird equally far?',
      hints: ['Compare a step near the centre with a step near the right end.', 'Subtract the positions at 0° and 30°. Repeat for 60° and 90°.'],
      answer: 'From 0° to 30° the bird moves 2 cm. From 60° to 90° it moves only about 0.536 cm. Near the end, most of the pin’s movement is vertical inside the slot.',
      try: 'Find two angles with the same bird position but different pin heights. Which way will the bird go next at each angle?',
      assumptions: 'The pin is 4 cm from the axle. One clockwise turn takes 6 s at constant angular speed. Zero is at the top. Positive positions are to the right of the centre. The rigid carriage can only slide sideways. This ideal drawing ignores friction, play, forces and the size of the bird.',
      formula: 'For angle θ in degrees, the horizontal position in centimetres is 4 × sin(θ). At 30° and 150° it is 2 cm. The pin is above the axle in the first case and below it in the second. Each 30° step takes 0.5 s. Values are rounded to three decimal places at most.',
      source: 'Circular motion projected onto a line. We measure clockwise from the top, so the horizontal coordinate uses sine. The toy and its dimensions are fictional.',
      reason: ['Find the time between two visits to the same end.', 'Compare the trip out and back with the change in position.'],
    },
  },
  'pt-BR': {
    title: 'Oficina de movimento',
    drafts: 'Modelos e desenhos originais com auxílio de IA. As duas versões aguardam revisão de conteúdo, idioma, acessibilidade e direitos de uso.',
    concepts: 'Ideias do projeto piloto',
    other: 'Explore o outro modelo',
    from: 'Voltar para',
    readings: 'Referências dos modelos',
    online: 'Só estas referências opcionais exigem conexão. As atividades funcionam sem internet.',
    play: 'Reproduzir', stills: 'Use o controle deslizante ou os dois botões para avançar ou voltar quadro a quadro.',
    nearest: 'Os valores correspondem à marca mais próxima. Pause para ver o quadro dessa marca.',
    static: 'Consulte a tabela e a transcrição com descrições das imagens para explorar todos os ajustes sem reproduzir a cena.',
    timing: {
      name: 'Ritmo da animação',
      title: 'Duas naves podem sair e chegar juntas com ritmos diferentes?',
      lead: 'As duas naves vão da posição 2 m até a posição 14 m em quatro segundos. Mude o tempo da cena e compare as posições.',
      field: 'Tempo da cena', less: 'Voltar um segundo', more: 'Avançar um segundo',
      legend: 'A nave A mantém a velocidade. A nave B acelera e depois desacelera. Círculos e quadrados indicam as posições a cada segundo.',
      alt: 'Duas naves em trajetórias paralelas com a mesma escala em metros',
      a: 'Ritmo constante', b: 'Ritmo variável', columns: ['Tempo', 'A · Constante', 'B · Variável'],
      table: 'Cinco quadros com um segundo de intervalo',
      ask: 'Aos 3 s, qual nave está na frente?',
      hints: ['Veja a distância entre as naves após o primeiro segundo. O que acontece até os 2 s?', 'Aos 3 s, quanto falta para cada nave chegar? As duas têm que alcançar a posição 14 m aos 4 s.'],
      answer: 'B está 1,125 m à frente. Dos 2 aos 3 s, percorre 4,125 m, enquanto A percorre 3 m. No último segundo, B anda só 1,875 m. Assim, as duas chegam juntas.',
      try: 'Desenhe as cinco posições de cada nave. Que espaçamento você escolheria para mostrar uma partida suave? Explique por quê.',
      assumptions: 'A câmera está fixa. Leia a posição do centro de cada janela da esquerda para a direita, em metros. As trajetórias aparecem separadas para facilitar a comparação. O tamanho das naves não entra no cálculo. A cena é fictícia e o ritmo é uma escolha de edição. O modelo não considera forças nem usa dados de voos reais.',
      formula: 'Divida o tempo decorrido em segundos por 4 para obter a fração u, de 0 a 1. A posição em metros é 2 + 12 × u para A e 2 + 12 × u² × (3 − 2u) para B. Após 1 s, u = 0,25. A percorreu 3 m e B percorreu 1,875 m. Some os 2 m iniciais a cada valor.',
      source: 'O polinômio conhecido como smoothstep define o ritmo de B. As posições inicial e final e o exemplo de ritmo constante vêm da cena fictícia do projeto piloto.',
      reason: ['Escolha os dois estados que permanecem fixos.', 'Reconstrua a trajetória de ritmo constante passo a passo.'],
    },
    automaton: {
      name: 'Pássaro mecânico',
      title: 'Como uma roda faz o pássaro se mover em linha reta?',
      lead: 'Gire a roda no sentido horário. Um pino desliza na fenda vertical. Só o movimento lateral do pino desloca o pássaro pelo trilho.',
      field: 'Ângulo da roda', less: 'Girar 30 graus para trás', more: 'Girar 30 graus para a frente',
      legend: 'O pino redondo fica dentro da fenda. O ponteiro abaixo da roda indica a posição do pássaro em relação ao centro.',
      alt: 'Pássaro de brinquedo sobre um carrinho ligado à roda por uma haste com fenda vertical',
      pin: 'Pino', slot: 'Fenda', columns: ['Ângulo', 'Tempo', 'Posição do pássaro'],
      table: 'Uma volta de 30° em 30°',
      ask: 'Ao girar a roda em ângulos iguais, o pássaro percorre distâncias iguais?',
      hints: ['Compare um passo perto do centro com outro perto da extremidade direita.', 'Calcule a diferença entre as posições em 0° e 30°. Repita o cálculo para 60° e 90°.'],
      answer: 'De 0° a 30°, o pássaro avança 2 cm. De 60° a 90°, avança só cerca de 0,536 cm. Perto da extremidade, o pino se move principalmente na vertical, dentro da fenda.',
      try: 'Encontre dois ângulos em que o pássaro ocupa a mesma posição e o pino está em alturas diferentes. Para que lado o pássaro vai em seguida em cada caso?',
      assumptions: 'O pino fica a 4 cm do eixo. A roda dá uma volta no sentido horário em 6 s com velocidade angular constante. A marca de 0° fica no alto. As posições à direita do centro são positivas. O carrinho é rígido e só se move na horizontal. O modelo ideal desconsidera atrito, folgas, forças e o tamanho do pássaro.',
      formula: 'Com o ângulo θ em graus, a posição horizontal em centímetros é 4 × sen(θ). Em 30° e em 150°, a posição é 2 cm. No primeiro caso, o pino fica acima do eixo. No segundo, fica abaixo. Cada passo de 30° leva 0,5 s. Os valores são arredondados para até três casas decimais.',
      source: 'Projeção do movimento circular sobre uma reta. Como medimos o ângulo a partir do alto, no sentido horário, usamos o seno para a posição horizontal. O brinquedo e suas dimensões são fictícios.',
      reason: ['Descubra quanto tempo passa entre duas chegadas à mesma extremidade.', 'Compare a distância de ida e volta com a mudança de posição.'],
    },
  },
}

function flight(frame, lang) {
  const br = lang === 'pt-BR'
  const { time, steady, eased } = frame
  const row = [time + ' s', numberText(steady, lang) + ' m', numberText(eased, lang) + ' m']
  const caption = br ? [
    'As duas partem da mesma posição. B começa devagar.',
    'Com a partida suave, B fica 1,125 m atrás de A.',
    'As duas se alinham no meio do caminho. B passa à frente em seguida.',
    'B está 1,125 m à frente de A e desacelera na chegada.',
    'As duas chegam juntas. B termina em repouso.',
  ] : [
    'Both start level. B has a gentle start.',
    'B trails A by 1.125 m after its gentle start.',
    'Both are level halfway along. B is about to pull ahead.',
    'B leads A by 1.125 m and slows on approach.',
    'They finish together. B comes to rest.',
  ]
  return {
    row, caption: caption[time], summary: `${row[0]} · A ${row[1]} · B ${row[2]}`,
    visual: br
      ? `Na faixa de cima, o centro da janela de A está em ${row[1]}. Na de baixo, o de B está em ${row[2]}. As marcas de A têm espaçamento igual. As de B ficam mais próximas nas pontas.`
      : `The window centre on the upper track is at ${row[1]} for A. On the lower track B is at ${row[2]}. A’s marks are evenly spaced. B’s marks cluster near both ends.`,
  }
}

function bird(frame, lang) {
  const { angle, offset, height } = frame
  const br = lang === 'pt-BR'
  const row = [angle + '°', numberText(angle / 60, lang) + ' s', numberText(offset, lang) + ' cm']
  const position = br ? (height > 0 ? 'acima do eixo' : height < 0 ? 'abaixo do eixo' : 'na altura do eixo')
    : (height > 0 ? 'above the axle' : height < 0 ? 'below the axle' : 'level with the axle')
  const side = br ? (offset > 0 ? 'à direita' : offset < 0 ? 'à esquerda' : 'no centro')
    : (offset > 0 ? 'on the right' : offset < 0 ? 'on the left' : 'in the centre')
  let caption = br ? 'O pássaro vai sair do centro para a direita.' : 'The bird is about to move right from the centre.'
  if (angle > 0) {
    const before = angle - motionModels.automaton.step
    const change = offset - motionFrame('automaton', before).offset
    const distance = numberText(Math.abs(change), lang) + ' cm'
    caption = br
      ? `De ${before}° a ${angle}°, o pássaro percorre ${distance} para a ${change > 0 ? 'direita' : 'esquerda'}.`
      : `From ${before}° to ${angle}° the bird moves ${distance} to the ${change > 0 ? 'right' : 'left'}.`
    if (height === 0) caption += br ? ' Aqui ele inverte o sentido.' : ' Here it reverses direction.'
    if (angle === 360) caption += br ? ' Voltou ao centro.' : ' It is back at the centre.'
  }
  return {
    row, caption,
    summary: `${row[0]} · ${row[1]} · ${br ? 'Posição' : 'Position'} ${row[2]}`,
    visual: br
      ? `O pino está ${position}. O pássaro está ${side}, na posição ${row[2]}. O ponteiro se alinha com o pino na vertical.`
      : `The pin is ${position}. The bird is ${side}, at ${row[2]}. The pointer lines up vertically with the pin.`,
  }
}

export function motionCues(model, lang) {
  if (!Object.hasOwn(motionCopy, lang) || !Object.hasOwn(motionModels, model)) {
    throw new RangeError('Unsupported motion edition')
  }
  const { step, end } = motionModels[model]
  return Array.from({ length: 1 + end / step }, (_, index) => {
    const frame = motionFrame(model, index * step)
    return model === 'timing' ? flight(frame, lang) : bird(frame, lang)
  })
}
