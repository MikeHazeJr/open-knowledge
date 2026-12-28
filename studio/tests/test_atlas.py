"""Exercise the reader's ordinary --studio output, offline and without a server."""

import base64
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from knowledge import bundle, learner
from reader.tests.browser import DOCUMENT, ROOT, LocalMirror, bilingual, build_files, expect
from studio.tests.test_browser import AT, KEY, STUDIO, TERM, confirm, dialog, download, press, upload
from tests.support import synthetic_public
from tests.test_reader import targets

TABLE = "learning-object:two-checks/predict"
TEXT = "learning-object:two-notes/reason"
ALGEBRA = "concept:polynomial-root/substitute"
MARKER = "Fictional paper garden 378"


def studio(p):
    p.locator("#studio-open").press("Enter")
    shell = p.locator("#studio-window")
    expect(shell.locator("#studio-return")).to_be_focused()
    return shell


def leave(shell):
    shell.locator("#studio-return").press("Enter")
    expect(shell).to_have_count(0)


def record(p, shell, lang):
    shell.locator("#history-button").press("Enter")
    confirm(p, "Record visits" if lang == "en" else "Registrar visitas")


def choose(p, shell, target):
    shell.locator("#choose").press("Enter")
    options = p.locator(".popup[open]")
    options.get_by_role("searchbox").fill(target)
    options.locator(".jump").filter(has=p.locator(".target", has_text=re.compile("^" + target + "$"))).press("Enter")
    expect(shell).to_have_count(0)


def files(shell):
    shell.locator("#files").press("Enter")


def confirmed(p, shell, action):
    files(shell)
    press(p, action)
    confirm(p, action)


