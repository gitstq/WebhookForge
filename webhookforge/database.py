"""
WebhookForge - Local SQLite database for webhook request storage.
"""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any


class Database:
    """Manage local webhook request history with SQLite."""

    DEFAULT_DB_DIR = os.path.join(str(Path.home()), ".webhookforge")
    DEFAULT_DB_PATH = os.path.join(DEFAULT_DB_DIR, "webhookforge.db")

    def __init__(self, db_path: str = None):
        if db_path is None:
            os.makedirs(self.DEFAULT_DB_DIR, exist_ok=True)
            db_path = self.DEFAULT_DB_PATH
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS webhook_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    method TEXT NOT NULL,
                    path TEXT DEFAULT '/',
                    query TEXT DEFAULT '{}',
                    headers TEXT DEFAULT '{}',
                    body TEXT DEFAULT '',
                    content_type TEXT DEFAULT '',
                    source_ip TEXT DEFAULT '',
                    timestamp TEXT NOT NULL,
                    processing_time_ms REAL DEFAULT 0,
                    signature_valid INTEGER DEFAULT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_method
                ON webhook_requests(method)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp
                ON webhook_requests(timestamp DESC)
            """)

    def save_request(self, record: Dict[str, Any]) -> int:
        """Save a webhook request to the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO webhook_requests
                    (method, path, query, headers, body, content_type,
                     source_ip, timestamp, processing_time_ms, signature_valid)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.get("method", "GET"),
                record.get("path", "/"),
                json.dumps(record.get("query", {}), ensure_ascii=False),
                json.dumps(record.get("headers", {}), ensure_ascii=False),
                record.get("body", ""),
                record.get("content_type", ""),
                record.get("source_ip", ""),
                record.get("timestamp", datetime.utcnow().isoformat()),
                record.get("processing_time_ms", 0),
                1 if record.get("signature_valid") is True
                else (0 if record.get("signature_valid") is False else None),
            ))
            return cursor.lastrowid

    def get_request(self, request_id: int) -> Optional[Dict[str, Any]]:
        """Get a single request by ID."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM webhook_requests WHERE id = ?",
                (request_id,),
            ).fetchone()

            if not row:
                return None

            return self._row_to_dict(row)

    def get_history(
        self,
        limit: int = 20,
        method: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get webhook request history with optional filters."""
        query = "SELECT * FROM webhook_requests WHERE 1=1"
        params = []

        if method:
            query += " AND method = ?"
            params.append(method.upper())

        if search:
            query += " AND (body LIKE ? OR headers LIKE ? OR path LIKE ?)"
            search_term = f"%{search}%"
            params.extend([search_term, search_term, search_term])

        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(query, params).fetchall()
            return [self._row_to_dict(row) for row in rows]

    def clear_history(self) -> int:
        """Clear all history records. Returns number of deleted records."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM webhook_requests")
            count = cursor.fetchone()[0]
            conn.execute("DELETE FROM webhook_requests")
            return count

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convert a database row to a dictionary."""
        d = dict(row)
        # Parse JSON fields
        for field in ["query", "headers"]:
            if d.get(field):
                try:
                    d[field] = json.loads(d[field])
                except (json.JSONDecodeError, TypeError):
                    d[field] = {}
            else:
                d[field] = {}

        # Parse body as JSON if possible
        if d.get("body"):
            try:
                d["parsed_body"] = json.loads(d["body"])
            except (json.JSONDecodeError, TypeError):
                d["parsed_body"] = d["body"]
        else:
            d["parsed_body"] = None

        # Convert signature_valid
        if d.get("signature_valid") is not None:
            d["signature_valid"] = bool(d["signature_valid"])

        return d
