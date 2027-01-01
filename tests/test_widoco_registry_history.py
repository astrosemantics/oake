import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/widoco'))
from ecosystem_portal import load_catalogues, write_dashboards


class RegistryHistoryTests(unittest.TestCase):
    def test_replay_and_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            history = root / 'history.json'
            uri = 'https://w3id.org/astrosemantics/oake/'
            stamp = '2027-01-02T07:00:00Z'
            history.write_text(json.dumps({'schema_version': 1, 'reports': [{
                'ontology': {'uri': uri}, 'generated_at': stamp,
                'registries': {'lov': {'ontology_uri': uri, 'indexed_version': '0.1.4'}},
                'services': {'lov': {'status': 'AVAILABLE', 'updated_at': stamp}}
            }]}), encoding='utf-8')
            with patch.dict(os.environ, {'OAKE_REGISTRY_HISTORY': str(history)}):
                write_dashboards(root, '0.1.4', '10.1/release', '10.1/concept')
            data = json.loads((root / 'ecosystem/catalogues.json').read_text())
            lov = next(row for row in data['catalogues'] if row['id'] == 'lov')
            self.assertEqual(lov['last_verified'], '2027-01-02')
            self.assertIn('2027-01-02', (root / 'ecosystem/registries.html').read_text())

    def test_no_history(self):
        config = ROOT / 'config/catalogue-discovery.json'
        self.assertEqual(load_catalogues(config), json.loads(config.read_text()))

    def test_invalid_history(self):
        config = ROOT / 'config/catalogue-discovery.json'
        with tempfile.TemporaryDirectory() as tmp:
            history = Path(tmp) / 'history.json'
            for content in ('{', '[]', '{"schema_version": 1, "reports": [null]}'):
                history.write_text(content)
                with self.assertWarns(RuntimeWarning):
                    self.assertEqual(load_catalogues(config, history), load_catalogues(config))

    def test_missing_history(self):
        config = ROOT / 'config/catalogue-discovery.json'
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertWarns(RuntimeWarning):
                self.assertEqual(load_catalogues(config, Path(tmp) / 'missing.json'), load_catalogues(config))
