"""Read-only checks of v1 references, hypothetical links and the fictional chart."""

from copy import deepcopy
from unittest import TestCase

from authoring import editing, library, native
from authoring.common import Refusal
from knowledge import bundle
from knowledge.catalog import validate
from knowledge.formats import Invalid
from knowledge.reader import Reader

from reconcile import (
    LANGS, LANE, PILOT, attach_headline_claims, check_table, index, mapping, proposed_plan, trial,
)


def references(catalog):
    """Exercise the authoring library in memory with no media or permission grants."""
    rights = {row["id"]: row for row in catalog["rights"]}
    for source in catalog["records"]:
        if "url" not in source:
            continue
        row = rights[source["locatorRights"]]
        url, day = source["url"], source["checked"]
        # These three works identify specific CC terms. All other possible
        # reuse stays unresolved, even where a general site policy exists.
        license_id = {"pcs-cite-tone": "CC-BY-NC-SA-4.0",
                      "pcs-cite-memory": "CC-BY-NC-SA-4.0",
                      "pcs-cite-narrator": "CC-BY-NC-ND-4.0"}.get(row["id"], "unknown")
        use = {"license": license_id, "evidence": url, "checked": day,
               "locator": row["basis"], "exceptions": "Citation only. No assets or reuse clearance."}
        if license_id != "unknown":
            use["terms"] = row["terms"]
        # The Vatican source is a Portuguese edition, not a Brazilian lesson.
        lang = "pt" if source["id"] == "source:pcs-council" else source["sourceLocale"]
        kind = {"pcs-cite-budget": "book", "pcs-cite-tone": "chapter",
                "pcs-cite-memory": "chapter", "pcs-cite-narrator": "chapter"}.get(row["id"], "page")
        yield {
            "source": source["id"], "revision": source["editorial"]["revision"], "use": "link-only",
            "resource": {
                "title": source["label"][source["sourceLocale"]], "locale": lang,
                "edition": row["credit"] + " Checked " + day, "kind": kind,
                "identifier": url, "url": url, "publisher": source["publisher"], "credit": row["credit"],
                "metadata": {"source": url, "license": "citation-only", "evidence": url}, "rights": use,
            },
        }


