"""Recompute the illustrative TESS-W difference from the published row offline."""
import csv
import unittest
from decimal import Decimal
from pathlib import Path

from rdflib import Graph, Namespace, RDF

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
EX = Namespace("https://w3id.org/astrosemantics/oake/examples/tess/")
PROV = Namespace("http://www.w3.org/ns/prov#")
QUDT = Namespace("http://qudt.org/schema/qudt/")
UNIT = Namespace("http://qudt.org/vocab/unit/")
SOSA = Namespace("http://www.w3.org/ns/sosa/")


class TemperatureDifferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph()
        for name in ("tess-stars1523.ttl", "tess-temperature-difference.ttl"):
            cls.graph.parse(EXAMPLES / name, format="turtle")
        cls.row = EX["stars1523-csv-row-141"]
        cls.activity = EX["subtract-temperatures-20260913T000132"]
        cls.delta = EX["temperature-difference-20260913T000132"]

    def test_traceable_derivation(self):
        g = self.graph
        self.assertIn((self.activity, RDF.type, PROV.Activity), g)
        self.assertIn((self.delta, RDF.type, PROV.Entity), g)
        self.assertEqual(set(g.objects(self.activity, PROV.used)), {self.row})
        self.assertEqual(set(g.objects(self.delta, PROV.wasGeneratedBy)), {self.activity})
        self.assertEqual(set(g.objects(self.delta, PROV.wasDerivedFrom)), {self.row})
        self.assertNotIn((self.activity, RDF.type, SOSA.Observation), g)
        self.assertFalse(any(g.subjects(SOSA.hasResult, self.delta)))

    def test_signed_difference_in_kelvin(self):
        g = self.graph
        line = g.value(self.row, PROV.value, any=False)
        self.assertIsNotNone(line)
        _, _, tamb, tsky = next(csv.reader([str(line)]))
        for suffix, value in (("tamb", tamb), ("tsky", tsky)):
            obs = EX["obs-stars1523-20260913T000132-" + suffix]
            result = g.value(obs, SOSA.hasResult, any=False)
            self.assertIsNotNone(result)
            self.assertEqual(g.value(result, QUDT.hasUnit, any=False), UNIT.DEG_C)
            self.assertEqual(g.value(result, QUDT.value, any=False).toPython(), Decimal(value))
        self.assertIn((self.delta, RDF.type, QUDT.QuantityValue), g)
        self.assertEqual(g.value(self.delta, QUDT.unit, any=False), UNIT.K)
        actual = g.value(self.delta, QUDT.numericValue, any=False)
        self.assertIsNotNone(actual)
        self.assertEqual(actual.toPython(), Decimal(tamb) - Decimal(tsky))
