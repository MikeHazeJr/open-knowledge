"""Check the planning tables and print a linear iPhone run. No results are stored."""

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cases(text, groups):
    """Check the four columns and ordered IDs, including duplicated or skipped rows."""
    expected = [f"{prefix}{i}" for prefix, count in groups.items() for i in range(1, count + 1)]
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if not line.endswith("|") or len(cells) != 4 or not all(cells):
            raise ValueError(f"Expected four populated cells in {line}")
        key, action, visual, speech = cells
        if key in ("ID", "---"):
            continue
        if key.startswith("I") and visual == speech:
            raise ValueError(f"{key} needs separate touch and VoiceOver observations")
        rows.append(cells)
    if [row[0] for row in rows] != expected:
        raise ValueError(f"Check the case order and IDs. Expected {' '.join(expected)}")
    return {key: fields for key, *fields in rows}


def check_route(rows, matrix):
    """Catch drift between the draft detour and the instructions in both editions."""
    catalog = HERE.parent / "content/pilot/records.json"
    records = {record["id"]: record for record in json.loads(catalog.read_text(encoding="utf-8"))}
    question = "question:higher-note"
    concept = "concept:harmonic-series"
    source, = (level for level in records[question]["levels"] if level["id"] == "change")
    target, = (level for level in records[concept]["levels"] if level["id"] == "deeper")
    instructions = " ".join(matrix.split())
    for lang in ("pt-BR", "en"):
        term, = (part for part in source["body"][lang]
                 if isinstance(part, dict) and part.get("anchor") == "model")
        if (term["target"], term["level"]) != (concept, target["id"]):
            raise ValueError(f"Recheck I3 in {lang}")
        ui = HERE.parent / f"reader/i18n/{lang}.json"
        link = json.loads(ui.read_text(encoding="utf-8"))["reader.tryString"]
        entry = f"index.html?lang={lang}#{question}/change/model"
        for value in (entry, term["text"], target["label"][lang], link):
            if value not in instructions:
                raise ValueError(f"Missing {lang} route detail {value}")
    required = {
        "I1": [f"index.html?lang=pt-BR#{question}/change/model", source["label"]["pt-BR"]],
        "I3": [f"#{concept}/deeper"],
        "I4": [f"#~workshop/{concept}/deeper", "100 Hz", "10 ms"],
        "I5": ["1 m", "50 Hz", "20 ms"],
        "I7": ["pt-BR → en → pt-BR", "50 Hz"],
        "I8": [source["label"]["pt-BR"], target["label"]["pt-BR"]],
    }
    for key, values in required.items():
        for value in values:
            if value not in " ".join(rows[key]):
                raise ValueError(f"Recheck {key} against {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iphone", choices=["touch", "voiceover"])
    mode = parser.parse_args().iphone
    matrix = (HERE / "matrix.md").read_text(encoding="utf-8")
    pilot = (HERE / "pilot.md").read_text(encoding="utf-8")
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    revision = re.search(r"\[([a-f0-9]{40})\]\(.*?/commit/\1\)", readme)
    if not revision:
        parser.error("Missing planning snapshot link")
    try:
        rows = cases(matrix, dict(I=10, C=5, J=6, O=6, R=4))
        learners = cases(pilot, dict(L=5))
        check_route(rows, matrix)
        phone = matrix.split("### iPhone first\n", 1)[1].split("\n### ", 1)[0]
        instructions, table_and_notes = re.split(r"\n\n(?=\|)", phone.strip(), maxsplit=1)
        table, closing = table_and_notes.split("\n\n", 1)
        iphone = cases(table, dict(I=10))
    except (ValueError, KeyError, IndexError) as error:
        parser.error(str(error))
    print(f"Planning snapshot {revision[1]}")
    print(f"{len(rows) + len(learners)} cases checked for structure. No M9 cases executed.")
    if mode:
        print(f"\niPhone • {mode}\n{instructions}")
        for key, (action, visual, speech) in iphone.items():
            expected = visual if mode == "touch" else speech
            print(f"\n{key}  {action}\n    {expected}")
        print(f"\n{closing}")


if __name__ == "__main__":
    main()
