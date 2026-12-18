"""Offline regression checks for the additive TESS catalogue pilot."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, SKOS, DCTERMS, OWL

ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://w3id.org/astrosemantics/oake/examples/tess/')
SAREF = Namespace('https://saref.etsi.org/core/')
S4 = Namespace('https://saref.etsi.org/saref4envi/')
SOSA = Namespace('http://www.w3.org/ns/sosa/')
DCAT = Namespace('http://www.w3.org/ns/dcat#')

class TessEcosystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilot = Graph().parse(ROOT / 'examples/tess-ecosystem-pilot.ttl')
        cls.combined = Graph().parse(ROOT / 'examples/tess-ecosystem-pilot.ttl')
        cls.combined.parse(ROOT / 'examples/tess-stars1523.ttl')

    def test_measurement_provenance(self):
        prov = Namespace('http://www.w3.org/ns/prov#')
        qudt = Namespace('http://qudt.org/schema/qudt/')
        results = set()
        for suffix in ('mag', 'tamb', 'tsky'):
            obs = EX['obs-stars1523-20260913T000132-' + suffix]
            with self.subTest(measurement=suffix):
                self.assertIn((obs, RDF.type, prov.Activity), self.combined)
                result = self.combined.value(obs, SOSA.hasResult, any=False)
                self.assertIsNotNone(result)
                self.assertIn((result, RDF.type, qudt.QuantityValue), self.combined)
                self.assertIn((result, RDF.type, prov.Entity), self.combined)
                self.assertEqual(set(self.combined.objects(result, prov.wasGeneratedBy)), {obs})
                results.add(result)
        self.assertEqual(len(results), 3)

    def test_csv_record_provenance(self):
        from decimal import Decimal
        prov = Namespace('http://www.w3.org/ns/prov#')
        qudt = Namespace('http://qudt.org/schema/qudt/')
        g = self.combined
        record = EX['stars1523-rdf-record-20260913T000132']
        row = g.value(record, prov.wasDerivedFrom, any=False)
        self.assertIsNotNone(row)
        source = g.value(row, DCTERMS.isPartOf, any=False)
        self.assertIsNotNone(source)
        self.assertEqual(str(g.value(source, DCTERMS.identifier, any=False)),
                         'sha256:3ccecd642763408b0099189948618e04ec51b24baa9f8aefe6639aa411e31b74')
        self.assertEqual(str(g.value(row, DCTERMS.identifier, any=False)), 'row=141')
        line = str(g.value(row, prov.value, any=False))
        self.assertEqual(line, '2026-09-13 00:01:32,21.05,15.33,-1.35')
        stamp, *values = line.split(',')
        observations = [EX['obs-stars1523-20260913T000132-' + key]
                        for key in ('mag', 'tamb', 'tsky')]
        self.assertEqual(set(g.objects(record, DCTERMS.references)), set(observations))
        for obs, value in zip(observations, values):
            result = g.value(obs, SOSA.hasResult, any=False)
            self.assertIsNotNone(result)
            self.assertEqual(g.value(result, qudt.value, any=False).toPython(), Decimal(value))
            self.assertEqual(str(g.value(obs, SOSA.resultTime, any=False)), stamp.replace(' ', 'T'))
            for node in (obs, result):
                self.assertNotIn((node, prov.wasDerivedFrom, row), g)

    def test_four_models(self):
        for model in ('w','p','tas','c4'):
            self.assertIn((EX['tess-model-'+model], RDF.type, SAREF.DeviceKind), self.pilot)
        self.assertIn((EX['tess-model-tas'], DCTERMS.relation, S4.TESS), self.pilot)

    def test_device_kind_path(self):
        rows = list(self.combined.query('''PREFIX saref: <https://saref.etsi.org/core/>
        PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
        PREFIX ex: <https://w3id.org/astrosemantics/oake/examples/tess/>
        SELECT DISTINCT ?kind WHERE { ex:stars1523 saref:hasDeviceKind ?kind .
            ?kind skos:broader+ <https://saref.etsi.org/saref4envi/TESS> . }'''))
        self.assertEqual([r.kind for r in rows], [EX['tess-model-w']])
        self.assertIn((EX.stars1523, RDF.type, SOSA.Sensor), self.combined)

    def test_revisions(self):
        self.assertEqual(set(self.pilot.subjects(DCTERMS.isVersionOf, EX['tess-model-c4'])),
                         {EX['tess-model-c4-first'], EX['tess-model-c4-second']})
        self.assertFalse(list(self.combined.objects(EX.stars1523, SAREF.hasVersion)))
        self.assertFalse(list(self.combined.objects(EX.stars1523, SAREF.hasRevisionNumber)))

    def test_project_catalogue(self):
        project = URIRef('https://doi.org/10.3030/688135')
        self.assertIn((EX['tess-network'], DCTERMS.relation, project), self.pilot)
        self.assertIn((EX['stars4all-zenodo'], DCAT.landingPage, URIRef('https://zenodo.org/communities/stars4all/records')), self.pilot)
        self.assertNotEqual(EX['stars4all-foundation'], project)

    def test_no_new_tbox_terms(self):
        for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
            self.assertFalse(list(self.pilot.subjects(RDF.type, t)))
