"""Regression cases for the optional live workshop checks. No M4 checkout required."""

from copy import deepcopy
import unittest

from accessibility.check_activity import check_keys
from accessibility.check_workshop import check_interval, check_mode, number
from locales import LAUNCH, controls, dictionaries


class WorkshopTests(unittest.TestCase):
    def test_key_mapping_needs_all_ten_actions_with_both_languages(self):
        tables = dictionaries()
        names = ("reset", "hint", "feedback", "data", "caption", "captions", "transcript",
                 "description", "pause", "resume")
        mapping = {"activity." + name: "long" if name == "description" else name for name in names}
        labels = {lang: {local: controls(lang, tables).labels[full] for full, local in mapping.items()}
                  for lang in LAUNCH}
        check_keys(labels, mapping, tables)
        for broken in ({**mapping, "activity.description": "caption"}, {}):
            with self.assertRaises(AssertionError):
                check_keys(labels, broken, tables)
        missing = deepcopy(labels)
        missing["pt-BR"]["transcript"] = ""
        with self.assertRaises(AssertionError):
            check_keys(missing, mapping, tables)

    def test_fixed_ends_and_decimal_precision(self):
        for length, row in ((0.25, ["1", "0.5", "200", "5"]),
                            (0.5, ["1", "1", "100", "10"]),
                            (1, ["1", "2", "50", "20"])):
            check_mode(row, "en", length, 40, 4, 1)
        check_mode(["3", "0,333", "300", "3,333"], "pt-BR", 0.5, 40, 4, 3)
        check_mode(["4", "0,125", "3.200", "0,313"], "pt-BR", 0.25, 160, 1, 4)
        for error in ("3,332", "3.333", "3,3333", "NaN", "3,33"):
            with self.assertRaises(AssertionError):
                check_mode(["3", "0,333", "300", error], "pt-BR", 0.5, 40, 4, 3)
        self.assertEqual(number("1,234.125", "en"), number("1.234,125", "pt-BR"))

    def test_observations_change_only_one_boundary(self):
        check_interval(["No check", "4", "6", "2"], "en", 4.5, 0)
        check_interval(["Folha ausente", "4,5", "6", "1,5"], "pt-BR", 4.5, 1)
        check_interval(["Folha visível", "4", "4,5", "0,5"], "pt-BR", 4.5, 2)
        for wrong in (["Folha ausente", "4", "4,5", "0,5"], ["Folha visível", "4", "6", "2"]):
            with self.assertRaises(AssertionError):
                check_interval(wrong, "pt-BR", 4.5, 2)
