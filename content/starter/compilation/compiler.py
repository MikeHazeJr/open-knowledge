"""Compile a fixed local inspection draft. Read JSON only, never code from a pin."""

import re
import subprocess
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from authoring import native
from knowledge import bundle
from knowledge.formats import ROOT, Invalid, decode, encode

MANIFEST = Path(__file__).with_name("manifest.json")


def require(condition, message):
    if not condition:
        raise Invalid(message)


def blob(pin, filename):
    commit, path = pin["commit"], pin["path"]
    require(re.fullmatch("[0-9a-f]{40}", commit)
            and re.fullmatch("content/(pilot|starter/[a-z-]+)", path)
            and re.fullmatch(r"(checks/)?[a-z-]+\.json", filename), "invalid input pin")
    result = subprocess.run(
        ["git", "-C", str(ROOT), "--no-replace-objects", "--no-lazy-fetch",
         "cat-file", "blob", f"{commit}:{path}/{filename}"], capture_output=True,
    )
    require(result.returncode == 0, f"cannot read {commit}:{path}/{filename} locally. "
            "Check Git support and fetch the pinned commits as described in README.md")
    return result.stdout


def translation(catalog, target):
    editions = [t for t in catalog["translations"] if t["target"] == target]
    require(len(editions) == 1, f"expected a single translated edition of {target}")
    return editions[0]


def draft_only(catalog):
    owners = {"catalog": catalog, **{r["id"]: r for r in catalog["records"]}}
    require(catalog["mode"] == "draft" and set(catalog["locales"]) == {"en", "pt-BR"}
            and all(r["editorial"]["state"] == "draft" and "approval" not in r["editorial"]
                    for r in [*owners.values(), *catalog["translations"]]), "drafts only")
    require(all((r["use"], r["license"]) in {("original", "pending"), ("reference", "citation-only")}
                for r in catalog["rights"]), "unexpected rights decision")
    require(all(t["method"] == "machine"
                and t["sourceRevision"] == owners[t["target"]]["editorial"]["revision"]
                for t in catalog["translations"]), "changed or stale translation")


def read_input(pin):
    catalog = decode(blob(pin, "manifest.json"))
    require(isinstance(catalog, dict) and not catalog.keys() & set(bundle.PARTS),
            "expected a catalog metadata object")
    for part in bundle.PARTS:
        catalog[part] = decode(blob(pin, part + ".json"))
    require(sha256(encode(catalog)).hexdigest() == pin["catalogSha256"], "catalog digest changed")
    require(catalog["editorial"]["revision"] == pin["revision"]
            and translation(catalog, "catalog")["editorial"]["revision"] == pin["translationRevision"],
            "catalog revision changed")
    draft_only(catalog)
    if "proposal" not in pin:
        return catalog, []
    raw = blob(pin, pin["proposal"])
    require(sha256(raw).hexdigest() == pin["proposalSha256"], "association proposal changed")
    return catalog, decode(raw)


def associations(pin, starter, proposal, pilot):
    local = {r["id"] for r in starter["records"]}
    original = {r["id"]: r for r in pilot["records"]}
    if isinstance(proposal, dict):
        require(proposal["pilotRevision"] == pilot["editorial"]["revision"], "stale pilot link plan")
        proposal = proposal["pilotLinks"]
    require(len(proposal) == pin["associations"], "unexpected association count")
    for item in proposal:
        edge = item.get("edge", item)
        require(edge["type"] == "association" and edge["from"] in local and edge["to"] in original
                and set(edge["why"]) == set(pilot["locales"]), "unexpected pilot association")
        if "edge" in item:
            require(item["pilotRevision"] == original[edge["to"]]["editorial"]["revision"],
                    "stale pilot endpoint")
        yield edge


def attach_claims(catalog, use):
    """The headline gains references in the combined draft only. Revise both editions."""
    rows = {r["id"]: r for r in catalog["records"]}
    target, via, claims = use["record"], use["via"], use["claims"]
    row, edition = rows[target], translation(catalog, target)
    require(any(e["from"] == target and e["to"] == via and e["type"] == "association"
                for e in catalog["links"])
            and len(claims) == len(set(claims)) == 3 and set(claims) <= set(rows[via]["claims"])
            and set(claims).isdisjoint(row["claims"]), "recheck headline references")
    require(row["sourceLocale"] == "pt-BR" and edition["locale"] == use["translationLocale"] == "en"
            and row["editorial"]["revision"] == edition["sourceRevision"] == use["revision"] - 1
            and edition["editorial"]["revision"] == use["translationRevision"] - 1,
            "recheck both headline revisions")
    row["claims"].extend(claims)
    row["editorial"]["revision"] = edition["sourceRevision"] = use["revision"]
    edition["editorial"]["revision"] = use["translationRevision"]


