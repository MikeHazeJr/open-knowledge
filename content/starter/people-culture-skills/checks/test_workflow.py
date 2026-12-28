"""Run project commands in their normal modes against local scratch copies."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from knowledge import bundle, inventory, proof
from knowledge.formats import ROOT, decode, encode
from locales import controls

from reconcile import LANGS, LANE, PILOT, index, mapping, proposed_plan, trial


def cli(module, *args, check=True):
    result = subprocess.run([sys.executable, "-m", module, *args], cwd=ROOT,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and result.returncode != 0:
        raise AssertionError(result.stderr.decode())
    return result


class Workflow(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.local = bundle.load(LANE)
        (LANE / "dist").mkdir(exist_ok=True)
        cls.work = Path(cls.enterClassContext(TemporaryDirectory(dir=LANE / "dist")))

    def test_v1_commands_and_disposable_proposal(self):
        cli("knowledge", "check", LANE)
        exported = self.work / "bundle.json"
        exported.write_bytes(cli("knowledge", "export", LANE).stdout)
        editable = self.work / "editable"
        cli("knowledge", "unpack", exported, editable)
        self.assertEqual(decode(cli("knowledge", "compare", LANE, editable).stdout),
                         {"changed": [], "reviewImpact": []})
        self.assertEqual(cli("knowledge", "export", editable).stdout, exported.read_bytes())
        plan = proposed_plan(self.local, mapping())
        proposed = self.work / "proposal.json"
        proposed.write_bytes(encode(plan))
        statuses = decode(cli("knowledge", "coverage", proposed, "--catalog", LANE, "--json").stdout)
        self.assertEqual(statuses, inventory.report(plan, self.local))

    def test_authoring_commands_keep_reviews_open(self):
        target = mapping()["claimUse"]["record"]
        outcome = decode(cli("authoring", "inspect", LANE, "--target", target).stdout)
        self.assertEqual(outcome["mode"], "draft")
        self.assertEqual(outcome["duplicateCandidates"], [])
        self.assertEqual(outcome["trace"]["target"], target)
        claims = {item["claim"]["id"] for item in outcome["trace"]["evidence"]}
        self.assertEqual(claims, set(index(self.local)[target]["claims"]))
        arguments = ("--catalog", LANE)
        library = decode(cli("authoring", "library", *arguments).stdout)
        self.assertEqual({r["source"] for r in library}, {r["source"] for r in outcome["linksToVerify"]})
        self.assertTrue(all(row["evidence"] for row in library))
        report = decode(cli("authoring", "coverage", *arguments).stdout)
        self.assertTrue(report["fieldsComplete"])
        self.assertFalse(report["nativeReviewsComplete"])
        self.assertEqual(report["totals"], {lang: {"unreviewed": len(self.local["records"]) + 1}
                                            for lang in LANGS})

    def test_combined_headline_matches_m7_from_both_inputs(self):
        spec, pilot = mapping(), bundle.load(PILOT)
        combined = trial(self.local, pilot, spec)
        draft = self.work / "joint.json"
        draft.write_bytes(bundle.export(combined))
        target = spec["claimUse"]["record"]
        pair = {target, target + "@en"}
        catalog = {"catalog", "catalog@pt-BR"}
        for previous, origin, key in ((LANE, self.local, target), (PILOT, pilot, target + "@en")):
            result = decode(cli("authoring", "inspect", draft, "--previous", previous, "--target", key).stdout)
            self.assertEqual(result["mode"], "draft")
            self.assertFalse(any(t["stale"] for t in result["translations"]))
            owners = set(index(origin)) | {t["target"] + "@" + t["locale"] for t in origin["translations"]}
            changed = set(result["impact"]["changed"]) & (owners | catalog)
            self.assertEqual(changed, catalog | pair if previous == LANE else catalog)
            evidence = {item["claim"]["id"]: item for item in result["trace"]["evidence"]}
            self.assertEqual(set(evidence), set(index(combined)[target]["claims"]))
            for claim in spec["claimUse"]["claims"]:
                self.assertEqual(evidence[claim]["claim"], index(pilot)[claim])
                self.assertEqual([item["basis"] for item in evidence[claim]["citations"]],
                                 [e for e in pilot["links"] if e["from"] == claim and e["type"] == "evidence"])

    def test_offline_preview_only_and_round_trip(self):
        archive = self.work / "preview.zip"
        output = self.work / "recovered"
        args = ("--catalog", LANE)
        rejected = cli("offline", "pack", archive, *args, check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn(b"unpublished catalog", rejected.stderr)
        self.assertFalse(archive.exists())
        options = (*args, "--preview")
        plan = decode(cli("offline", "plan", *options).stdout)
        self.assertEqual(plan["mode"], "draft")
        self.assertFalse(plan["distributionAuthorized"])
        self.assertEqual(plan["citationLinks"], sum("url" in r for r in self.local["records"]))
        for lang in LANGS:
            metadata = plan["languages"][lang]
            self.assertEqual((metadata["fallbacks"], metadata["missing"]), (0, []))
            self.assertEqual(metadata["review"], {"draft": metadata["fields"]})
        cli("offline", "pack", archive, *options)
        cli("offline", "verify", archive, *options)
        cli("offline", "restore", archive, output, *options)
        self.assertEqual((output / "catalog.json").read_bytes(), bundle.export(self.local))
        self.assertEqual({p.name: p.stat().st_size for p in output.iterdir()}, plan["files"])
        self.assertEqual(archive.stat().st_size, plan["archiveBytes"])
        self.assertFalse(decode((output / "availability.json").read_bytes())["distributionAuthorized"])
        for lang in LANGS:
            filename = proof.filename(lang, self.local["defaultLocale"])
            edition = (output / filename).read_text(encoding="utf-8")
            warning = controls(lang).labels["offline.requiresConnection"]
            self.assertEqual(edition.count(warning), plan["citationLinks"])
