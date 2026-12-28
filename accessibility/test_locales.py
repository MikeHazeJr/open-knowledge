"""Language, identity, glossary, independent permission and graph checks."""

from copy import deepcopy
import unittest
from unittest.mock import patch

from accessibility.contracts import check_connections, connection, neighbors, routes
from knowledge import bundle
from knowledge.formats import Invalid, encode
from knowledge.reader import Reader
from locales import controls, dictionaries


class LocaleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load()
        cls.reader = Reader(cls.catalog, preview=True)

    def test_label_coverage_default_and_region_matching(self):
        ui = dictionaries()
        self.assertEqual(set(ui), {"en", "pt-BR", "es", "ar"})
        self.assertEqual(controls(None, ui).labels["reader.search"], "Search")
        self.assertEqual(controls("PT-br", ui).labels["reader.search"], "Buscar")
        for tag, lang, fallback in ((None, "en", False), ("PT-br", "pt-BR", False),
                                    ("pt-BR-1990", "pt-BR", True), ("pt-PT", "en", True),
                                    ("ar-EG", "ar", True), ("es-MX", "es", True)):
            view = controls(tag, ui)
            field = self.reader.read("concept:cotyledon", tag)["label"]
            self.assertEqual((view.lang, view.fallback), (lang, fallback))
            self.assertEqual((field["lang"], field["fallback"], field["dir"]), (lang, fallback, view.direction))
        for lang in ui:
            self.assertEqual(set(ui[lang]), set(ui["en"]))
            for key in ["reader.skip", "reader.language", "activity.captions", "activity.transcript",
                        "activity.feedback", "activity.description", "offline.inspect", "offline.hold"]:
                self.assertTrue(ui[lang][key].strip())
        with self.assertRaises(TypeError):
            ui["pt-BR"]["reader.search"] = "mutated"
        for invalid in (-1, 1.2, True, "1234"):
            with self.assertRaises(Invalid):
                controls("pt-BR", ui).count(invalid)

    def test_hidden_missing_and_duplicate_keys_fail_the_build(self):
        for raw in (b'{"reader.skip":"a","reader.skip":"b"}', encode({"reader.skip": " "}),
                    encode({"reader.skip": "\u200b"})):
            with patch("locales.Path.read_bytes", return_value=raw), self.assertRaises(Invalid):
                dictionaries()
        with patch("locales.Path.read_bytes", side_effect=[encode({"a": "ok"}), encode({"b": "ok"})]):
            with self.assertRaisesRegex(Invalid, "keys differ"):
                dictionaries()

    def test_accentless_lookup_never_changes_text_or_merges_senses(self):
        query = lambda word: self.reader.meanings(word, "pt-BR")
        for word in (" COTILE\u0301DONE ", "cotilédone", "cotiledone"):
            hit, = query(word)
            self.assertEqual((hit["id"], hit["label"]["text"]), ("concept:cotyledon", "Cotilédone"))
            self.assertEqual(hit["matchType"], "accent-insensitive" if word == "cotiledone" else "exact")
        self.assertFalse(query("cotiledône"))
        germination, = query("germinacao")
        self.assertEqual(germination["id"], "learning-object:seedling-stages")
        self.assertEqual(germination["match"]["text"], "germinação")
        roots = query("raiz")
        self.assertEqual([r["id"] for r in roots], ["concept:plant-root", "concept:polynomial-root"])
        self.assertEqual([r["domains"][0]["text"] for r in roots],
                         ["Botânica e horticultura", "Matemática e raciocínio"])

    def test_brazilian_original_partial_translation_and_term_return(self):
        target = "learning-object:seedling-stages/compare/folha"
        for lang, actual_title in (("pt-BR", "pt-BR"), ("en", "pt-BR"), ("ar", "pt-BR"), ("es", "es")):
            page = self.reader.read(target, lang)
            level, = page["levels"]
            self.assertEqual(page["target"], target)
            self.assertEqual(page["label"]["lang"], actual_title)
            self.assertEqual(level["lang"], "pt-BR")
            self.assertEqual(level["method"], "original")
            self.assertEqual(level["fallback"], lang != "pt-BR")
            term, = [run for run in level["body"] if isinstance(run, dict) and run.get("returnTo") == target]
            self.assertEqual((term["text"], term["target"]), ("folha verdadeira", "concept:true-leaf/distinguish"))
            self.assertEqual(page["label"]["sourceLocale"], "pt-BR")
            if lang == "es":
                self.assertEqual(page["label"]["method"], "machine")
                self.assertEqual(page["label"]["review"], "draft")
                self.assertEqual(page["label"]["sourceRevision"], level["sourceRevision"])

    def test_every_destination_is_independent_of_advisory_edges_and_locale(self):
        all_paths = routes(self.catalog)
        self.assertEqual((len(all_paths), len(set(all_paths.values()))), (98, 57))
        for path, canonical in all_paths.items():
            for lang in self.catalog["locales"]:
                self.assertEqual(self.reader.read(path, lang)["target"], canonical)
        self.assertEqual(self.reader.read("seed-leaf/inside")["target"], "concept:cotyledon/inside")

    def test_paginated_network_equivalence_rejects_loss_or_changed_evidence(self):
        total = 0
        for row in self.catalog["records"]:
            for lang in self.catalog["locales"]:
                items = [connection(item) for item in neighbors(self.reader, row["id"], lang, size=1)]
                total += check_connections(self.reader, row["id"], lang, items, graph=items)
        self.assertEqual(total, len(self.catalog["links"]) * 2 * len(self.catalog["locales"]))
        target = "concept:cotyledon"
        visible = [connection(item) for item in neighbors(self.reader, target, "pt-BR")]
        self.assertGreater(len(visible), 1)
        self.assertTrue(any(item["advisory"] for item in visible))
        for changed in (None, [], visible[:-1], list(reversed(visible))):
            with self.assertRaisesRegex(Invalid, "list differs"):
                check_connections(self.reader, target, "pt-BR", changed, graph=visible)
        for key in ("why", "target", "direction", "domains", "advisory", "claim", "locator"):
            changed = deepcopy(visible)
            changed[0][key] = "other"
            with self.assertRaisesRegex(Invalid, "graph differs"):
                check_connections(self.reader, target, "pt-BR", visible, graph=changed)
