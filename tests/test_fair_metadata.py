"""Offline regression checks for catalogue, identifier and language metadata."""
import json
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal, DCTERMS, RDF, XSD
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
OAKE = URIRef('https://w3id.org/astrosemantics/oake/')
SCHEMA = Namespace('https://schema.org/')
OMV = Namespace('http://omv.ontoware.org/2005/05/ontology#')
DATACITE = Namespace('http://purl.org/spar/datacite/')
LR = Namespace('http://www.essepuntato.it/2010/06/literalreification/')
PAV = Namespace('http://purl.org/pav/')

class FairMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Graph().parse(ROOT / 'ontology/oake.ttl', format='turtle')
        cls.cff = YAML(typ='safe').load((ROOT / 'CITATION.cff').read_text('utf-8'))
        cls.config = json.loads((ROOT / 'config/external_registries.json').read_text('utf-8'))

    def test_registered_catalogues_and_records(self):
        pairs = {
            'https://lov.linkeddata.es/dataset/lov/': self.config['registries']['lov']['record_url'],
            'https://fairsharing.org/': self.config['registries']['fairsharing']['record_url'],
            'https://ontoportal-astro.eu/': 'https://ontoportal-astro.eu/ontologies/' + self.config['registries']['ontoportal_astro']['acronym'],
        }
        for catalogue, record in pairs.items():
            with self.subTest(catalogue=catalogue):
                self.assertIn((OAKE, SCHEMA.includedInDataCatalog, URIRef(catalogue)), self.g)
                for predicate in (DCTERMS.isReferencedBy, OMV.reference):
                    self.assertIn((OAKE, predicate, URIRef(record)), self.g)

    def test_structured_concept_doi(self):
        concept, = [i['value'] for i in self.cff['identifiers'] if i['type'] == 'doi' and 'concept' in i.get('description', '').lower()]
        node, = self.g.objects(OAKE, DATACITE.hasIdentifier)
        self.assertIn((node, RDF.type, DATACITE.ResourceIdentifier), self.g)
        self.assertIn((node, DATACITE.usesIdentifierScheme, DATACITE.doi), self.g)
        self.assertEqual(set(self.g.objects(node, LR.hasLiteralValue)), {Literal(concept)})
        if 'doi' in self.cff:
            self.assertRegex(self.cff['doi'], r'^10\.5281/zenodo\.[0-9]+$')
            self.assertNotEqual(self.cff['doi'], concept)

    def test_language_metadata_agrees(self):
        expected = {'ar','de','en','es','fr','hi','it','ja','pt','ru','zh-Hans'}
        self.assertEqual({str(x) for x in self.g.objects(OAKE, OMV.naturalLanguage)}, expected)
        for predicate in (DCTERMS.title, DCTERMS.description, DCTERMS.abstract):
            self.assertEqual({x.language for x in self.g.objects(OAKE, predicate)}, expected)
        self.assertEqual(set(self.g.objects(OAKE, DCTERMS.language)),
                         {URIRef('http://id.loc.gov/vocabulary/iso639-1/' + x.split('-')[0]) for x in expected})

    def test_creation_timestamp_datatype(self):
        value, = self.g.objects(OAKE, PAV.createdOn)
        self.assertEqual(value.datatype, XSD.dateTime)
        self.assertIsNotNone(value.toPython().tzinfo)
