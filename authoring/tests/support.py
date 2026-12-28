"""All people, reviews, permissions and materials below exist only for disposable tests."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path

from knowledge.formats import decode, encode

from authoring.__main__ import main
from authoring.common import today
from authoring.journal import Journal


def team():
    names = ("author", "editor", "language", "rights", "moderator", "owner", "specialist", "clinician")
    roles = {name: {"alias": f"Test-only {name}", "role": name, "through": "2099-01-01"} for name in names}
    for name, role in roles.items():
        if name not in ("author", "owner"):
            role["qualification"] = "Fictitious test role"
    roles["language"]["locales"] = ["pt-BR", "en"]
    return roles


def entry(author="Test-only author"):
    return {"revision": 1, "author": author, "state": "draft", "risk": "standard", "rights": "local"}


def task_catalog():
    """Build a small v1 draft in memory, independent of the repository example."""
    def record(key, label, **fields):
        return {"id": key, "label": {"en": label}, "sourceLocale": "en",
                "summary": {"en": label + " (fictional)"}, "editorial": entry(), **fields}

    def term(key):
        return {"id": key, "label": {"en": "Test " + key}, "scope": {"en": "Test only"}}

    concept = record("concept:marker", "Marker", domains=["test"], lenses=["change"],
                     claims=["claim:marker"], aliases=["marker"],
                     levels=[{"id": "spot", "label": {"en": "Spot"}, "body": {"en": ["One mark."]}}])
    concept["label"]["pt-BR"] = "Marca fictícia"
    claim = record("claim:marker", "One mark", kind="observation", scope={"en": "Single test card"})
    source = record("source:card", "Card", publisher="Fictional desk", checked="2025-01-01",
                    url="https://example.org/card", locatorRights="citation")
    relation = ("hard-prerequisite", "soft-foundation", "application", "causes", "association", "evidence")
    return {
        "format": "open-knowledge.catalog/1", "mode": "draft", "access": "free-unconditional",
        "sourceLocale": "en", "defaultLocale": "en", "editorial": entry(),
        "locales": {"en": {"name": "English", "dir": "ltr"},
                    "pt-BR": {"name": "Português do Brasil", "dir": "ltr"}},
        "taxonomy": {"domains": [term("test")], "lenses": [term("change")],
                     "relations": {name: {"en": name} for name in relation}},
        "records": [source, claim, concept],
        "links": [{"from": "claim:marker", "to": "source:card", "type": "evidence",
                   "locator": "Test row 1", "why": {"en": "A fictional example."}, "stance": "supports"}],
        "translations": [{"target": "concept:marker", "locale": "pt-BR", "sourceLocale": "en",
                          "sourceRevision": 1, "method": "machine", "editorial": entry("Test translator")}],
        "rights": [{"id": "local", "use": "original", "license": "CC0-1.0",
                    "terms": "https://creativecommons.org/publicdomain/zero/1.0/",
                    "basis": "Fictional test permission only.", "credit": "Test authors"},
                   {"id": "citation", "use": "reference", "license": "citation-only",
                    "basis": "Pointers only.", "credit": "See test card."}],
    }


def save(path, data):
    path = Path(path)
    path.write_bytes(encode(data))
    return path


def card_binding():
    url = "https://example.org/card"
    work = {"kind": "chapter", "title": "Card", "edition": "Only test edition",
            "identifier": "Test work 01", "publisher": "Fictional desk", "locale": "en",
            "credit": "Fictional desk · Card",
            "url": url, "metadata": {"source": url, "license": "citation-only", "evidence": url},
            "rights": {"license": "CC-BY-4.0", "terms": "https://creativecommons.org/licenses/by/4.0/",
                       "checked": "2025-01-01", "evidence": url,
                       "locator": "Test notice 1", "exceptions": "Test-only basis."}}
    return {"source": "source:card", "revision": 1, "resource": work, "use": "link-only"}


def bilingual():
    """Complete field coverage for a tiny test catalog, without real approvals."""
    draft = task_catalog()
    titles = ("Ficha", "Uma marca", "Marca fictícia")
    for row, title in zip(draft["records"], titles, strict=True):
        row["label"]["pt-BR"] = title
        row["summary"]["pt-BR"] = "Exemplo fictício de teste."
    draft["records"][1]["scope"]["pt-BR"] = "Uma ficha de teste"
    level = draft["records"][2]["levels"][0]
    level["label"]["pt-BR"] = "Observar"
    level["body"]["pt-BR"] = ["Uma marca."]
    draft["links"][0]["why"]["pt-BR"] = "Um exemplo fictício."
    for group in ("domains", "lenses"):
        item = draft["taxonomy"][group][0]
        item["label"]["pt-BR"] = "Teste"
        item["scope"]["pt-BR"] = "Apenas para o teste."
    for value in draft["taxonomy"]["relations"].values():
        value["pt-BR"] = "Relação de teste"
    for target in ("catalog", "source:card", "claim:marker"):
        draft["translations"].append({**deepcopy(draft["translations"][0]), "target": target})
    return draft


def cli(*args, success=True):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main([str(arg) for arg in args])
    if success:
        if code or err.getvalue():
            raise AssertionError(f"{args[0]} failed with {err.getvalue()}")
        return decode(out.getvalue().encode())
    if code != 2 or out.getvalue() or not err.getvalue():
        raise AssertionError("Expected refusal with no output.")
    return err.getvalue()


def start(path, catalog=None, actors=None, refs=None):
    return Journal.create(path, catalog or task_catalog(), "author", actors or team(), refs)


def submit(journal):
    journal.append("submit", "author", {"snapshot": journal.current.snapshot})


def complete(form):
    """Simulate deliberate answers only inside these isolated tests."""
    result = deepcopy(form)
    for check in result["checks"]:
        check["basis"] = "Fictitious test decision"
        check["confirm"] = dict.fromkeys(check["confirm"], True)
    return result


def sign(journal, who):
    form = complete(journal.current.worksheet(who, today()))
    journal.append("assess", who, form)


def approve(journal):
    submit(journal)
    for actor in ("editor", "language", "rights", "moderator", "editor"):
        sign(journal, actor)


def authorize(journal):
    receipt = journal.current.receipt_form("owner", today())
    receipt.update(commit="a" * 40, channel="test-only", basis="Fictional test only", allowDistribution=True)
    journal.append("authorize", "owner", receipt)
