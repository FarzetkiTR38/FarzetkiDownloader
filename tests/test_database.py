"""
Database Tests
==============
Unit tests for database connection, migrations, and repositories.
"""

import os
import tempfile

import pytest

from database.connection import DatabaseConnection
from database.migrations import run_migrations
from database.models import DownloadRecord, HistoryRecord
from database.repositories.download_repository import DownloadRepository
from database.repositories.history_repository import HistoryRepository
from database.repositories.settings_repository import SettingsRepository


@pytest.fixture
def db():
    """Create a temporary SQLite database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    # Reset singleton for clean test
    DatabaseConnection.reset_instance()
    connection = DatabaseConnection.get_instance(db_path)
    run_migrations(connection)
    yield connection

    connection.close()
    DatabaseConnection.reset_instance()
    try:
        os.unlink(db_path)
    except OSError:
        pass


class TestDatabaseConnection:
    """Tests for DatabaseConnection."""

    def test_singleton(self, db):
        instance1 = DatabaseConnection.get_instance()
        instance2 = DatabaseConnection.get_instance()
        assert instance1 is instance2

    def test_get_connection(self, db):
        conn = db.get_connection()
        assert conn is not None

    def test_execute(self, db):
        cursor = db.execute("SELECT 1 as val")
        row = cursor.fetchone()
        assert row["val"] == 1


class TestMigrations:
    """Tests for database migrations."""

    def test_tables_created(self, db):
        cursor = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = {row["name"] for row in cursor.fetchall()}
        assert "downloads" in tables
        assert "history" in tables
        assert "settings" in tables
        assert "schema_version" in tables

    def test_schema_version(self, db):
        cursor = db.execute("SELECT MAX(version) as v FROM schema_version")
        row = cursor.fetchone()
        assert row["v"] == 1


class TestDownloadRepository:
    """Tests for DownloadRepository."""

    def test_add_and_get(self, db):
        repo = DownloadRepository(db)
        record = DownloadRecord(
            id="test-001",
            url="https://youtube.com/watch?v=test",
            title="Test Video",
            provider="youtube",
            format="mp4",
            quality="best",
            status="waiting",
        )
        repo.add(record)
        retrieved = repo.get("test-001")
        assert retrieved is not None
        assert retrieved.url == "https://youtube.com/watch?v=test"
        assert retrieved.title == "Test Video"

    def test_update_status(self, db):
        repo = DownloadRepository(db)
        record = DownloadRecord(id="test-002", url="https://example.com", status="waiting")
        repo.add(record)
        repo.update_status("test-002", "downloading")
        updated = repo.get("test-002")
        assert updated.status == "downloading"

    def test_update_progress(self, db):
        repo = DownloadRepository(db)
        record = DownloadRecord(id="test-003", url="https://example.com", status="downloading")
        repo.add(record)
        repo.update_progress("test-003", 75.5)
        updated = repo.get("test-003")
        assert updated.progress == pytest.approx(75.5)

    def test_get_all(self, db):
        repo = DownloadRepository(db)
        for i in range(3):
            repo.add(DownloadRecord(id=f"all-{i}", url=f"https://example.com/{i}"))
        records = repo.get_all()
        assert len(records) >= 3

    def test_get_by_status(self, db):
        repo = DownloadRepository(db)
        repo.add(DownloadRecord(id="s-1", url="https://a.com", status="waiting"))
        repo.add(DownloadRecord(id="s-2", url="https://b.com", status="completed"))
        waiting = repo.get_by_status("waiting")
        assert any(r.id == "s-1" for r in waiting)

    def test_count_by_status(self, db):
        repo = DownloadRepository(db)
        repo.add(DownloadRecord(id="c-1", url="https://a.com", status="waiting"))
        repo.add(DownloadRecord(id="c-2", url="https://b.com", status="waiting"))
        repo.add(DownloadRecord(id="c-3", url="https://c.com", status="completed"))
        counts = repo.count_by_status()
        assert counts.get("waiting", 0) >= 2
        assert counts.get("completed", 0) >= 1

    def test_delete(self, db):
        repo = DownloadRepository(db)
        repo.add(DownloadRecord(id="del-1", url="https://example.com"))
        repo.delete("del-1")
        assert repo.get("del-1") is None


class TestHistoryRepository:
    """Tests for HistoryRepository."""

    def test_add_and_get_all(self, db):
        repo = HistoryRepository(db)
        record_id = repo.add(
            url="https://youtube.com/watch?v=hist1",
            title="History Video",
            format="mp4",
            status="completed",
        )
        assert record_id > 0
        records = repo.get_all()
        assert len(records) >= 1

    def test_search(self, db):
        repo = HistoryRepository(db)
        repo.add(url="https://youtube.com", title="Search Test", format="mp4", status="completed")
        results = repo.search("Search")
        assert len(results) >= 1

    def test_count(self, db):
        repo = HistoryRepository(db)
        initial = repo.count()
        repo.add(url="https://example.com", title="Count Test", format="mp4", status="completed")
        assert repo.count() == initial + 1

    def test_clear(self, db):
        repo = HistoryRepository(db)
        repo.add(url="https://example.com", title="Clear Test", format="mp4", status="completed")
        repo.clear()
        assert repo.count() == 0


class TestSettingsRepository:
    """Tests for SettingsRepository."""

    def test_set_and_get(self, db):
        repo = SettingsRepository(db)
        repo.set("language", "tr")
        assert repo.get("language") == "tr"

    def test_get_default(self, db):
        repo = SettingsRepository(db)
        assert repo.get("nonexistent", "default") == "default"

    def test_get_all(self, db):
        repo = SettingsRepository(db)
        repo.set("key1", "val1")
        repo.set("key2", "val2")
        all_settings = repo.get_all()
        assert all_settings.get("key1") == "val1"
        assert all_settings.get("key2") == "val2"

    def test_update_existing(self, db):
        repo = SettingsRepository(db)
        repo.set("update_key", "old_value")
        repo.set("update_key", "new_value")
        assert repo.get("update_key") == "new_value"

    def test_delete(self, db):
        repo = SettingsRepository(db)
        repo.set("delete_key", "value")
        repo.delete("delete_key")
        assert repo.get("delete_key") is None
