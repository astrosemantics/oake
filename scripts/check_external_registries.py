"""Monitor external ontology registries."""

import json
import re
import sys
import os
import time
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "external_registries.json"
REPORT_PATH = ROOT / "registry-monitoring-report.json"

MONITORING_REPORT = {
    "schema_version": "1.0",
    "generated_at": None,
    "ontology": {},
    "release": {},
    "registries": {},
    "fairness": {},
    "checks": []
}


class FetchError(Exception):
    def __init__(self, url, error, temporary):
        super().__init__(f"{url}: {error}")
        self.temporary = temporary


def retry_delay(error, attempt):
    delay = 5 * 2 ** attempt
    if isinstance(error, HTTPError):
        headers = error.headers or {}
        value = headers.get("Retry-After")
        if value:
            try:
                delay = max(delay, float(value))
            except ValueError:
                try:
                    delay = max(delay, (parsedate_to_datetime(value) -
                                         datetime.now(timezone.utc)).total_seconds())
                except (ValueError, TypeError, OverflowError):
                    pass
        if headers.get("X-RateLimit-Remaining") == "0":
            try:
                delay = max(delay, float(headers["X-RateLimit-Reset"]) - time.time())
            except (KeyError, ValueError, TypeError):
                pass
    return delay


def fetch(url, timeout, as_json=True, api_key=None, as_text=False,
          method="GET", payload=None):
    headers = {"User-Agent": "Ontology-Registry-Monitor/1.1"}
    if as_json:
        headers["Accept"] = "application/json"
    if url.startswith("https://api.github.com/"):
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"

    if api_key:
        if not url.startswith("https://data.ontoportal-astro.eu/"):
            raise ValueError("Invalid OntoPortal-Astro API URL")
        headers["Authorization"] = f"apikey token={api_key}"
    
    body = None

    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        
    for attempt in range(3):
        try:
            request = Request(
                url,
                data=body,
                headers=headers,
                method=method
            )
            if api_key:
                request.remove_header("Authorization")
                request.add_unredirected_header(
                    "Authorization", f"apikey token={api_key}"
                )
            with urlopen(request, timeout=timeout) as response: 
                if as_text:
                    charset = response.headers.get_content_charset() or "utf-8"
                    return response.read().decode(charset)

                if as_json:
                    return json.load(response)

                return response.read(1)
        except (HTTPError, URLError, TimeoutError, ConnectionError) as error:
            if isinstance(error, HTTPError):
                h = error.headers or {}
                temporary = (error.code in (408, 429) or 500 <= error.code < 600
                             or (error.code == 403 and (
                                 h.get("X-RateLimit-Remaining") == "0"
                                 or h.get("Retry-After")
                                 or "rate limit" in str(error.reason).lower())))
            else:
                temporary = True
            if not temporary or attempt == 2 or method.upper() == "POST":
                raise FetchError(url, error, temporary) from error
            delay = retry_delay(error, attempt)
            if delay > 60:
                raise FetchError(url, f"{error}; retry deferred ({delay:.0f}s)", True) from error
            report("RETRY", "HTTP request", f"{url}: {error}; retry in {delay:.0f}s")
            time.sleep(delay)


def fetch_json(url, timeout):
    return fetch(url, timeout)


def normalize_version(version):
    return version.strip().lstrip("vV")


def version_key(version):
    return tuple(
        int(part)
        for part in normalize_version(version).split(".")
    )


def report(status, check, message):
    print(f"[{status}] {check}: {message}")

    MONITORING_REPORT["checks"].append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "check": check,
        "message": str(message)
    })


