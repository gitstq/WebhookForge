"""
WebhookForge - Terminal display utilities with rich formatting.
"""

import json

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich.text import Text
from rich.columns import Columns

console = Console()


def display_history_table(records):
    """Display webhook history as a rich table."""
    table = Table(
        title="📋 Webhook Request History",
        show_header=True,
        header_style="bold cyan",
        border_style="blue",
        expand=True,
    )

    table.add_column("ID", style="bold", width=5)
    table.add_column("Method", width=7)
    table.add_column("Path", width=20)
    table.add_column("Source", width=15)
    table.add_column("Content-Type", width=20)
    table.add_column("Body Size", width=10, justify="right")
    table.add_column("Time", width=22)
    table.add_column("Sig", width=4, justify="center")

    method_colors = {
        "GET": "green",
        "POST": "blue",
        "PUT": "yellow",
        "PATCH": "magenta",
        "DELETE": "red",
        "OPTIONS": "cyan",
        "HEAD": "white",
    }

    for r in records:
        method = r.get("method", "?")
        color = method_colors.get(method, "white")
        body = r.get("body", "")
        body_size = f"{len(body)}b" if body else "-"
        sig = r.get("signature_valid")
        sig_str = "[green]✓[/]" if sig is True else ("[red]✗[/]" if sig is False else "-")

        table.add_row(
            str(r.get("id", "")),
            f"[{color}]{method}[/]",
            r.get("path", "/"),
            r.get("source_ip", "-"),
            (r.get("content_type", "-") or "-")[:20],
            body_size,
            r.get("timestamp", "-")[:22],
            sig_str,
        )

    console.print(table)
    console.print(
        f"\n[dim]Total: {len(records)} records. "
        f"Use [bold]webhookforge show <ID>[/] for details.[/]"
    )


def display_request_detail(record):
    """Display detailed information for a single request."""
    rid = record.get("id", "?")
    method = record.get("method", "?")
    path = record.get("path", "/")

    method_colors = {
        "GET": "green", "POST": "blue", "PUT": "yellow",
        "PATCH": "magenta", "DELETE": "red", "OPTIONS": "cyan",
    }
    color = method_colors.get(method, "white")

    # Header section
    console.print()
    console.print(Panel(
        f"[bold {color}]{method}[/] {path}\n"
        f"[dim]ID: {rid} • {record.get('timestamp', '-')} • "
        f"{record.get('processing_time_ms', 0)}ms[/]",
        title=f"🔗 Request #{rid}",
        border_style="cyan",
    ))

    # General info
    info_table = Table.grid(padding=(0, 2))
    info_table.add_column(style="bold cyan", width=15)
    info_table.add_column()

    info_table.add_row("Source IP:", record.get("source_ip", "-"))
    info_table.add_row("Content-Type:", record.get("content_type", "-"))
    info_table.add_row("Processing:", f"{record.get('processing_time_ms', 0)}ms")

    sig = record.get("signature_valid")
    if sig is not None:
        sig_text = "[green]✓ Valid[/]" if sig else "[red]✗ Invalid[/]"
        info_table.add_row("Signature:", sig_text)

    console.print(info_table)

    # Query parameters
    query = record.get("query", {})
    if query:
        console.print("\n[bold]🔍 Query Parameters:[/]")
        q_table = Table.grid(padding=(0, 2))
        q_table.add_column(style="cyan", width=20)
        q_table.add_column()
        for k, v in query.items():
            q_table.add_row(f"  {k}:", str(v))
        console.print(q_table)

    # Headers
    headers = record.get("headers", {})
    if headers:
        console.print("\n[bold]📋 Headers:[/]")
        h_table = Table.grid(padding=(0, 2))
        h_table.add_column(style="cyan", width=30)
        h_table.add_column()
        for k, v in headers.items():
            h_table.add_row(f"  {k}:", str(v)[:100])
        console.print(h_table)

    # Body
    body = record.get("body", "")
    parsed = record.get("parsed_body")

    if body:
        console.print(f"\n[bold]📝 Body[/] [dim]({len(body)} bytes)[/]:")

        if isinstance(parsed, (dict, list)):
            formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
            syntax = Syntax(formatted, "json", theme="monokai", word_wrap=True)
            console.print(syntax)
        else:
            # Try to detect and format common formats
            display_text = body[:2000]
            if len(body) > 2000:
                display_text += "\n... (truncated)"
            console.print(Panel(display_text, border_style="dim"))

    console.print()
