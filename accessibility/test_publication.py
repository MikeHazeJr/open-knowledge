"""A preview may succeed while the same material still fails the publication checks."""

from copy import deepcopy
import unittest

from accessibility.fixtures import cli
from accessibility.publication import catalog_checks, check_matrix, check_rendered, required_parts
from knowledge import bundle
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load()

    def test_preview_success_and_completeness_failure_are_independent(self):
        result = cli("accessibility.publication", "--preview", "--require-ready", success=False)
        report = decode(result.stdout)
        self.assertIn(b"incomplete catalog", result.stderr)
        self.assertEqual(report, catalog_checks(self.catalog))
        self.assertFalse(report["catalogReadyForRenderedChecks"])
        self.assertEqual(len(report["originalsNeedingLanguageReview"]), 32)
        self.assertEqual(report["rightsPending"], ["original"])
        self.assertEqual(report["required"], ["en", "pt-BR"])
        self.assertEqual(report["testOnly"], ["ar", "es"])
        self.assertEqual((report["lessonRecords"], report["depths"]), (16, 19))
        for lang, count, gaps in (("en", 13, 2), ("pt-BR", 99, 10)):
            item = report["languages"][lang]
            self.assertEqual(len(item["editions"]), 19)
            self.assertTrue(all(version["locale"] == lang for version in item["editions"]))
            self.assertEqual(len(item["missing"]), count)
            self.assertEqual(len(item["lessonsWithTextGaps"]), gaps)
            self.assertTrue(item["matchingUI"])
            self.assertTrue(item["needsLanguageReview"])
        target = "learning-object:seedling-stages"
        self.assertIn([target, "levels/compare/body"], report["languages"]["en"]["missing"])
        self.assertNotIn(target, report["languages"]["pt-BR"]["lessonsWithTextGaps"])
        self.assertIn(target, report["languages"]["pt-BR"]["needsLanguageReview"])
        self.assertIn([target, "pt-BR"], report["languages"]["en"]["vocabularyFallback"])
        self.assertTrue(Reader(self.catalog, preview=True).read(target, "en")["label"]["fallback"])

    def test_additional_official_language_is_additive_and_needs_every_depth(self):
        report = catalog_checks(self.catalog, additional=("ar", "ar", "pt-PT"))
        self.assertEqual(report["required"], ["en", "pt-BR", "ar", "pt-PT"])
        self.assertEqual(report["testOnly"], ["es"])
        arabic = report["languages"]["ar"]
        self.assertIn(["concept:cotyledon", "levels/investigate/label"], arabic["missing"])
        self.assertTrue(any(item[3] == "en" for item in arabic["checkEmbeddedText"]))
        self.assertFalse(any(item[3] == "zxx" for item in arabic["checkEmbeddedText"]))
        regional = report["languages"]["pt-PT"]
        self.assertFalse(regional["declared"])
        self.assertFalse(regional["matchingUI"])
        self.assertEqual(len(regional["missing"]), report["requiredFields"])

    def test_withdrawn_translation_and_literal_table_words_need_attention(self):
        changed = deepcopy(self.catalog)
        trans = next(t for t in changed["translations"]
                     if t["locale"] == "pt-BR" and t["target"] == "concept:cotyledon")
        trans["editorial"]["state"] = "withdrawn"
        table = next(r for r in changed["records"] if r["id"] == "learning-object:two-checks")
        table["representation"]["rows"][0][0] = "four"
        Reader(changed, preview=True)
        info = catalog_checks(changed)["languages"]["pt-BR"]
        self.assertIn(["concept:cotyledon", "label"], info["unavailable"])
        self.assertIn([table["id"], "rows/0/0", None, "unlocalized"], info["checkEmbeddedText"])

    def test_source_change_and_missing_rights_fail_independently_of_guest_resolution(self):
        # Unapproved test material stays in local preview. No approval record is created.
        original = Reader(self.catalog, preview=True)
        target = "concept:cotyledon/inside"
        before = original.read(target, "pt-BR")
        changed = deepcopy(self.catalog)
        source = next(r for r in changed["records"] if r["id"] == "concept:cotyledon")
        source["summary"]["en"] += " (draft revision)"
        source["editorial"]["revision"] += 1
        self.assertTrue(Reader(changed, preview=True).read(target, "pt-BR")["label"]["fallback"])
        info = catalog_checks(changed)["languages"]["pt-BR"]
        self.assertIn(["concept:cotyledon", "summary"], info["unavailable"])
        entry = next(row for row in info["editions"] if row["target"] == target)
        self.assertEqual((entry["sourceRevision"], entry["basedOnRevision"], entry["editionRevision"]), (2, 1, 1))
        missing = deepcopy(self.catalog)
        missing["rights"] = [r for r in missing["rights"] if r["id"] != "original"]
        with self.assertRaisesRegex(Invalid, "rights"):
            Reader(missing, preview=True)
        self.assertEqual(original.read(target, "pt-BR"), before)
        self.assertFalse(before["label"]["fallback"])

    def test_missing_even_one_component_fails_and_visible_fallback_never_counts(self):
        required = required_parts(navigation=["skip", "language", "back"], examples=["first"],
                                  terms=["leaf"], vocabulary=["first"], hints=["first"], feedback=["retry"],
                                  activities=["prediction"], figures=["counts"], videos=["walkthrough"],
                                  simulations=["grid"], separate_model_text=True)
        self.assertIn("video/walkthrough/captions", required)
        self.assertIn("figure/counts/description", required)
        self.assertIn("activity/prediction/feedback", required)
        self.assertIn("simulation/grid/prediction", required)
        self.assertIn("simulation/grid/model", required)
        # Arbitrary test strings exercise structural assertions only. They carry no approvals.
        seen = {key: {"text": "Teste", "lang": "pt-BR", "fallback": False} for key in required}
        def check(data, selected="pt-BR", target="example/compare"):
            return check_rendered(required, data, locale="pt-BR", selected=selected,
                                  destination="example/compare", actual_destination=target)
        self.assertEqual(check(seen), len(required))
        for key in required:
            reduced = dict(seen)
            del reduced[key]
            with self.assertRaisesRegex(Invalid, "missing text"):
                check(reduced)
        for change in ({"lang": "en"}, {"lang": "pt-PT"}, {"fallback": True}, {"text": "\u200b"},
                       {"embedded": ["en"]}, {"fallback": None}):
            with self.assertRaises(Invalid):
                check({**seen, "body": {**seen["body"], **change}})
        with self.assertRaisesRegex(Invalid, "language"):
            check(seen, selected="en")
        with self.assertRaisesRegex(Invalid, "passage"):
            check(seen, target="example")
        with self.assertRaisesRegex(Invalid, "unlisted"):
            check({**seen, "new-activity": seen["body"]})
        with self.assertRaisesRegex(Invalid, "navigation"):
            required_parts(navigation=[])

    def test_missing_entire_depth_language_or_table_cannot_escape_sample_checks(self):
        targets = [r["id"] + "/" + level["id"] for r in self.catalog["records"] for level in r.get("levels", [])]
        table = "learning-object:two-checks/predict"
        with self.assertRaisesRegex(Invalid, "every lesson depth"):
            check_matrix(self.catalog, {}, {})
        inventory = {path: required_parts(navigation=["language"]) for path in targets}
        with self.assertRaisesRegex(Invalid, "missing or unexpected"):
            check_matrix(self.catalog, inventory, {})
        # This shape test uses placeholders, contains no review evidence, and never publishes.
        def views():
            return {(lang, path): {"selected": lang, "destination": path, "parts": {
                slot: {"lang": lang, "fallback": False, "text": text} for slot in inventory[path]
            }} for lang, text in (("en", "Test"), ("pt-BR", "Teste")) for path in targets}
        with self.assertRaisesRegex(Invalid, "missing table inventory"):
            check_matrix(self.catalog, inventory, views())
        inventory[table] = required_parts(navigation=["language"], tables=["observations"])
        data = views()
        self.assertEqual(check_matrix(self.catalog, inventory, data), 38)
        with self.assertRaisesRegex(Invalid, "ar"):
            check_matrix(self.catalog, inventory, data, additional=("ar",))
        del data["pt-BR", table]["parts"]["table/observations/headers"]
        with self.assertRaisesRegex(Invalid, "headers"):
            check_matrix(self.catalog, inventory, data)
        del data["pt-BR", table]
        with self.assertRaisesRegex(Invalid, "missing or unexpected"):
            check_matrix(self.catalog, inventory, data)

    def test_shared_activity_slots_are_stable_when_model_text_is_combined(self):
        parts = required_parts(navigation=["model"], simulations=["string"])
        self.assertEqual({item.split("/")[-1] for item in parts if item.startswith("simulation/")},
                         {"instructions", "controls", "result", "description", "data"})
