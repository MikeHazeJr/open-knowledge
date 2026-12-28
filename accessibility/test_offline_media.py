"""Local diagnostics for the combined fixture. These cases never issue approvals."""

from contextlib import closing
from copy import deepcopy
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
from zipfile import ZipFile

from playwright.sync_api import Error, expect, sync_playwright

from accessibility.browser import LocalFiles, launch
from accessibility.check_activity import TABLE, TERM
from accessibility.check_offline_media import check_atlas, findings, probe_files
from accessibility.fixtures import cli
from knowledge import bundle
from knowledge.formats import Invalid, decode
from locales import LAUNCH
from offline.inspection import VISUALS, check_draft, check_visuals, inspect_workshop, restore_draft
from reader.tests.measure import local_copy


class OfflineMediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.catalog, cls.archive = restore_draft(cls.root)
        cls.workshop = cls.root / "workshop"
        cls.manifest = inspect_workshop(cls.workshop, cls.catalog)

    def test_inspection_is_explicit_and_keeps_pending_media_out_of_the_zip(self):
        command = cli("accessibility.check_offline_media", success=False)
        self.assertEqual(command.returncode, 2)
        self.assertIn(b"--preview", command.stderr)
        self.assertFalse(command.stdout)
        self.assertEqual(self.archive["guestBuild"], "refused")
        self.assertFalse((self.root / "guest").exists())
        self.assertEqual(self.archive["rebuild"], "identical")
        self.assertEqual(self.archive["rights"], {"original": "pending", "citation": "citation-only"})
        with ZipFile(self.root / "reading.zip") as archive:
            self.assertEqual(sorted(archive.namelist()), self.archive["files"])
            self.assertEqual(len(archive.namelist()), 12)
            self.assertEqual(archive.read("catalog.json"), bundle.export(self.catalog))
            for name in archive.namelist():
                self.assertNotIn(b"data-asset=", archive.read(name))
        for lang in LAUNCH:
            self.assertEqual(self.manifest[lang]["instances"], VISUALS)

    def test_reassess_a_changed_asset_dependency_or_rights_decision(self):
        html = (self.workshop / "index.html").read_text(encoding="utf-8")
        for old, new in (
            ('data-origin="original"', 'data-origin="unknown"'),
            ('data-rights="pending"', 'data-rights="citation-only"'),
            ('data-revision="1"', 'data-revision="2"'),
            ('data-asset="string-modes"', 'data-asset="other"'),
            ("</body>", '<img src="https://example.invalid/image"></body>'),
            ("</style>", '.extra{background:url("other.svg")}</style>'),
        ):
            with self.subTest(change=old):
                self.assertIn(old, html)
                with self.assertRaises(Invalid):
                    check_visuals(html.replace(old, new, 1))
        for kind in ("mode", "state", "reference"):
            sample = deepcopy(self.catalog)
            if kind == "mode":
                sample["mode"] = "example"
            elif kind == "state":
                sample["translations"][0]["editorial"]["state"] = "withdrawn"
            else:
                next(r for r in sample["records"] if "url" in r)["locatorRights"] = "original"
            with self.assertRaises(Invalid):
                check_draft(sample)

    def test_browser_policy_has_bilingual_recovery_but_other_file_errors_fail(self):
        browser = Mock()
        page = browser.new_context.return_value.new_page.return_value
        page.goto.side_effect = Error("Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR")
        report = probe_files(browser, self.root / "restored")
        self.assertEqual(report["status"], "blocked-by-policy")
        self.assertEqual(set(report["recovery"]), set(LAUNCH))
        for lang, note in report["recovery"].items():
            command = note["command"].split()
            self.assertEqual(command[:2], ["python3", "-m"])
            reading = decode(cli(*command[2:]).stdout)
            self.assertEqual((reading["target"], reading["mode"]), (TERM, "draft"))
            self.assertEqual((reading["levels"][0]["lang"], reading["levels"][0]["fallback"]), (lang, False))
        page.goto.assert_called_once()
        browser.new_context.return_value.close.assert_called_once()
        page.goto.side_effect = Error("Page.goto: net::ERR_FILE_NOT_FOUND")
        with self.assertRaises(Error):
            probe_files(browser, self.root / "restored")

    def test_offline_blocks_reachable_loopback_and_confirms_each_document(self):
        files = {"index.html": b"""<title>Fixture</title><script>
          addEventListener('offline', event => {
            if (event.isTrusted) document.title = 'Offline'
          })
        </script>"""}
        payload = gzip.compress(b"<title>Loopback</title>", mtime=0)
        with sync_playwright() as pw, closing(launch(pw)) as browser, local_copy(payload) as (url, requests):
            with closing(LocalFiles(browser, files, scripts=True)) as local:
                page = local.page

                def visit_loopback():
                    # Let only this test page contact the exact loopback URL.
                    # Keep the browser's network error page away from the fixture.
                    with closing(local.context.new_page()) as probe:
                        probe.route(url, lambda route: route.continue_())
                        probe.goto(url)
                        return probe.title()

                def disconnected():
                    with self.assertRaisesRegex(Error, "ERR_INTERNET_DISCONNECTED"):
                        visit_loopback()
                    self.assertEqual(requests, [])

                disconnected()
                for start_online in (False, True):
                    if start_online:
                        # Exercise recovery even on engines without the cold-load bug.
                        local.context.set_offline(False)
                    local.open("index.html")
                    self.assertIs(page.evaluate("navigator.onLine"), False)
                    if start_online:
                        self.assertIs(local.online_at_load[-1], True)
                    if local.online_at_load[-1]:
                        expect(page).to_have_title("Offline")
                    disconnected()
                local.context.set_offline(False)
                self.assertEqual(visit_loopback(), "Loopback")
                self.assertEqual(requests, [True])

    def test_real_combined_reader_and_activity_use_the_imported_draft(self):
        original = deepcopy(self.catalog)
        with sync_playwright() as pw, closing(launch(pw)) as browser:
            result = check_atlas(browser, self.catalog)
        self.assertEqual(result["horizontalOverflowPx"], {
            target: {"en": 0, "pt-BR": 0} for target in (TABLE, TERM)})
        self.assertEqual(set(result["reportedOnlineAtLoad"]), {TABLE, TERM.rsplit("/", 1)[0]})
        self.assertEqual(self.catalog, original)
        self.assertEqual(self.catalog["mode"], "draft")

    def test_issue_list_distinguishes_url_target_focus_setting_and_overflow(self):
        atlas = {"horizontalOverflowPx": {TABLE: {"en": 0, "pt-BR": 9}}}
        model = {"retainedOnSwitch": {"string": False}, "back": {
            "string": {"fragment": True, "target": False, "visibleFocus": False}}}
        self.assertEqual(findings(atlas, {"en": model}), [
            f"Atlas pt-BR {TABLE} overflow 9px", "Workshop en string changed setting on switch",
            "Workshop en string Back target", "Workshop en string Back visibleFocus"])
