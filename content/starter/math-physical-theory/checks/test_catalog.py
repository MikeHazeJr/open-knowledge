"""Check the actual v1 draft. Nothing here can approve an edition."""

from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import category, normalize
from unittest import TestCase
from urllib.parse import urlsplit

from accessibility.publication import catalog_checks
from authoring.library import shelf
from authoring.native import report
from knowledge import bundle
from knowledge.catalog import validate
from knowledge.formats import Invalid
from knowledge.reader import Reader

STARTER = Path(__file__).resolve().parents[1]
LANGUAGES = ("en", "pt-BR")


def addresses(records):
    """All forms, including aliases on individual occurrences, mapped to canonical targets."""
    for row in records:
        for name in [row["id"], *row.get("aliases", [])]:
            yield name, row["id"]
            for level in row.get("levels", []):
                suffix = "/" + level["id"]
                yield name + suffix, row["id"] + suffix
                for part in level["body"][row["sourceLocale"]]:
                    if isinstance(part, dict) and "anchor" in part:
                        at = suffix + "/" + part["anchor"]
                        yield name + at, row["id"] + at


class Starter(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = bundle.load(STARTER)
        cls.records = {r["id"]: r for r in cls.package["records"]}
        cls.reader = Reader(cls.package, preview=True)

    def test_originals_and_translations_are_drafts_at_exact_revisions(self):
        book = self.package
        self.assertEqual((book["mode"], book["access"], book["defaultLocale"]),
                         ("draft", "free-unconditional", "en"))
        originals = {"catalog": book, **self.records}
        self.assertEqual({t["target"] for t in book["translations"]}, set(originals))
        self.assertEqual(len(book["translations"]), len(originals))
        for item in book["translations"]:
            row = originals[item["target"]]
            self.assertEqual({item["locale"], item["sourceLocale"]}, set(LANGUAGES))
            self.assertEqual(item["sourceLocale"], row["sourceLocale"])
            self.assertEqual(item["sourceRevision"], row["editorial"]["revision"])
            self.assertEqual(item["method"], "machine")
            for entry in (row["editorial"], item["editorial"]):
                self.assertEqual(entry["state"], "draft")
                self.assertNotIn("approval", entry)
                self.assertEqual(entry["rights"], "mpt-original")
        versions = {t["target"]: (t["locale"], t["sourceRevision"], t["editorial"]["revision"])
                    for t in book["translations"]}
        self.assertEqual(versions["catalog"], ("pt-BR", 2, 2))
        self.assertEqual(versions["concept:mpt-model"], ("pt-BR", 1, 2))
        self.assertEqual(set(book["locales"]), set(LANGUAGES))
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(book)
        forbidden = dict(book, mode="published")
        with self.assertRaisesRegex(Invalid, "rights pending|requires approval"):
            validate(forbidden)

    def test_both_native_field_checks_hold_the_complete_draft(self):
        check = catalog_checks(self.package)
        self.assertEqual((check["lessonRecords"], check["depths"]), (46, 96))
        self.assertFalse(check["catalogReadyForRenderedChecks"])
        self.assertEqual(check["rightsPending"], ["mpt-original"])
        native = report(self.package)
        self.assertTrue(native["fieldsComplete"])
        self.assertFalse(native["nativeReviewsComplete"])
        for lang in LANGUAGES:
            result = check["languages"][lang]
            for name in ("missing", "unavailable", "vocabularyFallback", "lessonsWithTextGaps",
                         "checkEmbeddedText"):
                self.assertEqual(result[name], [], (lang, name))
            self.assertEqual(len(result["editions"]), 96)
            self.assertEqual(set(result["needsLanguageReview"]), {"catalog", *self.records})
            self.assertEqual(native["totals"][lang], {"unreviewed": len(self.records) + 1})

    def test_lost_feedback_and_untranslated_cells_fail_both_native_checks(self):
        partial = deepcopy(self.package)
        card = next(r for r in partial["records"] if r["id"] == "learning-object:mpt-compare-table")
        del card["levels"][1]["body"]["pt-BR"]
        card["representation"]["rows"][0][0] = "first"
        validate(partial)  # v1 permits drifts like this in an editorial preview
        check = catalog_checks(partial)["languages"]
        for lang in LANGUAGES:
            self.assertTrue(check[lang]["checkEmbeddedText"])
            self.assertIn(card["id"], check[lang]["lessonsWithTextGaps"])
        self.assertTrue(check["pt-BR"]["missing"])
        native = report(partial)
        self.assertFalse(native["fieldsComplete"])
        self.assertEqual(native["totals"]["pt-BR"]["missing"], 1)

    def test_deterministic_round_trip_uses_only_the_six_inputs(self):
        first = bundle.export(self.package)
        text = first.decode()
        self.assertEqual(normalize("NFC", text), text)
        self.assertFalse(any(category(c) == "Cf" for c in text))
        with TemporaryDirectory() as parent:
            fresh = Path(parent) / "draft"
            bundle.unpack(self.package, fresh)
            self.assertEqual({p.stem for p in fresh.iterdir()}, {"manifest", *bundle.PARTS})
            self.assertEqual(first, bundle.export(bundle.load(fresh)))

    def test_all_direct_routes_inline_detours_and_optional_paths(self):
        routes = list(addresses(self.records.values()))
        self.assertEqual(len(routes), len(dict(routes)))
        targets = set()
        for lang in LANGUAGES:
            for route, canonical in routes:
                page = self.reader.read(route, lang)
                self.assertEqual((page["target"], page["mode"]), (canonical, "draft"))
                self.assertEqual(page["label"]["text"], self.records[page["id"]]["label"][lang])
                self.assertEqual(page["summary"]["lang"], lang)
                self.assertFalse(page["summary"]["fallback"])
            for key, row in self.records.items():
                if key.startswith("pathway:"):
                    self.assertTrue(row["optional"])
                    self.assertTrue(row["steps"][0].startswith("question:"))
                    self.assertEqual(self.reader.read(row["steps"][-1], lang)["target"], row["steps"][-1])
                for level in self.reader.read(key, lang)["levels"]:
                    self.assertEqual(level["lang"], lang)
                    for part in level["body"]:
                        if isinstance(part, str):
                            continue
                        deep = self.reader.read(part["target"], lang)
                        self.assertEqual(deep["summary"], part["definition"])
                        self.assertEqual(part["definition"]["lang"], lang)
                        other = "en" if lang == "pt-BR" else "pt-BR"
                        back = self.reader.read(part["returnTo"], other)["levels"][0]
                        self.assertIn((part["returnTo"], part["target"]),
                                      [(p["returnTo"], p["target"]) for p in back["body"] if isinstance(p, dict)])
                        targets.add(deep["id"])
        self.assertEqual(targets, {key for key in self.records if key.startswith("concept:")})

    def test_initial_speed_is_separate_from_the_acceleration_link(self):
        route = "concept:mpt-model/idea/slowing"
        level = self.reader.read(route, "pt-BR")["levels"][0]
        before, term, after = level["body"]
        self.assertEqual(level["lang"], "pt-BR")
        self.assertIn("rapidez inicial do disco é de 2 m/s", before)
        self.assertEqual(term["text"], "aceleração constante")
        self.assertIn("150 cm", after)
        self.assertIn("para no instante da segunda foto", after)
        for lang in LANGUAGES:
            term = self.reader.read(route, lang)["levels"][0]["body"][1]
            self.assertEqual((term["target"], term["returnTo"]), ("concept:mpt-acceleration/idea", route))

    def test_search_including_accentless_brazilian_spelling(self):
        for lang, term, slug in (("pt-BR", "aceleracao", "acceleration"),
                                 ("pt-BR", "vies de selecao", "selection"),
                                 ("pt-BR", "frequencia relativa", "relative-frequency"),
                                 ("en", "prediction difference", "residual")):
            found = self.reader.meanings(term, lang)
            self.assertEqual([m["id"] for m in found], ["concept:mpt-" + slug])
            self.assertTrue(all(m["match"]["lang"] == lang for m in found))

    def test_paged_graph_is_a_connected_map_in_both_languages(self):
        lessons = {key for key, row in self.records.items() if "levels" in row}
        for lang in LANGUAGES:
            graph = defaultdict(set)
            for key in lessons:
                original = [e for e in self.package["links"] if key in (e["from"], e["to"])]
                offset, edges = 0, []
                while offset is not None:
                    page = self.reader.neighborhood(key, lang, offset=offset, limit=2)
                    for item in page["items"]:
                        edge = item["link"]
                        source = original[len(edges)]
                        self.assertEqual(edge["why"]["text"], source["why"][lang])
                        self.assertFalse(edge["why"]["fallback"])
                        direction = "outgoing" if edge["from"] == key else "incoming"
                        if edge["type"] == "association":
                            direction = "symmetric"
                        if edge["type"].endswith(("foundation", "prerequisite")):
                            self.assertTrue(edge["advisory"])
                        self.assertEqual(item["direction"], direction)
                        graph[key].add(item["record"]["id"])
                        edges.append(edge)
                    offset = page["nextOffset"]
                self.assertEqual(edges, self.reader.read(key, lang)["links"])
            for path in (key for key in lessons if key.startswith("pathway:")):
                seen, queue = set(), [path]
                while queue:
                    node = queue.pop()
                    if node not in seen:
                        seen.add(node)
                        queue.extend(graph[node] - seen)
                self.assertEqual(seen, lessons)

    def test_every_citation_has_an_inspectable_use_and_separate_rights(self):
        credits = {r["id"]: r for r in self.package["rights"]}
        library = shelf(self.package)
        self.assertEqual(len(library), 20)
        self.assertEqual(len({i["url"] for i in library}), len(library))
        self.assertEqual(len({i["locatorRights"] for i in library}), len(library))
        self.assertEqual(Counter(i["sourceLocale"] for i in library), {"pt-BR": 5, "en": 15})
        supported = set()
        for item in library:
            address = urlsplit(item["url"])
            self.assertEqual((address.scheme, address.query, address.username), ("https", "", None))
            self.assertEqual(item["use"], "link-only")
            self.assertTrue(item["evidence"])
            credit = credits[item["locatorRights"]]
            self.assertEqual((credit["use"], credit["license"]), ("reference", "citation-only"))
            for edge in item["evidence"]:
                self.assertTrue(edge["locator"].strip())
                self.assertEqual(edge["why"].keys(), set(LANGUAGES))
                if edge["stance"] == "supports":
                    supported.add(edge["claim"])
        claims = {k for k, row in self.records.items() if "kind" in row}
        self.assertEqual(claims, supported)
        self.assertEqual(claims, {c for row in self.records.values() for c in row.get("claims", [])})
        self.assertEqual(self.records["claim:mpt-surface"]["kind"], "hypothesis")
        self.assertEqual(self.records["claim:mpt-drop"]["kind"], "observation")
        self.assertEqual(self.records["claim:mpt-alloys"]["kind"], "observation")
        for edge in self.package["links"]:
            if edge["type"] == "causes":
                self.assertEqual(edge["claim"], "claim:mpt-push")

    def test_bad_anchor_unsupported_claim_and_external_record_fail_closed(self):
        broken = deepcopy(self.package)
        question = next(r for r in broken["records"] if r["id"] == "question:mpt-middle")
        term = next(run for run in question["levels"][1]["body"]["pt-BR"] if isinstance(run, dict))
        term["target"] = "concept:mpt-ratio"
        with self.assertRaisesRegex(Invalid, "translated anchors"):
            validate(broken)
        no_source = [e for e in self.package["links"] if e["from"] != "claim:mpt-alloys"]
        with self.assertRaisesRegex(Invalid, "supporting evidence"):
            validate(dict(self.package, links=no_source))
        outside = dict(self.package["links"][-1], to="question:more-mass")
        with self.assertRaisesRegex(Invalid, "unknown record"):
            validate(dict(self.package, links=[*self.package["links"], outside]))
