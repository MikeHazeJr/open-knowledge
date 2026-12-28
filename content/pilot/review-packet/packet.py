"""Read-only M3 review planning. Never create a journal, worksheet or decision."""

import argparse
import sys
from collections import Counter
from pathlib import Path

from authoring.common import fingerprint
from authoring.editing import draft_only
from authoring.library import shelf
from authoring.native import report
from authoring.review import review_tasks
from content.pilot.checks.coverage_proposal import PILOT
from knowledge import bundle
from knowledge.formats import encode

BASE = "e74f3af0f78ab02c42b02f9924526d4e405afe95"
PLAN = "7c1064e45a24ec35a83b8fe619699646b7610e8a"
DIGEST = "b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0"
INDEX = Path(__file__).with_name("INDEX.md")
START = ("concept:radicle", "concept:cotyledon", "concept:true-leaf", "concept:time-interval",
         "concept:frequency", "concept:position", "concept:keyframe")
LOCALES = ("en", "pt-BR")


def plan(catalog):
    """Use actual M7 roles and evidence criteria. Exclude any form or signature fields."""
    draft_only(catalog)
    if fingerprint(catalog) != DIGEST:
        raise ValueError("Pilot changed. Reconcile the new revisions, risks and sources before use.")
    native = report(catalog)
    if native["totals"] != {lang: {"unreviewed": 163} for lang in LOCALES}:
        raise ValueError("Recheck language coverage and outstanding review.")
    targets = {}
    records = {"catalog": catalog, **{r["id"]: r for r in catalog["records"]}}
    for key, record in records.items():
        targets[key] = {
            "risk": record["editorial"]["risk"], "rights": record["editorial"]["rights"],
            "levels": [level["id"] for level in record.get("levels", [])],
            "claims": record.get("claims", []), "editions": {},
        }
    for item in native["items"]:
        key, lang = item["target"], item["locale"]
        ident = key if item["method"] == "original" else f"{key}@{lang}"
        targets[key]["editions"][lang] = {
            "target": ident, "method": item["method"], "sourceRevision": item["sourceRevision"],
            "revision": item["translationRevision"] or item["originalRevision"],
        }

    # No private bindings or components are available in the six-file pilot.
    checks = []
    for (axis, key), (role, task) in review_tasks(catalog, []).items():
        pins = {k: task[k] for k in ("revision", "sourceRevision", "locale", "risk", "method", "digest")
                if k in task}
        checks.append({"check": axis, "target": key, "role": role, **pins,
                       "criteria": list(task["confirm"])})
    sources = {}
    for row in shelf(catalog):
        sources[row["source"]] = {
            **{k: row[k] for k in ("revision", "sourceLocale", "url", "checked", "locatorRights", "use")},
            "itemEvidence": "missing",
            "locators": [{k: e[k] for k in ("claim", "revision", "stance", "locator")}
                         for e in row["evidence"]],
        }
    rights = {r["id"]: {"license": r["license"], "use": r["use"], "terms": r.get("terms")}
              for r in catalog["rights"]}
    return {"purpose": "planning-only", "pilotCommit": BASE, "m9Reference": PLAN, "catalogDigest": DIGEST,
            "start": list(START), "targets": targets, "sources": sources, "rights": rights, "checks": checks}


def addresses(catalog, group):
    """Line links to top-level objects in the pinned, indented authoring files."""
    path = PILOT / f"{group}.json"
    lines = (n for n, s in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if s == "  {")
    for row, n in zip(catalog[group], lines, strict=True):
        yield row, f"../{group}.json#L{n}"


