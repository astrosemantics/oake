import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from scripts import check_external_registries as monitor
from scripts.consolidate_registries import BASE, consolidate


class PrefixCCMonitoringTests(unittest.TestCase):
    def setUp(self):
        self.config = {'api_url': 'http://prefix.cc/{prefix}.file.json'}
        self.ontology = {'prefix': 'oake', 'uri': BASE}
        self.report = {'registries': {}, 'checks': [], 'services': {'prefixcc': {}}}
        patcher = patch.object(monitor, 'MONITORING_REPORT', self.report)
        patcher.start()
        self.addCleanup(patcher.stop)

    def check(self, **kwargs):
        with patch.object(monitor, 'fetch_json', **kwargs) as fetch:
            monitor.check_prefixcc(self.config, self.ontology, 30)
            fetch.assert_called_once_with('http://prefix.cc/oake.file.json', 30)
        return self.report['services']['prefixcc']['status']

    def test_exact_match(self):
        self.assertEqual(self.check(return_value={'oake': BASE}), 'AVAILABLE')
        self.assertEqual(self.report['registries']['prefixcc']['ontology_uri'], BASE)

    def test_wrong_namespace(self):
        self.assertEqual(self.check(return_value={'oake': BASE.rstrip('/')}), 'ERROR')

    def test_invalid_structure(self):
        self.assertEqual(self.check(return_value=[]), 'ERROR')

    def test_invalid_json(self):
        self.assertEqual(self.check(side_effect=ValueError('bad JSON')), 'ERROR')

    def test_unavailable(self):
        error = monitor.FetchError('http://prefix.cc/oake.file.json', HTTPError('', 404, 'missing', {}, None), False)
        self.assertEqual(self.check(side_effect=error), 'UNAVAILABLE')

    def test_consolidation(self):
        self.check(return_value={'oake': BASE})
        stamp = '2027-01-02T10:00:00Z'
        self.report.update(ontology=self.ontology, generated_at=stamp)
        self.report['services']['prefixcc']['updated_at'] = stamp
        config = {'catalogues': [{'id': 'prefixcc', 'status': 'registered', 'registered_at': None, 'last_verified': '2027-01-01'}]}
        result = consolidate(config, self.report)
        self.assertEqual(result['catalogues'][0]['last_verified'], '2027-01-02')
        self.assertIsNone(result['catalogues'][0]['registered_at'])
        self.report['services']['prefixcc'].update(status='UNAVAILABLE', updated_at='2027-01-03T10:00:00Z')
        self.assertEqual(consolidate(result, self.report), result)
        self.report['services']['prefixcc']['status'] = 'AVAILABLE'
        self.report['registries']['prefixcc']['ontology_uri'] = 'https://example.org/'
        self.assertEqual(consolidate(result, self.report), result)
