"""Private, target-specific human decisions. Never trust approval fields from a draft."""

import re
from copy import deepcopy

from knowledge import bundle
from knowledge.catalog import validate
from knowledge.reader import Reader

from . import components as supplements
from .common import day, fingerprint, identity, require, shape, today, visible
from .editing import check_links, duplicates, owners, revision, translation_queue
from .library import check_bindings
from .native import embedded_text, report

SUBJECT = {"standard": "editor", "safety": "specialist", "medical": "clinician"}
ROLES = {*SUBJECT.values(), "language", "rights", "author", "moderator", "owner"}


def roster(data):
    """The custodian supplies a trusted mapping of public aliases, never private credentials."""
    require(isinstance(data, dict) and data, "Expected a private list of authorized roles.")
    known = set()
    for name, member in data.items():
        require(re.fullmatch("[a-z][a-z0-9-]*", name), "Use stable role IDs.")
        shape(member, ["alias", "role", "through"], ["locales", "qualification"])
        day(member["through"])
        alias = identity(member["alias"])
        require(alias not in known and member["role"] in ROLES, "Unknown role or repeated public alias.")
        known.add(alias)
        if member["role"] in {*SUBJECT.values(), "language", "rights", "moderator"}:
            visible(member.get("qualification"))
        if member["role"] == "language":
            locales = member.get("locales")
            require(isinstance(locales, list) and locales and all(visible(x) for x in locales)
                    and len(locales) == len(set(locales)), "List exact authorized languages.")
        else:
            require("locales" not in member, "Only language reviewers receive a language list.")
    return data


def eligible(team, actor, when, roles):
    person = team.get(actor)
    require(person and person["role"] in roles and day(person["through"]) >= day(when),
            "Role missing, expired or insufficient for this operation.")
    return person


def review_tasks(catalog, bindings, components=()):
    """No affirmative defaults. A separate last check covers the assembled edition."""
    tasks = {}

    def add(axis, target, role, criteria, **pin):
        tasks[axis, target] = (role, {"check": axis, "target": target, **pin,
                                      "confirm": dict.fromkeys(criteria, False), "basis": ""})

    entries = owners(catalog)
    for key, item in entries.items():
        edit = item["editorial"]
        translated = "@" in key
        pin = {"revision": revision(item), "risk": edit["risk"],
               "locale": item["locale"] if translated else item["sourceLocale"],
               "method": item["method"] if translated else "original"}
        if translated:
            pin["sourceRevision"] = item["sourceRevision"]
        language = ["wording", "terminology", "unitsAndExamples", "anchorsAndAlternatives",
                    "nativeUseInContext", "equivalentContentAndMedia"]
        if pin["locale"] == "pt-BR":
            language.append("brazilianUsage")
        if pin["method"] in {"machine", "machine-assisted"}:
            language.append("comparedMachineTextWithOriginal")
        facts = ["scopeAndAccuracy", "evidenceAndConflicts", "riskAndAlternatives"]
        mixed = embedded_text(entries[key.split("@")[0]], pin["locale"])
        if mixed:
            pin["embeddedText"] = mixed
            language.append("embeddedNamesAndExpressions")
        linked = {p["id"]: fingerprint(p) for p in components if p["target"] == key.split("@")[0]}
        if linked:
            pin["components"] = linked
            language.append("controlsFeedbackAndAlternatives")
            facts.append("modelAndActivityOutcomes")
        add("language", key, "language", language, **pin)
        if edit["risk"] != "standard":
            facts.append("specialistScopeAndSafety")
        if key == "catalog":
            facts += ["selectionAndLinks", "duplicateFindings", "reviewRecord", "publicFields",
                      "nativeEditionsAndExternalAlternatives"]
        add("subject", key, SUBJECT[edit["risk"]], facts, **pin)
        if not translated and key.startswith("source:"):
            add("link", key, "editor", ["reachable", "exactEdition", "locators", "correctionsChecked"],
                revision=revision(item), checked=item["checked"], url=item["url"])
    for right in catalog["rights"]:
        criteria = ["authority", "scopeAndTerms", "attributionAndNotices", "compatibility"]
        linked = {p["id"]: fingerprint(p) for p in components
                  if any(e["rights"] == right["id"] for e in p["editions"].values())}
        if linked:
            criteria.append("completeComponentRights")
        add("rights", right["id"], "rights", criteria,
            rightType=right["use"], license=right["license"], digest=fingerprint(right), components=linked)
    for binding in bindings:
        item = binding["resource"]
        add("item", binding["source"], "rights",
            ["exactResource", "evidenceAndExceptions", "intendedUse", "creditAndCompatibility"],
            source=binding["source"], revision=binding["revision"], use=binding["use"],
            license=item["rights"]["license"], digest=fingerprint(binding))
    add("moderation", "catalog", "moderator",
        ["privacyAndConsent", "identityAndIndependence", "ageAndSafety", "biasAndAbuse",
         "originalityAndAssistance", "correctionHistory"], revision=revision(catalog))
    return tasks


