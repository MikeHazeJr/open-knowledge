"""Private event history. Replay decisions instead of trusting a saved workflow state."""

import os
import tempfile
from uuid import uuid4
from copy import deepcopy
from pathlib import Path

from knowledge import revisions
from knowledge.catalog import validate
from knowledge.formats import encode

from .common import Refusal, day, fingerprint, private_path, read_json, require, shape, today, visible
from .editing import compare_edit, draft_only, owners, revision
from .review import ROLES, Review, eligible, roster

LOCAL = {"local": {"alias": "Local draft operator", "role": "author", "through": "9999-12-31"}}
ISSUES = {"evidence", "rights", "safety", "language", "links", "privacy", "other"}


def _material(catalog, references, components, target):
    """Changing author, risk or workflow numbers cannot lift a hold by itself."""
    rows = owners(catalog)
    if target not in rows:
        return None
    versions = revisions._versions(catalog)
    row = rows[target]

    def substance(key):
        value = versions[key][0]
        if "@" in key:
            return value[0]  # Translated strings, independent of method and source revision.
        return {k: v for k, v in value.items() if k != "editorial"}

    content = {key: substance(key) for key in versions} if target == "catalog" else substance(target)
    rights = {row["editorial"]["rights"], row.get("locatorRights")}
    evidence = [{k: v for k, v in b.items() if k != "revision"}
                for b in references if target == "catalog" or b["source"] == target]
    parts = [p for p in components if target == "catalog" or p["target"] == target.split("@")[0]]
    return fingerprint([content, [r for r in catalog["rights"] if r["id"] in rights], evidence, parts])


