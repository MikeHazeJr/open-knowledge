"""Independent answers for the fictional examples, including the prose-only routes."""

from fractions import Fraction
from pathlib import Path
from unittest import TestCase

from knowledge.bundle import load

HERE = Path(__file__).resolve().parents[1]


def cues(codes, release=2, *, ready=True):
    """Return consecutive onsets and final readiness for a paper cue card."""
    result = []
    for value in codes:
        onset = ready and value >= 4
        ready = value <= release or (ready and not onset)
        result.append(int(onset))
    return result, ready


def integers(rows):
    return [tuple(int(n.replace("−", "-")) for n in row) for row in rows]


class WorkedCases(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r["id"]: r for r in load(HERE)["records"]}

    def pair(self, text, table):
        notes, chart = (self.rows["learning-object:tam-" + key] for key in (text, table))
        self.assertEqual(notes["representation"], {"kind": "text"})
        self.assertEqual(chart["representation"]["origin"], "fictional")
        self.assertEqual(notes["objective"], chart["objective"])
        self.assertEqual(notes["claims"], chart["claims"])
        self.assertEqual(notes["levels"][-1]["id"], "feedback")
        self.assertEqual(chart["levels"][-1]["id"], "feedback")
        return integers(chart["representation"]["rows"])

    def check_words(self, keys, en, pt, level=-1):
        for key in keys.split():
            row = self.rows[key]
            for lang, phrases in (("en", en), ("pt-BR", pt)):
                with self.subTest(record=key, lang=lang):
                    body = row["levels"][level]["body"][lang]
                    text = "".join(run if isinstance(run, str) else run["text"] for run in body)
                    for phrase in phrases:
                        self.assertIn(phrase, text)

    def test_cue_card_and_falsifiable_alternatives(self):
        data = self.pair("call-sheet", "call-log")
        times, readings, logged = [list(column) for column in zip(*data, strict=True)]
        self.assertEqual(times, list(range(0, 1501, 250)))
        self.assertEqual(readings, [4, 3, 4, 5, 2, 3, 4])
        expected, _ = cues(readings)
        self.assertEqual([t for t, marked in zip(times, expected) if marked], [0, 1500])
        self.assertEqual([t for t, predicted, actual in zip(times, expected, logged, strict=True)
                          if predicted != actual], [500])
        self.assertEqual(cues(readings, release=3)[0], logged)
        self.assertEqual([t for t, n, mark in data if (n >= 4) != mark], [750])
        readings[1] = 2
        self.assertEqual(cues(readings)[0], logged)
        self.assertEqual(cues([4, 3, 4])[0], [1, 0, 0])
        self.assertEqual(cues([4, 2, 4])[0], [1, 0, 1])
        self.assertEqual([cues([v])[0][0] for v in (3, 4, 5)], [0, 1, 1])
        self.assertEqual([cues([v], ready=False)[1] for v in (1, 2, 3)], [True, True, False])
        keys = "learning-object:tam-call-sheet learning-object:tam-call-log"
        terms = ["250 ms", "500 ms", "750 ms"]
        self.check_words(keys, terms, terms)
        self.check_words("learning-object:tam-call-log", [", ".join(map(str, expected))],
                         [", ".join(map(str, expected))])
        self.check_words("learning-object:tam-call-sheet", ["0 and 1,500 ms", "limit of 3"],
                         ["0 e 1.500 ms", "igual a 3"])

    def test_inclusive_views_and_sound_caption(self):
        data = self.pair("view-notes", "view-chart")
        bird, bell = {2, 3, 4}, {7, 8}
        stage = set(range(1, 10))
        self.assertEqual(stage - bird - bell, {1, 5, 6, 9})
        frames = [set(range(a, b + 1)) for _, a, b in data]
        self.assertEqual(frames, [stage, bird, {4, 5, 6, 7, 8}, {5, 6}])
        self.assertEqual([len(f & bird) for f in frames], [3, 3, 1, 0])
        self.assertEqual([len(f & bell) for f in frames], [2, 0, 2, 0])
        self.assertEqual([n for n, f in enumerate(frames, 1) if bell <= f and set() < f & bird < bird], [3])
        self.check_words("learning-object:tam-view-chart learning-object:tam-view-notes",
                         ["3, 3, 1 and 0", "2, 0, 2 and 0", "Bell rings", "props"],
                         ["3, 3, 1 e 0", "2, 0, 2 e 0", "Sino toca", "objetos de cena"])

    def test_beat_starts_grouping_and_end(self):
        data = self.pair("pulse-notes", "pulse-chart")
        self.assertEqual([i for i, t, bow in data], list(range(1, 7)))
        self.assertEqual([t for i, t, bow in data], list(range(0, 3000, 500)))
        self.assertEqual([i for i, t, bow in data if bow], list(range(1, 7, 3)))
        self.assertEqual([t for i, t, bow in data if bow], [0, 1500])
        self.assertEqual(list(range(1, 7, 2)), [1, 3, 5])
        for bpm, start, end in ((120, 1500, 3000), (60, 3000, 6000), (90, 2000, 4000)):
            beat = Fraction(60000, bpm)
            self.assertEqual((3 * beat, 6 * beat), (start, end))
        self.check_words("learning-object:tam-pulse-chart learning-object:tam-pulse-notes",
                         ["1 and 4", "1, 3 and 5", "3,000 ms", "6,000 ms"],
                         ["1 e 4", "1, 3 e 5", "3.000 ms", "6.000 ms"])
        self.check_words("concept:tam-tempo", ["90 beats", "2 seconds"], ["90 batidas", "2 segundos"])

    def test_signed_mono_sums_at_two_gains(self):
        data = self.pair("mix-notes", "mix-chart")
        self.assertEqual([t for t, x, y in data], [1, 2, 3])
        self.assertEqual([Fraction(x, 2) + y for t, x, y in data], [0, 3, 0])
        self.assertEqual([x + y for t, x, y in data], [3, 5, -1])
        self.check_words("learning-object:tam-mix-notes learning-object:tam-mix-chart",
                         ["0, 3 and 0", "3, 5 and −1", "loud"],
                         ["0, 3 e 0", "3, 5 e −1", "volume"])

    def test_bin_widths_and_bar_lengths(self):
        readings = [Fraction(41, 10), Fraction(49, 10)]
        for bits, expected in ((3, [4, 4]), (4, [8, 9])):
            width = Fraction(8, 2**bits)
            self.assertEqual([n // width for n in readings], expected)
        self.check_words("concept:tam-quantization", ["4.1", "4.9", "code 4"],
                         ["4,1", "4,9", "código 4"], level=0)
        whole, visible = (8, 6), (4, 2)
        self.assertEqual([Fraction(*bars) for bars in (whole, visible)], [Fraction(4, 3), 2])
        self.assertEqual([a - b for a, b in (whole, visible)], [2, 2])
        self.check_words("concept:tam-baseline", ["four thirds", "still 2"], ["quatro terços", "igual a 2"])
