"""Exercise the local inspector, including its separation from catalog publication."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from authoring.common import Refusal, private_path, read_json, write_new
from authoring.culture.inspection import HERE, LOCALES, prepare
from knowledge import bundle
from knowledge.formats import ROOT, Invalid
from knowledge.reader import Reader
from offline.package import build as offline_build


class Inspection(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read_json(HERE / "slate.json")
        cls.notes = read_json(HERE / "notes.json")
        cls.pilot = bundle.load(ROOT / "content" / "pilot")

    def test_projection_and_exhibit_metadata(self):
        view = prepare(self.plan, self.notes, self.pilot)
        self.assertEqual(len(view["works"]), 5)
        self.assertEqual(view.keys(), {"observed", "works"})
        hooks, anchors = set(), 0
        for row in view["works"]:
            self.assertEqual(row["edition"]["id"], row["note"]["edition"])
            hook = row["note"]["exhibit"]
            self.assertEqual(hook.keys(), {"id", *LOCALES})
            self.assertTrue(hook["en"] and hook["pt-BR"])
            self.assertNotIn(hook["id"], hooks)
            hooks.add(hook["id"])
            for field in ("issueBR", "locatorBR", "limitsBR"):
                self.assertTrue(row["note"][field].strip())
            for lang in LOCALES:
                terms = [run["term"] for run in row["topics"][lang]["text"] if isinstance(run, dict)]
                self.assertEqual(len(terms), int(row["connection"]["target"].count("/") == 2))
                anchors += len(terms)
        self.assertEqual(anchors, 6)
        with self.assertRaises(Invalid):
            Reader(view)
        with self.assertRaises(Invalid):
            bundle.export(view)
        with self.assertRaises(Invalid):
            offline_build(view, preview=True)

    def test_changed_snapshot_or_gate_refused(self):
        for path, value in (
            ((0, "items", 0, "edition", "url"), "https://example.org/changed"),
            ((0, "files"), ["asset"]), ((0, "distribution"), "published"),
            ((0, "territories", "US"), "approved"), ((0, "reviewer"), "unverified"),
            ((1, "works", "work:hokusai-kanagawa", "issueBR"), ""),
            ((1, "works", "work:beethoven-op10-3", "exhibit", "url"), "https://example.org"),
            ((2, "mode"), "published"),
        ):
            with self.subTest(path=path), self.assertRaises(Refusal):
                data = [deepcopy(self.plan), deepcopy(self.notes), self.pilot.copy()]
                target = data
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                prepare(*data)

    def test_private_destination_only(self):
        with self.assertRaises(Refusal):
            private_path(HERE / "private.html")
        with TemporaryDirectory() as tmp:
            destination = Path(tmp) / "private.html"
            write_new(destination, b"private")
            self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                write_new(destination, b"second")
            self.assertEqual(destination.read_bytes(), b"private")
