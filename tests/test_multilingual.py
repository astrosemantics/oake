"""Check multilingual ontology metadata and competency questions offline."""
import re
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDFS, SKOS, URIRef

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = URIRef('https://w3id.org/astrosemantics/oake/')
DC = Namespace('http://purl.org/dc/elements/1.1/')
DCT = Namespace('http://purl.org/dc/terms/')
DCAT = Namespace('http://www.w3.org/ns/dcat#')
MOD = Namespace('https://w3id.org/mod#')
LANGUAGES = {'en', 'fr', 'es', 'ar', 'zh-hans', 'ru', 'de', 'it', 'pt', 'ja', 'hi'}
# Update this inventory intentionally when adding or retiring competency questions.
EXPECTED_CQS = set(range(1, 51))
CQ_PATTERN = re.compile(r'^CQ([1-9][0-9]*):\s*(\S.*)$', re.DOTALL)


class MultilingualMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph().parse(
            ROOT / 'ontology/metadata/oake-metadata.ttl', format='turtle'
        )

    def language_of(self, value):
        self.assertIsInstance(value, Literal)
        self.assertTrue(str(value).strip(), 'Empty translation')
        self.assertIsNotNone(value.language, f'Missing language tag: {value}')
        lang = value.language.lower()
        self.assertIn(lang, LANGUAGES, f'Unsupported language: {value.language}')
        return lang

    def test_multilingual_metadata(self):
        # Single-valued descriptive fields, per language.
        for predicate in (
            DC.title, DC.description, DC.coverage,
            DCT.title, DCT.description, DCT.abstract,
            RDFS.label, RDFS.comment,
            SKOS.prefLabel, SKOS.definition, SKOS.scopeNote,
        ):
            with self.subTest(predicate=predicate):
                counts = Counter(self.language_of(value) for value in
                                 self.graph.objects(ONTOLOGY, predicate))
                self.assertEqual(counts, Counter({lang: 1 for lang in LANGUAGES}))

        # Keyword inventories may grow; all languages must remain in sync.
        for predicate in (DC.subject, DCAT.keyword):
            with self.subTest(predicate=predicate):
                counts = Counter(self.language_of(value) for value in
                                 self.graph.objects(ONTOLOGY, predicate))
                self.assertGreater(counts['en'], 0)
                self.assertEqual(counts, Counter({lang: counts['en'] for lang in LANGUAGES}))

    def test_competency_questions(self):
        questions = defaultdict(Counter)
        for value in self.graph.objects(ONTOLOGY, MOD.competencyQuestion):
            lang = self.language_of(value)
            match = CQ_PATTERN.fullmatch(str(value))
            self.assertIsNotNone(match, f'Invalid CQ identifier or empty question: {value}')
            questions[int(match.group(1))][lang] += 1

        self.assertEqual(set(questions), EXPECTED_CQS)
        expected = Counter({lang: 1 for lang in LANGUAGES})
        for number, counts in sorted(questions.items()):
            with self.subTest(cq=f'CQ{number}'):
                self.assertEqual(counts, expected)


if __name__ == '__main__':
    unittest.main()
