import json
import unittest
from pathlib import Path
from rdflib import Graph, Literal, RDF
from scripts.stars1523_link import link, P
from scripts.stars4all_connector import build, EX

ROOT = Path(__file__).resolve().parents[1]

class PilotQueryTests(unittest.TestCase):
    def setUp(self):
        data = {'inventory': [{'name': 'stars1523', 'info_tess': {'zero_point': 20.24, 'period': 60}}],
                '1h': ['stars1523'], '24h': [], '7d': ['stars1523']}
        self.network = build({k: (json.dumps(v).encode(), None) for k, v in data.items()})[0]
        self.pilot = Graph().parse(ROOT / 'examples/stars1523-real-pilot.ttl')
        self.graph, self.assertion = link(self.network, self.pilot)

    def query(self, name):
        return list(self.graph.query((ROOT / 'queries/stars4all' / ('pilot-' + name + '.rq')).read_text()))

    def test_history(self):
        self.assertEqual({r.deployment for r in self.query('history')}, {P.temporary, P.permanent})

    def test_emission(self):
        rows = self.query('emission')
        self.assertEqual({str(r.window): r.listed.toPython() for r in rows}, {'1h': True, '24h': False, '7d': True})
        self.assertTrue(all(r.retrieved is None for r in rows))

    def test_claims(self):
        self.assertEqual({str(r.field) for r in self.query('network-claims')}, {'info_tess.zero_point', 'info_tess.period'})

    def test_calibration(self):
        row, = self.query('calibration')
        self.assertAlmostEqual(float(row.localValue), 20.29)
        self.assertAlmostEqual(float(row.networkValue), 20.24)
        self.assertEqual(row.localSource, P['local-settings'])

    def test_configuration(self):
        row, = self.query('configuration')
        self.assertEqual(str(row.version), '4.32')

    def test_shacl_positive_negative(self):
        try:
            from pyshacl import validate
        except ImportError:
            self.skipTest('PySHACL unavailable')
        shapes = str(ROOT / 'shapes/stars4all-prototype.ttl')
        self.assertTrue(validate(self.graph, shacl_graph=shapes)[0])
        self.graph.remove((self.assertion, EX.confirmedSensor, P.sensor))
        self.assertFalse(validate(self.graph, shacl_graph=shapes)[0])
