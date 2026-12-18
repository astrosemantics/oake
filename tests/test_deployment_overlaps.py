"""Review temporal intersections without altering the source examples."""

import unittest
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD
from rdflib.plugins.sparql import prepareQuery

ROOT = Path(__file__).resolve().parents[1]
EX = Namespace("https://example.org/oake/allsky/")
SOSA = Namespace("http://www.w3.org/ns/sosa/")
TIME = Namespace("http://www.w3.org/2006/time#")
A, B = EX["deployment-a"], EX["deployment-b"]


def stamp(value):
    return Literal(value, datatype=XSD.dateTime)


def direct(graph, deployment, start, end, system=EX.camera):
    graph.add((deployment, RDF.type, SOSA.Deployment))
    graph.add((deployment, SOSA.deployedSystem, system))
    graph.add((deployment, SOSA.startTime, stamp(start)))
    graph.add((deployment, SOSA.endTime, stamp(end)))


class DeploymentOverlaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.query = prepareQuery((ROOT / "queries/deployment-overlaps.rq").read_text(
            encoding="utf-8"))

    def setUp(self):
        self.graph = Graph().parse(ROOT / "examples/allsky-deployments.ttl", format="turtle")

    def rows(self):
        return [tuple(row) for row in self.graph.query(self.query)]

    def test_adjacent_deployments(self):
        self.assertEqual(self.rows(), [])

    def test_actual_intersection_returned_once(self):
        period = self.graph.value(B, TIME.hasTime)
        begin = self.graph.value(period, TIME.hasBeginning)
        self.graph.set((begin, TIME.inXSDDateTimeStamp,
                        Literal("2025-12-31T23:00:00Z", datatype=XSD.dateTimeStamp)))
        self.assertEqual(self.rows(), [
            (EX.camera, A, B, stamp("2025-12-31T23:00:00Z"), stamp("2026-01-01T00:00:00Z"))
        ])

    def test_containment_and_separate_system(self):
        start, end = "2025-06-01T00:00:00Z", "2025-06-02T00:00:00Z"
        direct(self.graph, EX.extra, start, end)
        direct(self.graph, EX.unrelated, start, end, EX.other)
        self.assertEqual(self.rows(), [(EX.camera, A, EX.extra, stamp(start), stamp(end))])

    def test_equal_periods_and_offset_adjacency(self):
        self.graph = Graph()
        start, end = "2025-01-01T00:00:00Z", "2026-01-01T00:00:00Z"
        direct(self.graph, A, start, end)
        direct(self.graph, B, start, end)
        direct(self.graph, EX.extra, "2026-01-01T01:00:00+01:00", "2026-02-01T00:00:00Z")
        self.assertEqual(self.rows(), [(EX.camera, A, B, stamp(start), stamp(end))])

    def test_missing_owl_end_does_not_fall_back_to_direct_dates(self):
        direct(self.graph, B, "2025-03-01T00:00:00Z", "2025-05-01T00:00:00Z")
        self.graph.remove((self.graph.value(B, TIME.hasTime), TIME.hasEnd, None))
        self.assertEqual(self.rows(), [])

    def test_ineligible_dates(self):
        end = "2025-06-02T00:00:00Z"
        for start in (end, "2025-06-03T00:00:00Z", "2025-06-01T00:00:00"):
            with self.subTest(start=start):
                direct(self.graph, EX.extra, start, end)
                self.assertEqual(self.rows(), [])
                self.graph.remove((EX.extra, None, None))
        direct(self.graph, EX.extra, "2025-06-01T00:00:00Z", end)
        self.graph.set((EX.extra, SOSA.startTime, Literal("2025-06-01", datatype=XSD.date)))
        self.assertEqual(self.rows(), [])
