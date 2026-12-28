import unittest
from copy import deepcopy

from knowledge import learner
from knowledge.bundle import export
from knowledge.formats import Invalid
from knowledge.reader import Reader
from tests.support import record, synthetic_public


def targets(package):
    """Enumerate every route from the source data, independently of Reader."""
    for row in package["records"]:
        key = row["id"]
        for name in [key, *row.get("aliases", [])]:
            yield name, key
            for level in row.get("levels", []):
                tail = "/" + level["id"]
                yield name + tail, key + tail
                for run in level["body"][row["sourceLocale"]]:
                    if isinstance(run, dict) and "anchor" in run:
                        anchor = tail + "/" + run["anchor"]
                        yield name + anchor, key + anchor


class GuestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = synthetic_public()
        cls.guest = Reader(cls.package)

    def test_all_published_ids_aliases_depths_and_terms_open_without_state(self):
        for name, canonical in targets(self.package):
            with self.subTest(name=name):
                page = self.guest.read("#" + name)
                self.assertEqual(page["target"], canonical)
                self.assertEqual(page["mode"], "published")
                key, *tail = canonical.split("/")
                row = record(self.package, key)
                self.assertEqual(page["summary"]["text"], row["summary"][row["sourceLocale"]])
                self.assertEqual(page["label"]["text"], row["label"][row["sourceLocale"]])
                expected = [v for v in row.get("levels", []) if not tail or v["id"] == tail[0]]
                self.assertEqual(len(page["levels"]), len(expected))
                for actual, source in zip(page["levels"], expected):
                    self.assertEqual(actual["target"], key + "/" + source["id"])
                    self.assertEqual(
                        [t if isinstance(t, str) else t["text"] for t in actual["body"]],
                        [t if isinstance(t, str) else t["text"] for t in source["body"][row["sourceLocale"]]],
                    )
        # The last step and deepest explanation are valid first requests.
        last = record(self.package, "pathway:looking-for-leaves")["steps"][-1]
        self.assertEqual(Reader(self.package).read(last)["id"], "project:leaf-story")
        page = Reader(self.package).read("true-leaves/limits")
        self.assertIn("earlier observation", page["levels"][0]["body"][0])

    def test_advice_has_no_effect_on_available_content(self):
        without = deepcopy(self.package)
        without["links"] = [e for e in without["links"] if not e.get("advisory")]
        other = Reader(without)
        locales = [*self.package["locales"], "PT-br", "es-MX", "pt-PT", "zh-Hant-TW", "ar-EG"]
        for name, canonical in targets(without):
            for locale in locales:
                with self.subTest(name=name, locale=locale):
                    page = self.guest.read(name, locale)
                    self.assertEqual(page["target"], canonical)
                    page["links"] = [link for link in page["links"] if not link.get("advisory")]
                    self.assertEqual(page, other.read(name, locale))
                    for level in page["levels"]:
                        for term in level["body"]:
                            if isinstance(term, dict) and "returnTo" in term:
                                deep = other.read(term["target"], locale)
                                self.assertEqual(deep["summary"], term["definition"])
                                back = other.read(term["returnTo"], locale)
                                self.assertEqual(back["levels"], [level])

    def test_vocabulary_has_definition_exact_destination_and_return_context(self):
        checked = 0
        for row in self.package["records"]:
            levels = self.guest.read(row["id"])["levels"]
            for source, level in zip(row.get("levels", []), levels, strict=True):
                for original, term in zip(source["body"][row["sourceLocale"]], level["body"], strict=True):
                    if isinstance(original, str) or "anchor" not in original:
                        continue
                    checked += 1
                    anchor = "/".join((row["id"], source["id"], original["anchor"]))
                    with self.subTest(route=anchor):
                        self.assertEqual(term["returnTo"], anchor)
                        self.assertEqual(term["target"], original["target"] + "/" + original["level"])
                        deep = self.guest.read(term["target"])
                        self.assertEqual(deep["summary"], term["definition"])
                        self.assertEqual(deep["levels"][0]["target"], term["target"])
                        back = self.guest.read(term["returnTo"])
                        self.assertEqual(back["levels"], [level])
                        self.assertEqual(back["target"], term["returnTo"])
                        self.assertEqual(back["id"], row["id"])
        self.assertGreaterEqual(checked, 6)

    def test_shared_word_never_routes_by_spelling_even_after_rename(self):
        plant = "concept:plant-root"
        algebra = "concept:polynomial-root"
        for word, locale in (("root", "en"), ("RAÍZ", "es-MX")):
            hits = self.guest.meanings(word, locale)
            self.assertEqual([h["id"] for h in hits], [plant, algebra])
            self.assertEqual([h["domains"][0]["id"] for h in hits], ["plants", "math-reasoning"])
        with self.assertRaises(Invalid):
            self.guest.read("root")
        package = deepcopy(self.package)
        record(package, plant)["label"]["en"] = "Plant root"
        renamed = Reader(package)
        for guest in (self.guest, renamed):
            body = guest.read("question:which-root/context")["levels"][0]["body"]
            self.assertEqual((body[1]["text"], body[3]["text"]), ("root", "root"))
            self.assertEqual(guest.read(body[1]["target"])["id"], plant)
            self.assertEqual(guest.read(body[3]["target"])["id"], algebra)
            self.assertNotEqual(body[1]["definition"], body[3]["definition"])
            self.assertEqual(guest.read("botanical-root")["id"], plant)
            self.assertEqual(guest.read("algebraic-root")["id"], algebra)
        self.assertEqual(renamed.read("botanical-root")["label"]["text"], "Plant root")
        self.assertEqual(self.guest.read("botanical-root")["label"]["text"], "Root")

    def test_locale_fallback_and_reference_stability(self):
        page = self.guest.read("primeras-hojas/compare/seed-leaf", "es-MX")
        self.assertEqual(page["label"]["lang"], "es")
        self.assertEqual(page["summary"]["lang"], "en")
        term = page["levels"][0]["body"][1]
        self.assertEqual(term["text"], "cotiledón")
        self.assertEqual(term["target"], "concept:cotyledon/inside")
        self.assertEqual(term["definition"]["lang"], "es")
        self.assertEqual(self.guest.read(term["returnTo"], "es")["target"], page["target"])
        fallback = self.guest.read("seed-leaf/investigate", "es-MX")
        self.assertEqual(fallback["levels"][0]["lang"], "en")
        self.assertEqual(self.guest.read("seed-leaf", "zh-Hant-TW")["label"]["lang"], "en")

    def test_clear_and_invalid_history_cannot_change_access_or_exports(self):
        state = {**learner.empty(), "recordHistory": True}
        before = export(self.package)
        pages = {name: self.guest.read(name) for name, _ in targets(self.package)}
        state = learner.visit(state, "concept:true-leaf/limits", "2026-12-28T01:00:00Z")
        self.assertEqual(self.guest.read(learner.resume(state)), pages["concept:true-leaf/limits"])
        state = learner.forget(state)
        self.assertIsNone(learner.resume(state))
        with self.assertRaises(Invalid):
            learner.restore(b"invalid")
        self.assertEqual(before, export(self.package))
        fresh = Reader(self.package)
        self.assertEqual(pages, {name: fresh.read(name) for name in pages})

    def test_bad_routes_fail_without_redirecting_to_a_different_lesson(self):
        for target in ("", "not-real", "concept:cotyledon/", "seed-leaf/nonexistent",
                       "which-leaves/compare/typo", "seed-leaf/inside/a/b", "source:nist/missing"):
            with self.subTest(target=target), self.assertRaises(Invalid):
                self.guest.read(target)


