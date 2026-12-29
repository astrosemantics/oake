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

class ArchiveTests(unittest.TestCase):
    def test_merge_preserves_attempts_and_old_reports(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
        from collect_quality_evidence import merge_reports
        a = dict(workflow='owl-validation', run_id='1', attempt='1', observed_at='2026-01-01')
        b = dict(a, attempt='2', observed_at='2026-01-02')
        self.assertEqual(merge_reports([a], [a,b]), [a,b])
        self.assertEqual(merge_reports([a], []), [a])
        with self.assertRaises(ValueError):
            merge_reports([a], [dict(a, observed_at='2026-01-03')])
