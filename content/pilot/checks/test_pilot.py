"""Acceptance evidence for the bilingual M3 draft, with no approval fixtures."""

import re
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from accessibility.publication import catalog_checks
from authoring import native
from content.pilot.checks.coverage_proposal import PILOT, propose
from content.pilot.checks.edition_inventory import rows as edition_rows, summary as edition_summary
from knowledge import bundle, inventory, revisions
from knowledge.formats import Invalid
from knowledge.reader import Reader

LANGUAGES = {"en", "pt-BR"}
PAIRS = {
    "bound-an-event": ("two-notes", "two-checks"),
    "compare-outcomes": ("stage-cards", "stage-data"),
    "trace-a-signal": ("signal-sketch", "signal-map"),
    "compare-timbre": ("tone-cards", "tone-data"),
    "model-flight": ("flight-notes", "flight-data"),
}


def mappings(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from mappings(child)
    if isinstance(value, list):
        for child in value:
            yield from mappings(child)


def missing_edition_fields(value):
    """The shared format permits partial drafts. M3 aims for both on every field."""
    return [field for field in mappings(value) if LANGUAGES & field.keys() and field.keys() != LANGUAGES]


def connected(ids, links):
    neighbors = defaultdict(set)
    for link in links:
        start, end = link["from"], link["to"]
        if start in ids and end in ids:
            neighbors[start].add(end)
            neighbors[end].add(start)
    reached = set()
    frontier = {min(ids)}
    while frontier:
        current = frontier.pop()
        reached.add(current)
        frontier.update(neighbors[current] - reached)
    return reached


class PilotChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = bundle.load(PILOT)
        cls.reader = Reader(cls.catalog, preview=True)
        cls.records = {row["id"]: row for row in cls.catalog["records"]}
        cls.links = cls.catalog["links"]
        cls.learning = {key for key, row in cls.records.items() if "levels" in row}

    def test_unchanged_public_boundary_and_draft_provenance(self):
        self.assertEqual(self.catalog["mode"], "draft")
        self.assertEqual(self.catalog["access"], "free-unconditional")
        with self.assertRaisesRegex(Invalid, "unpublished catalog"):
            Reader(self.catalog)
        owners = {"catalog": self.catalog, **self.records}
        for item in (*owners.values(), *self.catalog["translations"]):
            self.assertEqual(item["editorial"]["state"], "draft")
            self.assertNotIn("approval", item["editorial"])
        self.assertCountEqual((t["target"] for t in self.catalog["translations"]), owners.keys())
        for t in self.catalog["translations"]:
            self.assertEqual(t["method"], "machine")
            self.assertEqual(t["sourceRevision"], owners[t["target"]]["editorial"]["revision"])
        self.assertEqual(self.reader.read("question:from-seed")["label"]["lang"], "en")
        self.assertEqual(self.records["question:from-seed"]["sourceLocale"], "pt-BR")

    def test_round_trip_and_permanent_routes(self):
        revisions.compare(bundle.load(), self.catalog)
        data = bundle.export(self.catalog)
        with TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            path.write_bytes(data)
            restored = Path(temp) / "editable"
            bundle.unpack(bundle.load(path), restored)
            self.assertEqual(sorted(f.name for f in restored.iterdir()),
                             sorted(f.name for f in PILOT.glob("*.json")))
            self.assertEqual(bundle.export(bundle.load(restored)), data)
        for row in self.records.values():
            for alias in row.get("aliases", []):
                self.assertEqual(self.reader.read(alias)["id"], row["id"])

    def test_every_edition_including_vocabulary_links_captions_and_feedback(self):
        self.assertEqual(set(self.catalog["locales"]), LANGUAGES)
        self.assertFalse(missing_edition_fields(self.catalog))
        for key in self.records:
            if key.startswith("concept:"):
                self.assertEqual(self.records[key]["vocabulary"].keys(), LANGUAGES)
            for locale in LANGUAGES:
                page = self.reader.read(key, locale)
                for field in mappings(page):
                    if "fallback" in field:
                        self.assertFalse(field["fallback"], (key, locale))
                        self.assertEqual(field["lang"], locale)
                        self.assertEqual(field["review"], "draft")
        # Prove that eliminating just a caption cannot silently count as complete.
        table = deepcopy(self.records["learning-object:flight-data"])
        del table["representation"]["caption"]["pt-BR"]
        self.assertEqual(len(missing_edition_fields(table)), 1)
        for word, locale in [("root", "en"), ("raiz", "pt-BR")]:
            meanings = self.reader.meanings(word, locale)
            self.assertEqual({m["id"] for m in meanings}, {"concept:plant-root", "concept:polynomial-root"})
            self.assertEqual(len({m["domains"][0]["id"] for m in meanings}), 2)
        for term, target in [("germinacao", "germination"), ("frequencia", "frequency"),
                             ("orbita", "orbit"), ("interpolacao", "interpolation")]:
            self.assertIn("concept:" + target, {m["id"] for m in self.reader.meanings(term, "pt-BR")})

    def test_every_depth_and_return_address_without_progress(self):
        for key in self.learning:
            routes = {}
            for locale in LANGUAGES:
                page = self.reader.read(key, locale)
                self.assertGreaterEqual(len(page["levels"]), 2)
                routes[locale] = {}
                for level in page["levels"]:
                    path = level["target"]
                    self.assertEqual(self.reader.read(path, locale)["levels"], [level])
                    for run in level["body"]:
                        if not isinstance(run, dict) or "returnTo" not in run:
                            continue
                        destination, anchor = run["target"], run["returnTo"]
                        target = self.reader.read(destination, locale)
                        self.assertEqual(run["definition"], target["summary"])
                        self.assertEqual(self.reader.read(anchor, locale)["levels"], [level])
                        routes[locale][anchor] = destination
            self.assertTrue(routes["en"], key)
            self.assertEqual(routes["en"], routes["pt-BR"])
            if key.startswith("pathway:"):
                self.assertTrue(self.records[key]["optional"])
                for step in reversed(self.records[key]["steps"]):
                    self.assertEqual(self.reader.read(step)["id"], step)

    def test_navigation_and_relationships_even_without_learning_activities(self):
        concepts = {key for key in self.learning if key.startswith("concept:")}
        self.assertEqual(connected(self.learning, self.links), self.learning)
        self.assertEqual(connected(concepts, self.links), concepts)
        self.assertEqual(Counter(key.partition(":")[0] for key in self.learning), {
            "concept": 47, "skill": 5, "question": 11, "learning-object": 11, "project": 3, "pathway": 3,
        })
        for key in self.learning:
            for locale in LANGUAGES:
                expected = self.reader.read(key, locale)["links"]
                cursor, seen = 0, []
                while cursor is not None:
                    page = self.reader.neighborhood(key, locale, offset=cursor, limit=3)
                    self.assertTrue(page["items"])
                    seen.extend(item["link"] for item in page["items"])
                    cursor = page["nextOffset"]
                    self.assertLessEqual(len(seen), len(expected))
                self.assertEqual(seen, expected)
        triples = {(e["from"], e["type"], e["to"]) for e in self.links}
        for start, kind, end in (
            ("light-signal", "causes", "cotyledon-opening"),
            ("string-vibration", "association", "frequency"),
            ("string-vibration", "causes", "soundboard-vibration"),
            ("string-vibration", "causes", "electrical-signal"),
            ("period", "association", "sampling-interval"),
            ("envelope", "association", "keyframe"),
            ("frame-sequence", "association", "sampling-interval"),
        ):
            self.assertIn(("concept:" + start, kind, "concept:" + end), triples)
        for link in self.links:
            if link["type"] in ("hard-prerequisite", "soft-foundation"):
                self.assertIs(link["advisory"], True)
            if link["type"] == "causes":
                self.assertNotIn("concept:frequency", (link["from"], link["to"]))
                self.assertEqual(self.records[link["claim"]]["kind"], "causal")

    def test_trace_each_claim_to_a_citable_passage_and_its_rights(self):
        claims = {k for k in self.records if k.startswith("claim:")}
        sources = {k for k in self.records if k.startswith("source:")}
        evidence = [e for e in self.links if e["type"] == "evidence"]
        self.assertEqual({c for k in self.learning for c in self.records[k]["claims"]}, claims)
        self.assertEqual({e["from"] for e in evidence if e["stance"] == "supports"}, claims)
        self.assertEqual({e["to"] for e in evidence}, sources)
        for edge in evidence:
            self.assertTrue(edge["locator"].strip())
            self.assertEqual(edge["why"].keys(), LANGUAGES)
            self.assertEqual(self.records[edge["from"]]["scope"].keys(), LANGUAGES)

        ledger = {r["id"]: r for r in self.catalog["rights"]}
        self.assertEqual(ledger["original"]["license"], "pending")
        optional = set()
        for key in sources:
            row = self.records[key]
            self.assertTrue(row["url"].startswith("https://"))
            self.assertTrue(row["publisher"] and row["checked"])
            credit = ledger[row["locatorRights"]]
            self.assertEqual((credit["use"], credit["license"]), ("reference", "citation-only"))
            self.assertTrue(credit["credit"] and credit["basis"])
            en, br = row["summary"]["en"], row["summary"]["pt-BR"]
            self.assertIn("External text in", en)
            self.assertIn("Texto externo em", br)
            self.assertIn("connection", en)
            self.assertIn("conexão", br)
            self.assertEqual("Optional reading." in en, "Leitura opcional." in br)
            if "Optional reading." in en:
                optional.add(key)
        self.assertEqual(len(optional), 10)
        self.assertEqual({self.records[k]["sourceLocale"] for k in optional}, LANGUAGES)
        for suffix, terms in {
            "tomato-chapter": "by/4.0", "violoes": "by/4.0", "germination-review": "by/4.0",
            "leaf-formation": "by/4.0", "biology-2e": "by-nc-sa/4.0", "satellite": "by-nc-sa/4.0",
            "css-en": "by-sa/2.5", "css-pt": "by-sa/2.5", "esoil": "by-nc-nd/4.0",
        }.items():
            resource = self.records["source:" + suffix]
            self.assertEqual(ledger[resource["locatorRights"]]["terms"],
                             "https://creativecommons.org/licenses/" + terms + "/")

    def test_mass_observation_and_timing_inference_remain_distinct(self):
        mass, timing = "claim:barley-mass", "claim:mass-and-stage"
        self.assertEqual(self.records[mass]["kind"], "observation")
        self.assertEqual(self.records[timing]["kind"], "inference")
        self.assertTrue({mass, timing} <= set(self.records["question:more-mass"]["claims"]))
        evidence = [e for e in self.links if e["from"] == mass and e["type"] == "evidence"]
        self.assertEqual([e["to"] for e in evidence], ["source:esoil"])
        self.assertIn("3E", evidence[0]["locator"])
        self.assertIn("day 15", evidence[0]["locator"])
        self.assertIn("4C", evidence[0]["locator"])
        article = self.records["source:esoil"]
        self.assertEqual(article["url"], "https://pubmed.ncbi.nlm.nih.gov/38147542/")
        credit = next(r for r in self.catalog["rights"] if r["id"] == article["locatorRights"])
        self.assertIn("10.1073/pnas.2304135120", credit["credit"])
        for locale, name in [("en", "dry mass"), ("pt-BR", "massa seca")]:
            for term in (name, "3E", "4C", "10.1073/pnas.2304135120"):
                self.assertIn(term, article["summary"][locale])
            self.assertIn(name, self.records[mass]["summary"][locale])
            self.assertIn(name, self.records[timing]["summary"][locale])

    def test_each_skill_can_use_either_prose_or_a_fictional_table(self):
        self.assertEqual({"skill:" + k for k in PAIRS}, {k for k in self.learning if k.startswith("skill:")})
        for skill, (prose, table) in PAIRS.items():
            for suffix, form in [(prose, "text"), (table, "table")]:
                key = "learning-object:" + suffix
                row = self.records[key]
                self.assertEqual(row["objective"], "skill:" + skill)
                self.assertEqual(row["representation"]["kind"], form)
                if form == "table":
                    self.assertEqual(row["representation"]["origin"], "fictional")
                for locale in LANGUAGES:
                    levels = self.reader.read(key, locale)["levels"]
                    self.assertEqual(len(levels), 2)
                    self.assertTrue(levels[0]["body"])
                    self.assertEqual(levels[1]["target"], key + "/feedback")
                    self.assertTrue(levels[1]["body"])
        diary = self.records["learning-object:seedling-stages"]["levels"][0]["body"]
        self.assertIn("2.5 cm", diary["en"][0])
        self.assertIn("2,5 cm", diary["pt-BR"][0])

    def test_recompute_the_examples_from_the_supplied_numbers(self):
        def rows(name):
            return self.records["learning-object:" + name]["representation"]["rows"]

        # The last negative check is excluded. The first positive is included.
        def bounds(checks):
            return (max(t for t, v in checks if v == "0"), min(t for t, v in checks if v == "1"))

        self.assertEqual(rows("two-checks"), [["4", "2", "0"], ["6", "2", "1"]])
        observations = [(int(t), v) for t, _, v in rows("two-checks")]
        self.assertEqual(bounds(observations), (4, 6))
        for mark, expected in [("0", (5, 6)), ("1", (4, 5)), ("?", (4, 6))]:
            self.assertEqual(bounds(observations + [(5, mark)]), expected)
        a, b = rows("stage-data")
        self.assertEqual(a, ["101", "48", "5", "6"])
        self.assertEqual(b, ["102", "36", "3", "4"])
        self.assertEqual(int(a[1]) - int(b[1]), 12)
        self.assertLess(int(b[3]), int(a[2]))  # Plant 102 was visible before 101's last absence.
        mechanical, electric = rows("signal-map")
        self.assertEqual(mechanical, ["201", "1", "2", "3", "7", "—"])
        self.assertEqual(electric, ["202", "1", "4", "?", "6", "7"])
        self.assertEqual(set("1234567") - set(mechanical[1:] + electric[1:]), {"5"})
        a, b, c = rows("tone-data")
        self.assertEqual(a, ["301", "6", "3", "1", "10"])
        self.assertEqual(b, ["302", "6", "1", "3", "30"])
        self.assertEqual(c, ["303", "6", "3", "1", "30"])
        self.assertEqual(a[1:4], c[1:4])
        self.assertEqual(int(c[4]) - int(a[4]), 20)
        self.assertEqual((b[1], b[4]), (c[1], c[4]))
        self.assertEqual(b[2:4], c[2:4][::-1])
        self.assertGreater(int(b[3]), int(c[3]))
        self.assertEqual([[int(n) for n in row] for row in rows("flight-data")],
                         [[t, 2 + 3*t, 2 + 6*max(0, t - 2)] for t in range(5)])

    def test_row_codes_agree_across_both_languages_and_representations(self):
        for table, prose, en, br in (
            ("stage-data", "stage-cards", "Plant code", "Código da planta"),
            ("signal-map", "signal-sketch", "Route code", "Código do caminho"),
            ("tone-data", "tone-cards", "Profile code", "Código do perfil"),
        ):
            row = self.records["learning-object:" + table]
            partner = self.records["learning-object:" + prose]
            rep = row["representation"]
            self.assertEqual(rep["columns"][0], {"en": en, "pt-BR": br})
            codes = [cells[0] for cells in rep["rows"]]
            self.assertEqual(len(codes), len(set(codes)))
            for code in codes:
                self.assertRegex(code, r"^[1-9][0-9]{2}$")
                self.assertFalse(any(code in cells[1:] for cells in rep["rows"]))
            for locale in LANGUAGES:
                caption = rep["caption"][locale]
                self.assertEqual(re.findall(r"\b[0-9]{3}\b", caption), codes)
                # Exercise the independent text version, including its answer.
                for level in [row["levels"][1], *partner["levels"]]:
                    text = " ".join(run for run in level["body"][locale] if isinstance(run, str))
                    self.assertTrue(set(codes) <= set(re.findall(r"\b[0-9]+\b", text)), (table, locale))
                if table == "signal-map":
                    parts = ("soundboard", "magnetic pickup") if locale == "en" else ("tampo", "captador magnético")
                    self.assertRegex(caption, rf"201 .*{parts[0]}.*202 .*{parts[1]}")
                    answer = row["levels"][1]["body"][locale][0]
                    self.assertIn("code 5" if locale == "en" else "código 5", answer)
                elif table == "stage-data":
                    example = self.records["question:more-mass"]["levels"][1]["body"][locale][0]
                    self.assertRegex(example, r"101 .*48 mg.*102.*36 mg")

    def test_integrated_language_checks_distinguish_complete_fields_from_review(self):
        inclusion = catalog_checks(self.catalog)
        authoring = native.report(self.catalog)
        self.assertFalse(inclusion["catalogReadyForRenderedChecks"])
        self.assertEqual(inclusion["rightsPending"], ["original"])
        self.assertTrue(authoring["fieldsComplete"])
        self.assertFalse(authoring["nativeReviewsComplete"])
        self.assertFalse(any(r["languageReview"] or r["subjectReview"] or r["stale"] for r in authoring["items"]))
        owners = {"catalog", *self.records}
        for lang in LANGUAGES:
            edition = inclusion["languages"][lang]
            self.assertCountEqual(edition["needsLanguageReview"], owners)
            for issue in ("missing", "unavailable", "vocabularyFallback", "checkEmbeddedText", "lessonsWithTextGaps"):
                self.assertEqual(edition[issue], [], (lang, issue))
            self.assertEqual(authoring["totals"][lang], {"unreviewed": len(owners)})

    def test_reinstating_shared_letters_flags_all_seven_cells_in_both_languages(self):
        copy = deepcopy(self.catalog)
        targets = {"learning-object:" + suffix for suffix in ("stage-data", "signal-map", "tone-data")}
        cells, paths = [], defaultdict(list)
        for index, record in enumerate(copy["records"]):
            key = record["id"]
            if key not in targets:
                continue
            for i, row in enumerate(record["representation"]["rows"]):
                row[0] = "ABC"[i]
                cells.append([key, f"rows/{i}/0", None, "unlocalized"])
                paths[key].append(f"/records/{index}/representation/rows/{i}/0")
        self.assertEqual(len(cells), 7)
        inclusion = catalog_checks(copy)
        authoring = native.report(copy)
        self.assertFalse(authoring["fieldsComplete"])
        for lang in LANGUAGES:
            self.assertCountEqual(inclusion["languages"][lang]["checkEmbeddedText"], cells)
            found = {r["target"]: [s.split(" ")[0] for s in r["missing"]]
                     for r in authoring["items"] if r["locale"] == lang and r["status"] == "missing"}
            self.assertEqual(found, paths)

    def test_shared_words_and_units_still_block_both_language_checks(self):
        copy = deepcopy(self.catalog)
        target = "learning-object:stage-data"
        row = next(r for r in copy["records"] if r["id"] == target)
        row["representation"]["rows"][0][:2] = ["Plant", "48 mg"]
        inclusion = catalog_checks(copy)
        authoring = native.report(copy)
        self.assertFalse(authoring["fieldsComplete"])
        for lang in LANGUAGES:
            self.assertCountEqual(inclusion["languages"][lang]["checkEmbeddedText"],
                                  [[target, f"rows/0/{j}", None, "unlocalized"] for j in (0, 1)])
            affected = [r for r in authoring["items"] if r["locale"] == lang and r["status"] == "missing"]
            self.assertEqual([r["target"] for r in affected], [target])
            self.assertCountEqual([path.split(" ")[0].split("/rows/")[1] for path in affected[0]["missing"]],
                                  ["0/0", "0/1"])

    def test_signal_review_tier_follows_the_claim_and_translations(self):
        claim = "claim:magnetic-conversion"
        affected = {claim} | {k for k in self.learning if claim in self.records[k]["claims"]}
        for key in affected:
            self.assertEqual(self.records[key]["editorial"]["risk"], "safety")
        for translation in self.catalog["translations"]:
            if translation["target"] in affected:
                self.assertEqual(translation["editorial"]["risk"], "safety")

    def test_every_route_has_an_edition_record_and_draft_holds(self):
        entries = list(edition_rows(self.catalog))
        self.assertEqual(edition_summary(entries), {
            "editionRows": 514, "depthRows": 348, "missing": 0, "stale": 0,
            "rightsGap": 514, "unknownRights": 0, "needsReview": 514,
        })
        by_language = {locale: {e["target"] for e in entries if e["locale"] == locale} for locale in LANGUAGES}
        self.assertEqual(by_language["en"], by_language["pt-BR"])
        self.assertEqual(len(by_language["en"]), 257)
        for project in (self.records[k] for k in self.learning if k.startswith("project:")):
            self.assertEqual(len(project["hints"]), 3)

    def test_independent_edition_defects_remain_visible(self):
        key = "learning-object:flight-data"
        target = key + "/feedback"

        def damaged(edit):
            copy = deepcopy(self.catalog)
            owner = next(row for row in copy["records"] if row["id"] == key)
            edit(owner)
            return next(e for e in edition_rows(copy)
                        if (e["target"], e["locale"]) == (target, "pt-BR"))

        missing = damaged(lambda row: row["levels"][1]["body"].pop("pt-BR"))
        self.assertEqual(missing["missing"], ["level/body"])
        caption = damaged(lambda row: row["representation"]["caption"].pop("pt-BR"))
        self.assertEqual(caption["missing"], ["caption"])

        def advance_source(row):
            row["levels"][1]["body"]["en"][0] += " Compare the camera positions as well."
            row["editorial"]["revision"] += 1

        self.assertTrue(damaged(advance_source)["stale"])
        # No approvals or grants exist. The original remains intact in preview.
        self.assertTrue(damaged(lambda row: row["editorial"].pop("rights"))["unknownRights"])
        self.assertTrue(damaged(lambda row: None)["needsReview"])
        self.assertEqual(self.reader.read(target, "pt-BR")["levels"][0]["lang"], "pt-BR")
        self.assertFalse(self.reader.read(target, "pt-BR")["levels"][0]["fallback"])

    def test_ideal_string_reference_and_reset(self):
        question = self.records["question:higher-note"]
        self.assertIn("claim:tuning", question["claims"])
        self.assertTrue(any(link["type"] == "evidence" and link["from"] == "claim:tuning"
                            and link["to"] == "source:strings" for link in self.links))
        speed = 100  # m/s with the workshop's 40 N and 4 g/m
        self.assertEqual(speed ** 2, 40 / Fraction(4, 1000))
        cases = [Fraction(1, 2), Fraction(1, 4), 1, Fraction(1, 2)]  # m, limits and reset
        periods = [Fraction(2 * length, speed) for length in cases]
        self.assertEqual([t * 1000 for t in periods], [10, 5, 20, 10])
        self.assertEqual([1 / t for t in periods], [100, 200, 50, 100])
        for locale in LANGUAGES:
            def quantities(level):
                runs = self.reader.read("question:higher-note/" + level, locale)["levels"][0]["body"]
                words = "".join(r for r in runs if isinstance(r, str))
                return re.findall(r"[0-9]+(?:[.,][0-9]+)? (?:m/s|g/m|ms|Hz|N|m)\b", words)

            start, half = ("0,5 m", "0,25 m") if locale == "pt-BR" else ("0.5 m", "0.25 m")
            self.assertEqual(quantities("change"), [start, "40 N", "4 g/m", "100 m/s", half, "1 m", start])
            self.assertEqual(quantities("check"), [
                start, "1 m", "100 m/s", "10 ms", "100 Hz",
                half, "5 ms", "200 Hz", "1 m", "20 ms", "50 Hz", start, "100 Hz",
            ])
            self.assertEqual(quantities("deeper"), [start, "200 Hz", half, "200 Hz"])

    def test_proposal_is_separate_draft_evidence_only(self):
        baseline = inventory.load()
        snapshot = deepcopy(baseline)
        proposed = propose(baseline, self.catalog)
        self.assertEqual(baseline, snapshot)

        def cells(plan):
            return {(e["cluster"], e["depth"], e["locale"], e["representation"], e["target"])
                    for e in plan["evidence"]}

        self.assertLess(cells(baseline), cells(proposed))
        result = inventory.report(proposed, self.catalog)
        self.assertEqual(result["totals"]["draft"], 58)
        by_locale = {locale: {(c, d, r) for c, d, lang, r, _ in cells(proposed) if lang == locale}
                     for locale in LANGUAGES}
        self.assertEqual(by_locale["en"], by_locale["pt-BR"])
        self.assertEqual(result["totals"]["reviewed"], 0)
        self.assertEqual(result["totals"]["published"], 0)
        for group in result["clusters"]:
            for slot in group["slots"]:
                if "target" in slot:
                    self.assertIn(slot["representation"], ("text", "table", "project"))
                    self.assertFalse(slot["rightsCleared"] or slot["reviewsComplete"])
        with self.assertRaises(ValueError):
            propose(proposed, self.catalog)
