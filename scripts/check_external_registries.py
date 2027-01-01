"""Monitor external ontology registries."""

import json
import re
import sys
import os
import time
from html.parser import HTMLParser
from urllib.parse import quote
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "external_registries.json"
REPORT_PATH = ROOT / "registry-monitoring-report.json"
HTTP_SETTINGS = {
    "max_attempts": 3,
    "retry_base_delay_seconds": 5,
    "max_retry_delay_seconds": 60
}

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
        self.status_code = getattr(error, "code", None)


def retry_delay(error, attempt):
    delay = HTTP_SETTINGS["retry_base_delay_seconds"] * 2 ** attempt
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
          method="GET", payload=None, accept=None):
    headers = {"User-Agent": "Ontology-Registry-Monitor/1.1"}
    if accept:
        headers["Accept"] = accept
    elif as_json:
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
        
    max_attempts = HTTP_SETTINGS["max_attempts"]

    for attempt in range(max_attempts):
        try:
            request = Request(
                url,
                data=body,
                headers=headers,
                method=method
            )
            authorization = headers.get("Authorization")

            if authorization:
                request.remove_header("Authorization")
                request.add_unredirected_header(
                    "Authorization", authorization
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
            if (
                not temporary
                or attempt == max_attempts - 1
                or method.upper() == "POST"
            ):
                raise FetchError(url, error, temporary) from error
            delay = retry_delay(error, attempt)
            if delay > HTTP_SETTINGS["max_retry_delay_seconds"]:
                raise FetchError(url, f"{error}; retry deferred ({delay:.0f}s)", True) from error
            report("RETRY", "HTTP request", f"{url}: {error}; retry in {delay:.0f}s")
            time.sleep(delay)


def fetch_json(url, timeout):
    return fetch(url, timeout)


def normalize_version(version):
    if not isinstance(version, str):
        return ""

    version = version.strip()

    match = re.fullmatch(
        r"[vV]?((?:0|[1-9][0-9]*)\."
        r"(?:0|[1-9][0-9]*)\."
        r"(?:0|[1-9][0-9]*))",
        version
    )

    return match.group(1) if match else ""


def version_key(version):
    normalized = normalize_version(version)

    if not normalized:
        raise ValueError(f"Invalid semantic version: {version}")

    return tuple(int(part) for part in normalized.split("."))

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
        set_service_status("lov", "UNAVAILABLE", str(error))
        report("UNAVAILABLE" if error.temporary else "WARNING", "LOV availability", str(error))
        return
    except ValueError as error:
        set_service_status("lov", "ERROR", str(error))
        report("ERROR", "LOV response", str(error))
        return

    if not isinstance(data, dict):
        set_service_status("lov", "ERROR", "Invalid API response")
        report("ERROR", "LOV response", "Invalid API response")
        return

    set_service_status("lov", "AVAILABLE")
    report("PASS", "LOV availability", "API accessible")

    if data.get("uri") == ontology["uri"]:
        report("PASS", "Ontology identity", data["uri"])
    else:
        report("ERROR", "Ontology identity", "URI mismatch")

    published_version = normalize_version(release["tag_name"]) if release else None

    raw_versions = data.get("versions")

    if not isinstance(raw_versions, list):
        raw_versions = []

    versions = [
        item for item in raw_versions
        if isinstance(item, dict)
        and normalize_version(item.get("name"))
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

        check_version_synchronization(
            registry="LOV",
            indexed_version=indexed_version,
            release=release,
            grace_period_hours=monitoring["grace_period_hours"]
        )
      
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
        set_service_status("ontoportal_astro", "SKIPPED", "API key missing")
        report("WARNING", "OntoPortal-Astro availability",
               "API key missing")
        return

    api_url = registry["api_url"].format(
        acronym=registry["acronym"]
    )

    try:
        data = fetch(api_url, timeout, api_key=api_key)
    except FetchError as error:
        set_service_status("ontoportal_astro", "UNAVAILABLE", str(error))
        report("UNAVAILABLE" if error.temporary else "WARNING",
               "OntoPortal-Astro availability", str(error))
        return
    except ValueError as error:
        set_service_status("ontoportal_astro", "ERROR", str(error))
        report("ERROR", "OntoPortal-Astro response", str(error))
        return

    if not isinstance(data, dict):
        set_service_status("ontoportal_astro", "ERROR", "Invalid API response")
        report("ERROR", "OntoPortal-Astro response", "Invalid API response")
        return

    set_service_status("ontoportal_astro", "AVAILABLE")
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
    else:
        check_version_synchronization(
            registry="OntoPortal-Astro",
            indexed_version=indexed_version,
            release=release,
            grace_period_hours=monitoring["grace_period_hours"]
        )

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

    expected = set(registry["fair_expected_criteria"])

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
        set_service_status("ofaire", "UNAVAILABLE", str(error))
        report("UNAVAILABLE", "O'FAIRe report", str(error))
        return

    if not isinstance(html, str) or not html.strip():
        set_service_status("ofaire", "ERROR", "Empty or invalid report")
        report("WARNING", "O'FAIRe report", "Empty or invalid report")
        return

    set_service_status("ofaire", "AVAILABLE")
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
        
        expected_count = registry["fair_expected_question_count"]

        if len(scores) != expected_count:
            message = (
                f"Expected {expected_count} questions, "
                f"found {len(scores)}"
            )

            set_service_status("ofaire", "ERROR", message)
            report("ERROR", "O'FAIRe completeness", message)
        else:
            report(
                "PASS",
                "O'FAIRe question completeness",
                f"All {expected_count} questions extracted"
            )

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

        expected_criteria = set(registry["fair_expected_criteria"])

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
            message = (
                "Incomplete or unexpected criterion set"
            )

            set_service_status("ofaire", "ERROR", message)
            report("ERROR", "O'FAIRe totals", message)
            
        check_version_synchronization(
            registry="O'FAIRe",
            indexed_version=evaluated_version,
            release=release,
            grace_period_hours=config["monitoring"]["grace_period_hours"]
        )
        
    else:
        message = "Missing or ambiguous version IRI"

        set_service_status("ofaire", "ERROR", message)
        report("ERROR", "O'FAIRe evaluated version", message)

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
    
    check_version_synchronization(
        registry="FOOPS!",
        indexed_version=evaluated_version,
        release=release,
        grace_period_hours=config["monitoring"]["grace_period_hours"]
    )
        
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
    expected_count = registry["expected_check_count"]

    if len(scores) != len(checks) or len(scores) != expected_count:
        anomalies += 1
        report("WARNING", "FOOPS! completeness",
               f"{len(scores)} valid checks / "
               f"{len(checks)} received / {expected_count} expected")
    else:
        report("PASS", "FOOPS! completeness",
               f"All {expected_count} checks extracted")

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
            "expected_checks": expected_count
        },
        "raw_response": data
    }

