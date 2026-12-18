"""Offline checks for SPARQL provenance examples."""
from decimal import Decimal
from pathlib import Path
import unittest

from rdflib import Graph, Literal, Namespace

ROOT = Path(__file__).resolve().parents[1]
PROV = Namespace("http://www.w3.org/ns/prov#")
QUDT = Namespace("http://qudt.org/schema/qudt/")
TESS = Namespace("https://w3id.org/astrosemantics/oake/examples/tess/")
ALLSKY = Namespace("https://w3id.org/astrosemantics/oake/examples/allsky/")


def query(graph, name):
    path = ROOT / "queries" / "provenance" / (name + ".rq")
    return list(graph.query(path.read_text(encoding="utf-8")))


class ProvenanceQueries(unittest.TestCase):
    def setUp(self):
        self.graph = Graph()
        for name in ("allsky-kersaint-plabennec", "tess-stars1523", "tess-temperature-difference"):
            self.graph.parse(ROOT / "examples" / (name + ".ttl"))

    def test_image_inputs(self):
        rows = query(self.graph, "allsky-image")
        self.assertEqual(len(rows), 3)
        self.assertEqual({r.camera for r in rows}, {ALLSKY["zwo-asi678mc"]})
        inputs = {r.input: r.value for r in rows}
        self.assertIsNone(inputs[ALLSKY["allsky-config-2026-09-05"]])
        self.assertEqual(inputs[ALLSKY["exposure-setting-20260914T065056Z"]].toPython(), Decimal("0.000768"))
        self.assertEqual(inputs[ALLSKY["gain-setting-20260914T065056Z"]].toPython(), 0)

    def test_measurement_sources(self):
        rows = query(self.graph, "tess-measurements")
        self.assertEqual(len(rows), 3)
        self.assertEqual({str(r.rowId) for r in rows}, {"row=141"})
        self.assertEqual({r.sensor for r in rows}, {TESS.stars1523})
        self.assertEqual({r.value.toPython() for r in rows}, set(map(Decimal, ("21.05", "15.33", "-1.35"))))

    def test_difference_and_mismatch(self):
        name = "tess-temperature-difference"
        row, = query(self.graph, name)
        self.assertEqual(row.computedK.toPython(), Decimal("16.68"))
        self.assertTrue(row.matches.toPython())
        self.graph.set((row.derived, QUDT.numericValue, Literal(Decimal("16.67"))))
        changed, = query(self.graph, name)
        self.assertFalse(changed.matches.toPython())

    def test_unrelated_source_does_not_join(self):
        name = "tess-temperature-difference"
        row, = query(self.graph, name)
        self.graph.set((row.activity, PROV.used, TESS["different-row"]))
        self.assertEqual(query(self.graph, name), [])
