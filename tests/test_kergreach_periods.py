"""Cross-check the optional OWL-Time graph against both SOSA examples."""

import unittest
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://w3id.org/astrosemantics/oake/examples/"
TESS = Namespace(BASE + "tess/")
SKY = Namespace(BASE + "allsky/")
TIME = Namespace("http://www.w3.org/2006/time#")
SOSA = Namespace("http://www.w3.org/ns/sosa/")
EXPECTED = [
    (TESS.stars1523, TESS["stars1523-deployment-2025"], "2026-02-26"),
    (SKY["allsky-kersaint-plabennec"], SKY["allsky-deployment-2026"], None),
]


class KergreachPeriods(unittest.TestCase):
    def setUp(self):
        self.sources = Graph()
        for name in ("tess-stars1523.ttl", "allsky-kersaint-plabennec.ttl"):
            self.sources.parse(ROOT / "examples" / name, format="turtle")
        self.periods = Graph().parse(
            ROOT / "examples/kergreach-deployment-periods.ttl", format="turtle"
        )

    def test_existing_deployments_and_date_precision(self):
        g = self.periods
        self.assertEqual(set(g.subjects(TIME.hasTime)), {row[1] for row in EXPECTED})
        intervals, starts = set(), set()
        for system, deployment, day in EXPECTED:
            with self.subTest(deployment=deployment):
                self.assertIn((deployment, SOSA.deployedSystem, system), self.sources)
                interval, = g.objects(deployment, TIME.hasTime)
                intervals.add(interval)
                self.assertIn((interval, RDF.type, TIME.Interval), g)
                source = self.sources.value(deployment, SOSA.startTime)
                self.assertEqual(source, Literal(day, datatype=XSD.date) if day else None)
                if day is None:
                    self.assertEqual(list(g.objects(interval, TIME.hasBeginning)), [])
                else:
                    start, = g.objects(interval, TIME.hasBeginning)
                    starts.add(start)
                    self.assertIn((start, RDF.type, TIME.Instant), g)
                    self.assertEqual(list(g.objects(start, TIME.inXSDDate)), [source])
                    self.assertNotIn((start, TIME.inXSDDateTimeStamp, None), g)
                    self.assertNotIn((start, TIME.inXSDDateTime, None), g)
                self.assertNotIn((interval, TIME.hasEnd, None), g)
                self.assertNotIn((deployment, SOSA.endTime, None), self.sources + g)
        self.assertEqual(len(intervals), 2)
        self.assertEqual(len(starts), 1)

    def test_query_joins_both_sources(self):
        query = (ROOT / "queries/kergreach-deployment-starts.rq").read_text(encoding="utf-8")
        graph = self.sources + self.periods
        self.assertEqual(
            [tuple(row) for row in graph.query(query)],
            [(s, d, Literal(day, datatype=XSD.date)) for s, d, day in EXPECTED if day],
        )