def check_lov(config, release):
    ontology = config["ontology"]
    monitoring = config["monitoring"]
    lov = config["registries"]["lov"]
    timeout = monitoring["request_timeout_seconds"]

    api_url = lov["api_url"].format(
        prefix=ontology["prefix"]
    )

    try:
        data = fetch_json(api_url, timeout)
    except FetchError as error:
        report("UNAVAILABLE" if error.temporary else "WARNING", "LOV availability", str(error))
        return
    report("PASS", "LOV availability", "API accessible")

    if data.get("uri") == ontology["uri"]:
        report("PASS", "Ontology identity", data["uri"])
    else:
        report("ERROR", "Ontology identity", "URI mismatch")

    published_version = normalize_version(release["tag_name"]) if release else None

    versions = [
        item for item in data.get("versions", [])
        if re.fullmatch(
            r"[vV]?\d+\.\d+\.\d+",
            item.get("name") or ""
        )
    ]
    indexed_version = None
    if versions:
        latest = max(
            versions,
            key=lambda item: version_key(item["name"])
        )

        indexed_version = normalize_version(latest["name"])

        report("INFO", "Published version", published_version)
        report("INFO", "LOV indexed version", indexed_version)

        if release is None:
            report("UNAVAILABLE", "Version synchronization", "GitHub release unavailable")
        else:
            published_at = datetime.fromisoformat(
                release["published_at"].replace("Z", "+00:00")
            )

            elapsed = (
                datetime.now(timezone.utc) - published_at
            ).total_seconds() / 3600

            if indexed_version == published_version:
                report("PASS", "Version synchronization", "Up to date")
            elif version_key(indexed_version) < version_key(published_version):
                if elapsed < monitoring["grace_period_hours"]:
                    report("PENDING", "Version synchronization",
                           "Within grace period")
                else:
                    report("WARNING", "Version synchronization",
                           "LOV version is outdated")
            else:
                report("WARNING", "Version synchronization",
                       "LOV version is newer than GitHub release")

        archive_url = latest.get("fileURL")

        if archive_url:
            try:
                fetch(archive_url, timeout, as_json=False)

                report("PASS", "Archived distribution", archive_url)

            except FetchError as error:
                report("UNAVAILABLE" if error.temporary else "WARNING", "Archived distribution", str(error))
        else:
            report("WARNING", "Archived distribution", "Missing URL")

    else:
        report("WARNING", "Indexed version",
               "No recognizable semantic version")

    source_url = data.get("isDefinedBy", "")

    if re.search(r"/v?\d+\.\d+\.\d+/", source_url):
        report("WARNING", "Source URL",
               f"Version-specific URL: {source_url}")
    elif source_url:
        report("INFO", "Source URL", source_url)
    else:
        report("WARNING", "Source URL", "Missing URL")

    if data.get("license"):
        report("PASS", "License metadata", str(data["license"]))
    else:
        report("WARNING", "License metadata",
               "No license declared in LOV metadata")

    report("INFO", "Last LOV update",
           data.get("lastModifiedInLOVAt", "Unknown"))

    MONITORING_REPORT["registries"]["lov"] = {
        "name": lov["name"],
        "record_url": lov["record_url"],
        "api_url": api_url,
        "ontology_uri": data.get("uri"),
        "indexed_version": indexed_version,
        "last_modified": data.get("lastModifiedInLOVAt"),
        "source_url": data.get("isDefinedBy"),
        "license": data.get("license"),
        "versions": data.get("versions", [])
    }


