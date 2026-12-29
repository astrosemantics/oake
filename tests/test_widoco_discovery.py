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
    write_landing_page,
    DISTRIBUTIONS,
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

    def test_landing_page(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            for filename, _ in DISTRIBUTIONS:
                (output / filename).touch()
            for lang in LANGUAGES:
                (output / f"index-{lang}.html").touch()
            from rdflib import OWL, URIRef, Literal
            self.graph.set((URIRef(ONTOLOGY_URI), OWL.versionInfo, Literal("0.1.3")))
            self.graph.set((URIRef(ONTOLOGY_URI), OWL.versionIRI, URIRef(ONTOLOGY_URI + "0.1.3")))
            self.graph.serialize(destination=str(output / "ontology.ttl"), format="turtle")
            write_landing_page(output, self.graph, "0.1.3", "10.5281/zenodo.123456",
                               "10.5281/zenodo.25158233", dict.fromkeys(LANGUAGES, "Language"))
            text = (output / "index.html").read_text(encoding="utf-8")
            self.assertNotIn('http-equiv="refresh"', text)
            self.assertNotIn('Catalogues · Registered', text)
            self.assertNotIn('FAIRness dashboard', text)
            self.assertEqual(text.count('class="portal-icon"'), 19)
            self.assertIn(f'href="{ONTOLOGY_URI}0.1.3"', text)
            self.assertIn('/releases/tag/v0.1.3"', text)
            for resource in ("ROADMAP.md", "LICENCE", "CONTRIBUTING.md"):
                self.assertIn(f"/blob/main/{resource}", text)
            locales = json.loads(re.search(r'<script type="application/json" id="home-locales">(.*?)</script>', text, re.S).group(1))
            self.assertEqual(set(locales), set(LANGUAGES))
            self.assertEqual(locales['fr']['docs'], 'Documentation')
            self.assertTrue(all(set(v) == set(locales['en']) for v in locales.values()))
            self.assertEqual(text.count('data-doc='), 11)
            self.assertLess(text.index('class="language-picker"'), text.index('<header>'))
            self.assertNotIn('class="acronym">OAKE</div>', text)
            self.assertNotIn('href="sitemap.xml"', text)
            self.assertRegex(text, r"<strong>\d+/\d+</strong>")
            self.assertIn('class="card quick-access"', text)
            for filename, mime in DISTRIBUTIONS:
                self.assertIn(f'>{Path(filename).suffix}</a>', text)
                self.assertIn(f'title="{filename} — {mime}"', text)
            self.assertTrue((output / 'assets/homepage.js').is_file())
            self.assertIn('data-i18n="development"', text)
            quality = json.loads((output / 'ecosystem/quality.json').read_text())
            self.assertEqual(quality['published']['version'], '0.1.3')
            for lang in LANGUAGES:
                self.assertIn(f'href="{page_url(lang)}"', text)
            for filename, mime in DISTRIBUTIONS:
                self.assertIn(f'href="{BASE_URL + filename}"', text)
            data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', text, re.S).group(1))
            ontology = data["@graph"][1]
            self.assertEqual(ontology["@id"], ONTOLOGY_URI)
            self.assertEqual(ontology["version"], "0.1.3")
            self.assertEqual(len(ontology["encoding"]), 8)
            self.assertIn('/blob/v0.1.3/docs/competency-questions.md', text)

    def test_landing_page_missing_distribution(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'Missing published distribution'):
                write_landing_page(directory, self.graph, "0.1.3", "10.5281/zenodo.123456",
                                   "10.5281/zenodo.25158233", {})


if __name__ == "__main__":
    unittest.main()