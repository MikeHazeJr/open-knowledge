// Original vectors. No image, font or external resource dependencies.
import { html } from './html.mjs'
import { motionModels, motionPlot } from './motion-runtime.mjs'

function ship(part, plot, y, accent) {
  return html`<g data-motion-part="${part}" transform="${plot[part]}">
    <g transform="translate(0 ${y})" stroke="#092934" stroke-width="2" stroke-linejoin="round">
      <path d="M-20-4 -35-13 -31-3 -42 0 -31 3 -35 13 -20 4" fill="${accent}"/>
      <path d="M-17-9 -24-22 -10-21 8-8 M-17 9 -24 22 -10 21 8 8" fill="${accent}"/>
      <path d="M-23-10 Q10-20 32 0 Q10 20-23 10Z" fill="#fff6da"/>
      <path d="M16-10 Q26-6 32 0 Q26 6 16 10Z" fill="${accent}"/>
      <path d="M-23-10 V10 H-29 V-10Z" fill="#78cdbb"/>
      <circle r="8" fill="${accent}"/><circle r="4" fill="#0c3847" stroke="none"/>
    </g>
  </g>`
}

function flight(copy, plot) {
  const stars = [[18, 98], [157, 18], [268, 41], [345, 18], [493, 116],
    [300, 154], [429, 50], [381, 179], [36, 248], [469, 243]]
  return html`<rect width="520" height="328" fill="#0c3541"/>
    <path d="M0 0H520V125Q258 165 0 109Z" fill="#123f4c"/>
    <path d="M0 288Q225 227 520 271V328H0Z" fill="#092a35"/>
    <g fill="#afddd6">${stars.map(([x,y], i) => html`<circle cx="${x}" cy="${y}" r="${i % 3 ? 1.65 : 2.5}"/>`)}</g>
    <g stroke="#91c5c5" stroke-dasharray="3 6">
      ${[68,164,260,356,452].map(x => html`<path d="M${x} 60V279"/>`)}
    </g>
    <path d="M68 85H452 M68 214H452" stroke="#bcdad3" stroke-width="2"/>
    <g fill="#fff9df" font-size="21" font-weight="650">
      <text x="36" y="37">A · ${copy.a}</text>
      <text x="36" y="165">B · ${copy.b}</text>
    </g>
    ${[0,1,2,3,4].map(time => {
      const at = motionPlot('timing', time)
      return html`<g stroke="#0c3541" stroke-width="2">
        <circle transform="${at.steady}" cy="114" r="7" fill="#8de1d4"/>
        <rect transform="${at.eased}" x="-6" y="237" width="12" height="12" rx="1" fill="#ffbc68"/>
      </g>`
    })}
    ${ship('steady', plot, 85, '#8de1d4')}
    ${ship('eased', plot, 214, '#ffad56')}
    <path d="M68 272H452" stroke="#bcdad3" stroke-width="2"/>
    <g fill="#fff9df" font-size="20" text-anchor="middle" font-weight="600">
      ${[2,5,8,11,14].map(n => html`<g transform="translate(${68 + 32 * (n - 2)} 272)">
        <path d="M0-6V7" stroke="#bcdad3" stroke-width="2"/><text y="33">${n} m</text></g>`)}
    </g>`
}

function bird() {
  return html`<g stroke="#173e3d" stroke-width="2.6" stroke-linejoin="round">
    <path d="M-9 60V78H-2 M10 60V78H18" fill="none" stroke-width="4"/>
    <path d="M-25 46 -64 29 -52 50 -22 58Z" fill="#247b75"/>
    <path d="M24 26 55 34 26 40Z" fill="#ee9a37"/>
    <path d="M-45 43 Q-21 45 1 23 C16 3 40 13 38 36 Q35 67 2 67 Q-27 67-45 43Z" fill="#f59c48"/>
    <path d="M-43 44 Q-14 27 10 44 Q-6 67-43 44Z" fill="#288779"/>
    <path d="M-31 45Q-17 51-6 45" fill="none" stroke="#fff4cb"/>
    <circle cx="24" cy="29" r="4.6" fill="#142e2c"/><circle cx="25" cy="28" r="1.8" fill="white" stroke="none"/>
  </g>`
}