def citation_counts(catalog, shared):
    """Count exact URLs once. The evidence, claim and rights records stay separate."""
    sources = {r["id"]: r for r in catalog["records"] if r["id"].startswith("source:")}
    urls = defaultdict(list)
    for key, row in sources.items():
        urls[row["url"]].append(key)
    groups = {url: ids for url, ids in urls.items() if len(ids) > 1}
    require(shared["use"] == "citation-only"
            and groups == {shared["url"]: [c["source"] for c in shared["citations"]]},
            "reconcile repeated source URLs")
    citations = []
    for item in shared["citations"]:
        locators = [e["locator"] for e in catalog["links"] if e["type"] == "evidence"
                    and e["to"] == item["source"] and e["from"] == item["claim"]]
        require(len(locators) == 1 and sources[item["source"]]["locatorRights"] == item["locatorRights"],
                "recheck citation evidence and rights")
        citations.append(dict(item, locator=locators[0]))
    require(all(len({c[key] for c in citations}) == 2 for key in ("claim", "locator", "locatorRights")),
            "preserve separate claims, locators and rights")
    return {"sourceRecords": len(sources), "distinctSourceURLs": len(urls),
            "sharedCitation": dict(shared, citations=citations)}


def assemble(manifest, inputs):
    """Keep array order and the pilot's complete taxonomy. Never change standalone inputs."""
    selection = manifest["selection"]
    require(manifest["format"] == "open-knowledge.starter-inspection/1"
            and selection["distributionPermission"] == "pending", "inspection only")
    pilot, _ = inputs[0]
    catalog = deepcopy(pilot)
    shared = ("format", "access", "defaultLocale", "sourceLocale", "locales")
    for pin, (starter, proposal) in zip(manifest["inputs"][1:], inputs[1:], strict=True):
        require(all(starter[k] == pilot[k] for k in shared)
                and starter["taxonomy"]["relations"] == pilot["taxonomy"]["relations"]
                and all(term in pilot["taxonomy"][group] for group in ("domains", "lenses")
                        for term in starter["taxonomy"][group]), "incompatible pilot taxonomy or languages")
        for part in ("records", "links", "rights"):
            catalog[part].extend(deepcopy(starter[part]))
        catalog["translations"].extend(deepcopy(t) for t in starter["translations"]
                                       if t["target"] != "catalog")
        catalog["links"].extend(deepcopy(e) for e in associations(pin, starter, proposal, pilot))
        if isinstance(proposal, dict) and "claimUse" in proposal:
            attach_claims(catalog, proposal["claimUse"])

    # The v1 catalog ledger covers taxonomy and all link explanations in both languages.
    catalog["rights"].append(deepcopy(selection["rights"]))
    metadata = dict(author=selection["author"], risk="medical", rights=selection["rights"]["id"])
    catalog["editorial"].update(metadata, revision=selection["revision"])
    ledger = translation(catalog, "catalog")
    ledger["sourceRevision"] = selection["revision"]
    ledger["editorial"].update(metadata, revision=selection["translationRevision"])
    draft_only(catalog)
    citations = citation_counts(catalog, manifest["sharedCitation"])
    exported = bundle.export(catalog)
    require(sha256(exported).hexdigest() == manifest["draftSha256"], "inspection digest changed")
    coverage = native.report(catalog)
    require(coverage["fieldsComplete"] and not coverage["nativeReviewsComplete"],
            "expected complete draft fields awaiting independent review")
    starter_urls = [r["url"] for p, _ in inputs[1:] for r in p["records"] if r["id"].startswith("source:")]
    report = {
        "mode": catalog["mode"], "inputs": manifest["inputs"], "selection": selection,
        "draftSha256": manifest["draftSha256"], "records": len(catalog["records"]),
        "concepts": sum(r["id"].startswith("concept:") for r in catalog["records"]),
        "links": len(catalog["links"]),
        "pilotAssociations": len(catalog["links"]) - sum(len(p["links"]) for p, _ in inputs),
        "evidenceLinks": sum(e["type"] == "evidence" for e in catalog["links"]),
        "pendingRights": [r["id"] for r in catalog["rights"] if r["license"] == "pending"],
        "starterSourceRecords": len(starter_urls), "starterDistinctSourceURLs": len(set(starter_urls)),
        "fieldsComplete": coverage["fieldsComplete"], "languageStatus": coverage["totals"],
        "nativeReviewsComplete": coverage["nativeReviewsComplete"], **citations,
    }
    return exported, report
