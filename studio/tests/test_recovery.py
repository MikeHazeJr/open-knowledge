"""Import separate Studio files after restoring the compatible private text archive."""

import re
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from accessibility.check_offline_recovery import rehearse
from knowledge import bundle, learner
from knowledge.proof import filename
from offline import pilot
from reader.tests.browser import DOCUMENT, MIRROR, LocalMirror, expect
from reader.tests.check_workshop import PASSAGE, ROUTE, TERM
from studio.tests.test_atlas import files, leave, record, studio
from studio.tests.test_browser import AT, confirm, dialog, download, press
from studio.tests.test_workshop import inspection

NOTE = "Fictional trial · 1 m → 50 Hz"


def exports(page, shell, lang):
    files(shell)
    en = lang == "en"
    records = download(page, "Download learner JSON" if en else "Baixar registros em JSON")
    notebook = download(page, "Download notebook Markdown" if en else "Baixar caderno em Markdown")
    page.keyboard.press("Escape")
    return {"records.learner.json": records, "notebook.md": notebook}


class StudioRecovery(LocalMirror):
    def save_work(self, folder):
        p = self.open(PASSAGE, locale="en", storage="refused", mobile=True, reduced=True)
        p.clock.set_fixed_time(datetime.fromisoformat(AT))
        self.focused(p, PASSAGE)
        shell = studio(p)
        expect(shell.locator("#history")).to_have_text("History off")
        record(p, shell, "en")
        shell.locator("#passage-toggle").press("Enter")
        shell.locator("#bookmark").press("Enter")
        leave(shell)
        # Bookmark the passage but record a visit to the more specific term.
        p.locator(f'[id="{TERM}"]').press("Space")
        p.locator("#open-workshop").press("Enter")
        p.locator("#trial-length").select_option("1")
        expect(p.locator("#trial-result")).to_contain_text("50 Hz · 20 ms")
        p.locator("#return-result").press("Enter")
        self.focused(p, TERM)
        shell = studio(p)
        press(shell, "New note")
        editor = dialog(p, "New note")
        editor.get_by_label("Title", exact=True).fill("Fictional string comparison")
        editor.get_by_label("Notes", exact=True).fill(NOTE)
        press(editor, "Save")
        saved = exports(p, shell, "en")
        state = learner.restore(saved["records.learner.json"])
        opted_in = {**learner.empty(), "recordHistory": True, "bookmarks": [PASSAGE]}
        self.assertEqual(state, learner.visit(opted_in, TERM, AT))
        self.assertIn(NOTE.encode(), saved["notebook.md"])
        self.assertEqual(p.evaluate("storageAccess"), [])
        self.assertEqual(len(self.requests), 1)
        folder.mkdir()
        for name, data in saved.items():
            (folder / name).write_bytes(data)
        p.context.close()
        return saved

    def test_import_after_interrupted_update_and_separate_restore(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            paired, personal = root / "combined", root / "exports"
            self.files = inspection(paired, "--studio")
            saved = self.save_work(personal)

            # M6 verifies the old copy and restores both revisions beside it.
            report = rehearse(root, self.browser)
            self.assertIn("incomplete transfer", report["refused"])
            self.assertFalse(report["distributionAuthorized"])
            prior = root / "prior backup"
            restored = bundle.load(prior / "catalog.json")
            pilot.check_draft(restored)  # Never pair the synthetic update with this lesson.
            self.files = {name: (paired / name).read_bytes() for name in ("index.html", "third-party-notices.txt")}
            for name in pilot.TEXT:
                data = (prior / name).read_bytes()
                self.assertEqual(data, (root / "current" / name).read_bytes())
                self.files["text/" + name] = data
            pilot.link_lesson(self.files, paired, restored)
            for name, data in saved.items():
                self.assertTrue((personal / name).read_bytes() == data, "Studio download changed")

            # Exercise both real downloads and the independent M6 synthetic collection.
            for folder, bookmark, note in ((personal, PASSAGE, NOTE),
                                           (root / "private", TERM, "Fictional offline note")):
                for lang in ("en", "pt-BR"):
                    with self.subTest(source=folder.name, lang=lang):
                        self.restore_work(folder, bookmark, note, lang)

    def restore_work(self, folder, bookmark, note, lang):
        en = lang == "en"
        p = self.open(ROUTE + TERM, locale=lang, storage="refused", mobile=True, reduced=True)
        expect(p.locator("#trial-result")).to_contain_text("100 Hz · 10 ms")
        shell = studio(p)
        expect(shell.locator("#list .entry")).to_have_count(0)
        uploads = (
            ("records.learner.json", "Import learner JSON" if en else "Importar registros em JSON"),
            ("notebook.md", "Import notebook Markdown" if en else "Importar caderno em Markdown"),
        )
        saved = {name: (folder / name).read_bytes() for name, _ in uploads}
        for data in saved.values():
            self.assertFalse(any(data in content for content in self.files.values()))
        for name, label in (uploads if en else reversed(uploads)):
            files(shell)
            p.get_by_label(label, exact=True).set_input_files(folder / name)
            confirm(p, "Replace" if en else "Substituir")
        expect(shell.locator("#list .entry")).to_contain_text(note)
        expect(shell.locator("#list .target")).to_have_text(TERM)
        expect(shell.locator("#history")).to_have_text("History off" if en else "Histórico desativado")
        shell.locator("#section-bookmarks").press("Enter")
        expect(shell.locator("#list .entry .target")).to_have_text(bookmark)
        shell.locator("#list .entry .jump").press("Enter")
        self.focused(p, bookmark)
        self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + bookmark)
        shell = studio(p)
        shell.locator("#section-visits").press("Enter")
        expect(shell.locator("#list .entry .target")).to_have_text([TERM])
        shell.get_by_role("button", name=re.compile("^Resume" if en else "^Retomar")).press("Enter")
        self.focused(p, TERM)
        self.assertEqual(p.url, DOCUMENT + "?lang=" + lang + "#" + TERM)
        p.locator("#open-workshop").press("Enter")
        expect(p.locator("#trial-length")).to_have_value("0.5")
        expect(p.locator("#trial-result")).to_contain_text("100 Hz · 10 ms")
        p.locator("#return-workshop").press("Enter")
        self.focused(p, TERM)
        shell = studio(p)
        # Import preserves the portable opt-in flag but never resumes recording.
        self.assertTrue(exports(p, shell, lang) == saved, "Re-export changed a portable file")
        leave(shell)
        self.assertEqual(p.evaluate("storageAccess"), [])
        self.assertEqual(len(self.requests), 1)
        # Follow the real link into the restored M6 text, including its guide navigation.
        p.locator("#plain-edition").press("Enter")
        p.wait_for_url(MIRROR + "text/" + filename(lang, "en") + "#" + TERM)
        self.focused(p, TERM)
        expect(p.locator("html")).to_have_attribute("lang", lang)
        expect(p.locator("nav.offline")).to_be_visible()
        self.assertEqual(p.evaluate("storageAccess"), [])
