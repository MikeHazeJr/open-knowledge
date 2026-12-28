"""Editorial curriculum plans. Derive coverage from evidence, never from learner activity."""

from copy import deepcopy
from itertools import product
from pathlib import Path

from .catalog import _check_text, _index, validate
from .formats import ROOT, Invalid, check_schema, decode, encode

PLAN = ROOT / "content" / "inventory.json"
STATES = ("planned", "draft", "reviewed", "published")


def load(path=PLAN):
    """Read only the planning document. Use report to validate it against a catalog."""
    return decode(Path(path).read_bytes())


def _dimensions(plan, catalog):
    check_schema("inventory", plan)
    _check_text(plan)
    encode(plan)
    if type(plan["revision"]) is not int:
        raise Invalid("expected integer inventory revision")
    langs = set(plan["locales"])
    if plan["labels"]["sourceLocale"] not in langs or not langs <= catalog["locales"].keys():
        raise Invalid("inventory languages must be declared in the catalog")
    groups = {name: _index(plan[name]) for name in ("depths", "representations", "subdomains", "clusters")}
    for group in groups.values():
        for key, row in group.items():
            if row["label"].keys() != langs:
                raise Invalid(f"{key}: include each planning language in the label")
    _index((c for c in groups["clusters"].values() if "proposal" in c), "proposal")
    domains = _index(catalog["taxonomy"]["domains"])
    for key, subject in groups["subdomains"].items():
        if set(subject["domains"]) - domains.keys():
            raise Invalid(f"{key}: unknown domain")
    for key, cluster in groups["clusters"].items():
        for field in ("depths", "representations", "subdomains"):
            if set(cluster[field]) - groups[field].keys():
                raise Invalid(f"{key}: unknown {field} reference")
    return groups


def _material(evidence, domains, risk, catalog, records, translations, rights):
    target, lang = evidence["target"], evidence["locale"]
    key, depth = target.split("/")
    row = records.get(key)
    if not row or not domains.intersection(row["domains"]):
        raise Invalid(f"{target}: unknown record or unrelated domain")
    if risk != "standard" and row["editorial"]["risk"] != risk:
        raise Invalid(f"{target}: expected {risk} review tier")
    level = next((item for item in row["levels"] if item["id"] == depth), None)
    if not level:
        raise Invalid(f"{target}: unknown level")
    if type(evidence["revision"]) is not int or evidence["revision"] != row["editorial"]["revision"]:
        raise Invalid(f"{target}: wrong evidence revision")

    rep = row.get("representation", {})
    kind = "project" if key.startswith("project:") else rep.get("kind", "text")
    if kind != evidence["representation"]:
        raise Invalid(f"{target}: representation mismatch")
    fields = [row["label"], row["summary"], level["label"], level["body"], *row.get("hints", [])]
    if "criterion" in row:
        fields.append(row["criterion"])
    if kind == "table":
        fields.extend([rep["caption"], *rep["columns"]])
    if any(lang not in field for field in fields):
        raise Invalid(f"{target}: fallback cannot count as {lang} coverage")

    sources = sorted({e["to"] for e in catalog["links"]
                      if e["type"] == "evidence" and e["from"] in row["claims"]})
    entries = [catalog["editorial"], row["editorial"]]
    entries.extend(records[ref]["editorial"] for ref in [*row["claims"], *sources])
    if row["sourceLocale"] != lang:
        translated = translations[key, lang]
        entry = translated["editorial"]
        if (type(evidence.get("translationRevision")) is not int
                or entry["revision"] != evidence["translationRevision"]
                or translated["sourceRevision"] != evidence["revision"]):
            raise Invalid(f"{target}: wrong translation revision for {lang}")
        entries.append(entry)
    elif "translationRevision" in evidence:
        raise Invalid(f"{target}: original has no translation revision")
    if any(e["state"] == "withdrawn" for e in entries):
        raise Invalid(f"{target}: withdrawn evidence")
    credits = sorted({e["rights"] for e in entries} | {records[key]["locatorRights"] for key in sources})
    cleared = all(rights[r]["license"] != "pending" for r in credits)
    reviewed = all(e["state"] == "approved" for e in entries)
    status = "draft"
    if catalog["mode"] != "example" and reviewed and cleared:
        status = "published" if catalog["mode"] == "published" else "reviewed"
    return {
        **evidence, "status": status, "claims": list(row["claims"]), "sources": sources,
        "rights": credits, "rightsCleared": cleared, "reviewsComplete": reviewed,
    }


