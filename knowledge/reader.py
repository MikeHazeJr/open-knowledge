"""Guest resolution. A reader needs one complete catalog and no learner state."""

from collections import defaultdict
from copy import deepcopy

from .catalog import validate
from .formats import Invalid
from .languages import Languages, lookup_key


class Reader:
    """Resolve stable ID[/level[/anchor]] fragments, never display text."""

    def __init__(self, package, *, preview=False):
        validate(package)
        if package["mode"] != "published" and not preview:
            raise Invalid("unpublished catalog: use explicit preview for editorial inspection")
        package = deepcopy(package)
        self.mode = package["mode"]
        self.default = package["defaultLocale"]
        self._languages = Languages(package)
        self._records = {}
        self._names = {}
        self._taxa = {
            group: {d["id"]: d["label"] for d in package["taxonomy"][group]}
            for group in ("domains", "lenses")
        }
        self._relations = package["taxonomy"]["relations"]
        self._links = package["links"]
        for record in package["records"]:
            key = record["id"]
            self._records[key] = record
            self._names[key] = key
            for alias in record.get("aliases", []):
                self._names[alias] = key

    def _title(self, record, locale):
        key = record["id"]
        result = {"id": key, "label": self._languages.text(key, record["label"], locale)}
        for group, labels in self._taxa.items():
            result[group] = [
                {"id": term, **self._languages.text("catalog", labels[term], locale)}
                for term in record.get(group, [])
            ]
        return result

    def _terms(self, record, locale):
        if "vocabulary" not in record:
            return []
        meta, terms = self._languages.select(record["id"], record["vocabulary"], locale)
        return [{**meta, "text": term} for term in terms or []]

    def meanings(self, word, locale=None):
        """Locale-aware label and synonym matches in catalog order, with domain context."""
        exact, secondary = [], []
        for row in self._records.values():
            label = self._languages.text(row["id"], row["label"], locale)
            alternative = None
            for field in [label, *self._terms(row, locale)]:
                lang = field["lang"]
                query = lookup_key(word, lang)
                if lookup_key(field["text"], lang) == query:
                    exact.append({**self._title(row, locale), "match": field, "matchType": "exact"})
                    break
                if (lang == "pt-BR" and query == lookup_key(word, lang, broad=True)
                        and query == lookup_key(field["text"], lang, broad=True)):
                    alternative = field
            else:
                if alternative:
                    secondary.append({
                        **self._title(row, locale), "match": alternative, "matchType": "accent-insensitive",
                    })
        return exact or secondary

    def _level(self, parent, level, locale):
        path = parent + "/" + level["id"]
        meta, runs = self._languages.select(parent, level["body"], locale)
        body = []
        for run in runs:
            if isinstance(run, str) or "target" not in run:
                body.append(run)
            else:
                concept = self._records[run["target"]]
                body.append({
                    **self._title(concept, locale),
                    "text": run["text"],
                    "definition": self._languages.text(concept["id"], concept["summary"], locale),
                    "target": concept["id"] + "/" + run["level"],
                    "returnTo": path + "/" + run["anchor"],
                })
        # Multiple occurrences may point at one deeper explanation. Both the
        # disclosure and its return link need distinguishable, localized context.
        groups = defaultdict(list)
        for position, part in enumerate(body):
            if isinstance(part, dict) and "returnTo" in part:
                groups[part["target"]].append(position)
        for positions in groups.values():
            if len(positions) < 2:
                continue
            for count, index in enumerate(positions, start=1):
                before = runs[index - 1] if index else ""
                after = runs[index + 1] if index + 1 < len(runs) else ""
                body[index]["occurrence"] = {
                    "number": count, "total": len(positions),
                    "before": before[-40:] if isinstance(before, str) else "",
                    "after": after[:40] if isinstance(after, str) else "",
                }
        return {
            "target": path, "label": self._languages.text(parent, level["label"], locale),
            **meta, "body": body,
        }

    def _details(self, record, locale):
        key = record["id"]
        result = deepcopy({
            k: v for k, v in record.items()
            if k not in {"id", "label", "summary", "domains", "lenses", "levels", "vocabulary"}
        })
        text = self._languages.text
        for field in ("scope", "criterion"):
            if field in result:
                result[field] = text(key, result[field], locale)
        if "hints" in result:
            result["hints"] = [text(key, hint, locale) for hint in result["hints"]]
        rep = result.get("representation", {})
        if rep.get("kind") == "table":
            rep["caption"] = text(key, rep["caption"], locale)
            rep["columns"] = [text(key, col, locale) for col in rep["columns"]]
        return result

    def _edge(self, edge, locale):
        return {
            **edge,
            "label": self._languages.text("catalog", self._relations[edge["type"]], locale),
            "why": self._languages.text("catalog", edge["why"], locale),
        }

    def read(self, target, locale=None):
        """Return all levels or a requested one, including inline meanings and return links."""
        name, *tail = target.removeprefix("#").split("/")
        key = self._names.get(name)
        if key is None or len(tail) > 2:
            raise Invalid(f"unknown target: {target}")
        record = self._records[key]
        path = "/".join([key, *tail])
        levels = [
            self._level(key, level, locale) for level in record.get("levels", [])
            if not tail or level["id"] == tail[0]
        ]
        if tail and not levels:
            raise Invalid(f"unknown depth: {target}")
        if len(tail) == 2 and not any(
            isinstance(run, dict) and run.get("returnTo") == path for run in levels[0]["body"]
        ):
            raise Invalid(f"unknown anchor: {target}")
        return {
            "mode": self.mode, "target": path, **self._title(record, locale),
            "summary": self._languages.text(key, record["summary"], locale),
            "vocabulary": self._terms(record, locale),
            "levels": levels,
            "details": self._details(record, locale),
            "links": [self._edge(edge, locale) for edge in self._links if key in (edge["from"], edge["to"])],
        }

    def neighborhood(self, target, locale=None, *, offset=0, limit=8):
        """A single page of connected records for a graph or equivalent ordered list."""
        if type(offset) is not int or offset < 0 or type(limit) is not int or limit < 1:
            raise Invalid("expected nonnegative offset and positive limit")
        page = self.read(target, locale)
        key = page["id"]
        links = page["links"]
        items = []
        for edge in links[offset:offset + limit]:
            incoming = edge["to"] == key
            other = edge["from"] if incoming else edge["to"]
            relative = "incoming" if incoming else "outgoing"
            items.append({
                "record": self._title(self._records[other], locale),
                "direction": "symmetric" if edge["type"] == "association" else relative,
                "link": edge,
            })
        end = offset + len(items)
        return {
            "target": page["target"], "center": self._title(self._records[key], locale),
            "items": items, "total": len(links), "nextOffset": end if end < len(links) else None,
        }
