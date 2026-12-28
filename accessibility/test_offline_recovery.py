"""Only local drafts, generated copies and fictitious backups enter these tests."""

from contextlib import closing
from errno import ENOSPC
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

from accessibility.browser import launch
from accessibility.check_offline_recovery import QUESTION, SUFFIX, rehearse
from accessibility.fixtures import cli
from knowledge import bundle, learner
from knowledge.formats import Invalid, decode, encode
from offline.package import build
from offline.pilot import TERM, TEXT, fingerprint


class PilotRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        with sync_playwright() as pw, closing(launch(pw)) as browser:
            cls.report = rehearse(cls.root, browser)
        cls.archive = cls.root / "Cópia local" / "nova edição.zip"

    def test_two_distinct_verified_revisions_remain_side_by_side(self):
        before, after = self.report["current"], self.report["syntheticUpdate"]
        self.assertEqual((before["revision"], after["revision"]), (5, 6))
        self.assertFalse(self.report["distributionAuthorized"])
        self.assertEqual(self.report["stableAddresses"], 620)
        self.assertEqual(after["fields"], {"en": 1001, "pt-BR": 1001})
        self.assertTrue(self.report["download"]["offlineAtSave"])
        self.assertEqual(after["archive"], fingerprint(self.archive.read_bytes()))
        with ZipFile(self.archive) as new, ZipFile(self.root / "original.zip") as old:
            self.assertEqual(new.namelist(), sorted(TEXT))
            self.assertEqual(sum(item.file_size for item in new.infolist()), after["unpackedBytes"])
            for name in TEXT:
                for folder in ("current", "prior backup"):
                    self.assertEqual((self.root / folder / name).read_bytes(), old.read(name))
                self.assertEqual((self.archive.parent / "edição revisada" / name).read_bytes(), new.read(name))
            prior = decode(old.read("catalog.json"))
            revised = decode(new.read("catalog.json"))
            self.assertEqual(revised["rights"], prior["rights"])
            row = next(r for r in revised["records"] if r["id"] == QUESTION)
            self.assertEqual(row["editorial"]["revision"], 3)
            for lang, page in (("en", "index.html"), ("pt-BR", "catalog-pt-BR.html")):
                self.assertIn(SUFFIX[lang].encode(), new.read(page))
                self.assertNotIn(SUFFIX[lang].encode(), old.read(page))
                self.assertIn(f'id="{TERM}"'.encode(), new.read(page))

    def test_owner_exports_are_independent_of_the_archive_and_report(self):
        private = self.root / "private"
        snapshot = (private / "records.learner.json").read_bytes()
        state = learner.restore(snapshot)
        self.assertEqual(learner.resume(state), TERM)
        self.assertEqual(state["bookmarks"], [TERM])
        self.assertFalse(state["demonstrations"])
        self.assertFalse(learner.empty()["recordHistory"])
        report = encode(self.report)
        self.assertNotIn(str(self.root).encode(), report)
        with ZipFile(self.archive) as archive:
            content = b"".join(archive.read(name) for name in archive.namelist())
            for data in (snapshot, (private / "notebook.md").read_bytes()):
                self.assertNotIn(data, content)
                self.assertNotIn(data, report)
                self.assertNotIn(fingerprint(data)["sha256"].encode(), report)
            for marker in (b"open-knowledge.learner/1", b"2000-01-02T03:04:05Z", b"data-asset="):
                self.assertNotIn(marker, content)
                self.assertNotIn(marker, report)


class CopyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edition = build(bundle.load(), preview=True)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.archive = self.root / "prior.zip"
        self.prior = self.root / "prior"
        self.edition.save(self.archive)
        self.edition.restore(self.archive, self.prior)

    def test_interrupted_write_does_not_overwrite_an_edition_or_notes(self):
        notes = self.prior / "notes.md"
        notes.write_bytes(b"Fictional test note")
        staged = self.root / "partial"
        real_open = Path.open

        def limited_space(path, mode="r", *args, **kwargs):
            if path == staged / "catalog.json" and mode == "xb":
                raise OSError(ENOSPC, "simulated full disk")
            return real_open(path, mode, *args, **kwargs)

        with patch.object(Path, "open", limited_space), self.assertRaises(OSError) as error:
            self.edition.restore(self.archive, staged)
        self.assertEqual(error.exception.errno, ENOSPC)
        self.assertTrue(any(staged.iterdir()))
        with self.assertRaisesRegex(Invalid, "incomplete edition"):
            self.edition.verify_copy(staged)
        for path in (staged, self.prior):
            with self.assertRaises(FileExistsError):
                self.edition.restore(self.archive, path)
        self.edition.restore(self.archive, self.root / "fresh")
        self.edition.verify_copy(self.root / "fresh")
        self.edition.verify_copy(self.prior)
        self.assertEqual(notes.read_bytes(), b"Fictional test note")

    def test_normal_cli_recovery_after_incomplete_copy_and_mixed_revisions(self):
        update = self.root / "updated.zip"
        source = bundle.EXAMPLE / "bilingual"
        args = ("--catalog", source, "--previous", self.prior / "catalog.json", "--preview")
        cli("offline", "pack", update, *args)
        moved = update.rename(self.root / "edição local.zip")
        cli("offline", "verify", moved, *args)
        directory = self.root / "updated"
        cli("offline", "restore", moved, directory, *args)
        cli("offline", "verify-copy", directory, *args)
        page = directory / "index.html"
        page.rename(self.root / "saved.html")
        missing = cli("offline", "verify-copy", directory, *args, success=False)
        self.assertIn(b"Restore to a new directory", missing.stderr)
        self.assertFalse(page.exists())
        page.write_bytes((self.prior / "index.html").read_bytes())
        stale = cli("offline", "verify-copy", directory, *args, success=False)
        self.assertIn(b"edition differs", stale.stderr)
        self.assertEqual(page.read_bytes(), (self.prior / "index.html").read_bytes())
        recovered = self.root / "recovered"
        cli("offline", "restore", moved, recovered, *args)
        cli("offline", "verify-copy", recovered, *args)
        self.edition.verify_copy(self.prior)

    def test_explicit_preview_required_even_for_verification(self):
        for source in (bundle.EXAMPLE, bundle.EXAMPLE / "bilingual"):
            result = cli("offline", "verify-copy", self.prior, "--catalog", source, success=False)
            self.assertIn(b"unpublished", result.stderr)
            self.assertFalse(result.stdout)
        result = cli("accessibility.check_offline_recovery", success=False)
        self.assertIn(b"--preview", result.stderr)
        self.assertFalse(result.stdout)
