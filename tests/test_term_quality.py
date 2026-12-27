"""Offline checks for OAKE-owned named terms (not imported vocabulary terms)."""
import unicodedata
import unittest
from pathlib import Path
from rdflib import Graph, Literal, OWL, RDF, RDFS, SKOS, URIRef

ROOT = Path(__file__).resolve().parents[1]
BASE = URIRef('https://w3id.org/astrosemantics/oake/')
LANGUAGES = {'en', 'fr', 'es', 'ar', 'zh-hans', 'ru', 'de', 'it', 'pt', 'ja', 'hi'}

class TermQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph().parse(ROOT / 'ontology/oake.ttl', format='turtle')
        cls.terms = {s for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)
                     for s in cls.graph.subjects(RDF.type, kind)
                     if isinstance(s, URIRef) and str(s).startswith(str(BASE)) and s != BASE}

    def test_term_definitions_and_labels(self):
        self.assertTrue(self.terms)
        for term in sorted(self.terms):
            for predicate in (RDFS.label, SKOS.definition):
                with self.subTest(term=term, predicate=predicate):
                    values = list(self.graph.objects(term, predicate))
                    self.assertTrue(all(isinstance(v, Literal) and v.language and str(v).strip() for v in values))
                    self.assertEqual(sorted(v.language.lower() for v in values), sorted(LANGUAGES))

    def test_unique_primary_labels_per_language(self):
        seen = {}
        for term in sorted(self.terms):
            for label in self.graph.objects(term, RDFS.label):
                key = (label.language.lower(), unicodedata.normalize('NFKC', ' '.join(str(label).split())).casefold())
                self.assertFalse(key in seen, f'{term} duplicates {seen.get(key)}: {label}')
                seen[key] = term

    def test_term_ownership(self):
        for term in self.terms:
            self.assertIn((term, RDFS.isDefinedBy, BASE), self.graph)