def check_ontoportal_astro(config, release):
    ontology = config["ontology"]
    monitoring = config["monitoring"]
    registry = config["registries"]["ontoportal_astro"]
    timeout = monitoring["request_timeout_seconds"]

    api_key = os.environ.get(registry["api_key_env"])

    if not api_key:
        report("WARNING", "OntoPortal-Astro availability",
               "API key missing")
        return

    api_url = registry["api_url"].format(
        acronym=registry["acronym"]
    )

    try:
        data = fetch(api_url, timeout, api_key=api_key)
    except FetchError as error:
        report("UNAVAILABLE" if error.temporary else "WARNING",
               "OntoPortal-Astro availability", str(error))
        return

    report("PASS", "OntoPortal-Astro availability",
           "API accessible")

    if data.get("URI") == ontology["uri"]:
        report("PASS", "OntoPortal-Astro identity", data["URI"])
    else:
        report("ERROR", "OntoPortal-Astro identity",
               "URI mismatch")
        return

    indexed_version = normalize_version(data.get("version") or "")

    report("INFO", "OntoPortal-Astro indexed version",
           indexed_version or "Unknown")

    if not re.fullmatch(r"\d+\.\d+\.\d+", indexed_version):
        report("WARNING", "OntoPortal-Astro synchronization",
               "No recognizable semantic version")

    elif release is None:
        report("UNAVAILABLE", "OntoPortal-Astro synchronization",
               "GitHub release unavailable")

    else:
        published_version = normalize_version(release["tag_name"])

        published_at = datetime.fromisoformat(
            release["published_at"].replace("Z", "+00:00")
        )

        elapsed = (
            datetime.now(timezone.utc) - published_at
        ).total_seconds() / 3600

        if indexed_version == published_version:
            report("PASS", "OntoPortal-Astro synchronization",
                   "Up to date")

        elif version_key(indexed_version) < version_key(published_version):
            if elapsed < monitoring["grace_period_hours"]:
                report("PENDING", "OntoPortal-Astro synchronization",
                       "Within grace period")
            else:
                report("WARNING", "OntoPortal-Astro synchronization",
                       "Indexed version is outdated")
        else:
            report("WARNING", "OntoPortal-Astro synchronization",
                   "Indexed version is newer than GitHub release")

    statuses = data.get("submissionStatus") or []

    report("INFO", "OntoPortal-Astro submission ID",
           data.get("submissionId", "Unknown"))

    report("INFO", "OntoPortal-Astro processing status",
           ", ".join(statuses) or "Unknown")

    if "INDEXED" in statuses:
        report("PASS", "OntoPortal-Astro indexing",
               "Ontology indexed")
    else:
        report("PENDING", "OntoPortal-Astro indexing",
               "Indexing not confirmed")

    if data.get("hasLicense"):
        report("PASS", "OntoPortal-Astro license",
               str(data["hasLicense"]))
    else:
        report("WARNING", "OntoPortal-Astro license",
               "No license declared")

    report("INFO", "OntoPortal-Astro modification date",
           data.get("modificationDate", "Unknown"))

    report("INFO", "OntoPortal-Astro source URL",
           data.get("pullLocation", "Unknown"))
    MONITORING_REPORT["registries"]["ontoportal_astro"] = {
        "name": registry["name"],
        "api_url": api_url,
        "ontology_uri": data.get("URI"),
        "indexed_version": indexed_version,
        "submission_id": data.get("submissionId"),
        "processing_status": statuses,
        "license": data.get("hasLicense"),
        "modification_date": data.get("modificationDate"),
        "source_url": data.get("pullLocation")
    }

def extract_fair_question_scores(html):
    pattern = (
        r"<div\b[^>]*\bid=['\"]([FAIR]\d+Q\d+)['\"][^>]*>"
        r"(?:(?!<div\b[^>]*\bid=['\"][FAIR]\d+Q\d+['\"]).)*?"
        r"<span\b[^>]*class=['\"]badge badge-pill badge-light['\"][^>]*>"
        r"\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*</span>"
    )

    scores = {}

    for question, obtained, maximum in re.findall(pattern, html, re.DOTALL):
        if question in scores:
            raise ValueError(f"Duplicate FAIR question: {question}")

        scores[question] = {
            "obtained": float(obtained),
            "maximum": float(maximum)
        }

    return scores

def extract_fair_criterion_scores(html):
    pattern = (
        r"<div\b[^>]*\bid=['\"]([FAIR]\d+)['\"][^>]*>"
        r"(?:(?!<div\b[^>]*\bid=['\"][FAIR]\d+['\"]).)*?"
        r"<h5\b[^>]*>(.*?)</h5>"
    )

    bar_pattern = (
        r"<div\b[^>]*class=['\"]progress-bar "
        r"bg-(obtained|not-obtained|non-applicable)_color"
        r"['\"][^>]*>\s*(\d+(?:\.\d+)?)"
        r"\s*\((\d+(?:\.\d+)?)%\)\s*</div>"
    )

    scores = {}

    for criterion, block in re.findall(pattern, html, re.DOTALL):
        bars = re.findall(bar_pattern, block)

        if not bars:
            continue

        values = {
            kind: float(value)
            for kind, value, percentage in bars
        }

        obtained = values.get("obtained", 0.0)
        not_obtained = values.get("not-obtained", 0.0)
        non_applicable = values.get("non-applicable", 0.0)

        max1 = round(obtained + not_obtained, 2)
        max2 = round(max1 + non_applicable, 2)

        scores[criterion] = {
            "obtained": obtained,
            "not_obtained": not_obtained,
            "non_applicable": non_applicable,
            "max1": max1,
            "max2": max2,
            "percentage_max1": round(100 * obtained / max1, 2) if max1 else None,
            "percentage_max2": round(100 * obtained / max2, 2) if max2 else None,
            "percentage": next(
                (float(p) for k, v, p in bars if k == "obtained"),
                0.0
            )
        }

    return scores