class Review:
    """An immutable draft selection, with separate decisions for this round only."""

    def __init__(self, catalog, bindings, snapshot, team, when, components=None):
        self.catalog = catalog
        self.bindings = bindings
        self.components = [] if components is None else components
        supplements.check(catalog, self.components)
        self.snapshot = snapshot
        self.team = team
        self._pin = fingerprint([catalog, bindings, self.components, team])
        self.authors = {identity(row["editorial"]["author"]) for row in owners(catalog).values()}
        self.links = check_links(catalog, when)
        self.similar = duplicates(catalog)
        self.queue = translation_queue(catalog)
        self.holds = check_bindings(catalog, bindings, when)
        self.holds.extend(supplements.holds(self.components, catalog))
        # Reading, editing and provisional checks work on an ordinary v1 draft.
        # Final selection requires a deliberate use decision for every source.
        bound = {b["source"] for b in bindings}
        self.unbound = [link["source"] for link in self.links if link["source"] not in bound]
        if catalog["mode"] == "example":
            self.holds.append("An example cannot be approved.")
        for right in catalog["rights"]:
            if right["license"] == "pending":
                self.holds.append(f'{right["id"]} · permission pending')
        for item in self.queue:
            if item["stale"]:
                self.holds.append(f'{item["target"]} · refresh or omit stale text')
        self.tasks = review_tasks(catalog, bindings, self.components)
        assessment = report(catalog, bindings, self.components)
        self.fields_complete = assessment["fieldsComplete"]
        # Keep ordinary editorial review available even when the target reader
        # cannot build this selection. Never issue an unusable owner receipt.
        self.atlas_holds = [{"issue": "embedded-language", "target": row["target"], "locale": row["locale"]}
                            for row in assessment["items"] if row["embeddedText"]]
        if catalog["defaultLocale"] != "en":
            self.atlas_holds.append({"issue": "initial-language", "target": "catalog",
                                     "locale": catalog["defaultLocale"]})
        self.decisions = {}
        self.authorization = None
        self.state = "draft"

    def coverage(self):
        active = self.decisions if self.state in {"in-review", "approved", "authorized"} else {}
        return report(self.catalog, self.bindings, self.components, decisions=active, team=self.team, when=today())

    def _unchanged(self):
        require(self._pin == fingerprint([self.catalog, self.bindings, self.components, self.team]),
                "Material or roles changed outside the journal. Reopen the private selection.")

    def reviewer(self, actor, when, roles):
        member = eligible(self.team, actor, when, roles)
        require(identity(member["alias"]) not in self.authors,
                "Authors and translators cannot approve their own edition.")
        return member

    def worksheet(self, actor, when):
        self._unchanged()
        require(self.state == "in-review", "Submit the current draft before review.")
        member = self.reviewer(actor, when, ROLES - {"author", "owner"})
        pending = self.tasks.keys() - self.decisions.keys()
        checks = []
        for key, (role, task) in self.tasks.items():
            if key not in pending or role != member["role"]:
                continue
            if key == ("subject", "catalog") and (len(pending) > 1 or self.unbound or not self.fields_complete):
                continue
            if role == "language" and task["locale"] not in member["locales"]:
                continue
            checks.append(deepcopy(task))
        return {"snapshot": self.snapshot, "actor": actor, "checks": checks}

    def assess(self, actor, form, when):
        shape(form, ["snapshot", "actor", "checks"])
        require(not self.holds, "Resolve editorial holds before signing.")
        require(self.snapshot == form["snapshot"] and actor == form["actor"],
                "The form belongs to a different revision or reviewer.")
        available = {(x["check"], x["target"]): x for x in self.worksheet(actor, when)["checks"]}
        require(isinstance(form["checks"], list) and form["checks"], "No decisions submitted.")
        batch = {}
        for check in form["checks"]:
            require(isinstance(check, dict), "Invalid decision.")
            key = (check.get("check"), check.get("target"))
            template = available.pop(key, None)
            require(template, "Unknown, duplicate, out-of-order or unauthorized review.")
            basis = visible(check.get("basis"))
            template["basis"] = basis
            template["confirm"] = dict.fromkeys(template["confirm"], True)
            # Canonical comparison distinguishes True from 1 and binds source and method.
            require(fingerprint(check) == fingerprint(template),
                    "Every check must be explicitly affirmed for this exact target and revision.")
            batch[key] = {"actor": actor, "date": when, "basis": basis}
        result = self.decisions | batch
        if result.keys() == self.tasks.keys():
            self._approved(result, when)
            self.state = "approved"
        self.decisions = result

    def _approved(self, decisions, when):
        """Project only public-safe v1 fields. Detailed decisions stay outside the catalog."""
        self._unchanged()
        require(not self.unbound, "Attach exact item evidence for every selected source.")
        require(not self.holds and decisions.keys() == self.tasks.keys(), "Independent decisions missing.")
        for key, signature in decisions.items():
            self.reviewer(signature["actor"], when, {self.tasks[key][0]})
        coverage = report(self.catalog, self.bindings, self.components, decisions=decisions, team=self.team, when=when)
        require(coverage["nativeReviewsComplete"], "Complete native en and pt-BR editions and reviews first.")
        candidate = deepcopy(self.catalog)
        for target, row in owners(candidate).items():
            subject, language = (decisions[axis, target] for axis in ("subject", "language"))
            facts = self.team[subject["actor"]]
            words = self.team[language["actor"]]
            require(identity(facts["alias"]) != identity(words["alias"]),
                    "Independent subject and language decisions required.")
            locale = row.get("locale", row["sourceLocale"])
            row["editorial"].update(state="approved", approval={
                "revision": revision(row), "date": max(subject["date"], language["date"]),
                "reviewer": facts["alias"], "role": facts["role"], "basis": subject["basis"],
                "qualification": facts["qualification"],
                "languageQualification": f'{locale} · {words["alias"]} · {words["qualification"]}',
            })
        # Even after review the material stays in draft mode.
        validate(candidate)
        return candidate

    def receipt_form(self, actor, when):
        self.reviewer(actor, when, {"owner"})
        require(not self.components, "External components need a separate distribution contract.")
        require(not self.atlas_holds, "Resolve the Atlas build issues shown by status before distribution.")
        require(self.state == "approved", "Distribution requires a fully reviewed selection.")
        candidate = self._approved(self.decisions, when)
        return {"snapshot": self.snapshot, "catalogDigest": fingerprint({**candidate, "mode": "published"}),
                "actor": actor, "commit": "", "channel": "", "basis": "", "allowDistribution": False}

    def proof(self, actor, when):
        """Allow the owner to examine the v1 decisions without creating a guest bundle."""
        self.reviewer(actor, when, {"owner"})
        require(not self.components, "A v1 proof cannot carry external components.")
        require(self.state in {"approved", "authorized"}, "Complete independent review first.")
        return bundle.export(self._approved(self.decisions, when))

    def authorize(self, actor, form, when):
        expected = self.receipt_form(actor, when)
        shape(form, expected)
        require(re.fullmatch("[0-9a-f]{40}", visible(form["commit"])), "Record the exact reviewed commit.")
        for field in ("commit", "channel", "basis"):
            expected[field] = visible(form[field])
        expected["allowDistribution"] = True
        require(fingerprint(form) == fingerprint(expected),
                "Require an explicit owner decision for the exact reviewed bytes.")
        self.authorization = deepcopy(form)
        self.state = "authorized"

    def verify_authorization(self, when):
        """Local preflight only. Return a checksum, never a public file or an upload."""
        require(self.state == "authorized" and not self.components and not self.atlas_holds,
                "No current distribution decision.")
        receipt = self.authorization
        self.reviewer(receipt["actor"], when, {"owner"})
        approved = self._approved(self.decisions, when)
        approved["mode"] = "published"
        digest = fingerprint(approved)
        require(receipt["snapshot"] == self.snapshot and receipt["catalogDigest"] == digest
                and receipt["allowDistribution"] is True, "Owner decision no longer matches.")
        Reader(approved)
        bundle.export(approved)
        return digest
