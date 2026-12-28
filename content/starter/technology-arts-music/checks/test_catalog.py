"""Keep the ordinary v1 draft, citations and language diagnostics in agreement."""

import subprocess
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.parse import urlsplit

from accessibility.publication import catalog_checks
from authoring import library, native
from knowledge import bundle, catalog
from knowledge.formats import ROOT, Invalid
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parents[1]
LANGS = {"en", "pt-BR"}


class Starter(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = bundle.load(HERE)
        cls.reader = Reader(cls.package, preview=True)
        cls.records = {r["id"]: r for r in cls.package["records"]}

    def test_scope_and_direct_access_to_every_level(self):
        self.assertEqual(Counter(key.split(":")[0] for key in self.records),
                         {"concept": 18, "question": 5, "skill": 4, "pathway": 3, "project": 3,
                          "learning-object": 8, "claim": 19, "source": 17})
        self.assertEqual((self.package["mode"], self.package["access"]), ("draft", "free-unconditional"))
        self.assertEqual({d["id"] for d in self.package["taxonomy"]["domains"]},
                         {"technology-engineering", "arts-media", "music"})
        self.assertTrue(all(key.split(":")[1].startswith("tam-") for key in self.records))
        self.assertTrue(all(r["id"].startswith("tam-") for r in self.package["rights"]))
        self.assertFalse(any(r.get("aliases") for r in self.records.values()))
        clauses = Counter(e["type"] for e in self.package["links"])
        self.assertEqual(clauses, {"association": 41, "application": 26, "soft-foundation": 9, "evidence": 23})
        steps = {key for row in self.records.values() for key in row.get("steps", [])}
        self.assertEqual(steps, {r["id"] for r in self.records.values() if r.get("levels") and not r.get("steps")})
        for row in self.records.values():
            key = row["id"]
            if key.startswith("concept:"):
                self.assertEqual([l["id"] for l in row["levels"]], ["idea", "detail"])
                for lang in LANGS:
                    for term in row["vocabulary"][lang]:
                        self.assertIn(key, {hit["id"] for hit in self.reader.meanings(term, lang)})
            elif key.startswith("pathway:"):
                self.assertTrue(row["optional"])
                self.assertTrue(row["steps"][0].startswith("question:"))
            elif key.startswith("project:"):
                self.assertEqual(len(row["hints"]), 3)
            for level in row.get("levels", []):
                for lang in LANGS:
                    address = key + "/" + level["id"]
                    selected = self.reader.read(address, lang)
                    self.assertEqual((selected["target"], selected["levels"][0]["lang"]), (address, lang))
        self.assertEqual(self.reader.meanings("grafico de barras", "pt-BR")[0]["id"], "concept:tam-baseline")
        self.assertEqual(self.reader.meanings("compasso", "pt-BR")[0]["id"], "concept:tam-meter")

    def test_complete_fields_and_absent_reviews(self):
        rows = [self.package, *self.records.values(), *self.package["translations"]]
        self.assertEqual({r["editorial"]["state"] for r in rows}, {"draft"})
        originals = {"catalog": self.package, **self.records}
        revised = {"catalog", "concept:tam-captions"}
        for item in self.package["translations"]:
            key = item["target"]
            original = originals[key]
            expected = 2 if key in revised else 1
            self.assertEqual((original["editorial"]["revision"], item["sourceRevision"],
                              item["editorial"]["revision"]), (expected,) * 3, key)
        self.assertFalse(any("approval" in r["editorial"] for r in rows))
        self.assertEqual({t["method"] for t in self.package["translations"]}, {"machine"})
        self.assertEqual(sum(r["editorial"]["risk"] == "safety" for r in self.records.values()), 14)
        result = catalog_checks(self.package)
        self.assertEqual((result["lessonRecords"], result["depths"], result["requiredFields"]), (41, 85, 501))
        self.assertFalse(result["catalogReadyForRenderedChecks"])
        self.assertEqual(len(result["rightsPending"]), 4)
        self.assertEqual(set(result["languages"]), LANGS)
        for edition in result["languages"].values():
            self.assertTrue(edition["matchingUI"])
            for key in ("missing", "unavailable", "checkEmbeddedText", "vocabularyFallback", "lessonsWithTextGaps"):
                self.assertEqual(edition[key], [])
            self.assertEqual(set(edition["needsLanguageReview"]), set(self.records) | {"catalog"})
        coverage = native.report(self.package)
        self.assertEqual(coverage["totals"], {lang: {"unreviewed": 78} for lang in LANGS})
        self.assertTrue(coverage["fieldsComplete"])
        self.assertFalse(coverage["nativeReviewsComplete"])

    def test_caption_timing_and_two_explanations_for_zero(self):
        for lang, timing, cancellation, inputs in (
            ("en", "synchronized with the audio", "3 and −3 cancel", "both inputs are zero"),
            ("pt-BR", "em sincronia com o áudio", "3 e −3 se anulam", "as duas entradas valem zero"),
        ):
            with self.subTest(lang=lang):
                lesson = self.reader.read("concept:tam-captions/idea", lang)
                self.assertIn("claim:tam-caption", lesson["details"]["claims"])
                self.assertIn(timing, lesson["summary"]["text"])
                scene = self.reader.read("question:tam-silence/scene", lang)
                edge, = (e for e in scene["links"] if e["to"] == "concept:tam-mix")
                self.assertTrue(edge["advisory"])
                self.assertEqual((edge["why"]["lang"], edge["why"]["fallback"]), (lang, False))
                self.assertIn(cancellation, edge["why"]["text"])
                self.assertIn(inputs, edge["why"]["text"])

    def test_source_traceability_and_reference_only_use(self):
        rights = {r["id"]: r for r in self.package["rights"]}
        sources = library.shelf(self.package)
        self.assertEqual(len(sources), 17)
        self.assertEqual(len({s["url"] for s in sources}), len(sources))
        self.assertEqual({s["locatorRights"] for s in sources},
                         {key for key, right in rights.items() if right["use"] == "reference"})
        cited = set()
        for source in sources:
            reference = rights[source["locatorRights"]]
            self.assertEqual(reference["license"], "citation-only")
            self.assertTrue(reference["basis"] and reference["credit"])
            self.assertEqual((source["use"], source["resource"]), ("link-only", None))
            self.assertEqual(urlsplit(source["url"]).scheme, "https")
            self.assertTrue(source["evidence"])
            self.assertEqual(set(source["title"]), LANGS)
            for item in source["evidence"]:
                self.assertTrue(item["locator"].strip())
                self.assertEqual(set(item["why"]), LANGS)
                self.assertEqual(item["stance"], "supports")
                cited.add(item["claim"])
        used = {k for r in self.records.values() for k in r.get("claims", ())}
        self.assertEqual(used, cited)
        self.assertEqual(cited, {k for k in self.records if k.startswith("claim:")})

    def test_incomplete_language_and_changed_provenance_are_detected(self):
        broken = deepcopy(self.package)
        key = "learning-object:tam-call-log"
        rep = next(r["representation"] for r in broken["records"] if r["id"] == key)
        rep["columns"][1].pop("pt-BR")
        catalog.validate(broken)  # A permissible draft fallback still fails native coverage.
        self.assertIn([key, "columns/1"], catalog_checks(broken)["languages"]["pt-BR"]["missing"])
        self.assertFalse(native.report(broken)["fieldsComplete"])
        mixed = deepcopy(self.package)
        table = next(r["representation"] for r in mixed["records"] if r["id"] == key)
        table["rows"][0][1] = "yes"
        catalog.validate(mixed)
        self.assertFalse(native.report(mixed)["fieldsComplete"])
        self.assertEqual(catalog_checks(mixed)["languages"]["en"]["checkEmbeddedText"],
                         [[key, "rows/0/1", None, "unlocalized"]])
        self.assertEqual(native.report(mixed)["totals"]["en"]["missing"], 1)
        changed = deepcopy(self.package)
        changed["translations"][0]["sourceRevision"] += 1
        with self.assertRaisesRegex(Invalid, "invalid source revision"):
            catalog.validate(changed)

    def test_round_trip_and_guest_refusal(self):
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            Reader(self.package)
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            raw = directory / "bundle.json"
            raw.write_bytes(bundle.export(self.package))
            bundle.unpack(bundle.load(raw), directory / "source")
            self.assertEqual(bundle.load(directory / "source"), self.package)
            self.assertFalse((directory / "source" / "reconciliation.json").exists())
            guest = subprocess.run([sys.executable, "-B", "-m", "reader", "--catalog", HERE, directory / "site"],
                                   capture_output=True, cwd=ROOT)
            self.assertEqual(guest.returncode, 2)
            self.assertIn(b"validated published", guest.stderr)
            self.assertFalse((directory / "site").exists())
