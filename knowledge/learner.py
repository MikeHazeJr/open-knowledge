"""Opt-in local data only. No catalog, identity, network or automatic disk access."""

from .formats import Invalid, check_instant, check_schema, decode, encode, has_text


def empty():
    return {
        "format": "open-knowledge.learner/1", "recordHistory": False,
        "visits": [], "bookmarks": [], "selfReports": [], "demonstrations": [],
    }


def validate(state):
    check_schema("learner", state)
    for key in ("visits", "selfReports", "demonstrations"):
        for event in state[key]:
            check_instant(event["at"])
            for field in ("reflection", "criterion", "evidence"):
                if field in event and not has_text(event[field]):
                    raise Invalid("invalid private text")
    # Refuse invalid Unicode instead of silently replacing it on export.
    try:
        encode(state)
    except UnicodeError:
        raise Invalid("invalid private text") from None


def restore(raw: bytes):
    """Validate an entire private snapshot before the caller replaces local data."""
    try:
        state = decode(raw)
        validate(state)
    except (ValueError, RecursionError):
        raise Invalid("invalid private state") from None
    return state


def export(state) -> bytes:
    validate(state)
    return encode(state)


def visit(state, target, at):
    """Return a new snapshot. Recording exposure never adds a self-report or evidence."""
    validate(state)
    if not state["recordHistory"]:
        return state
    updated = {**state, "visits": [*state["visits"], {"target": target, "at": at}]}
    validate(updated)
    return updated


def find(state, query=""):
    """Search by canonical reference. Newest recorded event first, even after a clock change."""
    validate(state)
    return [v.copy() for v in reversed(state["visits"]) if query.casefold() in v["target"]]


def resume(state, query=""):
    matches = find(state, query)
    return matches[0]["target"] if matches else None


def forget(state, target=None):
    """Forget visits to a record (or subtree), or all visits. Keep intentional work."""
    validate(state)
    kept = [] if target is None else [
        v for v in state["visits"]
        if v["target"] != target and not v["target"].startswith(target + "/")
    ]
    return {**state, "visits": kept}
