"""Bounded v1 checks for the bilingual life, plants and health draft."""

from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from accessibility.publication import catalog_checks
from authoring import native
from knowledge import bundle
from knowledge.catalog import validate
from knowledge.formats import Invalid, decode
from knowledge.reader import Reader

HERE = Path(__file__).resolve().parent
STARTER = HERE.parent
LANGUAGES = ("en", "pt-BR")


def index(package):
    return {row["id"]: row for row in package["records"]}


def body_text(level, locale):
    return "".join(run if isinstance(run, str) else run["text"] for run in level["body"][locale])


class StarterChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(STARTER)
        cls.rows = index(cls.catalog)
        cls.learning = {key for key, row in cls.rows.items() if "levels" in row}
        cls.reader = Reader(cls.catalog, preview=True)

    def test_real_v1_bundle_and_closed_public_boundary(self):
        package = self.catalog
        self.assertEqual((package["mode"], package["access"]), ("draft", "free-unconditional"))
        self.assertEqual(set(package["locales"]), set(LANGUAGES))
        self.assertEqual(package["defaultLocale"], "en")
        self.assertEqual({f.stem for f in STARTER.glob("*.json")}, {"manifest", *bundle.PARTS})
        self.assertTrue(all(key.split(":")[1].startswith("lph-") for key in self.rows))
        self.assertEqual(Counter(key.split(":")[0] for key in self.rows), {
            "concept": 18, "question": 5, "pathway": 4, "skill": 3, "learning-object": 6,
            "project": 2, "claim": 21, "source": 23,
        })
        with TemporaryDirectory() as folder:
            unpacked = Path(folder) / "unpacked"
            wire = bundle.export(package)
            bundle.unpack(decode(wire), unpacked)
            self.assertEqual(bundle.export(bundle.load(unpacked)), wire)
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            Reader(package)
        with self.assertRaisesRegex(Invalid, "rights pending|publication requires approval"):
            validate({**package, "mode": "published"})

    def test_two_complete_draft_languages_zero_approvals(self):
        report = catalog_checks(self.catalog)
        self.assertFalse(report["catalogReadyForRenderedChecks"])
        self.assertEqual(report["rightsPending"], ["lph-authored"])
        self.assertEqual((report["lessonRecords"], report["depths"]), (38, 83))
        targets = {"catalog", *self.rows}
        self.assertEqual(set(report["originalsNeedingLanguageReview"]), targets)
        for locale in LANGUAGES:
            section = report["languages"][locale]
            self.assertTrue(section["declared"] and section["matchingUI"])
            for flag in ("missing", "unavailable", "checkEmbeddedText", "vocabularyFallback", "lessonsWithTextGaps"):
                self.assertEqual(section[flag], [], (locale, flag))
            self.assertEqual(set(section["needsLanguageReview"]), targets)
            self.assertEqual(len(section["editions"]), report["depths"])
        coverage = native.report(self.catalog)
        self.assertTrue(coverage["fieldsComplete"])
        self.assertFalse(coverage["nativeReviewsComplete"])
        self.assertEqual(coverage["totals"], {lang: {"unreviewed": len(targets)} for lang in LANGUAGES})
        self.assertEqual({row["target"] for row in self.catalog["translations"]}, targets)
        owners = {"catalog": self.catalog, **self.rows}
        for translation in self.catalog["translations"]:
            source = owners[translation["target"]]
            self.assertEqual(translation["method"], "machine")
            self.assertEqual(translation["sourceRevision"], source["editorial"]["revision"])
            self.assertEqual(translation["sourceLocale"], source["sourceLocale"])
            self.assertEqual({translation["locale"], source["sourceLocale"]}, set(LANGUAGES))
            self.assertEqual(translation["editorial"]["risk"], source["editorial"]["risk"])
            for item in (source, translation):
                editorial = item["editorial"]
                self.assertEqual(editorial["state"], "draft")
                self.assertNotIn("approval", editorial)
                self.assertEqual(editorial["rights"], "lph-authored")
        self.assertEqual(self.catalog["editorial"]["risk"], "medical")
        for key in self.learning:
            row = self.rows[key]
            if "medicine-health" in row["domains"]:
                self.assertEqual(row["editorial"]["risk"], "medical")
        unsafe = deepcopy(self.catalog)
        index(unsafe)["question:lph-breathe"]["editorial"]["risk"] = "standard"
        with self.assertRaisesRegex(Invalid, "medical domain"):
            validate(unsafe)

    def test_concepts_vocabulary_all_depths_and_exact_returns(self):
        concepts = {key for key in self.learning if key.startswith("concept:")}
        maps = {}
        for lang in LANGUAGES:
            routes = {}
            for key in sorted(self.learning):
                lesson = self.reader.read(key, lang)
                self.assertGreaterEqual(len(lesson["levels"]), 2)
                if key in concepts:
                    self.assertEqual([r["target"].split("/")[1] for r in lesson["levels"]], ["idea", "deeper"])
                    words = self.rows[key]["vocabulary"][lang]
                    self.assertTrue(words)
                    for word in words:
                        self.assertIn(key, {r["id"] for r in self.reader.meanings(word, lang)})
                for level in lesson["levels"]:
                    self.assertEqual(level["lang"], lang)
                    self.assertFalse(level["fallback"])
                    self.assertEqual(self.reader.read(level["target"], lang)["levels"], [level])
                    for term in level["body"]:
                        if isinstance(term, str):
                            continue
                        target, origin = term["target"], term["returnTo"]
                        self.assertNotIn(origin, routes)
                        routes[origin] = target
                        destination = self.reader.read(target, lang)
                        self.assertEqual(destination["summary"], term["definition"])
                        self.assertEqual(destination["levels"][0]["lang"], lang)
                        self.assertEqual(self.reader.read(origin, lang)["levels"], [level])
            self.assertEqual(len(routes), 88)
            self.assertEqual({r.split("/")[0] for r in routes.values()}, concepts)
            maps[lang] = routes
        self.assertEqual(maps["en"], maps["pt-BR"])
        # Related structures and processes are not synonyms.
        for lang, word, concept in (("en", "guard cells", "stoma"), ("pt-BR", "células-guarda", "stoma"),
                                    ("en", "concentration gradient", "diffusion"), ("pt-BR", "filamento branquial", "gill")):
            self.assertNotIn("concept:lph-" + concept, {r["id"] for r in self.reader.meanings(word, lang)})

    def test_all_learning_records_have_a_route_without_prerequisites(self):
        neighbors = defaultdict(set)
        for link in self.catalog["links"]:
            if link["type"] == "evidence":
                continue
            self.assertIn(link["type"], {"association", "application", "soft-foundation"})
            if link["type"] == "soft-foundation":
                self.assertIs(link["advisory"], True)
            neighbors[link["from"]].add(link["to"])
            neighbors[link["to"]].add(link["from"])
        visited = set()
        todo = ["pathway:lph-living"]
        while todo:
            node = todo.pop()
            if node not in visited:
                visited.add(node)
                todo.extend(neighbors[node] - visited)
        self.assertEqual(visited, self.learning)
        domains = set()
        for path in (r for r in self.rows.values() if "steps" in r):
            self.assertTrue(path["optional"])
            self.assertTrue(path["steps"][0].startswith("question:"))
            domains.add(path["domains"][0])
            for step in reversed(path["steps"]):
                self.assertEqual(self.reader.read(step, "pt-BR")["id"], step)
        self.assertEqual(domains, {"life-science", "plants", "medicine-health"})

    def test_every_claim_and_reference_is_used_and_citation_only(self):
        rights = {item["id"]: item for item in self.catalog["rights"]}
        claims = {key for key in self.rows if key.startswith("claim:")}
        sources = {key for key in self.rows if key.startswith("source:")}
        self.assertEqual({cid for key in self.learning for cid in self.rows[key]["claims"]}, claims)
        evidence = [item for item in self.catalog["links"] if item["type"] == "evidence"]
        self.assertEqual({item["from"] for item in evidence if item["stance"] == "supports"}, claims)
        self.assertEqual({item["to"] for item in evidence}, sources)
        self.assertTrue(any(item["from"] == "claim:lph-sun-privet" and item["stance"] == "qualifies"
                            for item in evidence))
        self.assertEqual(len({self.rows[key]["url"] for key in sources}), len(sources))
        for key in sources:
            source = self.rows[key]
            pointer = rights[source["locatorRights"]]
            self.assertEqual((pointer["license"], pointer["use"]), ("citation-only", "reference"))
            self.assertTrue(pointer["credit"] and pointer["basis"] and source["checked"])
            self.assertTrue(source["url"].startswith("https://"))
            self.assertIn("internet", source["summary"]["en"].lower())
            self.assertIn("internet", source["summary"]["pt-BR"].lower())
        for link in evidence:
            self.assertTrue(link["locator"])
            self.assertEqual(set(link["why"]), set(LANGUAGES))
        unsupported = deepcopy(self.catalog)
        unsupported["links"] = [e for e in unsupported["links"] if e["from"] != "claim:lph-gills"]
        with self.assertRaisesRegex(Invalid, "no supporting evidence"):
            validate(unsupported)

    def test_independent_arithmetic_and_equivalent_forms(self):
        pairs = {}
        for stem in ("stripe", "patch", "poll"):
            cards = self.rows["learning-object:lph-" + stem + "-cards"]
            tab = self.rows["learning-object:lph-" + stem + "-table"]
            data = tab["representation"]
            self.assertEqual(cards["representation"], {"kind": "text"})
            self.assertEqual((data["kind"], data["origin"]), ("table", "fictional"))
            self.assertEqual(cards["objective"], tab["objective"])
            self.assertEqual(cards["claims"], tab["claims"])
            self.assertEqual(cards["levels"][1], tab["levels"][1])
            self.assertEqual(cards["levels"][1]["id"], "feedback")
            rows = data["rows"]
            self.assertTrue(all(s.isascii() and s.isdecimal() for row in rows for s in row))
            pairs[stem] = {key: (int(a), int(b)) for key, a, b in rows}
            self.assertEqual(len(pairs[stem]), len(rows))
            for lang in LANGUAGES:
                text = body_text(cards["levels"][0], lang)
                for key, a, b in rows:
                    self.assertIn(key, data["caption"][lang])
                    for number in (key, a, b):
                        self.assertIn(number, text)
                self.assertEqual(len(data["columns"]), 3)
                self.assertTrue(all(col[lang] for col in data["columns"]))

        striped = {code for code, pair in pairs["stripe"].items() if 1 in pair}
        self.assertEqual(striped, {"411", "412"})
        self.assertEqual({code for code, pair in pairs["stripe"].items() if len(set(pair)) == 2}, {"412"})
        self.assertEqual(pairs["stripe"]["413"], (2, 2))
        patches = pairs["patch"]
        self.assertGreater(patches["421"][1], patches["422"][1])
        self.assertEqual({k: Fraction(count, area) for k, (area, count) in patches.items()},
                         {"421": 60, "422": 75})
        poll = pairs["poll"]
        self.assertLess(poll["431"][1], poll["432"][1])
        shares = {key: Fraction(yes * 100, total) for key, (total, yes) in poll.items()}
        self.assertEqual((shares["431"] - shares["432"], shares["431"] / shares["432"]), (10, 2))
        for lang in LANGUAGES:
            patch = body_text(self.rows["learning-object:lph-patch-table"]["levels"][1], lang)
            for result in ("60", "75", "mm²"):
                self.assertIn(result, patch)
            for lesson, level in [("question:lph-twice", 1), ("learning-object:lph-poll-table", 1),
                                  ("project:lph-headline", 1)]:
                text = body_text(self.rows[lesson]["levels"][level], lang)
                for result in ("20%", "10%", "percentage point" if lang == "en" else "pontos percentuais"):
                    self.assertIn(result, text)
            bounds = body_text(self.rows["concept:lph-denominator"]["levels"][1], lang)
            for possible in (12, 42):
                self.assertIn(f"{possible * 100 // 50}%", bounds)

    def test_preflight_catches_shared_prose_missing_feedback_and_stale_text(self):
        damaged = deepcopy(self.catalog)
        table = "learning-object:lph-stripe-table"
        cards = "learning-object:lph-stripe-cards"
        stale = "question:lph-sun"
        rows = index(damaged)
        rows[table]["representation"]["rows"][0][0] = "plant"
        del rows[cards]["levels"][1]["body"]["en"]
        rows[stale]["editorial"]["revision"] += 1
        validate(damaged)  # A v1 draft can have these gaps. They must remain visible.
        accessibility = catalog_checks(damaged)["languages"]
        coverage = native.report(damaged)
        self.assertFalse(coverage["fieldsComplete"])
        status = {(r["target"], r["locale"]): r["status"] for r in coverage["items"]}
        for lang in LANGUAGES:
            self.assertEqual(status[table, lang], "missing")
            self.assertIn([table, "rows/0/0", None, "unlocalized"], accessibility[lang]["checkEmbeddedText"])
        self.assertIn(cards, accessibility["en"]["lessonsWithTextGaps"])
        self.assertEqual(status[cards, "en"], "missing")
        translated_lang = next(t["locale"] for t in damaged["translations"] if t["target"] == stale)
        self.assertEqual(status[stale, translated_lang], "stale")
        self.assertIn(stale, accessibility[translated_lang]["lessonsWithTextGaps"])

    def test_brazilian_feedback_and_caption_gaps_stay_visible(self):
        key = "learning-object:lph-poll-table"
        for part in ("feedback", "caption"):
            with self.subTest(part=part):
                damaged = deepcopy(self.catalog)
                record = index(damaged)[key]
                self.assertEqual(record["sourceLocale"], "en")
                if part == "feedback":
                    del record["levels"][1]["body"]["pt-BR"]
                else:
                    del record["representation"]["caption"]["pt-BR"]
                preview = Reader(damaged, preview=True).read(key + "/feedback", "pt-BR")
                selected = (preview["levels"][0] if part == "feedback"
                            else preview["details"]["representation"]["caption"])
                self.assertTrue(selected["fallback"])
                self.assertEqual(selected["lang"], "en")
                report = catalog_checks(damaged)["languages"]
                self.assertEqual(report["pt-BR"]["lessonsWithTextGaps"], [key])
                self.assertEqual(report["en"]["lessonsWithTextGaps"], [])
                missing = {(r["target"], r["locale"]) for r in native.report(damaged)["items"] if r["missing"]}
                self.assertEqual(missing, {(key, "pt-BR")})
        invalid = deepcopy(self.catalog)
        invalid["rights"] = [item for item in invalid["rights"] if item["id"] != "lph-ref-numbers"]
        with self.assertRaisesRegex(Invalid, "reference rights required"):
            validate(invalid)
