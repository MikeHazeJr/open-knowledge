// Static inspection markup from the workshop's own lesson, tables and model.
// Only these two editions and this one lesson belong to the pilot detour.
import { html } from '../activities/html.mjs';
import { labCard, lesson, resultTable, settingText } from '../activities/labs.mjs';
import { controls, simulationView } from '../activities/simulations.mjs';
import { languageFor } from '../activities/strings.mjs';

function edition(locale) {
  const card = labCard({model: 'string', locale});
  const copy = lesson('string', locale);
  const {ui} = languageFor(locale);
  const [length, force, density] = controls.string;
  function label(field, value) {
    return copy.controls[field.key] + ' ' + settingText(value, field.unit, copy, locale);
  }
  // Native disclosures make every combination available without scripts.
  // One table shows the four modes for a single length, tension and density.
  const tables = html`<section class="ok-activity all-settings">
    <h2>${ui.allData}</h2><p>${copy.instructions}</p><p>${copy.manual}</p>
    <p class="ok-small-key">${copy.columnKey}</p>
    ${length.values.map(m => html`<details>
      <summary>${label(length, m)}</summary>
      ${force.values.map(n => html`<details>
        <summary>${label(force, n)}</summary>
        ${density.values.map(g => {
          const heading = [label(length, m), label(force, n), label(density, g)].join(' · ');
          const values = simulationView('string', {length: m, tension: n, density: g}, locale);
          return resultTable(heading, copy, values.rows);
        })}
      </details>`)}
    </details>`)}
  </section>`;
  return {card: String(card), tables: String(tables)};
}

process.stdout.write(JSON.stringify({en: edition('en'), 'pt-BR': edition('pt-BR')}));
