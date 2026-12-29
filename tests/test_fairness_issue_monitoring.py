import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_fairness_issues import collect

class MonitoringTest(unittest.TestCase):
    registry = {'issues': {'a': {'url': 'https://github.com/a/b/issues/1'}}}
    def test_history_and_failure(self):
        first = collect(self.registry, {}, 't1', lambda _: {'state': 'open'})
        same = collect(self.registry, first, 't2', lambda _: {'state': 'open'})
        self.assertEqual(first, same)
        closed = collect(self.registry, same, 't3', lambda _: {'state': 'closed'})
        self.assertEqual(len(closed['issues']['a']['history']), 2)
        def fail(_):
            raise OSError()
        stale = collect(self.registry, closed, 't4', fail)
        self.assertEqual(stale['issues']['a']['history'], closed['issues']['a']['history'])
        self.assertEqual(stale['issues']['a']['collection_status'], 'stale')
        self.assertEqual(collect(self.registry, {}, 't4', fail)['issues']['a']['collection_status'], 'unavailable')
