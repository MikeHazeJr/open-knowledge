"""Generate a standalone bilingual accessibility fixture, excluded from lesson catalogs."""

import argparse
from html import escape
from pathlib import Path

from locales import LAUNCH, controls

HERE = Path(__file__).parent
VALUES = range(2, 7)
# Original test wording for the two launch languages. No review or distribution decision.
WORDS = {
    "en": {
        "name": "English", "title": "A grid of squares", "heading": "Rows and columns",
        "body": "The number of squares in a rectangle is the number of rows times the number of columns.",
        "example": "Start with two rows of three squares each. That gives six squares.",
        "instructions": "Choose the number of columns and rows. Find the same pair in the table.",
        "columns": "Columns", "rows": "Rows", "caption": "Squares in the rectangle",
        "description": "Each small square counts once. Read across for columns and down for rows.",
        "result": "{cols} columns and {rows} rows make {count} squares.",
        "table": "Number of squares for every pair of settings",
        "axes": "Rows ↓ · Columns →", "draft": "Test example · unreviewed",
    },
    "pt-BR": {
        "name": "Português do Brasil", "title": "Uma grade de quadrados", "heading": "Linhas e colunas",
        "body": "Para contar os quadrados de um retângulo, multiplique o número de linhas pelo número de colunas.",
        "example": "Comece com duas linhas de três quadrados cada. Ao todo, são seis quadrados.",
        "instructions": "Escolha quantas colunas e linhas desenhar. Encontre a mesma combinação na tabela.",
        "columns": "Colunas", "rows": "Linhas", "caption": "Quadrados no retângulo",
        "description": "Cada quadrado conta uma vez. As colunas vão da esquerda para a direita e as linhas, de cima para baixo.",
        "result": "{cols} colunas e {rows} linhas formam {count} quadrados.",
        "table": "Quantidade de quadrados para cada combinação",
        "axes": "Linhas ↓ · Colunas →", "draft": "Exemplo para teste · sem revisão",
    },
}


def panel(lang):
    ui, words = controls(lang).labels, WORDS[lang]
    options = "".join(f"<option>{n}</option>" for n in VALUES)
    header = "".join(f'<th scope="col">{n}</th>' for n in VALUES)
    body = []
    for rows in VALUES:
        cells = "".join(f'<td data-pair="{rows}-{cols}">{rows * cols}</td>' for cols in VALUES)
        body.append(f'<tr><th scope="row">{rows}</th>{cells}</tr>')
    return f"""
<section lang="{lang}" dir="ltr" data-panel="{lang}">
  <p class="language"><span data-slot="navigation/language/name">{escape(ui["reader.currentLanguage"])}</span>
    · <strong>{words["name"]}</strong></p>
  <small>{words["draft"]}</small>
  <h1 data-slot="title">{words["title"]}</h1>
  <h2 data-slot="heading">{words["heading"]}</h2>
  <p data-slot="body">{words["body"]}</p>
  <p data-slot="example/start/text">{words["example"]}</p>
  <div class="layout"><div>
    <p data-slot="simulation/grid/instructions" class="interactive" hidden>{words["instructions"]}</p>
    <div data-slot="simulation/grid/controls" class="interactive controls" hidden>
      <div><label for="cols-{lang}">{words["columns"]}</label>
        <select id="cols-{lang}" class="cols">{options}</select></div>
      <div><label for="rows-{lang}">{words["rows"]}</label>
        <select id="rows-{lang}" class="rows">{options}</select></div>
      <button type="button">{escape(ui["activity.reset"])}</button>
    </div>
    <figure>
      <figcaption data-slot="figure/grid/caption">{words["caption"]}</figcaption>
      <output role="status" aria-live="polite" aria-atomic="true" data-slot="simulation/grid/result"
              data-pattern="{escape(words["result"])}">{words["result"].format(cols=3, rows=2, count=6)}</output>
      <div class="tiles" aria-hidden="true">{"<span></span>" * 6}</div>
      <p data-slot="figure/grid/description">{words["description"]}</p>
    </figure>
  </div>
  <div>
    <p data-slot="simulation/grid/description">{words["axes"]}</p>
    <table data-slot="simulation/grid/data">
      <caption>{words["table"]}</caption>
      <thead><tr><th scope="col">{words["rows"]}</th>{header}</tr></thead>
      <tbody>{"".join(body)}</tbody>
    </table>
  </div></div>
</section>"""


def document():
    switches = "".join(f'<button type="button" lang="{lang}" data-lang="{lang}">{WORDS[lang]["name"]}</button>'
                       for lang in LAUNCH)
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{WORDS["en"]["title"]}</title>
<style>{(HERE / "simulation.css").read_text(encoding="utf-8")}</style>
<main id="grid" tabindex="-1">
  <nav hidden>{switches}</nav>
  {"".join(panel(tag) for tag in LAUNCH)}
</main>
<script>{(HERE / "simulation.js").read_text(encoding="utf-8")}</script>
</html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        data = document()
        with args.destination.open("x", encoding="utf-8") as output:
            output.write(data)
    except OSError as error:
        parser.exit(1, f"error: {error}\n")