function automaton(copy, plot) {
  return html`<rect width="520" height="328" fill="#f0e9d7"/>
    <path d="M0 77H520V100H0Z" fill="#d7c8a6"/>
    <path d="M53 88H467" stroke="#315c54" stroke-width="10" stroke-linecap="round"/>
    <path d="M53 86H467" stroke="#97b7a2" stroke-width="3" stroke-linecap="round"/>
    <g transform="${plot.wheel}" data-motion-part="wheel" stroke="#143c3a">
      <circle cx="260" cy="198" r="87" fill="#1c675f" stroke-width="3"/>
      <circle cx="260" cy="198" r="73" fill="#92cabb" stroke-width="2"/>
      ${[0,60,120,180,240,300].map(degrees => html`<g transform="rotate(${degrees} 260 198)">
        <path d="M251 124H269L275 198H245Z" fill="#1c675f" stroke="none"/>
        <circle cx="260" cy="118" r="3" fill="#f6e4a8" stroke="none"/>
      </g>`)}
      <circle cx="260" cy="198" r="72" stroke-dasharray="4 5" fill="none" stroke="#ffe4a1" stroke-width="2.5"/>
      <path d="M260 198V126" stroke="#efb848" stroke-width="9"/>
      <circle cx="260" cy="198" r="15" fill="#edba5f" stroke-width="3"/>
      <circle cx="260" cy="198" r="6" fill="#143c3a"/>
    </g>
    <path d="M119 246Q92 214 107 177M92 185 108 174 115 193" fill="none"
      stroke="#245952" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    <g transform="${plot.carriage}" data-motion-part="carriage">
      ${bird()}
      <g fill="#fff7de" stroke="#173e3d" stroke-width="3">
        <path fill-rule="evenodd" d="M-18 96H18V269Q18 287 0 287Q-18 287-18 269Z M-11 126V270A11 11 0 0 0 11 270V126A11 11 0 0 0-11 126Z"/>
        <rect x="-39" y="78" width="78" height="21" rx="5" fill="#eaa644"/>
        <path d="M-9 286H9L0 297Z" fill="#882c19" stroke="none"/>
      </g>
      <path d="M-13 124H-65" stroke="#fff7de" stroke-width="5"/>
      <path d="M-13 124H-65" stroke="#173e3d" stroke-width="2.5"/>
      <rect x="-139" y="108" width="82" height="32" rx="5" fill="#173e3d"/>
      <text x="-98" y="131" fill="white" font-size="20" font-weight="650" text-anchor="middle">${copy.slot}</text>
    </g>
    <g transform="${plot.pin}" data-motion-part="pin">
      <path d="M8 0H59" stroke="#fff7de" stroke-width="5"/>
      <path d="M8 0H59" stroke="#722d19" stroke-width="3"/>
      <circle r="11" fill="#ca481c" stroke="#fff6e6" stroke-width="3"/>
      <circle r="5" fill="#732814"/>
      <rect x="56" y="-16" width="66" height="32" rx="5" fill="#772e17"/>
      <text x="89" y="7" fill="white" font-size="20" font-weight="650" text-anchor="middle">${copy.pin}</text>
    </g>
    <path d="M188 298H332 M188 294V302 M260 294V302 M332 294V302" stroke="#173e3d" stroke-width="2"/>
    <g fill="#173e3d" font-size="20" font-weight="650" text-anchor="middle">
      <text x="188" y="321">−4 cm</text><text x="260" y="321">0</text><text x="332" y="321">+4 cm</text>
    </g>`
}

export function motionArt(model, copy, description) {
  const plot = motionPlot(model, motionModels[model].initial)
  return html`<svg class="ok-graphic" viewBox="0 0 520 328" dir="ltr" role="img"
    xmlns="http://www.w3.org/2000/svg" aria-label="${copy.alt}" data-asset="motion-${model}"
    data-origin="original" data-revision="1" data-rights="pending">
    <desc>${description}</desc>
    ${model === 'timing' ? flight(copy, plot) : automaton(copy, plot)}
  </svg>`
}
