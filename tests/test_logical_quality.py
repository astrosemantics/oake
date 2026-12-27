import sys
import unittest
from pathlib import Path
from rdflib import Graph, RDF, OWL, RDFS, URIRef
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_reasoned_core import check, NS
from build_distributions import CORE_MARKER


class LogicalQualityTests(unittest.TestCase):
    def test_external_declarations_reviewed(self):
        g = Graph().parse(data=(ROOT / 'ontology/oake.ttl').read_text(encoding='utf-8').split(CORE_MARKER)[0], format='turtle')
        expected = {
            ('http://www.w3.org/2004/02/skos/core#definition', OWL.AnnotationProperty),
            ('http://www.w3.org/2004/02/skos/core#Concept', OWL.Class),
            ('http://www.w3.org/2006/time#hasTime', OWL.ObjectProperty),
            ('http://www.w3.org/2006/time#Interval', OWL.Class),
            ('http://www.w3.org/ns/prov#Activity', OWL.Class),
            ('http://www.w3.org/ns/prov#Entity', OWL.Class),
            ('http://www.w3.org/ns/org#Organization', OWL.Class),
        }
        actual = {(str(s), o) for s, o in g.subject_objects(RDF.type) if not str(s).startswith(NS)}
        self.assertEqual(actual, expected)
        self.assertFalse(list(g.triples((None, OWL.imports, None))))

    def test_reasoned_class_retention(self):
        c = URIRef(NS + 'Example')
        core = Graph(); core.add((c, RDF.type, OWL.Class))
        with self.assertRaises(ValueError):
            check(core, Graph())
        self.assertEqual(check(core, core), 1)

    def test_bottom_entailments(self):
        c = URIRef(NS + 'Example')
        core = Graph(); core.add((c, RDF.type, OWL.Class))
        for triple in [(c, OWL.equivalentClass, OWL.Nothing), (OWL.Nothing, OWL.equivalentClass, c), (c, RDFS.subClassOf, OWL.Nothing)]:
            reasoned = Graph(); reasoned += core; reasoned.add(triple)
            with self.assertRaises(ValueError):
                check(core, reasoned)
