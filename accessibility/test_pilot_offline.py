"""Regression checks for temporary draft pairing. No real file-policy probes."""

from contextlib import closing
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
from zipfile import ZipFile

from playwright.sync_api import Error, sync_playwright

from accessibility.browser import launch
from accessibility.check_pilot_offline import complete, interactive, probe_file
from accessibility.fixtures import cli
from knowledge.formats import Invalid, decode, encode
from offline.pilot import TERM, TEXT, check_draft, check_media, fingerprint, prepare, reopen
from reader import workshop


class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.directory, cls.report = prepare(cls.root)
        cls.files = reopen(cls.directory, cls.report)
        cls.catalog = decode(cls.files["text/catalog.json"])

    def test_only_explicit_preview_and_reproducible_metadata(self):
        command = "accessibility.check_pilot_offline"
        denied = cli(command, success=False)
        self.assertEqual(denied.returncode, 2)
        self.assertIn(b"--preview", denied.stderr)
        self.assertFalse(denied.stdout)
        manifest = cli(command, "--preview", "--manifest-only").stdout
        self.assertEqual(manifest, encode({"manifest": self.report}, pretty=True))
        self.assertNotIn(str(self.root).encode(), manifest)
        self.assertEqual(decode(manifest)["manifest"]["catalog"]["sha256"], workshop.PILOT_SHA256)
        self.assertEqual(self.report["workshop"]["sourceSha256"], workshop.PAIR)
        self.assertEqual(set(self.report["sources"]), set(workshop.STORY))
        for lesson in self.report["sources"].values():
            self.assertEqual(lesson["revision"], lesson["translation"]["sourceRevision"])
        self.assertIn(TERM, self.report["returnAddresses"])
        self.assertEqual(len(self.report["returnAddresses"]), 13)

    def test_move_preserves_verified_text_and_confines_links_to_staging(self):
        self.assertFalse((self.root / "staging").exists())
        self.assertFalse(self.report["distributionAuthorized"])
        self.assertFalse(self.report["workshop"]["archived"])
        self.assertEqual(self.report["guestBuild"], "refused")
        self.assertEqual(self.report["normalOfflineBuild"], "refused")
        with ZipFile(self.root / "reading.zip") as archive:
            self.assertCountEqual(archive.namelist(), TEXT)
            for name in TEXT:
                data = archive.read(name)
                self.assertEqual((self.root / "restored" / name).read_bytes(), data)
                self.assertNotIn(b'data-asset=', data)
                self.assertNotIn(b'class="string-link"', data)
                staged = self.files["text/" + name]
                if name in {"index.html", "catalog-pt-BR.html"}:
                    self.assertEqual(staged.count(b'class="string-link"'), 13)
                else:
                    self.assertEqual(staged, data)
        for name in ("index.html", "text/string-en.html", "text/string-pt-BR.html"):
            self.assertEqual(self.files[name], (self.root / "paired" / name).read_bytes())

    def test_reject_changes_to_catalog_rights_and_paired_assets(self):
        for key in ("sourceRevision", "rights"):
            draft = deepcopy(self.catalog)
            if key == "sourceRevision":
                draft["translations"][0][key] += 1
            else:
                next(r for r in draft[key] if r["use"] == "reference")["license"] = "pending"
            with self.assertRaises(Invalid):
                check_draft(draft)
        original = self.files["text/string-pt-BR.html"].decode()
        for before, after in (
            ('data-origin="original"', 'data-origin="unknown"'),
            ('data-rights="pending"', 'data-rights="citation-only"'),
            ('data-revision="1"', 'data-revision="2"'),
            ('data-asset="string-chapters"', 'data-asset="missing"'),
            ("</style>", '.more{background:url("extra.svg")}</style>'),
            ("</body>", '<img src="https://example.invalid/image"></body>'),
        ):
            with self.subTest(change=before):
                self.assertIn(before, original)
                with self.assertRaises(Invalid):
                    check_media(original.replace(before, after, 1))

    def test_reopen_refuses_extra_missing_changed_or_linked_files(self):
        manifest = {"files": {"index.html": fingerprint(b"expected")}}
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            entry = root / "index.html"
            with self.assertRaises(Invalid):
                reopen(root, manifest)
            entry.write_bytes(b"altered")
            with self.assertRaises(Invalid):
                reopen(root, manifest)
            entry.write_bytes(b"expected")
            (root / "extra").write_bytes(b"extra")
            with self.assertRaises(Invalid):
                reopen(root, manifest)
            entry.unlink()
            entry.symlink_to(self.directory / "index.html")
            with self.assertRaisesRegex(Invalid, "links cannot"):
                reopen(root, manifest)

    def test_cold_guest_trial_with_storage_refused(self):
        with sync_playwright() as pw, closing(launch(pw)) as browser:
            result = interactive(browser, self.files, "pt-BR", cold=True)
        self.assertEqual(result["status"], "opened")
        self.assertEqual(result["resultHz"], [100, 50, 100, 50])
        self.assertFalse(result["reportedOnlineBefore"])
        self.assertFalse(result["reportedOnlineAfter"])
        self.assertEqual(result["responses"], 1)
        self.assertEqual(result["storageAttempts"], 0)

    def test_file_policy_is_distinct_and_loaded_success_cannot_mask_cold_failure(self):
        browser = Mock()
        page = browser.new_context.return_value.new_page.return_value
        page.goto.side_effect = Error("Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR")
        direct = probe_file(browser, self.directory)
        page.goto.assert_called_once_with((self.directory / "index.html").as_uri() + "?lang=pt-BR#" + TERM)
        self.assertEqual(direct["status"], "blocked-by-policy")
        success = {"status": "opened"}
        result = {"cold": [success], "afterLoad": [success], "freshContext": success,
                  "directFile": direct, "text": {"linkedOfflineReturn": True}}
        self.assertTrue(complete(result, probe=False))
        self.assertFalse(complete(result, probe=True))
        result["cold"] = [{"status": "failed-before-response"}]
        self.assertFalse(complete(result, probe=False))
        page.goto.side_effect = Error("Page.goto: net::ERR_FILE_NOT_FOUND")
        with self.assertRaises(Error):
            probe_file(browser, self.directory)
