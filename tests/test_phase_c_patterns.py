"""Synthetic observation and access patterns; no network requests."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, RDF
ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://example.org/oake/phase-c/')
B = Namespace('https://example.org/oake/phase-b/')
SOSA = Namespace('http://www.w3.org/ns/sosa/')

class PhaseCTests(unittest.TestCase):
    def setUp(self):
        self.g = Graph().parse(ROOT / 'examples/phase-c-observations.ttl')
        self.g.parse(ROOT / 'examples/phase-b-systems.ttl')

    def query(self, name, **bindings):
        return list(self.g.query((ROOT / 'queries' / f'phase-c-{name}.rq').read_text(encoding='utf-8'), initBindings=bindings))

    def test_context(self):
        rows = self.query('observation-context')
        self.assertEqual(len(rows), 2)
        row, = [r for r in rows if r.sensor == B.camera]
        self.assertEqual((row.target, row.site, row.agent, row.result), (EX.sky, B.site2, EX.operator, EX.image))

    def test_measurement_and_unknown_agent(self):
        row, = self.query('observation-context', sensor=B.photometer)
        self.assertEqual(str(row.value), '0.0002')
        self.assertIsNotNone(row.unit)
        self.assertIsNone(row.agent)

    def test_capability_is_not_observation(self):
        self.g.remove((EX.measurement, RDF.type, SOSA.Observation))
        self.assertEqual(self.query('observation-context', sensor=B.photometer), [])

    def test_access(self):
        row, = self.query('access', instrument=B.camera)
        self.assertEqual((row.dataset, row.service), (EX.dataset, EX.service))
        self.assertIsNotNone(row.conditions)
        self.assertEqual(self.query('access', instrument=B.photometer), [])

    def test_lineage(self):
        row, = self.query('lineage')
        self.assertEqual((row.derived, row.raw, row.observation, row.sensor), (EX.derivedImage, EX.image, EX.imageObservation, B.camera))
