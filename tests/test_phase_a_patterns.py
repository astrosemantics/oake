"""Synthetic Phase A pilot: activity context and organisational affiliation."""
import unittest
from pathlib import Path
from rdflib import Graph, Namespace
ROOT = Path(__file__).resolve().parents[1]
EX = Namespace('https://example.org/oake/phase-a/')

class PhaseAPatternTests(unittest.TestCase):
    def setUp(self):
        self.graph = Graph()
        for name in ('actors', 'activities'):
            self.graph.parse(ROOT / 'examples' / f'phase-a-{name}.ttl')

    def query(self, name):
        return list(self.graph.query((ROOT / 'queries' / f'phase-a-{name}.rq').read_text(encoding='utf-8')))

    def test_activity_context(self):
        rows = {r.activity: r for r in self.query('activity-context')}
        self.assertEqual(len(rows), 2)
        row = rows[EX.session]
        self.assertEqual((row.agent, row.role, row.place), (EX.observer, EX.operator, EX.site))
        self.assertIsNotNone(row.start)
        self.assertIsNotNone(row.end)

    def test_unknown_context(self):
        row = next(r for r in self.query('activity-context') if r.activity == EX.unknownSession)
        self.assertEqual((row.role, row.place, row.start, row.end), (None, None, None, None))

    def test_affiliation(self):
        row, = self.query('affiliations')
        self.assertEqual((row.agent, row.organisation, row.role), (EX.observer, EX.club, EX.member))
        self.assertEqual(str(row.start), '2026-01-01')
        self.assertIsNone(row.end)

    def test_roles_not_conflated(self):
        self.assertNotEqual(self.query('affiliations')[0].role, EX.operator)
        self.assertNotIn(EX.club, {r.agent for r in self.query('activity-context')})
