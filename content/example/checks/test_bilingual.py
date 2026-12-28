"""Compare the two example editions without approving either of them."""

from collections import Counter
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from accessibility.publication import catalog_checks
from activities.language_review import TARGETS, issues
from authoring.native import report as editorial_report
from content.example.checks.inspection_plan import inspection_plan
from knowledge import bundle, inventory, revisions
from knowledge.formats import Invalid
from knowledge.reader import Reader
from offline.coverage import translatable_fields
from offline.package import build as offline_build
from reader.__main__ import build as atlas_build

DRAFT = bundle.EXAMPLE / "bilingual"
LANGUAGES = ("en", "pt-BR")
STAGES = "learning-object:seedling-stages"
ROOT = "concept:plant-root"


def fields(data):
    # M6 counts required maps separately from the optional search vocabulary.
    result = {(target, name): values for target, name, values in translatable_fields(data)}
    for row in data["records"]:
        if "vocabulary" in row:
            result[row["id"], "vocabulary"] = row["vocabulary"]
    return result


class BilingualExample(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = bundle.load()
        cls.draft = bundle.load(DRAFT)
        cls.reader = Reader(cls.draft, preview=True)

    def test_only_the_missing_text_and_its_provenance_changed(self):
        before = fields(self.base)
        restored = deepcopy(self.draft)
        after = fields(restored)
        self.assertEqual(before.keys(), after.keys())
        self.assertEqual(len(after), 178)
        added = Counter()
        for key, values in after.items():
            self.assertTrue(set(LANGUAGES) <= values.keys(), key)
            for lang in values.keys() - before[key].keys():
                added[lang, key[1] == "vocabulary"] += 1
                del values[lang]
        self.assertEqual(added, {("en", False): 13, ("pt-BR", False): 99, ("en", True): 2})

        # Project back onto the partial fixture. This compares every existing string,
        # URL, source locator, table cell, edge, alias, anchor and right.
        self.assertEqual((self.base["mode"], restored["mode"]), ("example", "draft"))
        restored["mode"] = "example"
        root = next(r for r in restored["records"] if r["id"] == ROOT)
        root["editorial"]["revision"] -= 1
        restored["translations"] = self.base["translations"]
        self.assertEqual(restored, self.base)

    def test_original_and_translation_revisions_are_independent(self):
        owners = {"catalog": self.draft, **{r["id"]: r for r in self.draft["records"]}}
        previous = {(r["target"], r["locale"]): r for r in self.base["translations"]}
        current = {(r["target"], r["locale"]): r for r in self.draft["translations"]}
        self.assertTrue(previous.keys() <= current.keys())
        self.assertEqual(len(current.keys() - previous.keys()), 24)
        corrected = {("claim:seedling-milestones", "en"), ("claim:water-swelling", "pt-BR")}
        self.assertTrue(corrected <= current.keys() - previous.keys())
        for key, version in current.items():
            original = owners[key[0]]
            self.assertEqual(version["method"], "machine")
            self.assertEqual(version["sourceLocale"], original["sourceLocale"])
            self.assertEqual(version["sourceRevision"], original["editorial"]["revision"])
            if key in corrected:
                self.assertEqual((version["sourceRevision"], version["editorial"]["revision"]), (1, 2), key)
            elif key not in previous:
                self.assertEqual(version["editorial"]["revision"], 1, key)
            else:
                expected = deepcopy(previous[key])
                if key[0] == ROOT or (key[1] == "pt-BR" and key[0] in {
                    "catalog", "concept:cotyledon", "concept:true-leaf", "question:first-leaves"
                }):
                    expected["editorial"]["revision"] += 1
                    expected["sourceRevision"] = original["editorial"]["revision"]
                self.assertEqual(version, expected, key)
        for item in [*owners.values(), *current.values()]:
            self.assertEqual(item["editorial"]["state"], "draft")
            self.assertNotIn("approval", item["editorial"])
        impact = revisions.compare(self.base, self.draft)
        self.assertEqual([key for key in impact["changed"] if "@" not in key], [ROOT])
        self.assertIn("question:which-root", impact["reviewImpact"])

    def test_both_editions_preserve_the_portuguese_original_and_its_term(self):
        route = STAGES + "/compare/folha"
        prior = Reader(self.base, preview=True).read(route, "en")["levels"][0]
        self.assertTrue(prior["fallback"])
        self.assertEqual(prior["lang"], "pt-BR")
        for lang, word, measure, root in (("en", "germination", "2.5 cm", "root"),
                                          ("pt-BR", "germinacao", "2,5 cm", "raiz")):
            self.assertIn(STAGES, {r["id"] for r in self.reader.meanings(word, lang)})
            self.assertEqual({r["id"] for r in self.reader.meanings(root, lang)},
                             {ROOT, "concept:polynomial-root"})
            page = self.reader.read("germinacao-e-folhas/compare/folha", lang)
            self.assertEqual(page["target"], route)
            depth = page["levels"][0]
            self.assertEqual((depth["sourceLocale"], depth["lang"], depth["fallback"]),
                             ("pt-BR", lang, False))
            self.assertIn(measure, depth["body"][0])
            term = depth["body"][1]
            self.assertEqual((term["target"], term["returnTo"]),
                             ("concept:true-leaf/distinguish", route))

    def test_coverage_is_direct_but_never_approval(self):
        report = catalog_checks(self.draft)
        self.assertEqual((report["requiredFields"], report["depths"]), (174, 19))
        self.assertEqual(report["testOnly"], ["ar", "es"])
        self.assertFalse(report["catalogReadyForRenderedChecks"])
        self.assertIn("original", report["rightsPending"])
        review = editorial_report(self.draft)
        self.assertTrue(review["fieldsComplete"])
        self.assertFalse(review["nativeReviewsComplete"])
        for lang in LANGUAGES:
            values = report["languages"][lang]
            for key in ("missing", "unavailable", "checkEmbeddedText", "vocabularyFallback"):
                self.assertEqual(values[key], [], (lang, key))
            self.assertEqual(len(values["needsLanguageReview"]), 32)
            self.assertEqual(review["totals"][lang], {"unreviewed": 32})
            shown = issues(self.reader, TARGETS.values(), lang)
            self.assertEqual(len(shown), 28)
            self.assertTrue(all(not row["needsLanguage"] and row["review"] == "draft" for row in shown))

    def test_missing_or_stale_text_cannot_be_counted_through_fallback(self):
        for condition in ("missing", "stale"):
            copy = deepcopy(self.draft)
            source = next(row for row in copy["records"] if row["id"] == STAGES)
            if condition == "missing":
                del source["levels"][0]["body"]["en"]
            else:
                source["editorial"]["revision"] += 1
            lang = catalog_checks(copy)["languages"]["en"]
            key = "missing" if condition == "missing" else "unavailable"
            self.assertIn([STAGES, "levels/compare/body"], lang[key])
            self.assertEqual(editorial_report(copy)["totals"]["en"][condition], 1)
            depth = Reader(copy, preview=True).read(STAGES + "/compare", "en")["levels"][0]
            self.assertEqual((depth["fallback"], depth["lang"]), (True, "pt-BR"))

    def test_only_three_inventory_references_change_without_earning_coverage(self):
        baseline = inventory.load()
        with self.assertRaisesRegex(Invalid, "wrong translation revision"):
            inventory.report(baseline, self.draft)
        comparison = inspection_plan()
        self.assertEqual(inventory.load(), baseline)
        changes = []
        for old, new in zip(baseline["evidence"], comparison["evidence"], strict=True):
            if old != new:
                changes.append((old["target"], old["locale"]))
                for field in old.keys() | new.keys():
                    if field not in {"revision", "translationRevision"}:
                        self.assertEqual(old[field], new[field])
        self.assertCountEqual(changes, [
            ("question:first-leaves/compare", "pt-BR"),
            (ROOT + "/functions", "en"), (ROOT + "/functions", "pt-BR"),
        ])
        totals = inventory.report(comparison, self.draft)["totals"]
        self.assertEqual((totals["draft"], totals["reviewed"], totals["published"]), (15, 0, 0))

    def test_round_trip_keeps_the_draft_out_of_guest_builds(self):
        with TemporaryDirectory() as work:
            copy = Path(work) / "editable"
            bundle.unpack(self.draft, copy)
            self.assertEqual(bundle.export(bundle.load(copy)), bundle.export(self.draft))
            output = Path(work) / "atlas"
            with self.assertRaises(Invalid):
                atlas_build(output, copy)
            self.assertFalse(output.exists())
        with self.assertRaises(Invalid):
            Reader(self.draft)
        with self.assertRaises(Invalid):
            offline_build(self.draft)
