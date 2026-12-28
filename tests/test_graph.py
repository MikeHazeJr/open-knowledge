import unittest
from copy import deepcopy

from knowledge.catalog import ENDPOINTS, validate
from knowledge.formats import Invalid
from tests.support import edge, fixture, record


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.package = fixture()

    def reject(self, reason):
        with self.assertRaisesRegex(Invalid, reason):
            validate(self.package)

    def test_example_coverage_and_open_taxonomy(self):
        p = self.package
        validate(p)
        kinds = {r["id"].split(":")[0] for r in p["records"]}
        self.assertEqual(kinds, {
            "concept", "skill", "question", "learning-object", "project", "pathway", "source", "claim",
        })
        domains = p["taxonomy"]["domains"]
        self.assertEqual(len(domains), 10)
        self.assertEqual({d["id"] for d in domains}, {
            "math-reasoning", "physical-science", "theoretical-science", "life-science", "plants",
            "medicine-health", "technology-engineering", "arts-media", "music", "people",
        })
        self.assertTrue(all(d["label"].get("es") for d in domains))
        self.assertTrue(all(r["label"].get("es") for r in p["records"]))
        self.assertGreaterEqual(len(p["taxonomy"]["lenses"]), 7)
        self.assertEqual({e["type"] for e in p["links"]}, set(ENDPOINTS))
        self.assertEqual({e["type"] for e in p["links"]}, {
            "application", "association", "hard-prerequisite", "soft-foundation", "causes", "evidence",
        })
        project = record(p, "project:leaf-story")
        self.assertTrue({"math-reasoning", "plants"} <= set(project["domains"]))
        self.assertIn("design", project["lenses"])
        materials = [record(p, k) for k in project["uses"]]
        self.assertEqual({obj["representation"]["kind"] for obj in materials}, {"text", "table"})
        self.assertEqual({obj["objective"] for obj in materials}, {"skill:bound-an-event"})
        for field in ("domains", "lenses"):
            p["taxonomy"][field].append({"id": "new-group", "label": {"en": "New"}, "scope": {"en": "Test"}})
            project[field].append("new-group")
        validate(p)

    def test_schema_rejects_gates_and_bad_types(self):
        for field, value in (("access", "members"), ("format", "open-knowledge.catalog/9"),
                             ("learner", {}), ("records", []), ("defaultLocale", "english")):
            with self.subTest(field=field):
                with self.assertRaises(Invalid):
                    validate({**self.package, field: value})
        for field, value in (("id", "topic:untyped"), ("id", "question:Bad name"),
                             ("aliases", ["ambiguous/level"]), ("aliases", ["two", "two"])):
            with self.subTest(field=field, value=value):
                p = fixture()
                p["records"][0][field] = value
                with self.assertRaisesRegex(Invalid, r"records\[0\]"):
                    validate(p)
        for field in ("unlock", "requiresAccount", "grade", "learningStyle", "learner", "testScore"):
            with self.subTest(field=field):
                p = fixture()
                p["records"][0][field] = True
                with self.assertRaises(Invalid):
                    validate(p)
        p = self.package
        p["records"][0]["levels"][0]["requires"] = "intro"
        self.reject("requires")
        p = fixture()
        record(p, "pathway:looking-for-leaves")["optional"] = False
        with self.assertRaises(Invalid):
            validate(p)

    def test_duplicate_records_taxa_levels_aliases_and_links(self):
        for field in ("records", "rights", "domains", "lenses", "levels", "links"):
            with self.subTest(field=field):
                self.package = fixture()
                p = self.package
                group = p if field in p else p["taxonomy"] if field in p["taxonomy"] else p["records"][0]
                group[field].append(deepcopy(group[field][0]))
                self.reject("duplicate")
        self.package = fixture()
        self.package["records"][1]["aliases"].append("which-leaves")
        self.reject("duplicate alias")

    def test_required_fields_and_type_specific_shape(self):
        for key, field in (
            ("concept:cotyledon", "levels"), ("skill:bound-an-event", "criterion"),
            ("question:first-leaves", "about"), ("learning-object:two-checks", "representation"),
            ("project:leaf-story", "hints"), ("pathway:looking-for-leaves", "steps"),
            ("claim:interval", "scope"), ("source:nist", "publisher"),
        ):
            with self.subTest(key=key):
                self.package = fixture()
                del record(self.package, key)[field]
                self.reject(field)
        self.package = fixture()
        record(self.package, "claim:interval")["steps"] = ["concept:time-interval"]
        self.reject("steps")

    def test_all_structural_references_checked(self):
        for key, field in (
            ("concept:cotyledon", "claims"), ("question:first-leaves", "about"),
            ("learning-object:two-notes", "objective"), ("project:leaf-story", "uses"),
            ("pathway:looking-for-leaves", "steps"), ("concept:true-leaf", "domains"),
            ("skill:bound-an-event", "lenses"),
        ):
            with self.subTest(field=field):
                self.package = fixture()
                r = record(self.package, key)
                # A real but wrong-kind target is as invalid as a missing ID.
                if field in ("lenses", "domains"):
                    r[field] = ["unknown-group"]
                    self.reject("unknown")
                else:
                    r[field] = "source:nist" if field == "objective" else ["source:nist"]
                    self.reject("wrong target type")
        self.package = fixture()
        edge(self.package, "association")["to"] = "concept:missing"
        self.reject("unknown record")

    def test_all_edge_kinds_have_typed_endpoints(self):
        for kind in ENDPOINTS:
            for endpoint in ("from", "to"):
                with self.subTest(kind=kind, endpoint=endpoint):
                    self.package = fixture()
                    edge(self.package, kind)[endpoint] = "concept:cotyledon" if kind == "evidence" else "source:nist"
                    self.reject("wrong target type")
        self.package = fixture()
        link = edge(self.package, "association")
        self.package["links"].append({**link, "to": link["from"], "from": link["to"]})
        self.reject("duplicate link")

    def test_hard_cycles_fail_soft_and_mixed_cycles_pass(self):
        p = self.package
        base = edge(p, "hard-prerequisite")
        reverse = {**base, "from": base["to"], "to": base["from"]}
        p["links"].append(reverse)
        self.reject("hard prerequisite cycle")
        reverse["type"] = "soft-foundation"
        validate(p)
        base["type"] = "soft-foundation"
        validate(p)
        reverse["advisory"] = False
        self.reject("True")
        del reverse["advisory"]
        self.reject("advisory")
        base["type"] = "hard-prerequisite"
        base["advisory"] = False
        reverse["advisory"] = True
        self.reject("True")

    def test_longer_hard_cycle_and_self_link(self):
        p = self.package
        base = edge(p, "hard-prerequisite")
        p["links"].extend([
            {**base, "from": base["to"], "to": "concept:time-interval"},
            {**base, "from": "concept:time-interval"},
        ])
        p["links"][-1]["to"] = base["from"]
        self.reject("hard prerequisite cycle")
        base["to"] = base["from"]
        self.reject("self link")

    def test_causal_links_require_relevant_causal_claim(self):
        p = self.package
        link = edge(p, "causes")
        end = link["to"]
        link["to"] = "concept:polynomial-root"
        self.reject("effect must carry")
        link["to"] = end
        link["claim"] = "claim:interval"
        self.reject("causal claim")
        record(p, "claim:interval")["kind"] = "causal"
        self.reject("carried by the cause")
        del link["claim"]
        self.reject("claim")

    def test_terms_need_unambiguous_persistent_anchors(self):
        for key, value, reason in [
            ("target", "skill:bound-an-event", "wrong target type"),
            ("target", "concept:missing", "unknown record"),
            ("level", "missing", "unknown depth"),
            ("anchor", "next-leaf", "duplicate anchor"),
            ("anchor", "new", "translated anchors"),
        ]:
            with self.subTest(field=key, value=value):
                self.package = fixture()
                term = self.package["records"][0]["levels"][0]["body"]["en"][1]
                term[key] = value
                self.reject(reason)

    def test_language_fallback_and_table_shape(self):
        p = self.package
        rep = record(p, "learning-object:two-checks")["representation"]
        rep["columns"][0] = {"es": "Día"}
        self.reject("missing source language")
        rep["columns"][0]["en"] = "Day"
        rep["rows"][0].append("extra")
        self.reject("table width")
        p["records"][0]["summary"] = {"en": "  "}
        self.reject("match")