def load_fair_reference(config):
    registry = config["registries"]["ontoportal_astro"]
    timeout = config["monitoring"]["request_timeout_seconds"]
    url = registry.get("fair_config_url")

    if not url:
        report("WARNING", "O'FAIRe reference",
               "Configuration URL missing")
        return None

    try:
        data = fetch_json(url, timeout)
    except (FetchError, ValueError) as error:
        report("UNAVAILABLE", "O'FAIRe reference", str(error))
        return None

    reference = {}

    def extract_criteria(node):
        if not isinstance(node, dict):
            return

        for key, value in node.items():
            if not isinstance(value, dict):
                continue

            
            if (
                re.fullmatch(r"[FAIR]\d+(?:\.\d+)?", key)
                and "maxCredits" in value
                and "portalMaxCredits" in value
            ):
                criterion = key.replace(".", "")

                if criterion in reference:
                    raise ValueError(f"Duplicate criterion: {criterion}")

                reference[criterion] = {
                    "max1": float(value["portalMaxCredits"]),
                    "max2": float(value["maxCredits"])
                }
            else:
                extract_criteria(value)

    try:
        extract_criteria(data)
    except (ValueError, TypeError) as error:
        report("WARNING", "O'FAIRe reference", str(error))
        return None

    expected = {
        "F1", "F2", "F3", "F4",
        "A1", "A11", "A12", "A2",
        "I1", "I2", "I3",
        "R1", "R11", "R12", "R13"
    }

    if set(reference) != expected:
        report("WARNING", "O'FAIRe reference",
               f"Unexpected criterion set: {sorted(reference)}")
        return None

    report("PASS", "O'FAIRe reference",
           f"{len(reference)} criteria loaded")

    report("INFO", "O'FAIRe reference source", url)

    for criterion, score in reference.items():
        report("INFO", f"O'FAIRe reference {criterion}",
               f"MAX1: {score['max1']} | MAX2: {score['max2']}")

    max1 = sum(s["max1"] for s in reference.values())
    max2 = sum(s["max2"] for s in reference.values())

    report("INFO", "O'FAIRe reference GLOBAL",
           f"MAX1: {max1} | MAX2: {max2}")

    return reference

def compare_fair_reference(criteria, reference):
    if reference is None:
        report("WARNING", "O'FAIRe reference comparison",
               "Reference unavailable")
        return None

    if set(criteria) != set(reference):
        report("WARNING", "O'FAIRe reference comparison",
               "Criterion sets do not match")
        return None

    anomalies = 0
    tolerance = 0.02

    for criterion, observed in criteria.items():
        expected = reference[criterion]

        for key in ("max1", "max2"):
            delta = observed[key] - expected[key]

            if abs(delta) > tolerance:
                anomalies += 1
                report(
                    "WARNING",
                    f"O'FAIRe reference {criterion} {key.upper()}",
                    f"Observed: {observed[key]} | "
                    f"Reference: {expected[key]} | "
                    f"Delta: {delta:+.2f}"
                )

        if observed["obtained"] > expected["max1"] + tolerance:
            anomalies += 1
            report(
                "WARNING",
                f"O'FAIRe reference {criterion}",
                f"Obtained score {observed['obtained']} "
                f"exceeds reference MAX1 {expected['max1']}"
            )

    if anomalies == 0:
        report("PASS", "O'FAIRe reference comparison",
               "No discrepancies detected")
    else:
        report("WARNING", "O'FAIRe reference comparison",
               f"{anomalies} discrepancies detected")

    return anomalies

def validate_fair_scores(scores, criteria):
    anomalies = 0
    tolerance = 0.02

    for question, score in scores.items():
        obtained = score["obtained"]
        maximum = score["maximum"]

        if obtained < 0 or obtained > maximum + tolerance:
            anomalies += 1
            report("WARNING", f"O'FAIRe consistency {question}",
                   f"Invalid score: {obtained} / {maximum}")

    for criterion, score in criteria.items():
        obtained = score["obtained"]
        max1 = score["max1"]
        max2 = score["max2"]

        if not 0 <= obtained <= max1 + tolerance:
            anomalies += 1
            report("WARNING", f"O'FAIRe consistency {criterion}",
                   f"Obtained score exceeds MAX1: {obtained} / {max1}")

        if max1 > max2 + tolerance:
            anomalies += 1
            report("WARNING", f"O'FAIRe consistency {criterion}",
                   f"MAX1 exceeds MAX2: {max1} / {max2}")

    if anomalies == 0:
        report("PASS", "O'FAIRe internal score consistency",
               "No internal score-bound anomalies detected")
    else:
        report("WARNING", "O'FAIRe internal score consistency",
               f"{anomalies} anomalies detected")

    return anomalies



