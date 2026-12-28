"""Machine-checkable publication requirements, separate from the reader."""

from unicodedata import category, normalize
from urllib.parse import urlsplit

from .formats import Invalid

TERMS = {
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
}


def _check_url(value, where):
    url = urlsplit(value)
    if not url.hostname or url.username is not None or "\\" in value or url.port == 0:
        raise Invalid(f"{where}: expected an HTTPS citation without credentials")


def _identity(name):
    """A conservative conflict check. Preserve authored spelling in the catalog."""
    text = "".join(c for c in name if category(c) != "Cf")
    return " ".join(normalize("NFKC", text).casefold().split())


def _check_review(entry, where, rights, published):
    # JSON Schema considers 1.0 an integer. Our portable files require integer tokens.
    if not isinstance(entry["revision"], int):
        raise Invalid(f"{where}: expected integer revision")
    if rights.get(entry["rights"], {}).get("use") not in ("original", "adaptation"):
        raise Invalid(f"{where}: missing authored rights")
    if entry["state"] != "approved":
        if published:
            raise Invalid(f"{where}: publication requires approval")
        return
    approval = entry["approval"]
    if not isinstance(approval["revision"], int):
        raise Invalid(f"{where}: expected integer approval revision")
    if approval["revision"] != entry["revision"]:
        raise Invalid(f"{where}: stale approval")
    if _identity(approval["reviewer"]) == _identity(entry["author"]):
        raise Invalid(f"{where}: independent reviewer required")
    role = approval["role"]
    if entry["risk"] == "medical" and role != "clinician":
        raise Invalid(f"{where}: clinician review required")
    if entry["risk"] == "safety" and role != "specialist":
        raise Invalid(f"{where}: specialist review required")
    if role != "editor" and "qualification" not in approval:
        raise Invalid(f"{where}: reviewer qualification required")


def _check_decision_dates(package, records):
    """Require approval to cover the cited evidence, without consulting a system clock."""
    checked = {key: row["checked"] for key, row in records.items() if key.startswith("source:")}
    for link in package["links"]:
        if link["type"] == "evidence":
            claim = link["from"]
            checked[claim] = max(checked.get(claim, ""), checked[link["to"]])
    for key, row in records.items():
        if "claims" in row:
            checked[key] = max(checked[claim] for claim in row["claims"])
    checked["catalog"] = max(checked.values(), default="")
    decisions = [(k, k, row["editorial"]) for k, row in records.items()]
    decisions.extend((t["target"], t["target"] + "@" + t["locale"], t["editorial"])
                     for t in package["translations"])
    decisions.append(("catalog", "catalog", package["editorial"]))
    final_review = package["editorial"].get("approval")
    for target, name, entry in decisions:
        if entry["state"] != "approved":
            continue
        signed = entry["approval"]["date"]
        if checked[target] > signed:
            raise Invalid(f"{name}: evidence check postdates approval")
        if final_review and signed > final_review["date"]:
            raise Invalid(f"{name}: individual review postdates package approval")


def check_editorial(package, records, rights):
    published = package["mode"] == "published"
    for key, item in rights.items():
        license_id = item["license"]
        if (item["use"] == "reference") != (license_id == "citation-only"):
            raise Invalid(f"{key}: citation rights cannot authorize redistribution")
        if published and license_id == "pending":
            raise Invalid(f"{key}: rights pending")
        if license_id in TERMS and item.get("terms") != TERMS[license_id]:
            raise Invalid(f"{key}: missing or mismatched license terms")
        for field in ("original", "terms"):
            if field in item:
                _check_url(item[field], key)

    _check_review(package["editorial"], "catalog", rights, published)
    for key, record in records.items():
        entry = record["editorial"]
        _check_review(entry, key, rights, published)
        if "medicine-health" in record.get("domains", []) and entry["risk"] != "medical":
            raise Invalid(f"{key}: medical domain requires medical review tier")
        for claim in record.get("claims", []):
            risk = records[claim]["editorial"]["risk"]
            if risk != "standard" and entry["risk"] != risk:
                raise Invalid(f"{key}: must carry {risk} risk of {claim}")
        if key.startswith("source:"):
            _check_url(record["url"], key)
            if rights.get(record["locatorRights"], {}).get("use") != "reference":
                raise Invalid(f"{key}: reference rights required")
            if record.get("issued", "") > record["checked"]:
                raise Invalid(f"{key}: source checked before issue")

    # A source approval never approves its translations, or vice versa.
    for item in package["translations"]:
        key = item["target"]
        source = package if key == "catalog" else records[key]
        entry = item["editorial"]
        where = f'{key} translation {item["locale"]}'
        _check_review(entry, where, rights, published)
        if item["sourceRevision"] > source["editorial"]["revision"]:
            raise Invalid(f"{where}: invalid source revision")
        if entry["risk"] != source["editorial"]["risk"]:
            raise Invalid(f"{where}: translation must carry source risk")
        if entry["state"] == "approved":
            if item["sourceRevision"] != source["editorial"]["revision"]:
                raise Invalid(f"{where}: stale translation")
            if "languageQualification" not in entry["approval"]:
                raise Invalid(f"{where}: language qualification required")

    _check_decision_dates(package, records)