class Connections(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.local = bundle.load(LANE)
        cls.pilot = bundle.load(PILOT)
        cls.spec = mapping()
        cls.combined = trial(cls.local, cls.pilot, cls.spec)
        cls.reader = Reader(cls.combined, preview=True)

    def test_citations_link_only_and_bound_to_the_correct_source(self):
        entries = list(references(self.local))
        self.assertEqual(len(entries), 24)
        self.assertEqual(library.check_bindings(self.local, entries, "2026-12-28"), [])
        self.assertTrue(all(r["use"] == "link-only" and "asset" not in r for r in entries))
        entries[0]["resource"]["url"] = entries[1]["resource"]["url"]
        with self.assertRaises(Refusal):
            library.check_bindings(self.local, entries, "2026-12-28")

    def test_namespace_disjoint_from_both_existing_inputs(self):
        def names(data):
            return ({r["id"] for r in data["records"]} |
                    {a for r in data["records"] for a in r.get("aliases", [])} |
                    {r["id"] for r in data["rights"]})

        new = names(self.local)
        self.assertTrue(all(value.split(":")[-1].startswith("pcs-") for value in new))
        for other in (bundle.load(), self.pilot):
            self.assertFalse(new & names(other))
        self.assertEqual(len(index(self.combined)), len(index(self.pilot)) + len(index(self.local)))
        self.assertFalse({r["url"] for r in self.local["records"] if "url" in r} &
                         {r["url"] for r in self.pilot["records"] if "url" in r})

    def test_proposals_are_separate_and_bidirectional_after_trial(self):
        self.assertEqual(self.local, bundle.load(LANE))
        self.assertEqual(self.pilot, bundle.load(PILOT))
        self.assertEqual(self.combined["mode"], "draft")
        self.assertTrue(native.report(self.combined)["fieldsComplete"])
        self.assertFalse(native.report(self.combined)["nativeReviewsComplete"])
        with self.assertRaises(Invalid):
            Reader(self.combined)
        for bridge in self.spec["pilotLinks"]:
            edge = bridge["edge"]
            self.assertNotIn(edge, self.local["links"])
            for lang in LANGS:
                for side, other in [("from", "to"), ("to", "from")]:
                    target = bridge[side + "Passage"]
                    info = self.reader.neighborhood(target, lang, limit=len(self.combined["links"]))
                    self.assertEqual(info["target"], target)
                    found = [i for i in info["items"] if i["record"]["id"] == edge[other]]
                    self.assertEqual(len(found), 1)
                    self.assertEqual(found[0]["direction"], "symmetric")
                    self.assertEqual(found[0]["link"]["why"]["text"], edge["why"][lang])

    def test_plant_headline_reuses_pilot_data_and_its_claim_trail(self):
        local, combined = index(self.local), index(self.combined)
        use = self.spec["claimUse"]
        self.assertEqual(use["via"], "learning-object:stage-data")
        self.assertEqual(combined[use["via"]], index(self.pilot)[use["via"]])
        self.assertNotIn(use["via"], local)
        self.assertEqual(local[use["record"]]["representation"], {"kind": "text"})
        self.assertEqual(set(use["claims"]), {"claim:mass-and-stage", "claim:dry-mass", "claim:event-window"})
        for claim in use["claims"]:
            self.assertIn(claim, combined[use["record"]]["claims"])
            self.assertNotIn(claim, local)
            self.assertTrue(any(link["type"] == "evidence" and link["from"] == claim
                                and link["stance"] == "supports" for link in self.pilot["links"]))
        results = [check_table(self.combined, lang) for lang in LANGS]
        self.assertEqual(results[0], results[1])
        for lang in LANGS:
            page = self.reader.read(use["record"], lang)
            text = " ".join(s for l in page["levels"] for s in l["body"] if isinstance(s, str))
            self.assertIn(combined[use["via"]]["label"][lang], text)
            # The lesson describes the conclusion, not a second copy of the rows.
            for code in results[0].values():
                self.assertNotIn(str(code), text)
            self.assertIn("first true leaf" if lang == "en" else "primeira folha verdadeira", text)
            self.assertIn("stays visible" if lang == "en" else "continue visível", text)
            self.assertIn("same hour" if lang == "en" else "mesmo horário", text)
            self.assertIn("same viewpoint" if lang == "en" else "mesmo ângulo", text)
            self.assertIn("day 9" if lang == "en" else "dia 9", text)
            self.assertIn("lighter" if lang == "en" else "mais leve", text)
        changed = deepcopy(self.combined)
        first, second = index(changed)[use["via"]]["representation"]["rows"]
        first[1], second[1] = second[1], first[1]
        with self.assertRaisesRegex(Invalid, "leaf windows"):
            check_table(changed, "en")
        changed = deepcopy(self.combined)
        columns = index(changed)[use["via"]]["representation"]["columns"]
        columns[1]["pt-BR"] = "Massa fresca no dia 9 (mg)"
        with self.assertRaisesRegex(Invalid, "column"):
            check_table(changed, "pt-BR")

    def test_headline_changes_only_claims_and_the_two_draft_revisions(self):
        use = self.spec["claimUse"]
        key = use["record"]
        before, after = editing.owners(self.local), editing.owners(self.combined)
        original, edition = deepcopy(before[key]), deepcopy(before[key + "@en"])
        self.assertEqual((original["sourceLocale"], edition["method"]), ("pt-BR", "machine"))
        original["claims"].extend(use["claims"])
        original["editorial"]["revision"] += 1
        edition["sourceRevision"] = original["editorial"]["revision"]
        edition["editorial"]["revision"] += 1
        self.assertEqual(after[key], original)
        self.assertEqual(after[key + "@en"], edition)
        self.assertEqual(self.combined["rights"], self.local["rights"] + self.pilot["rights"])
        self.assertFalse(any(t["stale"] for t in editing.translation_queue(self.combined)))
        for lang in LANGS:
            page = self.reader.read(key + "/check", lang)
            self.assertEqual(page["levels"][0]["lang"], lang)
            self.assertFalse(page["levels"][0]["fallback"])
            self.assertEqual(page["details"]["claims"], original["claims"])

    def test_headline_rejects_stale_versions_missing_claims_and_reapplication(self):
        for field in ("revision", "translationRevision"):
            bad = mapping()
            bad["claimUse"][field] -= 1
            with self.assertRaisesRegex(Invalid, "headline and translation revisions"):
                trial(self.local, self.pilot, bad)
        stale = deepcopy(self.local)
        editing.owners(stale)["learning-object:pcs-headline@en"]["sourceRevision"] += 1
        with self.assertRaisesRegex(Invalid, "stale translation"):
            trial(stale, self.pilot, self.spec)
        other = deepcopy(self.local)
        editing.owners(other)["learning-object:pcs-headline@en"]["method"] = "unknown"
        with self.assertRaisesRegex(Invalid, "translation provenance"):
            trial(other, self.pilot, self.spec)
        bad = mapping()
        bad["claimUse"]["claims"].pop()
        with self.assertRaisesRegex(Invalid, "three pilot claims"):
            trial(self.local, self.pilot, bad)
        with self.assertRaisesRegex(Invalid, "three pilot claims"):
            attach_headline_claims(deepcopy(self.combined), self.spec)

    def test_stale_missing_or_premature_links_are_refused(self):
        bad = mapping()
        bad["pilotLinks"][0]["pilotRevision"] += 1
        with self.assertRaisesRegex(Invalid, "revision"):
            trial(self.local, self.pilot, bad)
        bad = mapping()
        bad["pilotLinks"][0]["toPassage"] = "learning-object:stage-data/missing"
        with self.assertRaisesRegex(Invalid, "passage"):
            trial(self.local, self.pilot, bad)
        bad = mapping()
        bad["deferred"][0]["to"] = "concept:pcs-unassigned"
        with self.assertRaisesRegex(Invalid, "unassigned"):
            proposed_plan(self.local, bad)
        isolated = deepcopy(self.local)
        isolated["links"].append(self.spec["pilotLinks"][0]["edge"])
        with self.assertRaises(Invalid):
            validate(isolated)
