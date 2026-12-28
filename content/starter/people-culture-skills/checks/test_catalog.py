"""Run with unittest discovery from the project root. Only fictional inputs."""

from collections import Counter
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from authoring import native
from knowledge import bundle, inventory
from knowledge.catalog import validate
from knowledge.formats import Invalid
from knowledge.reader import Reader

from reconcile import LANGS, LANE, PILOT, index, mapping, proposed_plan


def routes(catalog):
    """Map authored and aliased URLs to canonical destinations including term anchors."""
    result = {}
    for row in catalog["records"]:
        for name in [row["id"], *row.get("aliases", [])]:
            result[name] = row["id"]
            for level in row.get("levels", []):
                path = name + "/" + level["id"]
                result[path] = row["id"] + "/" + level["id"]
                for run in level["body"][row["sourceLocale"]]:
                    if isinstance(run, dict) and "anchor" in run:
                        result[path + "/" + run["anchor"]] = result[path] + "/" + run["anchor"]
    return result


def localized(data):
    if isinstance(data, dict):
        if "fallback" in data:
            yield data
        for value in data.values():
            yield from localized(value)
    elif isinstance(data, list):
        for item in data:
            yield from localized(item)


class CatalogTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.local = bundle.load(LANE)
        cls.rows = index(cls.local)
        cls.view = Reader(cls.local, preview=True)
        cls.spec = mapping()
        cls.pilot = bundle.load(PILOT)

    def test_draft_round_trip_and_public_gate(self):
        data = self.local
        self.assertEqual((data["mode"], data["access"]), ("draft", "free-unconditional"))
        self.assertEqual(data["taxonomy"], self.pilot["taxonomy"])
        with self.assertRaisesRegex(Invalid, "unpublished"):
            Reader(data)
        rejected = deepcopy(data)
        rejected["mode"] = "published"
        with self.assertRaises(Invalid):
            validate(rejected)
        (LANE / "dist").mkdir(exist_ok=True)
        with TemporaryDirectory(dir=LANE / "dist") as where:
            target = Path(where) / "six"
            bundle.unpack(data, target)
            self.assertEqual(len(list(target.iterdir())), 6)
            again = bundle.load(target)
            self.assertEqual(again, data)
            self.assertEqual(bundle.export(data), bundle.export(again))

    def test_independent_direct_access_at_all_depths(self):
        for lang in LANGS:
            for path, canonical in routes(self.local).items():
                page = self.view.read(path, lang)
                self.assertEqual(page["target"], canonical)
                for item in localized(page):
                    self.assertEqual((item["lang"], item["fallback"], item["review"]),
                                     (lang, False, "draft"), path)
                for level in page["levels"]:
                    for run in level["body"]:
                        if isinstance(run, dict) and "returnTo" in run:
                            back = self.view.read(run["returnTo"], lang)
                            self.assertEqual(back["levels"], [level])
                            deep = self.view.read(run["target"], lang)
                            self.assertEqual(deep["summary"], run["definition"])
            for row in self.rows.values():
                if "steps" in row:
                    self.assertIs(row["optional"], True)
                    for target in reversed(row["steps"]):
                        self.assertEqual(self.view.read(target, lang)["id"], target)

    def test_connected_learning_records_and_explained_neighborhoods(self):
        lessons = {key for key, r in self.rows.items() if "levels" in r}
        steps = {step for r in self.rows.values() for step in r.get("steps", [])}
        self.assertEqual(lessons - {"question:pcs-square"} - steps, {
            "pathway:pcs-" + suffix for suffix in ("verify", "context", "retell", "share")})
        seen, todo = set(), ["question:pcs-square"]
        while todo:
            here = todo.pop()
            if here in seen:
                continue
            seen.add(here)
            offset, found = 0, []
            while offset is not None:
                part = self.view.neighborhood(here, "pt-BR", offset=offset, limit=3)
                for item in part["items"]:
                    todo.append(item["record"]["id"])
                    edge = item["link"]
                    self.assertEqual(edge["why"]["lang"], "pt-BR")
                    found.append(edge)
                offset = part["nextOffset"]
            self.assertEqual(found, self.view.read(here, "pt-BR")["links"])
        self.assertEqual(seen, lessons)
        for edge in self.local["links"]:
            self.assertNotIn(edge["type"], {"hard-prerequisite", "causes"})
            if edge["type"] == "soft-foundation":
                self.assertIs(edge["advisory"], True)

    def test_meanings_and_accentless_portuguese(self):
        for phrase, concept, lang in [("cronica", "cronica", "pt-BR"),
                                      ("vies de selecao", "selection", "pt-BR"),
                                      ("historIa", "charter", "pt-BR"),
                                      ("point of view", "voice", "en")]:
            self.assertIn("concept:pcs-" + concept,
                          [r["id"] for r in self.view.meanings(phrase, lang)])

    def test_note_and_notice_keep_unsupported_events_and_promises_open(self):
        for lang, unknown, event, certainty, context in [
            ("en", "how or when it got there", "“Dropped” adds an event",
             "makes the delay sound settled", "whether they are making a commitment"),
            ("pt-BR", "como nem quando foi parar ali", "“Deixou cair” acrescenta um acontecimento",
             "o atraso parece certo", "se a pessoa assume um compromisso"),
        ]:
            with self.subTest(lang=lang):
                note = self.view.read("learning-object:pcs-note/check", lang)["levels"][0]["body"][0]
                self.assertIn(unknown, note)
                self.assertIn(event, note)
                notice = self.view.read("concept:pcs-register/probe", lang)["levels"][0]["body"]
                self.assertIn(certainty, notice[0])
                self.assertIn(context, notice[0])
                self.assertEqual(notice[1]["target"], "concept:pcs-frame/look")

    def test_teachings_keep_their_attribution_and_distinct_limits(self):
        for lang, instruction, duty, limit, protection in [
            ("en", "must set aside", "moral duty", "a just public order", "even to those"),
            ("pt-BR", "deve deixar de lado", "dever moral", "justa ordem pública", "até para quem"),
        ]:
            with self.subTest(lang=lang):
                lesson = self.view.read("concept:pcs-conscience", lang)
                inquiry = self.view.read("claim:pcs-inquiry", lang)
                for text in [inquiry["summary"]["text"], *(level["body"][0] for level in lesson["levels"])]:
                    self.assertIn("bahá’í", text.lower())
                    self.assertIn(instruction, text)
                    self.assertIn("preconceived ideas" if lang == "en" else "ideias preconcebidas", text)
                source, = inquiry["links"]
                self.assertEqual(source["to"], "source:pcs-search")
                self.assertIn("14.7–14.8", source["locator"])
                self.assertIn("14.8", source["why"]["text"])
                declaration = self.view.read("claim:pcs-conscience", lang)
                council, = declaration["links"]
                self.assertEqual(council["to"], "source:pcs-council")
                self.assertIn("§ 2", council["locator"])
                self.assertIn(duty, council["why"]["text"])
                self.assertIn(limit, council["why"]["text"])
                self.assertIn(protection, declaration["details"]["scope"]["text"])

    def test_exact_machine_drafts_and_native_preflight(self):
        report = native.report(self.local)
        self.assertTrue(report["fieldsComplete"])
        self.assertFalse(report["nativeReviewsComplete"])
        self.assertEqual(report["totals"], {x: {"unreviewed": len(self.rows) + 1} for x in LANGS})
        self.assertEqual({r["sourceLocale"] for r in self.rows.values()}, set(LANGS))
        for entry in [self.local, *self.rows.values(), *self.local["translations"]]:
            self.assertEqual(entry["editorial"]["state"], "draft")
            self.assertNotIn("approval", entry["editorial"])
            self.assertIn("machine", entry["editorial"]["author"])
            self.assertEqual(entry.get("method", "machine"), "machine")
        self.assertTrue(all(e["method"] in {"machine", "original"} and not e["stale"]
                            and not e["missing"] for e in report["items"]))

    def test_missing_stale_and_shared_table_text_are_detected(self):
        bad = deepcopy(self.local)
        records = index(bad)
        del records["concept:pcs-origin"]["levels"][0]["body"]["pt-BR"]
        records["question:pcs-poll"]["editorial"]["revision"] += 1
        records["learning-object:pcs-tally"]["representation"]["rows"][0][0] = "morning"
        data = native.report(bad)
        self.assertFalse(data["fieldsComplete"])
        flagged = {(i["target"], i["locale"]): i["status"] for i in data["items"]}
        self.assertEqual(flagged["concept:pcs-origin", "pt-BR"], "missing")
        self.assertEqual(flagged["question:pcs-poll", "pt-BR"], "stale")
        for lang in LANGS:
            self.assertEqual(flagged["learning-object:pcs-tally", lang], "missing")

    def test_every_claim_reachable_and_supported_by_a_specific_citation(self):
        used = {c for row in self.rows.values() for c in row.get("claims", [])}
        self.assertEqual(used, {k for k in self.rows if k.startswith("claim:")})
        sources = {k for k in self.rows if k.startswith("source:")}
        evidence = [e for e in self.local["links"] if e["type"] == "evidence"]
        self.assertEqual({e["from"] for e in evidence if e["stance"] == "supports"}, used)
        self.assertEqual({e["to"] for e in evidence}, sources)
        self.assertTrue(all(e["locator"].strip() and set(e["why"]) == set(LANGS) for e in evidence))
        rights = {x["id"]: x for x in self.local["rights"]}
        self.assertEqual(len(sources), len({self.rows[s]["locatorRights"] for s in sources}))
        self.assertEqual(Counter(x["license"] for x in rights.values()),
                         {"pending": 1, "citation-only": len(sources)})
        for ref in sources:
            self.assertEqual(rights[self.rows[ref]["locatorRights"]]["use"], "reference")

    def test_safety_follows_all_lessons_and_translations(self):
        safety = {"source:pcs-distance", "source:pcs-withdraw", "claim:pcs-safe",
                  "concept:pcs-boundary", "question:pcs-space", "skill:pcs-leave",
                  "learning-object:pcs-exit", "pathway:pcs-share"}
        self.assertEqual({k for k, v in self.rows.items() if v["editorial"]["risk"] == "safety"}, safety)
        self.assertEqual({t["target"] for t in self.local["translations"]
                          if t["editorial"]["risk"] == "safety"}, safety | {"catalog"})
        for key in safety:
            self.assertEqual(self.rows[key]["editorial"]["risk"], "safety")
        for name in ("question:pcs-space", "pathway:pcs-share", "learning-object:pcs-exit"):
            bad = deepcopy(self.local)
            index(bad)[name]["editorial"]["risk"] = "standard"
            with self.assertRaisesRegex(Invalid, "must carry safety"):
                validate(bad)

    def test_actual_poll_and_budget_tables_match_the_worked_results(self):
        def rows(key):
            table = self.rows["learning-object:pcs-" + key]["representation"]
            return [list(map(int, row)) for row in table["rows"]]

        poll = rows("tally")
        self.assertEqual(poll, [[9, 8, 2], [18, 3, 3]])
        moving = sum(row[1] for row in poll)
        total = sum(y + n for _, y, n in poll)
        self.assertEqual((moving, total, moving * 100 / total), (11, 16, 68.75))
        self.assertEqual(sum(100 * y / (y+n) for _, y, n in poll) / len(poll), 65)
        costs = rows("costs")
        self.assertEqual(costs, [[n, 30 + 15*n, 30 + 15*n + 12] for n in (5, 6)])
        self.assertEqual([120 - row[2] for row in costs], [3, -12])
        for pair, numbers in [(("tally", "cards"), (11, 16)), (("prices", "costs"), (117, 132))]:
            a, b = [self.rows["learning-object:pcs-" + key] for key in pair]
            self.assertEqual(a["objective"], b["objective"])
            for row in (a, b):
                for lang in LANGS:
                    feedback = next(l for l in row["levels"] if l["id"] == "check")["body"][lang]
                    text = "".join(r if isinstance(r, str) else r["text"] for r in feedback)
                    for value in numbers:
                        self.assertIn(str(value), text)

    def test_one_proposed_slice_per_topic_per_language_without_inventory_edits(self):
        original = inventory.load()
        plan = proposed_plan(self.local, self.spec)
        result = inventory.report(plan, self.local)
        self.assertEqual(inventory.load(), original)
        expected = {x["id"] for x in original["clusters"] if x["proposal"].startswith("pe")}
        self.assertEqual({s["cluster"] for s in plan["evidence"]}, expected)
        self.assertEqual(result["totals"]["draft"], 2 * len(expected))
        self.assertEqual(result["totals"]["reviewed"] + result["totals"]["published"], 0)
        for section in result["clusters"]:
            for row in section["slots"]:
                if row["status"] == "draft":
                    self.assertFalse(row["rightsCleared"] or row["reviewsComplete"])
        plan["evidence"][0]["revision"] += 1
        with self.assertRaisesRegex(Invalid, "wrong evidence revision"):
            inventory.report(plan, self.local)

    def test_planning_tracks_each_translation_independently(self):
        local = deepcopy(self.local)
        targets = {row["proposal"]: row["target"] for row in self.spec["topics"]}
        self.assertEqual(targets["pe02-c"], "learning-object:pcs-note/read")
        self.assertEqual(targets["pe03-c"], "concept:pcs-conscience/probe")
        edition, = (t for t in local["translations"]
                    if t["target"] == "learning-object:pcs-note" and t["locale"] == "pt-BR")
        edition["editorial"]["revision"] += 1
        plan = proposed_plan(local, self.spec)
        slots = {(s["target"], s["locale"]): s for s in plan["evidence"]}
        for proposal in ("pe02-c", "pe03-c"):
            target = targets[proposal]
            original = self.rows[target.split("/")[0]]
            self.assertEqual(slots[target, "en"]["revision"], original["editorial"]["revision"])
            self.assertNotIn("translationRevision", slots[target, "en"])
        self.assertEqual(slots[targets["pe02-c"], "pt-BR"]["translationRevision"],
                         edition["editorial"]["revision"])
        self.assertEqual(inventory.report(plan, local)["totals"]["draft"], 30)
        slots[targets["pe02-c"], "pt-BR"]["translationRevision"] -= 1
        with self.assertRaisesRegex(Invalid, "wrong translation revision"):
            inventory.report(plan, local)
        edition["sourceRevision"] -= 1
        with self.assertRaisesRegex(Invalid, "stale translation"):
            proposed_plan(local, self.spec)
        local["translations"].remove(edition)
        with self.assertRaisesRegex(Invalid, "missing or stale translation"):
            proposed_plan(local, self.spec)
