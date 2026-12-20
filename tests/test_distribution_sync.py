"""Check committed OAKE distributions before the CI build overwrites dist/."""
import unittest
from pathlib import Path

from rdflib import Graph
from rdflib.compare import graph_diff, isomorphic, to_isomorphic

ROOT = Path(__file__).resolve().parents[1]


class DistributionSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = Graph()
        for source in ("ontology/core/oake.ttl", "ontology/metadata/oake-metadata.ttl"):
            cls.expected.parse(ROOT / source, format="turtle")

    def check_distribution(self, filename, rdf_format):
        path = ROOT / "dist" / filename
        self.assertTrue(path.is_file(), f"Missing dist/{filename}")
        actual = Graph().parse(path, format=rdf_format)
        if not isomorphic(self.expected, actual):
            _, missing, extra = graph_diff(
                to_isomorphic(self.expected), to_isomorphic(actual)
            )
            self.fail(
                f"dist/{filename} differs from the ontology sources: "
                f"{len(missing)} missing and {len(extra)} extra triples. "
                "Run python scripts/build_distributions.py and commit dist/ "
                "with the source changes."
            )

    def test_turtle(self):
        self.check_distribution("oake.ttl", "turtle")

    def test_rdf_xml(self):
        self.check_distribution("oake.rdf", "xml")

    def test_json_ld(self):
        self.check_distribution("oake.jsonld", "json-ld")

    def test_n_triples(self):
        self.check_distribution("oake.nt", "nt")

    def test_n3(self):
        self.check_distribution("oake.n3", "n3")


if __name__ == "__main__":
    unittest.main()