def report(plan, catalog):
    """Validate all axes and representative slots. Empty slots are always planned."""
    validate(catalog)
    groups = _dimensions(plan, catalog)
    records, rights = _index(catalog["records"]), _index(catalog["rights"])
    translations = {(t["target"], t["locale"]): t for t in catalog["translations"]}
    pending = {}
    for item in plan["evidence"]:
        cell = tuple(item[key] for key in ("cluster", "depth", "representation", "locale"))
        if cell in pending:
            raise Invalid(f"duplicate evidence for {cell}")
        pending[cell] = item
    totals = dict.fromkeys(STATES, 0)
    clusters = []
    for key, cluster in groups["clusters"].items():
        domains = {domain for subject in cluster["subdomains"]
                   for domain in groups["subdomains"][subject]["domains"]}
        slots = []
        for depth, rep, lang in product(cluster["depths"], cluster["representations"], plan["locales"]):
            evidence = pending.pop((key, depth, rep, lang), None)
            if evidence:
                slot = _material(evidence, domains, cluster["risk"], catalog, records, translations, rights)
            else:
                slot = {"depth": depth, "representation": rep, "locale": lang, "status": "planned"}
            totals[slot["status"]] += 1
            slots.append(slot)
        clusters.append({**deepcopy(cluster), "domains": sorted(domains), "slots": slots})
    if pending:
        raise Invalid(f"evidence outside a planned slot: {next(iter(pending))}")
    return {
        "format": "open-knowledge.coverage/1", "use": plan["use"], "revision": plan["revision"],
        "catalogRevision": catalog["editorial"]["revision"], "catalogMode": catalog["mode"],
        "labels": deepcopy(plan["labels"]), "totals": totals, "clusters": clusters,
        **{group: deepcopy(plan[group]) for group in ("subdomains", "depths", "representations", "locales")},
    }


def summary(result, locale="en"):
    """One readable line per cluster, with the requested language's evidence."""
    localized = {
        "en": ("Planning only · unreviewed labels", "planned", "draft", "reviewed", "published"),
        "pt-BR": ("Planejamento · rótulos sem revisão", "planejado", "rascunho", "revisado", "publicado"),
    }
    if locale not in localized or locale not in result["locales"]:
        raise Invalid("choose en or pt-BR for the text summary, or use --json")
    heading, *states = localized[locale]
    terms = dict(zip(STATES, states, strict=True))
    labels = {
        group: {v["id"]: v["label"][locale] for v in result[group]}
        for group in ("depths", "representations")
    }
    lines = [f"{heading} · {locale}"]
    all_slots = [slot for cluster in result["clusters"] for slot in cluster["slots"] if slot["locale"] == locale]
    lines.append(" · ".join(f"{terms[state]} {sum(s['status'] == state for s in all_slots)}" for state in STATES))
    for row in result["clusters"]:
        totals = dict.fromkeys(STATES, 0)
        details = []
        for slot in row["slots"]:
            if slot["locale"] != locale:
                continue
            totals[slot["status"]] += 1
            if "target" in slot:
                details.append(f'  {labels["depths"][slot["depth"]]} · {labels["representations"][slot["representation"]]} · {terms[slot["status"]]}'
                               f' · {slot["target"]} (r{slot["revision"]})')
        counts = " · ".join(f"{terms[state]} {value}" for state, value in totals.items())
        lines.extend([f'{row["label"][locale]} [{row["id"]}] · {counts}', *details])
    return "\n".join(lines)
