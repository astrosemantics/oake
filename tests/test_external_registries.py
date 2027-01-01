"""Automated tests for external ontology registry monitoring."""
import os
import unittest
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from scripts import check_external_registries as monitor
from unittest.mock import patch, MagicMock

class TestVersionNormalization(unittest.TestCase):

    def test_valid_versions(self):
        cases = {
            "0.1.2": "0.1.2",
            "v0.1.2": "0.1.2",
            "V0.1.2": "0.1.2",
            " 0.1.2 ": "0.1.2",
            "0.0.0": "0.0.0",
            "1.10.25": "1.10.25"
        }

        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(
                    monitor.normalize_version(value),
                    expected
                )

    def test_invalid_versions(self):
        cases = [
            None,
            123,
            True,
            "",
            "latest",
            "vv0.1.2",
            "01.1.2",
            "0.01.2",
            "0.1.02",
            "0.1",
            "0.1.2.3",
            "0.1.2-beta",
            "0.1.2+build",
            "-1.0.0",
            "０.１.２"
        ]

        for value in cases:
            with self.subTest(value=value):
                self.assertEqual(
                    monitor.normalize_version(value),
                    ""
                )

    def test_normalization_idempotence(self):
        normalized = monitor.normalize_version("v0.1.2")

        self.assertEqual(
            monitor.normalize_version(normalized),
            normalized
        )

    def test_version_key(self):
        self.assertEqual(
            monitor.version_key("v0.1.2"),
            (0, 1, 2)
        )

    def test_numeric_version_order(self):
        self.assertLess(
            monitor.version_key("0.1.9"),
            monitor.version_key("0.1.10")
        )

        self.assertLess(
            monitor.version_key("0.9.9"),
            monitor.version_key("1.0.0")
        )

    def test_invalid_version_key(self):
        for value in (None, "", "vv0.1.2", "01.1.2"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    monitor.version_key(value)

class TestReleaseAge(unittest.TestCase):

    def test_valid_release_age(self):
        published = datetime.now(timezone.utc) - timedelta(hours=24)

        release = {
            "published_at": published.isoformat()
        }

        self.assertAlmostEqual(
            monitor.get_release_age_hours(release),
            24.0,
            delta=0.01
        )

    def test_utc_z_format(self):
        published = datetime.now(timezone.utc) - timedelta(hours=48)

        release = {
            "published_at": published.isoformat().replace("+00:00", "Z")
        }

        self.assertAlmostEqual(
            monitor.get_release_age_hours(release),
            48.0,
            delta=0.01
        )

    def test_future_release(self):
        published = datetime.now(timezone.utc) + timedelta(hours=24)

        release = {
            "published_at": published.isoformat()
        }

        self.assertIsNone(
            monitor.get_release_age_hours(release)
        )

    def test_invalid_release_dates(self):
        cases = [
            None,
            [],
            {},
            {"published_at": None},
            {"published_at": 123},
            {"published_at": ""},
            {"published_at": "invalid-date"},
            {"published_at": "2026-13-01T12:00:00Z"},
            {"published_at": "2026-12-20T12:00:00"}
        ]

        for release in cases:
            with self.subTest(release=release):
                self.assertIsNone(
                    monitor.get_release_age_hours(release)
                )

class TestVersionSynchronization(unittest.TestCase):

    def check_sync(self, indexed_version, expected_version, age_hours,
                   grace_period_hours=72):

        release = {
            "tag_name": expected_version,
            "published_at": (
                datetime.now(timezone.utc)
                - timedelta(hours=age_hours)
            ).isoformat()
        }

        with patch.object(monitor, "report") as mock_report:
            result = monitor.check_version_synchronization(
                registry="Test registry",
                indexed_version=indexed_version,
                release=release,
                grace_period_hours=grace_period_hours
            )

            mock_report.assert_called_once()
            self.assertEqual(
                mock_report.call_args.args[0],
                result
            )

        return result

    def test_up_to_date(self):
        self.assertEqual(
            self.check_sync("0.1.2", "v0.1.2", 24),
            "PASS"
        )

    def test_pending_within_grace_period(self):
        self.assertEqual(
            self.check_sync("0.1.1", "v0.1.2", 24),
            "PENDING"
        )

    def test_outdated_after_grace_period(self):
        self.assertEqual(
            self.check_sync("0.1.1", "v0.1.2", 96),
            "WARNING"
        )

    def test_indexed_version_ahead(self):
        self.assertEqual(
            self.check_sync("0.1.3", "v0.1.2", 24),
            "WARNING"
        )

    def test_numeric_version_order(self):
        self.assertEqual(
            self.check_sync("0.1.9", "v0.1.10", 24),
            "PENDING"
        )

    def test_custom_grace_period(self):
        self.assertEqual(
            self.check_sync("0.1.1", "v0.1.2", 24, 12),
            "WARNING"
        )

    def test_invalid_versions(self):
        cases = [
            (None, "v0.1.2"),
            ("", "v0.1.2"),
            ("vv0.1.2", "v0.1.2"),
            ("01.1.2", "v0.1.2"),
            ("0.1.2", None),
            ("0.1.2", "invalid")
        ]

        for indexed, expected in cases:
            with self.subTest(indexed=indexed, expected=expected):
                self.assertEqual(
                    self.check_sync(indexed, expected, 24),
                    "WARNING"
                )

    def test_missing_release(self):
        with patch.object(monitor, "report"):
            self.assertEqual(
                monitor.check_version_synchronization(
                    "Test registry", "0.1.2", None
                ),
                "WARNING"
            )

    def test_invalid_release_date(self):
        release = {
            "tag_name": "v0.1.2",
            "published_at": "invalid-date"
        }

        with patch.object(monitor, "report"):
            self.assertEqual(
                monitor.check_version_synchronization(
                    "Test registry", "0.1.1", release
                ),
                "WARNING"
            )

class TestRetryDelay(unittest.TestCase):

    def setUp(self):
        settings = patch.dict(
            monitor.HTTP_SETTINGS,
            {
                "max_attempts": 3,
                "retry_base_delay_seconds": 5,
                "max_retry_delay_seconds": 60
            }
        )

        settings.start()
        self.addCleanup(settings.stop)

    def test_exponential_backoff(self):
        error = URLError("Temporary connection failure")

        for attempt, expected in [(0, 5), (1, 10), (2, 20)]:
            with self.subTest(attempt=attempt):
                self.assertEqual(
                    monitor.retry_delay(error, attempt),
                    expected
                )

    def test_retry_after_header(self):
        error = HTTPError(
            "https://example.org/api",
            429,
            "Too Many Requests",
            {"Retry-After": "30"},
            None
        )

        self.assertEqual(
            monitor.retry_delay(error, 0),
            30
        )

    def test_invalid_retry_after_header(self):
        error = HTTPError(
            "https://example.org/api",
            429,
            "Too Many Requests",
            {"Retry-After": "invalid"},
            None
        )

        self.assertEqual(
            monitor.retry_delay(error, 0),
            5
        )

    def test_short_retry_after_header(self):
        error = HTTPError(
            "https://example.org/api",
            429,
            "Too Many Requests",
            {"Retry-After": "1"},
            None
        )

        self.assertEqual(
            monitor.retry_delay(error, 0),
            5
        )

    def test_github_rate_limit_reset(self):
        error = HTTPError(
            "https://api.github.com/example",
            403,
            "Rate limit exceeded",
            {
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": "1030"
            },
            None
        )

        with patch.object(monitor.time, "time", return_value=1000):
            self.assertEqual(
                monitor.retry_delay(error, 0),
                30
            )

class TestHTTPRetry(unittest.TestCase):

    def setUp(self):
        settings = patch.dict(
            monitor.HTTP_SETTINGS,
            {
                "max_attempts": 3,
                "retry_base_delay_seconds": 5,
                "max_retry_delay_seconds": 60
            }
        )

        settings.start()
        self.addCleanup(settings.stop)

        self.url = "https://example.org/api"

    @patch.object(monitor, "report")
    @patch.object(monitor.time, "sleep")
    @patch.object(monitor, "urlopen")
    def test_retry_after_temporary_failure(
        self, mock_urlopen, mock_sleep, mock_report
    ):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = b'{"status": "ok"}'

        mock_urlopen.side_effect = [
            URLError("Temporary failure"),
            response
        ]

        result = monitor.fetch(self.url, timeout=30)

        self.assertEqual(result, {"status": "ok"})
        self.assertEqual(mock_urlopen.call_count, 2)
        mock_sleep.assert_called_once_with(5)

    @patch.object(monitor, "report")
    @patch.object(monitor.time, "sleep")
    @patch.object(monitor, "urlopen")
    def test_retry_exhaustion(
        self, mock_urlopen, mock_sleep, mock_report
    ):
        mock_urlopen.side_effect = URLError("Connection failure")

        with self.assertRaises(monitor.FetchError) as context:
            monitor.fetch(self.url, timeout=30)

        self.assertTrue(context.exception.temporary)
        self.assertEqual(mock_urlopen.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch.object(monitor.time, "sleep")
    @patch.object(monitor, "urlopen")
    def test_no_retry_on_http_404(
        self, mock_urlopen, mock_sleep
    ):
        mock_urlopen.side_effect = HTTPError(
            self.url, 404, "Not Found", {}, None
        )

        with self.assertRaises(monitor.FetchError) as context:
            monitor.fetch(self.url, timeout=30)

        self.assertEqual(context.exception.status_code, 404)
        self.assertFalse(context.exception.temporary)
        mock_urlopen.assert_called_once()
        mock_sleep.assert_not_called()

    @patch.object(monitor.time, "sleep")
    @patch.object(monitor, "urlopen")
    def test_retry_deferred(
        self, mock_urlopen, mock_sleep
    ):
        mock_urlopen.side_effect = HTTPError(
            self.url,
            429,
            "Too Many Requests",
            {"Retry-After": "120"},
            None
        )

        with self.assertRaises(monitor.FetchError) as context:
            monitor.fetch(self.url, timeout=30)

        self.assertTrue(context.exception.temporary)
        self.assertIn("retry deferred", str(context.exception))
        mock_urlopen.assert_called_once()
        mock_sleep.assert_not_called()

    @patch.object(monitor.time, "sleep")
    @patch.object(monitor, "urlopen")
    def test_no_retry_on_post(
        self, mock_urlopen, mock_sleep
    ):
        mock_urlopen.side_effect = URLError("Connection failure")

        with self.assertRaises(monitor.FetchError):
            monitor.fetch(
                self.url,
                timeout=30,
                method="POST",
                payload={"ontologyUri": "https://example.org/ontology/"}
            )

        mock_urlopen.assert_called_once()
        mock_sleep.assert_not_called()

class TestHTTPSecurity(unittest.TestCase):

    def setUp(self):
        environment = patch.dict(
            os.environ,
            {"GITHUB_TOKEN": "test-github-token"}
        )

        environment.start()
        self.addCleanup(environment.stop)

    def mock_response(self, mock_urlopen):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = b'{"status": "ok"}'
        mock_urlopen.return_value = response

    @patch.object(monitor, "urlopen")
    def test_github_authorization(self, mock_urlopen):
        self.mock_response(mock_urlopen)

        monitor.fetch(
            "https://api.github.com/repos/example/example",
            timeout=30
        )

        request = mock_urlopen.call_args.args[0]

        self.assertEqual(
            request.get_header("Authorization"),
            "Bearer test-github-token"
        )

        self.assertNotIn(
            "Authorization",
            request.headers
        )

    @patch.object(monitor, "urlopen")
    def test_no_github_token_on_external_service(self, mock_urlopen):
        self.mock_response(mock_urlopen)

        monitor.fetch(
            "https://example.org/api",
            timeout=30
        )

        request = mock_urlopen.call_args.args[0]

        self.assertIsNone(
            request.get_header("Authorization")
        )

    @patch.object(monitor, "urlopen")
    def test_ontoportal_authorization(self, mock_urlopen):
        self.mock_response(mock_urlopen)

        monitor.fetch(
            "https://data.ontoportal-astro.eu/ontologies/TEST",
            timeout=30,
            api_key="test-api-key"
        )

        request = mock_urlopen.call_args.args[0]

        self.assertEqual(
            request.get_header("Authorization"),
            "apikey token=test-api-key"
        )

        self.assertNotIn(
            "Authorization",
            request.headers
        )

    @patch.object(monitor, "urlopen")
    def test_reject_api_key_on_external_service(self, mock_urlopen):
        with self.assertRaises(ValueError):
            monitor.fetch(
                "https://example.org/api",
                timeout=30,
                api_key="test-api-key"
            )

        mock_urlopen.assert_not_called()

class TestServiceIsolation(unittest.TestCase):

    @patch.object(monitor, "report")
    @patch.object(monitor, "set_service_status")
    def test_service_exception_isolated(
        self, mock_status, mock_report
    ):
        failing_service = MagicMock(
            side_effect=RuntimeError("Unexpected failure")
        )

        monitor.run_service("test_registry", failing_service)

        failing_service.assert_called_once()

        self.assertEqual(
            mock_status.call_args.args[:2],
            ("test_registry", "ERROR")
        )

        self.assertEqual(
            mock_report.call_args.args[0],
            "ERROR"
        )

    @patch.object(monitor, "report")
    @patch.object(monitor, "set_service_status")
    def test_successful_service(
        self, mock_status, mock_report
    ):
        service = MagicMock()

        monitor.run_service(
            "test_registry", service, "argument"
        )

        service.assert_called_once_with("argument")
        mock_status.assert_not_called()
        mock_report.assert_not_called()

    @patch.object(monitor, "report")
    @patch.object(monitor, "set_service_status")
    def test_other_services_continue(
        self, mock_status, mock_report
    ):
        failing_service = MagicMock(
            side_effect=ValueError("Invalid response")
        )

        healthy_service = MagicMock()

        monitor.run_service("first_registry", failing_service)
        monitor.run_service("second_registry", healthy_service)

        failing_service.assert_called_once()
        healthy_service.assert_called_once()

class TestLOVResponse(unittest.TestCase):

    def setUp(self):
        self.config = {
            "ontology": {
                "prefix": "oake",
                "uri": "https://w3id.org/astrosemantics/oake/"
            },
            "monitoring": {
                "request_timeout_seconds": 30,
                "grace_period_hours": 72
            },
            "registries": {
                "lov": {
                    "name": "Linked Open Vocabularies",
                    "api_url": "https://example.org/api/{prefix}",
                    "record_url": "https://example.org/oake"
                }
            }
        }

        self.release = {
            "tag_name": "v0.1.10"
        }

        self.result = {"registries": {}}

        report_data = patch.object(
            monitor, "MONITORING_REPORT", self.result
        )
        report_data.start()
        self.addCleanup(report_data.stop)

        for name in ("report", "set_service_status"):
            mock = patch.object(monitor, name)
            mock.start()
            self.addCleanup(mock.stop)

    def check_versions(self, versions):
        data = {
            "uri": self.config["ontology"]["uri"],
            "versions": versions
        }

        with patch.object(
            monitor, "fetch_json", return_value=data
        ):
            monitor.check_lov(self.config, self.release)

        return self.result["registries"]["lov"]["indexed_version"]

    def test_latest_numeric_version(self):
        self.assertEqual(
            self.check_versions([
                {"name": "0.1.9"},
                {"name": "0.1.10"},
                {"name": "0.1.2"}
            ]),
            "0.1.10"
        )

    def test_malformed_version_entries(self):
        self.assertEqual(
            self.check_versions([
                None,
                123,
                "invalid",
                {},
                {"name": None},
                {"name": 123},
                {"name": "vv9.9.9"},
                {"name": "01.2.3"},
                {"name": "v0.1.10"}
            ]),
            "0.1.10"
        )

    def test_missing_or_invalid_version_list(self):
        for versions in (None, {}, "", 123, []):
            with self.subTest(versions=versions):
                self.assertIsNone(
                    self.check_versions(versions)
                )

    def test_no_valid_version(self):
        self.assertIsNone(
            self.check_versions([
                {"name": "latest"},
                {"name": "0.1.2-beta"}
            ])
        )

    def test_invalid_api_response(self):
        with patch.object(
            monitor, "fetch_json", return_value=[]
        ):
            monitor.check_lov(self.config, self.release)

        monitor.set_service_status.assert_called_once_with(
            "lov", "ERROR", "Invalid API response"
        )

        self.assertNotIn(
            "lov", self.result["registries"]
        )

class TestOntoPortalResponse(unittest.TestCase):

    def setUp(self):
        self.config = {
            "ontology": {
                "uri": "https://w3id.org/astrosemantics/oake/"
            },
            "monitoring": {
                "request_timeout_seconds": 30,
                "grace_period_hours": 72
            },
            "registries": {
                "ontoportal_astro": {
                    "name": "OntoPortal-Astro",
                    "acronym": "OAKE",
                    "api_url": (
                        "https://data.ontoportal-astro.eu/"
                        "ontologies/{acronym}/latest_submission"
                    ),
                    "api_key_env": "ONTOPORTAL_ASTRO_API_KEY"
                }
            }
        }

        self.release = {"tag_name": "v0.1.2"}
        self.result = {"registries": {}}

        patches = [
            patch.object(monitor, "MONITORING_REPORT", self.result),
            patch.object(monitor, "report"),
            patch.object(monitor, "set_service_status"),
            patch.dict(
                os.environ,
                {"ONTOPORTAL_ASTRO_API_KEY": "test-key"}
            )
        ]

        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def test_valid_response(self):
        data = {
            "URI": self.config["ontology"]["uri"],
            "version": "0.1.2",
            "submissionId": 3,
            "submissionStatus": ["UPLOADED", "INDEXED"],
            "hasLicense": "https://creativecommons.org/licenses/by/4.0/"
        }

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_ontoportal_astro(
                self.config, self.release
            )

        result = self.result["registries"]["ontoportal_astro"]

        self.assertEqual(result["indexed_version"], "0.1.2")
        self.assertEqual(result["submission_id"], 3)
        self.assertIn("INDEXED", result["processing_status"])

        monitor.set_service_status.assert_called_with(
            "ontoportal_astro", "AVAILABLE"
        )

    def test_invalid_response(self):
        with patch.object(monitor, "fetch", return_value=[]):
            monitor.check_ontoportal_astro(
                self.config, self.release
            )

        monitor.set_service_status.assert_called_once_with(
            "ontoportal_astro", "ERROR", "Invalid API response"
        )

    def test_missing_api_key(self):
        with patch.dict(
            os.environ,
            {"ONTOPORTAL_ASTRO_API_KEY": ""}
        ):
            with patch.object(monitor, "fetch") as mock_fetch:
                monitor.check_ontoportal_astro(
                    self.config, self.release
                )

        mock_fetch.assert_not_called()

        monitor.set_service_status.assert_called_once_with(
            "ontoportal_astro", "SKIPPED", "API key missing"
        )

    def test_ontology_uri_mismatch(self):
        data = {
            "URI": "https://example.org/other-ontology/",
            "version": "0.1.2"
        }

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_ontoportal_astro(
                self.config, self.release
            )

        monitor.report.assert_any_call(
            "ERROR", "OntoPortal-Astro identity", "URI mismatch"
        )

        self.assertNotIn(
            "ontoportal_astro", self.result["registries"]
        )

    def test_invalid_indexed_version(self):
        data = {
            "URI": self.config["ontology"]["uri"],
            "version": "vv0.1.2"
        }

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_ontoportal_astro(
                self.config, self.release
            )

        monitor.report.assert_any_call(
            "WARNING",
            "OntoPortal-Astro synchronization",
            "No recognizable semantic version"
        )

class TestBioregistryResponse(unittest.TestCase):

    def setUp(self):
        self.ontology = {
            "prefix": "oake",
            "full_name": "Ontology for the Astronomical Knowledge Ecosystem",
            "uri": "https://w3id.org/astrosemantics/oake/",
            "github_repository": "astrosemantics/oake",
            "documentation_url": "https://astrosemantics.github.io/oake/"
        }

        self.config = {
            "api_url": "https://bioregistry.io/api/registry/{prefix}",
            "expected_license": "CC-BY-4.0"
        }

        self.result = {"registries": {}}

        patches = [
            patch.object(monitor, "MONITORING_REPORT", self.result),
            patch.object(monitor, "report"),
            patch.object(monitor, "set_service_status")
        ]

        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def test_registered_prefix(self):
        data = {
            "prefix": "oake",
            "name": self.ontology["full_name"],
            "uri_format": self.ontology["uri"] + "$1",
            "homepage": self.ontology["documentation_url"],
            "repository": "https://github.com/astrosemantics/oake",
            "license": "CC-BY-4.0",
            "deprecated": False
        }

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_bioregistry(
                self.config, self.ontology, 30
            )

        result = self.result["registries"]["bioregistry"]

        self.assertEqual(
            result["registration_status"], "registered"
        )

        self.assertEqual(result["http_status"], 200)

        monitor.set_service_status.assert_called_with(
            "bioregistry", "AVAILABLE"
        )

    def test_pending_registration(self):
        url = self.config["api_url"].format(prefix="oake")

        error = monitor.FetchError(
            url,
            HTTPError(url, 404, "Not Found", {}, None),
            False
        )

        with patch.object(monitor, "fetch", side_effect=error):
            monitor.check_bioregistry(
                self.config, self.ontology, 30
            )

        result = self.result["registries"]["bioregistry"]

        self.assertEqual(
            result["registration_status"], "pending"
        )

        self.assertEqual(result["http_status"], 404)

        monitor.set_service_status.assert_called_with(
            "bioregistry", "PENDING", "Prefix oake not yet found"
        )

    def test_service_unavailable(self):
        error = monitor.FetchError(
            self.config["api_url"],
            URLError("Connection failure"),
            True
        )

        with patch.object(monitor, "fetch", side_effect=error):
            monitor.check_bioregistry(
                self.config, self.ontology, 30
            )

        self.assertEqual(
            monitor.set_service_status.call_args.args[:2],
            ("bioregistry", "UNAVAILABLE")
        )

    def test_invalid_response(self):
        with patch.object(monitor, "fetch", return_value=[]):
            monitor.check_bioregistry(
                self.config, self.ontology, 30
            )

        monitor.set_service_status.assert_called_with(
            "bioregistry", "ERROR", "Invalid JSON structure"
        )

    def test_unexpected_prefix(self):
        with patch.object(
            monitor, "fetch", return_value={"prefix": "other"}
        ):
            monitor.check_bioregistry(
                self.config, self.ontology, 30
            )

        monitor.set_service_status.assert_called_with(
            "bioregistry", "ERROR", "Unexpected prefix"
        )

class TestFAIRsharingResponse(unittest.TestCase):

    def setUp(self):
        self.ontology = {
            "name": "OAKE",
            "github_repository": "astrosemantics/oake"
        }

        self.config = {
            "record_id": "9536",
            "record_url": "https://fairsharing.org/9536",
            "api_url": "https://fairsharing.org/{record_id}",
            "accept": "application/ld+json",
            "data_license": "https://creativecommons.org/licenses/by-sa/4.0/",
            "attribution_url": "https://fairsharing.org",
            "attribution_logo": (
                "https://api.fairsharing.org/img/fairsharing-attribution.svg"
            )
        }

        self.result = {"registries": {}}

        patches = [
            patch.object(monitor, "MONITORING_REPORT", self.result),
            patch.object(monitor, "report"),
            patch.object(monitor, "set_service_status")
        ]

        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def valid_response(self):
        return {
            "@id": self.config["record_url"],
            "name": "Ontology for the Astronomical Knowledge Ecosystem",
            "alternateName": "OAKE",
            "mainEntity": {
                "identifier": {
                    "value": "https://github.com/astrosemantics/oake"
                }
            },
            "description": "Ontology for astronomical knowledge.",
            "datePublished": "2026-12-14",
            "license": self.config["data_license"]
        }

    def test_valid_response(self):
        with patch.object(
            monitor, "fetch", return_value=self.valid_response()
        ) as mock_fetch:
            monitor.check_fairsharing(
                self.config, self.ontology, 30
            )

        mock_fetch.assert_called_once_with(
            self.config["record_url"],
            30,
            accept="application/ld+json"
        )

        result = self.result["registries"]["fairsharing"]

        self.assertEqual(result["acronym"], "OAKE")
        self.assertEqual(result["access_method"], "public_jsonld")
        self.assertEqual(result["doi_check"], "not_assessable")
        self.assertEqual(
            result["attribution_url"],
            self.config["attribution_url"]
        )

        monitor.set_service_status.assert_called_with(
            "fairsharing", "AVAILABLE"
        )

    def test_invalid_response(self):
        with patch.object(monitor, "fetch", return_value=[]):
            monitor.check_fairsharing(
                self.config, self.ontology, 30
            )

        monitor.set_service_status.assert_called_with(
            "fairsharing", "ERROR", "Unexpected response format"
        )

    def test_service_unavailable(self):
        error = monitor.FetchError(
            self.config["record_url"],
            URLError("Connection failure"),
            True
        )

        with patch.object(monitor, "fetch", side_effect=error):
            monitor.check_fairsharing(
                self.config, self.ontology, 30
            )

        self.assertEqual(
            monitor.set_service_status.call_args.args[:2],
            ("fairsharing", "UNAVAILABLE")
        )

    def test_record_identity_mismatch(self):
        data = self.valid_response()
        data["@id"] = "https://fairsharing.org/other"

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_fairsharing(
                self.config, self.ontology, 30
            )

        monitor.report.assert_any_call(
            "WARNING",
            "FAIRsharing record identity",
            data["@id"]
        )

    def test_missing_license(self):
        data = self.valid_response()
        data.pop("license")

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_fairsharing(
                self.config, self.ontology, 30
            )

        monitor.report.assert_any_call(
            "WARNING", "FAIRsharing data license", "None"
        )

    def test_missing_homepage(self):
        data = self.valid_response()
        data.pop("mainEntity")

        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_fairsharing(
                self.config, self.ontology, 30
            )

        monitor.report.assert_any_call(
            "WARNING", "FAIRsharing homepage", "None"
        )

class TestZenodoResponse(unittest.TestCase):

    def setUp(self):
        self.ontology = {
            "github_repository": "astrosemantics/oake"
        }

        self.config = {
            "api_url": (
                "https://zenodo.org/api/records"
                "?q=conceptrecid:{concept_record_id}"
                "&all_versions=false"
            ),
            "concept_record_id": "25158233",
            "concept_doi": "10.5281/zenodo.25158233",
            "expected_license": "cc-by-4.0",
            "expected_resource_type": "software"
        }

        self.release = {"tag_name": "v0.1.2"}
        self.result = {"registries": {}}

        patches = [
            patch.object(monitor, "MONITORING_REPORT", self.result),
            patch.object(monitor, "report"),
            patch.object(monitor, "set_service_status")
        ]

        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def valid_response(self):
        return {
            "hits": {
                "hits": [{
                    "id": 25459018,
                    "conceptrecid": "25158233",
                    "conceptdoi": "10.5281/zenodo.25158233",
                    "doi": "10.5281/zenodo.25459018",
                    "status": "published",
                    "metadata": {
                        "version": "v0.1.2",
                        "doi": "10.5281/zenodo.25459018",
                        "title": "OAKE",
                        "publication_date": "2026-12-20",
                        "access_right": "open",
                        "license": {"id": "cc-by-4.0"},
                        "resource_type": {"type": "software"},
                        "custom": {
                            "code:codeRepository":
                                "https://github.com/astrosemantics/oake"
                        },
                        "creators": [{"name": "Test creator"}],
                        "relations": {
                            "version": [{
                                "is_last": True,
                                "parent": {
                                    "pid_value": "25158233"
                                }
                            }]
                        },
                        "related_identifiers": [{
                            "identifier": (
                                "https://github.com/"
                                "astrosemantics/oake/tree/v0.1.2"
                            )
                        }]
                    },
                    "files": [{
                        "key": "oake-v0.1.2.zip",
                        "size": 1000,
                        "checksum": "md5:test"
                    }],
                    "stats": {"views": 100}
                }]
            }
        }

    def check_response(self, data):
        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_zenodo(
                self.config,
                self.ontology,
                self.release,
                30,
                72
            )

    def test_valid_response(self):
        self.check_response(self.valid_response())

        result = self.result["registries"]["zenodo"]

        self.assertEqual(result["indexed_version"], "0.1.2")
        self.assertEqual(result["synchronization"], "PASS")
        self.assertEqual(
            result["version_doi"],
            "10.5281/zenodo.25459018"
        )
        self.assertTrue(result["is_latest"])

        monitor.set_service_status.assert_called_with(
            "zenodo", "AVAILABLE"
        )

    def test_invalid_response(self):
        self.check_response([])

        monitor.set_service_status.assert_called_with(
            "zenodo", "ERROR", "Invalid JSON structure"
        )

    def test_missing_latest_record(self):
        self.check_response({"hits": {"hits": []}})

        monitor.report.assert_any_call(
            "WARNING",
            "Zenodo record identity",
            "Expected exactly one latest record"
        )

    def test_unexpected_concept_id(self):
        data = self.valid_response()
        data["hits"]["hits"][0]["conceptrecid"] = "999"

        self.check_response(data)

        monitor.report.assert_any_call(
            "WARNING",
            "Zenodo record identity",
            "Unexpected concept ID"
        )

    def test_invalid_version_doi(self):
        data = self.valid_response()
        record = data["hits"]["hits"][0]
        record["doi"] = record["conceptdoi"]

        self.check_response(data)

        monitor.report.assert_any_call(
            "WARNING",
            "Zenodo version DOI",
            record["doi"]
        )

    def test_missing_archived_files(self):
        data = self.valid_response()
        data["hits"]["hits"][0]["files"] = []

        self.check_response(data)

        monitor.report.assert_any_call(
            "WARNING",
            "Zenodo archived files",
            "Missing or invalid files"
        )

    def test_missing_checksum(self):
        data = self.valid_response()
        data["hits"]["hits"][0]["files"][0].pop("checksum")

        self.check_response(data)

        monitor.report.assert_any_call(
            "WARNING",
            "Zenodo file checksums",
            "Missing checksums"
        )

    def test_service_unavailable(self):
        error = monitor.FetchError(
            self.config["api_url"],
            URLError("Connection failure"),
            True
        )

        with patch.object(monitor, "fetch", side_effect=error):
            monitor.check_zenodo(
                self.config,
                self.ontology,
                self.release,
                30,
                72
            )

        self.assertEqual(
            monitor.set_service_status.call_args.args[:2],
            ("zenodo", "UNAVAILABLE")
        )

class TestW3IDResponse(unittest.TestCase):

    def setUp(self):
        self.ontology = {
            "uri": "https://w3id.org/astrosemantics/oake/"
        }

        self.base_url = "https://astrosemantics.github.io/oake/"

        self.config = {
            "distribution_base_url": self.base_url,
            "version_uri_template": "{ontology_uri}{version}",
            "formats": {
                "turtle": {
                    "accept": "text/turtle",
                    "filename": "ontology.ttl",
                    "expected_redirect": 303
                },
                "html": {
                    "accept": "text/html",
                    "filename": "",
                    "expected_redirect": 302
                }
            }
        }

        self.release = {"tag_name": "v0.1.2"}
        self.result = {"registries": {}}

        self.include_vary = True
        self.valid_content_type = True
        self.valid_content_length = True
        self.valid_redirect = True

        patches = [
            patch.object(monitor, "MONITORING_REPORT", self.result),
            patch.object(monitor, "report"),
            patch.object(monitor, "set_service_status")
        ]

        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def mock_headers(self, url, timeout, accept=None,
                     follow_redirects=True):

        versioned = url.endswith("/0.1.2")

        if accept == "text/turtle":
            destination = (
                self.base_url
                + ("0.1.2/" if versioned else "")
                + "ontology.ttl"
            )
            redirect_status = 303
            content_type = "text/turtle"
        else:
            destination = self.base_url
            redirect_status = 302
            content_type = "text/html"

        if not follow_redirects:
            headers = {
                "location": destination if self.valid_redirect
                else "https://example.org/incorrect"
            }

            if self.include_vary:
                headers["vary"] = "Accept"

            return {
                "status": redirect_status,
                "url": url,
                "headers": headers
            }

        return {
            "status": 200,
            "url": destination,
            "headers": {
                "content-type": content_type
                if self.valid_content_type
                else "application/octet-stream",
                "content-length": "1024"
                if self.valid_content_length else "0"
            }
        }

    def run_check(self):
        with patch.object(
            monitor,
            "inspect_http_headers",
            side_effect=self.mock_headers
        ):
            monitor.check_w3id(
                self.config,
                self.ontology,
                self.release,
                30
            )

        return self.result["registries"]["w3id"]

    def test_valid_canonical_resolution(self):
        result = self.run_check()

        for details in result["formats"].values():
            self.assertTrue(all(details["checks"].values()))

    def test_valid_versioned_resolution(self):
        result = self.run_check()

        self.assertEqual(result["version"], "0.1.2")
        self.assertEqual(
            result["version_uri"],
            self.ontology["uri"] + "0.1.2"
        )

        self.assertTrue(
            all(result["versioned_formats"]["turtle"]["checks"].values())
        )

        self.assertNotIn("html", result["versioned_formats"])

    def test_default_resolution(self):
        result = self.run_check()

        self.assertTrue(result["default_resolution"]["valid"])

    def test_missing_vary_accept(self):
        self.include_vary = False
        result = self.run_check()

        self.assertFalse(
            result["formats"]["turtle"]["checks"]["Vary Accept"]
        )

    def test_incorrect_content_type(self):
        self.valid_content_type = False
        result = self.run_check()

        self.assertFalse(
            result["formats"]["turtle"]["checks"]["content type"]
        )

    def test_invalid_content_length(self):
        self.valid_content_length = False
        result = self.run_check()

        self.assertFalse(
            result["formats"]["turtle"]["checks"]["content length"]
        )

    def test_incorrect_redirect_destination(self):
        self.valid_redirect = False
        result = self.run_check()

        self.assertFalse(
            result["formats"]["turtle"]["checks"]["redirect destination"]
        )

    def test_invalid_release_version(self):
        self.release = {"tag_name": "vv0.1.2"}
        result = self.run_check()

        self.assertEqual(result["versioned_formats"], {})

    def test_service_unavailable(self):
        error = monitor.FetchError(
            self.ontology["uri"],
            URLError("Connection failure"),
            True
        )

        with patch.object(
            monitor,
            "inspect_http_headers",
            side_effect=error
        ):
            monitor.check_w3id(
                self.config,
                self.ontology,
                self.release,
                30
            )

        monitor.set_service_status.assert_called_with(
            "w3id", "UNAVAILABLE", "No successful resolution"
        )

class TestOFaireExtraction(unittest.TestCase):

    def test_question_scores(self):
        html = """
        <div id="F1Q1">
            <span class="badge badge-pill badge-light">
                9 / 9
            </span>
        </div>
        <div id="I2Q7">
            <span class="badge badge-pill badge-light">
                3.25 / 5
            </span>
        </div>
        """

        scores = monitor.extract_fair_question_scores(html)

        self.assertEqual(len(scores), 2)
        self.assertEqual(
            scores["F1Q1"],
            {"obtained": 9.0, "maximum": 9.0}
        )
        self.assertEqual(
            scores["I2Q7"],
            {"obtained": 3.25, "maximum": 5.0}
        )

    def test_duplicate_question(self):
        html = """
        <div id="F1Q1">
            <span class="badge badge-pill badge-light">9 / 9</span>
        </div>
        <div id="F1Q1">
            <span class="badge badge-pill badge-light">9 / 9</span>
        </div>
        """

        with self.assertRaises(ValueError):
            monitor.extract_fair_question_scores(html)

    def test_empty_question_report(self):
        self.assertEqual(
            monitor.extract_fair_question_scores(""),
            {}
        )

    def test_criterion_scores(self):
        html = """
        <div id="F4">
            <h5>
                <div class="progress-bar bg-obtained_color">
                    4 (16.67%)
                </div>
                <div class="progress-bar bg-not-obtained_color">
                    12 (50%)
                </div>
                <div class="progress-bar bg-non-applicable_color">
                    8 (33.33%)
                </div>
            </h5>
        </div>
        """

        scores = monitor.extract_fair_criterion_scores(html)
        result = scores["F4"]

        self.assertEqual(result["obtained"], 4.0)
        self.assertEqual(result["not_obtained"], 12.0)
        self.assertEqual(result["non_applicable"], 8.0)
        self.assertEqual(result["max1"], 16.0)
        self.assertEqual(result["max2"], 24.0)
        self.assertEqual(result["percentage_max1"], 25.0)
        self.assertEqual(result["percentage_max2"], 16.67)

    def test_zero_obtained_score(self):
        html = """
        <div id="F4">
            <h5>
                <div class="progress-bar bg-not-obtained_color">
                    16 (66.67%)
                </div>
                <div class="progress-bar bg-non-applicable_color">
                    8 (33.33%)
                </div>
            </h5>
        </div>
        """

        scores = monitor.extract_fair_criterion_scores(html)

        self.assertEqual(scores["F4"]["obtained"], 0.0)
        self.assertEqual(scores["F4"]["max1"], 16.0)
        self.assertEqual(scores["F4"]["max2"], 24.0)

    def test_empty_criterion_report(self):
        self.assertEqual(
            monitor.extract_fair_criterion_scores(""),
            {}
        )

class TestOFaireConsistency(unittest.TestCase):

    @patch.object(monitor, "report")
    def test_valid_scores(self, mock_report):
        scores = {
            "F1Q1": {"obtained": 9, "maximum": 9}
        }

        criteria = {
            "F1": {"obtained": 41, "max1": 41, "max2": 41}
        }

        self.assertEqual(
            monitor.validate_fair_scores(scores, criteria), 0
        )

    @patch.object(monitor, "report")
    def test_invalid_question_scores(self, mock_report):
        for obtained in (-1, 10):
            with self.subTest(obtained=obtained):
                scores = {
                    "F1Q1": {
                        "obtained": obtained,
                        "maximum": 9
                    }
                }

                self.assertEqual(
                    monitor.validate_fair_scores(scores, {}), 1
                )

    @patch.object(monitor, "report")
    def test_obtained_exceeds_max1(self, mock_report):
        criteria = {
            "F4": {"obtained": 17, "max1": 16, "max2": 24}
        }

        self.assertEqual(
            monitor.validate_fair_scores({}, criteria), 1
        )

    @patch.object(monitor, "report")
    def test_max1_exceeds_max2(self, mock_report):
        criteria = {
            "F4": {"obtained": 4, "max1": 25, "max2": 24}
        }

        self.assertEqual(
            monitor.validate_fair_scores({}, criteria), 1
        )

    @patch.object(monitor, "report")
    def test_rounding_tolerance(self, mock_report):
        scores = {
            "F1Q1": {"obtained": 9.01, "maximum": 9}
        }

        self.assertEqual(
            monitor.validate_fair_scores(scores, {}), 0
        )

    @patch.object(monitor, "report")
    def test_matching_reference(self, mock_report):
        criteria = {
            "F4": {"obtained": 4, "max1": 16, "max2": 24}
        }

        reference = {
            "F4": {"max1": 16, "max2": 24}
        }

        self.assertEqual(
            monitor.compare_fair_reference(criteria, reference), 0
        )

    @patch.object(monitor, "report")
    def test_r1_reference_discrepancies(self, mock_report):
        criteria = {
            "R1": {"obtained": 7, "max1": 7, "max2": 34}
        }

        reference = {
            "R1": {"max1": 5, "max2": 32}
        }

        self.assertEqual(
            monitor.compare_fair_reference(criteria, reference), 3
        )

    @patch.object(monitor, "report")
    def test_reference_unavailable(self, mock_report):
        self.assertIsNone(
            monitor.compare_fair_reference({}, None)
        )

    @patch.object(monitor, "report")
    def test_reference_criterion_mismatch(self, mock_report):
        criteria = {
            "F1": {"obtained": 41, "max1": 41, "max2": 41}
        }

        reference = {
            "F2": {"max1": 27, "max2": 27}
        }

        self.assertIsNone(
            monitor.compare_fair_reference(criteria, reference)
        )

class TestFOOPSResponse(unittest.TestCase):

    def setUp(self):
        self.uri = "https://w3id.org/astrosemantics/oake/"

        self.config = {
            "ontology": {"uri": self.uri},
            "monitoring": {"grace_period_hours": 72},
            "registries": {
                "foops": {
                    "enabled": False,
                    "api_url": "https://foops.linkeddata.es/assessOntology",
                    "request_method": "POST",
                    "request_timeout_seconds": 120,
                    "expected_check_count": 4
                }
            }
        }

        self.release = {"tag_name": "v0.1.2"}
        self.result = {"fairness": {}}

        patches = [
            patch.object(monitor, "MONITORING_REPORT", self.result),
            patch.object(monitor, "report")
        ]

        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def valid_response(self):
        return {
            "ontology_URI": self.uri,
            "overall_score": 0.875,
            "checks": [
                {
                    "abbreviation": "VER1",
                    "principle_id": "F1",
                    "total_passed_tests": 2,
                    "total_tests_run": 2,
                    "explanation": "Version info found (0.1.2)"
                },
                {
                    "abbreviation": "TEST_A",
                    "principle_id": "A1",
                    "total_passed_tests": 1,
                    "total_tests_run": 1
                },
                {
                    "abbreviation": "TEST_I",
                    "principle_id": "I1",
                    "total_passed_tests": 1,
                    "total_tests_run": 1
                },
                {
                    "abbreviation": "TEST_R",
                    "principle_id": "R1",
                    "total_passed_tests": 1,
                    "total_tests_run": 2
                }
            ]
        }

    def check_response(self, data):
        with patch.object(monitor, "fetch", return_value=data):
            monitor.check_foops(self.config, self.release)

        return self.result["fairness"].get("foops")

    def test_valid_scores(self):
        result = self.check_response(self.valid_response())

        self.assertEqual(result["evaluated_version"], "0.1.2")
        self.assertEqual(result["totals"]["GLOBAL"]["obtained"], 3.5)
        self.assertEqual(result["totals"]["GLOBAL"]["maximum"], 4)
        self.assertEqual(result["totals"]["GLOBAL"]["percentage"], 87.5)
        self.assertEqual(result["validation"]["anomalies"], 0)

    def test_principle_totals(self):
        result = self.check_response(self.valid_response())

        for principle in ("F", "A", "I"):
            self.assertEqual(
                result["totals"][principle]["percentage"], 100
            )

        self.assertEqual(
            result["totals"]["R"]["percentage"], 50
        )

    def test_inconsistent_api_score(self):
        data = self.valid_response()
        data["overall_score"] = 0.95

        result = self.check_response(data)

        self.assertEqual(result["validation"]["anomalies"], 1)

    def test_incomplete_assessment(self):
        data = self.valid_response()
        data["checks"].pop()
        data["overall_score"] = 1.0

        result = self.check_response(data)

        self.assertEqual(result["validation"]["valid_checks"], 3)
        self.assertEqual(result["validation"]["anomalies"], 1)

    def test_duplicate_check(self):
        data = self.valid_response()
        data["checks"].append(data["checks"][0].copy())

        result = self.check_response(data)

        self.assertEqual(result["validation"]["valid_checks"], 4)
        self.assertEqual(result["validation"]["anomalies"], 1)

    def test_invalid_individual_scores(self):
        for passed, maximum in (
            (-1, 2),
            (3, 2),
            (0, 0),
            (True, 2),
            ("1", 2)
        ):
            with self.subTest(passed=passed, maximum=maximum):
                data = self.valid_response()

                data["checks"][3]["total_passed_tests"] = passed
                data["checks"][3]["total_tests_run"] = maximum
                data["overall_score"] = 1.0

                result = self.check_response(data)

                self.assertEqual(
                    result["validation"]["valid_checks"], 3
                )
                self.assertEqual(
                    result["validation"]["anomalies"], 1
                )

    def test_ontology_identity_mismatch(self):
        data = self.valid_response()
        data["ontology_URI"] = "https://example.org/other/"

        self.assertIsNone(self.check_response(data))

        monitor.report.assert_any_call(
            "ERROR",
            "FOOPS! ontology identity",
            "Missing or unexpected ontology URI"
        )

    def test_invalid_response(self):
        self.assertIsNone(self.check_response([]))

    def test_invalid_assessment_checks(self):
        for checks in (None, [], {}, [None]):
            with self.subTest(checks=checks):
                data = self.valid_response()
                data["checks"] = checks

                self.assertIsNone(self.check_response(data))



class TestSchemaScopeResponse(unittest.TestCase):
    def setUp(self):
        self.uri = 'https://w3id.org/astrosemantics/oake/'
        self.criteria = ['findable', 'accessible', 'interoperable', 'reusable',
                         'quality', 'maintenance', 'adoption']
        self.config = {
            'ontology': {'prefix': 'oake', 'uri': self.uri},
            'monitoring': {'request_timeout_seconds': 30, 'grace_period_hours': 72},
            'registries': {'schemascope': {
                'api_url': 'https://www.schemascope.org/o/{prefix}/entry.json',
                'expected_criteria': self.criteria, 'fair_criteria': self.criteria[:4]}}
        }
        self.release = {'tag_name': 'v0.1.2'}
        self.result = {'fairness': {}}
        for p in (patch.object(monitor, 'MONITORING_REPORT', self.result),
                  patch.object(monitor, 'report')):
            p.start()
            self.addCleanup(p.stop)

    def valid_response(self):
        return {
            'id': 'oake',
            'registryStats': {'discovery': {'versionIri': self.uri + '0.1.2'}},
            'evaluation': {
                'artifact': {'versionIri': self.uri + '0.1.2', 'source': 'fixture.ttl'},
                'evaluatedVersion': {'label': '0.1.2'},
                'evaluatedAt': '2026-12-22T07:00:00Z', 'runId': 'test-run',
                'breakdown': {c: {'score': 8, 'max': 10} for c in self.criteria},
                'fair': 32, 'earned': 56, 'possible': 70,
                'score': 75, 'gross': 80, 'grade': 'B',
                'penalty': {'score': 5, 'reason': 'fixture'}},
            'history': [{'runId': 'test-run', 'rubric': 'test-rubric'}],
            'evaluationProvenance': {'prov:wasGeneratedBy': {
                'prov:wasAssociatedWith': {'schemascope:version': 'test-version'}}}}

    def check_response(self, data):
        self.result['fairness'].clear()
        with patch.object(monitor, 'fetch_json', return_value=data):
            monitor.check_schemascope(self.config, self.release)
        return self.result['fairness'].get('schemascope')

    def test_valid_scores(self):
        result = self.check_response(self.valid_response())
        self.assertEqual(result['evaluated_version'], '0.1.2')
        self.assertEqual(result['totals']['FAIR'], {'obtained': 32, 'maximum': 40, 'percentage': 80})
        self.assertEqual(result['totals']['GROSS'], {'obtained': 56, 'maximum': 70, 'percentage': 80})
        self.assertEqual(result['totals']['FINAL']['score'], 75)
        self.assertEqual(result['validation']['score_consistency_anomalies'], 0)

    def test_provenance(self):
        result = self.check_response(self.valid_response())
        self.assertEqual(result['run_id'], 'test-run')
        self.assertEqual(result['rubric_version'], 'test-rubric')
        self.assertEqual(result['evaluator_version'], 'test-version')
        self.assertEqual(result['evaluated_artifact'], 'fixture.ttl')

    def test_wrong_identifier(self):
        data = self.valid_response()
        data['id'] = 'other'
        self.assertIsNone(self.check_response(data))
        monitor.report.assert_any_call('ERROR', 'SchemaScope record identity', 'Unexpected ontology identifier')

    def test_wrong_namespace(self):
        data = self.valid_response()
        data['evaluation']['artifact']['versionIri'] = 'https://example.org/0.1.2'
        self.assertIsNone(self.check_response(data))

    def test_version_mismatch(self):
        data = self.valid_response()
        data['evaluation']['evaluatedVersion']['label'] = '0.1.1'
        self.assertIsNone(self.check_response(data)['evaluated_version'])

    def test_invalid_scores(self):
        for score, maximum in [(-1, 10), (11, 10), (0, 0), (True, 10), ('8', 10)]:
            with self.subTest(score=score, maximum=maximum):
                data = self.valid_response()
                data['evaluation']['breakdown']['findable'] = {'score': score, 'max': maximum}
                result = self.check_response(data)
                self.assertNotIn('findable', result['scores'])
                self.assertNotIn('FAIR', result['totals'])
                self.assertNotIn('GROSS', result['totals'])
                self.assertGreater(result['validation']['score_consistency_anomalies'], 0)

    def test_missing_criterion(self):
        data = self.valid_response()
        del data['evaluation']['breakdown']['adoption']
        result = self.check_response(data)
        self.assertGreater(result['validation']['score_consistency_anomalies'], 0)
        self.assertEqual(result['totals']['FAIR']['obtained'], 32)

    def test_published_score_mismatch(self):
        data = self.valid_response()
        data['evaluation']['fair'] = 31
        self.assertEqual(self.check_response(data)['validation']['score_consistency_anomalies'], 1)

    def test_invalid_response(self):
        self.assertIsNone(self.check_response([]))

    def test_missing_evaluation(self):
        data = self.valid_response()
        data['evaluation'] = None
        self.assertIsNone(self.check_response(data))

    def test_unavailable(self):
        error = monitor.FetchError('https://example.org', URLError('Offline'), True)
        with patch.object(monitor, 'fetch_json', side_effect=error):
            monitor.check_schemascope(self.config, self.release)
        self.assertNotIn('schemascope', self.result['fairness'])
        monitor.report.assert_any_call('UNAVAILABLE', 'SchemaScope availability', str(error))


class TestMonitoringReport(unittest.TestCase):
    def setUp(self):
        import json
        from pathlib import Path
        from jsonschema import Draft202012Validator, FormatChecker

        self.schema = json.loads((Path(__file__).resolve().parents[1] /
            'schemas/registry-monitoring-report.schema.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(self.schema)
        self.validator = Draft202012Validator(self.schema, format_checker=FormatChecker())
        self.result = {
            'schema_version': '1.0', 'generated_at': '2026-12-20T12:00:00Z',
            'ontology': {'name': 'OAKE', 'prefix': 'oake',
                         'uri': 'https://w3id.org/astrosemantics/oake/',
                         'github_repository': 'astrosemantics/oake'},
            'release': {}, 'registries': {}, 'fairness': {}, 'checks': []
        }
        p = patch.object(monitor, 'MONITORING_REPORT', self.result)
        p.start()
        self.addCleanup(p.stop)
        p = patch.dict(os.environ, {}, clear=True)
        p.start()
        self.addCleanup(p.stop)
        monitor.initialize_services({'registries': {
            'ontoportal_astro': {'name': 'OntoPortal-Astro', 'enabled': True},
            'foops': {'name': 'FOOPS!', 'enabled': False},
            'bartoc': {'name': 'BARTOC', 'enabled': True}
        }})
        monitor.record_execution_context()
        monitor.summarize_checks()

    def add_check(self, status):
        self.result['checks'].append({'timestamp': '2026-12-20T12:00:00Z',
                                      'status': status, 'check': 'Test', 'message': 'Test'})

    def test_empty_report(self):
        self.validator.validate(self.result)
        monitor.validate_report_consistency()
        self.assertEqual(self.result['summary']['total_checks'], 0)

    def test_all_status_counts(self):
        statuses = self.schema['$defs']['check_status']['enum']
        for status in statuses:
            self.add_check(status)
        self.add_check('PASS')
        monitor.summarize_checks()
        self.assertEqual(self.result['summary']['total_checks'], 9)
        self.assertEqual(self.result['summary']['status_counts'],
                         {s: 2 if s == 'PASS' else 1 for s in statuses})
        monitor.validate_report_consistency()
        self.validator.validate(self.result)

    def test_inconsistent_total(self):
        self.result['summary']['total_checks'] = 1
        with self.assertRaisesRegex(ValueError, 'Inconsistent total'):
            monitor.validate_report_consistency()

    def test_inconsistent_sum(self):
        self.result['summary']['status_counts']['PASS'] = 1
        with self.assertRaisesRegex(ValueError, 'Inconsistent status counts'):
            monitor.validate_report_consistency()

    def test_inconsistent_distribution(self):
        self.add_check('PASS')
        monitor.summarize_checks()
        self.result['summary']['status_counts'].update(PASS=0, INFO=1)
        with self.assertRaisesRegex(ValueError, 'Inconsistent count for PASS'):
            monitor.validate_report_consistency()

    def test_local_execution(self):
        self.assertEqual(self.result['execution']['event'], 'local')
        self.assertTrue(all(v is None for k, v in self.result['execution'].items() if k != 'event'))

    def test_github_execution(self):
        mapping = {'event': 'EVENT_NAME', 'workflow': 'WORKFLOW', 'run_id': 'RUN_ID',
                   'run_number': 'RUN_NUMBER', 'run_attempt': 'RUN_ATTEMPT',
                   'repository': 'REPOSITORY', 'branch': 'REF_NAME', 'commit_sha': 'SHA'}
        with patch.dict(os.environ, {'GITHUB_' + v: k for k, v in mapping.items()}):
            monitor.record_execution_context()
        self.assertEqual(self.result['execution'], {k: k for k in mapping})
        self.validator.validate(self.result)

    def test_service_initialization(self):
        services = self.result['services']
        for key, status in [('ontoportal_astro', 'NOT_RUN'), ('ofaire', 'NOT_RUN'),
                            ('foops', 'DISABLED'), ('bartoc', 'NOT_RUN')]:
            self.assertEqual(services[key]['status'], status)
        monitor.initialize_services({'registries': {'ontoportal_astro': {'name': 'Portal', 'enabled': False}}})
        self.assertEqual(self.result['services']['ofaire']['status'], 'DISABLED')

    def test_service_update(self):
        monitor.set_service_status('ontoportal_astro', 'ERROR', 'Test failure')
        service = self.result['services']['ontoportal_astro']
        self.assertEqual(service['status'], 'ERROR')
        self.assertEqual(service['message'], 'Test failure')
        self.assertIn('updated_at', service)
        self.validator.validate(self.result)

    def test_required_root_fields(self):
        for key in self.schema['required']:
            with self.subTest(key=key):
                invalid = self.result.copy()
                del invalid[key]
                self.assertFalse(self.validator.is_valid(invalid))

    def test_invalid_schema_values(self):
        from copy import deepcopy
        cases = [('schema_version', '2.0'), ('generated_at', 'invalid'),
                 ('unexpected', True), ('checks', [{'status': 'WARN'}])]
        for key, value in cases:
            with self.subTest(key=key):
                invalid = deepcopy(self.result)
                invalid[key] = value
                self.assertFalse(self.validator.is_valid(invalid))
        for value in (-1, 1.5, '1', True):
            with self.subTest(count=value):
                invalid = deepcopy(self.result)
                invalid['summary']['status_counts']['PASS'] = value
                self.assertFalse(self.validator.is_valid(invalid))
        invalid = deepcopy(self.result)
        invalid['ontology']['uri'] = 'not a URI'
        self.assertFalse(self.validator.is_valid(invalid))
        invalid = deepcopy(self.result)
        invalid['services']['foops']['status'] = 'PASS'
        self.assertFalse(self.validator.is_valid(invalid))

    def test_nullable_release(self):
        self.result['release'] = dict.fromkeys(('version', 'tag', 'published_at', 'url'))
        self.validator.validate(self.result)


class TestAtomicReportExport(unittest.TestCase):
    def run_export(self, failure=None):
        import json
        import runpy
        import tempfile
        import shutil
        from pathlib import Path
        from contextlib import ExitStack, redirect_stdout
        from io import StringIO
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            (root / 'config').mkdir()
            script = root / 'scripts/check_external_registries.py'
            shutil.copyfile(monitor.__file__, script)
            config = {
                'ontology': {'name': 'OAKE', 'prefix': 'oake',
                             'uri': 'https://w3id.org/astrosemantics/oake/',
                             'github_repository': 'astrosemantics/oake'},
                'monitoring': dict(monitor.HTTP_SETTINGS, request_timeout_seconds=30,
                                   grace_period_hours=72),
                'registries': {key: {'name': key, 'enabled': False}
                               for key in ('lov', 'ontoportal_astro')}
            }
            (root / 'config/external_registries.json').write_text(json.dumps(config), encoding='utf-8')
            target = root / 'registry-monitoring-report.json'
            target.write_text('{"previous": true}', encoding='utf-8')
            response = MagicMock()
            response.__enter__.return_value = response
            response.read.return_value = b'{"tag_name":"v0.1.2"}'
            with ExitStack() as stack:
                stack.enter_context(patch('urllib.request.urlopen', return_value=response))
                output = stack.enter_context(redirect_stdout(StringIO()))
                if failure == 'write':
                    def fail_dump(data, file, **kwargs):
                        file.write('{')
                        raise OSError('Simulated write failure')
                    stack.enter_context(patch('json.dump', side_effect=fail_dump))
                elif failure == 'replace':
                    stack.enter_context(patch.object(Path, 'replace', side_effect=OSError('Simulated replace failure')))
                with self.assertRaises(SystemExit) as exit_context:
                    runpy.run_path(str(script), run_name='__main__')
            self.assertFalse(target.with_suffix('.json.tmp').exists())
            return exit_context.exception.code, json.loads(target.read_text(encoding='utf-8')), output.getvalue()

    def test_successful_atomic_export(self):
        code, result, output = self.run_export()
        self.assertEqual(code, 0)
        self.assertEqual(result['schema_version'], '1.0')
        self.assertEqual(result['release']['version'], '0.1.2')
        self.assertIn('JSON report generated', output)

    def test_write_failure_preserves_previous_report(self):
        code, result, output = self.run_export('write')
        self.assertEqual(code, 1)
        self.assertEqual(result, {'previous': True})
        self.assertIn('[ERROR] JSON export', output)

    def test_replace_failure_preserves_previous_report(self):
        code, result, output = self.run_export('replace')
        self.assertEqual(code, 1)
        self.assertEqual(result, {'previous': True})
        self.assertIn('[ERROR] JSON export', output)
