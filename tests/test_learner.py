import tempfile
import unittest
from pathlib import Path

from knowledge import learner
from knowledge.formats import Invalid, encode

FIRST = "question:first-leaves/compare/seed-leaf"
OTHER = "concept:cotyledon/inside"
NOW = "2026-12-28T01:00:00Z"


class PrivateTests(unittest.TestCase):
    def test_default_off_pause_resume_and_delete(self):
        state = learner.empty()
        self.assertFalse(state["recordHistory"])
        self.assertEqual(learner.visit(state, FIRST, NOW), learner.empty())
        self.assertIsNone(learner.resume(state))
        state["recordHistory"] = True
        state = learner.visit(state, FIRST, NOW)
        state = learner.visit(state, OTHER, NOW)
        self.assertEqual(learner.resume(state), OTHER)
        self.assertEqual(learner.resume(state, "LEAVES"), FIRST)
        self.assertEqual(learner.find(state, "unknown"), [])
        self.assertEqual(state["selfReports"], [])
        self.assertEqual(state["demonstrations"], [])
        state["recordHistory"] = False
        self.assertEqual(learner.visit(state, FIRST, NOW)["visits"], state["visits"])
        state = learner.forget(state, "concept:cotyledon")
        self.assertEqual(learner.resume(state), FIRST)
        self.assertEqual(learner.forget(state, FIRST)["visits"], [])

    def test_round_trip_works_without_catalog_or_account(self):
        state = learner.empty()
        state["recordHistory"] = True
        state = learner.visit(state, "concept:uninstalled/deep", NOW)
        state["bookmarks"].append(OTHER)
        state["selfReports"].append({"target": FIRST, "at": NOW, "reflection": "¿Y mañana?"})
        self.assertEqual(state["demonstrations"], [])
        state["demonstrations"].append({
            "target": "skill:bound-an-event", "at": NOW, "activity": "explain",
            "criterion": "Give the bounds", "evidence": "After check A and by check B.",
        })
        data = learner.export(state)
        with tempfile.TemporaryDirectory() as temp:
            local = Path(temp) / "example.learner.json"
            local.write_bytes(data)
            restored = learner.restore(local.read_bytes())
            local.write_bytes(learner.export(learner.forget(restored)))
            self.assertIsNone(learner.resume(learner.restore(local.read_bytes())))
        self.assertEqual(restored, state)
        self.assertEqual(learner.export(restored), data)
        cleared = learner.forget(restored)
        self.assertEqual(cleared, {**state, "visits": []})
        self.assertFalse(any(v for v in learner.empty().values() if isinstance(v, list)))
        self.assertNotIn("uninstalled", learner.export(cleared).decode())

    def test_reject_corrupt_dates_targets_and_incomplete_evidence(self):
        for key, item in [
            ("visits", {"target": "invalid", "at": NOW}),
            ("visits", {"target": FIRST, "at": "2026-02-30T00:00:00Z"}),
            ("visits", {"target": FIRST, "at": "yesterday"}),
            ("bookmarks", "https://example.org"),
            ("bookmarks", FIRST + "\n"),
            ("selfReports", {"target": FIRST, "at": NOW, "reflection": " "}),
            ("demonstrations", {"target": FIRST, "at": NOW, "activity": "explain", "criterion": "Explain"}),
            ("demonstrations", {"target": FIRST, "at": NOW, "activity": "visit", "criterion": "A", "evidence": "Read"}),
        ]:
            with self.subTest(field=key):
                state = {**learner.empty(), key: [item]}
                with self.assertRaises(Invalid):
                    learner.restore(encode(state))
                with self.assertRaises(Invalid):
                    learner.export(state)

    def test_private_evidence_needs_content_but_preserves_scripts_and_multiline_notes(self):
        sample = {"target": FIRST, "at": NOW, "activity": "create",
                  "criterion": "Explique seu desenho", "evidence": "جذر\nRaiz"}
        valid = {**learner.empty(), "demonstrations": [sample]}
        self.assertEqual(learner.restore(learner.export(valid)), valid)
        for marker in ("\u200b", "\u2066\u2069", "\u0301", "\u2800", "\u3164"):
            for group, entry in (
                ("selfReports", {"target": FIRST, "at": NOW, "reflection": marker}),
                ("demonstrations", {**sample, "criterion": marker}),
                ("demonstrations", {**sample, "evidence": marker}),
            ):
                with self.subTest(group=group, marker=marker):
                    state = {**learner.empty(), group: [entry]}
                    with self.assertRaisesRegex(Invalid, "^invalid private text$"):
                        learner.export(state)
                    with self.assertRaisesRegex(Invalid, "^invalid private state$"):
                        learner.restore(encode(state))

    def test_private_restore_errors_do_not_echo_content_or_accept_profiling(self):
        for field in ("account", "grade", "credential", "learningStyle", "access", "mastery"):
            with self.subTest(field=field):
                raw = encode({**learner.empty(), field: "private example"})
                with self.assertRaisesRegex(Invalid, "^invalid private state$"):
                    learner.restore(raw)
        for raw in (b'{}', b'{"private":1,"private":2}', b'CORRUPT', b'\xff'):
            with self.assertRaisesRegex(Invalid, "^invalid private state$"):
                learner.restore(raw)
