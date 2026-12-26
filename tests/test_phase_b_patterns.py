"""Synthetic configuration and deployment integration tests."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, Literal, XSD
ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://example.org/oake/phase-b/')

class PhaseBTests(unittest.TestCase):
    def setUp(self):
        self.g = Graph().parse(ROOT / 'examples/phase-b-systems.ttl')

    def query(self, name, **bindings):
        return list(self.g.query((ROOT / 'queries' / f'phase-b-{name}.rq').read_text(encoding='utf-8'), initBindings=bindings))

    def test_history(self):
        rows = self.query('history')
        self.assertEqual(len(rows), 3)
        self.assertEqual({r.site for r in rows if r.system == EX.camera}, {EX.site, EX.site2})

    def test_unknown_end(self):
        row, = [r for r in self.query('history') if r.system == EX.photometer]
        self.assertIsNone(row.end)

    def test_configuration_boundary(self):
        for date, lens, product in [('2025-12-31T23:59:59Z', EX.lens1, EX.allsky), ('2026-01-01T00:00:00Z', EX.lens2, EX.indi)]:
            row, = self.query('configuration', date=Literal(date, datatype=XSD.dateTime))
            self.assertEqual((row.system, row.lens, row.product), (EX.camera, lens, product))

    def test_no_inferred_future_configuration(self):
        self.assertEqual(self.query('configuration', date=Literal('2027-01-01T00:00:00Z', datatype=XSD.dateTime)), [])