def check_schemascope(config, release):
    ontology = config["ontology"]
    registry = config["registries"]["schemascope"]
    timeout = config["monitoring"]["request_timeout_seconds"]

    url = registry["api_url"].format(
        prefix=ontology["prefix"]
    )

    try:
        data = fetch_json(url, timeout)
    except (FetchError, ValueError) as error:
        report("UNAVAILABLE", "SchemaScope availability",
               str(error))
        return

    if not isinstance(data, dict):
        report("WARNING", "SchemaScope response",
               "Unexpected response format")
        return

    report("PASS", "SchemaScope availability",
           "JSON report retrieved")

    if data.get("id") != ontology["prefix"]:
        report("ERROR", "SchemaScope record identity",
               "Unexpected ontology identifier")
        return

    evaluation = data.get("evaluation")

    if not isinstance(evaluation, dict) or not evaluation:
        report("WARNING", "SchemaScope evaluation",
               "Missing or invalid evaluation")
        return

    def as_dict(value):
        return value if isinstance(value, dict) else {}

    registry_stats = as_dict(data.get("registryStats"))
    discovery = as_dict(registry_stats.get("discovery"))
    artifact = as_dict(evaluation.get("artifact"))
    evaluated = as_dict(evaluation.get("evaluatedVersion"))

    discovered_version_iri = discovery.get("versionIri")
    evaluated_version_iri = artifact.get("versionIri")
    evaluated_version = evaluated.get("label")

    discovered_version = None

    if isinstance(discovered_version_iri, str):
        match = re.search(
            r"/(\d+\.\d+\.\d+)/?$",
            discovered_version_iri
        )
        if match:
            discovered_version = match.group(1)

    report("INFO", "SchemaScope discovered version",
           discovered_version or "Unknown")

    report("INFO", "SchemaScope evaluated version",
           evaluated_version or "Unknown")

    report("INFO", "SchemaScope evaluated version IRI",
           evaluated_version_iri or "Unknown")

    report("INFO", "SchemaScope evaluated artifact",
           artifact.get("source") or "Unknown")

    namespace = ontology["uri"].rstrip("/#")

    version_iris = [
        iri for iri in (
            discovered_version_iri,
            evaluated_version_iri
        )
        if isinstance(iri, str) and iri
    ]

    if not version_iris:
        report("WARNING", "SchemaScope ontology identity",
               "No version IRI available")
        return

    if not all(
        iri.startswith(namespace + "/")
        for iri in version_iris
    ):
        report("ERROR", "SchemaScope ontology identity",
               "Version IRI namespace mismatch")
        return

    report("PASS", "SchemaScope ontology identity",
           ontology["uri"])

    evaluated_iri_version = None

    if isinstance(evaluated_version_iri, str):
        match = re.fullmatch(
            re.escape(namespace) + r"/(\d+\.\d+\.\d+)/?",
            evaluated_version_iri
        )

        if match:
            evaluated_iri_version = match.group(1)

    if evaluated_iri_version is None:
        report("WARNING", "SchemaScope evaluated version identity",
               "Missing or invalid evaluated version IRI")
        evaluated_version = None

    elif evaluated_version != evaluated_iri_version:
        report("WARNING", "SchemaScope evaluated version identity",
               "Version label and artifact IRI mismatch")
        evaluated_version = None

    else:
        report("PASS", "SchemaScope evaluated version identity",
               evaluated_iri_version)

    check_version_synchronization(
        registry="SchemaScope",
        indexed_version=evaluated_version,
        release=release,
        grace_period_hours=config["monitoring"]["grace_period_hours"]
    )

    provenance = as_dict(data.get("evaluationProvenance"))
    activity = as_dict(provenance.get("prov:wasGeneratedBy"))
    evaluator = as_dict(activity.get("prov:wasAssociatedWith"))

    evaluated_at = evaluation.get("evaluatedAt")
    run_id = evaluation.get("runId")
    evaluator_version = evaluator.get("schemascope:version")

    history = data.get("history")

    if not isinstance(history, list):
        history = []

    rubric_version = next(
        (
            item.get("rubric")
            for item in history
            if isinstance(item, dict)
            and run_id
            and item.get("runId") == run_id
        ),
        None
    )

    report("INFO", "SchemaScope evaluation date",
           evaluated_at or "Unknown")

    report("INFO", "SchemaScope evaluation run",
           run_id or "Unknown")

    report("INFO", "SchemaScope rubric version",
           rubric_version or "Unknown")

    report("INFO", "SchemaScope evaluator version",
           evaluator_version or "Unknown")

    report("INFO", "SchemaScope historical evaluations",
           str(len(history)))

    breakdown = evaluation.get("breakdown")

    if not isinstance(breakdown, dict) or not breakdown:
        report("WARNING", "SchemaScope scores",
               "Missing or invalid score breakdown")
        return

    scores = {}

    for criterion, result in breakdown.items():
        if not isinstance(result, dict):
            continue

        obtained = result.get("score")
        maximum = result.get("max")

        if (
            type(obtained) not in (int, float)
            or type(maximum) not in (int, float)
            or maximum <= 0
            or not 0 <= obtained <= maximum
        ):
            report("WARNING", f"SchemaScope {criterion}",
                   "Invalid score")
            continue

        scores[criterion] = {
            "obtained": obtained,
            "maximum": maximum,
            "percentage": round(100 * obtained / maximum, 2),
            "steps": result.get("steps", []),
            "notes": result.get("notes", [])
        }

        report("INFO", f"SchemaScope {criterion}",
               f"{obtained} / {maximum} "
               f"({scores[criterion]['percentage']}%)")

    fair_criteria = tuple(registry["fair_criteria"])

    totals = {}

    if all(criterion in scores for criterion in fair_criteria):
        fair_obtained = sum(
            scores[c]["obtained"] for c in fair_criteria
        )
        fair_maximum = sum(
            scores[c]["maximum"] for c in fair_criteria
        )

        totals["FAIR"] = {
            "obtained": fair_obtained,
            "maximum": fair_maximum,
            "percentage": round(
                100 * fair_obtained / fair_maximum, 2
            )
        }

        report("INFO", "SchemaScope FAIR",
               f"{fair_obtained} / {fair_maximum} "
               f"({totals['FAIR']['percentage']}%)")

    else:
        report("WARNING", "SchemaScope FAIR",
               "Incomplete FAIR criteria")

    if scores and set(scores) == set(breakdown):
        gross_obtained = sum(
            s["obtained"] for s in scores.values()
        )
        gross_maximum = sum(
            s["maximum"] for s in scores.values()
        )

        totals["GROSS"] = {
            "obtained": gross_obtained,
            "maximum": gross_maximum,
            "percentage": round(
                100 * gross_obtained / gross_maximum, 2
            )
        }

        report("INFO", "SchemaScope gross score",
               f"{gross_obtained} / {gross_maximum} "
               f"({totals['GROSS']['percentage']}%)")

    else:
        report("WARNING", "SchemaScope gross score",
               "Incomplete score breakdown")

    anomalies = 0

    expected_criteria = set(registry["expected_criteria"])

    missing_criteria = expected_criteria - set(scores)
    unexpected_criteria = set(scores) - expected_criteria

    if missing_criteria or unexpected_criteria:
        anomalies += 1
        report(
            "WARNING", "SchemaScope completeness",
            f"Missing: {sorted(missing_criteria)} | "
            f"Unexpected: {sorted(unexpected_criteria)}"
        )
    else:
        report("PASS", "SchemaScope completeness",
               f"All {len(expected_criteria)} criteria extracted")

    comparisons = []

    if "FAIR" in totals:
        comparisons.append((
            "FAIR",
            evaluation.get("fair"),
            totals["FAIR"]["obtained"]
        ))
    else:
        anomalies += 1

    if "GROSS" in totals:
        comparisons.extend([
            (
                "Earned points",
                evaluation.get("earned"),
                totals["GROSS"]["obtained"]
            ),
            (
                "Possible points",
                evaluation.get("possible"),
                totals["GROSS"]["maximum"]
            )
        ])
    else:
        anomalies += 1

    for label, published, calculated in comparisons:
        if (
            type(published) not in (int, float)
            or not abs(published - calculated) <= 0.01
        ):
            anomalies += 1
            report("WARNING", f"SchemaScope consistency {label}",
                   f"Published: {published} | "
                   f"Calculated: {calculated}")

    if anomalies == 0:
        report("PASS", "SchemaScope score consistency",
               "FAIR and raw points match published values")
    else:
        report("WARNING", "SchemaScope score consistency",
               f"{anomalies} anomalies detected")

    final_score = evaluation.get("score")
    gross_score = evaluation.get("gross")
    grade = evaluation.get("grade")

    penalty = as_dict(evaluation.get("penalty"))
    penalty_score = penalty.get("score")
    penalty_reason = penalty.get("reason")

    report("INFO", "SchemaScope published gross score",
           gross_score)

    report("INFO", "SchemaScope penalty",
           f"{penalty_score} | {penalty_reason}")

    report("INFO", "SchemaScope final score",
           final_score)

    report("INFO", "SchemaScope grade",
           grade or "Unknown")

    totals["FINAL"] = {
        "score": final_score,
        "gross_score": gross_score,
        "penalty": penalty_score,
        "penalty_reason": penalty_reason,
        "grade": grade
    }

    MONITORING_REPORT["fairness"]["schemascope"] = {
        "source_url": url,
        "ontology_uri": ontology["uri"],
        "discovered_version": discovered_version,
        "discovered_version_iri": discovered_version_iri,
        "evaluated_version": evaluated_version,
        "evaluated_version_iri": evaluated_version_iri,
        "evaluated_artifact": artifact.get("source"),
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "evaluated_at": evaluated_at,
        "run_id": run_id,
        "rubric_version": rubric_version,
        "evaluator_version": evaluator_version,
        "scores": scores,
        "totals": totals,
        "penalty": penalty,
        "quality": evaluation.get("quality"),
        "oops": evaluation.get("oops"),
        "history": history,
        "provenance": provenance,
        "validation": {
            "score_consistency_anomalies": anomalies
        },
        "raw_response": data
    }

