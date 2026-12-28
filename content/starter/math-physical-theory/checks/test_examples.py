"""Recompute the fictional examples from their inputs, in both editions."""

import re
from collections import Counter
from fractions import Fraction
from itertools import pairwise, permutations, product
from pathlib import Path
from unittest import TestCase

from knowledge import bundle
from knowledge.formats import ROOT

STARTER = Path(__file__).resolve().parents[1]
LANGUAGES = ("en", "pt-BR")


def words(body):
    return "".join(run if isinstance(run, str) else run["text"] for run in body)


def numbers(text, locale):
    # These examples write the same numbers in their two local conventions.
    text = text.replace("10,000" if locale == "en" else "10.000", "10000")
    digits = re.findall(r"[+−]?\d+(?:[.,]\d+)?", text)
    return [value.replace(",", ".") if locale == "pt-BR" else value for value in digits]


class WorkedExamples(TestCase):
    @classmethod
    def setUpClass(cls):
        package = bundle.load(STARTER)
        cls.rows = {r["id"]: r for r in package["records"]}
        cls.reasons = {(e["from"], e["to"]): e["why"] for e in package["links"]}

    def table(self, key):
        card = self.rows["learning-object:mpt-" + key + "-table"]
        rep = card["representation"]
        self.assertEqual(rep["origin"], "fictional")
        for lang, marker in zip(LANGUAGES, ("fictional", "fictíci")):
            self.assertIn(marker, rep["caption"][lang].lower())
        self.assertTrue(all(v.isascii() and v.isdigit() for row in rep["rows"] for v in row))
        return [list(map(int, row)) for row in rep["rows"]]

    def passage(self, key, level, lang):
        section = next(i for i in self.rows[key]["levels"] if i["id"] == level)
        return words(section["body"][lang])

    def check_numbers(self, key, level, expected):
        for lang in LANGUAGES:
            values = numbers(self.passage(key, level, lang), lang)
            self.assertFalse(Counter(expected) - Counter(values), (key, lang, level, values))

    def test_numerical_agreement_across_languages(self):
        for key, row in self.rows.items():
            fields = [row["label"], row["summary"], *row.get("hints", [])]
            fields.extend(row[k] for k in ("scope", "criterion") if k in row)
            for level in row.get("levels", []):
                fields.extend((level["label"], {lang: words(level["body"][lang]) for lang in LANGUAGES}))
            for field in fields:
                self.assertCountEqual(numbers(field["en"], "en"), numbers(field["pt-BR"], "pt-BR"), key)

    def test_alternative_routes_have_the_same_goal_and_visible_feedback(self):
        for label in ("race", "energy", "compare", "cards"):
            pair = ["learning-object:mpt-" + label + "-" + k for k in ("notes", "table")]
            text, table = (self.rows[k] for k in pair)
            project = self.rows["project:mpt-" + label]
            self.assertCountEqual(project["uses"], pair)
            self.assertEqual(text["representation"]["kind"], "text")
            self.assertEqual(text["objective"], table["objective"])
            self.assertEqual(text["objective"], "skill:mpt-" + label)
            for lang in LANGUAGES:
                self.assertTrue(self.rows[text["objective"]]["criterion"][lang])
                self.assertEqual(self.passage(pair[0], "feedback", lang), self.passage(pair[1], "feedback", lang))
                self.assertTrue(all(h[lang] for h in project["hints"]))
                for name in pair:
                    self.assertEqual([l["id"] for l in self.rows[name]["levels"]], ["try", "feedback"])
                    self.assertIn("?", self.passage(name, "try", lang))

    def test_rates_use_the_correct_denominators(self):
        runs = self.table("race")
        self.assertEqual(runs, [[120, 3], [150, 5]])
        for lang in LANGUAGES:
            table = self.rows["learning-object:mpt-race-table"]
            self.assertEqual(numbers(table["representation"]["caption"][lang], lang), ["1", "2"])
            for suffix in ("table", "notes"):
                account = self.rows[f"learning-object:mpt-race-{suffix}"]["summary"][lang]
                self.assertEqual(numbers(account, lang), ["1", "120", "3", "2", "150", "5"])
        rates = [Fraction(cm, sec) for cm, sec in runs]
        self.assertEqual(rates, [40, 30])
        self.assertEqual(sum(rates) / 2, 35)
        combined = Fraction(sum(row[0] for row in runs), sum(row[1] for row in runs))
        self.assertEqual(combined, Fraction("33.75"))
        self.check_numbers("question:mpt-farther", "deeper", ["270", "8", "33.75", "35"])
        self.check_numbers("learning-object:mpt-race-notes", "feedback", ["40", "30", "120", "150"])

    def test_energy_by_motion_and_work(self):
        readings = self.table("energy")
        self.assertEqual(readings, [[0, 2], [1, 1], [2, 0]])
        mass = 2
        kinetic = [Fraction(mass * speed**2, 2) for _, speed in readings]
        pairs = [(v, kinetic[0] - v) for v in kinetic]
        self.assertEqual(pairs, [(4, 0), (1, 3), (0, 4)])
        acceleration = Fraction(readings[-1][1] - readings[0][1], readings[-1][0] - readings[0][0])
        work = mass * acceleration * 2  # meters
        self.assertEqual(work, kinetic[-1] - kinetic[0])
        self.assertEqual(mass * 10 * Fraction(20, 100), kinetic[0])  # ideal descent
        self.check_numbers("question:mpt-stop", "deeper", ["2", "2", "−4", "−1", "2"])
        for lang in LANGUAGES:
            values = numbers(self.passage("learning-object:mpt-energy-table", "feedback", lang), lang)
            self.assertEqual(values[:6], [str(v) for pair in pairs for v in pair])

    def test_energy_links_use_both_speeds_and_request_new_columns(self):
        table = self.rows["learning-object:mpt-energy-table"]["representation"]
        speeds = [v for _, v in self.table("energy")]
        mass = 2
        # Equal changes in speed produce unequal losses of kinetic energy.
        steps = [(start - end, Fraction(mass * (start**2 - end**2), 2))
                 for start, end in pairwise(speeds)]
        self.assertEqual(steps, [(1, 3), (1, 1)])
        losses = self.reasons["question:mpt-stop", "concept:mpt-kinetic"]
        formula = self.reasons["concept:mpt-kinetic", "skill:mpt-energy"]
        task = self.reasons["concept:mpt-conservation", "learning-object:mpt-energy-table"]
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                en = lang == "en"
                self.assertEqual([c[lang] for c in table["columns"]],
                                 ["Time (s)", "Speed (m/s)"] if en else ["Tempo (s)", "Rapidez (m/s)"])
                self.assertIn("initial and final speeds" if en else "rapidez inicial e a final", losses[lang])
                self.assertIn(f"{mass} kg", losses[lang])
                self.assertEqual(re.findall(r"(\d+) J", losses[lang]), [str(loss) for _, loss in steps])
                for start, end in pairwise(speeds):
                    self.assertIn(f"{start} {'to' if en else 'para'} {end} m/s", losses[lang])
                self.assertIn("half the disk’s mass" if en else "metade da massa do disco", formula[lang])
                self.assertIn("square of its speed" if en else "quadrado da rapidez", formula[lang])
                self.assertIn("Add two columns" if en else "Acrescente duas colunas", task[lang])
                self.assertIn("kinetic energy" if en else "energia cinética", task[lang])
                self.assertIn("increase in thermal energy" if en else "aumento da energia térmica", task[lang])
                self.assertIn(f"{sum(loss for _, loss in steps)} J", task[lang])

    def test_models_distinguish_limits_from_exact_agreement(self):
        samples = self.table("compare")
        self.assertEqual([r[1] for r in samples], [0, 149, 200])
        self.assertEqual([r[0] for r in samples], [0, 1, 2])

        def slowing(t):
            # v0 = 200 cm/s, a = −100 cm/s². The disk stays at rest after 2 s.
            t = min(t, 2)
            return 200 * t - 50 * t**2

        # Compare the measured column with both prediction series in the adjoining text.
        uniform = [100 * t for t, _ in samples]
        decelerating = [slowing(t) for t, _ in samples]
        for lang in LANGUAGES:
            table = self.rows["learning-object:mpt-compare-table"]["summary"][lang]
            account = self.rows["learning-object:mpt-compare-notes"]["summary"][lang]
            predicted = ["0", "200", "2", "1", "149", "1", str(uniform[1]), str(decelerating[1])]
            self.assertEqual(numbers(table, lang), predicted)
            series = [0, 1, 2, *(x for _, x in samples), *uniform, *decelerating]
            self.assertEqual(numbers(account, lang), list(map(str, series)))
        self.assertEqual(slowing(3), 200)
        reading, first, second = samples[1][1], uniform[1], decelerating[1]
        residuals = (reading - first, reading - second)
        self.assertEqual(residuals, (49, -1))
        self.assertEqual([abs(r) <= 2 for r in residuals], [False, True])
        smooth, abrupt = slowing(Fraction(1, 2)), Fraction(150, 2)
        self.assertEqual((smooth, abrupt), (Fraction("87.5"), 75))
        self.assertTrue(all(abs(81 - x) > 2 for x in (smooth, abrupt)))
        self.check_numbers("concept:mpt-acceleration", "position", ["175", "0.5", "87.5"])
        self.check_numbers("question:mpt-middle", "deeper", ["75", "87.5"])
        self.check_numbers("learning-object:mpt-compare-table", "feedback", ["+49", "−1", "2"])

    def test_uniform_card_draws_by_enumeration(self):
        cards = self.table("cards")
        self.assertEqual([i for i, cm in cards], list(range(1, 9)))
        hits = {i for i, cm in cards if 195 <= cm <= 205}
        inside = {i for i, cm in cards if 195 < cm < 205}
        self.assertEqual((hits, inside), ({1, 2, 3, 6, 7}, {1, 2, 6}))
        for pairs, expected in ((product(cards, repeat=2), (25, 64)), (permutations(cards, 2), (20, 56))):
            outcomes = [a[0] in hits and b[0] in hits for a, b in pairs]
            self.assertEqual((sum(outcomes), len(outcomes)), expected)
        self.assertEqual(Fraction(len(hits), len(hits) + 2 * (len(cards) - len(hits))), Fraction(5, 11))
        for lang in LANGUAGES:
            text = self.rows["learning-object:mpt-cards-notes"]["summary"][lang]
            self.assertEqual(numbers(text, lang), [str(cm) for _, cm in cards])
            for pair in ("25/64", "20/56"):
                self.assertIn(pair, self.passage("concept:mpt-probability", "deeper", lang))

    def test_bar_lengths_point_back_to_the_existing_fictional_table(self):
        pilot = bundle.load(ROOT / "content/pilot")
        self.assertNotIn("learning-object:stage-data", self.rows)
        row = next(r for r in pilot["records"] if r["id"] == "learning-object:stage-data")
        self.assertEqual(row["editorial"]["revision"], 2)
        table = row["representation"]
        self.assertEqual(table["origin"], "fictional")
        self.assertEqual(table["columns"][1], {"en": "Day 9 dry mass (mg)", "pt-BR": "Massa seca no dia 9 (mg)"})
        (a, m1, absent1, seen1), (b, m2, absent2, seen2) = [map(int, r) for r in table["rows"]]
        self.assertEqual((a, b), (101, 102))
        self.assertLess(absent2, seen2)
        self.assertLess(seen2, absent1)
        self.assertLess(absent1, seen1)
        self.assertEqual(Fraction(m1, m2), Fraction(4, 3))
        self.assertEqual((m1 - 30, m2 - 30), (18, 6))
        self.assertEqual(Fraction(m1 - 30, m2 - 30), 3)
        self.assertEqual(m1 - m2, 12)
        unit, baseline = 6, 30
        whole, masked = (m1 // unit, m2 // unit), ((m1 - baseline) // unit, (m2 - baseline) // unit)
        self.assertEqual((m1 % unit, m2 % unit, baseline % unit), (0, 0, 0))
        self.assertEqual(whole, (8, 6))
        self.assertEqual(masked, (3, 1))
        self.assertEqual(whole[0] - whole[1], masked[0] - masked[1])
        expected = [unit, *whole, baseline // unit, baseline, *masked, whole[0] - whole[1]]
        for lang in LANGUAGES:
            label = self.passage("question:mpt-bars", "blocks", lang)
            self.assertEqual(numbers(label, lang), [str(x) for x in expected])
            self.assertIn("aloud" if lang == "en" else "em voz alta", label)
        self.check_numbers("question:mpt-bars", "look", ["101", "102", "9", "30", "18", "6", "3", "1"])
        self.check_numbers("question:mpt-bars", "compare", ["30", "18", "6", "12", "4", "3"])
        for lang in LANGUAGES:
            text = self.passage("question:mpt-bars", "deeper", lang)
            self.assertIn("visible" if lang == "en" else "visível", text)
            self.assertIn("overlap" if lang == "en" else "sobreposição", text)
