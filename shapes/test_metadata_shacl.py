"""Validate OAKE's consolidated RDF metadata with SHACL."""
import tempfile
import unittest
from pathlib import Path
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import DCTERMS
from pyshacl import validate
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_distributions import build

OAKE = URIRef('https://w3id.org/astrosemantics/oake/')
SHAPES = ROOT / 'shapes' / 'oake-metadata-shapes.ttl'


class MetadataSHACLTests(unittest.TestCase):
    def setUp(self):
        with tempfile.TemporaryDirectory() as output:
            build(output)
            self.graph = Graph().parse(Path(output) / 'oake.ttl', format='turtle')

    def check(self):
        conforms, _, report = validate(self.graph, shacl_graph=str(SHAPES),
                                       inference='none', meta_shacl=True,
                                       do_owl_imports=False)
        return conforms, report

    def test_metadata_conforms(self):
        conforms, report = self.check()
        self.assertTrue(conforms, report)

    def test_missing_license_rejected(self):
        self.graph.remove((OAKE, DCTERMS.license, None))
        conforms, report = self.check()
        self.assertFalse(conforms, report)

    def test_missing_french_title_rejected(self):
        for title in list(self.graph.objects(OAKE, DCTERMS.title)):
            if title.language == 'fr':
                self.graph.remove((OAKE, DCTERMS.title, title))
        conforms, report = self.check()
        self.assertFalse(conforms, report)

    def test_literal_creator_rejected(self):
        self.graph.set((OAKE, DCTERMS.creator, Literal('Anonymous')))
        conforms, report = self.check()
        self.assertFalse(conforms, report)
