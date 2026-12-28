"""Strict UTF-8 JSON and locally pinned schema contracts. No remote resolution."""

import json
from datetime import datetime
from functools import cache
from pathlib import Path
from unicodedata import category

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


class Invalid(ValueError):
    """Input violates a portable format."""


def has_text(value):
    """A visible base, punctuation or symbol. Keep all original Unicode text."""
    return any(category(c)[0] in "LNPS" and c not in "\u115f\u1160\u2800\u3164\uffa0" for c in value)


def _mapping(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise Invalid(f"duplicate JSON key: {key}")
        data[key] = value
    return data


def _bad_number(token):
    raise Invalid("only integer revision numbers are allowed")


def decode(raw: bytes):
    """Reject duplicate keys, floating-point values and nonstandard JSON numbers."""
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=_mapping,
        parse_float=_bad_number, parse_constant=_bad_number,
    )


def encode(data, *, pretty=False):
    """Canonical project encoding. Never sort arrays or normalize authored text."""
    text = json.dumps(
        data, ensure_ascii=False, allow_nan=False, sort_keys=True,
        indent=2 if pretty else None, separators=None if pretty else (",", ":"),
    )
    return (text + "\n").encode("utf-8")


@cache
def validator(name):
    schema = decode((ROOT / "schemas" / f"{name}.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def check_schema(name, data):
    error = next(validator(name).iter_errors(data), None)
    if error:
        # Never interpolate private field contents in diagnostics.
        if name == "learner":
            raise Invalid(f"invalid private state ({error.validator})")
        raise Invalid(f"{error.json_path}: {error.message}")


def check_instant(value):
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise Invalid("invalid private event date") from None