def check_fair_report(config, release):
    registry = config["registries"]["ontoportal_astro"]
    timeout = config["monitoring"]["request_timeout_seconds"]

    url = registry["fair_report_url"].format(
        acronym=registry["acronym"]
    )

    try:
        html = fetch(url, timeout, as_json=False, as_text=True)
    except FetchError as error:
        report("UNAVAILABLE", "O'FAIRe report", str(error))
        return

    if not html.strip():
        report("WARNING", "O'FAIRe report", "Empty report")
        return

    report("PASS", "O'FAIRe report", "HTML retrieved")
    report("INFO", "O'FAIRe report size",
           f"{len(html)} characters")
    # Identify the ontology version evaluated by O'FAIRe
    namespace = config["ontology"]["uri"].rstrip("/") + "/"

    pattern = (
        r"owl:versionIRI\s*</span>\s*<span[^>]*>\s*"
        + re.escape(namespace)
        + r"(\d+\.\d+\.\d+)\s*</span>"
    )

    versions = set(re.findall(pattern, html))

    if len(versions) == 1:
        evaluated_version = versions.pop()
        report("INFO", "O'FAIRe evaluated version",
               evaluated_version)

        scores = extract_fair_question_scores(html)

        report("INFO", "O'FAIRe questions extracted",
               str(len(scores)))

        for question, score in scores.items():
            report("INFO", f"O'FAIRe {question}",
                   f"{score['obtained']} / {score['maximum']}")

        criteria = extract_fair_criterion_scores(html)
        consistency_anomalies = validate_fair_scores(scores, criteria)
        reference = load_fair_reference(config)
        reference_anomalies = compare_fair_reference(criteria, reference)

        MONITORING_REPORT["fairness"]["ofaire"] = {
            "source_url": url,
            "evaluated_version": evaluated_version,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "questions": scores,
            "criteria": criteria,
            "reference": {
                "source_url": registry.get("fair_config_url"),
                "criteria": reference
            },
            "validation": {
                "consistency_anomalies": consistency_anomalies,
                "reference_anomalies": reference_anomalies
            }
        }

        report("INFO", "O'FAIRe criteria extracted",
               str(len(criteria)))

        for criterion, score in criteria.items():
            report("INFO", f"O'FAIRe {criterion}",
                   f"{score['obtained']} / {score['max1']} (MAX1: {score['percentage_max1']}%) | "
                   f"{score['obtained']} / {score['max2']} (MAX2: {score['percentage_max2']}%)")

        expected_criteria = {
            "F1", "F2", "F3", "F4",
            "A1", "A11", "A12", "A2",
            "I1", "I2", "I3",
            "R1", "R11", "R12", "R13"
        }

        if set(criteria) == expected_criteria:
            totals = {}

            for principle in ("F", "A", "I", "R"):
                selected = [
                    score for criterion, score in criteria.items()
                    if criterion.startswith(principle)
                ]

                totals[principle] = {
                    key: round(sum(s[key] for s in selected), 2)
                    for key in ("obtained", "max1", "max2")
                }

            totals["GLOBAL"] = {
                key: round(sum(s[key] for s in totals.values()), 2)
                for key in ("obtained", "max1", "max2")
            }

            for principle, score in totals.items():
                obtained = score["obtained"]
                max1 = score["max1"]
                max2 = score["max2"]

                pct1 = round(100 * obtained / max1, 2) if max1 else 0
                pct2 = round(100 * obtained / max2, 2) if max2 else 0
                score["percentage_max1"] = pct1
                score["percentage_max2"] = pct2

                report("INFO", f"O'FAIRe {principle}",
                       f"{obtained} / {max1} (MAX1: {pct1}%) | "
                       f"{obtained} / {max2} (MAX2: {pct2}%)")
                
            MONITORING_REPORT["fairness"]["ofaire"]["totals"] = totals
      
        else:
            report("WARNING", "O'FAIRe totals",
                   "Incomplete or unexpected criterion set")
        
        if release is None:
            report("UNAVAILABLE", "O'FAIRe synchronization",
                   "GitHub release unavailable")
        else:
            published_version = normalize_version(release["tag_name"])

            published_at = datetime.fromisoformat(
                release["published_at"].replace("Z", "+00:00")
            )

            elapsed = (
                datetime.now(timezone.utc) - published_at
            ).total_seconds() / 3600

            if evaluated_version == published_version:
                report("PASS", "O'FAIRe synchronization",
                       "Up to date")

            elif version_key(evaluated_version) < version_key(published_version):
                if elapsed < config["monitoring"]["grace_period_hours"]:
                    report("PENDING", "O'FAIRe synchronization",
                           "Within grace period")
                else:
                    report("WARNING", "O'FAIRe synchronization",
                           "Evaluated version is outdated")
            else:
                report("WARNING", "O'FAIRe synchronization",
                       "Evaluated version is newer than GitHub release")
    else:
        report("WARNING", "O'FAIRe evaluated version",
               "Missing or ambiguous version IRI")

