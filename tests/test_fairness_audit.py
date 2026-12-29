import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from generate_fairness_dashboard import audit_section

class FairnessAuditTest(unittest.TestCase):
    def test_registry_and_rendering(self):
        registry = json.loads((ROOT / 'config/fairness-issues.json').read_text())
        refs = registry['issues']
        self.assertEqual(len(refs), 16)
        self.assertEqual(len({r['url'] for r in refs.values()}), len(refs))
        self.assertEqual(set(refs), {k for e in registry['entries'] for k in e['issues']})
        latest = json.loads((ROOT / 'data/fairness/latest.json').read_text())
        a = next(a for a in latest['assessments'] if a['evaluator'] == "O'FAIRe")
        before = json.dumps(a)
        output = '\n'.join(audit_section(ROOT, a))
        for ref in refs.values():
            self.assertIn(ref['url'], output)
        self.assertEqual(json.dumps(a), before)
        self.assertIn('Official scores are unchanged', output)
        self.assertIn('Alternative metadata pathway', output)
