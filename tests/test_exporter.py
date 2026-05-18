"""Tests for WebhookForge export functionality."""

import json
import pytest

from webhookforge.exporter import export_request


@pytest.fixture
def sample_record():
    """Create a sample request record for testing."""
    return {
        "id": 1,
        "method": "POST",
        "path": "/webhook",
        "headers": {
            "Content-Type": "application/json",
            "X-Custom-Header": "test-value",
        },
        "body": '{"event": "push", "repo": "test"}',
        "source_ip": "192.168.1.1",
    }


class TestExportCurl:
    """Tests for cURL export."""

    def test_basic_curl(self, sample_record):
        """Test basic cURL export."""
        result = export_request(sample_record, "curl")
        assert "curl" in result
        assert "-X POST" in result
        assert "http://192.168.1.1/webhook" in result

    def test_curl_with_headers(self, sample_record):
        """Test cURL export includes headers."""
        result = export_request(sample_record, "curl")
        assert "Content-Type" in result
        assert "X-Custom-Header" in result

    def test_curl_with_body(self, sample_record):
        """Test cURL export includes body data."""
        result = export_request(sample_record, "curl")
        assert "-d" in result


class TestExportPython:
    """Tests for Python requests export."""

    def test_basic_python(self, sample_record):
        """Test basic Python export."""
        result = export_request(sample_record, "python")
        assert "import requests" in result
        assert "requests.post" in result

    def test_python_with_json_body(self, sample_record):
        """Test Python export with JSON body."""
        result = export_request(sample_record, "python")
        assert "json_data" in result


class TestExportFetch:
    """Tests for JavaScript fetch export."""

    def test_basic_fetch(self, sample_record):
        """Test basic fetch export."""
        result = export_request(sample_record, "fetch")
        assert "fetch(" in result
        assert '"method": "POST"' in result

    def test_fetch_with_headers(self, sample_record):
        """Test fetch export includes headers."""
        result = export_request(sample_record, "fetch")
        assert "Content-Type" in result


class TestExportHttpie:
    """Tests for HTTPie export."""

    def test_basic_httpie(self, sample_record):
        """Test basic HTTPie export."""
        result = export_request(sample_record, "httpie")
        assert "http POST" in result
