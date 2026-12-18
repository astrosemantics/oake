"""Offline validation of optional deployment dates and comparable bounds."""

import os
import unittest
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, SH
from rdflib.namespace import XSD

ROOT = Path(__file__).resolve().parents[1]
TIME = Namespace("http://www.w3.org/2006/time#")
SOSA = Namespace("http://www.w3.org/ns/sosa/")
EX = Namespace("https://example.org/oake/time-test/")


@unittest.skipIf(os.getenv("OAKE_SKIP_SHACL") == "1", "Local SHACL opt-out")
class DeploymentTimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pyshacl import validate
        cls.shapes = Graph().parse(ROOT / "shapes/deployment-time-pilot.ttl")
        ok, _, text = validate(Graph(), shacl_graph=cls.shapes, meta_shacl=True,
                               inference="none", do_owl_imports=False)
        if not ok:
            raise AssertionError(text)

    def setUp(self):
        self.g = Graph()
        self.g.add((EX.deployment, RDF.type, SOSA.Deployment))

    def check(self, valid, component=None):
        from pyshacl import validate
        ok, report, text = validate(self.g, shacl_graph=self.shapes, inference="none",
                                    do_owl_imports=False)
        self.assertEqual(ok, valid, text)
        if component:
            self.assertTrue(any((r, SH.focusNode, EX.deployment) in report
                                for r in report.subjects(SH.sourceConstraintComponent, component)), text)

    def period(self):
        self.g.add((EX.deployment, TIME.hasTime, EX.period))
        self.g.add((EX.period, RDF.type, TIME.Interval))
        self.g.add((EX.period, TIME.hasBeginning, EX.begin))
        self.g.add((EX.begin, RDF.type, TIME.Instant))

    def test_examples(self):
        for name in ("tess-stars1523", "allsky-kersaint-plabennec",
                     "kergreach-deployment-periods", "allsky-deployments"):
            self.g.parse(ROOT / "examples" / (name + ".ttl"))
        self.assertEqual(len(set(self.g.subjects(RDF.type, SOSA.Deployment))), 5)
        self.check(True)

    def test_partial_bounds(self):
        self.check(True)
        self.g.add((EX.deployment, SOSA.endTime, Literal("2026-03-01", datatype=XSD.date)))
        self.period()
        self.g.add((EX.begin, TIME.inXSDDate, Literal("2026-04-01", datatype=XSD.date)))
        self.check(True)  # No comparison across representations.

    def test_duplicate_start(self):
        for day in ("2026-01-01", "2026-01-02"):
            self.g.add((EX.deployment, SOSA.startTime, Literal(day, datatype=XSD.date)))
        self.check(False, SH.MaxCountConstraintComponent)

    def test_day_precision(self):
        day = Literal("2026-02-01", datatype=XSD.date)
        self.g.add((EX.deployment, SOSA.startTime, day))
        self.g.add((EX.deployment, SOSA.endTime, day))
        self.check(True)
        self.g.set((EX.deployment, SOSA.endTime, Literal("2026-01-31", datatype=XSD.date)))
        self.check(False, SH.SPARQLConstraintComponent)

    def test_offsets_and_duration(self):
        self.g.add((EX.deployment, SOSA.startTime,
                    Literal("2026-01-01T00:00:00Z", datatype=XSD.dateTime)))
        for clock, valid in (("00:59:59", False), ("01:00:00", False), ("01:00:01", True)):
            with self.subTest(clock=clock):
                self.g.set((EX.deployment, SOSA.endTime,
                            Literal("2026-01-01T" + clock + "+01:00", datatype=XSD.dateTime)))
                self.check(valid, None if valid else SH.SPARQLConstraintComponent)

    def test_reversed_interval(self):
        self.period()
        self.g.add((EX.period, TIME.hasEnd, EX.stop))
        self.g.add((EX.stop, RDF.type, TIME.Instant))
        for node, year in ((EX.begin, "2026"), (EX.stop, "2025")):
            self.g.add((node, TIME.inXSDDateTimeStamp,
                        Literal(year + "-01-01T00:00:00Z", datatype=XSD.dateTimeStamp)))
        self.check(False, SH.SPARQLConstraintComponent)

    def test_missing_and_ambiguous_endpoint_values(self):
        self.period()
        self.check(False, SH.NodeConstraintComponent)
        self.g.add((EX.begin, TIME.inXSDDate, Literal("2026-01-01", datatype=XSD.date)))
        self.check(True)
        self.g.add((EX.begin, TIME.inXSDDateTimeStamp,
                    Literal("2026-01-01T00:00:00Z", datatype=XSD.dateTimeStamp)))
        self.check(False, SH.NodeConstraintComponent)

    def test_unzoned_deployment_timestamp(self):
        self.g.add((EX.deployment, SOSA.startTime,
                    Literal("2026-01-01T01:00:00", datatype=XSD.dateTime)))
        self.check(False, SH.NodeConstraintComponent)
