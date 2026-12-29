"""Regression tests for the temporal conventions of the OAKE examples."""

import re
import unittest
from datetime import timedelta
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import XSD

ROOT = Path(__file__).resolve().parents[1]
TIME = Namespace("http://www.w3.org/2006/time#")
PROV = Namespace("http://www.w3.org/ns/prov#")
SOSA = Namespace("http://www.w3.org/ns/sosa/")

# Query, example, result variable, interval bounds
CASES = (
    ("instrument-configuration", "allsky-configurations", "configuration",
     (TIME.hasBeginning, TIME.hasEnd)),
    ("instrument-deployment-at-date", "allsky-deployments", "deployment",
     (TIME.hasBeginning, TIME.hasEnd)),
    ("network-participation-at-date", "network-participation", "network",
     (PROV.startedAtTime, PROV.endedAtTime)),
)


def example(name):
    return Graph().parse(ROOT / "examples" / (name + ".ttl"), format="turtle")


class TemporalConventions(unittest.TestCase):
    def results(self, graph, query, variable, instant):
        source = (ROOT / "queries" / (query + ".rq")).read_text(encoding="utf-8")
        # Replace only the example timestamp in VALUES, keeping the datatype.
        source, count = re.subn(
            r'(VALUES\b[^{}]*\{[^{}]*")\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ(?="\^\^xsd:dateTime)',
            lambda match: match[1] + instant, source, flags=re.IGNORECASE,
        )
        self.assertEqual(count, 1, query)
        return [str(row[variable]).rsplit("/", 1)[-1] for row in graph.query(source)]

    def test_transitions_gap_and_equivalent_offsets(self):
        timeline = (
            ("2025-12-31T23:59:59Z", "configuration-1", "deployment-a", "network-a"),
            ("2026-01-01T00:00:00Z", "configuration-2", "deployment-b", None),
            ("2026-01-01T01:00:00+01:00", "configuration-2", "deployment-b", None),
            ("2026-03-01T00:00:00Z", "configuration-2", "deployment-b", "network-b"),
            ("2027-01-01T00:00:00Z", None, None, None),
        )
        for index, (query, fixture, variable, _) in enumerate(CASES):
            graph = example(fixture)
            for instant, *expected in timeline:
                with self.subTest(query=query, instant=instant):
                    value = expected[index]
                    self.assertEqual(self.results(graph, query, variable, instant),
                                     [] if value is None else [value])

    def test_missing_bound_excludes_record_from_bounded_query(self):
        instant = "2025-06-01T00:00:00Z"
        for query, fixture, variable, bounds in CASES:
            for predicate in bounds:
                with self.subTest(query=query, missing=predicate):
                    graph = example(fixture)
                    self.assertTrue(self.results(graph, query, variable, instant))
                    graph.remove((None, predicate, None))
                    self.assertEqual(self.results(graph, query, variable, instant), [])

    def test_source_precision_and_offsets(self):
        for fixture, count, offset in (
            ("tess-stars1523", 3, None),
            ("allsky-kersaint-plabennec", 1, timedelta(0)),
        ):
            with self.subTest(fixture=fixture):
                graph = example(fixture)
                starts = list(graph.objects(None, SOSA.startTime))
                self.assertEqual(len(starts), 1 if fixture == "tess-stars1523" else 0)
                for start in starts:
                    self.assertEqual(start.datatype, XSD.date)
                results = list(graph.objects(None, SOSA.resultTime))
                self.assertEqual(len(results), count)
                for result in results:
                    self.assertEqual(result.datatype, XSD.dateTime)
                    self.assertEqual(result.toPython().utcoffset(), offset)


if __name__ == "__main__":
    unittest.main()
