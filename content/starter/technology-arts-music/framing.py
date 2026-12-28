"""Build a private, offline comparison from the original pilot table and v1 proofs."""

from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from html import escape
from pathlib import Path

from knowledge.bundle import load
from knowledge.formats import ROOT, Invalid, encode
from knowledge.proof import editions, filename
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parent
SOURCE = "learning-object:stage-data"
# Pilot revision 5, record revision 2. Check the meaning and assumptions as well as the cells.
RECORD_DIGEST = "327f3a70b5cf533721b325dd736395de8327e967cadfbf8513a2d9e3bae5bb97"
CUT = 30  # mg
MAXIMUM = 60  # mg, fixed in both views
LINKS = ("concept:tam-baseline/idea", "source:tam-bars", "source:tam-ibge")


def source_table(pilot):
    row = next((r for r in pilot["records"] if r["id"] == SOURCE), None)
    if sha256(encode(row)).hexdigest() != RECORD_DIGEST:
        raise Invalid("Review the changed pilot table and both chart explanations together.")
    return row


def render(row, lang, locales):
    data = row["representation"]
    (first, high, late_start, late_end), (second, low, early_start, early_end) = (
        tuple(map(int, line)) for line in data["rows"]
    )
    other = "pt-BR" if lang == "en" else "en"

    def say(en, pt):
        return en if lang == "en" else pt

    def proof(catalog, anchor, text):
        return f'<a href="{catalog}/{filename(lang, "en")}#{anchor}">{escape(text)}</a>'

    def panel(letter, start):
        heading = say("From zero", "A partir do zero") if not start else say(
            f"Cut at {start} mg", f"Corte em {start} mg")
        message = say("Each bar shows total dry mass.",
                      "Cada barra mostra a massa seca total.") if not start else say(
            f"Watch out. Each bar shows only the excess above {start} mg.",
            f"Atenção! Cada barra mostra apenas o que passa de {start} mg.")
        bars = []
        for code, mass in ((first, high), (second, low)):
            label = say(f"Plant {code}", f"Planta {code}")
            bars.append(f"""
            <div class="reading"><span>{label}</span><strong>{mass} mg</strong></div>
            <div class="track" aria-hidden="true">
              <span class="bar" style="grid-column:{start + 1} / span {mass - start}"></span>
            </div>""")
        ratio = Fraction(high - start, low - start)
        units = say("Bar lengths in mg", "Comprimentos das barras em mg")
        return f"""
        <figure class="{'cut' if start else 'full'}">
          <figcaption><h3>{letter} · {heading}</h3>{message}</figcaption>
          {''.join(bars)}
          <div class="axis" aria-hidden="true"><span>0</span><span>{CUT}</span><span>{MAXIMUM} mg</span></div>
          <p>{units}<br><b>{high - start} ÷ {low - start} = {ratio}</b></p>
        </figure>"""

    title = say("Three times the dry mass?", "O triplo da massa seca?")
    warning = say("Fictional example · AI-assisted draft · Unreviewed",
                  "Exemplo fictício · Rascunho com auxílio de IA · Sem revisão")
    task = say("Which pair of bars would you use to compare the two seedlings? "
               "Read the totals beside the plant codes. Both scales run from zero to the same maximum.",
               "Que par de barras você usaria para comparar as duas plântulas? "
               "Leia os totais ao lado dos códigos. As duas escalas vão de zero ao mesmo valor máximo.")
    partial = Fraction(high - CUT, low - CUT)
    answer = say(
        f"Choose A. Plant {first} has one third more dry mass than plant {second}. "
        f"In B the hatched strip marks the first {CUT} mg left out of each bar. "
        f"Only the parts left over have a ratio of {partial} to 1. "
        f"The difference stays at {high - low} mg. To compare totals by length, start both bars at zero.",
        f"Escolha A. A planta {first} tem um terço a mais de massa seca que a planta {second}. "
        f"Em B, a faixa hachurada indica os primeiros {CUT} mg que ficaram de fora de cada barra. "
        f"Só os trechos restantes estão na proporção de {partial} para 1. "
        f"A diferença continua sendo de {high - low} mg. Para comparar os totais pelo comprimento, "
        "comece as duas barras no zero.")
    timing = say(
        f"On plant {second} the leaf appeared after the check on day {early_start} and by the check on day {early_end}. "
        f"On plant {first} it appeared after the check on day {late_start} and by the check on day {late_end}. "
        "The lighter seedling reached this stage first. The table alone cannot explain why.",
        f"Na planta {second}, a folha apareceu depois da observação do dia {early_start} e já estava visível no dia {early_end}. "
        f"Na planta {first}, apareceu depois da observação do dia {late_start} e já estava visível no dia {late_end}. "
        "A plântula com menor massa chegou primeiro a esse estádio. A tabela por si só não explica o motivo.")
    # Rotate the same data so the longest labels have room at narrow widths.
    labels = [escape(col[lang]) for col in data["columns"]]
    codes, *observations = zip(*data["rows"], strict=True)
    headings = "".join(f'<th scope="col">{escape(cell)}</th>' for cell in (labels[0], *codes))
    lines = "".join(
        f'<tr><th scope="row">{label}</th>' +
        "".join(f'<td>{escape(value)}</td>' for value in values) + "</tr>"
        for label, values in zip(labels[1:], observations, strict=True)
    )
    return f"""<!doctype html>
<html lang="{lang}" dir="ltr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self' 'unsafe-inline'; base-uri 'none'">
<title>{title} · Open Knowledge</title>
<link rel="stylesheet" href="framing.css">
<body>
<header><span>{warning}</span>
  <a href="{filename(other, "en")}" lang="{other}" hreflang="{other}">{escape(locales[other]["name"])}</a>
</header>
<main>
  <h1 id="comparison" tabindex="-1">{title}</h1>
  <p>{task}</p>
  <a href="#table">{say("Go to the data and leaf observations", "Ir aos dados e às observações da folha")}</a>
  <h2>{escape(data["columns"][1][lang])}</h2>
  <div class="pair" style="--maximum:{MAXIMUM};--cut:{CUT}">{panel("A", 0)}{panel("B", CUT)}</div>
  <p class="answer">{answer}</p>
  <h2 id="table" tabindex="-1">{escape(row["label"][lang])}</h2>
  <p>{escape(row["summary"][lang])}</p>
  <table>
    <caption>{escape(data["caption"][lang])}</caption>
    <thead><tr>{headings}</tr></thead><tbody>{lines}</tbody>
  </table>
  <h3>{say("Which leaf appeared first?", "Qual folha apareceu primeiro?")}</h3>
  <p>{timing}</p>
</main>
<footer>
  {proof("pilot", SOURCE + "/compare", say("Try the original comparison", "Faça a comparação original"))}
  {proof("starter", LINKS[0], say("Test a different baseline", "Teste outra linha de base"))}
  {proof("starter", LINKS[1], say("Source on starting at zero", "Fonte sobre o uso do zero"))}
  {proof("starter", LINKS[2], say("IBGE on bar charts", "Gráficos de barras no IBGE"))}
</footer>
</body></html>
"""


def build(output):
    output = Path(output).resolve()
    if output.is_relative_to(ROOT):
        raise Invalid("Choose a new private directory outside this repository.")
    pilot = load(ROOT / "content/pilot")
    starter = load(HERE)
    row = source_table(pilot)
    reader = Reader(starter, preview=True)
    for link in LINKS:
        reader.read(link, "pt-BR")
    output.mkdir()
    editions(pilot, output / "pilot")
    editions(starter, output / "starter")
    (output / "framing.css").write_bytes((HERE / "framing.css").read_bytes())
    for lang in ("en", "pt-BR"):
        (output / filename(lang, "en")).write_text(render(row, lang, pilot["locales"]), encoding="utf-8")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new local review directory outside the checkout")
    build(parser.parse_args().directory)
