"""Synthetic recognition history and conservative temporal/spatial join."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace
ROOT = Path(__file__).resolve().parents[1]
D = Namespace('https://example.org/oake/phase-d/')
B = Namespace('https://example.org/oake/phase-b/')
GEO = Namespace('http://www.opengis.net/ont/geosparql#')

class PhaseDTests(unittest.TestCase):
    def setUp(self):
        self.g = Graph().parse(ROOT / 'examples/phase-d-recognitions.ttl')
        self.g.parse(ROOT / 'examples/phase-b-systems.ttl')

    def query(self, name, **bindings):
        return list(self.g.query((ROOT / 'queries' / f'phase-d-{name}.rq').read_text(encoding='utf-8'), initBindings=bindings))

    def test_history(self):
        rows = {r.award: r for r in self.query('history', territory=D.territory)}
        self.assertEqual(set(rows), {D.award1, D.award2, D.undated})
        self.assertEqual(rows[D.award1].level, D.level1)
        self.assertEqual(rows[D.award2].level, D.level2)
        self.assertEqual(rows[D.award1].authority, D.authority)
        self.assertEqual(rows[D.award1].source, D.source)
        self.assertEqual(str(rows[D.award1].created), '2024')
        self.assertIsNone(rows[D.undated].start)

    def test_overlap(self):
        row, = self.query('overlap')
        self.assertEqual((row.system, row.deployment, row.award), (B.camera, B.deployment1, D.award1))

    def test_missing_containment(self):
        self.g.remove((B.site, GEO.sfWithin, D.territory))
        self.assertEqual(self.query('overlap'), [])

    def test_touching_intervals(self):
        self.g.add((B.site2, GEO.sfWithin, D.territory))
        self.assertEqual({(r.deployment, r.award) for r in self.query('overlap')}, {(B.deployment1, D.award1), (B.deployment2, D.award2)})
