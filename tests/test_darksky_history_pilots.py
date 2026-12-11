from pathlib import Path
import unittest
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, DCTERMS, PROV
ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://example.org/oake/darksky-pilot/')
O = Namespace('https://w3id.org/astrosemantics/oake/')
S = Namespace('https://schema.org/')
P = '''PREFIX ex: <https://example.org/oake/darksky-pilot/>
PREFIX oake: <https://w3id.org/astrosemantics/oake/>
PREFIX schema: <https://schema.org/>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
'''
class DarkSkyHistoryPilots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.b=[Graph().parse(ROOT/'examples'/f'darksky-history-{name}-pilot.ttl',format='turtle') for name in ('oake','external')]
    def test_municipal_history_and_rating(self):
        a=self.a.query(P+'SELECT ?place ?edition ?n WHERE {?r oake:recognitionRecipient ?place; dcterms:references ?edition; oake:recognitionLevel/skos:notation ?n}')
        b=self.b.query(P+'SELECT ?place ?edition ?n WHERE {?r schema:about ?c; dcterms:references ?edition. ?c a schema:Certification; schema:about ?place; schema:certificationRating/schema:ratingValue ?n}')
        norm=lambda rows:{(str(p),str(e),int(n)) for p,e,n in rows}
        expected={(str(E[p]),str(E['edition-'+e]),n) for p,e,n in [('salperwick','2017',2),('salperwick','2024-2025',4),('roquesteron','2019-2020',3),('roquesteron','2024-2025',4),('lanester','2017',1)]}
        self.assertEqual(norm(a),expected); self.assertEqual(norm(b),expected)
    def test_territorial_distinction_is_not_certification(self):
        self.assertTrue(bool(self.a.query(P+'ASK {?r oake:recognitionRecipient ex:prealpes; oake:recognitionType ex:tvve}')))
        self.assertTrue(bool(self.b.query(P+'ASK {?r dcterms:subject ex:prealpes; dcterms:type ex:tvve}')))
        self.assertFalse(bool(self.b.query(P+'ASK {?c a schema:Certification; schema:about ex:prealpes}')))
    def test_loss_report(self):
        for g in (self.a,self.b):
            self.assertTrue(bool(g.query(P+'ASK {?r dcterms:subject ex:lanester; dcterms:type ex:delabelled; dcterms:references ex:edition-2024-2025; prov:wasDerivedFrom ?source. ?source dcterms:isPartOf ?pdf. ?pdf dcterms:issued "2025-09-30"^^<http://www.w3.org/2001/XMLSchema#date>}')))
    def test_extent_history(self):
        for g in (self.a,self.b):
            rows=g.query(P+'SELECT ?y ?n WHERE {?r prov:specializationOf ex:alpes-azur-mercantour; dcterms:temporal ?y; schema:additionalProperty ?p. ?p schema:name "Certified area"; schema:value ?n}')
            self.assertEqual({(str(y),int(n)) for y,n in rows},{('2019',2300),('2026',3700)})
            self.assertIn((E['reserve-extent-2026'],PROV.wasRevisionOf,E['reserve-extent-2019']),g)
    def test_provenance(self):
        for g in (self.a,self.b):
            records=list(g.subjects(PROV.wasGeneratedBy,E.review))
            self.assertEqual(len(set(records)),11)
            for r in records:self.assertTrue(any(g.objects(r,PROV.wasDerivedFrom)))
    def test_no_invented_dates_or_status(self):
        for g in (self.a,self.b):
            for predicate in (O.validDuring,S.validFrom,S.expires,S.certificationStatus,O.awardActivity):
                self.assertFalse(any(g.triples((None,predicate,None))))
    def test_no_new_oake_terms_in_external_graph(self):
        self.assertFalse(any(str(t).startswith(str(O)) for triple in self.b for t in triple))
    def test_no_production_oake_term_declarations(self):
        from rdflib.namespace import OWL
        for g in (self.a,self.b):
            for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
                self.assertFalse(any(g.subjects(RDF.type,kind)))
if __name__=='__main__':unittest.main()
