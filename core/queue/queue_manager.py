"""
Queue Manager
=============
Thread-safe download queue with concurrent download limiting,
status management, and pause/resume/cancel/retry operations.
"""

import logging
import threading
from collections import OrderedDict
from typing import Callable

from PySide6.QtCore import QObject, Signal

from core.downloader.models import DownloadItem, DownloadStatus

logger = logging.getLogger("farzetki.core.queue")


class QueueManager(QObject):
    """
    Thread-safe download queue manager.

    Manages download items through their lifecycle:
    WAITING → DOWNLOADING → COMPLETED/FAILED/CANCELLED

    Signals:
        item_added(DownloadItem): A new item was added to the queue.
        item_updated(DownloadItem): An item's status changed.
        item_removed(str): An item was removed (by id).
        queue_changed(): The queue state changed (any operation).
        download_slot_available(): A download slot freed up.
    """

    item_added = Signal(object)
    item_updated = Signal(object)
    item_removed = Signal(str)
    queue_changed = Signal()
    download_slot_available = Signal()

    def __init__(self, max_concurrent: int = 3) -> None:
        super().__init__()
        self._lock = threading.Lock()
        self._items: OrderedDict[str, DownloadItem] = OrderedDict()
        self._max_concurrent = max_concurrent
        self._cancelled_ids: set[str] = set()

    @property
    def max_concurrent(self) -> int:
        """Return maximum concurrent downloads."""
        return self._max_concurrent

    @max_concurrent.setter
    def max_concurrent(self, value: int) -> None:
        """Set maximum concurrent downloads."""
        self._max_concurrent = max(1, min(value, 10))

    def add(self, item: DownloadItem) -> None:
        """
        Add a download item to the queue.

        Args:
            item: The DownloadItem to queue.
        """
        with self._lock:
            self._items[item.id] = item
            logger.info("Queue: Added %s (%s)", item.id, item.url)
        self.item_added.emit(item)
        self.queue_changed.emit()

    def remove(self, item_id: str) -> DownloadItem | None:
        """
        Remove an item from the queue.

        Args:
            item_id: The ID of the item to remove.

        Returns:
            The removed item, or None if not found.
        """
        with self._lock:
            item = self._items.pop(item_id, None)
            self._cancelled_ids.discard(item_id)
        if item:
            logger.info("Queue: Removed %s", item_id)
            self.item_removed.emit(item_id)
            self.queue_changed.emit()
        return item

    def get(self, item_id: str) -> DownloadItem | None:
        """Get an item by ID."""
        with self._lock:
            return self._items.get(item_id)

    def update_status(self, item_id: str, status: DownloadStatus) -> None:
        """
        Update an item's status.

        Args:
            item_id: The item ID.
            status: New DownloadStatus.
        """
        with self._lock:
            item = self._items.get(item_id)
            if item:
                item.status = status
                logger.debug("Queue: %s -> %s", item_id, status.value)

        if item:
            self.item_updated.emit(item)
            self.queue_changed.emit()

            if status in (DownloadStatus.COMPLETED, DownloadStatus.FAILED, DownloadStatus.CANCELLED):
                self.download_slot_available.emit()

    def update_progress(
        self, item_id: str, progress: float, speed: str = "", eta: str = ""
    ) -> None:
        """Update download progress for an item."""
        with self._lock:
            item = self._items.get(item_id)
            if item:
                item.progress = progress
                item.speed = speed
                item.eta = eta
        if item:
            self.item_updated.emit(item)

    def cancel(self, item_id: str) -> None:
        """Mark an item as cancelled."""
        with self._lock:
            self._cancelled_ids.add(item_id)
        self.update_status(item_id, DownloadStatus.CANCELLED)

    def is_cancelled(self, item_id: str) -> bool:
        """Check if an item has been cancelled."""
        with self._lock:
            return item_id in self._cancelled_ids

    def retry(self, item_id: str) -> None:
        """Reset a failed/cancelled item to waiting status."""
        with self._lock:
            item = self._items.get(item_id)
            if item and item.status in (DownloadStatus.FAILED, DownloadStatus.CANCELLED):
                item.status = DownloadStatus.WAITING
                item.progress = 0.0
                item.error_message = ""
                self._cancelled_ids.discard(item_id)
                logger.info("Queue: Retry %s", item_id)
        if item:
            self.item_updated.emit(item)
            self.queue_changed.emit()
            self.download_slot_available.emit()

    def get_next_waiting(self) -> DownloadItem | None:
        """
        Get the next item in WAITING status, if a slot is available.

        Returns:
            Next DownloadItem to process, or None.
        """
        with self._lock:
            active_count = sum(
                1 for item in self._items.values()
                if item.status == DownloadStatus.DOWNLOADING
            )
            if active_count >= self._max_concurrent:
                return None

            for item in self._items.values():
                if item.status == DownloadStatus.WAITING:
                    return item
        return None

    def get_all(self) -> list[DownloadItem]:
        """Return all items in queue order."""
        with self._lock:
            return list(self._items.values())

    def get_by_status(self, status: DownloadStatus) -> list[DownloadItem]:
        """Return items with a specific status."""
        with self._lock:
            return [item for item in self._items.values() if item.status == status]

    @property
    def active_count(self) -> int:
        """Count of currently downloading items."""
        with self._lock:
            return sum(
                1 for item in self._items.values()
                if item.status == DownloadStatus.DOWNLOADING
            )

    @property
    def waiting_count(self) -> int:
        """Count of items waiting to download."""
        with self._lock:
            return sum(
                1 for item in self._items.values()
                if item.status == DownloadStatus.WAITING
            )

    @property
    def completed_count(self) -> int:
        """Count of completed items."""
        with self._lock:
            return sum(
                1 for item in self._items.values()
                if item.status == DownloadStatus.COMPLETED
            )

    @property
    def failed_count(self) -> int:
        """Count of failed items."""
        with self._lock:
            return sum(
                1 for item in self._items.values()
                if item.status == DownloadStatus.FAILED
            )

    def clear_completed(self) -> None:
        """Remove all completed, failed, and cancelled items."""
        with self._lock:
            to_remove = [
                item_id for item_id, item in self._items.items()
                if item.status in (
                    DownloadStatus.COMPLETED,
                    DownloadStatus.FAILED,
                    DownloadStatus.CANCELLED,
                )
            ]
            for item_id in to_remove:
                self._items.pop(item_id, None)
                self._cancelled_ids.discard(item_id)

        for item_id in to_remove:
            self.item_removed.emit(item_id)
        self.queue_changed.emit()
