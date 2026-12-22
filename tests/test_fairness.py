"""Regression tests for the OAKE FAIRness monitoring system."""

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import update_fairness


class TestFairness(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.history = json.loads(
            (ROOT / "data/fairness/history.json").read_text(
                encoding="utf-8"
            )
        )
        cls.latest = json.loads(
            (ROOT / "data/fairness/latest.json").read_text(
                encoding="utf-8"
            )
        )
        cls.schema = json.loads(
            (ROOT / "schemas/fairness-report.schema.json").read_text(
                encoding="utf-8"
            )
        )
        cls.validator = Draft202012Validator(
            cls.schema,
            format_checker=FormatChecker(),
        )

    def test_history_schema(self):
        self.validator.validate(self.history)

    def test_latest_schema(self):
        self.validator.validate(self.latest)

    def test_latest_evaluators(self):
        evaluators = [
            item["evaluator"]
            for item in self.latest["assessments"]
        ]
        self.assertCountEqual(
            evaluators,
            ["O'FAIRe", "FOOPS!"],
        )

    def test_latest_assessments_in_history(self):
        for assessment in self.latest["assessments"]:
            self.assertIn(
                assessment,
                self.history["assessments"],
            )

    def test_score_bounds(self):
        for assessment in self.history["assessments"]:
            self.assertGreaterEqual(assessment["score"], 0)
            self.assertLessEqual(
                assessment["score"],
                assessment["max_assessable"],
            )
            self.assertLessEqual(
                assessment["max_assessable"],
                assessment["max_theoretical"],
            )

    def test_invalid_response_rejected(self):
        invalid = copy.deepcopy(self.latest)
        del invalid["assessments"][0]["score"]
        self.assertFalse(self.validator.is_valid(invalid))

    def test_negative_score_rejected(self):
        invalid = copy.deepcopy(self.latest)
        invalid["assessments"][0]["score"] = -1
        self.assertFalse(self.validator.is_valid(invalid))

    def test_invalid_version_rejected(self):
        invalid = copy.deepcopy(self.latest)
        invalid["assessments"][0]["ontology_version"] = "invalid"
        self.assertFalse(self.validator.is_valid(invalid))

    def test_version_ordering(self):
        self.assertLess(
            update_fairness.version_key({"ontology_version": "0.1.2"}),
            update_fairness.version_key({"ontology_version": "0.1.3"}),
        )
        self.assertLess(
            update_fairness.version_key({"ontology_version": "0.1.9"}),
            update_fairness.version_key({"ontology_version": "0.1.10"}),
        )

    def test_no_identical_assessments(self):
        seen = set()

        for assessment in self.history["assessments"]:
            signature = json.dumps(
                {
                    key: assessment[key]
                    for key in update_fairness.COMPARISON_FIELDS
                },
                sort_keys=True,
            )

            self.assertNotIn(signature, seen)
            seen.add(signature)


if __name__ == "__main__":
    unittest.main()
