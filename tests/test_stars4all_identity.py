import json
import unittest
from rdflib import RDF, Literal
from rdflib.namespace import PROV, DCTERMS
from scripts.stars4all_connector import build, EX, DQV


def graph(value, timestamp):
    data = {'inventory': [{'name': 'stars1523', 'zero_point': value}],
            '1h': ['stars1523'], '24h': ['stars1523'], '7d': ['stars1523']}
    return build({k: (json.dumps(v).encode(), timestamp) for k, v in data.items()})[0]


class IdentityTests(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(set(graph(20, None)), set(graph(20, None)))

    def test_successive_snapshots(self):
        a = graph(20, '2026-12-28T20:00:00Z')
        b = graph(21, '2026-12-29T20:00:00Z')
        def nodes(g, kind):
            return set(g.subjects(RDF.type, kind))
        self.assertEqual(nodes(a, EX.SourceIdentifier), nodes(b, EX.SourceIdentifier))
        for kind in (EX.InventoryRecord, EX.SourceEvidence, EX.FieldClaim,
                     EX.ComparisonAssessment, DQV.QualityMeasurement):
            self.assertTrue(nodes(a, kind))
            self.assertFalse(nodes(a, kind) & nodes(b, kind))
        self.assertEqual(nodes(a, DQV.Metric), nodes(b, DQV.Metric))
        for assessment in nodes(a+b, EX.ComparisonAssessment):
            self.assertEqual(len(set((a+b).objects(assessment, EX.inventorySnapshot))), 1)

    def test_same_payload_new_retrieval(self):
        a = graph(20, '2026-12-28T20:00:00Z')
        b = graph(20, '2026-12-29T20:00:00Z')
        self.assertFalse(set(a.subjects(RDF.type, EX.InventoryRecord)) & set(b.subjects(RDF.type, EX.InventoryRecord)))
