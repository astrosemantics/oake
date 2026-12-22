"""Collect and normalize FOOPS! assessments for OAKE."""

import argparse
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config/fairness.json"
API_URL = "https://foops.linkeddata.es/assessOntology"


def fetch_assessment(ontology_uri, timeout=180):
    """Retrieve a FOOPS! assessment."""

    payload = json.dumps({
        "ontologyUri": ontology_uri
    }).encode("utf-8")

    request = Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST"
    )

    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def extract_version(checks):
    """Extract the assessed ontology version."""

    for check in checks:
        if check.get("abbreviation") == "VER1":
            explanation = check.get("explanation", "")
            match = re.search(
                r"Version info found\s*\(([^)]+)\)",
                explanation
            )

            if match:
                version = match.group(1).strip()

                if re.fullmatch(r"\d+\.\d+\.\d+", version):
                    return version

    raise ValueError("Ontology version could not be verified.")


def normalize_assessment(raw, ontology_uri, observed_at):
    """Convert the FOOPS! response to the OAKE history format."""

    if raw.get("ontology_URI") != ontology_uri:
        raise ValueError("Unexpected ontology URI.")

    if raw.get("resource_found") != "ontology":
        raise ValueError("FOOPS! did not identify an ontology.")

    checks = raw.get("checks", [])

    if not checks:
        raise ValueError("No FOOPS! checks returned.")

    version = extract_version(checks)
    criteria = {}

    for check in checks:
        identifier = check["abbreviation"]
        passed = check["total_passed_tests"]
        total = check["total_tests_run"]

        if identifier in criteria:
            raise ValueError(f"Duplicate criterion: {identifier}")

        if total <= 0 or not 0 <= passed <= total:
            raise ValueError(f"Invalid test counts: {identifier}")

        criteria[identifier] = {
            "score": passed / total,
            "max1": 1,
            "max2": 1
        }

    maximum = len(criteria)
    score = sum(item["score"] for item in criteria.values())

    overall = float(raw["overall_score"])

    if not 0 <= overall <= 1:
        raise ValueError("Invalid FOOPS! overall score.")

    if not math.isclose(
        score / maximum,
        overall,
        abs_tol=0.00001
    ):
        raise ValueError("Inconsistent FOOPS! scores.")

    return {
        "evaluator": "FOOPS!",
        "ontology_version": version,
        "observed_at": observed_at,
        "date_precision": "day",
        "source": API_URL,
        "collection_method": "automatic",
        "score": round(score, 8),
        "max_assessable": maximum,
        "max_theoretical": maximum,
        "reported_percentage": round(overall * 100, 4),
        "criteria": criteria
    }


def main():
    parser = argparse.ArgumentParser(
        description="Collect an OAKE FOOPS! assessment."
    )

    parser.add_argument("--input", type=Path)
    parser.add_argument("--observed-at")
    parser.add_argument("--output", type=Path)

    args = parser.parse_args()

    config = json.loads(
        CONFIG_PATH.read_text(encoding="utf-8")
    )

    ontology_uri = config["ontology"]["uri"]

    if args.input:
        if not args.observed_at:
            parser.error("--input requires --observed-at")

        raw = json.loads(
            args.input.read_text(encoding="utf-8-sig")
        )
    else:
        raw = fetch_assessment(ontology_uri)

    observed_at = (
        args.observed_at
        or datetime.now(timezone.utc).date().isoformat()
    )

    datetime.strptime(observed_at, "%Y-%m-%d")

    assessment = normalize_assessment(
        raw,
        ontology_uri,
        observed_at
    )

    result = json.dumps(
        assessment,
        indent=2,
        ensure_ascii=False
    )

    if args.output:
        args.output.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        args.output.write_text(
            result + "\n",
            encoding="utf-8"
        )
    else:
        print(result)


if __name__ == "__main__":
    main()