class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = synthetic_public()
        cls.reader = Reader(cls.package)

    def test_localized_list_and_graph_can_expose_the_same_connections(self):
        for row in self.package["records"]:
            key = row["id"]
            expected = [e for e in self.package["links"] if key in (e["from"], e["to"])]
            links = []
            offset = 0
            while offset is not None:
                page = self.reader.neighborhood(key, "pt-BR", offset=offset, limit=1)
                self.assertEqual(page["center"]["id"], key)
                self.assertEqual(page["target"], key)
                self.assertEqual(page["total"], len(expected))
                self.assertLessEqual(len(page["items"]), 1)
                for item in page["items"]:
                    link = item["link"]
                    other = item["record"]["id"]
                    self.assertEqual({key, other}, {link["from"], link["to"]})
                    self.assertEqual(self.reader.read(other, "pt-BR")["label"], item["record"]["label"])
                    self.assertEqual(link["label"]["lang"], "pt-BR")
                    self.assertTrue(link["why"]["text"])
                    expected_direction = "incoming" if link["to"] == key else "outgoing"
                    if link["type"] == "association":
                        expected_direction = "symmetric"
                    self.assertEqual(item["direction"], expected_direction)
                    links.append((link["from"], link["type"], link["to"]))
                self.assertLessEqual(len(links), len(expected))
                if page["nextOffset"] is not None:
                    self.assertGreater(page["nextOffset"], offset)
                offset = page["nextOffset"]
            self.assertEqual(links, [(e["from"], e["type"], e["to"]) for e in expected])

    def test_deep_link_causal_claim_evidence_and_cross_domain_bridge(self):
        graph = self.reader.neighborhood("botanical-root/functions", "pt-BR")
        self.assertEqual(graph["target"], "concept:plant-root/functions")
        neighbor = graph["items"][0]["record"]
        self.assertEqual((neighbor["id"], neighbor["domains"][0]["id"]),
                         ("concept:polynomial-root", "math-reasoning"))
        graph = self.reader.neighborhood("concept:seed-swelling/observe")
        link = graph["items"][0]["link"]
        self.assertEqual((link["type"], link["claim"]), ("causes", "claim:water-swelling"))
        source = self.reader.neighborhood(link["claim"])["items"][0]
        self.assertEqual(source["link"]["stance"], "supports")
        self.assertTrue(source["link"]["locator"])
        self.assertTrue(self.reader.read(source["record"]["id"])["details"]["url"].startswith("https://"))
        for args in ({"limit": 0}, {"offset": -1}, {"limit": True}):
            with self.assertRaises(Invalid):
                self.reader.neighborhood("botanical-root", **args)
