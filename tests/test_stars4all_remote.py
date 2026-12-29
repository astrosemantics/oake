import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.stars4all_remote import collect, freshness, TransientError, ENDPOINTS

NOW = '2026-12-29T10:00:00Z'

def fixture(url, **kwargs):
    return b'[{"name":"synthetic1"}]' if url == ENDPOINTS['inventory'] else b'["synthetic1"]'

class RemoteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.output = Path(tmp.name)

    def collect(self, **kwargs):
        return collect(self.output, clock=lambda: NOW, **kwargs)

    def test_disabled(self):
        with self.assertRaises(PermissionError): self.collect()
        self.assertFalse((self.output / 'latest.json').exists())

    @patch('scripts.stars4all_pipeline.validate_graph')
    def test_retry_and_freshness(self, validate):
        calls = []; waits = []
        def transport(url, **kwargs):
            calls.append(url)
            if len(calls) == 1: raise TransientError()
            return fixture(url, **kwargs)
        self.collect(transport=transport, sleep=waits.append)
        self.assertEqual(waits, [1]); self.assertEqual(len(calls), 5)
        self.assertEqual(freshness(self.output, '2026-12-29T10:01:00Z'), 60)
        status = json.loads((self.output/'collection-status.json').read_text())
        self.assertEqual(status['mode'], 'simulated'); self.assertFalse(status['publication_allowed'])

    @patch('scripts.stars4all_pipeline.validate_graph')
    def test_failed_collection_preserves_latest(self, validate):
        self.collect(transport=fixture)
        previous = (self.output/'latest.json').read_bytes()
        def fail(url, **kwargs): raise TransientError()
        with self.assertRaises(TransientError): self.collect(transport=fail, sleep=lambda _: None)
        self.assertEqual(previous, (self.output/'latest.json').read_bytes())
        status = json.loads((self.output/'collection-status.json').read_text())
        self.assertEqual(status['endpoints']['inventory']['attempts'], 3)

    def test_invalid_response(self):
        with self.assertRaises(ValueError): self.collect(transport=lambda *a, **k: b'{}')
        self.assertIsNone(freshness(self.output, NOW))

    def test_oversized_response(self):
        with self.assertRaises(ValueError): self.collect(transport=lambda *a, **k: b'x'*10_000_001)