def check_foops(config, release):
    ontology = config["ontology"]
    registry = config["registries"]["foops"]

    url = registry["api_url"]
    timeout = registry["request_timeout_seconds"]

    try:
        data = fetch(
            url,
            timeout,
            method=registry["request_method"],
            payload={
                "ontologyUri": ontology["uri"]
            }
        )
    except (FetchError, ValueError) as error:
        report("UNAVAILABLE", "FOOPS! availability", str(error))
        return

    if not isinstance(data, dict):
        report("WARNING", "FOOPS! response",
               "Unexpected response format")
        return

    report("PASS", "FOOPS! availability",
           "API response retrieved")
    
    if data.get("ontology_URI") != ontology["uri"]:
        report("ERROR", "FOOPS! ontology identity",
               "Missing or unexpected ontology URI")
        return

    report("PASS", "FOOPS! ontology identity",
           data["ontology_URI"])

    checks = data.get("checks")

    if (
        not isinstance(checks, list)
        or not checks
        or not all(isinstance(check, dict) for check in checks)
    ):
        report("WARNING", "FOOPS! checks",
               "Missing or invalid assessment checks")
        return

    evaluated_version = None

    for check in checks:
        if check.get("abbreviation") == "VER1":
            explanation = check.get("explanation")

            if not isinstance(explanation, str):
                continue

            match = re.search(
                r"Version info found \((\d+\.\d+\.\d+)\)",
                explanation
            )
            if match:
                evaluated_version = match.group(1)

            break

    if evaluated_version:
        report("INFO", "FOOPS! evaluated version",
               evaluated_version)
    else:
        report("WARNING", "FOOPS! evaluated version",
               "Version could not be identified")

    if release is None:
        report("UNAVAILABLE", "FOOPS! synchronization",
               "GitHub release unavailable")

    elif evaluated_version is None:
        report("WARNING", "FOOPS! synchronization",
               "Evaluated version unknown")

    else:
        published_version = normalize_version(release["tag_name"])

        if evaluated_version == published_version:
            report("PASS", "FOOPS! synchronization",
                   "Up to date")

        else:
            report("WARNING", "FOOPS! synchronization",
                   f"Evaluated: {evaluated_version} | "
                   f"Published: {published_version}")
    
    report("INFO", "FOOPS! checks retrieved",
           str(len(checks)))

    scores = {}

    for check in checks:
        abbreviation = check.get("abbreviation")
        passed = check.get("total_passed_tests")
        maximum = check.get("total_tests_run")
        principle = check.get("principle_id", "")

        if (
            not isinstance(abbreviation, str)
            or not abbreviation
            or abbreviation in scores
            or type(passed) not in (int, float)
            or type(maximum) not in (int, float)
            or maximum <= 0
            or not 0 <= passed <= maximum
            or not isinstance(principle, str)
            or not principle
            or principle[0] not in "FAIR"
        ):
            report("WARNING", "FOOPS! individual score",
                   f"Invalid or duplicate check: {abbreviation}")
            continue

        obtained = passed / maximum

        scores[abbreviation] = {
            "principle": principle,
            "status": check.get("status"),
            "title": check.get("title"),
            "explanation": check.get("explanation"),
            "passed_tests": passed,
            "total_tests": maximum,
            "obtained": obtained,
            "maximum": 1.0,
            "percentage": round(100 * obtained, 2)
        }

        report("INFO", f"FOOPS! {abbreviation}",
               f"{passed} / {maximum} ({100 * obtained:.2f}%)")

    totals = {}

    for principle in ("F", "A", "I", "R"):
        selected = [
            score for score in scores.values()
            if score["principle"].startswith(principle)
        ]

        obtained = sum(s["obtained"] for s in selected)
        maximum = sum(s["maximum"] for s in selected)

        totals[principle] = {
            "obtained": obtained,
            "maximum": maximum,
            "percentage": round(100 * obtained / maximum, 2)
            if maximum else None
        }

    obtained = sum(s["obtained"] for s in totals.values())
    maximum = sum(s["maximum"] for s in totals.values())

    totals["GLOBAL"] = {
        "obtained": obtained,
        "maximum": maximum,
        "percentage": round(100 * obtained / maximum, 2)
        if maximum else None
    }

    for principle, score in totals.items():
        report("INFO", f"FOOPS! {principle}",
               f"{score['obtained']:.4f} / "
               f"{score['maximum']} ({score['percentage']}%)")
    
    report("INFO", "FOOPS! overall score",
           data.get("overall_score", "Unknown"))

    anomalies = 0

    if len(scores) != len(checks) or len(scores) != 24:
        anomalies += 1
        report("WARNING", "FOOPS! completeness",
               f"{len(scores)} valid checks / "
               f"{len(checks)} received / 24 expected")
    else:
        report("PASS", "FOOPS! completeness",
               "All 24 checks extracted")

    api_score = data.get("overall_score")

    if (
        isinstance(api_score, (int, float))
        and 0 <= api_score <= 1
        and maximum > 0
    ):
        calculated_score = obtained / maximum
        delta = abs(api_score - calculated_score)

        if delta <= 0.0001:
            report("PASS", "FOOPS! score consistency",
                   "Calculated score matches API score")
        else:
            anomalies += 1
            report("WARNING", "FOOPS! score consistency",
                   f"API: {api_score:.6f} | "
                   f"Calculated: {calculated_score:.6f}")
    else:
        anomalies += 1
        report("WARNING", "FOOPS! score consistency",
               "Unable to compare scores")

    MONITORING_REPORT["fairness"]["foops"] = {
        "source_url": url,
        "requested_ontology_uri": ontology["uri"],
        "ontology_uri": data.get("ontology_URI"),
        "evaluated_version": evaluated_version,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "api_score": api_score,
        "checks_count": len(checks),
        "scores": scores,
        "totals": totals,
        "validation": {
            "anomalies": anomalies,
            "valid_checks": len(scores),
            "expected_checks": 24
        },
        "raw_response": data
    }

