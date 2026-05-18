"""
WebhookForge - Asynchronous HTTP webhook receiver server.
"""

import asyncio
import json
import time
from datetime import datetime, timezone

from aiohttp import web
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from webhookforge.signature import verify_signature

console = Console()


class WebhookServer:
    """Lightweight async webhook receiver server."""

    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 8080,
        path: str = "/",
        status_code: int = 200,
        response_body: str = '{"status": "ok"}',
        save_to_db: bool = True,
        max_history: int = 100,
        signature_header: str = None,
        signature_secret: str = None,
        verbose: bool = False,
    ):
        self.host = host
        self.port = port
        self.path = path.rstrip("/") or "/"
        self.status_code = status_code
        self.response_body = response_body
        self.save_to_db = save_to_db
        self.max_history = max_history
        self.signature_header = signature_header
        self.signature_secret = signature_secret
        self.verbose = verbose
        self.request_count = 0
        self._db = None

    def _get_db(self):
        """Lazy-load database connection."""
        if self._db is None and self.save_to_db:
            from webhookforge.database import Database
            self._db = Database()
        return self._db

    async def start(self):
        """Start the webhook receiver server."""
        app = web.Application()
        app.router.add_route("*", self.path, self._handle_webhook)
        # Also catch all sub-paths if root path is used
        if self.path == "/":
            app.router.add_route("*", "/{path_info:.*}", self._handle_webhook)

        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, self.host, self.port)
        await site.start()

        # Keep running until interrupted
        try:
            while True:
                await asyncio.sleep(3600)
        except asyncio.CancelledError:
            pass
        finally:
            await runner.cleanup()

    async def _handle_webhook(self, request: web.Request):
        """Handle incoming webhook request."""
        self.request_count += 1
        start_time = time.time()

        # Extract request data
        method = request.method
        path = request.path
        query = dict(request.query)
        headers = dict(request.headers)
        content_type = headers.get("Content-Type", "")

        # Read body
        try:
            raw_body = await request.text()
        except Exception:
            raw_body = ""

        # Parse body based on content type
        parsed_body = self._parse_body(raw_body, content_type)

        processing_time = (time.time() - start_time) * 1000

        # Build request record
        record = {
            "id": self.request_count,
            "method": method,
            "path": path,
            "query": query,
            "headers": headers,
            "body": raw_body,
            "parsed_body": parsed_body,
            "content_type": content_type,
            "source_ip": request.remote,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "processing_time_ms": round(processing_time, 2),
        }

        # Verify signature if configured
        sig_valid = None
        if self.signature_header and self.signature_secret:
            sig_valid = verify_signature(
                body=raw_body,
                secret=self.signature_secret,
                header_name=self.signature_header,
                headers=headers,
            )
            record["signature_valid"] = sig_valid

        # Save to database
        if self.save_to_db:
            db = self._get_db()
            if db:
                saved_id = db.save_request(record)
                record["db_id"] = saved_id

        # Display request
        self._display_request(record, sig_valid)

        # Return configured response
        try:
            resp_data = json.loads(self.response_body)
            return web.json_response(resp_data, status=self.status_code)
        except json.JSONDecodeError:
            return web.Response(
                text=self.response_body,
                status=self.status_code,
                content_type="text/plain",
            )

    def _parse_body(self, body: str, content_type: str):
        """Parse request body based on content type."""
        if not body:
            return None

        if "application/json" in content_type:
            try:
                return json.loads(body)
            except json.JSONDecodeError:
                return body

        if "application/x-www-form-urlencoded" in content_type:
            from urllib.parse import parse_qs
            return parse_qs(body)

        if "multipart/form-data" in content_type:
            return {"_note": "Multipart data received", "_raw_length": len(body)}

        # Try JSON anyway as many webhooks send JSON without proper content-type
        try:
            return json.loads(body)
        except (json.JSONDecodeError, ValueError):
            return body

    def _display_request(self, record: dict, sig_valid: bool = None):
        """Display captured request in terminal."""
        method_colors = {
            "GET": "green",
            "POST": "blue",
            "PUT": "yellow",
            "PATCH": "magenta",
            "DELETE": "red",
            "OPTIONS": "cyan",
            "HEAD": "white",
        }
        color = method_colors.get(record["method"], "white")

        # Build title
        sig_indicator = ""
        if sig_valid is True:
            sig_indicator = " [green]✓ sig[/]"
        elif sig_valid is False:
            sig_indicator = " [red]✗ sig[/]"

        title = (
            f"[bold {color}]{record['method']}[/] "
            f"{record['path']} "
            f"[dim]from {record['source_ip']}[/]"
            f"{sig_indicator}"
        )

        # Build content
        lines = []
        lines.append(f"[dim]#{record['id']} • {record['timestamp']} • {record['processing_time_ms']}ms[/]")

        if record.get("query"):
            lines.append(f"\n[bold]Query Parameters:[/]")
            for k, v in record["query"].items():
                lines.append(f"  [cyan]{k}[/] = {v}")

        if self.verbose:
            lines.append(f"\n[bold]Headers:[/]")
            for k, v in record["headers"].items():
                lines.append(f"  [dim]{k}:[/] {v}")

        if record.get("body"):
            lines.append(f"\n[bold]Body:[/]")

            if isinstance(record.get("parsed_body"), (dict, list)):
                formatted = json.dumps(record["parsed_body"], indent=2, ensure_ascii=False)
                syntax = Syntax(formatted, "json", theme="monokai", word_wrap=True)
                console.print(Panel(title, style="bold"))
                for line in lines:
                    console.print(line)
                console.print(syntax)
                console.print()
                return
            else:
                lines.append(f"  {record['body'][:500]}")

        console.print(Panel("\n".join(lines), title=title, border_style="dim"))
