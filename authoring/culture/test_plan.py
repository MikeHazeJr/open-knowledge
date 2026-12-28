"""Offline checks for the proposed shelf. No import, signing or distribution path."""

from copy import deepcopy
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from authoring.common import Refusal, day, fingerprint, https, read_json, require, shape, visible
from authoring.library import check_resource, exercise, shelf
from knowledge import bundle
from knowledge.formats import Invalid, ROOT
from knowledge.languages import lookup_key
from knowledge.reader import Reader
from offline.package import build as offline_build
from reader.__main__ import build as guest_build

SLATE = Path(__file__).with_name("slate.json")
LOCALES = ("en", "pt-BR")
# Pin the association between each work, particular edition and rights evidence.
# Recheck the institution's record before updating a pin. A match grants no rights.
PINS = {
    "work:shakespeare-first-folio": "f1a07c090a4ea0a8119cdcb606549cc73a396ce0e259faa067d2bfef0f43b1df",
    "work:beethoven-op10-3": "2f07172a53a4303d01fb5a89ffcd7450b022c75d6ebc368d4686089fa8425887",
    "work:beethoven-op31-2": "0e05090c9c12edfd3b4175ec53d84a68493a9a7b82d6932583cf60f11fddece8",
    "work:hokusai-kanagawa": "3047425c3bb678bb212dcd574a490cefe31af33f8e2a7c2aa436b99a0d3cb28d",
    "work:assis-historias-sem-data": "f38bb9af9c5c1bee1fad1c08ac7a910075a43fec8f7a2c1735765fc6c411a559",
}


def check_plan(plan):
    shape(plan, ["format", "base", "pilotDigest", "observed", "status", "use", "distribution",
                 "territories", "metadata", "files", "translations", "items"])
    require(plan["format"] == "open-knowledge.cultural-plan/1" and plan["observed"] == "2026-12-28",
            "Reconcile a new snapshot separately.")
    require((plan["status"], plan["use"], plan["distribution"]) == ("planned", "link-only", "blocked")
            and plan["files"] == plan["translations"] == [], "No release, files or translated works.")
    require(plan["territories"] == {"US": "pending", "BR": "pending", "other": "unassessed"}
            and plan["metadata"] == {"revision": 1, "method": "machine", "review": "pending",
                                     "rights": "pending"}, "No implied approval.")
    rows = plan["items"]
    require(len(rows) == len(PINS) and {i["work"] for i in rows} == PINS.keys(), "Check work identities.")
    for row in rows:
        shape(row, ["work", "kind", "creator", "died", "label", "edition", "evidence",
                    "alternativeNeeded", "connection"])
        shape(row["connection"], ["target", "why"])
        for field in (row["label"], row["alternativeNeeded"], row["connection"]["why"]):
            shape(field, LOCALES)
            for lang in LOCALES:
                visible(field[lang])
        ed, evidence = row["edition"], row["evidence"]
        for url in (ed["url"], evidence["record"], evidence["policy"]):
            parsed = https(url)
            require(not parsed.query and not parsed.fragment, "Use a stable record.")
        if row["kind"] == "score":
            # Year-only evidence. Use the latest possible day for the age screen.
            require(type(ed["year"]) is int and date(ed["year"] + 95, 12, 31) <= day(plan["observed"]),
                    "Needs an identified historical score at least 95 years old.")
        require(fingerprint([row["kind"], row["creator"], row["died"], ed, evidence])
                == PINS[row["work"]], "Recheck the work, edition and notice together.")


def citation(row, observed):
    """Exercise M7 on a record-page pointer only. No production item binding."""
    ed, note = row["edition"], row["evidence"]
    return check_resource({
        "kind": "page", "title": ed["title"], "edition": ed["issue"], "identifier": ed["identifier"],
        "publisher": ed["institution"], "locale": "en", "url": ed["url"], "credit": ed["credit"],
        "metadata": {"source": ed["url"], "license": "citation-only", "evidence": ed["url"]},
        "rights": {"license": "unknown", "evidence": note["record"], "locator": note["locator"],
                   "exceptions": note["limits"], "checked": observed},
    }, observed)


