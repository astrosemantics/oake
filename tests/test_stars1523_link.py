import json
import unittest
from pathlib import Path
from rdflib import Graph, RDF, Literal
from scripts.stars1523_link import link, P
from scripts.stars4all_connector import build, EX, SOSA

ROOT = Path(__file__).resolve().parents[1]

class PilotLinkTests(unittest.TestCase):
    def setUp(self):
        self.pilot = Graph().parse(ROOT / 'examples/stars1523-real-pilot.ttl')

    def network(self, names):
        data = {'inventory': [{'name': n} for n in names], '1h': ['stars1523'], '24h': [], '7d': []}
        return build({k: (json.dumps(v).encode(), None) for k,v in data.items()})[0]

    def test_link(self):
        network = self.network(['stars1523', 'other'])
        before = set(network), set(self.pilot)
        merged, assertion = link(network, self.pilot)
        self.assertEqual(before, (set(network), set(self.pilot)))
        self.assertEqual(set(merged.subjects(RDF.type, SOSA.Sensor)), {P.sensor})
        self.assertEqual(merged.value(assertion, EX.confirmedSensor), P.sensor)
        self.assertEqual(len(list(merged.query('SELECT ?d WHERE { ?a <urn:oake:prototype:stars4all:confirmedSensor> ?s . ?d <http://www.w3.org/ns/sosa/deployedSystem> ?s }'))), 2)
        self.assertEqual(set(merged), set(link(network, self.pilot)[0]))

    def test_missing_duplicate_case(self):
        for names in ([], ['stars1523','stars1523'], ['Stars1523']):
            with self.assertRaises(ValueError): link(self.network(names), self.pilot)

    def test_shacl(self):
        try: from pyshacl import validate
        except ImportError: self.skipTest('PySHACL unavailable')
        merged, _ = link(self.network(['stars1523']), self.pilot)
        self.assertTrue(validate(merged, shacl_graph=str(ROOT / 'shapes/stars4all-prototype.ttl'))[0])
