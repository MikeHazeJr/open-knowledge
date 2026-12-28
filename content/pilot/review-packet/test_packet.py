"""Compare the public planning index with the pinned authoring data and M7."""

import re
from collections import Counter
from copy import deepcopy
from unittest import TestCase

from authoring.editing import owners
from authoring.review import review_tasks
from content.pilot.checks.edition_inventory import rows, summary
from knowledge import bundle
from knowledge.formats import Invalid, encode
from knowledge.reader import Reader

from packet import INDEX, LOCALES, PILOT, START, index, plan


class ReviewPacket(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(PILOT)
        cls.snapshot = encode(cls.catalog)
        cls.packet = plan(cls.catalog)
        cls.targets = cls.packet["targets"]
        cls.text = INDEX.read_text(encoding="utf-8")

    def test_every_edition_and_depth_once(self):
        self.assertEqual(len(self.targets), 163)
        self.assertEqual(len(START), len(set(START)))
        for key in START:
            self.assertTrue(key.startswith("concept:"))
            self.assertEqual(self.targets[key]["risk"], "standard")
        original = owners(self.catalog)
        seen, levels = set(), set()
        for key, item in self.targets.items():
            self.assertEqual(set(item["editions"]), set(LOCALES))
            source = original[key]
            self.assertEqual(item["claims"], source.get("claims", []))
            self.assertEqual(item["levels"], [level["id"] for level in source.get("levels", [])])
            for lang, edition in item["editions"].items():
                owner = key if lang == source["sourceLocale"] else f"{key}@{lang}"
                self.assertEqual(edition["target"], owner)
                self.assertNotIn(owner, seen)
                seen.add(owner)
                self.assertEqual(edition["sourceRevision"], source["editorial"]["revision"])
                self.assertEqual(edition["revision"], original[owner]["editorial"]["revision"])
                self.assertEqual(edition["method"], original[owner].get("method", "original"))
                self.assertEqual(item["rights"], original[owner]["editorial"]["rights"])
                levels.update((key + "/" + level, lang) for level in item["levels"])
        self.assertEqual(seen, original.keys())
        pilot = list(rows(self.catalog))
        self.assertEqual(levels, {(r["target"], r["locale"]) for r in pilot if "/" in r["target"]})
        self.assertEqual(summary(pilot), dict(editionRows=514, depthRows=348, needsReview=514,
                                              rightsGap=514, stale=0, unknownRights=0, missing=0))

    def test_all_roles_and_criteria_without_decisions(self):
        expected = review_tasks(self.catalog, [])
        tasks = self.packet["checks"]
        self.assertEqual(len(tasks), 730)
        self.assertCountEqual(((t["check"], t["target"]) for t in tasks), expected.keys())
        self.assertEqual(Counter((t["check"], t["role"]) for t in tasks), {
            ("subject", "editor"): 306, ("subject", "specialist"): 20, ("language", "language"): 326,
            ("link", "editor"): 45, ("rights", "rights"): 32, ("moderation", "moderator"): 1,
        })
        for task in tasks:
            role, form = expected[task["check"], task["target"]]
            self.assertEqual(task["role"], role)
            self.assertEqual(task["criteria"], list(form["confirm"]))
            for key in ("locale", "revision", "sourceRevision", "digest", "method", "risk"):
                self.assertEqual(task.get(key), form.get(key))
        self.assertEqual(sum(t["risk"] == "safety" for t in self.targets.values()), 10)
        self.assertEqual(sum(t["risk"] == "medical" for t in self.targets.values()), 0)
        self.assertNotRegex(encode(self.packet).decode(), r'"(actor|basis|approval|decision|confirm|author)":')

    def test_locators_and_rights_preserve_distinct_uses(self):
        sources = self.packet["sources"]
        self.assertEqual(len(sources), 45)
        expected = [(e["from"], e["to"], e["stance"], e["locator"])
                    for e in self.catalog["links"] if e["type"] == "evidence"]
        actual = [(e["claim"], key, e["stance"], e["locator"])
                  for key, s in sources.items() for e in s["locators"]]
        self.assertCountEqual(actual, expected)
        self.assertEqual(Counter(x[2] for x in actual), {"supports": 59, "qualifies": 9})
        self.assertEqual(len(sources["source:esoil"]["locators"]), 3)
        rights = self.packet["rights"]
        self.assertEqual(rights["original"]["license"], "pending")
        self.assertEqual({s["locatorRights"] for s in sources.values()}, set(rights) - {"original"})
        self.assertEqual(sum(not r["terms"] for k, r in rights.items() if k != "original"), 18)
        records = owners(self.catalog)
        for key, row in sources.items():
            self.assertEqual(row["itemEvidence"], "missing")
            self.assertEqual(row["use"], "link-only")
            self.assertEqual(rights[row["locatorRights"]]["license"], "citation-only")
            for field in ("url", "checked", "locatorRights", "sourceLocale"):
                self.assertEqual(row[field], records[key][field])
            self.assertEqual(row["revision"], records[key]["editorial"]["revision"])
            for e in row["locators"]:
                self.assertEqual(e["revision"], records[e["claim"]]["editorial"]["revision"])

    def test_index_and_navigation(self):
        self.assertEqual(self.text, index(self.catalog, self.packet))
        self.assertCountEqual(re.findall(r"^\| (?:<a [^>]+></a>)?\[([^\]]+)\]", self.text, re.M), self.targets)
        anchors = re.findall(r'<a name="([^"]+)">', self.text)
        self.assertEqual(len(anchors), len(set(anchors)))
        self.assertEqual(set(anchors), set(re.findall(r"\]\(#([^)]+)\)", self.text)))
        self.assertEqual(self.text.count("[supports]("), 59)
        self.assertEqual(self.text.count("[qualifies]("), 9)
        for name in ("records", "rights", "translations", "links"):
            lines = (PILOT / f"{name}.json").read_text(encoding="utf-8").splitlines()
            for label, number in re.findall(r"\[([^\]]+)\]\(\.\./" + name + r"\.json#L(\d+)\)", self.text):
                pos = int(number)
                self.assertEqual(lines[pos - 1], "  {")
                if name in ("records", "rights") and not re.fullmatch(r"O\d+", label):
                    self.assertIn(f'"id": "{label}"', lines[pos])
                if name == "links":
                    self.assertIn(f'"stance": "{label}"', lines[pos + 3])

    def test_changed_material_stops_planning_and_draft_stays_private(self):
        changed = deepcopy(self.catalog)
        changed["links"][0]["why"]["en"] += " "
        with self.assertRaisesRegex(ValueError, "Pilot changed"):
            plan(changed)
        self.assertEqual(encode(self.catalog), self.snapshot)
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            Reader(self.catalog)
