import unittest

from knowledge.catalog import validate
from knowledge.formats import Invalid
from knowledge.reader import Reader
from tests.support import approve, edge, fixture, record, synthetic_public


class EditorialTests(unittest.TestCase):
    def test_no_unreviewed_publication_or_implicit_license(self):
        p = fixture()
        self.assertEqual(p["mode"], "example")
        self.assertEqual(p["rights"][0]["license"], "pending")
        self.assertEqual(p["rights"][1]["license"], "citation-only")
        self.assertTrue(all(row["editorial"]["state"] == "draft" for row in [p, *p["records"]]))
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(p)
        p["mode"] = "published"
        with self.assertRaisesRegex(Invalid, "rights pending"):
            validate(p)
        p["rights"] = synthetic_public()["rights"]
        with self.assertRaisesRegex(Invalid, "catalog: publication requires approval"):
            validate(p)
        approve(p["editorial"])
        with self.assertRaisesRegex(Invalid, "question:first-leaves: publication requires approval"):
            validate(p)

    def test_unreviewed_affected_records_do_not_slip_into_a_public_catalog(self):
        for state in ("draft", "in-review", "changes-requested", "withdrawn"):
            with self.subTest(state=state):
                p = synthetic_public()
                source = record(p, "source:wisconsin")["editorial"]
                source["state"] = state
                del source["approval"]
                with self.assertRaisesRegex(Invalid, "publication requires approval"):
                    Reader(p)
        p = synthetic_public()
        validate(p)
        record(p, "claim:interval")["editorial"]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "stale approval"):
            validate(p)

    def test_review_requires_basis_and_independence(self):
        draft = fixture()
        approve(draft["editorial"])
        draft["editorial"]["state"] = "draft"
        with self.assertRaisesRegex(Invalid, "approval"):
            validate(draft)
        p = synthetic_public()
        entry = record(p, "concept:true-leaf")["editorial"]
        entry["approval"]["reviewer"] = " " + entry["author"].upper()
        with self.assertRaisesRegex(Invalid, "independent reviewer"):
            validate(p)
        del entry["approval"]["basis"]
        with self.assertRaisesRegex(Invalid, "basis"):
            validate(p)
        del entry["approval"]
        with self.assertRaisesRegex(Invalid, "approval"):
            validate(p)

    def test_health_and_safety_need_qualified_review(self):
        p = synthetic_public()
        item = record(p, "concept:time-interval")
        item["domains"].append("medicine-health")
        with self.assertRaisesRegex(Invalid, "medical domain"):
            validate(p)
        item["domains"].pop()
        for risk, role in (("medical", "clinician"), ("safety", "specialist")):
            with self.subTest(risk=risk):
                entry = item["editorial"]
                entry["risk"] = risk
                approve(entry)
                with self.assertRaisesRegex(Invalid, role):
                    validate(p)
                approve(entry, role)
                with self.assertRaisesRegex(Invalid, "qualification"):
                    validate(p)
                entry["approval"]["qualification"] = "Fictional qualification for test only"
                with self.assertRaisesRegex(Invalid, "translation must carry source risk"):
                    validate(p)
                for item_translation in p["translations"]:
                    if item_translation["target"] == item["id"]:
                        item_translation["editorial"]["risk"] = risk
                        item_translation["editorial"]["approval"].update(
                            role=role, qualification="Fictional qualification for test only",
                        )
                validate(p)

    def test_claim_risk_cannot_be_downgraded_by_consumer(self):
        p = fixture()
        record(p, "claim:interval")["editorial"]["risk"] = "safety"
        with self.assertRaisesRegex(Invalid, "must carry safety"):
            validate(p)

    def test_citations_require_specific_traceable_support(self):
        p = fixture()
        evidence = edge(p, "evidence")
        for stance in ("contradicts", "qualifies"):
            evidence["stance"] = stance
            with self.assertRaisesRegex(Invalid, "no supporting evidence"):
                validate(p)
        del evidence["locator"]
        with self.assertRaisesRegex(Invalid, "locator"):
            validate(p)
        p = fixture()
        source = record(p, "source:nist")
        for url in ("http://example.org", "javascript:void(0)", "https:///invalid", "https://a@b.org/"):
            with self.subTest(url=url):
                source["url"] = url
                with self.assertRaises(Invalid):
                    validate(p)
        source["url"] = "https://example.org"
        for checked in ("2026-02-30", "2001-01-01"):
            source["checked"] = checked
            with self.assertRaises(Invalid):
                validate(p)
        p = synthetic_public()
        record(p, "source:nist")["checked"] = "2027-01-01"
        with self.assertRaisesRegex(Invalid, "postdates"):
            validate(p)

    def test_rights_for_metadata_citations_and_adaptations_are_separate(self):
        original = fixture()
        original["rights"][0]["changes"] = "Undeclared adaptation"
        with self.assertRaisesRegex(Invalid, "changes"):
            validate(original)
        p = fixture()
        row = record(p, "source:nist")
        row["locatorRights"] = "original"
        with self.assertRaisesRegex(Invalid, "reference rights"):
            validate(p)
        row["locatorRights"] = "citation"
        row["editorial"]["rights"] = "citation"
        with self.assertRaisesRegex(Invalid, "missing authored rights"):
            validate(p)
        p = synthetic_public()
        r = p["rights"][0]
        r["license"] = "citation-only"
        with self.assertRaisesRegex(Invalid, "citation rights"):
            validate(p)
        r["license"] = "CC0-1.0"
        with self.assertRaisesRegex(Invalid, "license terms"):
            validate(p)
        r.update(license="CC-BY-4.0", use="adaptation")
        with self.assertRaisesRegex(Invalid, "original"):
            validate(p)
        r["original"] = "https://example.org/original"
        with self.assertRaisesRegex(Invalid, "changes"):
            validate(p)
        r["changes"] = "Fictional revision"
        validate(p)

    def test_invented_observations_identified_in_all_formats(self):
        p = fixture()
        for item in p["records"]:
            if item["id"].startswith("learning-object:"):
                language = item["sourceLocale"]
                marker = {"en": "fictional", "pt-BR": "fictício"}[language]
                self.assertIn(marker, item["summary"][language].casefold())
        rep = record(p, "learning-object:two-checks")["representation"]
        self.assertIn("Fictional", rep["caption"]["en"])
        rep["origin"] = "experiment"
        with self.assertRaises(Invalid):
            validate(p)
