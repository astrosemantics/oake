"""Offline PROV-O profile checks on the combined Allsky and TESS-W examples."""
import unittest
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, SH
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parents[1]
P = Namespace("http://www.w3.org/ns/prov#")
A = Namespace("https://w3id.org/astrosemantics/oake/examples/allsky/")
T = Namespace("https://w3id.org/astrosemantics/oake/examples/tess/")
IMAGE = A["allsky-image-20260914T065056Z"]
ACQ = A["allsky-observation-20260914T065056Z"]
DELTA = T["temperature-difference-20260913T000132"]
CALC = T["subtract-temperatures-20260913T000132"]


class ProvenanceProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph().parse(ROOT / "shapes/provenance-pilot.ttl")
        cls.source = Graph()
        for name in ("allsky-kersaint-plabennec", "tess-stars1523", "tess-temperature-difference"):
            cls.source.parse(ROOT / "examples" / (name + ".ttl"))

    def test_examples(self):
        ok, _, details = validate(self.source, shacl_graph=self.shapes, meta_shacl=True)
        self.assertTrue(ok, details)

    def test_broken_links(self):
        record = T["stars1523-rdf-record-20260913T000132"]
        export = T["stars1523-csv-export-20260913"]
        mag = T["obs-stars1523-20260913T000132-mag"]
        for subject, predicate, replacement, focus, component in (
            (IMAGE, P.wasGeneratedBy, None, ACQ, SH.EqualsConstraintComponent),
            (IMAGE, P.wasGeneratedBy, mag, ACQ, SH.EqualsConstraintComponent),
            (ACQ, P.qualifiedUsage, None, ACQ, SH.EqualsConstraintComponent),
            (record, DCTERMS.references, None, record, SH.MinCountConstraintComponent),
            (export, DCTERMS.identifier, Literal("sha256:broken"), export, SH.PatternConstraintComponent),
            (CALC, P.used, T["other-row"], DELTA, SH.EqualsConstraintComponent),
            (DELTA, P.wasGeneratedBy, None, DELTA, SH.HasValueConstraintComponent),
        ):
            with self.subTest(subject=subject, predicate=predicate, replacement=replacement):
                graph = Graph()
                graph += self.source
                graph.remove((subject, predicate, None))
                if replacement is not None:
                    graph.add((subject, predicate, replacement))
                ok, report, details = validate(graph, shacl_graph=self.shapes)
                self.assertFalse(ok, details)
                self.assertTrue(any(
                    (r, SH.focusNode, focus) in report and
                    (r, SH.sourceConstraintComponent, component) in report
                    for r in report.subjects(RDF.type, SH.ValidationResult)
                ), details)