def check_fairsharing(config, ontology, timeout):
    registry = "FAIRsharing"
    record_id = config["record_id"]
    url = config["api_url"].format(record_id=record_id)

    try:
        data = fetch(
            url,
            timeout,
            accept=config["accept"]
        )
    except FetchError as error:
        set_service_status("fairsharing", "UNAVAILABLE", str(error))
        report("WARNING", f"{registry} availability", str(error))
        return
    except ValueError as error:
        set_service_status("fairsharing", "ERROR", str(error))
        report("ERROR", f"{registry} response", str(error))
        return

    if not isinstance(data, dict):
        set_service_status("fairsharing", "ERROR", "Unexpected response format")
        report("WARNING", f"{registry} availability",
               "Unexpected response format")
        return

    set_service_status("fairsharing", "AVAILABLE")
    report("PASS", f"{registry} availability",
           "Public JSON-LD metadata retrieved")

    record_uri = data.get("@id")
    expected_uri = config["record_url"]

    report(
        "PASS" if record_uri == expected_uri else "WARNING",
        f"{registry} record identity",
        str(record_uri)
    )

    acronym = data.get("alternateName")

    report(
        "PASS" if acronym == ontology["name"] else "WARNING",
        f"{registry} ontology identity",
        str(acronym)
    )

    main_entity = data.get("mainEntity")
    identifier = (
        main_entity.get("identifier")
        if isinstance(main_entity, dict) else None
    )
    homepage = (
        identifier.get("value")
        if isinstance(identifier, dict) else None
    )

    expected_homepage = (
        f"https://github.com/{ontology['github_repository']}"
    )

    report(
        "PASS" if homepage == expected_homepage else "WARNING",
        f"{registry} homepage",
        str(homepage)
    )

    description = data.get("description")

    report(
        "PASS" if description else "WARNING",
        f"{registry} description",
        "Description available" if description
        else "Description missing"
    )

    publication_date = data.get("datePublished")

    report(
        "PASS" if publication_date else "WARNING",
        f"{registry} publication date",
        str(publication_date)
    )

    license_metadata = data.get("license")

    license_valid = (
        isinstance(license_metadata, str)
        and config["data_license"] in license_metadata
    )

    report(
        "PASS" if license_valid else "WARNING",
        f"{registry} data license",
        str(license_metadata)
    )

    MONITORING_REPORT["registries"]["fairsharing"] = {
        "source_url": url,
        "record_id": record_id,
        "record_uri": record_uri,
        "ontology_name": data.get("name"),
        "acronym": acronym,
        "homepage": homepage,
        "description": description,
        "publication_date": publication_date,
        "data_license": config["data_license"],
        "license_metadata": license_metadata,
        "attribution_url": config["attribution_url"],
        "attribution_logo": config["attribution_logo"],
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "access_method": "public_jsonld",
        "doi": None,
        "doi_check": "not_assessable",
        "raw_response": data
    }

