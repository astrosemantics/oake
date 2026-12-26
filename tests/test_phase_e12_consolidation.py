"""Synthetic consolidation checks; no full CQ acceptance claim."""
from test_phase_e12_patterns import ROOT, B,C,D,E
from rdflib import Graph, Namespace
import unittest
class ConsolidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=Graph()
        for name in ('phase-a-activities','phase-b-systems','phase-c-observations','phase-d-recognitions','phase-e12-evidence','phase-e12-consolidation'):
            cls.g.parse(ROOT/'examples'/(name+'.ttl'))
    def q(self,name,**bindings):
        return list(self.g.query((ROOT/'queries'/name).read_text(),initBindings=bindings))
    def test_cq8_owner_not_responsible(self):
        self.assertEqual(self.q('phase-e12-cq8.rq',observation=C.imageObservation),[(C.operator,E.source)])
    def test_cq19(self):
        self.assertEqual(self.q('phase-e12-cq19.rq',organisation=E.club),[(E.partner,Namespace('http://www.w3.org/ns/org#').linkedTo,E.source)])
        self.assertFalse(self.q('phase-e12-cq19.rq',organisation=E.partner))
    def test_cq28(self):
        self.assertEqual(self.q('phase-e12-cq28.rq',organisation=E.club),[(B.camera,Namespace('https://schema.org/').owns,E.source)])
        self.assertFalse(self.q('phase-e12-cq28.rq',organisation=E.partner))
    def test_cq36(self):
        rows=self.q('phase-b-history.rq',system=B.camera)
        self.assertEqual({(r.platform,r.site,str(r.start),str(r.end)) for r in rows},{(B.platform,B.site,'2025-01-01T00:00:00Z','2026-01-01T00:00:00Z'),(B.platform,B.site2,'2026-01-01T00:00:00Z','2027-01-01T00:00:00Z'),(E.platform2,B.site2,'2027-01-01T00:00:00Z','2028-01-01T00:00:00Z')})
    def test_cq39(self):
        row,=self.q('phase-e12-cq39.rq',statement=E.statement)
        self.assertEqual((row.source,row.updated.toPython().day,row.ingested.toPython().day),(E.source,2,3))
        row,=self.q('phase-e12-cq39.rq',statement=E.locationClaim)
        self.assertIsNone(row.updated); self.assertIsNone(row.ingested)
    def test_cq46(self):
        rows=self.q('phase-e12-cq46.rq')
        self.assertEqual({(r.authority,str(r.role).rsplit('/',1)[-1]) for r in rows if r.type==E.type},{(E.club,'administeredBy'),(E.partner,'awardingOrganisation')})
