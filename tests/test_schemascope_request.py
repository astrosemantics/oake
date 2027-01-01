import unittest
from unittest.mock import patch
from scripts import check_external_registries as monitor
from scripts.consolidate_registries import BASE, consolidate

class SchemaScopeRequestTests(unittest.TestCase):
    def setUp(self):
        self.key = 'schemascope_request'
        self.report = {'registries': {}, 'checks': [], 'services': {self.key: {}}, 'ontology': {'uri': BASE}}
        p = patch.object(monitor, 'MONITORING_REPORT', self.report)
        p.start(); self.addCleanup(p.stop)
        self.config = {'catalogues': [{'id': 'schemascope', 'status': 'pending', 'last_verified': '2027-01-01'}]}
        self.issue = dict(number=13, html_url='https://github.com/CAIRNepal/schemascope/issues/13', state='open')
        self.pr = dict(number=14, html_url='https://github.com/CAIRNepal/schemascope/pull/14', state='open', merged=False)

    def check(self):
        with patch.object(monitor, 'fetch_json', side_effect=[self.issue, self.pr]):
            monitor.check_schemascope_request({'issue_api_url':'issue', 'pr_api_url':'pr'}, {'uri':BASE}, 30)
        stamp = '2027-01-02T10:00:00Z'
        self.report['generated_at'] = stamp
        self.report['services'][self.key]['updated_at'] = stamp
        return consolidate(self.config, self.report)

    def test_open(self):
        e = self.check()['catalogues'][0]
        self.assertEqual(e['request_pr_state'], 'open')
        self.assertEqual(e['last_verified'], '2027-01-01')
        self.assertFalse(e['request_requires_review'])

    def test_merged(self):
        self.pr.update(state='closed', merged=True)
        e = self.check()['catalogues'][0]
        self.assertTrue(e['request_pr_merged'])
        self.assertTrue(e['request_requires_review'])
        self.assertEqual(e['status'], 'pending')

    def test_closed_unmerged(self):
        self.pr['state'] = 'closed'
        self.assertTrue(self.check()['catalogues'][0]['request_requires_review'])

    def test_wrong_identity(self):
        self.pr['number'] = 15
        self.assertEqual(self.check(), self.config)

    def test_failure_preserves(self):
        result = self.check()
        self.report['services'][self.key]['status'] = 'UNAVAILABLE'
        self.assertEqual(consolidate(result, self.report), result)

    def test_old_report(self):
        self.config = self.check()
        self.pr.update(state='closed', merged=True)
        self.assertEqual(self.check(), self.config)

    def test_registered_preserved(self):
        self.config['catalogues'][0]['status'] = 'registered'
        self.assertEqual(self.check()['catalogues'][0]['status'], 'registered')