def main():
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)
    MONITORING_REPORT["generated_at"] = datetime.now(timezone.utc).isoformat()
    MONITORING_REPORT["ontology"] = config["ontology"].copy()

    repository = config["ontology"]["github_repository"]
    timeout = config["monitoring"]["request_timeout_seconds"]

    print("External ontology registries monitoring")
    print("=" * 50)

    try:
        release = fetch_json(
            f"https://api.github.com/repos/{repository}/releases/latest",
            timeout
        )
        MONITORING_REPORT["release"] = {
            "version": normalize_version(release.get("tag_name", "")),
            "tag": release.get("tag_name"),
            "published_at": release.get("published_at"),
            "url": release.get("html_url")
        }
    except FetchError as error:
        report("UNAVAILABLE" if error.temporary else "ERROR", "GitHub release", str(error))
        release = None

    if config["registries"]["lov"]["enabled"]:
        check_lov(config, release)
    if config["registries"]["ontoportal_astro"]["enabled"]:
        check_ontoportal_astro(config, release)
        check_fair_report(config, release)

    return 0 if release is not None else 1


if __name__ == "__main__":
    try:
        exit_code = main()
    except Exception as error:
        report("ERROR", "Monitoring", str(error))
        exit_code = 1
    finally:
        try:
            with REPORT_PATH.open("w", encoding="utf-8") as file:
                json.dump(
                    MONITORING_REPORT,
                    file,
                    indent=2,
                    ensure_ascii=False
                )
            print(f"JSON report generated: {REPORT_PATH.name}")
        except Exception as error:
            report("ERROR", "JSON export", str(error))
            exit_code = 1

    sys.exit(exit_code)
