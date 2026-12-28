"""Use the real stage table once. The starter ships no duplicate or external IDs."""

import re
from copy import deepcopy
from unittest import TestCase

from content.pilot.checks.coverage_proposal import propose as pilot_plan
from knowledge import bundle, inventory
from knowledge.formats import Invalid, decode, encode
from knowledge.reader import Reader

from bridge import PILOT, PROPOSALS, STARTER, propose


class ProposalChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = bundle.load(PILOT)
        cls.starter = bundle.load(STARTER)
        cls.links = decode(PROPOSALS.read_bytes())
        cls.original = encode(cls.pilot), encode(cls.starter)
        cls.candidate, cls.impact = propose(cls.pilot, cls.starter, cls.links)
        cls.reader = Reader(cls.candidate, preview=True)

    def test_draft_only_no_migration_or_mutation(self):
        self.assertEqual(self.original, (encode(self.pilot), encode(self.starter)))
        self.assertEqual(self.candidate["mode"], "draft")
        self.assertEqual(self.candidate["editorial"]["risk"], "medical")
        self.assertEqual(self.candidate["editorial"]["state"], "draft")
        original = {r["id"] for r in self.pilot["records"]}
        local = {r["id"] for r in self.starter["records"]}
        self.assertFalse(original & local)
        self.assertEqual([r for r in self.candidate["records"] if r["id"] in original], self.pilot["records"])
        changed = set(self.impact["changed"])
        self.assertFalse({key.split("@")[0] for key in changed} & original)
        self.assertEqual({key.split("@")[0] for key in changed}, {"catalog", *local})
        self.assertNotIn("learning-object:stage-data", local)
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            Reader(self.candidate)
        invalid = deepcopy(self.links)
        invalid[0]["to"] = "concept:missing-target"
        with self.assertRaisesRegex(Invalid, "existing pilot"):
            propose(self.pilot, self.starter, invalid)

    def test_routes_and_symmetric_neighborhoods(self):
        self.assertEqual(len(self.links), 9)
        for lang in ("en", "pt-BR"):
            for link in self.links:
                for origin, other in (("from", "to"), ("to", "from")):
                    page = self.reader.neighborhood(link[origin], lang, limit=100)
                    item, = [r for r in page["items"] if r["record"]["id"] == link[other]]
                    self.assertEqual(item["direction"], "symmetric")
                    self.assertEqual(item["link"]["why"]["text"], link["why"][lang])
                    self.assertFalse(item["link"]["why"]["fallback"])
                    self.assertEqual(item["record"]["label"]["lang"], lang)

    def test_stage_not_mass_from_actual_pilot(self):
        key = "learning-object:stage-data"
        bridge, = [edge for edge in self.links if edge["to"] == key]
        self.assertEqual(bridge["from"], "question:lph-sun")
        source, = [r for r in self.pilot["records"] if r["id"] == key]
        self.assertEqual(source["representation"]["origin"], "fictional")
        for lang in ("en", "pt-BR"):
            view = self.reader.read(key + "/compare/stage", lang)
            self.assertEqual(view["summary"]["text"], source["summary"][lang])
            table = view["details"]["representation"]
            self.assertEqual(table["rows"], source["representation"]["rows"])
            # Record the meaning of each position before computing the comparison.
            self.assertEqual([col["text"] for col in table["columns"]],
                             [col[lang] for col in source["representation"]["columns"]])
            self.assertIn("9", table["columns"][1]["text"])
            self.assertIn("mg", table["columns"][1]["text"])
            windows = {code: (int(last), int(first)) for code, _, last, first in table["rows"]}
            masses = {code: int(mass) for code, mass, _, _ in table["rows"]}
            self.assertEqual(set(windows), {"101", "102"})
            self.assertTrue(all(a < b for a, b in windows.values()))
            self.assertLess(windows["102"][1], windows["101"][0])
            self.assertLess(masses["102"], masses["101"])
            why = bridge["why"][lang]
            for plant in ("102", "101"):
                lower, upper = windows[plant]
                self.assertIn(f"({lower}, {upper}]", why)
                self.assertIn(f"{masses[plant]} mg", why)
            early, late = sorted(windows, key=lambda p: windows[p][1])
            labels = {p: f"({start}, {end}]" for p, (start, end) in windows.items()}
            self.assertLess(why.index(early), why.index(labels[early]))
            self.assertLess(why.index(labels[early]), why.index(late))
            self.assertLess(why.index(late), why.index(labels[late]))
            self.assertLess(why.index(f"{masses[early]} mg"), why.index(f"{masses[late]} mg"))
            self.assertIn("fictional" if lang == "en" else "fictícia", why)
            self.assertIn("cause" if lang == "en" else "causa", why)
            self.assertFalse(self.reader.read(key + "/feedback", lang)["levels"][0]["fallback"])

    def test_reconciliation_uses_existing_plan_keys_and_local_addresses_only(self):
        plan = inventory.load()
        clusters = {cluster["proposal"]: cluster for cluster in plan["clusters"]}
        text = (STARTER / "RECONCILIATION.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (Local|Future) \| `([a-z0-9-]+)` \| `([a-z0-9-]+)` \| `([^\x60]+)` \|", text, re.M)
        self.assertEqual({key for kind, key, _, _ in rows if kind == "Local"},
                         {"ls01-a", "ls02-a", "ls02-b", "pl01-b", "pl02-a", "mh01-a", "mh01-b", "mh02-a"})
        self.assertEqual({key for kind, key, _, _ in rows if kind == "Future"},
                         {"ma04-a", "ma04-b", "ph01-d", "ph03-b", "te05-b", "pe04-a"})
        local = {r["id"] for r in self.starter["records"]}
        for kind, key, cluster, target in rows:
            self.assertEqual(clusters[key]["id"], cluster)
            self.assertIn(target.split("/")[0], local)
            for lang in ("en", "pt-BR"):
                page = self.reader.read(target, lang)
                self.assertEqual(page["levels"][0]["lang"], lang)
                if kind == "Local":
                    self.assertEqual(page["details"]["editorial"]["risk"], clusters[key]["risk"])

    def test_proposed_slots_match_existing_plan_without_displacing_pilot(self):
        mapping = decode((STARTER / "checks" / "reconciliation.json").read_bytes())
        plan = inventory.load()
        snapshot = encode(plan)
        self.assertEqual(mapping["inventoryRevision"], plan["revision"])
        self.assertEqual(mapping["pilotRevision"], self.pilot["editorial"]["revision"])
        self.assertEqual(mapping["starterRevision"], self.starter["editorial"]["revision"])
        self.assertCountEqual(mapping["locales"], plan["locales"])
        self.assertEqual(set(mapping["locales"]), {"en", "pt-BR"})
        local = {row["id"]: row for row in self.starter["records"]}
        document = (STARTER / "RECONCILIATION.md").read_text(encoding="utf-8")
        passages = mapping["passages"]
        omitted, = mapping["unmapped"]
        self.assertEqual(len(passages), 7)
        self.assertEqual(omitted["proposal"], "pl01-b")
        self.assertTrue(all(omitted["reason"][lang] for lang in mapping["locales"]))
        self.assertEqual(len({p["proposal"] for p in [*passages, omitted]}), 8)
        for item in [*passages, omitted]:
            prefix = f'| Local | `{item["proposal"]}` | `{item["cluster"]}` | `{item["target"]}` | '
            slot = ("Unmapped · Sem correspondência" if item is omitted
                    else f'`{item["depth"]}` · `{item["representation"]}`')
            self.assertIn(prefix + slot + " |", document)

        # Respect existing evidence and the pilot's proposed selections in both languages.
        base = pilot_plan(plan, self.pilot)
        baseline = inventory.report(base, self.candidate)
        self.assertEqual(baseline["totals"], {"planned": 722, "draft": 58, "reviewed": 0, "published": 0})
        slots = {(cluster["id"], s["depth"], s["representation"], s["locale"]): s
                 for cluster in baseline["clusters"] for s in cluster["slots"]}
        for lang in mapping["locales"]:
            for depth, owner in (("orientation", "concept:plant-root/functions"),
                                 ("explanation", "concept:radicle/idea")):
                self.assertEqual(slots[omitted["cluster"], depth, "text", lang]["target"], owner)

        trial = deepcopy(base)
        trial["revision"] += 1
        proposed = set()
        for item in passages:
            record = local[item["target"].split("/")[0]]
            self.assertEqual(record["sourceLocale"], item["sourceLocale"])
            for lang in mapping["locales"]:
                key = item["cluster"], item["depth"], item["representation"], lang
                self.assertEqual(slots[key]["status"], "planned")
                proposed.add(key)
                evidence = {k: item[k] for k in ("cluster", "depth", "representation", "target", "revision")}
                evidence["locale"] = lang
                if lang != item["sourceLocale"]:
                    evidence["translationRevision"] = item["translationRevision"]
                trial["evidence"].append(evidence)

        # The v1 validator checks actual domain, representation, revisions and localized fields.
        report = inventory.report(trial, self.candidate)
        additions = {(c["id"], s["depth"], s["representation"], s["locale"]): s
                     for c in report["clusters"] for s in c["slots"] if ":lph-" in s.get("target", "")}
        self.assertEqual(len(proposed), 14)
        self.assertEqual(set(additions), proposed)
        for row in additions.values():
            self.assertEqual(row["status"], "draft")
            self.assertFalse(row["reviewsComplete"] or row["rightsCleared"])
        self.assertEqual((report["totals"]["reviewed"], report["totals"]["published"]), (0, 0))
        self.assertEqual(len(base["evidence"]), 58)
        self.assertEqual(len(plan["evidence"]), 15)
        self.assertEqual(encode(plan), snapshot)
        self.assertEqual(encode(inventory.load()), snapshot)
