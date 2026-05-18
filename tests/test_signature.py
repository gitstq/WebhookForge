"""Tests for WebhookForge signature verification."""

import pytest
from webhookforge.signature import verify_signature, compute_signature


class TestComputeSignature:
    """Tests for signature computation."""

    def test_basic_signature(self):
        """Test basic HMAC-SHA256 signature computation."""
        result = compute_signature("test body", "secret_key")
        assert result.startswith("sha256=")
        assert len(result.split("=")[1]) == 64  # SHA256 hex length

    def test_empty_body(self):
        """Test signature with empty body."""
        result = compute_signature("", "secret")
        assert result.startswith("sha256=")

    def test_deterministic(self):
        """Test that same inputs produce same output."""
        sig1 = compute_signature("body", "secret")
        sig2 = compute_signature("body", "secret")
        assert sig1 == sig2

    def test_different_secrets(self):
        """Test that different secrets produce different signatures."""
        sig1 = compute_signature("body", "secret1")
        sig2 = compute_signature("body", "secret2")
        assert sig1 != sig2


class TestVerifySignature:
    """Tests for signature verification."""

    def test_valid_signature_sha256_format(self):
        """Test verification with sha256=<hex> format (GitHub style)."""
        body = '{"action": "push"}'
        secret = "my_secret"
        sig = compute_signature(body, secret)

        headers = {"X-Signature-256": sig}
        assert verify_signature(body, secret, "X-Signature-256", headers) is True

    def test_invalid_signature(self):
        """Test verification with wrong signature."""
        headers = {"X-Signature-256": "sha256=invalid_hex"}
        assert verify_signature("body", "secret", "X-Signature-256", headers) is False

    def test_missing_header(self):
        """Test verification when signature header is missing."""
        headers = {"Other-Header": "value"}
        assert verify_signature("body", "secret", "X-Signature-256", headers) is False

    def test_case_insensitive_header(self):
        """Test that header lookup is case-insensitive."""
        body = "test"
        secret = "secret"
        sig = compute_signature(body, secret)

        headers = {"x-signature-256": sig}
        assert verify_signature(body, secret, "X-Signature-256", headers) is True

    def test_empty_body(self):
        """Test verification with empty body."""
        assert verify_signature("", "secret", "X-Sig", {"X-Sig": "sha256=abc"}) is False

    def test_empty_secret(self):
        """Test verification with empty secret."""
        assert verify_signature("body", "", "X-Sig", {"X-Sig": "sha256=abc"}) is False
