"""Offline UI dictionaries. Content localization stays in knowledge.languages."""

from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from knowledge.formats import Invalid, decode, has_text


# No caller-supplied tag becomes a filename. A new UI edition needs QA and review.
DIRECTIONS = {"en": "ltr", "pt-BR": "ltr", "ar": "rtl", "es": "ltr"}
# UI fixtures exercise more languages than the launch commitment.
LAUNCH = ("en", "pt-BR")


@dataclass(frozen=True)
class Controls:
    lang: str
    direction: str
    fallback: bool
    labels: Mapping[str, str]

    def count(self, value):
        """Whole counts for the four static UI drafts. Never format identifiers or cells."""
        if type(value) is not int or value < 0:
            raise Invalid("expected a nonnegative integer count")
        if self.lang == "es" and value < 10000:
            return str(value)
        grouped = format(value, ",d")
        return grouped.replace(",", ".") if self.lang in {"pt-BR", "es"} else grouped


def dictionaries():
    """Fail the build on hidden omissions, duplicate JSON keys or invisible labels."""
    tables = {}
    for tag in DIRECTIONS:
        path = Path(__file__).with_name(tag + ".json")
        values = decode(path.read_bytes())
        if not isinstance(values, dict) or not values:
            raise Invalid(f"empty UI dictionary for {tag}")
        if tag != "en" and values.keys() != tables["en"].keys():
            raise Invalid(f"UI keys differ for {tag}")
        for key, value in values.items():
            if not isinstance(value, str) or not has_text(value) or value != value.strip():
                raise Invalid(f"invalid UI label for {tag} {key}")
        tables[tag] = MappingProxyType(values)
    return tables


def controls(locale, tables=None):
    """Case-insensitive lookup with the same parent order as v1. UI defaults to English."""
    tables = tables if tables is not None else dictionaries()
    requested = (locale or "en").lower()
    tags = {key.lower(): key for key in tables}
    candidate = requested
    while candidate and candidate not in tags:
        candidate = candidate.rpartition("-")[0]
    lang = tags.get(candidate, "en")
    return Controls(lang, DIRECTIONS[lang], lang.lower() != requested, tables[lang])
