// Original interface drawings. No fonts, images or diagram services to load.
const shapes = {
  search: 'M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15zM16 16l5.5 5.5',
  next: 'M4 12h16m-7-7 7 7-7 7',
  back: 'M20 12H4m7 7-7-7 7-7',
  up: 'M12 21V4m-7 7 7-7 7 7',
  chevron: 'm9 5 7 7-7 7',
  down: 'm6 9 6 6 6-6',
  plus: 'M4 12h16M12 4v16',
  minus: 'M4 12h16',
  close: 'm5 5 14 14M19 5 5 19',
  fit: 'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
  reset: 'M3 11a9 9 0 1 1 3 8M3 4v7h7',
  language: 'M12 22a10 10 0 1 1 0-20 10 10 0 0 1 0 20zM2 12h20M12 2c6 6 6 14 0 20-6-6-6-14 0-20z',
  book: 'M12 6c-3-2-6-3-10-2v15c4-1 7 0 10 2 3-2 6-3 10-2V4c-4-1-7 0-10 2v15',
  path: 'M6 21a2.5 2.5 0 1 1 0-5 2.5 2.5 0 1 1 0 5zM8.5 18.5H17a3 3 0 1 0 0-6H7a3 3 0 1 1 0-6h8m3-2.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 1 1 0-5z',
  map: 'M6 16l5-8m2 0 5 8M8 18h8M12 8a3 3 0 1 1 0-6 3 3 0 0 1 0 6zM5 21a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm14 0a3 3 0 1 1 0-6 3 3 0 0 1 0 6z',
  link: 'M9 14l6-4M9 8l4-4a5 5 0 1 1 7 7l-4 4m-1 1-4 4a5 5 0 1 1-7-7l4-4',
  external: 'M13 4h7v7m0-7L10 14m-1-9H4v15h15v-5',
  list: 'M9 5h12M9 12h12M9 19h12M3 5h1m-1 7h1m-1 7h1',
  compass: 'M12 22a10 10 0 1 1 0-20 10 10 0 0 1 0 20zM16.5 7.5l-3 6-6 3 3-6z',
  question: 'M8 8a4 4 0 1 1 6 3.5c-1.5.8-2 1.2-2 3M12 19h.01',
  leaf: 'M4 21q4-8 12-12M7 17C5 16 3 9 9 7s9-2 12-4c-1 10-3 18-14 14zm3-4v-2m3 0h3',
  math: 'M4 3v17h17M8 13l4-5 4 3 5-7M8 18v2m5-2v2m5-2v2',
  science: 'M8 3h8m-6 0v6l-6 10q-1 2 2 2h12q3 0 2-2L14 9V3M8 13q2-1 4 0t4 0M10 17h.01m4 1h.01',
  life: 'M6 2c0 10 12 10 12 20M18 2C18 12 6 12 6 22M7 5h10M8 9h8m-8 6h8m-9 4h10',
  arts: 'M8 15C4 15 5 19 2 21c5 1 8 0 9-4zm2-2L20 2q2-1 1 2L13 16M8 15l3-4',
  music: 'M8 17V5l13-2v12M8 17c0 4-6 5-6 2s6-5 6-2zm13-2c0 4-6 5-6 2s6-5 6-2z',
  orbit: 'M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM3 19C-2 14 16-1 21 5S8 25 3 19Zm0-14C-2 10 16 25 21 19S8-1 3 5Z',
  chip: 'M5 5h14v14H5ZM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3M10 10h4v4h-4Z',
  people: 'M12 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM2 21v-1a6 6 0 0 1 12 0v1M16 4a4 4 0 0 1 0 8m1 2q5 0 5 7',
  health: 'M12 21 3 12a5.7 5.7 0 0 1 9-7 5.7 5.7 0 0 1 9 7ZM12 8v6m-3-3h6',
  sun: 'M12 17a5 5 0 1 1 0-10 5 5 0 0 1 0 10zM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1m0-14-1 1M6 18l-1 1',
};

export function drawIcon(key, cls = '') {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  for (const [attr, value] of Object.entries({
    class: 'icon ' + cls, viewBox: '0 0 24 24', 'aria-hidden': true, focusable: false, fill: 'none',
    stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linejoin': 'round', 'stroke-linecap': 'round',
  })) svg.setAttribute(attr, value);
  const path = document.createElementNS(ns, 'path');
  path.setAttribute('d', shapes[key] || shapes.compass);
  svg.append(path);
  return svg;
}