def index(catalog, packet):
    """Render each target once, with both editions and one link per claim–source pair."""
    targets = packet["targets"]
    paths = {t["id"]: p for t, p in addresses(catalog, "records")}
    paths["catalog"] = "../manifest.json"
    paths.update({f'{t["target"]}@{t["locale"]}': p for t, p in addresses(catalog, "translations")})
    credits = {r["id"]: p for r, p in addresses(catalog, "rights")}
    passages = {key: [] for key in targets if key.startswith("claim:")}
    for edge, path in addresses(catalog, "links"):
        if edge["type"] == "evidence":
            src = edge["to"].split(":")[1]
            passages[edge["from"]].append(
                f'[{src}](#source-{src}) [{edge["stance"]}]({path}) {edge["locator"]}')
    subjects = {c["target"]: c["role"] for c in packet["checks"] if c["check"] == "subject"}

    lines = [
        "# M3 review index · Índice de revisão",
        "",
        f"Draft only · Rascunho · [Guide / Guia](README.md) · [{BASE[:7]}]"
        f"(https://github.com/MikeHazeJr/open-knowledge/commit/{BASE}) · Catalog r5",
        "",
        "Open the ID for the original and both texts. O = original revision, M = machine translation",
        "revision linked to that original. Check the subject **and** the language independently in",
        "each column. Role = subject reviewer. Defer every `specialist` row in both languages.",
        "The order below is for reviewers only. Each short claim or source name links to its full ID.",
        "",
        "O identificador abre o registro com os dois textos. O = revisão do original. M = revisão da",
        "tradução automática a partir desse original. Cada idioma requer revisão independente de",
        "conteúdo e de linguagem. A função indica quem avalia o conteúdo. Reserve as linhas marcadas",
        "com `specialist` para especialistas nos dois idiomas. A ordem serve apenas à revisão.",
        "",
    ]

    def table(title, heading, keys, details):
        lines.extend([f"## {title}", "",
                      f"| ID | en | pt-BR | Role · Função | {heading} |",
                      "| --- | --- | --- | --- | --- |"])
        for key in keys:
            row = targets[key]
            editions = [row["editions"][lang] for lang in LOCALES]
            refs = [f'[{e["method"][0].upper()}{e["revision"]}]({paths[e["target"]]})' for e in editions]
            role, = {subjects[e["target"]] for e in editions}
            anchor = f'<a name="{key.replace(":", "-")}"></a>' if key in passages or key in packet["sources"] else ""
            cells = [f"{anchor}[{key}]({paths[key]})", *refs, role, details(key, row)]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")

    def lesson(key, row):
        claims = [c.split(":")[1] for c in row["claims"]]
        return ", ".join(row["levels"]) + " → " + ", ".join(f"[{c}](#claim-{c})" for c in claims)

    heading = "Levels → claims · Níveis → afirmações"
    table("Start here · Comece por aqui", heading, START, lesson)
    rest = [key for key, row in targets.items() if row["levels"] and key not in START]
    for risk, title in (("standard", "Other lessons · Demais conteúdos"),
                        ("safety", "Defer for specialist review · Aguardar revisão especializada")):
        table(title, heading, (key for key in rest if targets[key]["risk"] == risk), lesson)

    lines.extend(["Select the stance to read the reason in both languages. Keep every qualification.",
                  "The passage locator stays in its recorded language.",
                  "",
                  "Abra `supports` (fundamenta) ou `qualifies` (delimita) para ler a justificativa nos dois",
                  "idiomas. Preserve as ressalvas. A indicação do trecho mantém o idioma do registro.", ""])
    table("Claims · Afirmações", "Source, stance and passage · Fonte, relação e trecho",
          passages, lambda key, _: "<br>".join(passages[key]))

    def reference(key, _):
        credit = packet["sources"][key]["locatorRights"]
        missing = " · ?" if not packet["rights"][credit]["terms"] else ""
        issue = " · [PubMed](../CORRECTIONS.md)" if key == "source:esoil" else ""
        return f"[{credit}]({credits[credit]}){missing}{issue}"

    lines.extend(["One editor link check per source. One rights check per distinct credit. Each source",
                  "still lacks an item decision. All references are link-only. ? = no terms URL in the ledger.",
                  "",
                  "Confira cada endereço uma vez e cada crédito distinto uma vez. Falta uma decisão de uso",
                  "por fonte. Somente links. ? = o registro não traz um endereço para os termos de uso.", ""])
    table("Sources · Fontes", "Credit · Crédito", packet["sources"], reference)
    table("Assembly · Conjunto", "Scope · Escopo", ["catalog"],
          lambda *_: "[Taxonomy](../taxonomy.json), [links](../links.json), "
                     f"[original]({credits['original']}) pending · pendente. "
                     "Original subject last · Conteúdo do original por último.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--index", action="store_true", help="print the linked review index")
    output.add_argument("--json", action="store_true", help="print planning data without decision fields")
    args = parser.parse_args()
    catalog = bundle.load(PILOT)
    packet = plan(catalog)
    rendered = index(catalog, packet)
    if args.index:
        sys.stdout.buffer.write(rendered.encode("utf-8"))
        return
    if rendered.encode("utf-8") != INDEX.read_bytes():
        parser.error("Index differs from current inputs. Recheck the source files and the packet.")
    if args.json:
        sys.stdout.buffer.write(encode(packet))
        return
    counts = Counter(c["role"] for c in packet["checks"])
    print(f'{len(packet["targets"])} targets × 2 languages, {len(packet["checks"])} checks')
    print(", ".join(f"{key} {count}" for key, count in sorted(counts.items())))
    print(f'{len(packet["sources"])} missing item decisions, pending original rights, draft only')


if __name__ == "__main__":
    main()
