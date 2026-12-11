"""Non-normative schema and synthetic fixture checks for the Lot 5B review."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, SKOS, XSD

ROOT = Path(__file__).resolve().parents[1]
O = Namespace('https://w3id.org/astrosemantics/oake/')
P = Namespace('https://example.org/oake/participation-pilot/')
A = Namespace('https://example.org/oake/recognition-pilot/')
PREFIX = '''PREFIX oake: <https://w3id.org/astrosemantics/oake/>
PREFIX time: <http://www.w3.org/2006/time#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
'''
# This application-profile query accepts only explicit closed-begin/open-end
# periods whose two UTC timestamps are documented. Missing bounds are unknown.
VALID = '''?record oake:validDuring ?period .
?period time:hasBeginning/time:inXSDDateTimeStamp ?begin ;
        time:hasEnd/time:inXSDDateTimeStamp ?end .
FILTER(xsd:dateTime(STR(?begin)) <= ?at && ?at < xsd:dateTime(STR(?end)))'''

class TBoxCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tbox = Graph().parse(ROOT/'ontology/core/oake.ttl')
        cls.p = Graph().parse(ROOT/'examples/network-participation-record-pilot.ttl')
        cls.a = Graph().parse(ROOT/'examples/recognition-record-pilot.ttl')

    def test_schema_inventory_and_required_languages(self):
        classes = set(self.tbox.subjects(RDF.type, OWL.Class))
        props = set(self.tbox.subjects(RDF.type, OWL.ObjectProperty))
        local = lambda terms: {x for x in terms if str(x).startswith(str(O))}
        self.assertEqual(len(local(classes)), 4)
        self.assertEqual(len(local(props)), 11)
        for term in local(classes | props):
            for pred in (RDFS.label, SKOS.definition):
                tags = [x.language for x in self.tbox.objects(term,pred)]
                expected = {'en','fr','es','ar','zh-hans','ru','de','it','pt','ja','hi'}
                self.assertEqual(len(tags), len(expected), (term,pred))
                self.assertEqual({tag.lower() for tag in tags if tag}, expected, (term,pred))
                self.assertTrue(all(isinstance(value, Literal) and str(value).strip() for value in self.tbox.objects(term,pred)), (term,pred))
        self.assertFalse(any(self.tbox.subjects(RDF.type, OWL.NamedIndividual)))
        self.assertFalse(any(self.tbox.triples((None, OWL.imports, None))))
        for term in local(classes):
            self.assertFalse(any(self.tbox.subjects(RDF.type,term)))

    def test_all_candidate_terms_exercised(self):
        g = self.p + self.a
        for term in self.tbox.subjects(RDF.type, OWL.Class):
            if str(term).startswith(str(O)):
                self.assertTrue(any(g.subjects(RDF.type,term)),term)
        for term in self.tbox.subjects(RDF.type, OWL.ObjectProperty):
            if str(term).startswith(str(O)):
                self.assertTrue(any(g.subject_objects(term)),term)

    def test_participation_dates(self):
        q = PREFIX + 'SELECT ?network WHERE { ?record a oake:NetworkParticipation ; oake:participatingEntity ?entity ; oake:inObservingNetwork ?network . '+VALID+' }'
        for entity, date, expected in (
            (P.camera,'2025-01-01', [P['network-a']]),
            (P.camera,'2026-01-01', []),
            (P.camera,'2026-02-01', []),
            (P.camera,'2026-03-01', [P['network-b']]),
            (P.photometer,'2026-06-01', [])):
            with self.subTest(entity=entity,date=date):
                rows=self.p.query(q,initBindings={'entity':entity,'at':Literal(date+'T00:00:00Z',datatype=XSD.dateTime)})
                self.assertEqual([r.network for r in rows],expected)

    def test_participation_roles_and_evidence(self):
        q=PREFIX+'''SELECT ?entity ?source WHERE { ?record a oake:NetworkParticipation ; oake:inObservingNetwork ?network ; oake:participatingEntity ?entity ; prov:wasDerivedFrom ?source . }'''
        rows=self.p.query(q,initBindings={'network':P['network-a']})
        self.assertEqual({(r.entity,r.source) for r in rows},{(P.camera,P['source-a']),(P.club,P['source-a']),(P.facility,P['source-a'])})
        self.assertEqual(self.p.value(P['club-participation'],O.participationRole),P.coordinator)

    def test_award_validity_and_history(self):
        q=PREFIX+'SELECT ?record ?level ?source WHERE { ?record a oake:RecognitionAward ; oake:recognitionRecipient ?territory ; oake:recognitionLevel ?level ; prov:wasDerivedFrom ?source . '+VALID+' }'
        for date, expected in (
            ('2025-12-31', [(A['award-a'],A['level-one'],A.source)]),
            ('2026-01-01', [(A['award-b'],A['level-two'],A['source-renewal'])]),
            ('2027-01-01', [])):
            with self.subTest(date=date):
                rows=self.a.query(q,initBindings={'territory':A.territory,'at':Literal(date+'T00:00:00Z',datatype=XSD.dateTime)})
                self.assertEqual([tuple(r) for r in rows],expected)
        self.assertEqual(len(set(self.a.subjects(RDF.type,O.RecognitionAward))),3)

    def test_programme_and_awarding_authority(self):
        q=PREFIX+'''ASK { ?programme a oake:RecognitionProgramme ; dcterms:created "2024"^^xsd:gYear ; oake:administeredBy ?admin ; prov:wasDerivedFrom ?source . ?record a oake:RecognitionAward ; oake:recognitionProgramme ?programme ; oake:awardingOrganisation ?awarder ; oake:awardActivity ?activity . FILTER(?admin != ?awarder) }'''
        self.assertTrue(bool(self.a.query(q)))

    def test_no_invented_identity_or_imports(self):
        for graph in (self.tbox,self.p,self.a):
            self.assertFalse(any(graph.triples((None, OWL.sameAs, None))))
            self.assertFalse(any(graph.triples((None, OWL.imports, None))))
