"""Simulated activity workpapers. Never write a public bundle, file or decision."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from knowledge import bundle
from knowledge.formats import decode
from knowledge.reader import Reader

from authoring.common import Refusal, today
from authoring.editing import owners
from authoring.journal import Journal
from authoring.tests.support import (approve, authorize, bilingual, card_binding, cli, complete, sign,
                                     start, submit)


def sample(kind="activity"):
    """Independent, intentionally tiny fictional surface for checking the review process."""
    if kind == "activity":
        en = {"controls/draw": "Draw", "instructions": "Draw a mark.", "feedback/retry": "Try again.",
              "feedback/complete": "One mark.", "alternative": "Describe a mark."}
        pt = {"controls/draw": "Desenhar", "instructions": "Desenhe uma marca.",
              "feedback/retry": "Tente novamente.", "feedback/complete": "Uma marca.",
              "alternative": "Descreva uma marca."}
    else:
        en = {"captions/first": "One mark.", "transcript": "A mark.", "alternative": "A short line.",
              "controls/play": "Play"}
        pt = {"captions/first": "Uma marca.", "transcript": "Uma marca.", "alternative": "Um traço curto.",
              "controls/play": "Reproduzir"}
    return {"id": "practice", "kind": kind, "target": "concept:marker", "level": "spot",
            "editions": {"en": {"revision": 1, "rights": "local", "sha256": "1" * 64, "fields": en},
                         "pt-BR": {"revision": 1, "rights": "local", "sha256": "2" * 64,
                                   "sourceDigest": "1" * 64, "fields": pt}}}


def attach(journal, part):
    edit = journal.checkout()
    edit["components"] = [part]
    edit["reason"] = "Review the fictitious component"
    journal.append("edit", "author", edit)


class ComponentTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)

    def new(self, name):
        return start(self.path / name, bilingual(), refs=[card_binding()])

    def test_one_missing_brazilian_retry_or_caption_is_enough_to_stop_review(self):
        for kind, field in (("activity", "feedback/retry"), ("video", "captions/first")):
            journal = self.new(kind)
            part = sample(kind)
            del part["editions"]["pt-BR"]["fields"][field]
            attach(journal, part)
            self.assertTrue(journal.summary()["requiresComponentContract"])
            report = cli("coverage", "--store", journal.path)
            gaps = [p for item in report["items"] for p in item["missing"]]
            self.assertEqual(gaps, ["/components/practice/editions/pt-BR/fields/" + field])
            self.assertFalse(report["fieldsComplete"])
            self.assertEqual(report["totals"]["en"], {"unreviewed": 4})
            self.assertEqual(report["totals"]["pt-BR"]["missing"], 1)
            with self.assertRaises(Refusal):
                approve(journal)
            with self.assertRaises(Refusal):
                journal.current.receipt_form("owner", today())

    def test_unlinked_component_unknown_grant_or_imported_decision_is_rejected(self):
        journal = self.new("bad")
        for case in ("target", "level", "grant", "approval", "hash", "duplicate", "language"):
            part = sample()
            pt = part["editions"]["pt-BR"]
            if case == "target":
                part["target"] = "concept:other"
            if case == "level":
                part["level"] = "missing"
            if case == "grant":
                pt["rights"] = "citation"
            if case == "approval":
                part["reviewed"] = True
            if case == "hash":
                pt["sha256"] = "changed"
            if case == "language":
                part["editions"]["pt-PT"] = pt
            form = journal.checkout()
            form.update(reason="Invalid component test", components=[part, part] if case == "duplicate" else [part])
            with self.subTest(case=case), self.assertRaises(Refusal):
                journal.append("edit", "author", form)
        self.assertEqual(len(journal.versions), 1)

    def test_simulation_requires_data_limits_and_controls_even_when_both_lists_omit_them(self):
        part = sample()
        part["kind"] = "simulation"
        for tag, edition in part["editions"].items():
            del edition["fields"]["controls/draw"]
            edition["fields"].update({"result": "1", "units": "cm",
                                      "reset": "Reset" if tag == "en" else "Reiniciar"})
        journal = self.new("model")
        attach(journal, part)
        result = journal.current.coverage()
        for tag in ("en", "pt-BR"):
            paths = {p for row in result["items"] if row["locale"] == tag for p in row["missing"]}
            self.assertEqual(paths, {f"/components/practice/editions/{tag}/fields/{field}"
                                     for field in ("data", "limits", "controls")})
        self.assertFalse(result["fieldsComplete"])
        self.assertTrue(journal.current.holds)

    def test_exact_component_versions_are_checked_independently_and_never_enter_v1(self):
        journal = self.new("complete")
        part = sample()
        attach(journal, part)
        submit(journal)
        for actor, criterion in (("editor", "modelAndActivityOutcomes"),
                                 ("language", "controlsFeedbackAndAlternatives"),
                                 ("rights", "completeComponentRights")):
            checks = complete(journal.current.worksheet(actor, today()))
            relevant = [check for check in checks["checks"] if criterion in check["confirm"]]
            self.assertEqual(len(relevant), 1 if actor == "rights" else 2)
            self.assertTrue(all("practice" in check["components"] for check in relevant))
            relevant[0]["confirm"][criterion] = False
            with self.assertRaises(Refusal):
                journal.append("assess", actor, checks)
            sign(journal, actor)
        sign(journal, "moderator")
        sign(journal, "editor")
        self.assertTrue(journal.current.coverage()["nativeReviewsComplete"])
        self.assertEqual(journal.current.state, "approved")
        for call in (journal.current.proof, journal.current.receipt_form):
            with self.assertRaisesRegex(Refusal, "components"):
                call("owner", today())
        output = self.path / "catalog.json"
        cli("export", journal.path, output)
        self.assertEqual(bundle.load(output), bilingual())
        self.assertNotIn("feedback/retry", output.read_text())
        previous = journal.current.snapshot
        part["editions"]["en"]["sha256"] = "3" * 64
        attach(journal, part)
        self.assertNotEqual(previous, journal.current.snapshot)
        self.assertFalse(journal.current.decisions)
        self.assertEqual(journal.current.coverage()["totals"]["pt-BR"]["stale"], 1)
        difference = cli("compare", journal.path, 2, 3, "--target", "concept:marker")
        self.assertEqual(difference["componentsChanged"], ["practice"])
        self.assertEqual(difference["differences"][0]["path"], "/components/practice/editions/en/sha256")
        cli("omit", journal.path, "concept:marker@pt-BR", "--snapshot", journal.current.snapshot,
            "--by", "author", "--reason", "Keep the original for private editing")
        new = Journal.open(journal.path)
        self.assertEqual(set(new.current.components[0]["editions"]), {"en"})
        self.assertFalse(new.current.coverage()["fieldsComplete"])

    def test_independent_failures_leave_the_last_guest_edition_intact(self):
        # Only a disposable in-memory simulation of a previously authorized release.
        prior = self.new("prior")
        approve(prior)
        authorize(prior)
        package = prior.current._approved(prior.current.decisions, today())
        package["mode"] = "published"
        old = bundle.export(package)
        expected = prior.current.verify_authorization(today())
        for case in ("feedback", "caption", "source", "rights", "language"):
            journal = self.new(case)
            edit = journal.checkout()
            edit["reason"] = "Try an incomplete test version"
            if case in ("feedback", "caption"):
                component = sample("video" if case == "caption" else "activity")
                field = "captions/first" if case == "caption" else "feedback/retry"
                del component["editions"]["pt-BR"]["fields"][field]
                edit["components"].append(component)
            elif case == "source":
                owners(edit["catalog"])["concept:marker"]["summary"]["en"] = "Changed wording."
            elif case == "rights":
                edit["catalog"]["rights"][0]["license"] = "pending"
            else:
                edit["references"][0]["resource"]["rights"]["locator"] = "New test edition notice"
            journal.append("edit", "author", edit)
            submit(journal)
            if case == "language":
                for role in ("editor", "rights", "moderator"):
                    sign(journal, role)
                self.assertFalse(journal.current.worksheet("editor", today())["checks"])
            else:
                self.assertTrue(journal.current.holds, case)
            with self.subTest(case=case), self.assertRaises(Refusal):
                journal.current.receipt_form("owner", today())
            self.assertFalse(journal.current.coverage()["nativeReviewsComplete"])
            self.assertEqual(prior.current.verify_authorization(today()), expected)
            guest = Reader(decode(old))
            for locale in ("en", "pt-BR"):
                page = guest.read("marker/spot", locale)
                self.assertEqual(page["target"], "concept:marker/spot")
                self.assertEqual(page["levels"][0]["lang"], locale)
                self.assertFalse(page["levels"][0]["fallback"])
                self.assertEqual(page["summary"]["text"], bilingual()["records"][2]["summary"][locale])
            self.assertEqual(old, bundle.export(package))
