"""Offline repository checks and regression tests for OAKE examples."""
import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from rdflib import Graph, URIRef
from rdflib.plugins.sparql.parser import parseQuery

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = {
    "instrument-configuration": ("allsky-configurations", "configuration", "https://example.org/oake/allsky/configuration-2"),
    "instrument-deployment-at-date": ("allsky-deployments", "deployment", "https://example.org/oake/allsky/deployment-b"),
    "network-participation-at-date": ("network-participation", "network", "https://example.org/oake/network-test/network-a"),
}
DEPRECATED = ("Deployment", "deployedOnPlatform", "deployedSystem")


class QualityTests(unittest.TestCase):
    def test_rdf(self):
        for path in ROOT.rglob("*.ttl"):
            with self.subTest(path=path):
                graph = Graph().parse(path, format="turtle")
                for term in DEPRECATED:
                    iri = URIRef("http://www.w3.org/ns/ssn/" + term)
                    self.assertFalse(any(iri in triple for triple in graph))

    def test_sparql_syntax(self):
        for path in (ROOT / "queries").rglob("*.rq"):
            with self.subTest(path=path):
                parseQuery(path.read_text(encoding="utf-8"))

    def test_sparql_results(self):
        for query, (fixture, variable, expected) in FIXTURES.items():
            with self.subTest(query=query):
                graph = Graph().parse(ROOT / "examples" / (fixture + ".ttl"))
                rows = list(graph.query((ROOT / "queries" / (query + ".rq")).read_text(encoding="utf-8")))
                self.assertEqual([row.asdict()[variable] for row in rows], [URIRef(expected)])

    def test_deprecated_ssn_in_queries(self):
        pattern = r"ssn:(?:" + "|".join(DEPRECATED) + r")(?![\\w-])"
        for path in (ROOT / "queries").rglob("*.rq"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(re.search(pattern, text))
                for term in DEPRECATED:
                    self.assertNotIn("<http://www.w3.org/ns/ssn/" + term + ">", text)

    def test_markdown_relative_paths(self):
        for path in ROOT.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for target in re.findall(r"!?\\[[^\\]]*\\]\\(([^)\\s]+)\\)", text):
                url = urlsplit(target)
                if url.scheme or url.netloc or not url.path:
                    continue
                with self.subTest(path=path, target=target):
                    self.assertTrue((path.parent / unquote(url.path)).exists())

    def test_shacl(self):
        shapes = list((ROOT / "shapes").rglob("*.ttl"))
        if not shapes:
            self.skipTest("No SHACL shapes implemented yet")
        # Validate shape syntax; semantic validation needs explicit fixture/shape pairs.
        for path in shapes:
            with self.subTest(path=path):
                Graph().parse(path, format="turtle")
        self.skipTest("Semantic SHACL fixture mappings not implemented yet")
