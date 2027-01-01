import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from archive_registry_evidence import append_report, replay, BASE

class ArchiveTests(unittest.TestCase):
    def report(self, date='2027-01-02', status='AVAILABLE'):
        stamp = date + 'T07:00:00Z'
        return {'ontology': {'uri': BASE}, 'generated_at': stamp,
                'registries': {'lov': {'ontology_uri': BASE, 'indexed_version': '0.1.4', 'secret': 'omit'}},
                'services': {'lov': {'status': status, 'updated_at': stamp, 'detail': 'omit'}}, 'checks': ['omit']}

    def test_idempotent_and_filtered(self):
        history = append_report({'schema_version': 1, 'reports': []}, self.report())
        self.assertEqual(history, append_report(history, self.report()))
        self.assertNotIn('omit', str(history))

    def test_replay_preserves_success(self):
        history = append_report({'schema_version': 1, 'reports': []}, self.report('2027-01-03', 'ERROR'))
        history = append_report(history, self.report())
        config = {'catalogues': [{'id': 'lov', 'status': 'registered', 'last_verified': '2027-01-01'}]}
        self.assertEqual(replay(config, history)['catalogues'][0]['last_verified'], '2027-01-02')
        config['catalogues'][0]['last_verified'] = '2027-01-04'
        self.assertEqual(replay(config, history), config)

    def test_wrong_identity(self):
        report = self.report()
        report['ontology']['uri'] = 'https://example.org/'
        with self.assertRaises(ValueError):
            append_report({'schema_version': 1, 'reports': []}, report)
