import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/widoco'))
from ecosystem_portal import registry_version_indicator, write_dashboards, load_catalogues


class RegistryVersionTests(unittest.TestCase):
    def test_current(self):
        self.assertIn('v0.1.4 — Up to date', registry_version_indicator('registered', 'v0.1.4', '0.1.4'))

    def test_outdated_numeric(self):
        self.assertIn('v0.1.9 — Outdated', registry_version_indicator('indexed', '0.1.9', '0.1.10'))

    def test_newer(self):
        self.assertIn('Newer than published release', registry_version_indicator('indexed', '0.2.0', '0.1.4'))

    def test_unknown_or_pending(self):
        for status, indexed, published in [('pending', '0.1.3', '0.1.4'), ('registered', None, '0.1.4'), ('registered', 'unknown', '0.1.4'), ('indexed', '0.1.4-rc.1', '0.1.4'), ('indexed', '0.1.4', '0.2.0-dev'), ('indexed', '<script>', '0.1.4')]:
            with self.subTest(status=status, indexed=indexed, published=published):
                self.assertEqual(registry_version_indicator(status, indexed, published), '')

    def test_dashboard_render(self):
        config = load_catalogues(ROOT / 'config/catalogue-discovery.json')
        next(c for c in config['catalogues'] if c['id'] == 'lov')['indexed_version'] = '0.1.3'
        with tempfile.TemporaryDirectory() as tmp, patch('ecosystem_portal.load_catalogues', return_value=config):
            root = Path(tmp)
            write_dashboards(root, '0.1.4', '10.1/release', '10.1/concept')
            page = (root / 'ecosystem/registries.html').read_text(encoding='utf-8')
            self.assertIn('v0.1.3 — Outdated', page)
            self.assertIn('v0.1.4 — Up to date', page)
            self.assertEqual(page.count('class="registry-version '), 2)
            self.assertNotIn('>Indexed version</th>', page)
