"""Language-independent identity, editorial provenance and partial coverage."""

import unittest
from copy import deepcopy

from knowledge import bundle
from knowledge.catalog import ENDPOINTS, validate
from knowledge.formats import Invalid, decode
from knowledge.languages import lookup_key
from knowledge.proof import render
from knowledge.reader import Reader
from tests.support import approve, fixture, record, synthetic_public
from tests.test_reader import targets


def translation(p, target="concept:cotyledon", lang="pt-BR"):
    return next(t for t in p["translations"] if (t["target"], t["locale"]) == (target, lang))


class LanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = decode(bundle.export(synthetic_public()))
        cls.reader = Reader(cls.package)

    def test_every_fragment_survives_language_changes_and_missing_translations(self):
        for name, canonical in targets(self.package):
            row = record(self.package, canonical.split("/")[0])
            for lang in [*self.package["locales"], "es-MX", "zh-Hant-TW", "pt-PT"]:
                with self.subTest(name=name, lang=lang):
                    page = self.reader.read(name, lang)
                    self.assertEqual(page["target"], canonical)
                    self.assertEqual(page["mode"], "published")
                    for key in ("label", "summary"):
                        values = row[key]
                        expected = lang if lang in values else (
                            "es" if lang == "es-MX" and "es" in values else row["sourceLocale"]
                        )
                        self.assertEqual(page[key]["text"], values[expected])
                        self.assertEqual(page[key]["lang"], expected)
                        self.assertEqual(page[key]["dir"], "rtl" if expected == "ar" else "ltr")
                        self.assertEqual(page[key]["requested"], lang)
                        self.assertEqual(page[key]["fallback"], expected != lang)
                        self.assertEqual(page[key]["review"], "approved")
                    for level in page["levels"]:
                        source = next(l for l in row["levels"] if l["id"] == level["target"].split("/")[1])
                        source_runs = source["body"][level["lang"]]
                        for original, run in zip(source_runs, level["body"], strict=True):
                            if isinstance(original, str) or "target" not in original:
                                self.assertEqual(original, run)
                                continue
                            self.assertEqual(run["target"], original["target"] + "/" + original["level"])
                            self.assertEqual(run["returnTo"], level["target"] + "/" + original["anchor"])
                            self.assertEqual(run["definition"], self.reader.read(run["target"], lang)["summary"])

    def test_portuguese_original_needs_no_english_and_default_does_not_override_it(self):
        row = record(self.package, "question:seed-outline")
        self.assertEqual(row["sourceLocale"], "pt-BR")
        self.assertNotIn("en", row["label"])
        page = self.reader.read("contorno/sketch", "ar")
        self.assertEqual(page["target"], "question:seed-outline/sketch")
        self.assertEqual(page["summary"]["method"], "original")
        self.assertEqual(page["summary"]["lang"], "pt-BR")
        self.assertTrue(page["levels"][0]["fallback"])
        self.assertIn("mesma escala", page["levels"][0]["body"][0])
        p = deepcopy(self.package)
        p["defaultLocale"] = "ar"
        self.assertEqual(Reader(p).read("contorno/sketch"), page)
        self.assertEqual(self.reader.read("contorno/sketch", "es")["label"]["lang"], "es")
        self.assertEqual(self.reader.read("contorno/sketch", "es")["summary"]["lang"], "pt-BR")

    def test_no_catalog_wide_dependency_on_english(self):
        # An original Portuguese bibliography, including its own graph vocabulary.
        p = fixture()
        p["sourceLocale"] = p["defaultLocale"] = "pt-BR"
        p["locales"] = {"pt-BR": p["locales"]["pt-BR"]}
        p["translations"], p["links"] = [], []
        source = record(p, "source:missouri")
        source.update(sourceLocale="pt-BR", label={"pt-BR": "Introdução à germinação"},
                      summary={"pt-BR": "Página de extensão universitária sobre germinação."})
        p["records"] = [source]
        for group, key, scope in (("domains", "plants", "Plantas e cultivo."),
                                  ("lenses", "change", "O que mudou?")):
            term = next(t for t in p["taxonomy"][group] if t["id"] == key)
            term.update(label={"pt-BR": term["label"]["pt-BR"]}, scope={"pt-BR": scope})
            p["taxonomy"][group] = [term]
        for kind, values in p["taxonomy"]["relations"].items():
            p["taxonomy"]["relations"][kind] = {"pt-BR": values["pt-BR"]}
        page = Reader(decode(bundle.export(p)), preview=True).read("source:missouri")
        self.assertEqual(page["label"]["lang"], "pt-BR")
        self.assertFalse(page["label"]["fallback"])
        self.assertIn('<html lang="pt-BR" dir="ltr">', render(p))

    def test_regional_lookup_unicode_and_vocabulary_never_change_identity(self):
        for word in ("Cotilédone", "COTILE\u0301DONE", "cotiledone", "folha embrionaria"):
            hits = self.reader.meanings(word, "pt-BR")
            self.assertEqual([r["id"] for r in hits], ["concept:cotyledon"])
            self.assertEqual(hits[0]["label"]["text"], "Cotilédone")
            self.assertEqual(hits[0]["match"]["lang"], "pt-BR")
        self.assertEqual(self.reader.meanings("ورقة البذرة", "ar-EG")[0]["id"], "concept:cotyledon")
        self.assertEqual(self.reader.meanings("RAIZ", "pt-BR")[0]["id"], "concept:plant-root")
        self.assertEqual(lookup_key("İ", "tr"), lookup_key("i", "tr"))
        self.assertNotEqual(lookup_key("I", "tr"), lookup_key("i", "tr"))
        self.assertFalse(self.reader.read("seed-leaf", "PT-br")["label"]["fallback"])
        other = self.reader.read("seed-leaf", "pt-PT")["label"]
        self.assertEqual((other["requested"], other["lang"], other["fallback"]), ("pt-PT", "en", True))
        self.assertEqual(self.reader.meanings("raiz", "pt-PT"), [])
        with self.assertRaises(Invalid):
            self.reader.read("folha embrionária")

    def test_graph_vocabulary_and_two_roots(self):
        tax = self.package["taxonomy"]
        self.assertEqual(set(tax["relations"]), set(ENDPOINTS))
        for group in (tax["domains"], tax["lenses"]):
            for row in group:
                self.assertTrue(set(self.package["locales"]) <= row["label"].keys())
        for word, locale, botany, maths in (
            ("Raiz", "pt-BR", "Botânica e horticultura", "Matemática e raciocínio"),
            ("جذر", "ar", "علم النبات والبستنة", "الرياضيات والاستدلال"),
        ):
            hits = self.reader.meanings(word, locale)
            self.assertEqual([h["id"] for h in hits], ["concept:plant-root", "concept:polynomial-root"])
            self.assertEqual([h["domains"][0]["text"] for h in hits], [botany, maths])
            q = self.reader.read("question:which-root/context", locale)
            self.assertEqual(q["lenses"][0]["text"], tax["lenses"][0]["label"][locale])
            runs = q["levels"][0]["body"]
            self.assertEqual([runs[i]["text"] for i in (1, 3)], [word.lower()] * 2)
            for i, hit in zip((1, 3), hits, strict=True):
                self.assertEqual(runs[i]["id"], hit["id"])
                self.assertEqual(runs[i]["definition"]["lang"], locale)
                edge = self.reader.read(hit["id"], locale)["links"][0]
                self.assertEqual(edge["type"], "association")
                self.assertEqual(edge["label"]["text"], tax["relations"]["association"][locale])
                self.assertEqual(edge["why"]["lang"], locale)
                self.assertFalse(edge["why"]["fallback"])
            for kind in ENDPOINTS:
                source = next(e["from"] for e in self.package["links"] if e["type"] == kind)
                links = self.reader.read(source, locale)["links"]
                link = next(e for e in links if e["type"] == kind)
                self.assertEqual(link["label"]["text"], tax["relations"][kind][locale])
        untranslated = self.reader.read("claim:interval", "ar")["links"][0]
        self.assertEqual(untranslated["why"]["lang"], "en")
        self.assertTrue(untranslated["why"]["fallback"])

    def test_meaningful_portuguese_and_arabic_lesson_and_fallback(self):
        for locale, title, prompt, marker in (
            ("pt-BR", "Duas observações em uma tabela", "dia 5", "fictício"),
            ("ar", "ملاحظتان في جدول", "صفًا لليوم الخامس", "خيالي"),
        ):
            page = self.reader.read("learning-object:two-checks/predict", locale)
            self.assertEqual(page["label"]["text"], title)
            self.assertIn(marker, page["summary"]["text"])
            self.assertIn(prompt, page["levels"][0]["body"][0])
            table = page["details"]["representation"]
            self.assertEqual(table["origin"], "fictional")
            self.assertEqual(table["caption"]["lang"], locale)
            self.assertTrue(all(c["lang"] == locale for c in table["columns"]))
            self.assertEqual(table["rows"], [["4", "2", "0"], ["6", "2", "1"]])
            deeper = self.reader.read("seed-leaf/investigate", locale)["levels"][0]
            self.assertEqual((deeper["lang"], deeper["dir"], deeper["fallback"]), ("en", "ltr", True))