export function drawDomainGlyph(id) {
  const symbol = {
    'math-reasoning': 'math', 'physical-science': 'science', 'life-science': 'life',
    'arts-media': 'arts', music: 'music', plants: 'leaf', people: 'people',
    'medicine-health': 'health', 'technology-engineering': 'chip', 'theoretical-science': 'orbit',
  }[id] || 'compass';
  return drawIcon(symbol, 'glyph ' + symbol);
}

export function drawAtlasMark() {
  const mark = document.createElement('span');
  mark.className = 'brand-mark';
  mark.setAttribute('aria-hidden', 'true');
  mark.innerHTML = `<svg viewBox="0 0 44 44" fill="none">
    <path fill="#006958" d="M2 9C9 8 15 10 20 15V38C15 34 9 32 2 33ZM42 9C35 8 29 10 24 15V38C29 34 35 32 42 33Z"/>
    <path stroke="#d6f3db" stroke-width="1.8" d="M6 16Q12 16 17 21M38 16Q32 16 27 21M6 23Q12 23 17 28M38 23Q32 23 27 28"/>
    <path fill="#bd5a20" d="M22 0Q23 5 29 6Q23 7 22 13Q21 7 15 6Q21 5 22 0"/>
  </svg>`;
  return mark;
}

// An ornamental atlas plate. The authored, typed knowledge graph is separate.
export function drawAtlasPlate() {
  const plate = document.createElement('div');
  plate.className = 'plate';
  plate.setAttribute('aria-hidden', 'true');
  plate.innerHTML = `<svg viewBox="0 0 505 320" fill="none" stroke-linejoin="round" stroke-linecap="round">
    <defs>
      <pattern id="dots" width="15" height="15" patternUnits="userSpaceOnUse">
        <circle cx="2" cy="2" r="1" fill="#61867b" opacity=".38"/>
      </pattern>
      <pattern id="lines" width="5" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(36)">
        <path d="M1 0v8" stroke="#914d23" opacity=".45"/>
      </pattern>
    </defs>
    <circle cx="284" cy="152" r="126" fill="#daebdb"/>
    <circle cx="246" cy="162" r="144" stroke="#73988b" stroke-dasharray="1 5"/>
    <circle cx="246" cy="162" r="135" stroke="#a4bdb3"/>
    <path d="M20 106h161v180H20zM295 0h186v129H295z" fill="url(#dots)"/>
    <g stroke="#829e91" stroke-width="1">
      <path d="M246 5v310M74 162h391M95 251q63-26 145-28t167 27M108 69q133 54 277 0" stroke-dasharray="4 5"/>
      <ellipse cx="246" cy="162" rx="87" ry="135"/>
      <ellipse cx="246" cy="162" rx="214" ry="74" transform="rotate(-24 246 162)"/>
    </g>
    <circle cx="366" cy="84" r="44" fill="#f4bd64"/>
    <path d="M322 85a44 44 0 0 0 88 0Z" fill="url(#lines)"/>
    <g stroke="#9d581f" stroke-width="1.2"><path d="M313 85h105m-51-52V20m35 29 10-10m-78 10-10-10M324 98h42m-35 12h27"/></g>
    <g fill="#fdf9ea" stroke="#205a51" stroke-width="1.5">
      <path d="M82 225l60-115 55 115z" fill="#e8efdf"/>
      <path d="M142 110l18 115m-78 0 60-38 55 38m-55-115v77" fill="none"/>
      <path d="M91 209h8v8m45-18 10 6" stroke-width="1"/>
      <circle cx="142" cy="110" r="4"/><circle cx="82" cy="225" r="4"/><circle cx="197" cy="225" r="4"/>
    </g>
    <path d="M246 239c16-45 7-94-5-124m10 57q-17-34-55-41m59 65q20-39 58-57"
          stroke="#124c41" stroke-width="5"/>
    <g stroke="#134d43" stroke-width="1.5">
      <path d="M240 150c-68 15-86-30-88-67 38 14 75-4 88 67Z" fill="#348772"/>
      <path d="M245 134c-39-30-18-77 16-105 4 30 32 63-16 105Z" fill="#066357"/>
      <path d="M262 187c13-54 51-75 100-71-18 33-35 89-100 71Z" fill="#137362"/>
      <path d="M247 209c-37 10-58-10-67-36 41 2 55 11 67 36Z" fill="#70a76c"/>
    </g>
    <g stroke="#bbe0ab" stroke-width="1.5">
      <path d="M238 148q-35-31-79-56m60 40-7-23m8 24-25 1m4-18-7-12m4 11h-18"/>
      <path d="M246 131q-4-46 14-95m-14 74 15-21m-14 8-11-17m15-6 12-15m-13 13-5-9"/>
      <path d="M265 185q42-46 89-65m-68 43 12-21m-9 19 31-2m-11-12 7-16m0 11h19"/>
      <path d="M244 207q-26-20-60-31m46 21-12-14m6 11-16-1"/>
    </g>
    <path d="M238 207q16 13 17 13m-10 21 4-27" stroke="#124c41" stroke-width="4"/>
    <g stroke="#70503b" stroke-width="1.6">
      <path d="M244 239q2 15-13 27t-16 27m29-54q14 8 15 25t12 25m-29-41q-14-2-26 6t-24 6m50 0 2 11-7 21m20-41 17 4 10 7 15 1m-24-6 5 17m-48-8-13 4-7 10"/>
      <path d="M194 239h116m-129 0h5m133 0h4" stroke-width="2"/>
    </g>
    <g transform="translate(369 211)">
      <circle r="52" fill="#f6f5e9" stroke="#205a51" stroke-width="1.5"/>
      <g stroke="#849d95" stroke-width="1"><path d="M-40 0h80M0 40v-80M-20 3v-6m40 6v-6M-3 20h6m-6-40h6"/></g>
      <path d="M-36 28Q6 27 33-30" stroke="#b55024" stroke-width="2.8"/>
      <circle cx="14" cy="0" r="4" fill="#b55024"/>
    </g>
    <g fill="#b04f22"><circle cx="68" cy="172" r="5"/><circle cx="444" cy="100" r="4"/>
      <path d="M136 35q0 12 13 13-13 1-13 13-1-12-13-13 12-1 13-13M447 246q1 8 9 9-8 1-9 9-1-8-9-9 8-1 9-9"/>
    </g>
    <g stroke="#1a594e" stroke-width="1.5"><path d="M70 258v16m-8-8h16m357-123v10m-5-5h10M186 42v9m-4-4h8"/></g>
  </svg>`;
  return plate;
}

