"""
WebhookForge - Request export to various formats.
"""

import json
import shlex


def export_request(record: dict, output_format: str = "curl") -> str:
    """Export a webhook request as a command string.

    Args:
        record: Request record dictionary.
        output_format: Export format (curl, python, httpie, fetch).

    Returns:
        Formatted command string.
    """
    method = record.get("method", "POST")
    path = record.get("path", "/")
    headers = record.get("headers", {})
    body = record.get("body", "")
    source_ip = record.get("source_ip", "localhost")
    url = f"http://{source_ip}{path}"

    if output_format == "curl":
        return _export_curl(method, url, headers, body)
    elif output_format == "python":
        return _export_python(method, url, headers, body)
    elif output_format == "httpie":
        return _export_httpie(method, url, headers, body)
    elif output_format == "fetch":
        return _export_fetch(method, url, headers, body)
    else:
        return _export_curl(method, url, headers, body)


def _export_curl(method: str, url: str, headers: dict, body: str) -> str:
    """Export as cURL command."""
    parts = [f"curl -X {method}"]

    # Add headers
    skip = {"host", "content-length", "connection", "accept-encoding", "transfer-encoding"}
    for k, v in headers.items():
        if k.lower() not in skip:
            parts.append(f'  -H {shlex.quote(f"{k}: {v}")}')

    # Add body
    if body:
        parts.append(f"  -d {shlex.quote(body)}")

    parts.append(f"  {shlex.quote(url)}")

    return " \\\n".join(parts)


def _export_python(method: str, url: str, headers: dict, body: str) -> str:
    """Export as Python requests code."""
    skip = {"host", "content-length", "connection", "accept-encoding", "transfer-encoding"}
    filtered_headers = {
        k: v for k, v in headers.items()
        if k.lower() not in skip
    }

    lines = ["import requests", ""]

    if filtered_headers:
        lines.append(f"headers = {json.dumps(filtered_headers, indent=4, ensure_ascii=False)}")

    if body:
        try:
            parsed = json.loads(body)
            lines.append(f"\njson_data = {json.dumps(parsed, indent=4, ensure_ascii=False)}")
            lines.append(f"\nresponse = requests.{method.lower()}(")
            lines.append(f'    "{url}",')
            if filtered_headers:
                lines.append("    headers=headers,")
            lines.append("    json=json_data,")
            lines.append(")")
        except (json.JSONDecodeError, ValueError):
            lines.append(f'\ndata = {repr(body)}')
            lines.append(f"\nresponse = requests.{method.lower()}(")
            lines.append(f'    "{url}",')
            if filtered_headers:
                lines.append("    headers=headers,")
            lines.append("    data=data,")
            lines.append(")")
    else:
        lines.append(f"\nresponse = requests.{method.lower()}(")
        lines.append(f'    "{url}",')
        if filtered_headers:
            lines.append("    headers=headers,")
        lines.append(")")
        lines.append("")

    lines.append("\nprint(response.status_code)")
    lines.append("print(response.text)")

    return "\n".join(lines)


def _export_httpie(method: str, url: str, headers: dict, body: str) -> str:
    """Export as HTTPie command."""
    parts = [f"http {method}"]

    skip = {"host", "content-length", "connection", "accept-encoding", "transfer-encoding"}
    for k, v in headers.items():
        if k.lower() not in skip:
            parts.append(f'  {shlex.quote(f"{k}:{v}")}')

    if body:
        try:
            parsed = json.loads(body)
            for k, v in parsed.items():
                parts.append(f"  {shlex.quote(f'{k}={v}')}")
        except (json.JSONDecodeError, ValueError):
            parts.append(f"  <<< {shlex.quote(body)}")

    parts.append(f"  {shlex.quote(url)}")

    return " \\\n".join(parts)


def _export_fetch(method: str, url: str, headers: dict, body: str) -> str:
    """Export as JavaScript fetch code."""
    skip = {"host", "content-length", "connection", "accept-encoding", "transfer-encoding"}
    filtered_headers = {
        k: v for k, v in headers.items()
        if k.lower() not in skip
    }

    options = {
        "method": method,
    }

    if filtered_headers:
        options["headers"] = filtered_headers

    if body:
        try:
            json.loads(body)
            options["body"] = body
        except (json.JSONDecodeError, ValueError):
            options["body"] = body

    lines = [
        "fetch(",
        f'  "{url}",',
        f"  {json.dumps(options, indent=4, ensure_ascii=False)}",
        ")",
        "  .then(response => response.json())",
        "  .then(data => console.log(data))",
        "  .catch(error => console.error(error));",
    ]

    return "\n".join(lines)