class CulturalPlan(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read_json(SLATE)
        cls.pilot = bundle.load(ROOT / "content" / "pilot")

    def test_separate_planning_snapshot(self):
        check_plan(self.plan)
        self.assertEqual(self.plan["base"], "bf81a67a046fba77447b00f21bbee65ffa8e65c8")
        self.assertEqual(self.plan["pilotDigest"], fingerprint(self.pilot))
        for key in ("id", "identifier", "url"):
            self.assertEqual(len({i["edition"][key] for i in self.plan["items"]}), 5)

    def test_no_catalog_guest_or_offline_export(self):
        with self.assertRaises(Invalid):
            bundle.load(SLATE)
        with self.assertRaises(Invalid):
            bundle.export(self.plan)
        with TemporaryDirectory() as folder:
            target = Path(folder) / "guest"
            with self.assertRaises(Invalid):
                guest_build(target, SLATE)
            self.assertFalse(target.exists())
        for preview in (True, False):
            with self.assertRaises(Invalid):
                offline_build(self.plan, preview=preview)

    def test_record_links_only(self):
        existing = {s["url"] for s in shelf(self.pilot)}
        for row in self.plan["items"]:
            self.assertNotIn(row["edition"]["url"], existing)
            report = exercise(citation(row, self.plan["observed"]))
            self.assertFalse(report["approved"])
            self.assertEqual(report["v1Policy"], {"link-only": "citation review", "reuse": "hold",
                                                  "redistribute": "hold", "remix": "hold"})

    def test_bilingual_pilot_destinations(self):
        reader = Reader(self.pilot, preview=True)
        for row in self.plan["items"]:
            path = row["connection"]["target"]
            for locale in LOCALES:
                page = reader.read(path, locale)
                self.assertEqual(page["target"], path)
                level, = page["levels"]
                self.assertEqual(level["lang"], locale)
                self.assertFalse(level["fallback"])
                if path.count("/") == 2:
                    self.assertIn(path, [run.get("returnTo") for run in level["body"] if isinstance(run, dict)])

    def test_discovery_examples(self):
        def matches(query, lang):
            def key(text):
                return lookup_key(text, lang, broad=True)

            return {r["work"] for r in self.plan["items"]
                    if any(key(query) in key(value) for value in (r["label"][lang], r["creator"],
                           r["edition"]["identifier"], r["edition"]["title"]))}

        self.assertEqual(matches("historias sem data", "pt-BR"), {"work:assis-historias-sem-data"})
        self.assertEqual(matches("primeiro folio", "pt-BR"), {"work:shakespeare-first-folio"})
        self.assertEqual(matches("JP1847", "en"), {"work:hokusai-kanagawa"})
        self.assertEqual(matches("Beethoven", "en"), {"work:beethoven-op10-3", "work:beethoven-op31-2"})

    def test_changed_evidence_or_scope_fails_closed(self):
        for path, value in (
            (("files",), ["facsimile"]), (("translations",), ["pt-BR"]),
            (("use",), "redistribute"), (("distribution",), "public"),
            (("territories", "BR"), "approved"), (("metadata", "review"), "approved"),
            (("items", 0, "alternativeNeeded", "pt-BR"), ""),
            (("items", 0, "evidence", "basis"), "CC0-1.0"),
            (("items", 1, "edition", "year"), 1932),
            (("items", 1, "evidence"), self.plan["items"][2]["evidence"]),
            (("items", 2, "kind"), "recording"),
            (("items", 3, "edition", "url"), "https://example.org/art?session=example"),
            (("items", 4, "approval"), True),
        ):
            with self.subTest(path=path), self.assertRaises(Refusal):
                changed = parent = deepcopy(self.plan)
                for part in path[:-1]:
                    parent = parent[part]
                parent[path[-1]] = value
                check_plan(changed)
