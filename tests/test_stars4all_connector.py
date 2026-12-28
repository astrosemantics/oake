import json
import unittest
from scripts.stars4all_connector import build, parse, EX
from rdflib import RDF

class ConnectorTests(unittest.TestCase):
    def test_exact_matching(self):
        values = {'inventory':[{'name':'a','email':'private@example.invalid'}, {'name':'a'}, {'name':'b'}], '1h':['a'], '24h':['a','A'], '7d':['a','A','c']}
        graph, metrics = build({k:(json.dumps(v).encode(),None) for k,v in values.items()})
        self.assertEqual(metrics['counts']['inventory']['duplicates'],1)
        self.assertEqual(metrics['counts']['7d']['matches'],1)
        self.assertEqual(metrics['counts']['7d']['unmatched'],2)
        self.assertTrue(metrics['nested_windows'])
        self.assertEqual(len(set(graph.subjects(RDF.type,EX.SourceIdentifier))),4)
        self.assertNotIn('private@example.invalid',graph.serialize(format='turtle'))
    def test_invalid(self):
        for value in (b'{}',b'[null]',b'[" "]'):
            with self.assertRaises(ValueError): parse(value)
    def test_shacl(self):
        try: from pyshacl import validate
        except ImportError: self.skipTest('PySHACL unavailable locally')
        from pathlib import Path
        graph,_ = build({k:(b'[]',None) for k in ('inventory','1h','24h','7d')})
        shapes = str(Path(__file__).resolve().parents[1]/'shapes/stars4all-prototype.ttl')
        self.assertTrue(validate(graph,shacl_graph=shapes)[0])
        from rdflib import URIRef
        graph.add((URIRef('urn:invalid'),RDF.type,EX.SourceIdentifier))
        self.assertFalse(validate(graph,shacl_graph=shapes)[0])
    def test_descriptive_claims(self):
        from rdflib import Literal
        from rdflib.namespace import PROV
        values = {'inventory':[{'name':'a','zero_point':20.1,'info_tess':{'zero_point':21,'period':30},'info_location':{'country':'France','latitude':123},'info_org':{'name':'private-org'}},{'name':'a','zero_point':22}], '1h':['a'], '24h':['a'], '7d':['a']}
        graph, metrics = build({k:(json.dumps(v).encode(),None) for k,v in values.items()})
        self.assertEqual(metrics['field_claim_counts']['zero_point'],2)
        self.assertEqual(len(set(graph.subjects(RDF.type,EX.InventoryRecord))),2)
        result = graph.query('SELECT ?v WHERE { ?c a <urn:oake:prototype:stars4all:FieldClaim>; <urn:oake:prototype:stars4all:sourceField> "zero_point"; <http://www.w3.org/1999/02/22-rdf-syntax-ns#value> ?v . }')
        self.assertEqual({float(r.v) for r in result},{20.1,22.0})
        self.assertNotIn('private-org',graph.serialize(format='turtle'))
        self.assertNotIn(Literal(123),set(graph.objects()))
        for claim in graph.subjects(RDF.type,EX.FieldClaim):
            self.assertIn((graph.value(claim,PROV.wasDerivedFrom),RDF.type,EX.InventoryRecord),graph)

    def test_comparison(self):
        values = {'inventory':[{'name':'a','zero_point':'20.10','info_tess':{'zero_point':20.1,'period':'unknown'},'country':'France','info_location':{'country':' france '}},{'name':'b','zero_point':20,'info_tess':{'zero_point':21}},{'name':'c'}], '1h':[], '24h':[], '7d':[]}
        graph, metrics = build({k:(json.dumps(v).encode(),None) for k,v in values.items()})
        q = metrics['comparison_counts']
        self.assertEqual(q['zero_point'],dict(missing=1,single=0,agreement=1,divergent=1,uncomparable=0))
        self.assertEqual(q['period']['uncomparable'],1)
        self.assertEqual(q['country']['agreement'],1)
        self.assertEqual(len(list(graph.query('SELECT ?a WHERE { ?a a <urn:oake:prototype:stars4all:ComparisonAssessment>; <urn:oake:prototype:stars4all:comparisonStatus> "divergent" }'))),1)

    def test_territorial_and_organisation_presence(self):
        values = {'inventory':[{'name':'a','info_location':{'region':'Brittany','sub_region':'Finistere','town':'private-town','latitude':123},'info_org':{'name':'private-name','mail':'private-mail'}},{'name':'b','info_org':{'name':' '}}], '1h':[], '24h':[], '7d':[]}
        graph, metrics = build({k:(json.dumps(v).encode(),None) for k,v in values.items()})
        self.assertEqual(metrics['organisation_presence_counts'], {'records_with_organisation_name':1,'records_without_organisation_name':1})
        self.assertEqual(metrics['comparison_counts']['region']['single'],1)
        self.assertEqual(metrics['comparison_counts']['sub_region']['missing'],1)
        serial = graph.serialize(format='turtle')
        for private in ('private-town','private-name','private-mail'):
            self.assertNotIn(private, serial)
        self.assertEqual(len(list(graph.query('SELECT ?v WHERE { ?c <urn:oake:prototype:stars4all:sourceField> "info_location.region"; <http://www.w3.org/1999/02/22-rdf-syntax-ns#value> ?v }'))),1)

    def test_explicit_sensor_confirmation(self):
        from scripts.stars4all_connector import add_confirmed_sensor, SOSA
        from rdflib import URIRef
        from rdflib.namespace import PROV, DCTERMS
        values = {'inventory':[{'name':'stars123','info_tess':{'period':60,'zero_point':20}}], '1h':['stars123'], '24h':[], '7d':[]}
        graph,_ = build({k:(json.dumps(v).encode(),None) for k,v in values.items()})
        self.assertFalse(list(graph.subjects(RDF.type,SOSA.Sensor)))
        record = next(graph.subjects(RDF.type,EX.InventoryRecord))
        sensor, evidence = URIRef('urn:synthetic:sensor'), URIRef('urn:synthetic:confirmation')
        with self.assertRaises(ValueError): add_confirmed_sensor(graph,record,sensor,evidence)
        graph.add((evidence,RDF.type,PROV.Entity))
        graph.add((evidence,DCTERMS.source,URIRef('urn:synthetic:review')))
        with self.assertRaises(ValueError): add_confirmed_sensor(graph,record,record,evidence)
        assertion = add_confirmed_sensor(graph,record,sensor,evidence)
        self.assertEqual(add_confirmed_sensor(graph,record,sensor,evidence),assertion)
        self.assertEqual(set(graph.subjects(RDF.type,SOSA.Sensor)),{sensor})
        self.assertIn((assertion,PROV.wasDerivedFrom,evidence),graph)
        self.assertEqual(len(list(graph.query('SELECT ?s WHERE { ?a <urn:oake:prototype:stars4all:confirmedSensor> ?s . ?s a <http://www.w3.org/ns/sosa/Sensor> }'))),1)
        self.assertFalse(list(graph.triples((None,SOSA.observes,None))))
        try: from pyshacl import validate
        except ImportError: return
        from pathlib import Path
        shapes = str(Path(__file__).resolve().parents[1]/'shapes/stars4all-prototype.ttl')
        self.assertTrue(validate(graph,shacl_graph=shapes)[0])
        graph.add((record,RDF.type,SOSA.Sensor))
        self.assertFalse(validate(graph,shacl_graph=shapes)[0])
