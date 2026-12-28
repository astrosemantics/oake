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
