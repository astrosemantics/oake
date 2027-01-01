import unittest
from unittest.mock import patch
from scripts import check_external_registries as monitor
from scripts.consolidate_registries import BASE, consolidate

URL = 'https://github.com/gbv/bartoc.org/issues/434'
API = 'https://api.github.com/repos/gbv/bartoc.org/issues/434'

class BartocTests(unittest.TestCase):
    def setUp(self):
        self.report = {'registries': {}, 'checks': [], 'services': {'bartoc': {}}, 'ontology': {'uri': BASE}}
        p = patch.object(monitor, 'MONITORING_REPORT', self.report)
        p.start()
        self.addCleanup(p.stop)
        self.config = {'catalogues': [{'id': 'bartoc', 'status': 'pending', 'last_verified': '2027-01-01'}]}

    def check(self, state='open', **overrides):
        data = dict(number=434, html_url=URL, state=state)
        data.update(overrides)
        with patch.object(monitor, 'fetch_json', return_value=data):
            monitor.check_bartoc({'api_url': API}, {'uri': BASE}, 30)
        stamp = '2027-01-02T10:00:00Z'
        self.report['generated_at'] = stamp
        self.report['services']['bartoc']['updated_at'] = stamp
        return consolidate(self.config, self.report)

    def test_open(self):
        entry = self.check()['catalogues'][0]
        self.assertEqual(entry['request_state'], 'open')
        self.assertEqual(entry['last_verified'], '2027-01-01')
        self.assertFalse(entry['request_requires_review'])

    def test_closed(self):
        entry = self.check('closed')['catalogues'][0]
        self.assertEqual(entry['status'], 'pending')
        self.assertTrue(entry['request_requires_review'])

    def test_registered_preserved(self):
        self.config['catalogues'][0]['status'] = 'registered'
        self.assertEqual(self.check()['catalogues'][0]['status'], 'registered')

    def test_wrong_issue(self):
        self.assertEqual(self.check(number=435), self.config)

    def test_failure_preserves(self):
        result = self.check()
        self.report['services']['bartoc']['status'] = 'UNAVAILABLE'
        self.assertEqual(consolidate(result, self.report), result)

    def test_old_report(self):
        result = self.check('closed')
        self.config = result
        self.assertEqual(self.check('open'), result)
