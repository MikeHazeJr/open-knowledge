// Scoped control labels. Teaching content and the catalog have separate
// revisions and translation review. No preference is read from a device.
const labels = {
  fallback: ['Requested {requested}. Showing {lang}.', 'Idioma solicitado {requested}. Texto em {lang}.'],
  lessonFallback: [
    'For this {requested} request, the lesson, controls and narration are in {lang}.',
    'Nesta solicitação em {requested}, a atividade, os controles e a narração estão em {lang}.',
  ],
  controls: ['Controls in {lang} for this {requested} view.', 'Controles em {lang} nesta versão em {requested}.'],
  draft: ['Draft for review', 'Rascunho para revisão'],
  machine: ['Unreviewed translation', 'Tradução sem revisão'],
  objective: ['What to explain', 'O que explicar'],
  skill: ['Explore the skill', 'Explorar a habilidade'],
  activity: ['Activity', 'Atividade'],
  tableText: ['Read each row as text', 'Ler cada linha em texto'],
  row: ['Row', 'Linha'],
  definition: ['Meaning', 'Significado'],
  goDeeper: ['Read more about', 'Saiba mais sobre'],
  occurrence: ['occurrence {number} of {total}', 'ocorrência {number} de {total}'],
  project: ['Try a project', 'Experimente um projeto'],
  openProject: ['Open the project', 'Abrir o projeto'],
  hint: ['Hint', 'Dica'],
  notes: ['Notebook', 'Caderno'],
  checks: ['Table', 'Tabela'],
  seedling: ['Height and timing', 'Altura e tempo'],
  within: ['Explore this page', 'Explore esta página'],
  language: ['Language', 'Idioma'],
  currentLanguage: ['Current language', 'Idioma atual'],
  alternate: ['Read in Brazilian Portuguese', 'Ler em inglês'],
  freshLanguage: [
    'In this browser, switching languages opens a fresh copy with the initial model settings.',
    'Neste navegador, mudar de idioma abre uma nova cópia com os valores iniciais dos modelos.',
  ],
  testEdition: ['Test edition', 'Edição de teste'],
  pageTitle: ['Field notes & sound', 'Caderno de campo e som'],
  lab: ['Activity workshop', 'Oficina de atividades'],
  preview: ['Local example · Unreviewed', 'Exemplo local · Sem revisão'],
  lead: [
    'What can two observations tell us? Try the same question in words or a table, then test a model. You can start anywhere.',
    'O que duas observações nos dizem? Explore a questão em texto ou em uma tabela e faça um teste com um modelo. Comece por onde quiser.',
  ],
  catalog: ['Read the full example catalog', 'Ler o catálogo de exemplos completo'],
  depth: ['Open this example in the catalog', 'Abrir este exemplo no catálogo'],
  examples: ['Observation records', 'Registros de observação'],
  partial: [
    'Original catalog drafts follow. Some passages are only available in the source language.',
    'A seguir estão os rascunhos originais do catálogo. Alguns trechos só estão disponíveis no idioma de origem.',
  ],
  labIndex: ['Choose a model', 'Escolha um modelo'],
  noScript: ['All combinations are listed in the data edition.', 'A versão em dados traz todas as combinações.'],
  allData: ['All settings and results', 'Todos os ajustes e resultados'],
  textRoute: ['Use text and data only', 'Usar apenas texto e dados'],
  long: ['Detailed description', 'Descrição detalhada'],
  feedback: ['Feedback', 'Comentário sobre a resposta'],
  data: ['Data table', 'Tabela de dados'],
  captions: ['Captions', 'Legendas'],
  caption: ['Caption', 'Legenda'],
  play: ['Play chapters', 'Reproduzir capítulos'],
  pause: ['Pause', 'Pausar'],
  resume: ['Resume', 'Continuar'],
  replay: ['Play again', 'Reproduzir de novo'],
  chapters: ['Choose a chapter', 'Escolha um capítulo'],
  transcript: ['Transcript with visual descriptions', 'Transcrição com descrições das imagens'],
  narration: ['Read captions aloud with a local voice', 'Ler as legendas com uma voz do dispositivo'],
  voiceMissing: [
    'No matching local voice is available. Use the captions or transcript.',
    'Não há voz local disponível nesse idioma. Use as legendas ou a transcrição.',
  ],
  voiceFailed: [
    'Narration stopped. Captions will continue.',
    'A narração parou. As legendas continuam.',
  ],
  model: ['Try the model', 'Explore o modelo'],
  assumptions: ['Assumptions and limits', 'Hipóteses e limites'],
  inputChoices: [
    'The model calculates results for the choices below. Changing one input keeps the others fixed.',
    'O modelo calcula os resultados para as opções abaixo. Quando você muda um valor, os demais permanecem iguais.',
  ],
  parameters: ['Model settings', 'Ajustes do modelo'],
  reset: ['Reset model', 'Restaurar valores iniciais'],
  restored: ['Initial settings restored.', 'Valores iniciais restaurados.'],
  result: ['Result', 'Resultado'],
  compare: ['Compare and evaluate', 'Compare e avalie'],
  worked: ['Worked example', 'Exemplo resolvido'],
  solution: ['Read the solution step by step', 'Ver a solução passo a passo'],
  recall: ['Recall', 'Relembre'],
  predict: ['Predict', 'Faça uma previsão'],
  explain: ['Explain in your own way', 'Explique do seu jeito'],
  check: ['Compare your explanation', 'Compare sua explicação'],
  instructions: [
    'Open any answer for feedback. Try another at any time.',
    'Abra uma resposta para ver a explicação. Você pode experimentar outra a qualquer momento.',
  ],
  sources: ['Sources and credits', 'Fontes e créditos'],
  evidence: ['Background for the fictional checks', 'Contexto das observações fictícias'],
  reading: ['Read about the string model', 'Saiba mais sobre o modelo da corda'],
  connection: [
    'The English sources below need a connection to read in full. The observation records and all activities work offline.',
    'As fontes em inglês abaixo exigem conexão para a leitura completa. Os registros de observação e todas as atividades funcionam sem internet.',
  ],
  stringReference: [
    'See how the speed depends on tension and mass per length.',
    'Veja como a velocidade depende da tensão e da massa por comprimento.',
  ],
  modesReference: [
    'Compare fixed ends, nodes and wavelengths in the ideal model.',
    'Compare as pontas fixas, os nós e os comprimentos de onda no modelo ideal.',
  ],
  original: [
    'Original AI-assisted diagrams, scripts and examples. Rights pending. References are for reading only.',
    'Diagramas, roteiros e exemplos originais com auxílio de IA. Direitos pendentes. Referências apenas para consulta.',
  ],
  timeline: ['Leaf observations', 'Observações da muda'],
  string: ['Vibrating string', 'Corda vibrante'],
  jump: ['Skip to activities', 'Ir para as atividades'],
  review: ['Review the observations', 'Reveja as observações'],
  transfer: ['Try a new setting', 'Experimente outro contexto'],
  back: ['Back to the activities', 'Voltar às atividades'],
}

