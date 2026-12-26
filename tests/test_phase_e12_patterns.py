"""Synthetic targeted scenarios, not full CQ acceptance."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
ROOT=Path(__file__).resolve().parents[1]
A,B,C,D,E=[Namespace('https://example.org/oake/phase-'+s+'/') for s in ('a','b','c','d','e12')]
class PhaseE12Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=Graph()
        for name in ('phase-a-activities','phase-b-systems','phase-c-observations','phase-d-recognitions','phase-e12-evidence'):
            cls.g.parse(ROOT/'examples'/(name+'.ttl'))
    def q(self,n,**bindings):
        return list(self.g.query((ROOT/'queries'/f'phase-e12-cq{n}.rq').read_text(),initBindings=bindings))
    def test_cq1(self):
        self.assertEqual(self.q(1,activity=A.session),[(A.observer,E.source)])
        self.assertFalse(self.q(1,activity=A.unknownSession))
    def test_cq2(self):
        self.assertEqual(self.q(2,activity=A.session),[(A.site,E.source)])
        self.assertFalse(self.q(2,activity=A.unknownSession))
    def test_cq7(self):
        self.assertEqual(self.q(7,observation=C.imageObservation),[(B.site2,)])
        self.assertFalse(self.q(7,observation=C.measurement))
    def test_cq8(self):
        self.assertEqual(self.q(8,observation=C.imageObservation),[(C.operator,E.source)])
        self.assertFalse(self.q(8,observation=C.measurement))
    def test_cq9(self):
        row,=self.q(9,observation=C.imageObservation)
        self.assertNotEqual(str(row.phenomenon),str(row.result))
        self.assertFalse(self.q(9,observation=C.measurement))
    def test_cq15(self):
        self.assertEqual(self.q(15,instrument=B.camera),[(C.appearance,E.source)])
        self.assertFalse(self.q(15,instrument=B.photometer))
    def test_cq16(self):
        self.assertEqual(self.q(16,organisation=E.club),[(E.clubType,E.types)])
        self.assertFalse(self.q(16,organisation=E.unrelated))
    def test_cq17(self):
        self.assertEqual(self.q(17,organisation=E.club),[(E.activity,E.source)])
        self.assertFalse(self.q(17,organisation=E.unrelated))
    def test_cq38(self):
        row,=self.q(38,instrument=B.camera)
        self.assertEqual((row.dataset,str(row.url),str(row.endpoint),str(row.conditions)),(C.dataset,'https://example.invalid/images','https://example.invalid/api','Synthetic example; no live access'))
        self.assertFalse(self.q(38,instrument=B.photometer))
    def test_cq46(self):
        rows=self.q(46)
        self.assertEqual({(r.type,r.authority,str(r.role).rsplit('/',1)[-1]) for r in rows},{(D.type,D.authority,'administeredBy'),(D.type,D.authority,'awardingOrganisation')})
    def test_cq49(self):
        for record in (D.programme,D.award1,D.award2):
            row,=self.q(49,record=record)
            self.assertEqual(row.source,D.source)
            self.assertEqual(row.retrieved.toPython().isoformat(),'2026-02-02T00:00:00+00:00')
        self.assertFalse(self.q(49,record=E.unrelated))
