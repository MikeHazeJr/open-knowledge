"""Optional longer check of every inline detour in the actual private build."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from knowledge.formats import decode
from reader.tests.browser import DOCUMENT, LocalMirror

from .test_inspection import CLI, command, contents


class TermReturns(LocalMirror):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with TemporaryDirectory() as temp:
            output = Path(temp) / "inspection"
            command(CLI, "--private", output)
            cls.files = contents(output)

    def journey(self, lang):
        page = self.open(locale=lang, storage="refused", reduced=True, mobile=lang == "pt-BR")
        base = DOCUMENT + "?lang=" + lang + "#"
        seen = set()
        for row in decode(self.files["text/catalog.json"])["records"]:
            for level in row.get("levels", []):
                for run in level["body"][lang]:
                    if not isinstance(run, dict) or "anchor" not in run:
                        continue
                    term = "/".join([row["id"], level["id"], run["anchor"]])
                    depth = run["target"] + "/" + run["level"]
                    self.assertNotIn(term, seen)
                    page.goto(base + term)
                    self.focused(page, term)
                    self.assertEqual(page.locator(f'[id="word-{term}"]').text_content(), run["text"])
                    page.keyboard.press("Space")
                    page.locator(f'[id="dive-{term}"]').press("Enter")
                    self.focused(page, depth)
                    self.assertEqual(page.url, base + depth)
                    self.assertEqual(page.locator("[data-fallback]").count(), 0)
                    page.locator("#return-term").press("Enter")
                    self.focused(page, term)
                    self.assertEqual(page.url, base + term)
                    self.assertEqual(page.locator("[data-fallback]").count(), 0)
                    seen.add(term)
        self.assertEqual(len(seen), 463)
        self.assertEqual((page.evaluate("storageAccess"), len(self.requests)), ([], 1))

    def test_en(self):
        self.journey("en")

    def test_pt_br(self):
        self.journey("pt-BR")


if __name__ == "__main__":
    unittest.main()
