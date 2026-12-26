"""Synthetic CQ scenarios; no real-world or normative validation."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, Literal, XSD
ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://example.org/oake/phase-e11/')
B = Namespace('https://example.org/oake/phase-b/')
D = Namespace('https://example.org/oake/phase-d/')
class PhaseE11Tests(unittest.TestCase):
    def setUp(self):
        self.g = Graph()
        for f in ('phase-b-systems','phase-d-recognitions','phase-e11-ecosystem'):
            self.g.parse(ROOT / 'examples' / (f+'.ttl'))
    def q(self,n,**bindings):
        return list(self.g.query((ROOT/'queries'/f'phase-e11-cq{n}.rq').read_text(encoding='utf-8'),initBindings=bindings))
    def test_cq12(self):
        row, = self.q(12,instrument=B.camera)
        self.assertEqual((row.agent,row.period,row.source),(E.club,B.period1,E.source))
        self.assertFalse(self.q(12,instrument=B.photometer))
    def test_cq14(self):
        for date,status in [('2025-06-15',E.running),('2025-07-15',E.offline)]:
            row, = self.q(14,instrument=B.camera,asOf=Literal(date+'T00:00:00Z',datatype=XSD.dateTime))
            self.assertEqual(row.status,status)
        self.assertFalse(self.q(14,instrument=B.photometer,asOf=Literal('2025-07-15T00:00:00Z',datatype=XSD.dateTime)))
    def test_cq18(self):
        row, = self.q(18,organisation=E.club)
        self.assertEqual(row.site,E.office)
        self.assertTrue(str(row.kind).endswith('hasSite'))
    def test_cq20(self):
        self.assertEqual({r.resource for r in self.q(20,organisation=E.club)},{B.camera,E.facility})
        self.assertFalse(self.q(20,organisation=E.other))
    def test_cq27(self):
        row, = self.q(27,award=D.award1)
        self.assertEqual((row.criterion,row.source),(E.criterion,E.source))
    def test_cq29(self):
        row, = self.q(29,place=E.office)
        self.assertEqual(row.organisation,E.club)
    def test_cq33(self):
        entities={r.entity for r in self.q(33,territory=D.territory)}
        self.assertTrue({E.club,E.office,E.facility,B.camera,B.photometer,E.network,E.learning} <= entities)
        self.assertNotIn(E.other,entities)
