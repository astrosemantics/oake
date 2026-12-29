import unittest
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import DCTERMS
ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://w3id.org/astrosemantics/oake/examples/'
SKY = Namespace(BASE+'allsky/')
PLACE = Namespace(BASE+'place/')
GEO = Namespace('http://www.opengis.net/ont/geosparql#')
SOSA = Namespace('http://www.w3.org/ns/sosa/')
class ObservingSitePrivacy(unittest.TestCase):
    def test_public_site_and_chronology(self):
        g = Graph()
        for path in ('examples/allsky-kersaint-plabennec.ttl', 'examples/tess-stars1523.ttl', 'knowledge-graphs/allsky/kersaint-plabennec.ttl'):
            g.parse(ROOT/path)
        site = PLACE['kergreach-observing-place']
        self.assertEqual(set(g.objects(site,DCTERMS.spatial)), {SKY.municipality})
        for predicate in (GEO.hasGeometry,GEO.asWKT):
            self.assertFalse(list(g.triples((None,predicate,None))))
        deployment = SKY['allsky-deployment-2026']
        self.assertFalse(list(g.objects(deployment,SOSA.startTime)))
        self.assertEqual(set(g.objects(deployment,DCTERMS.temporal)), {Literal('Late September 2026 (approximate)')})
        rows = list(g.query('SELECT DISTINCT ?deployment WHERE { ?deployment <http://purl.org/dc/terms/spatial> ?site . }', initBindings={'site':site}))
        self.assertIn((deployment,), [tuple(r) for r in rows])
        self.assertIn((Namespace('urn:oake:pilot:stars1523:').permanent,), [tuple(r) for r in rows])