class AtlasStudio(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        temp = cls.enterClassContext(TemporaryDirectory(dir=STUDIO / "dist"))
        output = Path(temp) / "combined"
        subprocess.run([sys.executable, "-B", "-m", "reader", "--studio", "--example", output],
                       cwd=ROOT, check=True)
        cls.files = {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob("*") if p.is_file()}

    def test_real_example_keeps_catalog_text_and_script_policy(self):
        original = build_files()
        for name, data in original.items():
            if name != "index.html":
                self.assertEqual(self.files[name], data)
        self.assertEqual(self.files["text/catalog.json"], bundle.export(bundle.load()))
        html = self.files["index.html"].decode()
        scripts = re.findall('<script type="module">(.*?)</script>', html, re.S)
        self.assertEqual(len(scripts), 1)
        digest = base64.b64encode(hashlib.sha256(scripts[0].encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "';", html)
        self.assertNotIn("unsafe-eval", html)
        self.assertNotIn(KEY.encode(), original["index.html"])
        self.assertIn("third-party-notices.txt", self.files)
        p = self.open(scripts=False, storage="refused")
        expect(p.locator('a[href="text/index.html"]')).to_be_visible()
        expect(p.locator('a[href="text/catalog-pt-BR.html"]')).to_be_visible()

    def test_studio_uses_the_same_publication_boundary(self):
        # Entirely fictional approvals, used only inside this temporary directory.
        with TemporaryDirectory() as temp:
            root = Path(temp)
            out = root / "edition"
            source = root / "catalog.json"
            source.write_bytes(bundle.export(synthetic_public()))
            command = [sys.executable, "-m", "reader", "--studio", out, "--catalog"]
            for rejected in (ROOT / "content/pilot", source):
                result = subprocess.run([*command, rejected], cwd=ROOT, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"validated published catalog", result.stderr)
                self.assertFalse(out.exists())
            package = bilingual()
            source.write_bytes(bundle.export(package))
            (root / "saves.json").write_text(MARKER)
            subprocess.run([*command, source], cwd=ROOT, check=True)
            edition = {p.relative_to(out).as_posix(): p.read_bytes() for p in out.rglob("*") if p.is_file()}
        plain = build_files(package)
        self.assertEqual(set(edition), {*plain, "third-party-notices.txt"})
        self.assertEqual(edition["third-party-notices.txt"], self.files["third-party-notices.txt"])
        for name, data in plain.items():
            if name != "index.html":
                self.assertEqual(edition[name], data)
        self.assertNotIn(MARKER.encode(), b"".join(edition.values()))
        for lang in ("en", "pt-BR"):
            p = self.open(TERM, locale=lang, storage="refused", files=edition)
            self.focused(p, TERM)
            shell = studio(p)
            expect(shell.locator("#history")).to_have_text("History off" if lang == "en"
                                                           else "Histórico desativado")
            leave(shell)
            self.focused(p, TERM)
            self.assertEqual(p.evaluate("storageAccess"), [])
            self.assertEqual(len(self.requests), 1)

    def test_unavailable_private_tools_do_not_block_reader_navigation(self):
        setup = """
            const add = window.addEventListener;
            window.addEventListener = function (type, ...args) {
                if (type === 'storage') throw new DOMException('unavailable', 'SecurityError');
                return add.call(this, type, ...args);
            };
        """
        p = self.open(TERM, storage="refused", setup=setup)
        expect(p.locator("#studio-open")).to_have_count(0)
        self.focused(p, TERM)
        p.keyboard.press("Space")
        p.keyboard.press("Tab")
        p.keyboard.press("Enter")
        self.focused(p, ALGEBRA)
        p.go_back()
        self.focused(p, TERM)
        self.assertEqual(p.evaluate("storageAccess"), [])
        self.assertEqual(len(self.requests), 1)

    def test_same_lesson_as_guest_resumed_and_after_clearing(self):
        for lang in ("en", "pt-BR"):
            en = lang == "en"
            with self.subTest(lang=lang):
                def lesson(page):
                    self.focused(page, TABLE)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    self.assertEqual(page.url, DOCUMENT + "?lang=" + lang + "#" + TABLE)
                    self.assertEqual(page.evaluate("storageAccess"), [])
                    text = page.locator(".passage > .prose")
                    expect(text).to_be_visible()
                    expect(text).to_have_attribute("lang", lang)
                    return text.inner_text(), page.locator(".table-wrap table").inner_text()

                # The deep link works in a fresh context without any local data.
                guest = self.open(TABLE, locale=lang, storage="refused", width=320, reduced=True)
                expected = lesson(guest)
                shell = studio(guest)
                expect(shell.locator("#history")).to_have_text("History off" if en else "Histórico desativado")
                shell.locator("#section-visits").press("Enter")
                expect(shell.locator("#list .entry")).to_have_count(0)
                leave(shell)
                self.assertEqual(guest.evaluate("storageAccess"), [])
                self.assertEqual(len(self.requests), 1)

                # Start a different tab without a history or a saved browser copy.
                p = self.open(locale=lang, storage="refused", width=320, reduced=True)
                shell = studio(p)
                record(p, shell, lang)
                choose(p, shell, TABLE)
                self.assertEqual(lesson(p), expected)
                shell = studio(p)
                shell.locator("#passage-toggle").press("Enter")
                shell.locator("#bookmark").press("Enter")
                expect(shell.locator("#status")).to_have_text("Saved" if en else "Registro salvo")
                shell.locator("#section-visits").press("Enter")
                expect(shell.locator("#list .entry .overline")).to_have_text("Visited" if en else "Visitado")
                expect(shell.locator("#list .entry .target")).to_have_text(TABLE)
                label = "Download learner JSON" if en else "Baixar registros em JSON"
                files(shell)
                saved = learner.restore(download(p, label))
                self.assertTrue(saved["recordHistory"])
                self.assertEqual([v["target"] for v in saved["visits"]], [TABLE])
                self.assertEqual(saved["bookmarks"], [TABLE])
                self.assertEqual(saved["selfReports"], [])
                self.assertEqual(saved["demonstrations"], [])
                p.keyboard.press("Escape")
                leave(shell)
                p.locator("#open-search").press("Enter")
                expect(p.locator("#search")).to_be_visible()
                shell = studio(p)
                resume = re.compile("^Resume" if en else "^Retomar")
                shell.get_by_role("button", name=resume).press("Enter")
                self.assertEqual(lesson(p), expected)

                shell = studio(p)
                shell.locator("#history-button").press("Enter")
                # This concept has an advisory prerequisite. No earlier visit
                # to its seed-leaf reference or other progress is required.
                detour = "concept:true-leaf/distinguish"
                choose(p, shell, detour)
                self.focused(p, detour)
                shell = studio(p)
                shell.get_by_role("button", name=resume).press("Enter")
                self.assertEqual(lesson(p), expected)

                shell = studio(p)
                clear = "Clear history" if en else "Limpar histórico"
                press(shell, clear)
                confirm(p, clear)
                expect(shell.get_by_role("button", name=resume)).to_have_count(0)
                shell.locator("#section-bookmarks").press("Enter")
                expect(shell.locator("#list .entry .target")).to_have_text(TABLE)
                files(shell)
                state = learner.restore(download(p, label))
                self.assertEqual(state, {**learner.empty(), "bookmarks": [TABLE]})
                p.keyboard.press("Escape")
                leave(shell)
                p.locator("#open-search").press("Enter")
                expect(p.locator("#search")).to_be_visible()
                p.goto(guest.url)
                self.assertEqual(lesson(p), expected)
                self.assertEqual(len(self.requests), 1)

    def test_history_clear_new_visit_resume_and_exact_term_back(self):
        for lang, other in [("en", "pt-BR"), ("pt-BR", "en")]:
            with self.subTest(lang=lang):
                p = self.open("question:which-root/context", locale=lang, storage="refused",
                              mobile=True, width=320, reduced=True)
                shell = studio(p)
                record(p, shell, lang)
                leave(shell)
                p.locator(f'[id="{TERM}"]').tap()
                shell = studio(p)
                shell.locator("#passage-toggle").tap()
                shell.locator("#bookmark").tap()
                shell.locator("#language").select_option(other)
                leave(shell)
                self.focused(p, TERM)
                self.assertTrue(p.url.endswith("?lang=" + other + "#" + TERM))
                p.locator(f'[id="dive-{TERM}"]').tap()
                self.focused(p, ALGEBRA)
                p.go_back()
                self.focused(p, TERM)
                p.go_forward()
                self.focused(p, ALGEBRA)
                p.locator("#language").select_option(lang)
                shell = studio(p)
                shell.locator("#section-visits").tap()
                self.assertEqual(shell.locator(".entry .target").all_text_contents(), [ALGEBRA, TERM])
                shell.locator("#search").fill("algebra")
                clear = "Clear history" if lang == "en" else "Limpar histórico"
                press(shell, clear)
                confirm(p, clear)
                expect(shell.locator("#search, #list .jump")).to_have_count(0)
                choose(p, shell, TABLE)
                self.focused(p, TABLE)
                shell = studio(p)
                expect(shell.locator("#search")).to_have_value("")
                self.assertEqual(shell.locator("#list .target").all_text_contents(), [TABLE, TABLE])
                shell.locator("#history-button").tap()
                choose(p, shell, TERM)
                self.focused(p, TERM)
                shell = studio(p)
                shell.locator("#language").select_option(other)
                resume = "Resume" if other == "en" else "Retomar"
                shell.get_by_role("button", name=re.compile("^" + resume)).tap()
                self.focused(p, TABLE)
                shell = studio(p)
                files(shell)
                state = learner.restore(download(p, "Download learner JSON" if other == "en"
                                                 else "Baixar registros em JSON"))
                self.assertEqual([e["target"] for e in state["visits"]], [TABLE])
                self.assertEqual(state["bookmarks"], [TERM])
                self.assertFalse(state["recordHistory"] or state["demonstrations"] or state["selfReports"])
                self.assertEqual(p.evaluate("storageAccess"), [])
                self.assertEqual(len(self.requests), 1)
                self.assertEqual(p.context.cookies(), [])

    def test_activity_project_explicit_save_cancel_and_guest_fallback(self):
        for lang, title, save, notebook, records in [
            ("en", "New project", "Save", "Download notebook Markdown", "Download learner JSON"),
            ("pt-BR", "Novo projeto", "Salvar", "Baixar caderno em Markdown", "Baixar registros em JSON"),
        ]:
            for target in (TABLE, TEXT):
                with self.subTest(lang=lang, target=target):
                    p = self.open(target, locale=lang, storage="refused", width=320, mobile=True)
                    p.locator("#activity-panel").tap()
                    project = p.locator("#activity a[data-project]")
                    project.press("Enter")
                    expect(dialog(p, title)).to_be_visible()
                    p.keyboard.press("Escape")
                    expect(project).to_be_focused()
                    expect(p.locator("#studio-host")).to_have_count(0)
                    project.tap()
                    editor = dialog(p, title)
                    editor.get_by_label("Title" if lang == "en" else "Título", exact=True).fill(MARKER)
                    press(editor, save)
                    shell = p.locator("#studio-window")
                    expect(shell.locator(".entry")).to_have_count(1)
                    expect(shell.locator(".entry .target")).to_have_text(["project:leaf-story", target])
                    files(shell)
                    self.assertIn(MARKER.encode(), download(p, notebook))
                    self.assertEqual(learner.restore(download(p, records)), learner.empty())
                    p.keyboard.press("Escape")
                    leave(shell)
                    self.focused(p, target)
                    self.assertNotIn(MARKER, p.content() + p.url + p.evaluate("JSON.stringify(history.state)"))
                    self.assertEqual(p.evaluate("storageAccess"), [])
                    self.assertEqual(len(self.requests), 1)
            p = self.open(TABLE, locale=lang, storage="refused",
                          setup="HTMLDialogElement.prototype.showModal = () => { throw new Error('unavailable') }")
            p.locator("#activity-panel").click()
            p.locator("#activity a[data-project]").click()
            self.focused(p, "project:leaf-story")
            expect(p.locator("#studio-host")).to_have_count(0)
            p.go_back()
            prompt = p.locator("#activity :focus")
            expect(prompt).to_have_attribute("data-passage", TABLE)
            expect(prompt).to_be_in_viewport(ratio=0.8)
            self.assertEqual(p.evaluate("location.hash"), "#" + TABLE)
            self.assertEqual(p.evaluate("storageAccess"), [])

    def test_dialog_accessibility_and_no_query_leaks(self):
        axe = (STUDIO / "node_modules/axe-core/axe.min.js").read_text()
        for lang in ("en", "pt-BR"):
            p = self.open(TERM, locale=lang, storage="refused", setup=axe, mobile=True, width=320, reduced=True)
            shell = studio(p)
            shell.locator("#passage-toggle").tap()
            shell.locator("#bookmark").tap()
            shell.locator("#section-bookmarks").tap()
            shell.locator("#search").fill(MARKER)
            for step in ("search", "privacy", "enlarged"):
                if step == "privacy":
                    files(shell)
                if step == "enlarged":
                    p.keyboard.press("Escape")
                    p.emulate_media(forced_colors="active")
                    p.evaluate("document.documentElement.style.fontSize='200%'")
                with self.subTest(lang=lang, step=step):
                    self.layout(p)
                    self.assertTrue(p.locator("dialog[open]").evaluate_all(
                        "dialogs => dialogs.every(d => d.scrollWidth <= d.clientWidth + 1)"))
                    self.assertEqual(p.evaluate("""async () => {
                      const results = await axe.run(document, {runOnly: {type:'tag',
                        values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
                      return results.violations.map(i => [i.id, i.nodes.map(n => n.target)]);
                    }"""), [])
            p.keyboard.press("Escape")
            expect(p.locator("#studio-open")).to_be_focused()
            expect(p.locator("#studio-host")).to_have_count(0)
            self.assertNotIn(MARKER, p.content() + p.url + p.evaluate("JSON.stringify(history.state)"))
            self.assertEqual(p.evaluate("storageAccess"), [])
            self.assertEqual(len(self.requests), 1)

    def test_all_cold_links_and_aliases_without_storage(self):
        p = self.open(storage="refused", mobile=True, width=320, reduced=True)
        paths = list(targets(bundle.load()))
        for lang in ("en", "pt-BR"):
            for i, (path, canonical) in enumerate(paths):
                p.goto(DOCUMENT + f"?lang={lang}&cold={i}#" + path)
                expect(p.locator(":focus")).to_have_id(canonical)
                self.assertEqual(p.evaluate("location.hash"), "#" + canonical)
                self.assertEqual(p.locator("html").get_attribute("lang"), lang)
                self.assertEqual(p.evaluate("storageAccess"), [])
                expect(p.locator("#studio-open")).to_be_visible()
                expect(p.locator("#studio-host")).to_have_count(0)
                self.layout(p)
        self.assertEqual(len(self.requests), 1 + 2 * len(paths))

    def test_direct_access_after_partial_import_and_after_clear(self):
        state = learner.empty()
        state.update(recordHistory=True, visits=[{"target": "concept:not-installed/legacy", "at": AT}],
                     bookmarks=[TERM])
        paths = list(targets(bundle.load()))
        for lang in ("en", "pt-BR"):
            en = lang == "en"
            p = self.open(locale=lang, mobile=not en, width=1120 if en else 320, storage="refused")
            shell = studio(p)
            files(shell)
            upload(p, "Import learner JSON" if en else "Importar registros em JSON", "partial.json",
                   learner.export(state))
            confirm(p, "Replace" if en else "Substituir")
            expect(shell.locator("#history")).to_have_text("History off" if en else "Histórico desativado")
            shell.locator("#section-visits").click()
            expect(shell.locator("#list .jump")).to_have_count(0)
            leave(shell)
            for cleared in (False, True):
                if cleared:
                    shell = studio(p)
                    action = "Clear history" if en else "Limpar histórico"
                    press(shell, action)
                    confirm(p, action)
                    leave(shell)
                for path, canonical in paths:
                    p.goto(DOCUMENT + "?lang=" + lang + "#" + path)
                    expect(p.locator(":focus")).to_have_id(canonical)
                    self.assertEqual(p.evaluate("location.hash"), "#" + canonical)
                    self.assertEqual(p.locator("html").get_attribute("lang"), lang)
                    self.layout(p)
                shell = studio(p)
                files(shell)
                check = learner.restore(download(p, "Download learner JSON" if en else "Baixar registros em JSON"))
                self.assertEqual(check["bookmarks"], [TERM])
                self.assertEqual(check["visits"], [] if cleared else state["visits"])
                p.keyboard.press("Escape")
                leave(shell)
                self.assertEqual(p.evaluate("storageAccess"), [])
                self.assertEqual(len(self.requests), 1)

    def test_other_tab_erasure_pauses_writes_without_losing_access(self):
        p = self.open("pathway:looking-for-leaves", locale="en", mobile=True, width=320)
        shell = studio(p)
        confirmed(p, shell, "Save in this browser")
        record(p, shell, "en")
        leave(shell)
        p.locator(".steps ol a").last.tap()
        self.focused(p, "project:leaf-story")
        expect(p.locator("#studio-open")).to_contain_text("History on")
        other = p.context.new_page()
        other.goto(DOCUMENT)
        confirmed(other, studio(other), "Erase all studio data")
        expect(p.locator("#studio-open")).to_contain_text("Check storage")
        p.locator("#path-previous").tap()
        self.focused(p, "learning-object:two-checks")
        p.locator("#language").select_option("pt-BR")
        self.focused(p, "learning-object:two-checks")
        shell = studio(p)
        expect(shell.locator("#issue")).to_be_visible()
        expect(shell.locator("#history")).to_have_text("Histórico desativado")
        files(shell)
        state = learner.restore(download(p, "Baixar registros em JSON"))
        self.assertEqual([e["target"] for e in state["visits"]], ["project:leaf-story"])
        self.assertIsNone(p.evaluate("key => localStorage.getItem(key)", KEY))
        self.assertEqual(len(self.requests), 2)

    def test_local_copy_portable_files_and_selective_delete(self):
        p = self.open("~search", locale="en", setup="localStorage.setItem('unrelated', 'untouched')")
        p.locator("#search").fill("root")
        shell = studio(p)
        expect(shell.locator("#bookmark")).to_have_count(0)
        press(shell, "New note")
        note = dialog(p, "New note")
        note.get_by_label("Title", exact=True).fill(MARKER)
        press(note, "Save")
        expect(shell.locator(".entry .target")).to_have_count(0)
        self.assertIsNone(p.evaluate("key => localStorage.getItem(key)", KEY))
        confirmed(p, shell, "Save in this browser")
        record(p, shell, "en")
        leave(shell)
        expect(p.locator("#search")).to_have_value("root")
        p.locator('[id="result-concept:plant-root"]').press("Enter")
        dest = p.evaluate("location.hash.slice(1)")
        self.assertIn(dest, ("concept:plant-root", "concept:polynomial-root"))
        raw = p.evaluate("key => localStorage.getItem(key)", KEY)
        self.assertIn(MARKER, raw)
        self.assertNotIn(MARKER, p.content() + p.url + p.evaluate("JSON.stringify(history.state)"))
        self.assertEqual(p.evaluate("Object.keys(history.state)"), ["atlas"])
        p.reload()
        shell = studio(p)
        expect(shell.locator(".entry")).to_have_count(0)
        confirmed(p, shell, "Open browser copy")
        expect(shell.locator(".entry")).to_contain_text(MARKER)
        expect(shell.locator("#history")).to_have_text("History off")
        files(shell)
        data = download(p, "Download learner JSON")
        notes = download(p, "Download notebook Markdown")
        self.assertIn(MARKER.encode(), notes)
        self.assertNotIn(MARKER.encode(), data)
        self.assertEqual([e["target"] for e in learner.restore(data)["visits"]], [dest])
        press(p, "Clear this tab only")
        confirm(p, "Clear this tab only")
        expect(shell.locator(".entry")).to_have_count(0)
        self.assertEqual(p.evaluate("key => localStorage.getItem(key)", KEY), raw)
        confirmed(p, shell, "Open browser copy")
        confirmed(p, shell, "Remove browser copy only")
        self.assertIsNone(p.evaluate("key => localStorage.getItem(key)", KEY))
        expect(shell.locator(".entry")).to_contain_text(MARKER)
        confirmed(p, shell, "Clear this tab only")
        files(shell)
        upload(p, "Import learner JSON", "records.json", data)
        confirm(p, "Replace")
        expect(shell.locator("#history")).to_have_text("History off")
        expect(shell.locator(".entry")).to_have_count(0)
        files(shell)
        upload(p, "Import notebook Markdown", "notes.md", notes)
        confirm(p, "Replace")
        expect(shell.locator(".entry")).to_contain_text(MARKER)
        files(shell)
        upload(p, "Import learner JSON", "broken.json", b"{")
        expect(dialog(p, "Privacy & files").get_by_role("alert")).to_contain_text("Nothing was replaced")
        self.assertEqual(download(p, "Download learner JSON"), data)
        self.assertEqual(download(p, "Download notebook Markdown"), notes)
        self.assertIsNone(p.evaluate("key => localStorage.getItem(key)", KEY))
        press(p, "Save in this browser")
        confirm(p, "Save in this browser")
        confirmed(p, shell, "Erase all studio data")
        self.assertIsNone(p.evaluate("key => localStorage.getItem(key)", KEY))
        self.assertEqual(p.evaluate("localStorage.getItem('unrelated')"), "untouched")
        expect(shell.locator(".entry")).to_have_count(0)
        files(shell)
        self.assertEqual(learner.restore(download(p, "Download learner JSON")), learner.empty())
        self.assertNotIn(MARKER.encode(), download(p, "Download notebook Markdown"))
        p.keyboard.press("Escape")
        leave(shell)
        self.focused(p, dest)
        self.assertEqual(len(self.requests), 2)

    def test_corrupt_missing_and_denied_copy_keep_unrestricted_access(self):
        for mode in ("corrupt", "absent", "refused"):
            with self.subTest(mode=mode):
                setup = f"localStorage.setItem('{KEY}', '{{')" if mode == "corrupt" else ""
                p = self.open("which-leaves/compare/next-leaf", locale="pt-BR", storage=mode, setup=setup)
                canonical = "question:first-leaves/compare/next-leaf"
                self.focused(p, canonical)
                shell = studio(p)
                expect(shell.locator("#issue")).to_be_empty()
                if mode == "refused":
                    self.assertEqual(p.evaluate("storageAccess"), [])
                confirmed(p, shell, "Abrir cópia do navegador")
                expect(shell.locator("#issue")).to_be_visible()
                if mode == "corrupt":
                    self.assertEqual(p.evaluate("key => localStorage.getItem(key)", KEY), "{")
                if mode == "refused":
                    self.assertEqual(p.evaluate("storageAccess"), ["localStorage"])
                choose(p, shell, TABLE)
                self.focused(p, TABLE)
                p.go_back()
                self.focused(p, canonical)
                self.assertEqual(len(self.requests), 1)
