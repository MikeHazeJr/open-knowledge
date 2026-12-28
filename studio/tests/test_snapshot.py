"""Cross-check the actual v1 wire with M1. All cases are fictional and in memory."""

import json
import subprocess
import unittest
from random import Random

from knowledge import learner
from knowledge.formats import ROOT, Invalid, encode, has_text

NOW = "2028-02-29T01:00:00Z"
FIRST = "question:first-leaves/compare/seed-leaf"
OTHER = "concept:not-installed/deep"


def javascript(code, data):
    result = subprocess.run(
        ["node", "--input-type=module", "-e", """
        import { serialize, restore, change, resume, hasText } from './learner.mjs';
        import { readFile } from './session.mjs';
        import { readFileSync } from 'node:fs';
        const input = JSON.parse(readFileSync(0, 'utf8'));
        const output = value => process.stdout.write(JSON.stringify(value));
        """ + code],
        input=json.dumps(data).encode(), cwd=ROOT / "studio", capture_output=True, check=True,
    )
    return json.loads(result.stdout)


class SnapshotTests(unittest.TestCase):
    def test_all_unicode_code_points_follow_the_reference_visible_text_rule(self):
        # Unicode revisions disagree on whether newer symbols like U+1FAE9
        # count as visible evidence by themselves. Compare all transitions.
        expected = []
        previous = False
        for code in range(0x110000):
            visible = has_text(chr(code))
            if visible != previous:
                expected.append(code)
                previous = visible
        actual = javascript("""
            const changes = [];
            let previous = false;
            for (let code = 0; code < 0x110000; code++) {
              const visible = hasText(String.fromCodePoint(code));
              if (visible !== previous) changes.push(code);
              previous = visible;
            }
            output(changes);
        """, None)
        self.assertEqual(actual, expected)

    def test_same_bytes_as_reference_in_both_directions(self):
        state = {**learner.empty(), "recordHistory": True}
        state = learner.visit(state, FIRST, NOW)
        state = learner.visit(state, OTHER, "0001-01-01T00:00:00Z")
        state["bookmarks"] = [OTHER, FIRST]
        state["selfReports"] = [{"at": NOW, "target": FIRST, "reflection": 'جذر\nA "colon": \\n : 🍃'}]
        state["demonstrations"] = [
            {"at": NOW, "target": "skill:bound-an-event", "activity": kind,
             "criterion": "Identifique os limites", "evidence": "De A a B\ncafe\u0301\t🍃"}
            for kind in ["explain", "apply", "create"]
        ]
        expected = learner.export(state)
        wire, newest, forgotten = javascript("""
            const state = restore(input);
            output([serialize(state), resume(state),
                    serialize(change(state, {type: 'forget', target: 'question:first-leaves'}))]);
        """, expected.decode())
        self.assertEqual(wire.encode(), expected)
        self.assertEqual(learner.restore(wire.encode()), state)
        self.assertEqual(newest, learner.resume(state))
        self.assertEqual(learner.restore(forgotten.encode()), learner.forget(state, "question:first-leaves"))

    def test_matches_reference_rejections_without_echo(self):
        event = {"target": FIRST, "at": NOW}
        valid = encode({**learner.empty(), "visits": [event]}).decode()
        cases = [
            b"{}", b"invalid", b"\xef\xbb\xbf" + valid.encode(), b"\xff",
            valid.replace('"at":', '"a\\u0074":"secret","at":').encode(),
            valid.replace('"visits":', '"visits":[],"visits":').encode(),
            valid.replace('"visits":', '"unexpected":"secret","visits":').encode(),
            valid.replace(NOW, "date").encode(),
            encode({**learner.empty(), "bookmarks": [FIRST, FIRST]}),
            encode({**learner.empty(), "format": "open-knowledge.learner/2"}),
            encode({**learner.empty(), "recordHistory": "false"}),
        ]
        for date in ("0000-01-01T00:00:00Z", "2028-02-29T24:00:00Z", "2026-02-29T00:00:00Z",
                     "2026-13-01T00:00:00Z", "2026-02-28T00:00:60Z", NOW + "\n"):
            cases.append(encode({**learner.empty(), "visits": [{**event, "at": date}]}))
        for target in ("#"+FIRST, "which-leaves", "concept:bad\n", "concept:bad/../secret",
                       "concept:bad/one/two/three", "flag:secret", "https://example.invalid"):
            cases.append(encode({**learner.empty(), "bookmarks": [target]}))
        for text in ("", "  ", "\u0301", "\u200b", "\u2066\u2069", "\u2800", "\u3164",
                     "\u115f", "\u1160", "\uffa0", "\ud800", "a\udfff"):
            for key, item in [("selfReports", {**event, "reflection": text}),
                              ("demonstrations", {**event, "activity": "apply", "criterion": text,
                                                  "evidence": "secret"}),
                              ("demonstrations", {**event, "activity": "create", "criterion": "secret",
                                                  "evidence": text})]:
                cases.append(json.dumps({**learner.empty(), key: [item]}).encode())
        for raw in cases:
            with self.assertRaisesRegex(Invalid, "^invalid private state$"):
                learner.restore(raw)
        results = javascript("""
            output(input.map(bytes => {
              try { readFile('learner', Uint8Array.from(bytes)); return 'accepted'; }
              catch (err) { return err.message; }
            }));
        """, [list(case) for case in cases])
        self.assertEqual(results, ["Invalid private file"] * len(cases))

    def test_v1_extension_proposal_is_refused_by_both_readers(self):
        # These are negative compatibility probes. Never emit one as a learner file.
        state = {**learner.empty(), "recordHistory": True}
        state = learner.visit(state, FIRST, NOW)
        probes = [{**state, extra: []} for extra in
                  ("notes", "collections", "projects", "credentials", "streaks", "access")]
        probes.append({**state, "visits": [{**state["visits"][0], "locale": "pt-BR"}]})
        for proposal in probes:
            with self.assertRaises(Invalid):
                learner.export(proposal)
        self.assertEqual(javascript("""
            output(input.map(s => {
              try { serialize(s); return true; } catch { return false; }
            }));
        """, probes), [False] * len(probes))

    def test_generated_fictional_snapshots_retain_spelling_utc_bounds_and_order(self):
        rng = Random(5)
        words = [
            "cafe\u0301", "Raiz", "جذر", "संकेत", "東京", "🍃", "A\nB", 'alfa:\\"',
            "\u2028XX\u2029", "a\u2066X\u2069b", "\x00\n:valid+\b", '""::{}',
        ]
        targets = [
            "question:which-root/context/plant", "concept:polynomial-root/substitute",
            "project:uninstalled/stage", "source:fictional-ref", "pathway:looking-for-leaves/detour", "claim:sample",
        ]
        times = ["0001-01-01T00:00:00Z", "1900-01-31T23:59:59Z", "2000-02-29T01:23:45Z",
                 "2026-12-28T03:59:59Z", "9999-12-31T23:59:59Z"]
        cases = []
        for _ in range(160):
            state = learner.empty()
            state["recordHistory"] = rng.choice([True, False])
            state["bookmarks"] = rng.sample(targets, rng.randrange(len(targets) + 1))
            for _ in range(rng.randrange(8)):
                event = {"target": rng.choice(targets), "at": rng.choice(times)}
                state["visits"].append(event)
                state["selfReports"].append({**event, "reflection": "|".join(rng.sample(words, 4))})
                state["demonstrations"].append({
                    **event, "activity": rng.choice(["explain", "apply", "create"]),
                    "criterion": rng.choice(words), "evidence": rng.choice(words),
                })
            cases.append(learner.export(state).decode())
        result = javascript("output(input.map(raw => serialize(restore(raw))));", cases)
        self.assertEqual(cases, result)
