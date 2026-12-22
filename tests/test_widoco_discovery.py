"""Regression tests for multilingual WIDOCO discovery metadata."""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from rdflib import Graph, Literal, URIRef

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "widoco"))

from discovery_metadata import (
    BASE_URL,
    ONTOLOGY_URI,
    LANGUAGES,
    DCTERMS,
    SCHEMA,
    language_tag,
    page_url,
    customize_discovery_metadata,
    write_sitemap,
)


class TestWidocoDiscovery(unittest.TestCase):

    def setUp(self):
        self.graph = Graph()
        subject = URIRef(ONTOLOGY_URI)

        for lang in LANGUAGES:
            tag = language_tag(lang)

            for predicate, value in (
                (DCTERMS.title, f"Ontology {tag}"),
                (DCTERMS.description, f"Description {tag}"),
                (SCHEMA.disambiguatingDescription, f"Astronomy {tag}"),
            ):
                self.graph.add(
                    (subject, predicate, Literal(value, lang=tag))
                )

        self.html = (
            '<html><head><title>OAKE</title>'
            '<script type="application/ld+json">'
            '{"@context":"https://schema.org",'
            '"@type":"TechArticle"}'
            '</script></head><body></body></html>'
        )

    def render(self, lang):
        return customize_discovery_metadata(
            self.html,
            self.graph,
            lang,
            "0.1.3",
            "10.5281/zenodo.123456",
            "10.5281/zenodo.25158233",
        )

    def test_multilingual_metadata(self):
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                text = self.render(lang)
                tag = language_tag(lang)

                self.assertIn(
                    f"<title>Ontology {tag} (OAKE)</title>", text
                )
                self.assertIn(
                    f'content="Astronomy {tag}"', text
                )
                self.assertEqual(text.count('rel="canonical"'), 1)
                self.assertIn(
                    f'rel="canonical" href="{page_url(lang)}"', text
                )
                self.assertEqual(text.count('hreflang="'), 12)
                self.assertEqual(text.count('property="og:'), 6)

                for alternate in LANGUAGES:
                    self.assertIn(
                        f'hreflang="{language_tag(alternate)}" '
                        f'href="{page_url(alternate)}"',
                        text,
                    )

    def test_structured_data(self):
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                text = self.render(lang)

                blocks = re.findall(
                    r'<script type="application/ld\+json">'
                    r'(.*?)</script>',
                    text,
                    re.S,
                )

                self.assertEqual(len(blocks), 1)
                data = json.loads(blocks[0])

                article, ontology = data["@graph"]

                self.assertEqual(article["@type"], "TechArticle")
                self.assertEqual(ontology["@type"], "DefinedTermSet")
                self.assertEqual(ontology["@id"], ONTOLOGY_URI)
                self.assertEqual(article["about"]["@id"], ONTOLOGY_URI)
                self.assertEqual(article["url"], page_url(lang))
                self.assertEqual(ontology["alternateName"], "OAKE")
                self.assertEqual(ontology["version"], "0.1.3")
                self.assertEqual(
                    ontology["disambiguatingDescription"],
                    f"Astronomy {language_tag(lang)}",
                )
                self.assertNotIn("sameAs", ontology)

    def test_backward_compatibility(self):
        self.graph.remove(
            (None, SCHEMA.disambiguatingDescription, None)
        )

        text = self.render("fr")

        self.assertIn('content="Description fr"', text)
        self.assertNotIn('"disambiguatingDescription"', text)

    def test_sitemap(self):
        with tempfile.TemporaryDirectory() as directory:
            write_sitemap(directory)

            tree = ET.parse(Path(directory) / "sitemap.xml")
            namespace = {
                "sm": "http://www.sitemaps.org/schemas/sitemap/0.9"
            }

            urls = [
                node.text
                for node in tree.findall("sm:url/sm:loc", namespace)
            ]

            self.assertEqual(len(urls), 11)
            self.assertEqual(
                set(urls),
                {page_url(lang) for lang in LANGUAGES},
            )


if __name__ == "__main__":
    unittest.main()