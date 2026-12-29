import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/widoco'))
from ecosystem_portal import write_dashboards, DASHBOARDS

class PortalTests(unittest.TestCase):
    def test_direct_navigation_and_shared_style(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            links, footer, parts = write_dashboards(root, '0.1.4', '10.1/release', '10.1/concept')
            for slug, _ in DASHBOARDS:
                self.assertIn(f'ecosystem/{slug}.html', links)
                self.assertIn('../assets/portal.css', (root/'ecosystem'/f'{slug}.html').read_text())
            self.assertFalse((root/'ecosystem/index.html').exists())
            self.assertEqual(len(parts), 7)
            self.assertTrue((root/'assets/portal.css').is_file())
    def test_pending_not_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, footer, _ = write_dashboards(root, '0.1.4', '10.1/release', '10.1/concept')
            rows = json.loads((root/'ecosystem/catalogues.json').read_text())['catalogues']
            self.assertEqual(sum(r['status']=='registered' for r in rows), 3)
            pending = [r for r in rows if r['status']=='pending']
            self.assertEqual(len(pending), 3)
            self.assertTrue(all(r['record_url'] is None for r in pending))
            self.assertIn('/pull/14', (root/'ecosystem/registries.html').read_text())
            self.assertIn('Pending', footer)
            graphs = json.loads((root/'ecosystem/graphs.json').read_text())['graphs']
            self.assertTrue(all(not g['live_monitoring'] for g in graphs))

    def test_dashboard_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            links, _, _ = write_dashboards(root, '0.1.4', '10.1/release', '10.1/concept')
            self.assertEqual(links.count('target="_blank"'), 5)
            for page in ['registries','graphs','fairness']:
                self.assertIn('<table>', (root/'ecosystem'/f'{page}.html').read_text())
            self.assertTrue((root/'assets/fairness/foops-score.svg').is_file())
            self.assertFalse((root/'assets/logos').exists())
