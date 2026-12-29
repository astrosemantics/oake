"""Check the inventory against source-only, enriched and synthetic deployments."""

import unittest
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD

ROOT = Path(__file__).resolve().parents[1]
QUERY = (ROOT / "queries/deployment-period-coverage.rq").read_text(encoding="utf-8")
TIME = Namespace("http://www.w3.org/2006/time#")
SOSA = Namespace("http://www.w3.org/ns/sosa/")
EX = Namespace("https://example.org/oake/coverage/")
DAY = Literal("2026-03-01", datatype=XSD.date)


def load(*names):
    graph = Graph()
    for name in names:
        graph.parse(ROOT / "examples" / (name + ".ttl"), format="turtle")
    return graph


class DeploymentCoverage(unittest.TestCase):
    def test_kergreach_before_and_after_enrichment(self):
        for enriched in (False, True):
            with self.subTest(enriched=enriched):
                names = ["tess-stars1523", "allsky-kersaint-plabennec"]
                if enriched:
                    names.append("kergreach-deployment-periods")
                graph = load(*names)
                rows = list(graph.query(QUERY))
                self.assertEqual(len(rows), 2)
                self.assertEqual({r.deployment for r in rows},
                                 set(graph.subjects(RDF.type, SOSA.Deployment)))
                for row in rows:
                    self.assertEqual(row.period is not None, enriched)
                    self.assertEqual(row.start, graph.value(row.deployment, SOSA.startTime))
                    if row.start is not None:
                        self.assertEqual(row.start.datatype, XSD.date)
                    self.assertIsNone(row.end)
                    self.assertEqual(str(row.coverage), "start-only" if row.start is not None else "neither")

    def test_bounded_examples_preserve_timestamps(self):
        rows = list(load("allsky-deployments").query(QUERY))
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(str(row.coverage), "both")
            self.assertEqual(row.start.datatype, XSD.dateTimeStamp)
            self.assertEqual(row.end.datatype, XSD.dateTimeStamp)

    def test_no_dates_and_end_only_without_intervals(self):
        graph = Graph()
        for deployment in (EX.unknown, EX.ended):
            graph.add((deployment, RDF.type, SOSA.Deployment))
        graph.add((EX.ended, SOSA.endTime, DAY))
        self.assertCountEqual([tuple(r) for r in graph.query(QUERY)], [
            (EX.unknown, None, None, None, Literal("neither")),
            (EX.ended, None, None, DAY, Literal("end-only")),
        ])

    def test_do_not_combine_bounds_from_separate_periods_or_sources(self):
        graph = Graph()
        graph.add((EX.deviceDeployment, RDF.type, SOSA.Deployment))
        graph.add((EX.deviceDeployment, SOSA.startTime, DAY))
        for period in (EX.first, EX.second, EX.third):
            graph.add((EX.deviceDeployment, TIME.hasTime, period))
            graph.add((period, RDF.type, TIME.Interval))
        graph.add((EX.first, TIME.hasEnd, EX.stop))
        graph.add((EX.stop, TIME.inXSDDate, DAY))
        graph.add((EX.second, TIME.hasBeginning, EX.begin))
        graph.add((EX.begin, TIME.inXSDDate, DAY))
        graph.add((EX.third, TIME.hasBeginning, EX.undated))
        graph.add((EX.undated, RDF.type, TIME.Instant))
        self.assertCountEqual([tuple(r) for r in graph.query(QUERY)], [
            (EX.deviceDeployment, EX.first, None, DAY, Literal("end-only")),
            (EX.deviceDeployment, EX.second, DAY, None, Literal("start-only")),
            (EX.deviceDeployment, EX.third, None, None, Literal("neither")),
        ])
