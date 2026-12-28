"""Use the documented workpapers as input, without fetching any resources."""

import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from knowledge import bundle
from knowledge.formats import Invalid, decode

from authoring.common import https, today
from authoring.components import check
from authoring.library import check_bindings
from authoring.native import report
from authoring.tests.support import bilingual

HERE = Path(__file__).resolve().parents[1]


def snippets(document):
    text = (HERE / document).read_text(encoding="utf-8")
    return [decode(code.encode()) for code in re.findall(r"~~~json\n(.*?)\n~~~", text, re.S)]


class GuideTests(unittest.TestCase):
    def test_documented_forms_work_and_unaccepted_public_extensions_stay_invalid(self):
        catalog = bilingual()
        references, components = snippets("REFERENCES.md"), snippets("COMPONENTS.md")
        self.assertEqual((len(references), len(components)), (1, 1))
        self.assertFalse(check_bindings(catalog, references, today()))
        check(catalog, components)
        self.assertTrue(report(catalog, references, components)["fieldsComplete"])
        source, edge = snippets("HANDOFF.md")
        catalog["records"][0].update(source)
        with self.assertRaises(Invalid):
            bundle.export(catalog)
        catalog = bilingual()
        catalog["links"].append(edge)
        with self.assertRaises(Invalid):
            bundle.export(catalog)

    def test_operator_guide_links_and_anchors(self):
        for doc in HERE.glob("*.md"):
            for href in re.findall(r"\[[^]]+\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                with self.subTest(doc=doc.name, link=href):
                    link = urlsplit(href)
                    if link.netloc:
                        https(href)
                        continue
                    target = (doc.parent / link.path).resolve() if link.path else doc
                    self.assertTrue(target.is_relative_to(HERE.parent) and target.is_file())
                    if link.fragment:
                        headings = re.findall(r"^#+ (.*)", target.read_text(encoding="utf-8"), re.M)
                        anchors = [re.sub(r"[^\w -]", "", h.casefold()).replace(" ", "-") for h in headings]
                        self.assertIn(link.fragment, anchors)
