"""Synthetic offline named-graph integration; no remote federation implied."""
import unittest
from pathlib import Path
from rdflib import Dataset, Namespace
ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://example.org/oake/phase-a2/')

class PhaseA2Tests(unittest.TestCase):
    def setUp(self):
        self.ds = Dataset()
        for file, graph in [('directory-a', 'directoryA'), ('directory-b', 'directoryB'), ('collaboration', 'evidence')]:
            self.ds.graph(EX[graph]).parse(ROOT / 'examples' / f'phase-a2-{file}.ttl')

    def query(self, name):
        return list(self.ds.query((ROOT / 'queries' / f'phase-a2-{name}.rq').read_text(encoding='utf-8')))

    def test_identity_with_evidence(self):
        row, = self.query('identity')
        self.assertEqual((row.actor, row.recordA, row.recordB, row.evidence), (EX.actor, EX.recordA, EX.recordB, EX.verificationReport))
        self.assertEqual((str(row.idA), str(row.idB)), ('A-17', 'B-42'))

    def test_identity_without_evidence(self):
        self.ds.graph(EX.evidence).remove((EX.matchB, None, None))
        self.assertEqual(self.query('identity'), [])

    def test_source_variants_and_unknown_dates(self):
        rows = {r.record: r for r in self.query('source-claims')}
        self.assertEqual(len(rows), 3)
        self.assertNotEqual(rows[EX.recordA].name, rows[EX.recordB].name)
        self.assertEqual(rows[EX.recordA].name, rows[EX.recordC].name)
        self.assertNotEqual(rows[EX.recordA].actor, rows[EX.recordC].actor)
        self.assertEqual(str(rows[EX.recordA].updated), '2026-06-01')
        self.assertIsNotNone(rows[EX.recordA].ingested)
        self.assertIsNone(rows[EX.recordB].updated)
        self.assertIsNone(rows[EX.recordB].ingested)

    def test_documented_collaboration(self):
        rows = self.query('collaboration')
        self.assertEqual(len(rows), 2)
        self.assertEqual({r.source for r in rows}, {EX.directoryA, EX.directoryB})
        for r in rows:
            self.assertEqual((r.activity, r.project, r.actor, r.partner, r.role, r.partnerRole, r.plan), (EX.session, EX.project, EX.actor, EX.partner, EX.observer, EX.analyst, EX.jointPlan))

    def test_shared_participation_without_plan(self):
        self.ds.graph(EX.evidence).remove((EX.session, Namespace('http://www.w3.org/ns/prov#').used, EX.jointPlan))
        self.assertEqual(self.query('collaboration'), [])
