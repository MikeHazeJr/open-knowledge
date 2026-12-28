"""Exercise the same command dispatcher, readers and six files a local operator uses."""

import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from knowledge import bundle
from knowledge.formats import ROOT, Invalid, decode
from knowledge.reader import Reader

from authoring.common import read_json
from authoring.editing import owners
from authoring.tests.support import bilingual, card_binding, cli, complete, entry, save, task_catalog, team


class CommandTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.store = self.directory / "desk"
        self.form = self.directory / "private.json"

    def start(self, catalog=None):
        source = self.directory / "source"
        bundle.unpack(catalog or task_catalog(), source)
        (source / "extra.json").write_bytes(b"not a catalog")
        return cli("start", self.store, source, "--roster", save(self.form, team()), "--by", "author")

    def checkout(self, name):
        path = self.directory / name
        cli("checkout", self.store, path)
        return read_json(path)

    def apply(self, form, success=True):
        return cli("edit", self.store, save(self.form, form), "--by", "author", success=success)

    def test_create_inspect_request_correct_review_restore(self):
        initial = self.start(bilingual())
        form = self.checkout("draft.json")
        self.assertEqual(initial["snapshot"], form["snapshot"])
        catalog = form["catalog"]
        added = deepcopy(catalog["records"][2])
        added.update(id="concept:linha", aliases=["linha"], sourceLocale="pt-BR",
                     label={"pt-BR": "Linha"}, summary={"pt-BR": "Um traço nesta ficha fictícia."},
                     levels=[{"id": "ver", "label": {"pt-BR": "Observar"},
                              "body": {"pt-BR": ["Compare os traços."]}}])
        added["label"]["en"] = "Line"
        added["summary"]["en"] = "A line on this fictional card."
        added["levels"][0]["label"]["en"] = "Look"
        added["levels"][0]["body"]["en"] = ["Compare the lines."]
        catalog["records"].append(added)
        catalog["translations"].append({"target": added["id"], "locale": "en", "sourceLocale": "pt-BR",
                                        "sourceRevision": 1, "method": "machine-assisted",
                                        "editorial": entry("Test translator")})
        catalog["links"].append({"type": "association", "from": "concept:linha",
                                 "to": "concept:marker", "why": {"en": "Compare the two marks.",
                                                                 "pt-BR": "Compare as duas marcas."}})
        catalog["editorial"]["revision"] = 2
        owners(catalog)["catalog@pt-BR"]["sourceRevision"] = 2
        self.assertEqual(initial["sourcesAwaitingEvidence"], ["source:card"])
        form["references"] = [card_binding()]
        form["reason"] = "Add a test original and pin the citation."
        second = self.apply(form)
        self.assertEqual(second["version"], 2)
        self.assertEqual(second["sourcesAwaitingEvidence"], [])
        self.assertEqual(second["impact"]["changed"],
                         ["catalog", "catalog@pt-BR", "concept:linha", "concept:linha@en"])
        self.assertIn("changed", self.apply(form, success=False))
        self.assertEqual(cli("status", self.store)["head"], second["head"])
        trace = cli("status", self.store, "--target", "concept:linha")["trace"]
        self.assertEqual(trace["original"]["sourceLocale"], "pt-BR")
        citation = trace["evidence"][0]["citations"][0]
        self.assertEqual(citation["basis"]["locator"], "Test row 1")
        self.assertEqual(citation["source"]["url"], "https://example.org/card")
        self.assertEqual({r["id"] for r in trace["rights"]}, {"citation", "local"})
        cli("submit", self.store, "--by", "author", "--snapshot", second["snapshot"])
        issue = {"snapshot": second["snapshot"], "target": "concept:linha", "revision": 1,
                 "category": "language", "basis": "Clarify which card. Private test note."}
        request = cli("request", self.store, save(self.form, issue), "--by", "language")
        self.assertEqual(request["state"], "changes-requested")
        cli("submit", self.store, "--by", "author", "--snapshot", second["snapshot"], success=False)
        corrected = self.checkout("correction.json")
        self.assertNotIn("Private test note", str(corrected))
        changed_text = "Um traço na primeira ficha fictícia."
        owners(corrected["catalog"])["concept:linha"]["summary"]["pt-BR"] = changed_text
        owners(corrected["catalog"])["concept:linha"]["summary"]["en"] = "A line on the first fictional card."
        owners(corrected["catalog"])["concept:linha"]["editorial"]["revision"] = 2
        owners(corrected["catalog"])["concept:linha@en"]["sourceRevision"] = 2
        corrected["reason"] = "Specify the card."
        third = self.apply(corrected)
        self.assertEqual(third["impact"]["changed"], ["concept:linha", "concept:linha@en"])
        summary = cli("compare", self.store, 1, 2)
        self.assertEqual(summary["referencesChanged"], ["source:card"])
        self.assertNotIn("differences", summary)
        comparison = cli("compare", self.store, 2, "--target", "concept:linha@en")
        changes = {d["path"]: d for d in comparison["differences"]}
        self.assertEqual(changes["/original/summary/pt-BR"]["before"], added["summary"]["pt-BR"])
        self.assertEqual(changes["/original/summary/pt-BR"]["after"], changed_text)
        index = next(i for i, t in enumerate(trace["translations"]) if t["target"] == "concept:linha")
        self.assertEqual(changes[f"/translations/{index}/sourceRevision"]["after"], 2)
        self.assertNotIn("Private test note", str(comparison))
        for args in ((0, 2), (3, 1), (2, 4), (2, 2), (1, "--target", "unknown")):
            cli("compare", self.store, *args, success=False)
        cli("history", self.store, "--version", 0, success=False)
        cli("submit", self.store, "--by", "author", "--snapshot", third["snapshot"])
        for i, name in enumerate(("editor", "language", "rights", "moderator", "editor")):
            blank = self.directory / f"checks-{i}.json"
            cli("worksheet", self.store, blank, "--by", name)
            answers = complete(read_json(blank))
            if name == "language":
                br = next(x for x in answers["checks"] if x["target"] == "concept:linha")
                self.assertTrue(br["confirm"]["brazilianUsage"])
                self.assertEqual((br["method"], br["revision"]), ("original", 2))
            if i == 4:
                self.assertEqual([x["target"] for x in answers["checks"]], ["catalog"])
            reviewed = cli("assess", self.store, save(self.form, answers), "--by", name)
        self.assertEqual(reviewed["state"], "approved")
        proof = self.directory / "private-proof.json"
        cli("proof", self.store, proof, "--by", "author", success=False)
        cli("proof", self.store, proof, "--by", "owner")
        package = bundle.load(proof)
        self.assertEqual(package["mode"], "draft")
        br = owners(package)["concept:linha"]["editorial"]["approval"]
        self.assertEqual(br["revision"], 2)
        self.assertIn("pt-BR · Test-only language", br["languageQualification"])
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(package)
        self.assertNotIn("Private test note", str(package))
        cli("start", self.directory / "replay", proof, success=False)
        cli("preflight", self.store, "--expected", reviewed["head"], success=False)
        blank = self.directory / "owner.json"
        cli("receipt", self.store, blank, "--by", "owner")
        receipt = read_json(blank)
        self.assertIs(receipt["allowDistribution"], False)
        receipt.update(commit="b" * 40, channel="test-only", basis="Fictitious decision", allowDistribution=True)
        decision = cli("authorize", self.store, save(self.form, receipt), "--by", "owner")
        check = cli("preflight", self.store, "--expected", decision["head"])
        self.assertFalse(check["distributed"])
        self.assertEqual(check["verifiedDigest"], receipt["catalogDigest"])
        draft = self.directory / "unapproved.json"
        cli("export", self.store, draft)
        self.assertNotIn(b"approval", draft.read_bytes())
        self.assertNotIn(b"Fictitious decision", draft.read_bytes())
        self.assertNotIn(b"Private test note", draft.read_bytes())
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(bundle.load(draft))
        returned = cli("restore", self.store, "2", "--by", "author", "--snapshot", third["snapshot"],
                       "--reason", "Revisit the test wording.")
        self.assertEqual((returned["state"], returned["version"], returned["decided"]), ("draft", 4, 0))
        cli("preflight", self.store, "--expected", returned["head"], success=False)
        active = cli("status", self.store, "--target", "concept:linha")["trace"]["original"]
        self.assertEqual(active["editorial"]["revision"], 3)
        self.assertEqual(active["summary"], added["summary"])
        old = cli("history", self.store, "--version", "3", "--target", "concept:linha")
        self.assertEqual(old["trace"]["original"]["summary"]["pt-BR"], changed_text)
        self.assertIn("authorize", [event["action"] for event in old["events"]])
        # Version one lacks the new stable route. It cannot replace version four.
        cli("restore", self.store, "1", "--by", "author", "--snapshot", returned["snapshot"],
            "--reason", "Unsafe rollback", success=False)
        self.assertEqual(returned["head"], cli("status", self.store)["head"])

    def test_reject_unknown_input_without_leaking_data_or_overwriting(self):
        initial = self.start()
        path = self.directory / "original.json"
        cli("export", self.store, path)
        before = path.read_bytes()
        cli("checkout", self.store, path, success=False)
        self.assertEqual(path.read_bytes(), before)
        form = self.checkout("x.json")
        form["reason"] = "Malformed test"
        form["catalog"]["private"] = "fictional-secret-marker"
        self.assertNotIn("fictional-secret-marker", self.apply(form, success=False))
        self.assertEqual(initial["head"], cli("status", self.store)["head"])
        bad = self.directory / "untrusted.json"
        bad.write_text('{"x":0,"x":1}', encoding="utf-8")
        cli("inspect", bad, success=False)
        cli("start", self.directory / "bad", save(bad, {"format": "open-knowledge.learner/1"}), success=False)
        self.assertFalse((self.directory / "bad").exists())
        cli("checkout", self.store, ROOT / "authoring" / "private.json", success=False)

    def test_module_smoke_and_ordinary_v1_roundtrip(self):
        raw = save(self.form, task_catalog())

        def invoke(*args):
            result = subprocess.run([sys.executable, "-m", *map(str, args)], cwd=ROOT,
                                    capture_output=True, check=True)
            self.assertFalse(result.stderr)
            return result.stdout

        start = decode(invoke("authoring", "start", self.store, raw))
        self.assertEqual(start["state"], "draft")
        draft = self.directory / "draft.json"
        invoke("authoring", "export", self.store, draft)
        self.assertEqual(invoke("knowledge", "export", draft), draft.read_bytes())
        self.assertEqual(bundle.load(draft), task_catalog())

    def test_import_and_explicit_original_only_selection(self):
        start = self.start()
        updated = task_catalog()
        owners(updated)["concept:marker"]["summary"]["en"] = "Changed."
        imported = cli("import", self.store, save(self.form, updated), "--by", "author",
                       "--snapshot", start["snapshot"], "--reason", "New wording")
        self.assertEqual(len(imported["holds"]), 1)
        queued = cli("status", self.store, "--queue")["translations"]
        self.assertEqual(queued[0]["currentOriginal"], 2)
        self.assertTrue(queued[0]["stale"])
        clean = cli("omit", self.store, "concept:marker@pt-BR", "--by", "author",
                    "--snapshot", imported["snapshot"], "--reason", "Hold the translation.")
        self.assertFalse(clean["holds"])
        data = self.checkout("fresh.json")
        self.assertFalse(data["catalog"]["translations"])
        self.assertNotIn("pt-BR", owners(data["catalog"])["concept:marker"]["label"])
        self.assertEqual(owners(data["catalog"])["concept:marker"]["summary"]["en"], "Changed.")
        self.assertTrue(cli("history", self.store, "--version", "2", "--target", "concept:marker")
                        ["trace"]["translations"])
