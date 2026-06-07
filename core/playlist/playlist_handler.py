"""
Playlist Handler
================
Handles playlist metadata retrieval and range parsing.
"""

import logging
import re
from typing import Any

from core.downloader.engine import DownloadEngine

logger = logging.getLogger("farzetki.core.playlist")


def parse_range(range_str: str, total: int) -> tuple[int, int]:
    """
    Parse a range string into start/end indices (1-based).

    Supported formats:
        "1-50"     → (1, 50)
        "20-100"   → (20, 100)
        "50-end"   → (50, total)
        ""         → (1, total)   (all)

    Args:
        range_str: Range string to parse.
        total: Total number of items.

    Returns:
        Tuple of (start, end) — 1-based inclusive.

    Raises:
        ValueError: If the range format is invalid.
    """
    range_str = range_str.strip()

    if not range_str:
        return 1, total

    # Match patterns like "1-50", "20-end"
    match = re.match(r"^(\d+)\s*-\s*(\d+|end)$", range_str, re.IGNORECASE)
    if not match:
        raise ValueError(f"Geçersiz aralık formatı: '{range_str}'. Örnek: 1-50, 20-end")

    start = int(match.group(1))
    end_str = match.group(2)
    end = total if end_str.lower() == "end" else int(end_str)

    if start < 1:
        start = 1
    if end > total:
        end = total
    if start > end:
        raise ValueError(f"Başlangıç ({start}) bitiş ({end}) değerinden büyük olamaz")

    return start, end


class PlaylistHandler:
    """
    Handles playlist metadata retrieval and selective downloading.
    """

    def __init__(self, engine: DownloadEngine) -> None:
        self._engine = engine

    def get_info(self, url: str) -> dict[str, Any]:
        """
        Get playlist metadata.

        Args:
            url: Playlist URL.

        Returns:
            Dict with title, video_count, entries.
        """
        return self._engine.get_playlist_info(url)

    def get_entries_in_range(
        self, entries: list[dict], range_str: str
    ) -> list[dict]:
        """
        Filter playlist entries by range.

        Args:
            entries: Full list of playlist entries.
            range_str: Range string (e.g., "1-50", "20-end", "").

        Returns:
            Filtered list of entries.
        """
        total = len(entries)
        start, end = parse_range(range_str, total)
        # Convert to 0-based indexing
        return entries[start - 1 : end]