class TranslationChecks(unittest.TestCase):
    def test_partial_translations_are_explicit_and_absence_preserves_reading(self):
        p = fixture()
        meta = Reader(p, preview=True).read("seed-leaf", "pt-BR")["summary"]
        self.assertEqual((meta["method"], meta["review"]), ("machine", "draft"))
        self.assertEqual((meta["revision"], meta["sourceRevision"]), (1, 1))
        p = synthetic_public()
        row = record(p, "concept:cotyledon")
        for field in [row["label"], row["summary"], row["vocabulary"],
                      *[l[k] for l in row["levels"] for k in ("label", "body")]]:
            field.pop("pt-BR", None)
        p["translations"].remove(translation(p))
        page = Reader(p).read("seed-leaf/inside", "pt-BR")
        self.assertEqual(page["target"], "concept:cotyledon/inside")
        self.assertEqual((page["summary"]["lang"], page["summary"]["fallback"]), ("en", True))

    def test_revision_method_and_language_qualification_independent_of_original(self):
        for method in ("human", "machine-assisted", "machine"):
            p = synthetic_public()
            item = translation(p)
            item["method"] = method
            entry = item["editorial"]
            entry["revision"] = 2
            with self.subTest(method=method), self.assertRaisesRegex(Invalid, "stale approval"):
                validate(p)
            approve(entry)
            with self.assertRaisesRegex(Invalid, "language qualification"):
                validate(p)
            entry["approval"]["languageQualification"] = "Synthetic Brazilian Portuguese test"
            field = Reader(p).read("seed-leaf", "pt-BR")["label"]
            self.assertEqual((field["revision"], field["sourceRevision"], field["method"]), (2, 1, method))
            entry["approval"]["reviewer"] = entry["author"]
            with self.assertRaisesRegex(Invalid, "independent reviewer"):
                validate(p)
            del entry["approval"]
            entry["state"] = "draft"
            with self.assertRaisesRegex(Invalid, "translation pt-BR: publication requires approval"):
                Reader(p)

    def test_stale_or_withdrawn_translation_cannot_masquerade_as_current(self):
        p = synthetic_public()
        row = record(p, "concept:cotyledon")
        row["editorial"]["revision"] += 1
        approve(row["editorial"])
        with self.assertRaisesRegex(Invalid, "stale translation"):
            bundle.export(p)
        for state in ("draft", "withdrawn"):
            p = fixture()
            item = translation(p)
            item["editorial"]["state"] = state
            if state == "draft":
                record(p, item["target"])["editorial"]["revision"] += 1
            page = Reader(p, preview=True).read("seed-leaf/inside", "pt-BR")
            self.assertEqual(page["label"]["lang"], "en")
            self.assertEqual(page["levels"][0]["lang"], "en")
            self.assertTrue(page["label"]["fallback"])
            self.assertNotIn("Cotilédone", str(page))

    def test_language_registry_and_ledger_are_closed_and_complete(self):
        for name, mutate, error in (
            ("direction", lambda p: p["locales"]["ar"].update(dir="auto"), "dir"),
            ("unknown default", lambda p: p.update(defaultLocale="fr"), "undeclared"),
            ("invalid region", lambda p: p.update(defaultLocale="pt-br"), "defaultLocale"),
            ("repeated variant", lambda p: p["locales"].update({"sl-rozaj-rozaj": p["locales"]["en"]}), "repeated"),
            ("unknown field", lambda p: p["records"][0]["summary"].update(fr="Exemple"), "undeclared"),
            ("source", lambda p: p["records"][0].update(sourceLocale="fr"), "missing source"),
            ("graph source", lambda p: p["taxonomy"]["relations"]["causes"].pop("en"), "missing source"),
            ("incomplete graph", lambda p: p["taxonomy"]["relations"].pop("evidence"), "evidence"),
            ("graph review", lambda p: p["translations"].remove(translation(p, "catalog", "ar")), "provenance"),
            ("missing", lambda p: p["translations"].remove(translation(p)), "provenance"),
            ("duplicate", lambda p: p["translations"].append(translation(p)), "duplicate"),
            ("orphan", lambda p: translation(p).update(target="concept:unknown"), "corresponding"),
            ("self", lambda p: translation(p).update(locale="en"), "corresponding"),
            ("wrong original", lambda p: translation(p).update(sourceLocale="ar"), "source language"),
            ("future", lambda p: translation(p).update(sourceRevision=2), "source revision"),
            ("float", lambda p: translation(p).update(sourceRevision=1.0), "source revision"),
            ("rights", lambda p: translation(p)["editorial"].update(rights="citation"), "authored rights"),
            ("gate", lambda p: translation(p).update(requiresAccount=True), "requiresAccount"),
        ):
            with self.subTest(case=name):
                p = fixture()
                mutate(p)
                with self.assertRaisesRegex(Invalid, error):
                    validate(p)


