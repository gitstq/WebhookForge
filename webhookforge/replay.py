"""
WebhookForge - Webhook request replay functionality.
"""

import asyncio
import json

import aiohttp
from rich.console import Console

console = Console()


async def replay_request(
    request_id: int,
    target_url: str = None,
    override_method: str = None,
    extra_headers: list = None,
    delay: float = 0,
):
    """Replay a captured webhook request.

    Args:
        request_id: ID of the request to replay.
        target_url: Override target URL (default: original source).
        override_method: Override HTTP method.
        extra_headers: Additional headers to include.
        delay: Delay before sending in seconds.
    """
    from webhookforge.database import Database

    db = Database()
    record = db.get_request(request_id)

    if not record:
        console.print(f"[red]Request #{request_id} not found.[/]")
        return

    # Determine target URL
    url = target_url or f"http://localhost:8080{record.get('path', '/')}"
    method = (override_method or record.get("method", "POST")).upper()

    # Build headers
    headers = {}
    original_headers = record.get("headers", {})
    # Forward relevant headers, skip hop-by-hop headers
    skip_headers = {"host", "connection", "content-length", "transfer-encoding"}
    for k, v in original_headers.items():
        if k.lower() not in skip_headers:
            headers[k] = v

    # Add extra headers
    if extra_headers:
        for h in extra_headers:
            if ":" in h:
                k, v = h.split(":", 1)
                headers[k.strip()] = v.strip()

    body = record.get("body", "")

    if delay > 0:
        console.print(f"[dim]Waiting {delay}s before replay...[/]")
        await asyncio.sleep(delay)

    console.print(f"\n[bold cyan]🔄 Replaying Request #{request_id}[/]")
    console.print(f"   [green]URL:[/]    {url}")
    console.print(f"   [green]Method:[/] {method}")
    console.print(f"   [green]Body:[/]   {len(body)} bytes")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.request(
                method=method,
                url=url,
                headers=headers,
                data=body,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as response:
                status = response.status
                resp_text = await response.text()

                console.print(f"\n   [bold]Response:[/]")
                console.print(f"   Status: [{'green' if status < 400 else 'red'}]{status}[/]")
                console.print(f"   Body:   {resp_text[:500]}")

                if status < 400:
                    console.print(f"\n[green]✓ Replay completed successfully.[/]")
                else:
                    console.print(f"\n[yellow]⚠ Replay completed with error status {status}.[/]")

    except aiohttp.ClientError as e:
        console.print(f"[red]✗ Replay failed: {e}[/]")
    except asyncio.TimeoutError:
        console.print(f"[red]✗ Replay timed out after 30 seconds.[/]")
