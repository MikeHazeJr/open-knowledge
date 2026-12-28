"""Coverage describes evidence for a teaching plan, never learner progress."""

import re
import tempfile
import unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path

from knowledge import bundle, inventory
from knowledge.formats import ROOT, Invalid, decode, encode
from knowledge.reader import Reader
from tests.support import cli, fixture, record, synthetic_public


def slots(result):
    return [slot for cluster in result["clusters"] for slot in cluster["slots"]]


def linked(result, target, lang):
    return next(s for s in slots(result) if s.get("target") == target and s["locale"] == lang)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.plan = inventory.load()
        self.catalog = fixture()

    def test_requested_fields_have_editable_bilingual_plans_without_publication_claims(self):
        result = inventory.report(self.plan, self.catalog)
        self.assertEqual(result["labels"]["state"], "draft")
        self.assertEqual(result["labels"]["rights"], "pending")
        self.assertEqual(result["labels"]["translationMethod"], "machine")
        self.assertEqual(result["use"], "planning-only")
        required = set("""
            mathematics statistics data-visualization physics chemistry earth-science astronomy
            theory biology genetics microbiology ecology oceanography botany gardening
            human-physiology health veterinary-medicine psychology lab-equipment scientific-imaging
            engineering electronics software woodworking metalworking visual-arts entertainment
            music-theory orchestration mixing acoustics english reading writing poetry
            world-history political-history religious-history philosophy theology
            media-literacy debate personal-safety
        """.split())
        subjects = {row["id"] for row in result["subdomains"]}
        clusters = {row["id"]: row for row in result["clusters"]}
        self.assertTrue(required <= subjects)
        self.assertEqual(subjects, {s for row in clusters.values() for s in row["subdomains"]})
        domains = {d["id"] for d in self.catalog["taxonomy"]["domains"]}
        self.assertEqual(domains, {d for row in clusters.values() for d in row["domains"]})
        self.assertEqual(set(result["locales"]), {"en", "pt-BR"})
        for row in [*clusters.values(), *result["subdomains"]]:
            self.assertEqual(set(row["label"]), {"en", "pt-BR"})
        for row in clusters.values():
            self.assertTrue({"orientation", "explanation", "advanced"} <= set(row["depths"]))
            self.assertIn("text", row["representations"])
            self.assertGreaterEqual(len(row["representations"]), 2)
            self.assertEqual(len(row["slots"]), len(row["depths"]) * len(row["representations"]) * 2)
        self.assertEqual(clusters["safety"]["risk"], "safety")
        self.assertIn("de-escalation", clusters["safety"]["label"]["en"])
        self.assertIn("bad-faith", clusters["disagreement"]["label"]["en"])
        self.assertEqual(clusters["animals"]["risk"], "medical")
        self.assertTrue({"physics", "mathematics", "electronics", "music-theory"} <=
                        set(clusters["strings-and-waves"]["subdomains"]))
        self.assertEqual({s["status"] for s in clusters["strings-and-waves"]["slots"]}, {"planned"})
        counts = Counter(s["status"] for s in slots(result))
        self.assertEqual(result["totals"], {state: counts[state] for state in inventory.STATES})
        self.assertEqual(counts["draft"], len(self.plan["evidence"]))
        self.assertGreater(counts["planned"], counts["draft"])
        self.assertEqual((counts["reviewed"], counts["published"]), (0, 0))

    def test_localized_label_edits_and_reordering_keep_subject_and_evidence_ids(self):
        before = inventory.report(self.plan, self.catalog)
        plan = deepcopy(self.plan)
        plan["revision"] += 1
        for field in ("subdomains", "clusters"):
            plan[field].reverse()
            for row in plan[field]:
                row["label"]["pt-BR"] += " (exemplo)"
        after = inventory.report(plan, self.catalog)
        self.assertEqual(after["totals"], before["totals"])
        for field in ("subdomains", "clusters"):
            def facts(report):
                return {r["id"]: {k: value for k, value in r.items() if k != "label"}
                        for r in report[field]}
            self.assertEqual(facts(after), facts(before))
            self.assertTrue(all(row["label"]["pt-BR"].endswith(" (exemplo)") for row in after[field]))

    def test_all_curriculum_proposals_have_a_durable_cluster_and_live_topic_links(self):
        path = ROOT / "docs/curriculum.md"
        source = path.read_text()
        named = set(re.findall(r'<a name="([^"]+)">', source))
        topics = {value for value in named if re.fullmatch(r"[a-z]{2}\d{2}-[a-z]", value)}
        self.assertGreaterEqual(len(topics), 63)
        self.assertGreaterEqual(len({key.split("-")[0] for key in topics}), 28)
        mapped = [row["proposal"] for row in self.plan["clusters"] if "proposal" in row]
        self.assertCountEqual(mapped, topics)
        headings = {re.sub(r"[^a-z0-9 ]", "", h.lower()).replace(" ", "-")
                    for h in re.findall("^## (.*)$", source, re.MULTILINE)}
        links = re.findall(r"\]\(#([^)]*)\)", source)
        self.assertFalse(set(links) - named - headings)
        self.assertGreaterEqual(len(links), 148)
        rows = [line for line in source.splitlines() if line.startswith("| <a name")]
        self.assertEqual(len(rows), len(topics))
        for line in rows:
            columns = line.split("|")
            self.assertEqual(len(columns[2].split(" · ")), 3)
            self.assertTrue(columns[3].strip())
            self.assertIn(" / ", columns[4])
        self.assertGreaterEqual(sum(len(re.findall(r"\]\(#([^)]*)\)", line)) for line in rows), 126)

    def test_evidence_is_located_and_cannot_upgrade_another_language_or_depth(self):
        result = inventory.report(self.plan, self.catalog)
        activity = linked(result, "learning-object:seedling-stages/compare", "pt-BR")
        self.assertEqual(activity["status"], "draft")
        self.assertFalse(activity["reviewsComplete"])
        self.assertFalse(activity["rightsCleared"])
        self.assertEqual(set(activity["sources"]), {"source:embrapa-hortalicas", "source:nist"})
        self.assertEqual(set(activity["claims"]), {"claim:interval", "claim:seedling-milestones"})
        self.assertEqual(set(activity["rights"]), {"original", "citation"})
        self.assertFalse(any(s.get("target") == activity["target"] and s["locale"] == "en" for s in slots(result)))
        self.assertTrue(all(s["status"] == "planned" for s in slots(result) if s["depth"] == "advanced"))
        self.assertEqual(inventory.load(), self.plan)
        self.assertEqual(fixture(), self.catalog)

    def test_publication_and_review_are_derived_from_the_material_and_its_dependencies(self):
        p = synthetic_public()
        key = "learning-object:seedling-stages/compare"
        def status():
            return linked(inventory.report(self.plan, p), key, "pt-BR")["status"]
        self.assertEqual(status(), "published")
        p["mode"] = "draft"
        self.assertEqual(status(), "reviewed")
        p["rights"][0]["license"] = "pending"
        self.assertEqual(status(), "draft")
        p["rights"][0]["license"] = "CC-BY-4.0"
        for target in ("claim:seedling-milestones", "source:embrapa-hortalicas", "learning-object:seedling-stages"):
            entry = record(p, target)["editorial"]
            review = entry.pop("approval")
            entry["state"] = "in-review"
            self.assertEqual(status(), "draft")
            entry.update(state="approved", approval=review)
        pt = next(t for t in p["translations"] if t["target"] == "question:first-leaves" and t["locale"] == "pt-BR")
        pt["editorial"].pop("approval")
        pt["editorial"]["state"] = "draft"
        result = inventory.report(self.plan, p)
        self.assertEqual(linked(result, "question:first-leaves/compare", "pt-BR")["status"], "draft")
        self.assertEqual(linked(result, "question:first-leaves/compare", "en")["status"], "reviewed")

    def test_invalid_reviews_cannot_earn_coverage_or_open_as_published_knowledge(self):
        good = synthetic_public()
        full = inventory.report(self.plan, good)
        self.assertTrue(any(s["status"] == "published" and "claim:interval" in s["claims"]
                            for s in slots(full)))
        for case, reason in (("old claim", "postdates"), ("old package", "postdates"),
                             ("blank qualification", "visible"), ("same reviewer", "independent")):
            with self.subTest(case=case):
                p = deepcopy(good)
                translated = next(t["editorial"] for t in p["translations"]
                                  if t["target"] == "concept:cotyledon" and t["locale"] == "pt-BR")
                if case == "old claim":
                    record(p, "claim:interval")["editorial"]["approval"]["date"] = "2020-01-01"
                elif case == "old package":
                    p["editorial"]["approval"]["date"] = "2019-01-01"
                elif case == "blank qualification":
                    translated["approval"]["languageQualification"] = "\u200b"
                else:
                    translated["author"] = "Autoria fictícia"
                    translated["approval"]["reviewer"] = "Autoria ficti\u0301cia"
                with self.subTest(surface="coverage"), self.assertRaisesRegex(Invalid, reason):
                    inventory.report(self.plan, p)
                with self.subTest(surface="guest"), self.assertRaisesRegex(Invalid, reason):
                    Reader(p)

    def test_rejects_planning_conflicts_and_unearned_credit(self):
        for name, mutate, reason in (
            ("private data", lambda p: p.update(learner={}), "learner"),
            ("gate", lambda p: p["clusters"][0].update(requires="exam"), "requires"),
            ("duplicate subject", lambda p: p["subdomains"].append(p["subdomains"][0]), "duplicate"),
            ("duplicate cluster", lambda p: p["clusters"].append(p["clusters"][0]), "duplicate"),
            ("duplicate proposal", lambda p: p["clusters"][1].update(proposal=p["clusters"][0]["proposal"]), "duplicate"),
            ("undeclared locale", lambda p: p["locales"].append("de"), "languages"),
            ("missing label", lambda p: p["subdomains"][0]["label"].pop("pt-BR"), "planning language"),
            ("domain", lambda p: p["subdomains"][0]["domains"].append("absent"), "unknown domain"),
            ("subject", lambda p: p["clusters"][0]["subdomains"].append("absent"), "unknown subdomains"),
            ("slot", lambda p: p["evidence"].append(p["evidence"][0]), "duplicate evidence"),
            ("claim credit", lambda p: p["evidence"][0].update(status="published"), "status"),
            ("wrong axis", lambda p: p["evidence"][0].update(depth="absent"), "outside a planned"),
            ("unknown target", lambda p: p["evidence"][0].update(target="question:absent/start"), "unknown record"),
            ("wrong level", lambda p: p["evidence"][0].update(target="question:first-leaves/gone"), "unknown level"),
            ("source revision", lambda p: p["evidence"][0].update(revision=2), "evidence revision"),
            ("translation", lambda p: p["evidence"][3].update(translationRevision=8), "translation revision"),
            ("fake translation", lambda p: p["evidence"][0].update(translationRevision=1), "original"),
            ("fallback", lambda p: p["evidence"][0].update(target="learning-object:seedling-stages/compare"), "fallback"),
            ("modality", lambda p: p["evidence"][0].update(representation="diagram"), "representation mismatch"),
            ("risk", lambda p: next(c for c in p["clusters"] if c["id"] == "seed-growth").update(risk="medical"), "medical review tier"),
        ):
            with self.subTest(name=name):
                plan = deepcopy(self.plan)
                mutate(plan)
                with self.assertRaisesRegex(Invalid, reason):
                    inventory.report(plan, self.catalog)

    def test_cli_separate_summary_and_machine_report_keep_the_catalog_readable(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalog.json"
            before = bundle.export(self.catalog)
            path.write_bytes(before)
            summary = cli("coverage", "--locale", "pt-BR", "--catalog", path).stdout.decode()
            self.assertIn("Planejamento · rótulos sem revisão", summary)
            self.assertIn("Da semente às folhas verdadeiras", summary)
            self.assertIn("Explorar e explicar · Texto · rascunho · learning-object:seedling-stages/compare", summary)
            self.assertIn("Planning only", cli("coverage").stdout.decode())
            actual = cli("coverage", "--catalog", path, "--json").stdout
            self.assertEqual(actual, encode(inventory.report(self.plan, self.catalog)))
            self.assertEqual(decode(actual)["totals"]["published"], 0)
            broken = Path(folder) / "inventory.json"
            broken.write_bytes(b"bad inventory")
            cli("coverage", broken, "--catalog", path, succeeds=False)
            self.assertEqual(cli("export", path).stdout, before)
            self.assertNotIn(b"planning-only", before)
            with self.assertRaises(Invalid):
                bundle.export(self.plan)
