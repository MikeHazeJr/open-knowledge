"""Edit v1 material. Only M1 decides which fields constitute an original or translation."""

from collections import defaultdict
from copy import deepcopy
from pathlib import Path

from knowledge import bundle, inventory, revisions
from knowledge.catalog import validate
from knowledge.languages import _fields

from .common import day, https, identity, require, today


def owners(catalog):
    return {"catalog": catalog,
            **{r["id"]: r for r in catalog["records"]},
            **{f'{t["target"]}@{t["locale"]}': t for t in catalog["translations"]}}


def revision(row):
    return row["editorial"]["revision"]


def draft_only(catalog):
    require(catalog["mode"] in {"draft", "example"}
            and all(row["editorial"]["state"] == "draft" for row in owners(catalog).values()),
            "Import plain drafts only. Authority cannot travel in an import.")


def load(path):
    path = Path(path)
    files = [path / (name + ".json") for name in ("manifest", *bundle.PARTS)] if path.is_dir() else [path]
    require(not path.is_symlink() and all(p.is_file() and not p.is_symlink() for p in files),
            "Select six regular source files or one local v1 bundle.")
    catalog = bundle.load(path)
    draft_only(catalog)
    check_links(catalog, today())
    return catalog


def compare_edit(previous, proposed, maxima=None, *, restoring=False):
    """Return a new draft and the M1 impact report. Never silently refresh translations."""
    candidate = deepcopy(proposed)
    validate(candidate)
    draft_only(candidate)
    require(previous["mode"] == candidate["mode"], "An edit cannot change the catalog mode.")
    # Keep field projections aligned with revisions.compare, including claims' link basis.
    old, new = revisions._versions(previous), revisions._versions(candidate)
    for key, (material, edit) in new.items():
        high = (maxima or {}).get(key, 0)
        if key in old:
            before, was = old[key]
            high = max(high, was["revision"])
            if not restoring:
                require(edit["revision"] >= was["revision"], "Use restore to recover older material.")
            if material == before:
                edit["revision"] = was["revision"]
                continue
        edit["revision"] = max(high + 1, edit["revision"])
    impact = revisions.compare(previous, candidate)
    return candidate, impact


def omit(catalog, keys):
    """Detach text and matching translation provenance together from a proposed selection."""
    result = deepcopy(catalog)
    rows = owners(result)
    for key in keys:
        require(key in rows and "@" in key, "Select an existing target@locale translation.")
        item = rows[key]
        tag, target = item["locale"], item["target"]
        row = rows[target]
        for field, values in _fields(row, target):
            values.pop(tag, None)
            if field == "vocabulary" and not values:
                del row[field]
        result["translations"].remove(item)
    return result


def translation_queue(catalog):
    rows = owners(catalog)
    return [{"target": key, "revision": revision(item), "sourceRevision": item["sourceRevision"],
             "currentOriginal": revision(rows[item["target"]]), "method": item["method"],
             "stale": item["sourceRevision"] != revision(rows[item["target"]])}
            for key, item in rows.items() if "@" in key]


def duplicates(catalog):
    """Flag probable duplicate works and ambiguous labels. Never merge by spelling."""
    groups = defaultdict(list)
    for item in catalog["records"]:
        key = item["id"]
        for tag, value in item["label"].items():
            groups[(key.split(":")[0], tag, identity(value))].append(key)
        if key.startswith("source:"):
            parts = https(item["url"])
            host, path = parts.hostname, parts.path.rstrip("/")
            if host in {"dx.doi.org", "doi.org"}:
                host, path = "doi.org", path.casefold()
            groups[("url", host, path, parts.query)].append(key)
    return [{"kind": "same-source" if key[0] == "url" else "same-label",
             "locale": None if key[0] == "url" else key[1], "records": ids}
            for key, ids in groups.items() if len(ids) > 1]