def check_bartoc(config, ontology, timeout):
    url = config["api_url"]
    try:
        data = fetch_json(url, timeout)
    except FetchError as error:
        set_service_status("bartoc", "UNAVAILABLE", str(error))
        report("WARNING", "BARTOC request availability", str(error))
        return
    except ValueError:
        data = None
    if (not isinstance(data, dict) or data.get("number") != 434
            or data.get("html_url") != "https://github.com/gbv/bartoc.org/issues/434"
            or data.get("state") not in ("open", "closed") or "pull_request" in data):
        set_service_status("bartoc", "ERROR", "Invalid issue response")
        report("ERROR", "BARTOC request identity", "Invalid issue response")
        return
    MONITORING_REPORT["registries"]["bartoc"] = {
        "source_url": url, "issue_number": 434, "issue_state": data["state"],
        "issue_url": data["html_url"], "catalogue_verified": False,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
    set_service_status("bartoc", "AVAILABLE")
    report("PENDING" if data["state"] == "open" else "WARNING",
           "BARTOC request state", data["state"] + "; catalogue registration not verified")


def check_schemascope_request(config, ontology, timeout):
    key = "schemascope_request"
    base = "https://github.com/CAIRNepal/schemascope/"
    try:
        issue = fetch_json(config["issue_api_url"], timeout)
        pr = fetch_json(config["pr_api_url"], timeout)
    except FetchError as error:
        set_service_status(key, "UNAVAILABLE", str(error))
        report("WARNING", "SchemaScope request availability", str(error))
        return
    except ValueError:
        issue = pr = None
    if (not isinstance(issue, dict) or not isinstance(pr, dict)
            or issue.get("number") != 13 or issue.get("html_url") != base + "issues/13"
            or "pull_request" in issue or pr.get("number") != 14
            or pr.get("html_url") != base + "pull/14"
            or issue.get("state") not in ("open", "closed")
            or pr.get("state") not in ("open", "closed")
            or type(pr.get("merged")) is not bool
            or (pr["merged"] and pr["state"] != "closed")):
        set_service_status(key, "ERROR", "Invalid request response")
        report("ERROR", "SchemaScope request identity", "Invalid request response")
        return
    MONITORING_REPORT["registries"][key] = {
        "issue_number": 13, "issue_url": issue["html_url"], "issue_state": issue["state"],
        "pr_number": 14, "pr_url": pr["html_url"], "pr_state": pr["state"],
        "pr_merged": pr["merged"], "catalogue_verified": False,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
    set_service_status(key, "AVAILABLE")
    review = issue["state"] == "closed" or pr["state"] == "closed"
    report("WARNING" if review else "PENDING", "SchemaScope request state",
           "Catalogue registration not verified")


def check_prefixcc(config, ontology, timeout):
    prefix = ontology["prefix"]
    url = config["api_url"].format(prefix=prefix)
    result = {"source_url": url, "prefix": prefix,
              "retrieved_at": datetime.now(timezone.utc).isoformat()}
    MONITORING_REPORT["registries"]["prefixcc"] = result
    try:
        data = fetch_json(url, timeout)
    except FetchError as error:
        set_service_status("prefixcc", "UNAVAILABLE", str(error))
        report("WARNING", "prefix.cc availability", str(error))
        return
    except ValueError:
        set_service_status("prefixcc", "ERROR", "Invalid JSON response")
        report("ERROR", "prefix.cc response", "Invalid JSON response")
        return
    if not isinstance(data, dict) or data.get(prefix) != ontology["uri"]:
        set_service_status("prefixcc", "ERROR", "Namespace not confirmed")
        report("ERROR", "prefix.cc ontology identity", "Namespace not confirmed")
        return
    result["ontology_uri"] = data[prefix]
    set_service_status("prefixcc", "AVAILABLE")
    report("PASS", "prefix.cc ontology identity", "Exact namespace match")


class NFDISearchParser(HTMLParser):
    """Collect actual result anchors and DOI badges, not echoed search text."""
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.dois = set()
        self.active = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href", "").startswith("/resource-details/source-name:ZENODO/source-id:"):
            self.active = (tag, attrs["href"], [])
        elif tag == "span" and "resource_doi" in attrs.get("class", "").split():
            self.active = (tag, None, [])

    def handle_data(self, data):
        if self.active:
            self.active[2].append(data)

    def handle_endtag(self, tag):
        if self.active and self.active[0] == tag:
            _, href, chunks = self.active
            value = " ".join("".join(chunks).split())
            if href:
                self.anchors.append((href, value))
            else:
                self.dois.add(value)
            self.active = None


def check_nfdi4ds(config, ontology, zenodo_config, timeout):
    url = config["search_url"].format(query=quote(ontology["full_name"], safe=""))
    result = {"source_url": url, "retrieved_at": datetime.now(timezone.utc).isoformat()}
    MONITORING_REPORT["registries"]["nfdi4ds"] = result
    z = MONITORING_REPORT["registries"].get("zenodo", {})
    doi = z.get("version_doi")
    version = normalize_version(z.get("indexed_version"))
    record_id = str(z.get("record_id"))
    title = ontology["name"] + " - " + ontology["full_name"]
    if (MONITORING_REPORT["services"].get("zenodo", {}).get("status") != "AVAILABLE"
            or z.get("concept_doi") != zenodo_config["concept_doi"]
            or str(z.get("concept_record_id")) != zenodo_config["concept_record_id"]
            or not record_id.isdigit() or doi != "10.5281/zenodo." + record_id
            or doi == z.get("concept_doi") or not version or z.get("title") != title
            or z.get("publication_status") != "published"):
        set_service_status("nfdi4ds", "SKIPPED", "Latest Zenodo identity not confirmed")
        report("SKIPPED", "NFDI4DS identity", "Latest Zenodo identity not confirmed")
        return
    try:
        html = fetch(url, timeout, as_json=False, as_text=True, accept="text/html")
        parser = NFDISearchParser()
        parser.feed(html)
        parser.close()
    except (FetchError, ValueError, TypeError) as error:
        set_service_status("nfdi4ds", "UNAVAILABLE", str(error))
        report("WARNING", "NFDI4DS availability", str(error))
        return
    path = r"/resource-details/source-name:ZENODO/source-id:" + record_id + r"/ts:[A-Za-z0-9_=-]+"
    if doi not in parser.dois or not any(re.fullmatch(path, href) and name == title for href, name in parser.anchors):
        set_service_status("nfdi4ds", "UNAVAILABLE", "Latest record not confirmed in search results")
        report("WARNING", "NFDI4DS index", "Latest record not confirmed in search results")
        return
    result.update(ontology_uri=ontology["uri"], concept_doi=z["concept_doi"],
                  version_doi=doi, record_id=record_id, indexed_version=version,
                  title=title, source_name="ZENODO")
    set_service_status("nfdi4ds", "AVAILABLE")
    report("PASS", "NFDI4DS index", f"Confirmed {doi} (version {version})")


def check_bioregistry(config, ontology, timeout):
    registry = "Bioregistry"
    prefix = ontology["prefix"]
    url = config["api_url"].format(prefix=prefix)

    result = {
        "source_url": url,
        "prefix": prefix,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "registration_status": "unknown"
    }

    MONITORING_REPORT["registries"]["bioregistry"] = result

    try:
        data = fetch(url, timeout)

    except FetchError as error:
        result["http_status"] = error.status_code

        if error.status_code == 404:
            set_service_status("bioregistry", "PENDING", f"Prefix {prefix} not yet found")
            report("PASS", f"{registry} availability", "API accessible")
            report("PENDING", f"{registry} registration",
                   f"Prefix {prefix} not yet found")
            result["registration_status"] = "pending"
        else:
            set_service_status("bioregistry", "UNAVAILABLE", str(error))
            report("WARNING", f"{registry} availability", str(error))

        return

    except ValueError as error:
        set_service_status("bioregistry", "ERROR", str(error))
        report("WARNING", f"{registry} response", str(error))
        return

    if not isinstance(data, dict):
        set_service_status("bioregistry", "ERROR", "Invalid JSON structure")
        report("WARNING", f"{registry} response", "Invalid JSON structure")
        return

    report("PASS", f"{registry} availability", "API accessible")

    result["http_status"] = 200
    result["raw_response"] = data

    if data.get("prefix") != prefix:
        set_service_status("bioregistry", "ERROR", "Unexpected prefix")
        report("WARNING", f"{registry} identity", "Unexpected prefix")
        return

    set_service_status("bioregistry", "AVAILABLE")
    report("PASS", f"{registry} registration", "Prefix registered")
    result["registration_status"] = "registered"

    expected_repository = (
        f"https://github.com/{ontology['github_repository']}"
    )

    checks = [
        ("prefix", data.get("prefix"), prefix),
        ("ontology identity", data.get("name"),
         ontology["full_name"]),
        ("URI format", data.get("uri_format"),
         ontology["uri"] + "$1"),
        ("homepage", data.get("homepage"),
         ontology["documentation_url"]),
        ("repository", data.get("repository"), expected_repository),
        ("license", data.get("license"), config["expected_license"]),
        ("deprecation status", data.get("deprecated"), False)
    ]

    for label, observed, expected in checks:
        if observed == expected:
            report("PASS", f"{registry} {label}", str(observed))
        else:
            report(
                "WARNING",
                f"{registry} {label}",
                f"Observed: {observed} | Expected: {expected}"
            )

    result.update({
        "name": data.get("name"),
        "uri_format": data.get("uri_format"),
        "homepage": data.get("homepage"),
        "repository": data.get("repository"),
        "license": data.get("license"),
        "deprecated": data.get("deprecated"),
        "mappings": data.get("mappings", {})
    })

def check_zenodo(config, ontology, release, timeout, grace_period_hours):
    registry = "Zenodo"

    url = config["api_url"].format(
        concept_record_id=config["concept_record_id"]
    )

    result = {
        "source_url": url,
        "retrieved_at": datetime.now(timezone.utc).isoformat()
    }

    MONITORING_REPORT["registries"]["zenodo"] = result

    try:
        data = fetch(url, timeout)

    except FetchError as error:
        set_service_status("zenodo", "UNAVAILABLE", str(error))
        report("WARNING", f"{registry} availability", str(error))
        return

    except ValueError as error:
        set_service_status("zenodo", "ERROR", str(error))
        report("WARNING", f"{registry} response", str(error))
        return

    if not isinstance(data, dict):
        set_service_status("zenodo", "ERROR", "Invalid JSON structure")
        report("WARNING", f"{registry} response", "Invalid JSON structure")
        return

    set_service_status("zenodo", "AVAILABLE")
    report("PASS", f"{registry} availability", "API accessible")

    hits = data.get("hits", {})

    if not isinstance(hits, dict):
        report("WARNING", f"{registry} response", "Invalid hits structure")
        return

    records = hits.get("hits", [])

    if not isinstance(records, list) or len(records) != 1:
        report(
            "WARNING",
            f"{registry} record identity",
            "Expected exactly one latest record"
        )
        return

    record = records[0]

    if not isinstance(record, dict):
        report("WARNING", f"{registry} response", "Invalid record")
        return

    if str(record.get("conceptrecid")) != config["concept_record_id"]:
        report("WARNING", f"{registry} record identity", "Unexpected concept ID")
        return

    report("PASS", f"{registry} record identity",
           str(record.get("conceptrecid")))

    metadata = record.get("metadata", {})

    if not isinstance(metadata, dict):
        report("WARNING", f"{registry} metadata", "Invalid metadata")
        return

    def as_dict(value):
        return value if isinstance(value, dict) else {}

    concept_doi = record.get("conceptdoi")
    version_doi = record.get("doi")
    indexed_version = normalize_version(metadata.get("version") or "")

    repository = as_dict(metadata.get("custom")).get(
        "code:codeRepository"
    )

    expected_repository = (
        f"https://github.com/{ontology['github_repository']}"
    )

    license_id = as_dict(metadata.get("license")).get("id")
    resource_type = as_dict(metadata.get("resource_type")).get("type")

    checks = [
        ("concept DOI", concept_doi, config["concept_doi"]),
        ("publication status", record.get("status"), "published"),
        ("access right", metadata.get("access_right"), "open"),
        ("license", license_id, config["expected_license"]),
        ("resource type", resource_type, config["expected_resource_type"]),
        ("repository", repository, expected_repository)
    ]

    for label, observed, expected in checks:
        if observed == expected:
            report("PASS", f"{registry} {label}", str(observed))
        else:
            report(
                "WARNING",
                f"{registry} {label}",
                f"Observed: {observed} | Expected: {expected}"
            )

    valid_version_doi = (
        isinstance(version_doi, str)
        and version_doi.startswith("10.5281/zenodo.")
        and version_doi != concept_doi
        and metadata.get("doi") == version_doi
    )

    report(
        "PASS" if valid_version_doi else "WARNING",
        f"{registry} version DOI",
        str(version_doi)
    )

    report("INFO", f"{registry} indexed version", indexed_version or "Unknown")

    relations = as_dict(metadata.get("relations")).get("version", [])

    is_latest = isinstance(relations, list) and any(
        isinstance(item, dict)
        and item.get("is_last") is True
        and str(as_dict(item.get("parent")).get("pid_value"))
        == config["concept_record_id"]
        for item in relations
    )

    report(
        "PASS" if is_latest else "WARNING",
        f"{registry} latest version",
        "Confirmed" if is_latest else "Not confirmed"
    )

    synchronization = check_version_synchronization(
        registry=registry,
        indexed_version=indexed_version,
        release=release,
        grace_period_hours=grace_period_hours
    )

    publication_date = metadata.get("publication_date")

    try:
        datetime.strptime(publication_date, "%Y-%m-%d")
        report("PASS", f"{registry} publication date", publication_date)
    except (TypeError, ValueError):
        report("WARNING", f"{registry} publication date", "Missing or invalid")

    creators = metadata.get("creators", [])

    valid_creators = isinstance(creators, list) and any(
        isinstance(item, dict) and item.get("name")
        for item in creators
    )

    report(
        "PASS" if valid_creators else "WARNING",
        f"{registry} creators",
        "Creator metadata available" if valid_creators else "Missing creators"
    )

    related_identifiers = metadata.get("related_identifiers", [])

    expected_release_url = (
        f"{expected_repository}/tree/{metadata.get('version')}"
    )

    related_release = isinstance(related_identifiers, list) and any(
        isinstance(item, dict)
        and item.get("identifier") == expected_release_url
        for item in related_identifiers
    )

    report(
        "PASS" if related_release else "WARNING",
        f"{registry} related identifiers",
        "GitHub release linked" if related_release else "Release link missing"
    )

    files = record.get("files", [])

    valid_files = isinstance(files, list) and bool(files) and all(
        isinstance(item, dict)
        and item.get("key")
        and type(item.get("size")) is int
        and item["size"] > 0
        for item in files
    )

    report(
        "PASS" if valid_files else "WARNING",
        f"{registry} archived files",
        f"{len(files)} file(s) declared" if valid_files else "Missing or invalid files"
    )

    checksums_available = valid_files and all(
        isinstance(item.get("checksum"), str)
        and bool(item["checksum"])
        for item in files
    )

    report(
        "PASS" if checksums_available else "WARNING",
        f"{registry} file checksums",
        "Checksums declared" if checksums_available else "Missing checksums"
    )

    swhid = as_dict(record.get("swh")).get("swhid")

    report(
        "PASS" if swhid else "WARNING",
        f"{registry} Software Heritage",
        swhid or "No SWHID available"
    )

    stats = as_dict(record.get("stats"))

    if stats:
        for key, value in stats.items():
            report("INFO", f"{registry} statistics {key}", str(value))
    else:
        report("WARNING", f"{registry} statistics", "Statistics unavailable")

    result.update({
        "record_id": record.get("id"),
        "concept_record_id": record.get("conceptrecid"),
        "concept_doi": concept_doi,
        "version_doi": version_doi,
        "indexed_version": indexed_version,
        "is_latest": is_latest,
        "synchronization": synchronization,
        "title": metadata.get("title"),
        "publication_date": publication_date,
        "publication_status": record.get("status"),
        "access_right": metadata.get("access_right"),
        "license": license_id,
        "resource_type": resource_type,
        "repository": repository,
        "creators": creators,
        "related_identifiers": related_identifiers,
        "files": files,
        "software_heritage_id": swhid,
        "statistics": stats,
        "raw_response": record
    })

def inspect_http_headers(url, timeout, accept=None, follow_redirects=True):

    class HeadRedirectHandler(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers,
                             newurl):

            if not follow_redirects:
                return None

            if not newurl.startswith("https://"):
                return None

            return Request(
                newurl,
                headers=dict(req.headers),
                method="HEAD"
            )

    headers = {
        "User-Agent": "OAKE-Registry-Monitoring/1.0"
    }

    if accept:
        headers["Accept"] = accept

    request = Request(url, headers=headers, method="HEAD")

    opener = build_opener(HeadRedirectHandler())

    try:
        with opener.open(request, timeout=timeout) as response:
            return {
                "status": response.status,
                "url": response.geturl(),
                "headers": {
                    key.lower(): value
                    for key, value in response.headers.items()
                }
            }

    except HTTPError as error:
        try:
            return {
                "status": error.code,
                "url": error.geturl(),
                "headers": {
                    key.lower(): value
                    for key, value in (error.headers or {}).items()
                }
            }
        finally:
            error.close()

    except (URLError, TimeoutError, ConnectionError) as error:
        raise FetchError(url, error, temporary=True) from error

def check_w3id(config, ontology, release, timeout):
    registry = "W3ID"
    ontology_uri = ontology["uri"]
    base_url = config["distribution_base_url"].rstrip("/") + "/"

    result = {
        "ontology_uri": ontology_uri,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "formats": {},
        "versioned_formats": {}
    }

    MONITORING_REPORT["registries"]["w3id"] = result

    def check_format(uri, expected_url, name, settings):
        accept = settings["accept"]
        label = f"{registry} {name}"

        details = {
            "requested_uri": uri,
            "accept": accept,
            "expected_url": expected_url
        }

        try:
            initial = inspect_http_headers(
                uri,
                timeout,
                accept=accept,
                follow_redirects=False
            )

            final = inspect_http_headers(
                uri,
                timeout,
                accept=accept,
                follow_redirects=True
            )

        except FetchError as error:
            report("UNAVAILABLE", label, str(error))
            details["error"] = str(error)
            return details

        initial_headers = initial["headers"]
        final_headers = final["headers"]

        content_type = final_headers.get(
            "content-type", ""
        ).split(";")[0].strip().lower()

        vary = initial_headers.get("vary", "")
        vary_accept = "accept" in {
            item.strip().lower()
            for item in vary.split(",")
        }

        content_length = final_headers.get("content-length")

        try:
            valid_length = int(content_length) > 0
        except (TypeError, ValueError):
            valid_length = False

        checks = [
            (
                "redirect status",
                initial["status"] == settings["expected_redirect"],
                str(initial["status"])
            ),
            (
                "redirect destination",
                initial_headers.get("location") == expected_url,
                str(initial_headers.get("location"))
            ),
            (
                "final HTTP status",
                final["status"] == 200,
                str(final["status"])
            ),
            (
                "final URL",
                final["url"] == expected_url,
                final["url"]
            ),
            (
                "content type",
                content_type == accept.lower(),
                content_type
            ),
            (
                "content length",
                valid_length,
                str(content_length)
            ),
            (
                "Vary Accept",
                vary_accept,
                vary or "Header absent"
            )
        ]

        for check, valid, message in checks:
            report(
                "PASS" if valid else "WARNING",
                f"{label} {check}",
                message
            )

        details.update({
            "initial_status": initial["status"],
            "redirect_location": initial_headers.get("location"),
            "final_status": final["status"],
            "final_url": final["url"],
            "content_type": content_type,
            "content_length": content_length,
            "vary": vary,
            "vary_accept": vary_accept,
            "etag": final_headers.get("etag"),
            "last_modified": final_headers.get("last-modified"),
            "checks": {
                check: valid
                for check, valid, message in checks
            }
        })

        return details

    for name, settings in config["formats"].items():
        result["formats"][name] = check_format(
            ontology_uri,
            base_url + settings["filename"],
            name,
            settings
        )

    if release:
        version = normalize_version(
            release.get("tag_name") or ""
        )

        if re.fullmatch(r"\d+\.\d+\.\d+", version):
            version_uri = config["version_uri_template"].format(
                ontology_uri=ontology_uri,
                version=version
            )

            result["version"] = version
            result["version_uri"] = version_uri

            for name, settings in config["formats"].items():
                if name == "html":
                    continue

                result["versioned_formats"][name] = check_format(
                    version_uri,
                    f"{base_url}{version}/{settings['filename']}",
                    f"version {version} {name}",
                    settings
                )
        else:
            report(
                "WARNING",
                f"{registry} version URI",
                "Unsupported or missing release version"
            )
    else:
        report(
            "WARNING",
            f"{registry} version URI",
            "GitHub release unavailable"
        )

    try:
        default = inspect_http_headers(
            ontology_uri,
            timeout,
            accept="*/*"
        )

        default_type = default["headers"].get(
            "content-type", ""
        ).split(";")[0].strip().lower()

        valid_default = (
            default["status"] == 200
            and default["url"] == base_url
            and default_type == "text/html"
        )

        report(
            "PASS" if valid_default else "WARNING",
            f"{registry} default resolution",
            default["url"]
        )

        result["default_resolution"] = {
            "status": default["status"],
            "url": default["url"],
            "content_type": default_type,
            "valid": valid_default
        }

    except FetchError as error:
        report(
            "UNAVAILABLE",
            f"{registry} default resolution",
            str(error)
        )

    all_formats = (
        list(result["formats"].values())
        + list(result["versioned_formats"].values())
    )

    successful_formats = sum(
        1 for details in all_formats
        if details.get("final_status") == 200
    )

    total_formats = len(all_formats)

    default_available = (
        result.get("default_resolution", {}).get("status") == 200
    )

    if successful_formats > 0 or default_available:
        set_service_status(
            "w3id",
            "AVAILABLE",
            f"{successful_formats}/{total_formats} formats accessible"
        )
    else:
        set_service_status(
            "w3id",
            "UNAVAILABLE",
            "No successful resolution"
        )

def get_release_age_hours(release):
    if not isinstance(release, dict):
        return None

    published_at = release.get("published_at")

    if not isinstance(published_at, str):
        return None

    try:
        published = datetime.fromisoformat(
            published_at.replace("Z", "+00:00")
        )

        if published.tzinfo is None:
            return None

        age_hours = (
            datetime.now(timezone.utc) - published
        ).total_seconds() / 3600

        return age_hours if age_hours >= 0 else None

    except (ValueError, TypeError, OverflowError):
        return None


def check_version_synchronization(
    registry,
    indexed_version,
    release,
    grace_period_hours=72
):
    label = f"{registry} synchronization"

    if not isinstance(release, dict):
        report("WARNING", label, "Release information unavailable")
        return "WARNING"

    expected_version = normalize_version(
        release.get("tag_name")
    )

    indexed_version = normalize_version(indexed_version)

    try:
        expected_key = version_key(expected_version)
        indexed_key = version_key(indexed_version)

    except ValueError:
        report(
            "WARNING",
            label,
            "Missing or invalid semantic version"
        )
        return "WARNING"

    if indexed_key == expected_key:
        report("PASS", label, "Up to date")
        return "PASS"

    age_hours = get_release_age_hours(release)

    message = (
        f"Indexed: {indexed_version} | "
        f"Expected: {expected_version}"
    )

    if age_hours is not None:
        message += f" | Release age: {age_hours:.1f}h"

    if (
        indexed_key < expected_key
        and age_hours is not None
        and age_hours < grace_period_hours
    ):
        report("PENDING", label, message)
        return "PENDING"

    report("WARNING", label, message)
    return "WARNING"

def summarize_checks():
    checks = MONITORING_REPORT["checks"]

    counts = {
        "PASS": 0,
        "INFO": 0,
        "WARNING": 0,
        "PENDING": 0,
        "SKIPPED": 0,
        "ERROR": 0,
        "UNAVAILABLE": 0,
        "RETRY": 0
    }

    for check in checks:
        status = check["status"]
        counts[status] = counts.get(status, 0) + 1

    MONITORING_REPORT["summary"] = {
        "total_checks": len(checks),
        "status_counts": counts
    }

def record_execution_context():
    MONITORING_REPORT["execution"] = {
        "event": os.environ.get("GITHUB_EVENT_NAME", "local"),
        "workflow": os.environ.get("GITHUB_WORKFLOW"),
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "run_number": os.environ.get("GITHUB_RUN_NUMBER"),
        "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "repository": os.environ.get("GITHUB_REPOSITORY"),
        "branch": os.environ.get("GITHUB_REF_NAME"),
        "commit_sha": os.environ.get("GITHUB_SHA")
    }

def initialize_services(config):
    services = {}

    for identifier, registry in config["registries"].items():
        services[identifier] = {
            "name": registry["name"],
            "enabled": registry.get("enabled", False),
            "status": "NOT_RUN" if registry.get("enabled") else "DISABLED"
        }

    services["ofaire"] = {
        "name": "O'FAIRe",
        "enabled": services["ontoportal_astro"]["enabled"],
        "status": "NOT_RUN" if services["ontoportal_astro"]["enabled"] else "DISABLED"
    }



    MONITORING_REPORT["services"] = services

def set_service_status(identifier, status, message=None):
    service = MONITORING_REPORT["services"][identifier]

    service["status"] = status
    service["updated_at"] = datetime.now(timezone.utc).isoformat()

    if message is not None:
        service["message"] = message

def run_service(identifier, function, *args, **kwargs):
    try:
        function(*args, **kwargs)

    except Exception as error:
        message = f"{type(error).__name__}: {error}"

        set_service_status(
            identifier,
            "ERROR",
            message
        )

        report(
            "ERROR",
            f"{identifier} monitoring",
            message
        )

def validate_report_consistency():
    checks = MONITORING_REPORT["checks"]
    summary = MONITORING_REPORT["summary"]
    counts = summary["status_counts"]

    if summary["total_checks"] != len(checks):
        raise ValueError("Inconsistent total check count")

    if sum(counts.values()) != len(checks):
        raise ValueError("Inconsistent status counts")

    for status, expected in counts.items():
        observed = sum(
            1 for check in checks
            if check["status"] == status
        )

        if observed != expected:
            raise ValueError(
                f"Inconsistent count for {status}: "
                f"{observed} != {expected}"
            )


def main():
    MONITORING_REPORT["generated_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)

    HTTP_SETTINGS.update({
        key: config["monitoring"][key]
        for key in HTTP_SETTINGS
    })

    initialize_services(config)
    MONITORING_REPORT["ontology"] = config["ontology"].copy()

    repository = config["ontology"]["github_repository"]
    timeout = config["monitoring"]["request_timeout_seconds"]
    registries = config["registries"]

    print("External ontology registries monitoring")
    print("=" * 50)

    release = None

    try:
        release = fetch_json(
            f"https://api.github.com/repos/{repository}/releases/latest",
            timeout
        )

        if not isinstance(release, dict):
            raise ValueError("Invalid GitHub release response")

        version_key(release.get("tag_name"))

        MONITORING_REPORT["release"] = {
            "version": normalize_version(release.get("tag_name")),
            "tag": release.get("tag_name"),
            "published_at": release.get("published_at"),
            "url": release.get("html_url")
        }

    except FetchError as error:
        report(
            "UNAVAILABLE" if error.temporary else "ERROR",
            "GitHub release",
            str(error)
        )
        release = None

    except ValueError as error:
        report("ERROR", "GitHub release response", str(error))
        release = None

    if registries["lov"]["enabled"]:
        run_service(
            "lov",
            check_lov,
            config,
            release
        )

    if registries["ontoportal_astro"]["enabled"]:
        run_service(
            "ontoportal_astro",
            check_ontoportal_astro,
            config,
            release
        )

        run_service(
            "ofaire",
            check_fair_report,
            config,
            release
        )

    fairsharing = registries.get("fairsharing", {})
    event_name = os.environ.get("GITHUB_EVENT_NAME", "local")

    if fairsharing.get("enabled"):
        if event_name in ("schedule", "workflow_dispatch", "local"):
            run_service(
                "fairsharing",
                check_fairsharing,
                fairsharing,
                config["ontology"],
                timeout
            )
        else:
            set_service_status(
                "fairsharing",
                "SKIPPED",
                f"Skipped for event: {event_name}"
            )

            report(
                "SKIPPED",
                "FAIRsharing monitoring",
                f"Skipped for event: {event_name}"
            )

    bioregistry = registries.get("bioregistry", {})

    if bioregistry.get("enabled"):
        run_service(
            "bioregistry",
            check_bioregistry,
            bioregistry,
            config["ontology"],
            timeout
        )

    bartoc = registries.get("bartoc", {})
    if bartoc.get("enabled"):
        run_service("bartoc", check_bartoc, bartoc, config["ontology"], timeout)

    schemascope_request = registries.get("schemascope_request", {})
    if schemascope_request.get("enabled"):
        run_service("schemascope_request", check_schemascope_request,
                    schemascope_request, config["ontology"], timeout)

    prefixcc = registries.get("prefixcc", {})
    if prefixcc.get("enabled"):
        run_service("prefixcc", check_prefixcc, prefixcc, config["ontology"], timeout)

    zenodo = registries.get("zenodo", {})

    if zenodo.get("enabled"):
        run_service(
            "zenodo",
            check_zenodo,
            zenodo,
            config["ontology"],
            release,
            timeout,
            config["monitoring"]["grace_period_hours"]
        )

    nfdi4ds = registries.get("nfdi4ds", {})
    if nfdi4ds.get("enabled"):
        run_service("nfdi4ds", check_nfdi4ds, nfdi4ds, config["ontology"], zenodo, timeout)

    w3id = registries.get("w3id", {})

    if w3id.get("enabled"):
        run_service(
            "w3id",
            check_w3id,
            w3id,
            config["ontology"],
            release,
            timeout
        )

    has_check_errors = any(
        check["status"] == "ERROR"
        for check in MONITORING_REPORT["checks"]
    )

    has_service_errors = any(
        service["status"] == "ERROR"
        for service in MONITORING_REPORT["services"].values()
    )

    return 1 if (
        release is None
        or has_check_errors
        or has_service_errors
    ) else 0


if __name__ == "__main__":
    try:
        exit_code = main()
    except Exception as error:
        report("ERROR", "Monitoring", str(error))
        exit_code = 1
    finally:
        try:
            record_execution_context()
            summarize_checks()
            validate_report_consistency()

            temporary_path = REPORT_PATH.with_suffix(".json.tmp")

            try:
                with temporary_path.open("w", encoding="utf-8") as file:
                    json.dump(
                        MONITORING_REPORT,
                        file,
                        indent=2,
                        ensure_ascii=False,
                        allow_nan=False
                    )

                temporary_path.replace(REPORT_PATH)

            finally:
                temporary_path.unlink(missing_ok=True)
            print(f"JSON report generated: {REPORT_PATH.name}")
        except Exception as error:
            report("ERROR", "JSON export", str(error))
            exit_code = 1

    sys.exit(exit_code)
