"""Check the canonical source and generated logical projection."""
import tempfile
import unittest
from pathlib import Path
import sys
from rdflib import Graph, RDF, OWL, URIRef, DCTERMS, RDFS
from rdflib.compare import isomorphic
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_distributions import build, CORE_MARKER
OAKE = URIRef('https://w3id.org/astrosemantics/oake/')

class MetadataArchitectureTests(unittest.TestCase):
    def test_canonical_source(self):
        source = Graph().parse(ROOT / 'ontology/oake.ttl')
        published = Graph().parse(ROOT / 'dist/oake.ttl')
        self.assertEqual(set(source.subjects(RDF.type, OWL.Ontology)), {OAKE})
        self.assertTrue(isomorphic(source, published))
        self.assertTrue(list(source.objects(OAKE, DCTERMS.license)))
        self.assertFalse((OAKE, RDFS.seeAlso, URIRef('https://github.com/astrosemantics/oake/blob/main/ontology/metadata/oake-metadata.ttl')) in source)
        for path in ('ontology/core/oake.ttl', 'ontology/metadata/oake-metadata.ttl'):
            self.assertFalse((ROOT / path).exists())

    def test_generated_projection(self):
        text = (ROOT / 'ontology/oake.ttl').read_text(encoding='utf-8')
        expected = Graph().parse(data=text.split(CORE_MARKER)[0], format='turtle')
        with tempfile.TemporaryDirectory() as output:
            build(output)
            actual = Graph().parse(Path(output) / 'oake-core.ttl')
            self.assertTrue(isomorphic(expected, actual))
            self.assertFalse(list(actual.objects(OAKE, DCTERMS.license)))
