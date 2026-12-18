"""Offline regression tests for the additive Allsky ecosystem graph."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, DCTERMS, OWL

ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://w3id.org/astrosemantics/oake/examples/allsky/')
TESS = Namespace('https://w3id.org/astrosemantics/oake/examples/tess/')
SCHEMA = Namespace('https://schema.org/')
SOSA = Namespace('http://www.w3.org/ns/sosa/')

class AllskyEcosystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = Graph().parse(ROOT / 'examples/allsky-ecosystem-pilot.ttl')
        cls.combined = Graph()
        for name in ('allsky-ecosystem-pilot', 'allsky-kersaint-plabennec', 'tess-stars1523'):
            cls.combined.parse(ROOT / 'examples' / (name + '.ttl'))

    def test_reference_urls(self):
        for s, p, url in [
            (EX['allsky-origin-article'], SCHEMA.url, 'https://www.thomasjacquin.com/all-sky-camera/'),
            (EX['allsky-source-code'], SCHEMA.codeRepository, 'https://github.com/AllskyTeam/allsky'),
            (EX['allsky-map'], SCHEMA.url, 'https://www.thomasjacquin.com/allsky-map/')]:
            self.assertIn((s, p, URIRef(url)), self.pilot)

    def test_roles_and_licence(self):
        self.assertIn((EX['allsky-project'], SCHEMA.founder, EX['thomas-jacquin']), self.pilot)
        self.assertIn((EX['allsky-upstream-software'], SCHEMA.maintainer, EX['allsky-team']), self.pilot)
        self.assertEqual(set(self.pilot.subjects(DCTERMS.license, None)), {EX['allsky-source-code']})

    def test_installed_software_link(self):
        rows = list(self.combined.query('''PREFIX ex: <https://w3id.org/astrosemantics/oake/examples/allsky/>
        PREFIX dct: <http://purl.org/dc/terms/>
        PREFIX schema: <https://schema.org/>
        SELECT DISTINCT ?repo WHERE {
           ex:allsky-config-2026-09-05 dct:hasPart/dct:relation ?software .
           ?code schema:targetProduct ?software ; schema:codeRepository ?repo .
        }'''))
        self.assertEqual([r.repo for r in rows], [URIRef('https://github.com/AllskyTeam/allsky')])

    def test_image_observation(self):
        obs = EX['allsky-observation-20260914T065056Z']
        self.assertIn((obs, RDF.type, SOSA.Observation), self.combined)
        for predicate, expected in (
            (SOSA.madeBySensor, 'zwo-asi678mc'),
            (SOSA.hasFeatureOfInterest, 'sky-observed-from-kergreach'),
            (SOSA.observedProperty, 'sky-appearance'),
            (SOSA.hasResult, 'allsky-image-20260914T065056Z'),
        ):
            with self.subTest(predicate=predicate):
                self.assertEqual(set(self.combined.objects(obs, predicate)), {EX[expected]})
        self.assertIn((EX['sky-appearance'], RDF.type, SOSA.Property), self.combined)

    def test_shared_location(self):
        rows = list(self.combined.query('''PREFIX a: <https://w3id.org/astrosemantics/oake/examples/allsky/>
        PREFIX t: <https://w3id.org/astrosemantics/oake/examples/tess/>
        PREFIX sosa: <http://www.w3.org/ns/sosa/>
        PREFIX dct: <http://purl.org/dc/terms/>
        SELECT DISTINCT ?place WHERE {
           a:allsky-kersaint-plabennec sosa:hasDeployment/dct:spatial ?place .
           t:stars1523 sosa:hasDeployment/dct:spatial ?place .
        }'''))
        self.assertEqual([r.place for r in rows], [URIRef('https://w3id.org/astrosemantics/oake/examples/place/kergreach-observing-place')])

    def test_no_new_tbox_terms(self):
        for typ in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
            self.assertFalse(list(self.pilot.subjects(RDF.type, typ)))
        self.assertFalse(list(self.pilot.triples((None, OWL.sameAs, None))))
        self.assertFalse(list(self.pilot.triples((EX['allsky-kersaint-plabennec'], None, None))))
