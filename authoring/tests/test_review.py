"""Negative controls for role, decision, withdrawal and private-history boundaries."""

import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unicodedata import normalize

from knowledge.formats import Invalid

from authoring.common import Refusal, fingerprint, read_json, today
from authoring.editing import owners
from authoring.journal import Journal
from authoring.review import roster
from authoring.tests.support import (approve, authorize, bilingual, card_binding, complete, save, sign, start, submit,
                                      task_catalog, team)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = Path(directory.name) / "journal"

    def test_distinct_roles_unicode_conflicts_expiration_and_exact_language(self):
        actors = team()
        actors["language"]["locales"] = ["en", "pt-PT"]
        actors["rights"]["through"] = "2001-01-01"
        actors["editor"]["alias"] = normalize("NFD", " AU\u200bTORIA  FICTÍCIA ")
        draft = task_catalog()
        draft["translations"][0]["editorial"]["author"] = "Autoria fictícia"
        journal = start(self.store, draft, actors)
        submit(journal)
        for who in ("unknown", "editor", "rights", "author", "owner"):
            with self.subTest(who=who), self.assertRaises(Refusal):
                journal.current.worksheet(who, today())
        self.assertEqual({c["locale"] for c in journal.current.worksheet("language", today())["checks"]},
                         {"en"})
        actors["language"]["alias"] = "Autoria fictícia"
        with self.assertRaises(Refusal):
            roster(actors)
        with self.assertRaises(Refusal):
            journal.append("edit", "language", journal.checkout())

    def test_no_blank_forged_partial_or_duplicate_decisions(self):
        journal = start(self.store)
        with self.assertRaises(Refusal):
            journal.current.worksheet("language", today())
        submit(journal)
        original = journal.current.worksheet("language", today())
        good = complete(original)
        machine = next(i for i, row in enumerate(good["checks"]) if row["method"] == "machine")
        self.assertIn("comparedMachineTextWithOriginal", good["checks"][machine]["confirm"])
        for field, value in (("revision", 2), ("sourceRevision", 2), ("method", "human"),
                             ("locale", "pt-PT"), ("basis", "\u200b \u0301"), ("role", "owner"),
                             ("confirm", {})):
            with self.subTest(field=field):
                form = deepcopy(good)
                form["checks"][machine][field] = value
                with self.assertRaises(Refusal):
                    journal.append("assess", "language", form)
                self.assertFalse(journal.current.decisions)
        for value in (False, 1, "yes"):
            form = deepcopy(good)
            form["checks"][machine]["confirm"]["comparedMachineTextWithOriginal"] = value
            with self.assertRaises(Refusal):
                journal.append("assess", "language", form)
        batch = deepcopy(good)
        batch["checks"].append(good["checks"][0])
        for form in (batch, original, {**good, "snapshot": "stale"}, {**good, "checks": []}):
            with self.assertRaises(Refusal):
                journal.append("assess", "language", form)
        with self.assertRaises(Refusal):
            journal.append("assess", "editor", {**good, "actor": "editor"})
        sign(journal, "language")
        with self.assertRaises(Refusal):
            journal.append("assess", "language", good)
        self.assertTrue(all(k[0] == "language" for k in journal.current.decisions))

    def test_even_link_only_sources_require_a_deliberate_item_decision(self):
        journal = start(self.store, bilingual())
        self.assertEqual(journal.summary()["sourcesAwaitingEvidence"], ["source:card"])
        submit(journal)
        for actor in ("language", "editor", "moderator", "rights"):
            sign(journal, actor)
        self.assertFalse(journal.current.worksheet("editor", today())["checks"])
        self.assertEqual(journal.current.state, "in-review")
        with self.assertRaises(Refusal):
            journal.current.receipt_form("owner", today())
        edit = journal.checkout()
        edit["reason"] = "Pin link-only use and item evidence"
        edit["references"] = [card_binding()]
        journal.append("edit", "author", edit)
        self.assertEqual(journal.summary()["sourcesAwaitingEvidence"], [])
        self.assertEqual(journal.current.decisions, {})
        submit(journal)
        form = complete(journal.current.worksheet("rights", today()))
        item = next(check for check in form["checks"] if check["check"] == "item")
        self.assertEqual(item["use"], "link-only")
        item["confirm"]["evidenceAndExceptions"] = False
        with self.assertRaises(Refusal):
            journal.append("assess", "rights", form)

    def test_link_and_rights_checks_cannot_be_skipped(self):
        journal = start(self.store, bilingual(), refs=[card_binding()])
        submit(journal)
        editor = complete(journal.current.worksheet("editor", today()))
        link = next(x for x in editor["checks"] if x["check"] == "link")
        self.assertEqual(link["url"], "https://example.org/card")
        self.assertNotIn("catalog", {x["target"] for x in editor["checks"]})
        link["confirm"]["reachable"] = False
        with self.assertRaises(Refusal):
            journal.append("assess", "editor", editor)
        editor["checks"].remove(link)
        journal.append("assess", "editor", editor)
        sign(journal, "language")
        sign(journal, "moderator")
        with self.assertRaises(Refusal):
            journal.current.receipt_form("owner", today())
        self.assertEqual([x["check"] for x in journal.current.worksheet("editor", today())["checks"]],
                         ["link"])
        sign(journal, "editor")
        self.assertFalse(journal.current.worksheet("editor", today())["checks"])
        sign(journal, "rights")
        self.assertEqual(journal.current.state, "in-review")
        sign(journal, "editor")
        self.assertEqual(journal.current.state, "approved")

    def test_approval_cannot_authorize_the_wrong_bytes_or_be_replayed(self):
        journal = start(self.store, bilingual(), refs=[card_binding()])
        approve(journal)
        review = journal.current
        for who in ("author", "editor", "rights", "language", "moderator"):
            with self.assertRaises(Refusal):
                review.receipt_form(who, today())
        with self.assertRaises(Refusal):
            review.verify_authorization(today())
        receipt = review.receipt_form("owner", today())
        receipt.update(commit="c" * 40, channel="test", basis="Fictitious decision", allowDistribution=True)
        for key, value in (("commit", "1234567"), ("allowDistribution", 1), ("allowDistribution", False),
                           ("basis", " "), ("channel", ""), ("catalogDigest", "wrong"), ("snapshot", "old")):
            with self.subTest(key=key), self.assertRaises(Refusal):
                journal.append("authorize", "owner", {**receipt, key: value})
        journal.append("authorize", "owner", receipt)
        self.assertEqual(journal.current.verify_authorization(today()), receipt["catalogDigest"])
        with self.assertRaises(Refusal):
            journal.append("authorize", "owner", receipt)
        with self.assertRaises(Refusal):
            journal.current.verify_authorization("2100-01-01")
        changed = journal.checkout()
        changed["catalog"]["rights"][1]["basis"] = "Recheck the citation permission."
        changed["reason"] = "Test correction"
        journal.append("edit", "author", changed)
        self.assertFalse(journal.current.decisions)
        self.assertIsNone(journal.current.authorization)
        impact = journal.summary()["impact"]
        self.assertTrue({"source:card", "claim:marker", "claim:marker@pt-BR", "concept:marker", "concept:marker@pt-BR"}
                        <= set(impact["reviewImpact"]))
        with self.assertRaises(Refusal):
            journal.append("authorize", "owner", receipt)

    def test_real_authority_import_is_never_a_draft_operation(self):
        draft = task_catalog()
        draft["editorial"]["state"] = "in-review"
        with self.assertRaises(Refusal):
            start(self.store, draft)
        self.assertFalse(self.store.exists())
        journal = start(self.store, bilingual(), refs=[card_binding()])
        approve(journal)
        signed = journal.current._approved(journal.current.decisions, today())
        row = owners(signed)["concept:marker@pt-BR"]["editorial"]["approval"]
        self.assertEqual(row["reviewer"], "Test-only editor")
        self.assertIn("pt-BR · Test-only language", row["languageQualification"])
        for mode in ("draft", "published"):
            signed["mode"] = mode
            with self.assertRaises(Refusal):
                start(self.store.parent / "other", signed)
            with self.assertRaises(Refusal):
                journal.append("edit", "author", {**journal.checkout(), "catalog": signed, "reason": "Test"})

    def test_pending_license_example_and_stale_translation_block_approval(self):
        for case in ("pending", "example", "stale"):
            draft = task_catalog()
            if case == "pending":
                draft["rights"][0]["license"] = "pending"
            elif case == "example":
                draft["mode"] = "example"
            else:
                owners(draft)["concept:marker"]["editorial"]["revision"] = 2
            journal = start(self.store.parent / case, draft)
            self.assertTrue(journal.current.holds)
            submit(journal)
            with self.assertRaises(Refusal):
                sign(journal, "editor")

    def test_high_risk_needs_the_exact_specialty_for_original_and_translation(self):
        for tier, role in (("medical", "clinician"), ("safety", "specialist")):
            draft = bilingual()
            rows = owners(draft)
            for key in ("claim:marker", "claim:marker@pt-BR", "concept:marker", "concept:marker@pt-BR"):
                rows[key]["editorial"]["risk"] = tier
            journal = start(self.store.parent / tier, draft, refs=[card_binding()])
            submit(journal)
            tasks = journal.current.worksheet(role, today())["checks"]
            self.assertEqual({x["target"] for x in tasks},
                             {"claim:marker", "claim:marker@pt-BR", "concept:marker", "concept:marker@pt-BR"})
            self.assertTrue(all("specialistScopeAndSafety" in x["confirm"] for x in tasks))
            with self.assertRaises(Refusal):
                journal.append("assess", "editor", {"snapshot": journal.current.snapshot,
                                                     "actor": "editor", "checks": tasks})
            for actor in ("editor", "language", "moderator", "rights", role, "editor"):
                sign(journal, actor)
            self.assertEqual(journal.current.state, "approved")
            rows["concept:marker"]["editorial"]["risk"] = "standard"
            with self.assertRaises(Invalid):
                start(self.store, draft)

    def test_withdraw_notice_stops_preflight_and_forbids_unsafe_restore(self):
        journal = start(self.store, bilingual(), refs=[card_binding()])
        approve(journal)
        authorize(journal)
        data = {"version": 1, "target": "source:card", "revision": 1, "category": "rights",
                "notice": "Fictitious withdrawal.", "replacement": None}
        for bad in ({"revision": 2}, {"target": "source:absent"}, {"replacement": "source:card"},
                    {"replacement": "external"}, {"notice": ""}):
            with self.assertRaises(Refusal):
                journal.append("withdraw", "moderator", {**data, **bad})
        with self.assertRaises(Refusal):
            journal.append("withdraw", "author", data)
        journal.append("withdraw", "moderator", data)
        self.assertEqual(journal.current.state, "withdrawn")
        with self.assertRaises(Refusal):
            journal.current.verify_authorization(today())
        edit = journal.checkout()
        edit["reason"] = "Test repair"
        owners(edit["catalog"])["claim:marker"]["label"]["en"] = "Unrelated"
        with self.assertRaises(Refusal):
            journal.append("edit", "author", edit)
        owners(edit["catalog"])["source:card"]["editorial"]["author"] = "New test alias"
        edit["references"][0]["revision"] = 2
        with self.assertRaisesRegex(Refusal, "withdrawn material"):
            journal.append("edit", "author", edit)
        owners(edit["catalog"])["source:card"]["url"] = "https://example.org/replacement"
        edit["references"][0]["resource"]["url"] = "https://example.org/replacement"
        journal.append("edit", "author", edit)
        self.assertEqual(journal.current.state, "draft")
        with self.assertRaises(Refusal):
            journal.append("restore", "author", {"snapshot": journal.current.snapshot,
                                                  "version": 1, "reason": "Unsafe rollback"})
        self.assertEqual(Journal.open(self.store).summary(), journal.summary())

    def test_review_cannot_follow_an_in_memory_change_of_material_or_roster(self):
        journal = start(self.store, bilingual(), refs=[card_binding()])
        approve(journal)
        journal.current.catalog["records"][0]["summary"]["en"] += " A different statement."
        with self.assertRaises(Refusal):
            journal.current.proof("owner", today())
        journal = Journal.open(self.store)
        journal.team["language"]["qualification"] = "Another fictitious qualification"
        with self.assertRaises(Refusal):
            journal.current.receipt_form("owner", today())

    def test_concurrent_edits_and_tampered_history_fail_closed(self):
        original = start(self.store)
        rival = Journal.open(self.store)
        submit(original)
        with self.assertRaises(ValueError):
            submit(rival)
        self.assertEqual(rival.current.state, "draft")
        with self.assertRaises(Refusal):
            Journal.open(self.store, expected=rival.head)
        self.assertEqual(Journal.open(self.store, expected=original.head).summary(), original.summary())
        path = self.store / "00000001.json"
        value = read_json(path)
        value["event"]["data"]["catalog"]["records"][0]["label"]["en"] = "Changed"
        save(path, value)
        with self.assertRaises(Refusal):
            Journal.open(self.store)
        value["digest"] = fingerprint(value["event"])
        save(path, value)
        with self.assertRaises(Refusal):
            Journal.open(self.store)

    def test_fresh_journal_and_unrelated_fix_cannot_reuse_a_review(self):
        one = start(self.store)
        other = start(self.store.parent / "other")
        self.assertNotEqual(one.head, other.head)
        submit(one)
        submit(other)
        form = complete(one.current.worksheet("language", today()))
        with self.assertRaises(Refusal):
            other.append("assess", "language", form)
        issue = {"snapshot": one.current.snapshot, "target": "source:card", "revision": 1,
                 "category": "evidence", "basis": "Fictional request"}
        one.append("request", "editor", issue)
        edit = one.checkout()
        edit["reason"] = "Unrelated test correction"
        owners(edit["catalog"])["concept:marker"]["label"]["pt-BR"] = "Novo teste"
        with self.assertRaisesRegex(Refusal, "requested target"):
            one.append("edit", "author", edit)
        owners(edit["catalog"])["source:card"]["label"]["en"] = "Corrected test card"
        one.append("edit", "author", edit)
        self.assertEqual(one.current.state, "draft")