class Journal:
    """Read/write access is reserved to a trusted offline custodian. No network users."""

    def __init__(self, path):
        self.path = private_path(path)
        self.head = None
        self.last_day = None
        self.events = []
        self.versions = {}
        self.withdrawals = []
        self.maxima = {}
        self.team = {}
        self.current = None

    @classmethod
    def create(cls, path, catalog, actor="local", team=None, references=None):
        journal = cls(path)
        data = {"journal": uuid4().hex, "catalog": catalog, "team": LOCAL if team is None else team,
                "references": [] if references is None else references}
        journal.append("start", actor, data)
        return journal

    @classmethod
    def open(cls, path, *, expected=None):
        result = cls(path)
        require(result.path.is_dir() and result.path.stat().st_mode & 0o077 == 0,
                "Choose a private work directory accessible only to its custodian.")
        for path in sorted(result.path.glob("*.json")):
            require(path.name == result._next() and path.stat().st_mode & 0o077 == 0,
                    "Missing, unexpected or exposed journal entry.")
            record = read_json(path)
            shape(record, ["event", "digest"])
            require(fingerprint(record["event"]) == record["digest"], "Journal entry changed.")
            result._apply(record["event"], record["digest"])
        require(result.current and (expected is None or result.head == expected),
                "Empty journal or history differs from the expected head.")
        return result

    def _next(self):
        return f"{len(self.events) + 1:08d}.json"

    def append(self, action, actor, data):
        """Validate atomically, then install exactly one new entry without overwriting a rival."""
        event = {"version": 1, "action": action, "date": today(), "actor": actor, "previous": self.head,
                 "data": deepcopy(data)}
        digest = fingerprint(event)
        trial = deepcopy(self)
        trial._apply(event, digest)
        if not self.events:
            self.path.mkdir(mode=0o700)
        with tempfile.NamedTemporaryFile(dir=self.path, prefix=".pending-") as stream:
            stream.write(encode({"event": event, "digest": digest}))
            stream.flush()
            os.fsync(stream.fileno())
            try:
                os.link(stream.name, self.path / self._next())
            except FileExistsError:
                raise Refusal("The journal changed. Reopen it before proceeding.") from None
        self.__dict__.update(trial.__dict__)

    def _apply(self, event, digest):
        shape(event, ["version", "action", "date", "actor", "previous", "data"])
        require(type(event["version"]) is int and event["version"] == 1, "Unknown private journal version.")
        action, who, when, data = (event[k] for k in ("action", "actor", "date", "data"))
        require(event["previous"] == self.head and day(self.last_day or when) <= day(when) <= day(today()),
                "Journal order or date mismatch.")
        require((action == "start") == (not self.events), "Invalid journal start.")
        current = self.current
        if action == "start":
            shape(data, ["journal", "catalog", "team", "references"])
            visible(data["journal"])
            self.team = roster(data["team"])
            eligible(self.team, who, when, {"author"})
            validate(data["catalog"])
            draft_only(data["catalog"])
            self._select(digest, data["catalog"], data["references"], [], when, None)
        elif action in {"edit", "restore"}:
            eligible(self.team, who, when, {"author"})
            require(data.get("snapshot") == current.snapshot, "The draft has changed. Check out a fresh copy.")
            visible(data.get("reason"))
            restoring = action == "restore"
            if restoring:
                shape(data, ["snapshot", "reason", "version"])
                version = data["version"]
                require(type(version) is int and version in self.versions
                        and not any(w["version"] == version for w in self.withdrawals),
                        "Choose a prior version that has not been withdrawn.")
                selected = self.versions[version]
                proposed = selected["catalog"]
                references = deepcopy(selected["references"])
                components = deepcopy(selected["components"])
            else:
                shape(data, ["snapshot", "reason", "catalog", "references", "components"])
                proposed, references = data["catalog"], data["references"]
                components = data["components"]
                require(isinstance(components, list), "Expected a list of private components.")
            catalog, impact = compare_edit(current.catalog, proposed, self.maxima, restoring=restoring)
            if restoring:
                rows = owners(catalog)
                for binding in references:
                    binding["revision"] = revision(rows[binding["source"]])
            require(catalog != current.catalog or references != current.bindings or components != current.components,
                    "Change material before starting a new review.")
            if current.state == "changes-requested":
                issue = next(e["data"] for e in reversed(self.events) if e["action"] == "request")
                target = issue["target"]
                require(target in impact["changed"] or target in impact["reviewImpact"]
                        or _material(catalog, references, components, target)
                        != _material(current.catalog, current.bindings, current.components, target),
                        "Address the requested target or its dependencies before resubmitting.")
            self._select(digest, catalog, references, components, when, impact)
        elif action == "submit":
            eligible(self.team, who, when, {"author"})
            shape(data, ["snapshot"])
            require(current.state == "draft" and current.snapshot == data["snapshot"],
                    "Only the current draft can enter review.")
            current.state = "in-review"
        elif action == "assess":
            current.assess(who, data, when)
        elif action == "request":
            current.reviewer(who, when, ROLES - {"author", "owner"})
            shape(data, ["snapshot", "target", "revision", "category", "basis"])
            require(current.state in {"in-review", "approved"} and data["snapshot"] == current.snapshot,
                    "Request changes on a current submission.")
            self._issue(current.catalog, data)
            visible(data["basis"])
            current.state = "changes-requested"
        elif action == "withdraw":
            eligible(self.team, who, when, {"moderator", "owner"})
            self._withdraw(data)
        elif action == "authorize":
            current.authorize(who, data, when)
        else:
            require(False, "Unknown journal action.")
        self.last_day = when
        self.head = digest
        self.events.append(event)

    def _select(self, digest, catalog, references, components, when, impact):
        review = Review(catalog, references, digest, self.team, when, components)
        for incident in self.withdrawals:
            target = incident["target"]
            require(_material(catalog, references, components, target) != incident["material"],
                    "Correct or omit withdrawn material before a new review.")
        self.current = review
        for key, item in owners(catalog).items():
            self.maxima[key] = max(self.maxima.get(key, 0), revision(item))
        self.versions[len(self.versions) + 1] = {
            "snapshot": digest, "catalog": catalog, "references": references,
            "components": components, "impact": impact,
        }

    @staticmethod
    def _issue(catalog, data):
        entry = owners(catalog).get(data["target"])
        require(entry and type(data["revision"]) is int and data["revision"] == revision(entry)
                and data["category"] in ISSUES, "Name the exact affected revision and issue category.")

    def _withdraw(self, data):
        shape(data, ["version", "target", "revision", "category", "notice", "replacement"])
        version, target = data["version"], data["target"]
        require(type(version) is int and version in self.versions, "Unknown affected version.")
        selected = self.versions[version]
        self._issue(selected["catalog"], data)
        visible(data["notice"])
        replacement = data["replacement"]
        if replacement is not None:
            require(replacement != target.split("@")[0]
                    and replacement in {r["id"] for r in self.current.catalog["records"]},
                    "Choose a different canonical replacement or leave it null.")
        signature = _material(selected["catalog"], selected["references"], selected["components"], target)
        self.withdrawals.append({**data, "material": signature})
        if signature == _material(self.current.catalog, self.current.bindings, self.current.components, target):
            self.current.state = "withdrawn"

    def checkout(self):
        """Only unapproved v1 material and the local library. Never export the roster or log."""
        return deepcopy({"snapshot": self.current.snapshot, "reason": "",
                         "catalog": self.current.catalog, "references": self.current.bindings,
                         "components": self.current.components})

    def summary(self):
        current = self.current
        coverage = current.coverage()
        return {
            "version": len(self.versions), "head": self.head, "snapshot": current.snapshot,
            "state": current.state, "holds": current.holds,
            "sourcesAwaitingEvidence": current.unbound,
            "requiresComponentContract": bool(current.components),
            "atlasHolds": current.atlas_holds,
            "decided": len(current.decisions), "required": len(current.tasks),
            "impact": self.versions[len(self.versions)]["impact"],
            "withdrawals": len(self.withdrawals),
            "languageGate": {k: v for k, v in coverage.items() if k != "items"},
        }
