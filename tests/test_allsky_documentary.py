import os
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import DCTERMS
ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://w3id.org/astrosemantics/oake/examples/allsky/')
SOSA = Namespace('http://www.w3.org/ns/sosa/')
GEO = Namespace('http://www.opengis.net/ont/geosparql#')

def load():
    return Graph().parse(ROOT/'knowledge-graphs/allsky/kersaint-plabennec.ttl')

class DocumentaryTests(unittest.TestCase):
    def test_persistent_system(self):
        g = load()
        rows = list(g.query('SELECT ?deployment WHERE { ?system <http://www.w3.org/ns/sosa/hasDeployment> ?deployment . ?deployment <http://www.w3.org/ns/sosa/deployedSystem> ?system . }', initBindings={'system': EX['allsky-kersaint-plabennec']}))
        self.assertEqual({r.deployment for r in rows}, {EX['indoor-trials'], EX['window-trials'], EX['allsky-deployment-2026']})
    def test_colocation(self):
        g = load()
        rows = list(g.query('SELECT ?site WHERE { ?allsky <http://purl.org/dc/terms/spatial> ?site . ?tess <http://purl.org/dc/terms/spatial> ?site . }', initBindings={'allsky': EX['allsky-deployment-2026'], 'tess': Namespace('urn:oake:pilot:stars1523:').permanent}))
        self.assertEqual(len(rows), 1)
    @unittest.skipIf(os.environ.get('OAKE_SKIP_SHACL') == '1', 'Explicit local opt-out')
    def test_shacl_positive_and_negative(self):
        from pyshacl import validate
        g = load()
        shapes = Graph().parse(ROOT/'shapes/allsky-documentary.ttl')
        conforms, _, report = validate(g, shacl_graph=shapes, inference='none')
        self.assertTrue(conforms, report)
        g.add((EX.municipality, GEO.asWKT, Literal('test geometry')))
        self.assertFalse(validate(g, shacl_graph=shapes, inference='none')[0])
