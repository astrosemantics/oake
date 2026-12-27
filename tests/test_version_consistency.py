"""Cross-check OAKE release metadata offline, before a Git tag exists."""
import os
import re
import unittest
from datetime import date
from pathlib import Path

from rdflib import DCTERMS, Graph, Literal, Namespace, OWL, URIRef, XSD
from ruamel.yaml import YAML  # installed by cffconvert

ROOT = Path(__file__).resolve().parents[1]
OAKE = URIRef("https://w3id.org/astrosemantics/oake/")
OMV = Namespace("http://omv.ontoware.org/2005/05/ontology#")
PAV = Namespace("http://purl.org/pav/")
VERSION = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"


class VersionConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph()
        for source in ("ontology/core/oake.ttl", "ontology/metadata/oake-metadata.ttl"):
            cls.graph.parse(ROOT / source, format="turtle")
        cls.cff = YAML(typ="safe").load((ROOT / "CITATION.cff").read_text("utf-8"))
        cls.version = cls.cff["version"]
        cls.released = str(cls.cff["date-released"])
        cls.log = (ROOT / "CHANGELOG.md").read_text("utf-8")
        cls.history = re.findall(
            r"^## +\[([0-9][^\]]*)\] +- +([^\n]+)$", cls.log, re.M
        )

    def single(self, predicate):
        values = list(self.graph.objects(OAKE, predicate))
        self.assertEqual(len(values), 1, f"Expected one {predicate}, got {values}")
        return values[0]

    def test_version_fields(self):
        self.assertRegex(self.version, rf"^{VERSION}$")
        for predicate in (OWL.versionInfo, OMV.version, PAV.version):
            with self.subTest(field=str(predicate)):
                value = self.single(predicate)
                self.assertIsInstance(value, Literal)
                self.assertEqual(str(value), self.version)
        self.assertEqual(self.single(OWL.versionIRI), URIRef(f"{OAKE}{self.version}"))

    def test_release_history(self):
        self.assertGreaterEqual(len(self.history), 2, "Expected current and previous releases")
        self.assertEqual(self.history[0], (self.version, self.released))
        versions = [v for v, _ in self.history]
        for version, released in self.history:
            self.assertRegex(version, rf"^{VERSION}$")
            self.assertEqual(date.fromisoformat(released).isoformat(), released)
        ordered = sorted(set(versions), key=lambda v: tuple(map(int, v.split("."))), reverse=True)
        self.assertEqual(versions, ordered, "List releases newest first, without duplicates")
        self.assertEqual(self.single(OWL.priorVersion), URIRef(f"{OAKE}{versions[1]}"))

    def test_modification_date(self):
        # OAKE release convention for the versioned ontology.
        self.assertEqual(self.single(DCTERMS.modified), Literal(self.released, datatype=XSD.date))

    def test_citation(self):
        citations = list(self.graph.objects(OAKE, DCTERMS.bibliographicCitation))
        self.assertTrue(citations, "Missing dcterms:bibliographicCitation")
        for citation in citations:
            text = str(citation)
            self.assertRegex(text, rf"{re.escape(str(OAKE) + self.version)}(?![\w.-])")
            for version in re.findall(r"\bversion\s+([0-9]+\.[0-9]+\.[0-9]+)\b", text, re.I):
                self.assertEqual(version, self.version, text)

    def test_distribution_links(self):
        # Accept both legacy release assets and versioned GitHub Pages links.
        links = list(self.graph.objects(OAKE, DCTERMS.hasFormat))
        self.assertTrue(links, "Missing dcterms:hasFormat")
        for link in links:
            self.assertIn((link, DCTERMS.isFormatOf, OAKE), self.graph)
            match = re.match(
                r"https://(?:github\.com/astrosemantics/oake/releases/download/v"
                r"|astrosemantics\.github\.io/oake/)([^/]+)/", str(link)
            )
            if match:
                self.assertEqual(match[1], self.version, str(link))

    def test_concept_doi(self):
        concepts = {item["value"] for item in self.cff.get("identifiers", [])
                    if item.get("type") == "doi" and
                    "concept" in item.get("description", "").lower()}
        self.assertEqual(len(concepts), 1, "Expected one concept DOI in CITATION.cff")
        concept = next(iter(concepts))
        self.assertNotEqual(self.cff.get("doi"), concept, "Version DOI cannot be the concept DOI")
        identifiers = {str(v) for v in self.graph.objects(OAKE, DCTERMS.identifier)}
        self.assertIn(f"https://doi.org/{concept}", identifiers)

    @unittest.skipUnless(os.getenv("GITHUB_REF_TYPE") == "tag", "No GitHub tag in this run")
    def test_release_tag(self):
        self.assertEqual(os.environ["GITHUB_REF_NAME"], "v" + self.version)


if __name__ == "__main__":
    unittest.main()