class BrazilianExamples(unittest.TestCase):
    def test_original_lesson_then_english_counterpart_at_the_same_passage(self):
        package = decode(bundle.export(synthetic_public()))
        key = "learning-object:seedling-stages"
        path = key + "/compare/folha"
        row = record(package, key)
        self.assertEqual(package["defaultLocale"], "en")
        self.assertEqual(row["sourceLocale"], "pt-BR")
        self.assertNotIn("en", row["levels"][0]["body"])
        first = Reader(package)
        hit, = first.meanings("germinacao", "pt-BR")
        self.assertEqual((hit["id"], hit["match"]["text"]), (key, "germinação"))
        self.assertEqual(hit["matchType"], "accent-insensitive")
        self.assertEqual(first.meanings("germinac\u0327a\u0303o", "pt-BR")[0]["matchType"], "exact")
        original = first.read(path, "pt-BR")
        level = original["levels"][0]
        self.assertFalse(level["fallback"])
        self.assertIn("2,5 cm", level["body"][0])
        self.assertEqual(level["body"][1]["returnTo"], path)
        self.assertEqual(level["body"][1]["definition"]["lang"], "pt-BR")
        fallback = first.read(path)["levels"][0]
        self.assertEqual((fallback["requested"], fallback["lang"], fallback["fallback"]),
                         ("en", "pt-BR", True))
        self.assertIn("2,5 cm", fallback["body"][0])
        self.assertIn("Translation unavailable. Showing", render(package))
        # Add a synthetic language revision for the same original, without copying the ID.
        row["label"]["en"] = "From germination to leaves"
        row["summary"]["en"] = "A fictional observation about the timing of leaf appearance."
        lesson = row["levels"][0]
        lesson["label"]["en"] = "Read the notes"
        lesson["body"]["en"] = [
            "A fictional seedling was 2.5 cm tall on Wednesday. Its first ",
            {**lesson["body"]["pt-BR"][1], "text": "true leaf"},
            " was visible then but not at Monday's check. What can its height tell you about timing?",
        ]
        package["translations"].append({
            **deepcopy(translation(package, key, "es")), "locale": "en",
        })
        reader = Reader(decode(bundle.export(package)))
        english = reader.read(path)
        self.assertEqual(english["target"], path)
        self.assertFalse(english["levels"][0]["fallback"])
        self.assertIn("2.5 cm", english["levels"][0]["body"][0])
        self.assertEqual(english["levels"][0]["body"][1]["returnTo"], path)
        self.assertEqual(reader.read(path, "PT-br")["levels"][0]["lang"], "pt-BR")
        self.assertEqual(reader.read(path, "pt-BR"), original)
        arabic = reader.read(path, "ar")["levels"][0]
        self.assertEqual((arabic["requested"], arabic["lang"], arabic["fallback"]), ("ar", "en", True))
        self.assertEqual(arabic["sourceLocale"], "pt-BR")

    def test_exact_diacritics_take_priority_and_ambiguous_plain_input_keeps_both(self):
        package = synthetic_public()
        # Synthetic word pair for search only.
        for key, word in (("concept:plant-root", "avó"), ("concept:polynomial-root", "avô")):
            record(package, key)["vocabulary"]["pt-BR"].append(word)
        reader = Reader(package)
        for word, expected in (("avó", ["avó"]), ("avo\u0302", ["avô"]), ("avo", ["avó", "avô"])):
            self.assertEqual([m["match"]["text"] for m in reader.meanings(word, "pt-BR")], expected)
        self.assertEqual(reader.meanings("raíz", "es-MX"), reader.meanings("rai\u0301z", "es-MX"))

    def test_language_subtags_prefer_the_right_script_and_never_guess_a_sibling(self):
        p = synthetic_public()
        row = record(p, "concept:plant-root")
        for lang, label in (("zh-Hant", "根"), ("zh-Hans", "根"), ("zh", "根")):
            p["locales"][lang] = {"name": lang, "dir": "ltr"}
            row["label"][lang] = label
            p["translations"].append({**deepcopy(translation(p, row["id"], "es")), "locale": lang})
        for expected in ("zh-Hant", "zh", "en"):
            self.assertEqual(Reader(p).read(row["id"], "zh-Hant-TW")["label"]["lang"], expected)
            if expected != "en":
                del row["label"][expected]
                p["translations"].remove(translation(p, row["id"], expected))
