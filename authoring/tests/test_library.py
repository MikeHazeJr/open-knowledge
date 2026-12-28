"""Curator examples are bibliographic evidence only. No external files or grants."""

import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from knowledge import bundle
from knowledge.formats import Invalid
from knowledge.reader import Reader

from authoring.common import Refusal, today
from authoring.editing import owners
from authoring.library import (DISCOVERY, TERMS_BY_ID, check_bindings, check_resource, discover,
                               examples, permissions, shelf)
from authoring.review import Review
from authoring.tests.support import card_binding, cli, start, submit, task_catalog, team


def example_binding(item):
    draft = task_catalog()
    source = owners(draft)["source:card"]
    source.update(label={"en": item["title"]}, publisher=item["publisher"], url=item["url"])
    binding = {"source": source["id"], "revision": 1, "resource": item, "use": "link-only"}
    return draft, binding


def fictional_work():
    return card_binding()["resource"]


class LibraryTests(unittest.TestCase):
    def test_one_record_only_no_reviews_files_or_license_inheritance(self):
        response = {"data": {"id": 167, "title": "Biology", "edition_statement": "2e",
                             "language": "eng", "isbn13": "9781947172517", "copyright_year": 2018,
                             "url": "https://open.umn.edu/opentextbooks/textbooks/biology-2e",
                             "license": "Attribution", "reviews": ["do-not-include"],
                             "description": "do-not-include", "rating": 4.7,
                             "formats": [{"url": "https://example.org/do-not-include"}]}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "one.json"
            path.write_text(json.dumps(response), encoding="utf-8")
            result = cli("library", "--otl", path)
            self.assertNotIn("do-not-include", str(result))
            self.assertNotIn("Attribution", str(result))
            self.assertEqual(result["facts"]["metadata"]["evidence"], DISCOVERY)
            self.assertEqual(result["facts"]["metadata"]["license"], "CC0-1.0")
            self.assertEqual((result["itemRights"], result["use"]), ("unverified", "link-only"))
            path.write_text('{"data":{},"data":{}}', encoding="utf-8")
            cli("library", "--otl", path, success=False)
        for data in ([response["data"]], {**response["data"], "url": "https://example.org/"},
                     {**response["data"], "id": True}):
            with self.assertRaises(Refusal):
                discover({"data": data})

    def test_example_license_boundaries_and_source_registry(self):
        items = examples(today())
        self.assertEqual(len(items), 6)
        biology, physics, chapter, cordel, model, photo = items
        self.assertEqual(biology["metadata"]["license"], "CC0-1.0")
        self.assertEqual([item["rights"]["license"] for item in items],
                         ["CC-BY-NC-SA-4.0", "CC-BY-NC-SA-4.0", "CC-BY-4.0",
                          "CC-BY-NC-4.0", "CC0-1.0", "CC-BY-SA-4.0"])
        self.assertEqual((chapter["locale"], cordel["locale"]), ("pt-BR", "pt-BR"))
        for item in (biology, physics, cordel, photo):
            self.assertEqual(permissions(item)["remix"], "hold")
            self.assertEqual(permissions(item)["redistribute"], "hold")
        self.assertIn("review", permissions(chapter)["remix"])
        self.assertIn("contract", permissions(model)["redistribute"])
        for item in items:
            self.assertNotIn("id", item)
            draft, binding = example_binding(item)
            self.assertEqual(check_bindings(draft, [binding], today()), [])
            live = shelf(draft, [binding])
            self.assertEqual([x["source"] for x in live], ["source:card"])
            self.assertEqual(live[0]["evidence"][0]["claim"], "claim:marker")
            self.assertEqual(live[0]["use"], "link-only")
            self.assertEqual(live[0]["resource"]["edition"], item["edition"])
            self.assertFalse(any("approval" in x for x in live))
            checklist = Review(draft, [binding], "test", team(), today())
            self.assertEqual(checklist.tasks["item", "source:card"][0], "rights")
            self.assertNotIn("resource", draft)
            self.assertNotIn(b'"metadata"', bundle.export(draft))
            with self.assertRaisesRegex(Invalid, "unpublished"):
                Reader(draft)
        official = cli("library")
        self.assertEqual(len(official), 8)
        self.assertTrue(all(not row["resource"] for row in official))
        self.assertFalse(set(x["url"] for x in official) & {item["url"] for item in items})

    def test_refuse_metadata_as_item_grant_missing_credit_or_inexact_evidence(self):
        item = examples(today())[0]
        for url in (DISCOVERY, item["metadata"]["source"], item["rights"]["terms"]):
            bad = deepcopy(item)
            bad["rights"]["evidence"] = url
            with self.assertRaises(Refusal):
                check_resource(bad, today())
        for change in ({"credit": " "}, {"title": "\u200b"}, {"edition": ""}, {"identifier": ""},
                       {"url": "file:///not-used"}, {"fileData": "not-accepted"}, {"approved": True}):
            with self.assertRaises(Refusal):
                check_resource({**item, **change}, today())
        for change in ({"terms": TERMS_BY_ID["CC0-1.0"]}, {"checked": "2000-02-31"},
                       {"checked": "2099-01-01"}, {"locator": ""}, {"exceptions": "\u0301"}):
            bad = deepcopy(item)
            bad["rights"].update(change)
            with self.assertRaises(Refusal):
                check_resource(bad, today())

    def test_draft_bindings_need_exact_source_revision_title_url_and_publisher(self):
        draft, binding = example_binding(fictional_work())
        for change in ({"revision": 2}, {"revision": True}, {"source": "catalog"},
                       {"source": "claim:marker"}, {"source": "source:absent"}, {"scope": "excerpt"}):
            with self.assertRaises(Refusal):
                check_bindings(draft, [{**binding, **change}], today())
        for key in ("title", "url", "publisher"):
            bad = deepcopy(binding)
            bad["resource"][key] += "-different"
            with self.assertRaises(Refusal):
                check_bindings(draft, [bad], today())
        with self.assertRaises(Refusal):
            check_bindings(draft, [binding, binding], today())
        self.assertTrue(check_bindings(draft, [{**binding, "use": "reuse", "scope": "local"}], today()))

    def test_catalog_rights_request_accepts_corrected_private_evidence(self):
        draft, binding = example_binding(fictional_work())
        with tempfile.TemporaryDirectory() as tmp:
            journal = start(Path(tmp) / "work", draft, refs=[binding])
            submit(journal)
            journal.append("request", "rights", {
                "snapshot": journal.current.snapshot, "target": "catalog", "revision": 1,
                "category": "rights", "basis": "Check the location of the test notice."})
            edit = journal.checkout()
            edit["reason"] = "Identify the precise test rights notice"
            edit["references"][0]["resource"]["rights"]["locator"] = "Test notice 2"
            journal.append("edit", "author", edit)
            self.assertEqual(journal.current.state, "draft")
            self.assertEqual(journal.current.catalog, draft)
            self.assertNotEqual(journal.current.snapshot, edit["snapshot"])
            self.assertEqual(journal.current.decisions, {})
            delta = cli("compare", journal.path, 1, "--target", "claim:marker")
            self.assertEqual(delta["impact"], {"changed": [], "reviewImpact": []})
            self.assertEqual(delta["referencesChanged"], ["source:card"])
            self.assertEqual(delta["differences"], [
                {"path": "/references/source:card/resource/rights/locator",
                 "before": "Test notice 1", "after": "Test notice 2"}])

    def test_compatible_text_remix_requires_exact_terms_credit_and_changes(self):
        item = fictional_work()
        draft, binding = example_binding(item)
        binding.update(use="remix", scope="Rewritten test description.", right="adapt")
        right = {"id": "adapt", "use": "adaptation", "license": "CC-BY-4.0",
                 "terms": item["rights"]["terms"], "basis": "Fictional test component",
                 "original": item["url"], "credit": item["credit"], "changes": binding["scope"]}
        draft["rights"].append(right)
        owners(draft)["concept:marker"]["editorial"]["rights"] = "adapt"
        bundle.export(draft)
        self.assertEqual(check_bindings(draft, [binding], today()), [])
        self.assertTrue(check_bindings(draft, [], today()))
        for field in ("credit", "changes", "original"):
            old = right[field]
            right[field] += "-mismatch"
            with self.assertRaises(Refusal):
                check_bindings(draft, [binding], today())
            right[field] = old
        for license_id in ("CC-BY-NC-4.0", "CC-BY-SA-4.0", "CC-BY-ND-4.0", "CC-BY-NC-SA-4.0",
                           "CC0-1.0", "restricted", "unknown"):
            rights = item["rights"]
            rights["license"] = license_id
            if license_id in TERMS_BY_ID:
                rights["terms"] = TERMS_BY_ID[license_id]
            else:
                rights.pop("terms", None)
            self.assertTrue(check_bindings(draft, [binding], today()))

    def test_media_needs_alternatives_and_remains_outside_v1(self):
        item = fictional_work()
        item["kind"] = "video"
        draft, binding = example_binding(item)
        binding.update(use="redistribute", scope="Whole fictitious video.")
        with self.assertRaises(Refusal):
            check_bindings(draft, [binding], today())
        localized = {"en": "Test only", "pt-BR": "Exemplo fictício"}
        binding["asset"] = {"sha256": "e" * 64, "alternative": localized, "transcript": localized,
                            "captions": localized}
        for key in ("sha256", "transcript", "captions", "alternative"):
            bad = deepcopy(binding)
            del bad["asset"][key]
            with self.assertRaises(Refusal):
                check_bindings(draft, [bad], today())
        self.assertTrue(check_bindings(draft, [binding], today()))
        del localized["pt-BR"]
        with self.assertRaises(Refusal):
            check_bindings(draft, [binding], today())

    def test_unsupported_public_extension_is_not_a_v1_source(self):
        draft = task_catalog()
        source = owners(draft)["source:card"]
        source["edition"] = "Proposed new field"
        with self.assertRaises(Invalid):
            bundle.export(draft)
        del source["edition"]
        for name, value in (("resourceLocale", "pt-BR"), ("resourceKind", "textbook"),
                            ("resourceFormat", "pdf"), ("resourceRights", "test-rights")):
            source[name] = value
            with self.subTest(field=name), self.assertRaises(Invalid):
                bundle.export(draft)
            del source[name]
        pointer = next(row for row in draft["rights"] if row["use"] == "reference")
        pointer["resourceLicense"] = "CC-BY-4.0"
        with self.assertRaises(Invalid):
            bundle.export(draft)
        del pointer["resourceLicense"]
        draft["links"].append({"type": "further-reading", "from": "concept:marker", "to": "source:card",
                               "why": {"en": "Try a different example."}})
        with self.assertRaises(Invalid):
            bundle.export(draft)

    def test_license_summary_is_not_a_distribution_decision(self):
        summary = cli("library", "--examples")
        for case in summary:
            self.assertFalse(case["approved"])
        first = summary[0]
        self.assertIn("noncommercial", first["licenseConditions"]["redistribute"])
        self.assertIn("ShareAlike", first["licenseConditions"]["remix"])
        self.assertEqual(first["v1Policy"]["remix"], "hold")
        self.assertEqual(summary[4]["licenseConditions"]["remix"], "CC0 dedication")
        self.assertIn("contract", summary[4]["v1Policy"]["remix"])
