"""Originals, partial translations and field-by-field fallback. No system locale."""

from copy import deepcopy
from unicodedata import combining, normalize

from .formats import Invalid


def _fields(owner, target):
    """Enumerate translatable maps explicitly, keeping language keys opaque."""
    if target == "catalog":
        taxonomy = owner["taxonomy"]
        for group in ("domains", "lenses"):
            for term in taxonomy[group]:
                yield "label", term["label"]
                yield "scope", term["scope"]
        for kind in sorted(taxonomy["relations"]):
            yield "relation", taxonomy["relations"][kind]
        for edge in owner["links"]:
            yield "why", edge["why"]
    else:
        for name in ("label", "summary", "scope", "criterion", "vocabulary"):
            if name in owner:
                yield name, owner[name]
        for level in owner.get("levels", []):
            yield "label", level["label"]
            yield "body", level["body"]
        for hint in owner.get("hints", []):
            yield "hint", hint
        rep = owner.get("representation", {})
        if rep.get("kind") == "table":
            yield "caption", rep["caption"]
            for column in rep["columns"]:
                yield "column", column


def check_languages(package, records):
    locales = package["locales"]
    if package["defaultLocale"] not in locales:
        raise Invalid("undeclared default language")
    for lang in locales:
        variants = [v for v in lang.split("-")[1:] if len(v) >= 5 or v[0].isdigit() and len(v) == 4]
        if len(variants) != len(set(variants)):
            raise Invalid(f"repeated language variant in {lang}")

    owners = {"catalog": package, **records}
    expected = set()
    for target, owner in owners.items():
        original = owner["sourceLocale"]
        for field, values in _fields(owner, target):
            # Synonyms are optional and need not have an original-language equivalent.
            if field != "vocabulary" and original not in values:
                raise Invalid(f"{target}.{field}: missing source language {original}")
            for lang in values:
                if lang not in locales:
                    raise Invalid(f"{target}.{field}: undeclared language {lang}")
                if lang != original:
                    expected.add((target, lang))
    seen = set()
    for item in package["translations"]:
        target, lang = key = item["target"], item["locale"]
        where = f"{target} translation {lang}"
        if key in seen:
            raise Invalid(f"{where}: duplicate translation")
        if key not in expected:
            raise Invalid(f"{where}: no corresponding translated text")
        seen.add(key)
        owner = owners[target]
        if item["sourceLocale"] != owner["sourceLocale"]:
            raise Invalid(f"{where}: incorrect source language")
        revision = item["sourceRevision"]
        if not isinstance(revision, int):
            raise Invalid(f"{where}: invalid source revision")
    if expected - seen:
        target, lang = min(expected - seen)
        raise Invalid(f"{target}: missing translation provenance for {lang}")


def lookup_key(word, locale, *, broad=False):
    """Normalize only search copies. Brazilian Portuguese accepts unaccented input."""
    word = normalize("NFC", word.strip())
    if locale.split("-")[0].lower() in {"tr", "az"}:
        word = word.replace("I", "ı").replace("İ", "i")
    if broad and locale.lower() == "pt-br":
        word = "".join(c for c in normalize("NFD", word) if not combining(c))
    return normalize("NFC", word.casefold())


class Languages:
    """Resolve fields for a validated, fixed revision of a catalog."""

    def __init__(self, package):
        self.default = package["defaultLocale"]
        self.locales = package["locales"]
        self._tags = {tag.lower(): tag for tag in self.locales}
        self._owners = {"catalog": package, **{r["id"]: r for r in package["records"]}}
        self._translations = {(t["target"], t["locale"]): t for t in package["translations"]}

    def select(self, target, values, locale):
        """Try the requested tag and parents, configured default, then original."""
        owner = self._owners[target]
        original = owner["sourceLocale"]
        current = owner["editorial"]["revision"]
        requested = locale or self.default
        candidate = requested.lower()
        candidates = []
        while candidate:
            candidates.append(self._tags.get(candidate))
            candidate = candidate.rpartition("-")[0]
        for lang in [*candidates, self.default]:
            if lang in values:
                if lang == original:
                    break
                item = self._translations[target, lang]
                if item["sourceRevision"] == current and item["editorial"]["state"] != "withdrawn":
                    break
        else:
            lang = original

        translated = lang != original
        entry = self._translations[target, lang] if translated else owner
        meta = {
            "requested": requested,
            "lang": lang,
            "dir": self.locales[lang]["dir"],
            "fallback": lang.lower() != requested.lower(),
            "sourceLocale": original,
            "sourceRevision": current,
            "method": entry["method"] if translated else "original",
            "review": entry["editorial"]["state"],
            "revision": entry["editorial"]["revision"],
        }
        return meta, deepcopy(values.get(lang))

    def text(self, target, values, locale):
        meta, value = self.select(target, values, locale)
        return {**meta, "text": value}
