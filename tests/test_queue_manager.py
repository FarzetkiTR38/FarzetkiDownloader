"""
Queue Manager Tests
===================
Unit tests for the download queue manager.
"""

import pytest

from PySide6.QtCore import QCoreApplication
import sys

from core.downloader.models import DownloadItem, DownloadStatus
from core.queue.queue_manager import QueueManager


@pytest.fixture(scope="session")
def qapp():
    """Create a QCoreApplication for signal/slot testing."""
    app = QCoreApplication.instance()
    if app is None:
        app = QCoreApplication(sys.argv)
    return app


@pytest.fixture
def queue(qapp):
    """Create a fresh QueueManager for each test."""
    return QueueManager(max_concurrent=2)


class TestQueueManager:
    """Tests for QueueManager."""

    def test_add_item(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test1")
        queue.add(item)
        assert len(queue.get_all()) == 1

    def test_remove_item(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test2")
        queue.add(item)
        removed = queue.remove(item.id)
        assert removed is not None
        assert len(queue.get_all()) == 0

    def test_remove_nonexistent(self, queue):
        result = queue.remove("nonexistent")
        assert result is None

    def test_get_item(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test3")
        queue.add(item)
        retrieved = queue.get(item.id)
        assert retrieved is not None
        assert retrieved.url == item.url

    def test_update_status(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test4")
        queue.add(item)
        queue.update_status(item.id, DownloadStatus.DOWNLOADING)
        updated = queue.get(item.id)
        assert updated.status == DownloadStatus.DOWNLOADING

    def test_update_progress(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test5")
        queue.add(item)
        queue.update_progress(item.id, 50.0, "1.5MB/s", "00:30")
        updated = queue.get(item.id)
        assert updated.progress == 50.0
        assert updated.speed == "1.5MB/s"

    def test_cancel(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test6")
        queue.add(item)
        queue.cancel(item.id)
        assert queue.is_cancelled(item.id)
        assert queue.get(item.id).status == DownloadStatus.CANCELLED

    def test_retry(self, queue):
        item = DownloadItem(url="https://youtube.com/watch?v=test7")
        queue.add(item)
        queue.update_status(item.id, DownloadStatus.FAILED)
        queue.retry(item.id)
        assert queue.get(item.id).status == DownloadStatus.WAITING

    def test_get_next_waiting(self, queue):
        item1 = DownloadItem(url="https://youtube.com/watch?v=w1")
        item2 = DownloadItem(url="https://youtube.com/watch?v=w2")
        queue.add(item1)
        queue.add(item2)
        next_item = queue.get_next_waiting()
        assert next_item is not None
        assert next_item.id == item1.id

    def test_max_concurrent_limit(self, queue):
        # Add 3 items, mark 2 as downloading
        items = [DownloadItem(url=f"https://youtube.com/watch?v=c{i}") for i in range(3)]
        for item in items:
            queue.add(item)

        queue.update_status(items[0].id, DownloadStatus.DOWNLOADING)
        queue.update_status(items[1].id, DownloadStatus.DOWNLOADING)

        # Should return None because max_concurrent=2
        assert queue.get_next_waiting() is None

    def test_counts(self, queue):
        item1 = DownloadItem(url="https://youtube.com/watch?v=cnt1")
        item2 = DownloadItem(url="https://youtube.com/watch?v=cnt2")
        item3 = DownloadItem(url="https://youtube.com/watch?v=cnt3")
        queue.add(item1)
        queue.add(item2)
        queue.add(item3)

        queue.update_status(item1.id, DownloadStatus.DOWNLOADING)
        queue.update_status(item2.id, DownloadStatus.COMPLETED)
        queue.update_status(item3.id, DownloadStatus.FAILED)

        assert queue.active_count == 1
        assert queue.completed_count == 1
        assert queue.failed_count == 1
        assert queue.waiting_count == 0

    def test_clear_completed(self, queue):
        items = [DownloadItem(url=f"https://youtube.com/watch?v=cl{i}") for i in range(4)]
        for item in items:
            queue.add(item)

        queue.update_status(items[0].id, DownloadStatus.COMPLETED)
        queue.update_status(items[1].id, DownloadStatus.FAILED)
        queue.update_status(items[2].id, DownloadStatus.CANCELLED)
        # items[3] remains WAITING

        queue.clear_completed()
        remaining = queue.get_all()
        assert len(remaining) == 1
        assert remaining[0].id == items[3].id

    def test_get_by_status(self, queue):
        item1 = DownloadItem(url="https://youtube.com/watch?v=s1")
        item2 = DownloadItem(url="https://youtube.com/watch?v=s2")
        queue.add(item1)
        queue.add(item2)
        queue.update_status(item1.id, DownloadStatus.DOWNLOADING)

        downloading = queue.get_by_status(DownloadStatus.DOWNLOADING)
        assert len(downloading) == 1
        assert downloading[0].id == item1.id

    def test_max_concurrent_setter(self, queue):
        queue.max_concurrent = 5
        assert queue.max_concurrent == 5

        queue.max_concurrent = 0  # Should clamp to 1
        assert queue.max_concurrent == 1

        queue.max_concurrent = 15  # Should clamp to 10
        assert queue.max_concurrent == 10