function edition(index) {
  return Object.freeze(Object.fromEntries(Object.entries(labels).map(([key, row]) => [key, row[index]])))
}

// Proposed overlap with the shared UI keys. Keep local wording until the
// owner accepts the shared controls. Other keys belong to the examples.
export const activityKeys = Object.freeze({
  'activity.reset': 'reset', 'activity.hint': 'hint', 'activity.feedback': 'feedback',
  'activity.data': 'data', 'activity.caption': 'caption', 'activity.captions': 'captions',
  'activity.transcript': 'transcript', 'activity.description': 'long',
  'activity.pause': 'pause', 'activity.resume': 'resume',
})

export const activityStrings = Object.freeze({ en: edition(0), 'pt-BR': edition(1) })

export function languageFor(requested = 'en') {
  // A Brazilian original remains readable in any edition. Never infer pt-BR
  // from an unrelated regional request such as pt-PT.
  const lang = /^pt-BR(?:-|$)/i.test(requested) ? 'pt-BR' : 'en'
  return { requested, lang, ui: activityStrings[lang] }
}

export function fill(pattern, values) {
  return pattern.replace(/\{(\w+)\}/g, (_, key) => {
    if (!Object.hasOwn(values, key)) throw new Error('Missing localized value')
    return values[key]
  })
}
