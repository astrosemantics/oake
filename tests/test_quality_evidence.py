import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts/widoco'))
from semantic_quality import select_evidence

class EvidenceTests(unittest.TestCase):
    def test_exact_identity(self):
        r = dict(commit='a', source_sha256='b', workflow='owl', observed_at='2026-01-01', checks={'hermit':'failure'})
        self.assertEqual(select_evidence([r],'a','b','source_sha256')['owl']['checks']['hermit'],'failure')
        self.assertEqual(select_evidence([r],'x','b','source_sha256'),{})
        self.assertEqual(select_evidence([r],'a','x','source_sha256'),{})
        self.assertEqual(select_evidence([r],None,'b','source_sha256'),{})