def check_links(catalog, when):
    """v1 already validates graph links. Report a human link-check queue separately."""
    pending = []
    for item in catalog["records"]:
        if item["id"].startswith("source:"):
            https(item["url"])
            require(day(item["checked"]) <= day(when), "Source check date is in the future.")
            pending.append({"source": item["id"], "revision": revision(item),
                            "url": item["url"], "checked": item["checked"]})
    for right in catalog["rights"]:
        for name in ("original", "terms"):
            if name in right:
                https(right[name])
    return pending


def trace(catalog, target):
    """Show the actual sources, qualifications and locators, including contrary evidence."""
    entries = owners(catalog)
    require(target in entries, "Select a canonical record, catalog or target@locale.")
    key = target.split("@")[0]
    row = entries[key]
    claims = [key] if key.startswith("claim:") else row.get("claims", [])
    if key.startswith("source:"):
        claims = [e["from"] for e in catalog["links"] if e["type"] == "evidence" and e["to"] == key]
    if key == "catalog":
        claims = [item for item in entries if item.startswith("claim:") and "@" not in item]
    evidence = []
    relevant = {key, target}
    for claim in claims:
        relevant.add(claim)
        links = []
        for edge in catalog["links"]:
            if edge["type"] == "evidence" and edge["from"] == claim:
                relevant.add(edge["to"])
                links.append({"basis": edge, "source": entries[edge["to"]]})
        evidence.append({"claim": entries[claim], "citations": links})
    translations = [item for item in catalog["translations"] if item["target"] in relevant]
    related = [entries[k] for k in relevant] + translations
    rights = {r["editorial"]["rights"] for r in related} | {r.get("locatorRights") for r in related}
    return {"target": target, "original": row, "evidence": evidence,
            "translations": translations, "rights": [r for r in catalog["rights"] if r["id"] in rights],
            "links": [e for e in catalog["links"] if key in (e["from"], e["to"], e.get("claim"))]}


def _delta(before, after, path=""):
    """Only fields that differ, with JSON Pointer paths into the selected comparison."""
    if before == after:
        return
    if isinstance(before, list) and isinstance(after, list):
        # Preserve ordering of passages, evidence and other ordered v1 fields.
        before, after = dict(enumerate(before)), dict(enumerate(after))
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            name = str(key).replace("~", "~0").replace("/", "~1")
            yield from _delta(before.get(key), after.get(key), path + "/" + name)
    else:
        yield {"path": path, "before": before, "after": after}


def changes(previous, current, target=None):
    """Compare saved selections, keeping private review forms out of the result."""
    old, new = previous["catalog"], current["catalog"]
    earlier, later = ({b["source"]: b for b in v["references"]} for v in (previous, current))
    changed = [key for key in sorted(earlier.keys() | later.keys()) if earlier.get(key) != later.get(key)]
    past_parts, new_parts = ({p["id"]: p for p in v["components"]} for v in (previous, current))
    parts = [k for k in sorted(past_parts.keys() | new_parts.keys()) if past_parts.get(k) != new_parts.get(k)]
    result = {"impact": revisions.compare(old, new), "referencesChanged": changed, "componentsChanged": parts}
    if target:
        require(target in owners(old) or target in owners(new), "Unknown comparison target.")

        def material(catalog, refs, components):
            if target not in owners(catalog):
                return None
            data = trace(catalog, target)
            ids = {c["source"]["id"] for e in data["evidence"] for c in e["citations"]}
            ids.add(target.split("@")[0])
            data["references"] = {key: value for key, value in refs.items()
                                  if key in ids or "catalog" in ids}
            data["components"] = {key: value for key, value in components.items()
                                  if value["target"] in ids or "catalog" in ids}
            return data

        result.update(target=target, differences=list(_delta(material(old, earlier, past_parts),
                                                             material(new, later, new_parts))))
    return result


def coverage(catalog, plan):
    """Plan mismatches are editorial findings. Never repair evidence by changing a plan."""
    return inventory.report(inventory.load(plan), catalog)["totals"]
