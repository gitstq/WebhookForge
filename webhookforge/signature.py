"""
WebhookForge - HMAC signature verification for webhooks.
"""

import hashlib
import hmac


def verify_signature(
    body: str,
    secret: str,
    header_name: str,
    headers: dict,
) -> bool:
    """Verify HMAC-SHA256 signature of a webhook request.

    Supports common webhook signature formats:
    - GitHub: sha256=<hex>
    - Stripe: v1=<hex>
    - Slack: v0=<hex>
    - Generic: <hex>

    Args:
        body: Raw request body string.
        secret: Secret key for HMAC computation.
        header_name: Name of the header containing the signature.
        headers: Dictionary of request headers.

    Returns:
        True if signature is valid, False otherwise.
    """
    if not body or not secret:
        return False

    # Find the signature header (case-insensitive lookup)
    signature_value = None
    header_lower = header_name.lower()
    for k, v in headers.items():
        if k.lower() == header_lower:
            signature_value = v
            break

    if not signature_value:
        return False

    # Compute expected signature
    expected = compute_signature(body, secret)

    # Compare with provided signature
    return _safe_compare(expected, signature_value)


def compute_signature(body: str, secret: str) -> str:
    """Compute HMAC-SHA256 signature for a body.

    Args:
        body: Raw request body string.
        secret: Secret key for HMAC computation.

    Returns:
        Hex digest string with 'sha256=' prefix.
    """
    mac = hmac.new(
        secret.encode("utf-8"),
        body.encode("utf-8"),
        hashlib.sha256,
    )
    return f"sha256={mac.hexdigest()}"


def _safe_compare(expected: str, provided: str) -> bool:
    """Safely compare signature strings, handling various formats.

    Supports formats like:
    - sha256=<hex>
    - v1=<hex>
    - v0=<hex>
    - <hex>
    """
    # Extract hex from expected (remove prefix)
    expected_hex = expected.split("=", 1)[-1] if "=" in expected else expected

    # Extract hex from provided (handle various prefixes)
    provided_hex = provided
    if "=" in provided:
        provided_hex = provided.split("=", 1)[-1]

    # Use constant-time comparison to prevent timing attacks
    return hmac.compare_digest(expected_hex, provided_hex)
