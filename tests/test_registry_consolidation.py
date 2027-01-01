import json
from pathlib import Path
import sys
import unittest
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from consolidate_registries import BASE, HOME, FAIR, consolidate


class ConsolidationTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / 'config/catalogue-discovery.json').read_text(encoding='utf-8'))
        stamp = '2027-01-02T10:00:00+00:00'
        self.report = {'ontology': {'uri': BASE}, 'generated_at': stamp,
                       'services': {k: {'status': 'AVAILABLE', 'updated_at': stamp} for k in ('lov', 'ontoportal_astro', 'fairsharing', 'bioregistry')},
                       'registries': {'lov': {'ontology_uri': BASE, 'indexed_version': '0.1.5'},
                                      'ontoportal_astro': {'ontology_uri': BASE, 'processing_status': ['INDEXED'], 'indexed_version': '0.1.5'},
                                      'fairsharing': {'record_uri': FAIR, 'acronym': 'OAKE', 'homepage': HOME},
                                      'bioregistry': {'prefix': 'oake', 'http_status': 200, 'registration_status': 'registered', 'uri_format': BASE+'$1', 'deprecated': False}}}

    def entries(self, config):
        return {x['id']: x for x in config['catalogues']}

    def test_success_and_history(self):
        original = deepcopy(self.config)
        result = self.entries(consolidate(self.config, self.report))
        self.assertEqual(self.config, original)
        self.assertEqual(result['lov']['indexed_version'], '0.1.5')
        self.assertEqual(result['lov']['registered_at'], '2026-12-14')
        self.assertEqual(result['ontoportal-astro']['last_verified'], '2027-01-02')
        self.assertEqual(result['fairsharing']['publication_date'], '2026-12-14')
        self.assertEqual(result['bioregistry']['status'], 'registered')
        self.assertIsNone(result['bioregistry']['registered_at'])
        self.assertEqual(result['bioregistry']['first_detected_at'], '2027-01-02')
        self.assertEqual(result['nfdi4ds'], self.entries(original)['nfdi4ds'])

    def test_failures_preserve(self):
        for service in self.report['services'].values():
            service['status'] = 'UNAVAILABLE'
        self.assertEqual(consolidate(self.config, self.report), self.config)

    def test_wrong_identity_and_unindexed(self):
        self.report['registries']['lov']['ontology_uri'] = 'https://example.org/'
        self.report['registries']['ontoportal_astro']['processing_status'] = ['UPLOADED']
        self.report['registries']['fairsharing']['homepage'] = 'https://example.org/'
        self.report['registries']['bioregistry']['uri_format'] = 'https://example.org/$1'
        self.assertEqual(consolidate(self.config, self.report), self.config)

    def test_old_report(self):
        self.report['generated_at'] = '2026-12-30T10:00:00Z'
        for service in self.report['services'].values():
            service['updated_at'] = self.report['generated_at']
        self.assertEqual(consolidate(self.config, self.report), self.config)

    def test_pending_does_not_demote(self):
        confirmed = consolidate(self.config, self.report)
        self.report['generated_at'] = '2027-01-03T10:00:00Z'
        self.report['services']['bioregistry'].update(status='PENDING', updated_at=self.report['generated_at'])
        self.report['registries']['bioregistry'].update(http_status=404, registration_status='pending')
        self.assertEqual(self.entries(consolidate(confirmed, self.report))['bioregistry'], self.entries(confirmed)['bioregistry'])
        self.assertEqual(self.entries(consolidate(self.config, self.report))['bioregistry']['last_verified'], '2027-01-03')

    def test_idempotent(self):
        first = consolidate(self.config, self.report)
        self.assertEqual(consolidate(first, self.report), first)

    def test_manual_same_day(self):
        self.report['generated_at'] = '2027-01-01T10:00:00Z'
        for service in self.report['services'].values():
            service['updated_at'] = self.report['generated_at']
        self.assertEqual(self.entries(consolidate(self.config, self.report))['lov'], self.entries(self.config)['lov'])
