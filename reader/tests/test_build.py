"""Edition boundary, reproducibility and maintenance checks for the reader lane."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from knowledge import bundle
from knowledge.formats import Invalid, decode, encode, has_text
from knowledge.languages import _fields
from reader.__main__ import build, require_language_coverage
from reader.tests.browser import LANE, ROOT, bilingual, build_files
from tests.support import fixture, synthetic_public, record


class Build(unittest.TestCase):
    def test_deterministic_closed_inputs_no_history_or_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            package = bilingual()
            source = base / 'data'
            bundle.unpack(package, source)
            (source / 'saves.json').write_text('FICTIONAL_PRIVATE_NOTE')
            (source / 'inventory.json').write_text('FICTIONAL_PLANNED_ONLY')
            out = base / 'new'
            build(out, source)
            files = {path.relative_to(out).as_posix(): path.read_bytes()
                     for path in out.rglob('*') if path.is_file()}
            self.assertEqual(files, build_files(package))
            self.assertEqual(files['text/catalog.json'], bundle.export(package))
            raw = files['index.html'].decode()
            data = re.search('<script type="application/json" id="catalog">(.*?)</script>', raw, re.S)
            self.assertEqual(json.loads(data[1]), package)
            self.assertNotIn('FICTIONAL_', raw)
            self.assertNotIn('open-knowledge.learner', raw)
            self.assertNotIn('@@', raw)
            self.assertNotRegex(raw, r'<(?:link|script|img) [^>]*(?:href|src)="https?:')
            self.assertIn("default-src 'none'", raw)
            self.assertIn("form-action 'none'", raw)
            self.assertIn("script-src 'sha256-", raw)
            self.assertIn('text/catalog-pt-BR.html', files)
            self.assertNotIn('text/catalog-ar.html', files)
            self.assertNotIn('text/catalog-es.html', files)
            self.assertLess(len(files['index.html']), 300_000)
            with self.assertRaises(FileExistsError):
                build(out, source)
            self.assertEqual((out / 'index.html').read_bytes(), files['index.html'])

    def test_partial_v1_is_valid_for_reference_but_cannot_build_a_guest_edition(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'v1.json'
            output = path.with_name('reader')
            path.write_bytes(bundle.export(synthetic_public()))
            with self.assertRaisesRegex(Invalid, r'missing (?:en|pt-BR)'):
                build(output, path)
            self.assertFalse(output.exists())
            result = subprocess.run([sys.executable, '-m', 'reader', '--catalog', path, output],
                                    cwd=ROOT, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'en and pt-BR', result.stderr)
            self.assertFalse(output.exists())

    def test_no_missing_launch_language_field_qualifies_as_complete(self):
        data = bilingual()
        require_language_coverage(data)
        owners = {'catalog': data, **{row['id']: row for row in data['records']}}
        kinds = set()
        for target, owner in owners.items():
            for field, values in _fields(owner, target):
                kinds.add(field)
                for lang in ('en', 'pt-BR'):
                    with self.subTest(target=target, field=field, lang=lang):
                        saved = values.pop(lang)
                        with self.assertRaisesRegex(Invalid, 'missing ' + lang):
                            require_language_coverage(data)
                        values[lang] = saved
        self.assertEqual(kinds, {'label', 'scope', 'relation', 'why', 'summary', 'body',
                                 'vocabulary', 'criterion', 'hint', 'caption', 'column'})

    def test_shared_cells_embedded_languages_and_original_review_do_not_pass_silently(self):
        for issue in ('default', 'direction', 'table', 'mixed', 'original'):
            with self.subTest(issue=issue):
                package = bilingual()
                if issue == 'default':
                    package['defaultLocale'] = 'pt-BR'
                elif issue == 'direction':
                    package['locales']['pt-BR']['dir'] = 'rtl'
                elif issue == 'table':
                    record(package, 'learning-object:two-checks')['representation']['rows'][0][0] = 'day four'
                elif issue == 'mixed':
                    runs = record(package, 'question:first-leaves')['levels'][0]['body']['pt-BR']
                    runs.append({'text': 'English-only instruction', 'lang': 'en', 'dir': 'ltr'})
                else:
                    del record(package, 'question:seed-outline')['editorial']['approval']['languageQualification']
                bundle.export(package)
                with self.assertRaises(Invalid):
                    require_language_coverage(package)

    def test_publish_gate_and_closed_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            out = base / 'rejected'
            path = base / 'input.json'
            cli = [sys.executable, '-m', 'reader', out]
            for bad in ([], ['--catalog', bundle.EXAMPLE], ['--example', '--catalog', bundle.EXAMPLE],
                        ['--preview', '--catalog', bundle.EXAMPLE]):
                result = subprocess.run([*cli, *bad], cwd=ROOT, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(out.exists())
                self.assertNotIn(b'Traceback', result.stderr)
            for case in ('draft', 'review', 'rights', 'translations', 'gated', 'extra', 'broken', 'version'):
                package = bilingual()
                with self.subTest(case=case):
                    if case == 'draft':
                        package = fixture()
                        package['mode'] = 'draft'
                    elif case == 'review':
                        package['editorial']['state'] = 'draft'
                        del package['editorial']['approval']
                    elif case == 'rights':
                        package['rights'][0]['license'] = 'pending'
                    elif case == 'translations':
                        package['translations'][0]['sourceRevision'] += 1
                    elif case == 'gated':
                        package['access'] = 'login'
                    elif case == 'extra':
                        package['private'] = 'FICTIONAL_PRIVATE_NOTE'
                    elif case == 'broken':
                        package['links'][0]['to'] = 'concept:nowhere'
                    else:
                        package['format'] = 'open-knowledge.catalog/2'
                    path.write_bytes(encode(package))
                    with self.assertRaises(Invalid):
                        build(out, path)
                    self.assertFalse(out.exists())
            path.write_bytes(b'{"private": "FICTIONAL_PRIVATE_NOTE", "private": false}')
            result = subprocess.run([*cli, '--catalog', path], cwd=ROOT, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(out.exists())
            self.assertNotIn(b'FICTIONAL_PRIVATE_NOTE', result.stderr + result.stdout)

    def test_no_parallel_schema_or_reinterpreted_reference_extensions(self):
        # Integration proposals only. V1 must reject rather than discard them.
        for key, value in [('resourceLocale', 'pt-BR'), ('edition', '2'), ('resourceKind', 'textbook'),
                           ('resourceFormat', 'pdf'), ('resourceRights', 'licensed-edition')]:
            with self.subTest(key=key):
                package = fixture()
                record(package, 'source:oregon')[key] = value
                with self.assertRaises(Invalid):
                    bundle.export(package)
        package = fixture()
        record(package, 'concept:true-leaf')['levels'][0]['purpose'] = 'misconception'
        with self.assertRaises(Invalid):
            bundle.export(package)
        package = fixture()
        package['links'].append({'from': 'concept:true-leaf', 'to': 'source:wisconsin',
                                 'type': 'further-reading',
                                 'why': {'en': 'Proposed relationship.', 'pt-BR': 'Relação proposta.'}})
        with self.assertRaises(Invalid):
            bundle.export(package)

    def test_reader_keys_match_across_control_languages(self):
        dictionaries = {tag: decode((LANE / 'i18n' / (tag + '.json')).read_bytes())
                        for tag in ('en', 'pt-BR', 'ar', 'es')}
        keys = dictionaries['en']
        self.assertTrue({'reader.skip', 'reader.search', 'reader.language', 'reader.connections',
                         'reader.graph', 'reader.list', 'reader.sources', 'reader.zoomIn',
                         'reader.zoomOut', 'reader.resetView', 'reader.definition'} <= keys.keys())
        for tag, table in dictionaries.items():
            self.assertEqual(table.keys(), keys.keys())
            for key, value in table.items():
                with self.subTest(tag=tag, key=key):
                    self.assertTrue(key.startswith('reader.'))
                    self.assertTrue(has_text(value) and value.strip() == value)
                    self.assertEqual(sorted(re.findall(r'{\w+}', keys[key])),
                                     sorted(re.findall(r'{\w+}', value)))


if __name__ == '__main__':
    unittest.main()
