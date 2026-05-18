"""
WebhookForge - CLI entry point and command definitions.
"""

import asyncio
import sys

import click
from rich.console import Console

from webhookforge import __version__

console = Console()


def print_version(ctx, param, value):
    """Print version and exit."""
    if not value or ctx.resilient_parsing:
        return
    console.print(f"[bold cyan]WebhookForge[/] v{__version__}")
    ctx.exit()


@click.group()
@click.option(
    "--version", "-v",
    is_flag=True,
    expose_value=False,
    is_eager=True,
    callback=print_version,
    help="Show version and exit.",
)
def main():
    """🔗 WebhookForge - Lightweight Webhook Testing & Debugging CLI

    Test, debug and monitor webhooks right from your terminal.
    No account needed. No cloud dependency. 100% local.

    \b
    Quick Start:
      webhookforge listen                    Start webhook receiver on port 8080
      webhookforge listen -p 3000            Use custom port
      webhookforge listen --path /api/hook   Custom endpoint path
      webhookforge history                   View captured webhook history
      webhookforge replay 1                  Replay a captured request
      webhookforge export 1                  Export request as cURL command
    """
    pass


@main.command()
@click.option(
    "--port", "-p",
    default=8080,
    type=int,
    help="Port to listen on (default: 8080).",
)
@click.option(
    "--host", "-h",
    default="0.0.0.0",
    help="Host to bind to (default: 0.0.0.0).",
)
@click.option(
    "--path",
    default="/",
    help="URL path to accept webhooks on (default: /).",
)
@click.option(
    "--status-code",
    default=200,
    type=int,
    help="HTTP status code to respond with (default: 200).",
)
@click.option(
    "--response-body",
    default='{"status": "ok"}',
    help="Response body to send back (default: {\"status\": \"ok\"}).",
)
@click.option(
    "--save/--no-save",
    default=True,
    help="Save captured requests to local database (default: --save).",
)
@click.option(
    "--max-history",
    default=100,
    type=int,
    help="Maximum number of requests to keep in history (default: 100).",
)
@click.option(
    "--signature-header",
    default=None,
    help="Header name for signature verification (e.g., X-Signature-256).",
)
@click.option(
    "--signature-secret",
    default=None,
    help="Secret key for HMAC signature verification.",
)
@click.option(
    "--verbose/--quiet",
    default=False,
    help="Show full request/response details in real-time.",
)
def listen(
    port, host, path, status_code, response_body,
    save, max_history, signature_header, signature_secret, verbose,
):
    """🎧 Start a webhook receiver server.

    Creates a local HTTP server that captures and displays
    incoming webhook requests in real-time.

    \b
    Examples:
      webhookforge listen
      webhookforge listen -p 3000 --path /webhook
      webhookforge listen --signature-header X-Signature-256 --signature-secret mysecret
    """
    from webhookforge.server import WebhookServer

    server = WebhookServer(
        host=host,
        port=port,
        path=path,
        status_code=status_code,
        response_body=response_body,
        save_to_db=save,
        max_history=max_history,
        signature_header=signature_header,
        signature_secret=signature_secret,
        verbose=verbose,
    )

    console.print("\n[bold cyan]🔗 WebhookForge[/] - Webhook Receiver Started")
    console.print(f"   [green]Listening on:[/]   http://{host}:{port}{path}")
    console.print(f"   [green]Response code:[/]   {status_code}")
    console.print(f"   [green]Save history:[/]    {'Yes' if save else 'No'}")

    if signature_header:
        console.print(f"   [green]Signature check:[/] {signature_header} (HMAC-SHA256)")

    console.print("\n   [dim]Press Ctrl+C to stop[/]\n")

    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        console.print("\n[yellow]Server stopped.[/]")


