#!/usr/bin/env python3
"""Collect and normalize O'FAIRe assessments from OntoPortal-Astro."""

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "fairness.json"

API_URL = (
    "https://ontoportal-astro.eu/ajax/"
    "fair_score/json/?ontologies=OAKE"
)


def fetch_assessment(url, timeout=180):
    """Retrieve the O'FAIRe assessment."""

    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "OAKE-FAIRness-Monitor/1.0",
        },
    )

    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def extract_questions(data):
    """Flatten the detailed O'FAIRe questions."""

    questions = {}

    for group in data["criteria"]["questions"]:
        for identifier, question in group.items():
            if identifier in questions:
                raise ValueError(f"Duplicate question: {identifier}")

            questions[identifier] = question

    return questions


def extract_version(questions, ontology_uri):
    """Identify and verify the assessed ontology version."""

    version = questions["R1.2Q4"]["properties"]["owl:versionInfo"]
    version_uri = questions["F1Q4"]["properties"]["owl:versionIRI"]
    actual_uri = questions["F1Q1"]["properties"]["owl:ontologyIRI"]

    if actual_uri.rstrip("/") != ontology_uri.rstrip("/"):
        raise ValueError("Unexpected ontology URI")

    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Invalid ontology version: {version}")

    expected_uri = f"{ontology_uri.rstrip('/')}/{version}"

    if version_uri != expected_uri:
        raise ValueError("Inconsistent ontology version URI")

    return version


def normalize(data, ontology_uri, observed_at, source):
    """Convert an O'FAIRe response into a normalized assessment."""

    questions = extract_questions(data)
    version = extract_version(questions, ontology_uri)

    if data["resourceCount"] != 1:
        raise ValueError("Expected exactly one ontology")

    principles = data["principles"]

    score = float(data["score"])
    max_assessable = sum(principles["portalMaxCredits"])
    max_theoretical = float(data["maxCredits"])
    reported_percentage = float(data["normalizedScore"])

    if not 0 <= score <= max_assessable <= max_theoretical:
        raise ValueError("Invalid aggregate scores")

    if not math.isclose(
        score,
        sum(principles["scores"]),
        abs_tol=0.00001,
    ):
        raise ValueError("Inconsistent principle scores")

    if not math.isclose(
        max_theoretical,
        sum(principles["maxCredits"]),
        abs_tol=0.00001,
    ):
        raise ValueError("Inconsistent theoretical maximum")

    criteria = {}

    for identifier, question in questions.items():
        question_score = float(question["score"])
        max2 = float(question["maxCredits"])
        explanation = question.get("explanation", "").lower()

        unsupported = (
            "cannot be evaluated" in explanation
            or identifier == "F3Q1"
        )

        max1 = 0 if unsupported else max2

        if not 0 <= question_score <= max1 <= max2:
            raise ValueError(f"Invalid score for {identifier}")

        criteria[identifier] = {
            "score": question_score,
            "max1": max1,
            "max2": max2,
        }

    if not math.isclose(
        score,
        sum(item["score"] for item in criteria.values()),
        abs_tol=0.00001,
    ):
        raise ValueError("Inconsistent question scores")

    return {
        "evaluator": "O'FAIRe",
        "ontology_version": version,
        "observed_at": observed_at,
        "date_precision": "day",
        "source": source,
        "collection_method": "automatic",
        "score": score,
        "max_assessable": max_assessable,
        "max_theoretical": max_theoretical,
        "reported_percentage": reported_percentage,
        "criteria": criteria,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Collect O'FAIRe assessments for OAKE."
    )

    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--observed-at")

    args = parser.parse_args()

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    evaluator = config["evaluators"]["ofaire"]

    ontology_uri = config["ontology"]["uri"]
    api_url = evaluator.get("api_url", API_URL)
    timeout = evaluator.get("timeout_seconds", 180)

    if args.input and not args.observed_at:
        parser.error("--input requires --observed-at")

    observed_at = (
        args.observed_at
        or datetime.now(timezone.utc).date().isoformat()
    )

    datetime.strptime(observed_at, "%Y-%m-%d")

    if args.input:
        data = json.loads(
            args.input.read_text(encoding="utf-8-sig")
        )
    else:
        data = fetch_assessment(api_url, timeout)

    assessment = normalize(
        data,
        ontology_uri,
        observed_at,
        api_url,
    )

    output = json.dumps(
        assessment,
        ensure_ascii=False,
        indent=2,
    ) + "\n"

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
