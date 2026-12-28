"""Validate the closed catalog schema and the semantics spanning multiple records."""

from graphlib import CycleError, TopologicalSorter
from unicodedata import category

from .editorial import check_editorial
from .formats import Invalid, check_schema, encode, has_text
from .languages import check_languages

LEARNING = {"concept", "question", "skill", "learning-object", "project", "pathway"}
REFERENCES = {
    "claims": {"claim"},
    "about": {"concept"},
    "objective": {"skill"},
    "uses": {"learning-object"},
    "steps": LEARNING - {"pathway"},
}
ENDPOINTS = {
    "hard-prerequisite": (LEARNING, {"concept", "skill"}),
    "soft-foundation": (LEARNING, {"concept", "skill"}),
    "application": ({"concept", "skill"}, {"skill", "learning-object", "project"}),
    "association": (LEARNING, LEARNING),
    "causes": ({"concept"}, {"concept"}),
    "evidence": ({"claim"}, {"source"}),
}


def _index(items, field="id"):
    result = {}
    for item in items:
        key = item[field]
        if key in result:
            raise Invalid(f"duplicate {field}: {key}")
        result[key] = item
    return result


def _reference(records, key, kinds, where):
    if key not in records:
        raise Invalid(f"{where}: unknown record {key}")
    if key.split(":")[0] not in kinds:
        raise Invalid(f"{where}: wrong target type {key}")
    return records[key]


def _check_text(obj):
    if isinstance(obj, list):
        for item in obj:
            _check_text(item)
    elif isinstance(obj, dict):
        for key, value in obj.items():
            _check_text(key)
            _check_text(value)
    elif isinstance(obj, str):
        if any(category(c) == "Cc" for c in obj):
            raise Invalid("control characters are not allowed in catalog text or identifiers")
        # Keep combining marks and joining controls in multilingual text. A
        # control or mark alone cannot stand in for a label or qualification.
        if not has_text(obj):
            raise Invalid("expected visible text")


def _check_body(records, levels, record):
    for name, level in levels[record["id"]].items():
        path = record["id"] + "/" + name
        expected = None
        for runs in level["body"].values():
            terms = _index((run for run in runs if isinstance(run, dict) and "anchor" in run), "anchor")
            anchors = {}
            for anchor, term in terms.items():
                target = term["target"]
                _reference(records, target, {"concept"}, path)
                if term["level"] not in levels[target]:
                    raise Invalid(f"{path}: unknown depth on {target}")
                anchors[anchor] = (target, term["level"])
            if expected is not None and anchors != expected:
                raise Invalid(f"{path}: translated anchors or destinations differ")
            expected = anchors


def _check_links(records, links):
    seen = set()
    supported = set()
    hard = TopologicalSorter()
    for edge in links:
        start, end, kind = edge["from"], edge["to"], edge["type"]
        where = f"{start} {kind} {end}"
        if start == end:
            raise Invalid(f"self link: {where}")
        pair = tuple(sorted((start, end))) if kind == "association" else (start, end)
        if (kind, pair) in seen:
            raise Invalid(f"duplicate link: {where}")
        seen.add((kind, pair))
        before, after = ENDPOINTS[kind]
        _reference(records, start, before, where)
        _reference(records, end, after, where)
        if kind == "hard-prerequisite":
            hard.add(start, end)
        elif kind == "causes":
            claim = _reference(records, edge["claim"], {"claim"}, where)
            if claim["kind"] != "causal" or edge["claim"] not in records[start]["claims"]:
                raise Invalid(f"{where}: cite a causal claim carried by the cause")
            if edge["claim"] not in records[end]["claims"]:
                raise Invalid(f"{where}: the effect must carry the same causal claim")
        elif kind == "evidence" and edge["stance"] == "supports":
            supported.add(start)
    for key in records:
        if key.startswith("claim:") and key not in supported:
            raise Invalid(f"{key}: no supporting evidence")
    try:
        hard.prepare()
    except CycleError as error:
        raise Invalid("hard prerequisite cycle: " + " -> ".join(error.args[1])) from None


def validate(package):
    """No database, internet, clock, temporary files or learner state required."""
    check_schema("catalog", package)
    _check_text(package)
    encode(package)  # Reject unpaired Unicode surrogates on input, before export.
    taxa = package["taxonomy"]
    domains = _index(taxa["domains"])
    lenses = _index(taxa["lenses"])
    rights = _index(package["rights"])
    records = _index(package["records"])
    levels = {key: _index(record.get("levels", [])) for key, record in records.items()}
    check_languages(package, records)
    names = set(records)
    for key, record in records.items():
        for alias in record.get("aliases", []):
            if alias in names:
                raise Invalid(f"{key}: duplicate alias {alias}")
            names.add(alias)
        for field, index in (("domains", domains), ("lenses", lenses)):
            for term in record.get(field, []):
                if term not in index:
                    raise Invalid(f"{key}: unknown {field} entry {term}")
        for field, kinds in REFERENCES.items():
            refs = record.get(field, [])
            for ref in [refs] if isinstance(refs, str) else refs:
                _reference(records, ref, kinds, f"{key}.{field}")
        _check_body(records, levels, record)
        rep = record.get("representation", {})
        if rep.get("kind") == "table" and any(len(row) != len(rep["columns"]) for row in rep["rows"]):
            raise Invalid(f"{key}: table width does not match its headings")
    _check_links(records, package["links"])
    check_editorial(package, records, rights)