// Original ornaments for the three pilot stories. A new pathway needs no
// commissioned picture or extra requests. Its own subject glyph works too.
const pathwayDrawings = {
  'pathway:looking-for-leaves': `
    <circle cx="142" cy="68" r="48" fill="#f9c456"/>
    <g stroke="#7eaa8c">
      <circle cx="107" cy="72" r="63" stroke-dasharray="1 5"/>
      <path d="M27 26v84m-4-70h9m-9 14h6m-6 14h9m-9 14h6m-6 14h9M48 110h161"/>
      <path d="M68 26h122M50 68h160" stroke-dasharray="2 5"/>
    </g>
    <g stroke="#155e49" stroke-width="2">
      <path fill="#f6f8d5" d="M52 100q-1-17 18-18 4 15-18 18Z"/>
      <path d="M52 100q0 9-6 10m12-20 7-5"/>
      <path d="M118 110q12-22-4-55m7 36 13-13" stroke-width="4"/>
      <path fill="#0e6854" d="M118 77C70 78 78 42 61 29c41 1 57 15 57 48Z"/>
      <path fill="#388862" d="M120 79q-17-41 23-71c1 18 16 47-23 71Z"/>
      <path fill="#79af65" d="M126 91q14-40 60-30c-9 22-33 37-60 30Z"/>
    </g>
    <g stroke="#eaf2b8" stroke-width="1.4">
      <path d="M68 32q26 13 47 42m-15-18-3-11m8 17-13 1M121 73q0-28 20-58m-13 26 12-6m-17 19-4-9M130 89l49-25m-24 13 11 1m-20 4 2-8"/>
    </g>
    <path stroke="#785030" stroke-width="1.7" d="M73 110h102m-57 0q4 8-5 18l-1 7m7-21 10 6 4 11m-15-15-10 4-12 1m31-2 13 1m-25 6-10 4"/>
    <path stroke="#185f4d" d="M203 34v16m-8-8h16M52 61v8m-4-4h8"/>`,
  'pathway:hearing-a-string': `
    <circle fill="#f7bb62" cx="123" cy="69" r="55"/>
    <g stroke="#bc683f">
      <path d="M7 70h212m-209-16h196M14 86h193" stroke-width=".65" opacity=".6"/>
      <path d="M4 70Q17 9 30 70T56 70T82 70T108 70T134 70T160 70T186 70T212 70" stroke-width="2"/>
      <circle cx="109" cy="70" r="65" stroke-dasharray="1 5"/>
    </g>
    <g transform="translate(45 98) rotate(-29)" stroke="#673722" stroke-width="1.7">
      <path fill="#b85428" d="M4 4C2-28 31-32 48-20S83-24 86-1L87 6C83 29 66 24 54 23S36 39 16 30Q4 23 4 4Z"/>
      <path fill="#ffdda0" d="M0 0C-1-29 27-37 47-24S81-28 84-4Q87 26 61 20T34 29Q2 32 0 0Z"/>
      <circle cx="51" cy="0" r="13"/>
      <circle cx="51" cy="0" r="10" fill="#243f3e"/>
      <path fill="#8f3922" d="M22-12h6v24h-6Z"/>
      <path fill="#22564c" d="M68-6h79V6H68z"/>
      <path fill="#b9542e" d="M147-6l5-2h18V8h-18l-5-2Z"/>
      <path d="M153-9v-3m6 3v-3m6 3v-3m-12 21v3m6-3v3m6-3v3" stroke-width="3"/>
      <path d="M78-5V5m10-10V5m13-10V5m13-10V5m15-10V5m-105-8h141M24 0h141M24 3h141" stroke="#fcf5d0" stroke-width=".85"/>
    </g>
    <g stroke="#764722" stroke-width="1.4">
      <path d="M40 15v16m-8-8h16M177 98v12m-6-6h12"/>
      <circle cx="32" cy="102" r="3" fill="#af582c"/>
      <circle cx="199" cy="37" r="4" fill="#af582c"/>
    </g>`,
  'pathway:drawing-a-flight': `
    <circle cx="107" cy="71" r="53" fill="#77b5ce"/>
    <path fill="#4889af" d="M59 93q38-7 56-44t44 34q-5 39-52 41-35-1-48-31Z"/>
    <g stroke="#eaf4f5" stroke-width="1" opacity=".8">
      <path d="M56 76q70 3 97-28M66 102q65 0 93-39M85 117q39-4 64-16"/>
      <ellipse cx="107" cy="71" rx="29" ry="53" transform="rotate(-20 107 71)"/>
    </g>
    <g stroke="#294e74">
      <path d="M37 93C-35 173 198 99 210 35Q214 16 183 24" stroke-width="1.5"/>
      <path d="M14 44q113-87 198 65" stroke-dasharray="3 5"/>
      <circle cx="37" cy="93" r="4" fill="#fff9e7"/>
      <circle cx="64" cy="115" r="4" fill="#fff9e7"/>
      <circle cx="131" cy="97" r="4" fill="#fff9e7"/>
    </g>
    <g transform="translate(172 48) rotate(-38)" stroke="#153e60" stroke-width="1.8">
      <path fill="#eca244" d="M-20-5q-18-5-32 5 15 10 32 5Z"/>
      <path fill="#1b5c7c" d="M9-7-25-24h-7l13 20v8l-13 20h7L9 7"/>
      <path fill="#fffae3" d="M-21-8Q12-15 37 0 12 15-21 8Z"/>
      <path fill="#da6342" d="M15-8Q23-8 37 0 23 8 15 8Z"/>
      <circle cx="0" cy="0" r="5" fill="#4388a9"/>
    </g>
    <path stroke="#215b83" d="M37 35v15m-7-8h14m123 62v12m-6-6h12M76 7v8m-4-4h8"/>
    <circle fill="#e9824a" cx="53" cy="19" r="5"/>`,
};

export function drawPathway(row) {
  const scene = document.createElement('span');
  scene.className = 'path-art';
  scene.setAttribute('aria-hidden', 'true');
  const markup = pathwayDrawings[row.id];
  if (markup) {
    scene.innerHTML = `<svg viewBox="0 0 220 140" fill="none" stroke-linejoin="round"
      stroke-linecap="round" focusable="false">${markup}</svg>`;
  } else scene.append(drawDomainGlyph(row.domains[0]));
  return scene;
}
