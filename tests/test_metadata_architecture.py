"""Regression checks for the current split-source publication contract."""
import unittest
from pathlib import Path
from rdflib import Graph, RDF, OWL, URIRef, DCTERMS
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[1]
OAKE = URIRef('https://w3id.org/astrosemantics/oake/')

class MetadataArchitectureTests(unittest.TestCase):
    def test_publication_contains_companion_metadata(self):
        core = Graph().parse(ROOT / 'ontology/core/oake.ttl', format='turtle')
        meta = Graph().parse(ROOT / 'ontology/metadata/oake-metadata.ttl', format='turtle')
        published = Graph().parse(ROOT / 'dist/oake.ttl', format='turtle')
        self.assertEqual(set(published.subjects(RDF.type, OWL.Ontology)), {OAKE})
        self.assertTrue(isomorphic(core + meta, published))
        self.assertTrue(list(meta.objects(OAKE, DCTERMS.license)))
        self.assertTrue(list(published.objects(OAKE, DCTERMS.license)))
        self.assertFalse(list(meta.subjects(RDF.type, OWL.Ontology)))
