"""A valid snapshot alone cannot prove that a user's old link still has its meaning."""

import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from knowledge.bundle import export
from knowledge.formats import Invalid, decode
from knowledge.revisions import compare
from tests.support import cli, edge, fixture, record, synthetic_public
from tests.test_languages import translation


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.before = fixture()
        self.after = deepcopy(self.before)

    def test_alias_hijack_and_consistent_anchor_swap_fail_even_with_new_revisions(self):
        plant = record(self.after, "concept:plant-root")
        algebra = record(self.after, "concept:polynomial-root")
        plant["aliases"], algebra["aliases"] = algebra["aliases"], plant["aliases"]
        for row in (plant, algebra):
            row["editorial"]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "reassigned alias"):
            compare(self.before, self.after)
        self.after = fixture()
        question = record(self.after, "question:which-root")
        for runs in question["levels"][0]["body"].values():
            for field in ("target", "level"):
                runs[1][field], runs[3][field] = runs[3][field], runs[1][field]
        question["editorial"]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "changed or missing destination"):
            compare(self.before, self.after)
        self.after = fixture()
        record(self.after, "concept:true-leaf")["levels"].pop()
        with self.assertRaisesRegex(Invalid, "missing destination"):
            compare(self.before, self.after)

    def test_approved_wording_requires_its_own_revision_despite_valid_metadata(self):
        initial = synthetic_public()
        changed = deepcopy(initial)
        record(changed, "concept:cotyledon")["label"]["es"] = "Cambio de prueba"
        with self.assertRaisesRegex(Invalid, "concept:cotyledon@es: changed material"):
            compare(initial, changed)
        row = record(self.after, "concept:cotyledon")
        row["label"]["es"] = "Cambio de prueba"
        translation(self.after, row["id"], "es")["editorial"]["revision"] += 1
        delta = compare(self.before, self.after)
        self.assertEqual(delta, {"changed": ["concept:cotyledon@es"], "reviewImpact": ["catalog"]})
        row["label"]["en"] = "Seed leaf"
        with self.assertRaisesRegex(Invalid, "concept:cotyledon: changed material"):
            compare(self.before, self.after)
        row["editorial"]["revision"] += 1
        delta = compare(self.before, self.after)
        self.assertIn("concept:cotyledon", delta["changed"])
        self.assertIn("question:first-leaves", delta["reviewImpact"])

    def test_edits_to_translation_order_do_not_change_term_identity(self):
        runs = record(self.after, "question:which-root")["levels"][0]["body"]["pt-BR"]
        runs[1], runs[3] = runs[3], runs[1]
        translation(self.after, "question:which-root")["editorial"]["revision"] += 1
        self.assertEqual(compare(self.before, self.after)["changed"], ["question:which-root@pt-BR"])

    def test_check_ledger_and_evidence_reassignment_against_previous_edition(self):
        self.after["rights"][0]["basis"] = "Revised pending basis"
        with self.assertRaisesRegex(Invalid, "catalog: changed material"):
            compare(self.before, self.after)
        self.after = fixture()
        link = next(e for e in self.after["links"] if e["from"] == "claim:water-swelling")
        link["to"] = "source:utah-roots"
        self.after["editorial"]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "claim:water-swelling: changed material"):
            compare(self.before, self.after)
        self.after = fixture()
        edge(self.after, "association")["why"]["pt-BR"] = "Mudança de exemplo"
        with self.assertRaisesRegex(Invalid, "catalog@pt-BR: changed material"):
            compare(self.before, self.after)

    def test_renaming_a_domain_or_lens_preserves_its_key(self):
        for kind in ("domains", "lenses"):
            candidate = deepcopy(self.before)
            term = candidate["taxonomy"][kind][0]
            former = term["id"]
            term["label"]["en"] += " (renamed)"
            candidate["editorial"]["revision"] += 1
            self.assertEqual(compare(self.before, candidate)["changed"], ["catalog"])
            term["id"] = "replacement"
            for row in candidate["records"]:
                if former in row.get(kind, []):
                    row[kind][row[kind].index(former)] = "replacement"
            with self.assertRaisesRegex(Invalid, f"{kind}: missing stable key"):
                compare(self.before, candidate)

    def test_individual_approval_does_not_automatically_renew_package_approval(self):
        prior = synthetic_public()
        candidate = deepcopy(prior)
        record(candidate, "concept:cotyledon")["summary"]["es"] += " Ejemplo."
        edit = translation(candidate, "concept:cotyledon", "es")["editorial"]
        edit["revision"] += 1
        edit["approval"]["revision"] = edit["revision"]
        with self.assertRaisesRegex(Invalid, "catalog: unchanged approval"):
            compare(prior, candidate)
        candidate["editorial"]["approval"]["basis"] += " New package decision."
        result = compare(prior, candidate)
        self.assertEqual(result["changed"], ["concept:cotyledon@es"])
        self.assertEqual(result["reviewImpact"], ["catalog"])

    def test_review_impact_from_source_through_claim_to_project_and_path(self):
        source = record(self.after, "source:wisconsin")
        source["summary"]["en"] += " Revision for testing."
        source["editorial"]["revision"] += 1
        result = compare(self.before, self.after)
        self.assertEqual(result["changed"], ["source:wisconsin"])
        self.assertTrue({"claim:leaf-stages", "concept:true-leaf", "project:leaf-story",
                         "pathway:looking-for-leaves"} <= set(result["reviewImpact"]))
        with self.assertRaisesRegex(Invalid, "backwards"):
            compare(self.after, self.before)
        prior = synthetic_public()
        candidate = deepcopy(prior)
        candidate["mode"] = "draft"
        source = record(candidate, "source:wisconsin")
        source["summary"]["en"] += " Revision for testing."
        source["editorial"]["revision"] += 1
        del source["editorial"]["approval"]
        source["editorial"]["state"] = "draft"
        for item in candidate["translations"]:
            if item["target"] == source["id"]:
                del item["editorial"]["approval"]
                item["editorial"]["state"] = "draft"
        candidate["editorial"]["state"] = "in-review"
        del candidate["editorial"]["approval"]
        with self.assertRaisesRegex(Invalid, "claim:leaf-stages: unchanged approval on affected material"):
            compare(prior, candidate)

    def test_cli_is_explicit_and_does_not_write_to_either_input(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "updated.json"
            raw = export(self.before)
            path.write_bytes(raw)
            output = cli("compare", "content/example", path)
            self.assertEqual(decode(output.stdout), {"changed": [], "reviewImpact": []})
            self.assertEqual(path.read_bytes(), raw)
            record(self.after, "source:wisconsin")["url"] = "https://example.org/changed"
            path.write_bytes(export(self.after))
            result = cli("compare", "content/example", path, succeeds=False)
            self.assertIn(b"changed material", result.stderr)

    def test_citation_permissions_affect_every_referencing_source_and_its_dependents(self):
        def correct_ledger(p):
            p["rights"][1]["basis"] += " Example correction."
            p["editorial"]["revision"] += 1
            for item in p["translations"]:
                if item["target"] == "catalog":
                    item["sourceRevision"] += 1
                    item["editorial"]["revision"] += 1
            for row in [p, *[t for t in p["translations"] if t["target"] == "catalog"]]:
                edit = row["editorial"]
                if "approval" in edit:
                    edit["approval"]["revision"] = edit["revision"]

        correct_ledger(self.after)
        affected = set(compare(self.before, self.after)["reviewImpact"])
        sources = {row["id"] for row in self.after["records"] if row.get("locatorRights") == "citation"}
        self.assertTrue(sources)
        self.assertTrue(sources <= affected)
        self.assertTrue({"claim:interval", "concept:time-interval", "project:leaf-story",
                         "learning-object:two-checks@pt-BR"} <= affected)
        prior = synthetic_public()
        changed = deepcopy(prior)
        correct_ledger(changed)
        with self.assertRaisesRegex(Invalid, "unchanged approval on affected material"):
            compare(prior, changed)
