"""Small boundary checks shared by the private workbench and the curator."""

import hashlib
import os
import re
from datetime import date, datetime, timezone
from pathlib import Path
from unicodedata import category, normalize
from urllib.parse import parse_qsl, urlsplit

from knowledge.formats import ROOT, decode, encode, has_text


class Refusal(ValueError):
    """Only constant, public-safe diagnostics belong here."""


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def shape(value, required, optional=()):
    """Reject unexpected workflow fields, including imported review flags."""
    require(type(value) is dict and set(required) <= value.keys() <= set(required) | set(optional),
            "Missing or unexpected fields. Check the local form.")


def visible(value):
    require(isinstance(value, str) and has_text(value)
            and not any(category(c) in {"Cc", "Cs"} for c in value),
            "Supply visible text without control characters.")
    return value


def identity(text):
    text = "".join(c for c in visible(text) if category(c) != "Cf")
    return " ".join(normalize("NFKC", text).casefold().split())


def day(value):
    require(isinstance(value, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", value),
            "Use a calendar date in YYYY-MM-DD form.")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise Refusal("Invalid calendar date.") from None


def today():
    return datetime.now(timezone.utc).date().isoformat()


def https(url):
    """Check a public citation's syntax offline. Never request a submitted URL."""
    visible(url)
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").encode("idna").decode("ascii")
        parameters = {key.strip().casefold().replace("-", "_")
                      for section in (parts.query, parts.fragment)
                      for key, _ in parse_qsl(section, keep_blank_values=True)}
        private = {"email", "access_token", "refresh_token", "auth", "api_key", "apikey",
                   "sig", "signature", "token", "password", "session", "sessionid",
                   "x_amz_credential", "x_amz_signature", "x_goog_signature"}
        valid = (url.startswith("https://") and not re.search(r"[\s\\]", url)
                 and not private.intersection(parameters)
                 and parts.username is None and parts.port in {None, 443}
                 and not parts.netloc.endswith(":") and "." in host
                 and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                         for label in host.split("."))
                 and not host.endswith((".local", ".localhost"))
                 and not host.split(".")[-1].isdigit()
                 and not any(category(c) == "Cf" for c in url))
    except (ValueError, UnicodeError):
        valid = False
    require(valid, "Use an HTTPS citation without credentials or an unusual host or port.")
    return parts


def fingerprint(data):
    """Pin a local change to exact canonical JSON. This does not authenticate anyone."""
    return hashlib.sha256(encode(data)).hexdigest()


def read_json(path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "Choose a regular local JSON file.")
    return decode(path.read_bytes())


def private_path(path):
    """Keep generated drafts, decisions and receipts out of the public checkout."""
    path = Path(path)
    require(not path.is_symlink() and not path.resolve().is_relative_to(ROOT),
            "Use a private path outside the repository.")
    return path


def write_new(path, data):
    path = private_path(path)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
