"""Regression tests for the OAKE FAIRness monitoring system."""

import copy
import json
import sys
import unittest
import subprocess
import tempfile
import io
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch, Mock
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import update_fairness
import collect_ofaire
import collect_foops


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


class TestRobustness(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.history = update_fairness.read_json(ROOT / "data/fairness/history.json")
        self.latest = update_fairness.read_json(ROOT / "data/fairness/latest.json")
        self.config = update_fairness.read_json(ROOT / "config/fairness.json")
        self.config["collection"].update(max_retries=3, verify_ontology_version=True,
                                         skip_unchanged_results=True)
        self.config["output"].update(history="history.json", latest="latest.json", schema="schema.json")
        self.config["evaluators"] = {k: self.config["evaluators"][k] for k in ("ofaire", "foops")}
        for evaluator in self.config["evaluators"].values():
            evaluator.update(enabled=True, collection_method="automatic")
        for name, data in (("history.json", self.history), ("latest.json", self.latest),
                           ("config.json", self.config), ("schema.json", update_fairness.read_json(ROOT / "schemas/fairness-report.schema.json"))):
            update_fairness.write_json(self.root / name, data)
        self.current = {k: copy.deepcopy(update_fairness.latest_assessment(self.history["assessments"], v["name"]))
                        for k, v in self.config["evaluators"].items()}

    def snapshot(self):
        return tuple((self.root / name).read_bytes() for name in ("history.json", "latest.json"))

    def run_update(self, responses, dry_run=False, pending_history=None):
        args = ["update_fairness.py"]

        if dry_run:
            args.append("--dry-run")

        if pending_history is not None:
            args.extend(["--pending-history", str(pending_history)])
        with patch.object(update_fairness, "ROOT", self.root), \
             patch.object(update_fairness, "CONFIG_PATH", self.root / "config.json"), \
             patch.object(update_fairness, "collect", side_effect=lambda key, config: copy.deepcopy(responses[key])), \
             patch.object(sys, "argv", ["update_fairness.py"] + (["--dry-run"] if dry_run else [])), \
             redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return update_fairness.main()

    def newer(self, key):
        item = copy.deepcopy(self.current[key])
        major, minor, patch_number = update_fairness.version_key(item)
        item["ontology_version"] = f"{major}.{minor}.{patch_number + 1}"
        return item

    def test_api_unavailable(self):
        with patch.object(update_fairness.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "collector")) as run, \
             patch.object(update_fairness.time, "sleep"), redirect_stderr(io.StringIO()):
            self.assertIsNone(update_fairness.collect("ofaire", self.config))
            self.assertEqual(run.call_count, 3)

    def test_timeout_retry(self):
        result = Mock(stdout=json.dumps(self.current["foops"]))
        with patch.object(update_fairness.subprocess, "run", side_effect=[subprocess.TimeoutExpired("collector", 1), result]) as run, \
             patch.object(update_fairness.time, "sleep") as sleep, redirect_stderr(io.StringIO()):
            self.assertEqual(update_fairness.collect("foops", self.config), self.current["foops"])
            self.assertEqual(run.call_count, 2)
            sleep.assert_called_once_with(5)

    def test_malformed_json(self):
        with patch.object(update_fairness.subprocess, "run", return_value=Mock(stdout="not JSON")) as run, \
             patch.object(update_fairness.time, "sleep"), redirect_stderr(io.StringIO()):
            self.assertIsNone(update_fairness.collect("ofaire", self.config))
            self.assertEqual(run.call_count, 3)

    def test_inconsistent_score(self):
        invalid = copy.deepcopy(self.current["ofaire"])
        invalid["score"] = invalid["max_assessable"] + 1
        with self.assertRaises(ValueError):
            update_fairness.validate_assessment(invalid)
        before = self.snapshot()
        self.assertEqual(self.run_update({**self.current, "ofaire": invalid}), 1)
        self.assertEqual(self.snapshot(), before)

    def test_wrong_ontology_uri(self):
        uri = self.history["ontology"]["uri"]
        with self.assertRaisesRegex(ValueError, "Unexpected ontology URI"):
            collect_foops.normalize_assessment({"ontology_URI": "https://example.org/other"}, uri, "2026-12-22")
        questions = {"R1.2Q4": {"properties": {"owl:versionInfo": "0.1.2"}},
                     "F1Q4": {"properties": {"owl:versionIRI": uri + "0.1.2"}},
                     "F1Q1": {"properties": {"owl:ontologyIRI": "https://example.org/other"}}}
        with self.assertRaisesRegex(ValueError, "Unexpected ontology URI"):
            collect_ofaire.extract_version(questions, uri)

    def test_older_version_rejected(self):
        older = copy.deepcopy(self.current["ofaire"])
        older["ontology_version"] = "0.0.0"
        before = self.snapshot()
        self.assertEqual(self.run_update({**self.current, "ofaire": older}), 1)
        self.assertEqual(self.snapshot(), before)

    def test_partial_failure_preserves_files(self):
        for successful, failed in (("ofaire", "foops"), ("foops", "ofaire")):
            with self.subTest(failed=failed):
                before = self.snapshot()
                self.assertEqual(self.run_update({successful: self.newer(successful), failed: None}), 1)
                self.assertEqual(self.snapshot(), before)

    def test_valid_assessment_archived(self):
        new = self.newer("ofaire")
        responses = {**self.current, "ofaire": new}
        self.assertEqual(self.run_update(responses), 0)
        history = update_fairness.read_json(self.root / "history.json")
        latest = update_fairness.read_json(self.root / "latest.json")
        self.assertEqual(history["assessments"], self.history["assessments"] + [new])
        self.assertIn(new, latest["assessments"])
        before = self.snapshot()
        self.assertEqual(self.run_update(responses), 0)
        self.assertEqual(self.snapshot(), before)

    def test_merge_pending_history(self):
        pending = copy.deepcopy(self.history)
        new = self.newer("ofaire")
        pending["assessments"].append(new)

        validator = Draft202012Validator(
            update_fairness.read_json(self.root / "schema.json"),
            format_checker=FormatChecker(),
        )

        merged = update_fairness.merge_histories(
            self.history, pending, validator
        )

        self.assertEqual(
            merged["assessments"],
            self.history["assessments"] + [new],
        )

    def test_merge_pending_without_duplicates(self):
        validator = Draft202012Validator(
            update_fairness.read_json(self.root / "schema.json"),
            format_checker=FormatChecker(),
        )

        merged = update_fairness.merge_histories(
            self.history,
            copy.deepcopy(self.history),
            validator,
        )

        self.assertEqual(merged, self.history)

    def test_merge_multiple_pending_assessments(self):
        pending = copy.deepcopy(self.history)
        first = self.newer("ofaire")
        second = self.newer("foops")

        pending["assessments"].extend([first, second])

        validator = Draft202012Validator(
            update_fairness.read_json(self.root / "schema.json"),
            format_checker=FormatChecker(),
        )

        merged = update_fairness.merge_histories(
            self.history, pending, validator
        )

        self.assertEqual(
            merged["assessments"],
            self.history["assessments"] + [first, second],
        )

    def test_merge_incompatible_history(self):
        pending = copy.deepcopy(self.history)
        pending["ontology"]["uri"] = "https://example.org/other"

        validator = Draft202012Validator(
            update_fairness.read_json(self.root / "schema.json"),
            format_checker=FormatChecker(),
        )

        with self.assertRaises(ValueError):
            update_fairness.merge_histories(
                self.history, pending, validator
            )

    def test_pending_history_archived_without_new_results(self):
        pending = copy.deepcopy(self.history)
        new = self.newer("ofaire")
        pending["assessments"].append(new)

        path = self.root / "pending.json"
        update_fairness.write_json(path, pending)

        responses = {**self.current, "ofaire": new}

        self.assertEqual(
            self.run_update(responses, pending_history=path), 0
        )

        history = update_fairness.read_json(self.root / "history.json")
        latest = update_fairness.read_json(self.root / "latest.json")

        self.assertEqual(
            history["assessments"],
            self.history["assessments"] + [new],
        )
        self.assertIn(new, latest["assessments"])

    def test_pending_history_preserved_on_failure(self):
        pending = copy.deepcopy(self.history)
        pending["assessments"].append(self.newer("ofaire"))

        path = self.root / "pending.json"
        update_fairness.write_json(path, pending)

        before = self.snapshot()
        pending_before = path.read_bytes()

        responses = {
            "ofaire": self.newer("ofaire"),
            "foops": None,
        }

        self.assertEqual(
            self.run_update(responses, pending_history=path), 1
        )
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(path.read_bytes(), pending_before)

    def test_pending_history_dry_run(self):
        pending = copy.deepcopy(self.history)
        new = self.newer("ofaire")
        pending["assessments"].append(new)

        path = self.root / "pending.json"
        update_fairness.write_json(path, pending)

        before = self.snapshot()

        self.assertEqual(
            self.run_update(
                {**self.current, "ofaire": new},
                dry_run=True,
                pending_history=path,
            ),
            0,
        )
        self.assertEqual(self.snapshot(), before)

    def test_dry_run_preserves_files(self):
        before = self.snapshot()
        self.assertEqual(self.run_update({**self.current, "ofaire": self.newer("ofaire")}, dry_run=True), 0)
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
