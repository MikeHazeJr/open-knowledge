"""Exercise real pinned drafts, local inspections and strict guest entry points."""

import unittest
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from accessibility.publication import catalog_checks
from content.starter.compilation import compiler
from knowledge.catalog import validate
from knowledge.formats import Invalid, decode, encode
from knowledge.reader import Reader
from knowledge.revisions import compare
from offline.package import build as offline_build
from reader.__main__ import build as guest_build

TABLE = "learning-object:stage-data"
HEADLINE = "learning-object:pcs-headline"


class Compilation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = decode(compiler.MANIFEST.read_bytes())
        cls.inputs = [compiler.read_input(pin) for pin in cls.manifest["inputs"]]
        cls.raw, cls.report = compiler.assemble(cls.manifest, cls.inputs)
        cls.draft = decode(cls.raw)
        cls.rows = {r["id"]: r for r in cls.draft["records"]}
        cls.preview = Reader(cls.draft, preview=True)

    def test_pins_standalone_validation_and_stable_ids(self):
        self.assertEqual(sha256(self.raw).hexdigest(),
                         "fe16b77b1dabfb772eeba9b345155549d824817e47e96506d71049cc265232b2")
        self.assertEqual(self.draft["taxonomy"], self.inputs[0][0]["taxonomy"])
        originals = []
        for pin, (pkg, _) in zip(self.manifest["inputs"], self.inputs, strict=True):
            validate(pkg)  # Every original claim and locator resolves inside its own catalog.
            self.assertEqual(sha256(encode(pkg)).hexdigest(), pin["catalogSha256"])
            originals.extend(pkg["records"])
        self.assertEqual(len(self.rows), 508)
        self.assertEqual(list(self.rows), [r["id"] for r in originals])
        self.assertEqual(sum(len(r.get("aliases", [])) for r in originals), 39)
        self.assertEqual(self.report["concepts"], 122)
        self.assertEqual([sum(r["id"].startswith("concept:") for r in p["records"])
                          for p, _ in self.inputs], [47, 20, 18, 18, 19])
        for original in originals:
            if original["id"] != HEADLINE:
                self.assertEqual(self.rows[original["id"]], original)

    def test_proposed_associations_in_both_directions_and_languages(self):
        self.assertEqual((len(self.draft["links"]), self.report["pilotAssociations"]), (638, 42))
        for (_, proposal), count in zip(self.inputs[1:], (14, 9, 12, 7), strict=True):
            links = proposal["pilotLinks"] if isinstance(proposal, dict) else proposal
            self.assertEqual(len(links), count)
            for proposed in links:
                edge = proposed.get("edge", proposed)
                self.assertIn(edge, self.draft["links"])
                for lang in ("en", "pt-BR"):
                    for a, b in (("from", "to"), ("to", "from")):
                        page = self.preview.neighborhood(edge[a], lang, limit=638)
                        why, = [x["link"]["why"] for x in page["items"]
                                if x["record"]["id"] == edge[b] and x["direction"] == "symmetric"]
                        self.assertFalse(why["fallback"])
                        self.assertEqual(why["text"], edge["why"][lang])
        queries = [
            ("meter", "en", {"concept:mpt-unit", "concept:tam-meter"}),
            ("vies de selecao", "pt-BR", {"concept:mpt-selection", "concept:pcs-selection"}),
        ]
        for word, lang, ids in queries:
            self.assertEqual({m["id"] for m in self.preview.meanings(word, lang)}, ids)

    def test_one_fictional_table_and_revision_bound_references(self):
        table = self.rows[TABLE]["representation"]
        self.assertEqual(table["origin"], "fictional")
        self.assertEqual([k for k, r in self.rows.items()
                          if r.get("representation", {}).get("rows") == table["rows"]], [TABLE])
        self.assertEqual({e["from"] for e in self.draft["links"]
                          if e["to"] == TABLE and e["type"] == "association"},
                         {"question:mpt-bars", "question:lph-sun", "concept:tam-baseline", HEADLINE})
        prior = self.inputs[-1][0]
        row = deepcopy(next(r for r in prior["records"] if r["id"] == HEADLINE))
        self.assertEqual(row["editorial"]["revision"], 1)
        row["claims"].extend(["claim:mass-and-stage", "claim:dry-mass", "claim:event-window"])
        row["editorial"]["revision"] = 2
        self.assertEqual(self.rows[HEADLINE], row)
        edition = compiler.translation(self.draft, HEADLINE)
        self.assertEqual((edition["locale"], edition["sourceRevision"], edition["editorial"]["revision"]),
                         ("en", 2, 2))
        with self.assertRaisesRegex(Invalid, "headline references"):
            compiler.attach_claims(deepcopy(self.draft), self.inputs[-1][1]["claimUse"])

    def test_headline_dependents_still_need_review(self):
        changes = compare(self.inputs[-1][0], self.draft)
        dependents = {"pathway:pcs-verify", "project:pcs-bulletin"}
        self.assertEqual(set(changes["reviewImpact"]), dependents | {d + "@pt-BR" for d in dependents})
        self.assertIn(HEADLINE + "@en", changes["changed"])
        self.assertIn(HEADLINE, changes["changed"])

    def test_one_ibge_resource_two_independent_evidence_trails(self):
        self.assertEqual((self.report["starterSourceRecords"], self.report["starterDistinctSourceURLs"]),
                         (84, 83))
        self.assertEqual((self.report["sourceRecords"], self.report["distinctSourceURLs"]), (129, 128))
        evidence = [e for e in self.draft["links"] if e["type"] == "evidence"]
        expected = [e for p, _ in self.inputs for e in p["links"] if e["type"] == "evidence"]
        self.assertEqual(evidence, expected)
        self.assertEqual(len(evidence), 189)
        shared = self.report["sharedCitation"]
        self.assertEqual(shared["use"], "citation-only")
        self.assertEqual(len({c["locator"] for c in shared["citations"]}), 2)
        for member in shared["citations"]:
            source = self.rows[member["source"]]
            self.assertEqual(source["url"], shared["url"])
            self.assertEqual(source["locatorRights"], member["locatorRights"])
            self.assertIn((member["claim"], member["source"], member["locator"]),
                          [(e["from"], e["to"], e["locator"]) for e in evidence])
        changed = deepcopy(self.manifest["sharedCitation"])
        changed["citations"][0]["claim"] = changed["citations"][1]["claim"]
        with self.assertRaisesRegex(Invalid, "citation evidence"):
            compiler.citation_counts(self.draft, changed)

    def test_bilingual_fields_do_not_authorize_publication(self):
        check = catalog_checks(self.draft)
        self.assertEqual((check["lessonRecords"], check["depths"], check["requiredFields"]),
                         (252, 528, 3017))
        self.assertFalse(check["catalogReadyForRenderedChecks"])
        self.assertTrue(self.report["fieldsComplete"])
        self.assertFalse(self.report["nativeReviewsComplete"])
        for lang in ("en", "pt-BR"):
            edition = check["languages"][lang]
            for key in ("missing", "unavailable", "checkEmbeddedText", "vocabularyFallback"):
                self.assertEqual(edition[key], [])
            self.assertEqual(len(edition["needsLanguageReview"]), 509)
            self.assertEqual(self.report["languageStatus"][lang], {"unreviewed": 509})
        self.assertEqual(Counter(r["editorial"]["risk"] for r in self.rows.values()),
                         {"standard": 450, "safety": 32, "medical": 26})

    def test_rights_and_compilation_holds(self):
        originals = [r for p, _ in self.inputs for r in p["rights"]]
        self.assertEqual(self.draft["rights"], originals + [self.manifest["selection"]["rights"]])
        self.assertEqual(Counter(r["license"] for r in self.draft["rights"]),
                         {"pending": 9, "citation-only": 115})
        self.assertEqual(self.draft["access"], "free-unconditional")
        self.assertEqual(self.draft["mode"], "draft")
        for owner, revision in ((self.draft, 8), (compiler.translation(self.draft, "catalog"), 6)):
            edit = owner["editorial"]
            self.assertEqual((edit["rights"], edit["risk"], edit["state"], edit["revision"]),
                             ("trial-compilation", "medical", "draft", revision))
        # Surface the independent compilation hold first, without granting any input rights.
        changed = dict(self.draft, mode="published", rights=self.draft["rights"][::-1])
        with self.assertRaisesRegex(Invalid, "trial-compilation: rights pending"):
            validate(changed)

    def test_guest_reader_guest_build_and_offline_distribution_refuse(self):
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            Reader(self.draft)
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            offline_build(self.draft)
        with TemporaryDirectory() as root:
            source, output = Path(root, "draft.json"), Path(root, "guest")
            source.write_bytes(self.raw)
            with self.assertRaisesRegex(Invalid, "unpublished catalog"):
                guest_build(output, source)
            self.assertFalse(output.exists())

    def test_drift_and_permission_changes_stop_compilation(self):
        pin = self.manifest["inputs"][1]
        for field, replacement, message in (("commit", "HEAD", "invalid input pin"),
                                             ("commit", "0" * 40, "cannot read"),
                                             ("catalogSha256", "0" * 64, "catalog digest"),
                                             ("proposalSha256", "0" * 64, "association proposal")):
            with self.assertRaisesRegex(Invalid, message):
                compiler.read_input(dict(pin, **{field: replacement}))
        unsafe = deepcopy(self.manifest)
        unsafe["selection"]["distributionPermission"] = "unknown"
        with self.assertRaisesRegex(Invalid, "inspection only"):
            compiler.assemble(unsafe, self.inputs)
        changed = deepcopy(self.manifest)
        changed["selection"]["rights"]["license"] = "citation-only"
        with self.assertRaisesRegex(Invalid, "unexpected rights decision"):
            compiler.assemble(changed, self.inputs)
        broken = deepcopy(self.inputs)
        broken[1][1][0]["type"] = "application"
        with self.assertRaisesRegex(Invalid, "unexpected pilot association"):
            compiler.assemble(self.manifest, broken)
        broken = deepcopy(self.inputs)
        broken[1][0]["taxonomy"]["domains"][0]["label"]["en"] += "?"
        with self.assertRaisesRegex(Invalid, "incompatible pilot taxonomy"):
            compiler.assemble(self.manifest, broken)
        stale = deepcopy(self.draft)
        compiler.translation(stale, HEADLINE)["sourceRevision"] = 1
        with self.assertRaisesRegex(Invalid, "stale translation"):
            compiler.draft_only(stale)
