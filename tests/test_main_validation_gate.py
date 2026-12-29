import json
import unittest
from unittest.mock import patch
from scripts.wait_for_main_validation import validation_state, wait


def run(status='completed', conclusion='success', sha='abc', id=1):
    return dict(databaseId=id, headSha=sha, status=status, conclusion=conclusion)


class MainValidationGateTests(unittest.TestCase):
    def check(self, left, right, expected):
        with patch('scripts.wait_for_main_validation.subprocess.check_output', side_effect=[json.dumps(left), json.dumps(right)]) as mock:
            self.assertEqual(validation_state('abc'), expected)
            self.assertEqual(mock.call_count, 2)
            for call in mock.call_args_list:
                self.assertIn('abc', call.args[0])

    def test_both_success(self):
        self.check([run()], [run()], 'success')

    def test_missing(self):
        self.check([run()], [], 'waiting')

    def test_pending(self):
        self.check([run()], [run('in_progress', '')], 'waiting')

    def test_failure(self):
        self.check([run()], [run(conclusion='failure')], 'failed')

    def test_wrong_commit(self):
        self.check([run()], [run(sha='other')], 'waiting')

    def test_latest_run(self):
        self.check([run(), run(conclusion='cancelled', id=2)], [run()], 'failed')

    def test_timeout(self):
        with patch('scripts.wait_for_main_validation.validation_state', return_value='waiting'):
            with self.assertRaises(SystemExit):
                wait('abc', 0)
