"""Exercise proposed v1 links and planning references in memory only."""

from copy import deepcopy
from pathlib import Path
from unittest import TestCase

from content.pilot.checks.coverage_proposal import PILOT, propose
from knowledge import bundle, catalog, inventory, revisions
from knowledge.formats import Invalid, decode, encode
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parents[1]


def combine(pilot, starter, links):
    """A disposable compilation. Keep every pilot address and its review state."""
    combined = deepcopy(pilot)
    for key in ("records", "rights", "links"):
        combined[key].extend(deepcopy(starter[key]))
    combined["links"].extend(deepcopy(links))
    combined["editorial"] = deepcopy(starter["editorial"])
    combined["editorial"]["revision"] = pilot["editorial"]["revision"] + 1
    translation = next(t for t in combined["translations"] if t["target"] == "catalog")
    previous = translation["editorial"]["revision"]
    translation.update(deepcopy(next(t for t in starter["translations"] if t["target"] == "catalog")))
    translation["editorial"]["revision"] = previous + 1
    translation["sourceRevision"] = combined["editorial"]["revision"]
    combined["translations"].extend(deepcopy(t) for t in starter["translations"] if t["target"] != "catalog")
    catalog.validate(combined)
    return combined


class Reconciliation(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = inventory.load()
        cls.map = decode((HERE / "reconciliation.json").read_bytes())
        cls.pilot = bundle.load(PILOT)
        cls.starter = bundle.load(HERE)
        cls.prior = tuple(map(encode, (cls.pilot, cls.starter, cls.plan)))
        cls.combined = combine(cls.pilot, cls.starter, cls.map["pilotLinks"])
        cls.reader = Reader(cls.combined, preview=True)
        cls.clusters = {c["id"]: c["proposal"] for c in cls.plan["clusters"]}

    def tearDown(self):
        self.assertEqual(self.prior, tuple(map(encode, (self.pilot, self.starter, self.plan))))

    def test_disjoint_revisions_and_stable_pilot(self):
        self.assertEqual(self.map["base"], "e7b21ac5adec1538c974065f585e9b661c554bfa")
        self.assertEqual(self.map["pilotRevision"], self.pilot["editorial"]["revision"])
        self.assertEqual(self.map["starterRevision"], self.starter["editorial"]["revision"])
        self.assertEqual(self.map["inventoryRevision"], self.plan["revision"])
        self.assertEqual(self.starter["locales"], self.pilot["locales"])
        self.assertEqual(self.combined["mode"], "draft")
        for group in ("domains", "lenses"):
            for item in self.starter["taxonomy"][group]:
                self.assertIn(item, self.pilot["taxonomy"][group])
        self.assertEqual(self.starter["taxonomy"]["relations"], self.pilot["taxonomy"]["relations"])
        for group in ("records", "rights"):
            before = {r["id"] for r in self.pilot[group]}
            additions = {r["id"] for r in self.starter[group]}
            self.assertTrue(before.isdisjoint(additions))
        changed = revisions.compare(self.pilot, self.combined)["changed"]
        new = {r["id"] for r in self.starter["records"]}
        new.update(t["target"] + "@" + t["locale"] for t in self.starter["translations"])
        self.assertEqual(set(changed), new | {"catalog"})
        self.assertFalse(any(r["editorial"]["state"] != "draft" for r in self.combined["records"]))

    def test_proposed_associations_in_both_directions(self):
        links = self.map["pilotLinks"]
        self.assertEqual(len(links), 12)
        self.assertIn(("concept:tam-baseline", "learning-object:stage-data"),
                      [(link["from"], link["to"]) for link in links])
        for link in links:
            self.assertEqual(link["type"], "association")
            self.assertIn(link["from"], {r["id"] for r in self.starter["records"]})
            self.assertIn(link["to"], {r["id"] for r in self.pilot["records"]})
            self.assertNotIn(link, self.starter["links"])
            for lang in ("en", "pt-BR"):
                for center, other in (("from", "to"), ("to", "from")):
                    page = self.reader.neighborhood(link[center], lang, limit=2)
                    items = list(page["items"])
                    while page["nextOffset"] is not None:
                        page = self.reader.neighborhood(link[center], lang, limit=2, offset=page["nextOffset"])
                        items.extend(page["items"])
                    self.assertEqual(len(items), page["total"])
                    item, = (i for i in items if i["record"]["id"] == link[other])
                    self.assertEqual(item["direction"], "symmetric")
                    self.assertFalse(item["record"]["label"]["fallback"])
                    self.assertEqual(item["link"]["why"]["text"], link["why"][lang])
                    self.assertFalse(item["link"]["why"]["fallback"])
        # Importing even the first proposal into this directory alone must fail.
        isolated = deepcopy(self.starter)
        isolated["links"].append(links[0])
        with self.assertRaisesRegex(Invalid, "unknown record"):
            catalog.validate(isolated)

    def test_possible_passages_fit_the_existing_plan_as_drafts_only(self):
        # The pilot owns its historical revision changes. Use its ordinary proposal
        # without writing an inventory, a combined catalog or a coverage report.
        trial = propose(self.plan, self.pilot)
        trial["revision"] += 1
        records = {r["id"]: r for r in self.starter["records"]}
        for item in self.map["passages"]:
            self.assertEqual(self.clusters[item["cluster"]], item["proposal"])
            key = item["target"].split("/")[0]
            row = records[key]
            form = "project" if key.startswith("project:") else "text"
            for lang in ("en", "pt-BR"):
                slot = dict(cluster=item["cluster"], target=item["target"], depth=item["depth"],
                            locale=lang, representation=form, revision=1)
                if lang != row["sourceLocale"]:
                    slot["translationRevision"] = 1
                trial["evidence"].append(slot)
        report = inventory.report(trial, self.combined)
        self.assertEqual(report["totals"]["published"], 0)
        self.assertEqual(report["totals"]["reviewed"], 0)
        rows = [s for c in report["clusters"] for s in c["slots"]
                if s.get("target", "").partition("/")[0] in records]
        self.assertEqual(len(rows), 32)
        self.assertEqual({s["status"] for s in rows}, {"draft"})
        self.assertTrue(all(s["sources"] and not s["rightsCleared"] and not s["reviewsComplete"] for s in rows))

    def test_unassigned_connections_only_point_to_planning_keys(self):
        self.assertEqual(len(self.map["futureConnections"]), 6)
        for idea in self.map["futureConnections"]:
            self.assertEqual(self.clusters[idea["cluster"]], idea["proposal"])
            self.assertNotIn("to", idea)
            self.assertNotIn("type", idea)
            for lang in ("en", "pt-BR"):
                self.assertTrue(idea["why"][lang].strip())
                self.assertEqual(self.reader.read(idea["from"], lang)["target"], idea["from"])
