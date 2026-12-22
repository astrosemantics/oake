#!/usr/bin/env python3
"""Collect, validate and archive OAKE FAIR assessments."""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "fairness.json"

COLLECTORS = {
    "ofaire": "collect_ofaire.py",
    "foops": "collect_foops.py",
}

COMPARISON_FIELDS = (
    "evaluator",
    "ontology_version",
    "score",
    "max_assessable",
    "max_theoretical",
    "reported_percentage",
    "criteria",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    """Write JSON atomically to protect existing data."""

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = path.with_suffix(path.suffix + ".tmp")

    temporary.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    temporary.replace(path)

def merge_histories(history, pending, validator):
    """Merge committed and pending assessments without duplicates."""

    validator.validate(history)
    validator.validate(pending)

    for field in ("ontology", "schema_version"):
        if history[field] != pending[field]:
            raise ValueError(f"Incompatible history: {field}")

    merged = {
        **history,
        "assessments": list(history["assessments"]),
    }

    for assessment in pending["assessments"]:
        validate_assessment(assessment)

        if not any(
            unchanged(existing, assessment)
            for existing in merged["assessments"]
        ):
            merged["assessments"].append(assessment)

    validator.validate(merged)

    return merged

def collect(key, config):
    """Execute a collector with retries."""

    evaluator = config["evaluators"][key]
    collection = config["collection"]

    timeout = evaluator.get(
        "timeout_seconds",
        collection.get("timeout_seconds", 180),
    )

    retries = max(1, collection.get("max_retries", 3))

    command = [
        sys.executable,
        str(ROOT / "scripts" / COLLECTORS[key]),
    ]

    for attempt in range(1, retries + 1):
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=timeout + 30,
                check=True,
            )

            assessment = json.loads(result.stdout)

            if assessment["evaluator"] != evaluator["name"]:
                raise ValueError("Unexpected evaluator")

            return assessment

        except (
            subprocess.SubprocessError,
            ValueError,
            KeyError,
        ) as error:

            print(
                f"{key}: attempt {attempt}/{retries} failed: {error}",
                file=sys.stderr,
            )

            if attempt < retries:
                time.sleep(5 * attempt)

    return None


def version_key(assessment):
    return tuple(
        int(part)
        for part in assessment["ontology_version"].split(".")
    )


def latest_assessment(assessments, evaluator):
    """Return the latest assessment for an evaluator."""

    candidates = [
        (index, item)
        for index, item in enumerate(assessments)
        if item["evaluator"] == evaluator
    ]

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda pair: (
            version_key(pair[1]),
            pair[1]["observed_at"] or "",
            pair[0],
        ),
    )[1]


def unchanged(previous, current):
    """Ignore collection dates when comparing results."""

    if previous is None:
        return False

    return all(
        previous.get(field) == current.get(field)
        for field in COMPARISON_FIELDS
    )


def validate_assessment(assessment):
    """Check numerical consistency."""

    if not (
        0 <= assessment["score"]
        <= assessment["max_assessable"]
        <= assessment["max_theoretical"]
    ):
        raise ValueError("Invalid assessment scores")

    for identifier, criterion in assessment["criteria"].items():
        if criterion["max1"] > criterion["max2"]:
            raise ValueError(
                f"Invalid maximum for {identifier}"
            )

        score = criterion["score"]

        if score is not None and not (
            0 <= score <= criterion["max1"]
        ):
            raise ValueError(
                f"Invalid score for {identifier}"
            )


def main():
    parser = argparse.ArgumentParser(
        description="Update the OAKE FAIR assessment history."
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Collect and validate without modifying files.",
    )

    parser.add_argument(
        "--pending-history",
        type=Path,
        help="Merge assessments from a pending automation branch.",
    )

    args = parser.parse_args()

    config = read_json(CONFIG_PATH)

    history_path = ROOT / config["output"]["history"]
    latest_path = ROOT / config["output"]["latest"]
    schema_path = ROOT / config["output"]["schema"]

    schema = read_json(schema_path)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    history = read_json(history_path)

    validator.validate(history)

    if history["ontology"] != config["ontology"]:
        raise ValueError("History ontology does not match configuration")

    pending_added = 0

    if args.pending_history is not None:
        previous_count = len(history["assessments"])

        pending = read_json(args.pending_history)

        history = merge_histories(
            history, pending, validator
        )

        pending_added = (
            len(history["assessments"]) - previous_count
        )

        print(f"Recovered pending assessments: {pending_added}")

    assessments = history["assessments"]

    added = 0
    failed = 0

    for key, evaluator in config["evaluators"].items():

        if not evaluator.get("enabled", False):
            continue

        if evaluator.get("collection_method") != "automatic":
            continue

        if key not in COLLECTORS:
            continue

        current = collect(key, config)

        if current is None:
            failed += 1
            continue

        try:
            validate_assessment(current)

            candidate = {
                **history,
                "assessments": assessments + [current],
            }

            validator.validate(candidate)

            previous = latest_assessment(
                assessments,
                evaluator["name"],
            )

            if (
                previous is not None
                and config["collection"].get(
                    "verify_ontology_version", True
                )
                and version_key(current) < version_key(previous)
            ):
                raise ValueError("Older ontology version returned")

            if (
                config["collection"].get(
                    "skip_unchanged_results", True
                )
                and unchanged(previous, current)
            ):
                print(f"{evaluator['name']}: unchanged")
                continue

            assessments.append(current)
            added += 1

            print(
                f"{evaluator['name']}: "
                f"new assessment for "
                f"v{current['ontology_version']} "
                f"({current['score']})"
            )

        except (ValueError, KeyError) as error:
            failed += 1
            print(str(error), file=sys.stderr)

        except Exception as error:
            failed += 1
            print(
                f"Validation failed: {error}",
                file=sys.stderr,
            )

    latest = {
        "schema_version": history["schema_version"],
        "ontology": history["ontology"],
        "assessments": [],
    }

    for evaluator in config["evaluators"].values():
        assessment = latest_assessment(
            assessments,
            evaluator["name"],
        )

        if assessment is not None:
            latest["assessments"].append(assessment)

    validator.validate(history)
    validator.validate(latest)

    if not args.dry_run and failed == 0:
        if added or pending_added:
            write_json(history_path, history)

        if not latest_path.exists() or read_json(latest_path) != latest:
            write_json(latest_path, latest)

    print(f"New assessments: {added}")
    print(f"Failed collections: {failed}")
    print(f"Total assessments: {len(assessments)}")

    if args.dry_run:
        print("Dry run: no files modified.")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
