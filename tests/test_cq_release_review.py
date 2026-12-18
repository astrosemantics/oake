"""Selected CQ acceptance checks. Offline, non-normative pilot evidence."""
import unittest
from pathlib import Path
from decimal import Decimal
from rdflib import Dataset, Graph, Namespace, Literal, RDF, RDFS, OWL, URIRef
from rdflib.namespace import XSD

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / 'examples'
T = Namespace('https://w3id.org/astrosemantics/oake/examples/tess/')
P = Namespace('https://w3id.org/astrosemantics/oake/examples/place/')
O = Namespace('https://w3id.org/astrosemantics/oake/')
SOSA = Namespace('http://www.w3.org/ns/sosa/')
PREFIX = '''PREFIX sosa: <http://www.w3.org/ns/sosa/>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX qudt: <http://qudt.org/schema/qudt/>
PREFIX t: <https://w3id.org/astrosemantics/oake/examples/tess/>
PREFIX a: <https://w3id.org/astrosemantics/oake/examples/allsky/>
PREFIX s4: <https://saref.etsi.org/saref4envi/>
'''

class CQReleaseReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tess = Graph().parse(E / 'tess-stars1523.ttl')
        cls.schema = Graph().parse(ROOT / 'ontology/core/oake.ttl')

    def test_cq5_explicit_target(self):
        q = PREFIX + 'SELECT ?target WHERE { ?obs sosa:hasFeatureOfInterest ?target }'
        targets = {
            'mag': T['sky-at-kergreach'],
            'tsky': T['sky-at-kergreach'],
            'tamb': T['ambient-air-at-kergreach'],
        }
        for suffix, target in targets.items():
            with self.subTest(measurement=suffix):
                obs = T['obs-stars1523-20260913T000132-' + suffix]
                rows = self.tess.query(q, initBindings={'obs': obs})
                self.assertEqual([row.target for row in rows], [target])
                self.assertIn((target, RDF.type, SOSA.FeatureOfInterest), self.tess)

        # A missing explicit target must still yield no answer.
        partial = Graph()
        partial += self.tess
        mag = T['obs-stars1523-20260913T000132-mag']
        partial.remove((mag, SOSA.hasFeatureOfInterest, None))
        self.assertFalse(list(partial.query(q, initBindings={'obs': mag})))

    def test_cq6_9_10_22_23_observation(self):
        q = PREFIX + '''SELECT ?sensor ?when ?value ?unit WHERE {
            ?obs a sosa:Observation ; sosa:madeBySensor ?sensor ;
              sosa:resultTime ?when ; sosa:hasResult ?r .
            ?r qudt:value ?value ; qudt:hasUnit ?unit . }'''
        rows = list(self.tess.query(q, initBindings={'obs':T['obs-stars1523-20260913T000132-mag']}))
        self.assertEqual(len(rows), 1)
        sensor, when, value, unit = rows[0]
        self.assertEqual(sensor, T.stars1523)
        self.assertEqual(when, Literal('2026-09-13T00:01:32', datatype=XSD.dateTime))
        self.assertIsNone(when.toPython().tzinfo)
        self.assertEqual(value.toPython(), Decimal('21.05'))
        self.assertEqual(unit, T['MAG-PER-ARCSEC2'])
        self.assertFalse(list(self.tess.query(q, initBindings={'obs':T['unknown-observation']})))

    def test_named_graph_join_cq13_30_32(self):
        ds = Dataset()
        g1 = URIRef('urn:oake:pilot:allsky')
        g2 = URIRef('urn:oake:pilot:tess')
        ds.graph(g1).parse(E / 'allsky-kersaint-plabennec.ttl')
        ds.graph(g2).parse(E / 'tess-stars1523.ttl')
        q = PREFIX + '''SELECT DISTINCT ?site WHERE {
           GRAPH <urn:oake:pilot:allsky> { a:allsky-kersaint-plabennec sosa:hasDeployment/dct:spatial ?site }
           GRAPH <urn:oake:pilot:tess> { t:stars1523 sosa:hasDeployment/dct:spatial ?site }
        }'''
        self.assertEqual([r.site for r in ds.query(q)], [P['kergreach-observing-place']])
        ds.graph(g2).remove((None, Namespace('http://purl.org/dc/terms/').spatial, None))
        self.assertEqual(list(ds.query(q)), [])

    def test_local_schema_structure(self):
        # A limited RDF structural check, NOT an OWL 2 DL profile validator.
        classes = set(self.schema.subjects(RDF.type, OWL.Class))
        props = set(self.schema.subjects(RDF.type, OWL.ObjectProperty))
        self.assertFalse(classes & props)
        for p in (RDFS.domain, RDFS.range, RDFS.subPropertyOf):
            for s, o in self.schema.subject_objects(p):
                self.assertIn(s, props)
                self.assertIsInstance(o, URIRef)
        for c, parent in self.schema.subject_objects(RDFS.subClassOf):
            self.assertIn(c, classes)
            self.assertIsInstance(parent, URIRef)
        self.assertFalse(list(self.schema.subjects(RDF.type, OWL.Restriction)))
        self.assertFalse(list(self.schema.triples((None, OWL.imports, None))))
