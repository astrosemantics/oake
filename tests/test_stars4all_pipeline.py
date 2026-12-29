import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.stars4all_pipeline import run, timestamp


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / 'input'; self.source.mkdir()
        self.output = Path(self.tmp.name) / 'output'
        self.fixture()

    def fixture(self, day=28):
        (self.source/'stars4all-photometers.json').write_text(json.dumps([{'name':'synthetic1'}]))
        for key in ('1h','24h','7d'):
            (self.source/f'stars4all-emitting-{key}.json').write_text('["synthetic1"]')
        (self.source/'retrieval-times.json').write_text(json.dumps({k:f'2026-12-{day}T12:00:00Z' for k in ('inventory','1h','24h','7d')}))

    @patch('scripts.stars4all_pipeline.validate_graph')
    def test_history_and_replay(self, validator):
        a = run(self.source,self.output); b = run(self.source,self.output)
        self.assertEqual(a['snapshot'],b['snapshot'])
        self.fixture(29); c = run(self.source,self.output)
        self.assertNotEqual(a['snapshot'],c['snapshot'])
        self.assertTrue((self.output/a['graph']).exists())
        self.assertFalse(c['publication_allowed'])

    @patch('scripts.stars4all_pipeline.validate_graph')
    def test_failure_preserves_latest(self, validator):
        run(self.source,self.output); previous = (self.output/'latest.json').read_bytes()
        validator.side_effect = ValueError('invalid')
        with self.assertRaises(ValueError): run(self.source,self.output)
        self.assertEqual(previous,(self.output/'latest.json').read_bytes())
        self.assertEqual(json.loads((self.output/'status.json').read_text())['status'],'failed')
        self.assertFalse((self.output/'.lock').exists())

    def test_naive_timestamp(self):
        with self.assertRaises(ValueError): timestamp('2026-12-28T12:00:00')

    def test_real_validation(self):
        try: import pyshacl
        except ImportError: self.skipTest('PySHACL unavailable')
        result = run(self.source,self.output)
        self.assertTrue(json.loads((self.output/result['metrics']).read_text())['shacl_conforms'])
