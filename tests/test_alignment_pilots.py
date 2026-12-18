"""Offline, non-normative integration smoke tests for OAKE pilot graphs."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, OWL, RDF

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

PREFIX = 'PREFIX sosa: <http://www.w3.org/ns/sosa/>\nPREFIX dcterms: <http://purl.org/dc/terms/>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nPREFIX skos: <http://www.w3.org/2004/02/skos/core#>\nPREFIX ex: <https://w3id.org/astrosemantics/oake/examples/alignment/>\nPREFIX tess: <https://w3id.org/astrosemantics/oake/examples/tess/>\nPREFIX all: <https://w3id.org/astrosemantics/oake/examples/allsky/>\n'
CHECKS = {'Professional system and catalogue cross-references': 'ASK { ex:green-bank-site sosa:hosts '
                                                       '?system . ?system a sosa:System ; '
                                                       'rdfs:seeAlso ?a, ?b . '
                                                       'FILTER(STRSTARTS(STR(?a), '
                                                       '"https://www.ivoa.net/rdf/obsfacility#") '
                                                       '&& STRSTARTS(STR(?b), '
                                                       '"https://www.ivoa.net/rdf/instrument#")) }',
 'Two pilot deployments at the same observing place': 'ASK { ?d1 a sosa:Deployment ; '
                                                      'sosa:deployedSystem '
                                                      'all:allsky-kersaint-plabennec ; '
                                                      'dcterms:spatial ?p . ?d2 a sosa:Deployment '
                                                      '; sosa:deployedSystem tess:stars1523 ; '
                                                      'dcterms:spatial ?p . }',
 'TESS-W photometric observation classified by UCD': 'ASK { ?obs sosa:madeBySensor tess:stars1523 '
                                                     '; dcterms:subject ?code . ?code '
                                                     'skos:notation "phot.mag.sb" . }',
 'TESS-W ambient air observation classified by WMO': 'ASK { ?obs sosa:madeBySensor tess:stars1523 '
                                                     '; sosa:observedProperty ?p . ?p '
                                                     'dcterms:subject '
                                                     '<http://codes.wmo.int/wmdr/ObservedVariableAtmosphere/12166> '
                                                     '. }',
 'Sky temperature is not classified as air temperature': 'ASK { FILTER NOT EXISTS { '
                                                         'tess:sky-at-kergreach-temperature '
                                                         'dcterms:subject '
                                                         '<http://codes.wmo.int/wmdr/ObservedVariableAtmosphere/12166> '
                                                         '} }'}
WMO_PREFIX = 'PREFIX sosa: <http://www.w3.org/ns/sosa/>\nPREFIX dcterms: <http://purl.org/dc/terms/>\nPREFIX ex: <https://example.org/oake-demo/>\n'
WMO_QUERIES = ['ASK { ?o a sosa:Observation ; sosa:hasFeatureOfInterest ?f ; sosa:observedProperty ?p ; '
 'sosa:hasResult ?r . ?r dcterms:subject <http://codes.wmo.int/bufr4/codeflag/0-20-063/82> . '
 'FILTER(?f != ?p && ?p != ?r && ?f != ?r) }',
 'ASK { FILTER NOT EXISTS { ?o sosa:observedProperty '
 '<http://codes.wmo.int/bufr4/codeflag/0-20-063/82> } }']

class AlignmentPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.overlay = Graph().parse(EXAMPLES / "obsf-obsi-sosa-pilot.ttl", format="turtle")
        cls.graph = Graph()
        for name in ("allsky-kersaint-plabennec.ttl", "tess-stars1523.ttl"):
            cls.graph.parse(EXAMPLES / name, format="turtle")
        cls.graph += cls.overlay
        cls.wmo = Graph().parse(EXAMPLES / "wmo-phenomenon-pilot.ttl", format="turtle")

    def test_no_identity_assertions_in_pilots(self):
        for graph in (self.overlay, self.wmo):
            self.assertFalse(any(graph.triples((None, OWL.sameAs, None))))

    def test_alignment_queries(self):
        for label, query in CHECKS.items():
            with self.subTest(check=label):
                self.assertTrue(bool(self.graph.query(PREFIX + query)))

    def test_wmo_classification_model(self):
        ex = Namespace("https://example.org/oake-demo/")
        sosa = Namespace("http://www.w3.org/ns/sosa/")
        prov = Namespace("http://www.w3.org/ns/prov#")
        self.assertIn((ex.demoObservation, sosa.observedProperty, ex.phenomenonType), self.wmo)
        self.assertIn((ex.phenomenonType, RDF.type, sosa.Property), self.wmo)
        self.assertIn((ex.demoObservation, sosa.hasResult, ex.demoClassification), self.wmo)
        self.assertIn((ex.demoClassification, RDF.type, prov.Entity), self.wmo)
        for legacy in (sosa.ObservableProperty, sosa.Result):
            self.assertFalse(any(self.wmo.subjects(RDF.type, legacy)))

    def test_wmo_queries(self):
        for index, query in enumerate(WMO_QUERIES, start=1):
            with self.subTest(check=index):
                self.assertTrue(bool(self.wmo.query(WMO_PREFIX + query)))
