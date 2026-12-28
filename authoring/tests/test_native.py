"""Native coverage is a publication condition, never a reader eligibility check."""

import tempfile
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path

from knowledge import bundle
from knowledge.formats import decode
from knowledge.reader import Reader

from authoring.__main__ import main
from authoring.common import Refusal, today
from authoring.editing import draft_only, omit, owners
from authoring.native import report
from authoring.tests.support import approve, authorize, bilingual, card_binding, cli, complete, sign, start, submit, task_catalog
from authoring.tests.test_library import example_binding, fictional_work


class NativeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = Path(directory.name) / "journal"

    def test_example_is_previewable_but_cannot_meet_native_coverage(self):
        output = StringIO()
        with redirect_stdout(output):
            result = main(["coverage", "--require-complete"])
        self.assertEqual(result, 1)
        data = decode(output.getvalue().encode())
        self.assertEqual(data["supported"], ["en", "pt-BR"])
        self.assertFalse(data["nativeReviewsComplete"])
        self.assertEqual(data["totals"]["en"]["missing"], 5)
        self.assertEqual(data["totals"]["pt-BR"]["missing"], 24)
        entry = next(r for r in data["items"] if r["target"] == "question:seed-outline" and r["locale"] == "en")
        self.assertTrue(any("body/en" in path for path in entry["missing"]))
        page = Reader(bundle.load(), preview=True).read("question:seed-outline/sketch", "en")
        self.assertEqual(page["levels"][0]["lang"], "pt-BR")
        self.assertTrue(page["levels"][0]["fallback"])

    def test_legacy_gap_stays_open_with_a_label_but_never_counts_as_coverage(self):
        journal = start(self.store, bilingual(), refs=[card_binding()])
        approve(journal)
        legacy = decode(journal.current.proof("owner", today()))
        # Simulate a historical M1 shape in memory only. No owner receipt or guest file.
        legacy["mode"] = "published"
        del owners(legacy)["concept:marker"]["levels"][0]["body"]["pt-BR"]
        guest = Reader(legacy).read("marker/spot", "pt-BR")
        self.assertEqual(guest["target"], "concept:marker/spot")
        passage = guest["levels"][0]
        self.assertEqual((passage["requested"], passage["lang"], passage["fallback"]),
                         ("pt-BR", "en", True))
        status = report(legacy)
        self.assertFalse(status["fieldsComplete"])
        self.assertFalse(status["nativeReviewsComplete"])
        with self.assertRaises(Refusal):
            draft_only(legacy)

    def test_approval_of_remaining_items_does_not_fill_a_missing_translation(self):
        draft = omit(bilingual(), ["concept:marker@pt-BR"])
        journal = start(self.store, draft, refs=[card_binding()])
        self.assertFalse(journal.current.fields_complete)
        submit(journal)
        for actor in ("editor", "language", "moderator", "rights"):
            sign(journal, actor)
        self.assertEqual(journal.current.state, "in-review")
        self.assertFalse(journal.current.worksheet("editor", today())["checks"])
        with self.assertRaises(Refusal):
            journal.current.receipt_form("owner", today())
        with self.assertRaises(Refusal):
            journal.current.proof("owner", today())
        self.assertFalse(journal.current.coverage()["nativeReviewsComplete"])
        # No route, account or prerequisite check was introduced in the reader.
        for locale in ("pt-BR", "en", "ar"):
            page = Reader(draft, preview=True).read("marker/spot", locale)
            self.assertEqual(page["target"], "concept:marker/spot")

    def test_a_machine_label_or_parent_locale_never_substitutes_for_a_full_edition(self):
        draft = task_catalog()
        draft["locales"]["pt"] = {"name": "Português", "dir": "ltr"}
        draft["locales"]["pt-PT"] = {"name": "Português de Portugal", "dir": "ltr"}
        concept = owners(draft)["concept:marker"]
        base = draft["translations"][0]
        for tag in ("pt", "pt-PT"):
            concept["summary"][tag] = "Exemplo fictício."
            draft["translations"].append({**deepcopy(base), "locale": tag})
        page = Reader(draft, preview=True).read("marker/spot", "pt-BR")
        self.assertEqual(page["summary"]["lang"], "pt")
        result = report(draft)
        self.assertFalse(result["fieldsComplete"])
        item = next(i for i in result["items"] if i["target"] == "concept:marker" and i["locale"] == "pt-BR")
        self.assertEqual(item["method"], "machine")
        self.assertIn("/records/2/summary/pt-BR", item["missing"])
        self.assertIn("/records/2/levels/0/body/pt-BR", item["missing"])
        self.assertFalse(item["languageReview"])

    def test_missing_path_for_every_kind_of_localized_field(self):
        result = report(bundle.load())
        paths = [path for item in result["items"] for path in item["missing"]]
        for component in ("/label/", "/summary/", "/levels/", "/body/", "/criterion/",
                          "/hints/", "/scope/", "/vocabulary/", "/why/", "/taxonomy/"):
            with self.subTest(component=component):
                self.assertTrue(any(component in p for p in paths), component)
        draft = bilingual()
        self.assertTrue(report(draft)["fieldsComplete"])
        for values, path in (
            (draft["taxonomy"]["domains"][0]["label"], "/taxonomy/domains/0/label/pt-BR"),
            (draft["links"][0]["why"], "/links/0/why/pt-BR"),
            (draft["records"][1]["scope"], "/records/1/scope/pt-BR"),
            (draft["records"][2]["levels"][0]["body"], "/records/2/levels/0/body/pt-BR"),
        ):
            old = values.pop("pt-BR")
            bundle.export(draft)
            self.assertTrue(any(path in row["missing"] for row in report(draft)["items"]))
            values["pt-BR"] = old

    def test_explicit_foreign_body_cannot_masquerade_as_a_portuguese_passage(self):
        draft = bilingual()
        body = owners(draft)["concept:marker"]["levels"][0]["body"]
        body["pt-BR"] = [{"text": "One mark.", "lang": "en", "dir": "ltr"}]
        bundle.export(draft)
        result = report(draft)
        self.assertFalse(result["fieldsComplete"])
        self.assertIn("no native text", str(result["items"]))
        body["pt-BR"] = ["Uma ficha de teste chamada ", {"text": "Marker", "lang": "en", "dir": "ltr"},
                         " com a expressão ", {"text": "2 × 1", "lang": "zxx", "dir": "ltr"}]
        journal = start(self.store, draft, refs=[card_binding()])
        self.assertTrue(journal.current.fields_complete)
        submit(journal)
        form = complete(journal.current.worksheet("language", today()))
        task = next(x for x in form["checks"] if x["target"] == "concept:marker@pt-BR")
        self.assertEqual(task["embeddedText"], [
            {"level": "spot", "index": 1, "lang": "en", "nativeTextAlongside": True}])
        task["confirm"]["embeddedNamesAndExpressions"] = False
        with self.assertRaises(Refusal):
            journal.append("assess", "language", form)
        draft["locales"]["pt-BR"]["dir"] = "rtl"
        self.assertFalse(report(draft)["fieldsComplete"])
        self.assertIn("/locales/pt-BR/dir", str(report(draft)))

    def test_private_review_can_finish_while_the_reader_cannot_build(self):
        for case in ("embedded-language", "initial-language"):
            draft = bilingual()
            if case == "embedded-language":
                owners(draft)["concept:marker"]["levels"][0]["body"]["pt-BR"] = [
                    "Uma ficha chamada ", {"text": "Marker", "lang": "en", "dir": "ltr"}]
            else:
                draft["defaultLocale"] = "pt-BR"
            journal = start(self.store.parent / case, draft, refs=[card_binding()])
            approve(journal)
            self.assertTrue(journal.current.coverage()["nativeReviewsComplete"])
            self.assertEqual(journal.current.state, "approved")
            self.assertEqual(journal.summary()["atlasHolds"][0]["issue"], case)
            self.assertTrue(journal.current.proof("owner", today()))
            with self.assertRaisesRegex(Refusal, "Atlas"):
                journal.current.receipt_form("owner", today())

    def test_tables_activities_and_vocabulary_need_real_counterparts(self):
        draft = bundle.load()
        table = owners(draft)["learning-object:two-checks"]["representation"]
        table["rows"][0][0] = "An English-only observation"
        table["columns"][0].pop("pt-BR", None)
        table["caption"].pop("pt-BR", None)
        bundle.export(draft)
        report_rows = report(draft)["items"]
        row = next(r for r in report_rows if r["target"] == "learning-object:two-checks" and r["locale"] == "pt-BR")
        gaps = " ".join(row["missing"])
        self.assertIn("/columns/0/pt-BR", gaps)
        self.assertIn("/caption/pt-BR", gaps)
        self.assertIn("/rows/0/0", gaps)

    def test_complete_text_still_requires_both_decisions_on_every_machine_field(self):
        draft = bilingual()
        draft["locales"]["ar"] = {"name": "العربية", "dir": "rtl"}
        journal = start(self.store, draft, refs=[card_binding()])
        self.assertTrue(journal.current.coverage()["fieldsComplete"])
        self.assertFalse(journal.current.coverage()["nativeReviewsComplete"])
        submit(journal)
        sign(journal, "editor")
        row = next(x for x in journal.current.coverage()["items"]
                   if x["target"] == "concept:marker" and x["locale"] == "pt-BR")
        self.assertTrue(row["subjectReview"])
        self.assertFalse(row["languageReview"])
        checks = complete(journal.current.worksheet("language", today()))
        bad = deepcopy(checks)
        machine = next(x for x in bad["checks"] if x["target"] == "concept:marker@pt-BR")
        machine["confirm"]["nativeUseInContext"] = False
        with self.assertRaises(Refusal):
            journal.append("assess", "language", bad)
        for actor in ("language", "rights", "moderator", "editor"):
            sign(journal, actor)
        result = cli("coverage", "--store", self.store, "--require-complete")
        self.assertTrue(result["nativeReviewsComplete"])
        self.assertEqual(result["totals"], {"en": {"reviewed": 4}, "pt-BR": {"reviewed": 4}})
        with self.assertRaises(Refusal):
            journal.current.verify_authorization(today())
        authorize(journal)
        self.assertTrue(journal.current.verify_authorization(today()))
        update = journal.checkout()
        update["catalog"]["records"][2]["summary"]["en"] += " Updated."
        update["reason"] = "New wording test"
        journal.append("edit", "author", update)
        now = journal.current.coverage()
        self.assertEqual(now["totals"]["pt-BR"]["stale"], 1)
        self.assertFalse(now["nativeReviewsComplete"])
        self.assertFalse(any(row["languageReview"] or row["subjectReview"] for row in now["items"]))

    def test_media_needs_both_supported_alternatives_but_cannot_grant_distribution(self):
        item = fictional_work()
        item["kind"] = "video"
        draft, binding = example_binding(item)
        draft = bilingual()
        draft["locales"]["ar"] = {"name": "العربية", "dir": "rtl"}
        fields = {"en": "Test", "pt-BR": "Teste"}
        binding.update(use="redistribute", scope="Test-only", asset={
            "sha256": "1" * 64, "alternative": fields, "captions": fields, "transcript": fields})
        journal = start(self.store, draft, refs=[binding])
        self.assertTrue(journal.current.coverage()["fieldsComplete"])
        self.assertTrue(journal.current.holds)
        with self.assertRaises(Refusal):
            approve(journal)
        binding["asset"]["captions"] = {"en": "Test"}
        self.assertFalse(report(draft, [binding])["fieldsComplete"])
        with self.assertRaises(Refusal):
            start(self.store.parent / "other", draft, refs=[binding])
        del binding["asset"]["captions"]
        for value in (binding, {k: v for k, v in binding.items() if k != "asset"}):
            result = report(draft, [value])
            self.assertFalse(result["fieldsComplete"])
            gaps = [path for row in result["items"] for path in row["missing"]]
            self.assertIn("asset/captions/en", gaps)
            self.assertIn("asset/captions/pt-BR", gaps)