@main.command()
@click.option(
    "--limit", "-l",
    default=20,
    type=int,
    help="Number of recent records to show (default: 20).",
)
@click.option(
    "--method", "-m",
    default=None,
    help="Filter by HTTP method (GET, POST, PUT, DELETE, etc.).",
)
@click.option(
    "--search", "-s",
    default=None,
    help="Search in request body or headers.",
)
@click.option(
    "--clear/--keep",
    default=False,
    help="Clear all history records.",
)
def history(limit, method, search, clear):
    """📋 View webhook request history.

    Browse and search through previously captured webhook requests.

    \b
    Examples:
      webhookforge history
      webhookforge history -l 50
      webhookforge history -m POST
      webhookforge history -s "github"
      webhookforge history --clear
    """
    from webhookforge.database import Database

    db = Database()

    if clear:
        db.clear_history()
        console.print("[green]✓ History cleared.[/]")
        return

    records = db.get_history(limit=limit, method=method, search=search)

    if not records:
        console.print("[yellow]No webhook records found.[/]")
        console.print("[dim]Start a listener with [bold]webhookforge listen[/] to capture requests.[/]")
        return

    from webhookforge.display import display_history_table
    display_history_table(records)


@main.command()
@click.argument("request_id", type=int)
def show(request_id):
    """🔍 Show detailed information for a specific request.

    Display full headers, body, and metadata for a captured webhook.

    \b
    Examples:
      webhookforge show 1
      webhookforge show 42
    """
    from webhookforge.database import Database

    db = Database()
    record = db.get_request(request_id)

    if not record:
        console.print(f"[red]Request #{request_id} not found.[/]")
        sys.exit(1)

    from webhookforge.display import display_request_detail
    display_request_detail(record)


@main.command()
@click.argument("request_id", type=int)
@click.option(
    "--url", "-u",
    default=None,
    help="Target URL to replay to (default: original URL).",
)
@click.option(
    "--method", "-m",
    default=None,
    help="Override HTTP method.",
)
@click.option(
    "--header", "-H",
    multiple=True,
    help="Add extra headers (format: 'Name: Value'). Can be used multiple times.",
)
@click.option(
    "--delay",
    default=0,
    type=float,
    help="Delay before sending in seconds (default: 0).",
)
def replay(request_id, url, method, header, delay):
    """🔄 Replay a captured webhook request.

    Re-send a previously captured request, optionally modifying
    the target URL, method, or headers.

    \b
    Examples:
      webhookforge replay 1
      webhookforge replay 1 -u https://api.example.com/webhook
      webhookforge replay 1 -m PUT -H "Authorization: Bearer token"
    """
    from webhookforge.replay import replay_request

    asyncio.run(replay_request(
        request_id=request_id,
        target_url=url,
        override_method=method,
        extra_headers=list(header),
        delay=delay,
    ))


@main.command()
@click.argument("request_id", type=int)
@click.option(
    "--format", "-f",
    "output_format",
    default="curl",
    type=click.Choice(["curl", "python", "httpie", "fetch"]),
    help="Export format (default: curl).",
)
def export(request_id, output_format):
    """📤 Export a captured request as a command.

    Convert a webhook request into a ready-to-use command
    for cURL, Python requests, HTTPie, or JavaScript fetch.

    \b
    Examples:
      webhookforge export 1
      webhookforge export 1 -f python
      webhookforge export 1 -f httpie
      webhookforge export 1 -f fetch
    """
    from webhookforge.database import Database

    db = Database()
    record = db.get_request(request_id)

    if not record:
        console.print(f"[red]Request #{request_id} not found.[/]")
        sys.exit(1)

    from webhookforge.exporter import export_request
    result = export_request(record, output_format)
    console.print(result)


@main.command()
@click.argument("request_id", type=int)
@click.option(
    "--header",
    default="X-Signature-256",
    help="Signature header name (default: X-Signature-256).",
)
@click.argument("secret")
def verify(request_id, secret, header):
    """🛡️ Verify webhook signature.

    Validate the HMAC-SHA256 signature of a captured request
    to ensure webhook authenticity.

    \b
    Examples:
      webhookforge verify 1 my_secret_key
      webhookforge verify 1 my_secret_key --header X-Hub-Signature-256
    """
    from webhookforge.database import Database
    from webhookforge.signature import verify_signature

    db = Database()
    record = db.get_request(request_id)

    if not record:
        console.print(f"[red]Request #{request_id} not found.[/]")
        sys.exit(1)

    is_valid = verify_signature(
        body=record.get("body", ""),
        secret=secret,
        header_name=header,
        headers=record.get("headers", {}),
    )

    if is_valid:
        console.print(f"[bold green]✓ Signature verified successfully![/]")
    else:
        console.print(f"[bold red]✗ Signature verification failed![/]")
        console.print("[dim]The webhook signature does not match the expected value.[/]")


if __name__ == "__main__":
    main()
