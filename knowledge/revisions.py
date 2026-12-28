"""Conservative editorial comparison of two individually valid v1 snapshots."""

from collections import defaultdict
from copy import deepcopy

from .catalog import REFERENCES, _index, validate
from .formats import Invalid
from .languages import _fields


def _anchors(row):
    routes = {}
    for level in row.get("levels", []):
        routes[level["id"]] = None
        for run in level["body"][row["sourceLocale"]]:
            if isinstance(run, dict) and "anchor" in run:
                routes[level["id"] + "/" + run["anchor"]] = (run["target"], run["level"])
    return routes


def _stable(old, new):
    for key, before in old.items():
        if key not in new:
            raise Invalid(f"{key}: missing record, requires a withdrawal or migration decision")
        after = new[key]
        if before["sourceLocale"] != after["sourceLocale"]:
            raise Invalid(f"{key}: changing original language requires migration")
        for alias in before.get("aliases", []):
            if alias not in after.get("aliases", []):
                raise Invalid(f"{key}: removed or reassigned alias {alias}")
        now = _anchors(after)
        for path, destination in _anchors(before).items():
            if path not in now or now[path] != destination:
                raise Invalid(f"{key}/{path}: changed or missing destination")


def _authored(entry):
    return {k: entry[k] for k in ("author", "rights", "risk")}


def _versions(package):
    """Separate original wording from each translation, ignoring workflow state."""
    owners = _index(package["records"])
    catalog = {k: v for k, v in package.items() if k not in ("records", "mode", "translations")}
    catalog["selection"] = list(owners)
    owners["catalog"] = catalog
    versions = {}
    translations = {(t["target"], t["locale"]): t for t in package["translations"]}
    for key, owner in owners.items():
        original = deepcopy(owner)
        translated = defaultdict(list)
        for position, (name, values) in enumerate(_fields(original, key)):
            for tag in list(values):
                if tag != owner["sourceLocale"]:
                    translated[tag].append((position, name, values.pop(tag)))
        if not original.get("vocabulary"):
            original.pop("vocabulary", None)
        original["editorial"] = _authored(owner["editorial"])
        if key.startswith("claim:"):
            # Changing the cited passage or the asserted causal pair changes the claim's basis.
            original["basis"] = [
                {k: v for k, v in link.items() if k != "why"}
                for link in package["links"] if link["from"] == key or link.get("claim") == key
            ]
        versions[key] = (original, owner["editorial"])
        for tag, strings in translated.items():
            t = translations[key, tag]
            material = (strings, t["sourceLocale"], t["sourceRevision"], t["method"], _authored(t["editorial"]))
            versions[key + "@" + tag] = (material, t["editorial"])
    return versions


def _dependents(package, changed):
    reverse = defaultdict(set)
    for row in package["records"]:
        key = row["id"]
        for name in REFERENCES:
            values = row.get(name, [])
            for target in [values] if isinstance(values, str) else values:
                reverse[target].add(key)
        for anchor in _anchors(row).values():
            if anchor:
                reverse[anchor[0]].add(key)
    for edge in package["links"]:
        if edge["type"] == "evidence":
            reverse[edge["to"]].add(edge["from"])
    for item in package["translations"]:
        target = item["target"]
        reverse[target].add(target + "@" + item["locale"])
    result = set()
    pending = list(changed)
    while pending:
        for key in reverse[pending.pop()] - result - changed:
            result.add(key)
            pending.append(key)
    return result


def compare(previous, candidate):
    """Check a proposed update before editorial sign-off. Never used during reading."""
    validate(previous)
    validate(candidate)
    _stable(_index(previous["records"]), _index(candidate["records"]))
    if previous["sourceLocale"] != candidate["sourceLocale"]:
        raise Invalid("catalog: changing original language requires migration")
    for kind in ("domains", "lenses"):
        former = _index(previous["taxonomy"][kind])
        current = _index(candidate["taxonomy"][kind])
        missing = former.keys() - current.keys()
        if missing:
            raise Invalid(f"{kind}: missing stable key {min(missing)}, migration required")
    old, new = _versions(previous), _versions(candidate)
    changed = old.keys() ^ new.keys()
    for key in sorted(old.keys() & new.keys()):
        before, old_review = old[key]
        after, review = new[key]
        if review["revision"] < old_review["revision"]:
            raise Invalid(f"{key}: revision went backwards")
        if before != after:
            if review["revision"] == old_review["revision"]:
                raise Invalid(f"{key}: changed material needs a new revision")
            changed.add(key)

    # A changed permission affects both authored material and references.
    # Trace their dependents just as with a correction to the wording.
    before, after = _index(previous["rights"]), _index(candidate["rights"])
    rights_changed = {r for r in before.keys() | after.keys() if before.get(r) != after.get(r)}
    credits = {key for key, (_, review) in new.items() if review["rights"] in rights_changed}
    credits.update(row["id"] for row in candidate["records"] if row.get("locatorRights") in rights_changed)
    affected = (credits - changed) | _dependents(candidate, changed | credits)

    # The final assembly has its own decision, independent of individual
    # approvals. Re-check it even for edits to just one language edition.
    if changed and "catalog" not in changed:
        affected.add("catalog")
    for key in sorted(affected & old.keys()):
        _, was = old[key]
        _, now = new[key]
        if (was["state"] == now["state"] == "approved"
                and was["revision"] == now["revision"] and was["approval"] == now["approval"]):
            raise Invalid(f"{key}: unchanged approval on affected material")
    return {"changed": sorted(changed), "reviewImpact": sorted(affected)}
