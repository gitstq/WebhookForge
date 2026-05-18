"""Tests for WebhookForge database operations."""

import json
import os
import tempfile
import pytest

from webhookforge.database import Database


@pytest.fixture
def db():
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    database = Database(db_path=db_path)
    yield database
    os.unlink(db_path)


class TestDatabase:
    """Tests for database operations."""

    def test_init_db(self, db):
        """Test database initialization."""
        assert os.path.exists(db.db_path)

    def test_save_and_get_request(self, db):
        """Test saving and retrieving a request."""
        record = {
            "method": "POST",
            "path": "/webhook",
            "query": {"event": "push"},
            "headers": {"Content-Type": "application/json"},
            "body": '{"action": "push", "ref": "refs/heads/main"}',
            "content_type": "application/json",
            "source_ip": "192.168.1.1",
            "timestamp": "2026-05-18T10:00:00Z",
            "processing_time_ms": 5.2,
        }

        request_id = db.save_request(record)
        assert request_id > 0

        retrieved = db.get_request(request_id)
        assert retrieved is not None
        assert retrieved["method"] == "POST"
        assert retrieved["path"] == "/webhook"
        assert retrieved["source_ip"] == "192.168.1.1"

    def test_get_nonexistent_request(self, db):
        """Test getting a request that doesn't exist."""
        result = db.get_request(99999)
        assert result is None

    def test_get_history(self, db):
        """Test retrieving request history."""
        for i in range(5):
            db.save_request({
                "method": "POST",
                "path": f"/hook{i}",
                "query": {},
                "headers": {},
                "body": f"body{i}",
                "content_type": "text/plain",
                "source_ip": "127.0.0.1",
                "timestamp": f"2026-05-18T10:0{i}:00Z",
                "processing_time_ms": 1.0,
            })

        history = db.get_history(limit=3)
        assert len(history) == 3
        # Should be ordered by ID DESC
        assert history[0]["id"] > history[1]["id"]

    def test_get_history_filter_method(self, db):
        """Test filtering history by method."""
        db.save_request({
            "method": "POST", "path": "/", "query": {},
            "headers": {}, "body": "", "content_type": "",
            "source_ip": "", "timestamp": "2026-05-18T10:00:00Z",
            "processing_time_ms": 0,
        })
        db.save_request({
            "method": "GET", "path": "/", "query": {},
            "headers": {}, "body": "", "content_type": "",
            "source_ip": "", "timestamp": "2026-05-18T10:00:00Z",
            "processing_time_ms": 0,
        })

        post_history = db.get_history(method="POST")
        assert len(post_history) == 1
        assert post_history[0]["method"] == "POST"

        get_history = db.get_history(method="GET")
        assert len(get_history) == 1
        assert get_history[0]["method"] == "GET"

    def test_get_history_search(self, db):
        """Test searching in history."""
        db.save_request({
            "method": "POST", "path": "/github", "query": {},
            "headers": {"X-GitHub-Event": "push"}, "body": '{"repo": "test"}',
            "content_type": "application/json", "source_ip": "",
            "timestamp": "2026-05-18T10:00:00Z", "processing_time_ms": 0,
        })
        db.save_request({
            "method": "POST", "path": "/stripe", "query": {},
            "headers": {}, "body": '{"type": "payment"}',
            "content_type": "application/json", "source_ip": "",
            "timestamp": "2026-05-18T10:00:00Z", "processing_time_ms": 0,
        })

        results = db.get_history(search="github")
        assert len(results) == 1
        assert results[0]["path"] == "/github"

    def test_clear_history(self, db):
        """Test clearing history."""
        db.save_request({
            "method": "POST", "path": "/", "query": {},
            "headers": {}, "body": "", "content_type": "",
            "source_ip": "", "timestamp": "2026-05-18T10:00:00Z",
            "processing_time_ms": 0,
        })

        count = db.clear_history()
        assert count == 1

        history = db.get_history()
        assert len(history) == 0

    def test_json_parsing_in_get_request(self, db):
        """Test that JSON fields are properly parsed."""
        db.save_request({
            "method": "POST", "path": "/",
            "query": {"key": "value"},
            "headers": {"Content-Type": "application/json"},
            "body": '{"name": "test", "value": 42}',
            "content_type": "application/json",
            "source_ip": "", "timestamp": "2026-05-18T10:00:00Z",
            "processing_time_ms": 0,
        })

        record = db.get_request(1)
        assert isinstance(record["query"], dict)
        assert record["query"]["key"] == "value"
        assert isinstance(record["headers"], dict)
        assert isinstance(record["parsed_body"], dict)
        assert record["parsed_body"]["name"] == "test"
