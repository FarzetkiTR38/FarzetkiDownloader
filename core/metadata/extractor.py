"""
Metadata Extractor
==================
High-level metadata extraction using the download engine.
Provides a clean interface for UI components.
"""

import logging
from core.downloader.engine import DownloadEngine
from core.downloader.models import VideoMetadata

logger = logging.getLogger("farzetki.core.metadata")


class MetadataExtractor:
    """
    High-level metadata extractor.

    Wraps the download engine's metadata extraction with
    caching and error handling suitable for UI consumption.
    """

    def __init__(self, engine: DownloadEngine) -> None:
        self._engine = engine
        self._cache: dict[str, VideoMetadata] = {}

    def extract(self, url: str, use_cache: bool = True) -> VideoMetadata:
        """
        Extract metadata for a URL.

        Args:
            url: Video URL.
            use_cache: Whether to use cached results.

        Returns:
            VideoMetadata instance.

        Raises:
            Exception: If extraction fails.
        """
        if use_cache and url in self._cache:
            logger.debug("Cache hit for: %s", url)
            return self._cache[url]

        metadata = self._engine.extract_metadata(url)
        self._cache[url] = metadata
        return metadata

    def clear_cache(self) -> None:
        """Clear the metadata cache."""
        self._cache.clear()
