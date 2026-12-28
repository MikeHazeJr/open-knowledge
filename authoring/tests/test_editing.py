"""Exercise M1's exact identity, language, graph, coverage and rights boundaries."""

import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from knowledge import bundle, inventory
from knowledge.formats import Invalid
from knowledge.reader import Reader

from authoring import editing
from authoring.common import Refusal, today
from authoring.tests.support import cli, complete, start, submit, task_catalog


class EditingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.example = editing.load(bundle.EXAMPLE)

    def test_trace_all_qualifiers_and_coverage_without_changing_inputs(self):
        before = bundle.export(self.example)
        result = cli("inspect", bundle.EXAMPLE, "--plan", inventory.PLAN, "--target", "concept:cotyledon@pt-BR")
        self.assertEqual(result["coverage"], {"planned": 1275, "draft": 15, "reviewed": 0, "published": 0})
        self.assertEqual(len(result["linksToVerify"]), 8)
        self.assertEqual(result["trace"]["original"]["id"], "concept:cotyledon")
        self.assertTrue(result["trace"]["evidence"])
        for claim in result["trace"]["evidence"]:
            self.assertIn("scope", claim["claim"])
            for cite in claim["citations"]:
                self.assertIn("locator", cite["basis"])
                self.assertEqual(cite["source"]["locatorRights"], "citation")
        self.assertEqual({item["locale"] for item in result["duplicateCandidates"]},
                         {"en", "es", "pt-BR", "ar"})
        for pair in result["duplicateCandidates"]:
            self.assertEqual(set(pair["records"]), {"concept:plant-root", "concept:polynomial-root"})
        self.assertEqual(bundle.export(self.example), before)

    def test_source_change_propagates_to_learning_objects_path_and_translations(self):
        proposed = deepcopy(self.example)
        editing.owners(proposed)["source:wisconsin"]["summary"]["en"] += " Test change."
        revised, delta = editing.compare_edit(self.example, proposed)
        self.assertEqual(delta["changed"], ["source:wisconsin"])
        expected = {"claim:leaf-stages", "concept:true-leaf", "question:first-leaves@pt-BR",
                    "project:leaf-story", "pathway:looking-for-leaves", "catalog"}
        self.assertTrue(expected <= set(delta["reviewImpact"]))
        self.assertEqual(editing.revision(editing.owners(revised)["source:wisconsin"]), 2)
        self.assertEqual(editing.revision(editing.owners(proposed)["source:wisconsin"]), 1)

    def test_changed_evidence_updates_claim_and_assembly(self):
        draft = task_catalog()
        changed = deepcopy(draft)
        changed["links"][0]["locator"] = "Test row 2"
        updated, delta = editing.compare_edit(draft, changed)
        self.assertEqual(set(delta["changed"]), {"claim:marker", "catalog"})
        self.assertEqual(editing.revision(editing.owners(updated)["claim:marker"]), 2)
        self.assertIn("concept:marker@pt-BR", delta["reviewImpact"])
        for stance in ("contradicts", "qualifies"):
            changed["links"][0]["stance"] = stance
            with self.assertRaisesRegex(Invalid, "no supporting evidence"):
                editing.compare_edit(draft, changed)

    def test_duplicate_works_detected_but_stances_and_locations_retained(self):
        draft = task_catalog()
        source = draft["records"][0]
        for suffix, stance in (("followup", "qualifies"), ("limits", "contradicts")):
            second = deepcopy(source)
            second["id"] = "source:" + suffix
            second["url"] = "https://EXAMPLE.ORG:443/card/#" + suffix
            draft["records"].append(second)
            draft["links"].append({**draft["links"][0], "to": second["id"],
                                   "stance": stance, "locator": suffix})
        bundle.export(draft)
        findings = [x for x in editing.duplicates(draft) if x["kind"] == "same-source"]
        self.assertEqual(len(findings[0]["records"]), 3)
        trace = editing.trace(draft, "concept:marker")
        self.assertEqual([x["basis"]["stance"] for x in trace["evidence"][0]["citations"]],
                         ["supports", "qualifies", "contradicts"])

    def test_unreviewed_omissions_keep_all_original_levels_and_no_translation_residue(self):
        original = self.example
        keys = [t["target"] for t in editing.translation_queue(original)]
        stripped, impact = editing.compare_edit(original, editing.omit(original, keys))
        self.assertFalse(stripped["translations"])
        self.assertFalse(editing.translation_queue(stripped))
        self.assertEqual(set(impact["changed"]), set(keys))
        before, after = Reader(original, preview=True), Reader(stripped, preview=True)
        for row in original["records"]:
            for level in row.get("levels", []):
                path = row["id"] + "/" + level["id"]
                old = before.read(path, row["sourceLocale"])
                now = after.read(path, row["sourceLocale"])
                self.assertEqual(now["id"], old["id"])
                for page in (old, now):
                    resolved = page["levels"][0]
                    self.assertEqual(resolved["target"], path)
                    self.assertEqual(resolved["lang"], row["sourceLocale"])
                    self.assertEqual(
                        [run["text"] if isinstance(run, dict) else run for run in resolved["body"]],
                        [run["text"] if isinstance(run, dict) else run
                         for run in level["body"][row["sourceLocale"]]],
                    )
                for term in now["levels"][0]["body"]:
                    if isinstance(term, dict) and "returnTo" in term:
                        self.assertEqual(after.read(term["returnTo"])["target"], term["returnTo"])
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(stripped)
        self.assertEqual(len(original["translations"]), 48)

    def test_translation_recheck_changes_its_revision_and_cannot_restore_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = start(Path(tmp) / "private")
            submit(journal)
            old = complete(journal.current.worksheet("language", today()))
            journal.append("assess", "language", old)
            form = journal.checkout()
            form["reason"] = "Change source text"
            form["catalog"]["records"][2]["label"]["en"] = "New test label"
            journal.append("edit", "author", form)
            self.assertTrue(journal.current.queue[0]["stale"])
            self.assertEqual(journal.current.queue[0]["sourceRevision"], 1)
            form = journal.checkout()
            form["reason"] = "Compare and update the translation"
            form["catalog"]["translations"][0]["sourceRevision"] = 2
            form["catalog"]["records"][2]["label"]["pt-BR"] = "Nova marca fictícia"
            journal.append("edit", "author", form)
            self.assertEqual(journal.current.queue[0]["revision"], 2)
            self.assertFalse(journal.current.queue[0]["stale"])
            submit(journal)
            with self.assertRaises(Refusal):
                journal.append("assess", "language", old)
            self.assertFalse(journal.current.decisions)

    def test_translation_removed_and_reintroduced_never_reuses_earlier_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = start(Path(tmp) / "private")
            form = journal.checkout()
            form["reason"] = "Remove a translation"
            form["catalog"] = editing.omit(form["catalog"], ["concept:marker@pt-BR"])
            journal.append("edit", "author", form)
            journal.append("restore", "author", {"version": 1, "reason": "Restore the translation",
                                                  "snapshot": journal.current.snapshot})
            self.assertEqual(journal.current.queue[0]["revision"], 2)
            self.assertEqual(journal.current.decisions, {})

    def test_training_example_terms_cannot_move_or_change_identity(self):
        for case in ("alias", "missing", "wrong", "duplicate", "term", "evidence", "locator", "gate"):
            draft = task_catalog()
            proposed = deepcopy(draft)
            concept = editing.owners(proposed)["concept:marker"]
            if case == "alias":
                del concept["aliases"]
            if case == "missing":
                concept["claims"][0] = "claim:missing"
            if case == "wrong":
                concept["claims"][0] = "source:card"
            if case == "duplicate":
                proposed["links"] *= 2
            if case == "term":
                concept["levels"][0]["body"]["en"] = [
                    {"anchor": "a", "text": "word", "target": "concept:marker", "level": "missing"}]
            if case == "evidence":
                del proposed["links"][0]["locator"]
            if case == "locator":
                proposed["records"][0]["locatorRights"] = "local"
            if case == "gate":
                concept["requiresAccount"] = True
            with self.subTest(case=case), self.assertRaises(Invalid):
                editing.compare_edit(draft, proposed)

    def test_url_dates_unknown_schemes_and_invalid_sources(self):
        for url in ("http://example.org/", "https://@example.org/", "https://example.org:0",
                    "https://example.org:bad/", "https://localhost/", "https:///missing", "file:///x",
                    "https://example.org/page?X-Amz-Signature=example", "https://example.org/#Access_Token=",
                    "https://example.org/page?%65mail=example", "https://example.org/?api-key=example",
                    "https://example.org\\path", "https://example.org/\u200dhidden"):
            with self.subTest(url=url):
                draft = task_catalog()
                draft["records"][0]["url"] = url
                with self.assertRaises(ValueError):
                    editing.check_links(draft, today())
        draft = task_catalog()
        draft["records"][0]["checked"] = "2099-01-01"
        with self.assertRaises(Refusal):
            editing.check_links(draft, today())

    def test_standalone_library_never_echoes_a_private_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = task_catalog()
            draft["records"][0]["url"] += "?token=private-test-sentinel"
            folder = Path(tmp) / "six"
            bundle.unpack(draft, folder)
            message = cli("library", "--catalog", folder, success=False)
            self.assertNotIn("private-test-sentinel", message)
            self.assertNotIn("example.org", message)

    def test_import_refuses_symlinked_part_and_adjacent_private_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = task_catalog()
            bundle.unpack(catalog, root / "six")
            (root / "six" / "anything.learner.json").write_bytes(b"malformed unrelated data")
            self.assertEqual(editing.load(root / "six"), catalog)
            file = root / "six" / "records.json"
            file.rename(root / "outside.json")
            file.symlink_to(root / "outside.json")
            with self.assertRaises(Refusal):
                editing.load(root / "six")
