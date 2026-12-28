"""Resolve both ends of proposals only in a validated, temporary v1 draft."""

from copy import deepcopy
from importlib import import_module
from unittest import TestCase

from accessibility.publication import catalog_checks
from content.pilot.checks.coverage_proposal import propose
from knowledge import bundle, inventory, revisions
from knowledge.formats import Invalid
from knowledge.reader import Reader

reconcile = import_module("content.starter.math-physical-theory.checks.reconcile")


class Reconciliation(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = bundle.load(reconcile.PILOT)
        cls.slice = bundle.load(reconcile.STARTER)
        cls.trial = reconcile.combine(cls.base, cls.slice)
        cls.reader = Reader(cls.trial, preview=True)

    def test_new_names_are_disjoint_with_the_pilot_and_example(self):
        def identities(package):
            result = {r["id"] for r in package["records"]}
            result.update(r["id"] for r in package["rights"])
            result.update(a for r in package["records"] for a in r.get("aliases", []))
            return result

        names = identities(self.slice)
        self.assertTrue(all(name.split(":")[-1].startswith("mpt-") for name in names))
        urls = {r["url"] for r in self.slice["records"] if "url" in r}
        for other in (self.base, bundle.load()):
            self.assertFalse(names & identities(other))
            self.assertFalse(urls & {r["url"] for r in other["records"] if "url" in r})
        self.assertTrue(all(edge not in self.slice["links"] for edge in reconcile.associations()))

    def test_existing_records_and_rights_survive_intact(self):
        self.assertEqual(self.trial["mode"], "draft")
        assembly = next(t for t in self.trial["translations"] if t["target"] == "catalog")
        self.assertEqual(self.trial["editorial"]["revision"], 7)
        self.assertEqual((assembly["locale"], assembly["sourceRevision"],
                          assembly["editorial"]["revision"]), ("pt-BR", 7, 5))
        for part in ("records", "rights", "links"):
            count = len(self.base[part])
            self.assertEqual(self.trial[part][:count], self.base[part])
            self.assertEqual(self.trial[part][count:count + len(self.slice[part])], self.slice[part])
        applied = [t for t in self.trial["translations"] if t["target"] != "catalog"]
        self.assertEqual(applied, [t for p in (self.base, self.slice) for t in p["translations"]
                                   if t["target"] != "catalog"])
        difference = revisions.compare(self.base, self.trial)
        self.assertFalse(difference["reviewImpact"])
        self.assertTrue(all(k in ("catalog", "catalog@pt-BR") or ":mpt-" in k
                            for k in difference["changed"]))
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(self.trial)
        checks = catalog_checks(self.trial)
        self.assertFalse(checks["catalogReadyForRenderedChecks"])
        self.assertEqual(set(checks["rightsPending"]), {"original", "mpt-original"})
        for lang, audit in checks["languages"].items():
            self.assertFalse(audit["missing"] or audit["unavailable"] or audit["checkEmbeddedText"], lang)
            self.assertEqual(len(audit["needsLanguageReview"]), len(self.trial["records"]) + 1)

    def test_each_proposal_is_an_explained_two_way_detour(self):
        proposals = reconcile.associations()
        self.assertEqual(len(proposals), 14)
        bars = {e["to"] for e in proposals if e["from"] == "question:mpt-bars"}
        self.assertTrue({"learning-object:stage-data", "question:more-mass"}.issubset(bars))
        for edge in proposals:
            for start, other in (("from", "to"), ("to", "from")):
                for lang in self.trial["locales"]:
                    page = self.reader.neighborhood(edge[start], lang, limit=len(self.trial["links"]))
                    pair = [r for r in page["items"] if r["record"]["id"] == edge[other]]
                    self.assertEqual(len(pair), 1)
                    found, = pair
                    self.assertEqual(found["direction"], "symmetric")
                    self.assertEqual(found["link"]["why"]["text"], edge["why"][lang])
                    self.assertFalse(found["link"]["why"]["fallback"])
                    self.assertEqual(found["record"]["label"]["lang"], lang)

    def test_no_plan_replacement_no_milestone_credit(self):
        shared = inventory.load()
        previous = propose(shared, self.base)
        plan = reconcile.proposed_plan(self.base, self.slice)
        self.assertEqual(plan["evidence"][:len(previous["evidence"])], previous["evidence"])
        model = [e for e in plan["evidence"] if e["target"] == "concept:mpt-model/deeper"]
        self.assertCountEqual([(e["locale"], e["revision"], e.get("translationRevision")) for e in model],
                              [("en", 1, None), ("pt-BR", 1, 2)])
        self.assertEqual(shared, inventory.load())
        trial = inventory.report(plan, self.trial)
        added = [slot for c in trial["clusters"] for slot in c["slots"]
                 if ":mpt-" in slot.get("target", "")]
        self.assertEqual(len(added), 2 * len(reconcile.SELECTION))
        for slot in added:
            self.assertEqual(slot["status"], "draft")
            self.assertFalse(slot["rightsCleared"] or slot["reviewsComplete"])
            self.assertTrue(slot["claims"] and slot["sources"])
        self.assertEqual((trial["totals"]["published"], trial["totals"]["reviewed"]), (0, 0))

    def test_drift_requires_reconciliation(self):
        stale = deepcopy(self.base)
        stage = next(r for r in stale["records"] if r["id"] == "learning-object:stage-data")
        stage["representation"]["rows"][0][1] = "47"
        with self.assertRaisesRegex(Invalid, "Recheck the pilot"):
            reconcile.combine(stale, self.slice)

    def test_changed_starter_item_requires_a_fresh_link_check(self):
        stale = deepcopy(self.slice)
        key = "learning-object:mpt-compare-table"
        row = next(r for r in stale["records"] if r["id"] == key)
        translated = next(t for t in stale["translations"] if t["target"] == key)
        row["representation"]["rows"][1][1] = "150"
        row["editorial"]["revision"] += 1
        translated["sourceRevision"] = row["editorial"]["revision"]
        translated["editorial"]["revision"] += 1
        difference = revisions.compare(self.slice, stale)
        self.assertEqual(set(difference["changed"]), {key, key + "@pt-BR"})
        self.assertEqual(stale["editorial"], self.slice["editorial"])
        with self.assertRaisesRegex(Invalid, "Recheck the starter"):
            reconcile.combine(self.base, stale)
