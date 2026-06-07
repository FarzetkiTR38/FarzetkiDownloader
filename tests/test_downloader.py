"""
Downloader Tests
================
Unit tests for download models, providers, and engine configuration.
"""

import pytest

from core.downloader.models import (
    DownloadItem,
    DownloadResult,
    DownloadStatus,
    MediaFormat,
    QualityPreset,
    Provider,
    VideoMetadata,
)
from core.downloader.providers import detect_provider


class TestDownloadStatus:
    """Tests for DownloadStatus enum."""

    def test_values(self):
        assert DownloadStatus.WAITING.value == "waiting"
        assert DownloadStatus.DOWNLOADING.value == "downloading"
        assert DownloadStatus.COMPLETED.value == "completed"
        assert DownloadStatus.FAILED.value == "failed"
        assert DownloadStatus.CANCELLED.value == "cancelled"


class TestMediaFormat:
    """Tests for MediaFormat enum."""

    def test_values(self):
        assert MediaFormat.MP4.value == "mp4"
        assert MediaFormat.MP3.value == "mp3"
        assert MediaFormat.WAV.value == "wav"


class TestQualityPreset:
    """Tests for QualityPreset enum."""

    def test_values(self):
        assert QualityPreset.BEST.value == "best"
        assert QualityPreset.P1080.value == "1080p"
        assert QualityPreset.P720.value == "720p"
        assert QualityPreset.P480.value == "480p"
        assert QualityPreset.P360.value == "360p"


class TestDownloadItem:
    """Tests for DownloadItem dataclass."""

    def test_default_values(self):
        item = DownloadItem(url="https://youtube.com/watch?v=test")
        assert item.url == "https://youtube.com/watch?v=test"
        assert item.format == MediaFormat.MP4
        assert item.quality == QualityPreset.BEST
        assert item.status == DownloadStatus.WAITING
        assert item.progress == 0.0
        assert item.id  # Should have auto-generated ID

    def test_unique_ids(self):
        item1 = DownloadItem(url="https://example.com/1")
        item2 = DownloadItem(url="https://example.com/2")
        assert item1.id != item2.id

    def test_to_dict(self):
        item = DownloadItem(
            url="https://youtube.com/watch?v=test",
            title="Test Video",
            format=MediaFormat.MP4,
        )
        d = item.to_dict()
        assert d["url"] == "https://youtube.com/watch?v=test"
        assert d["title"] == "Test Video"
        assert d["format"] == "mp4"
        assert d["status"] == "waiting"


class TestDownloadResult:
    """Tests for DownloadResult dataclass."""

    def test_success_result(self):
        item = DownloadItem(url="https://example.com")
        result = DownloadResult(
            success=True, item=item, file_path="/path/to/file.mp4", file_size=1024
        )
        assert result.success
        assert result.file_size == 1024

    def test_failure_result(self):
        item = DownloadItem(url="https://example.com")
        result = DownloadResult(success=False, item=item, error="Network error")
        assert not result.success
        assert result.error == "Network error"


class TestVideoMetadata:
    """Tests for VideoMetadata dataclass."""

    def test_duration_str_short(self):
        meta = VideoMetadata(duration=65)
        assert meta.duration_str == "01:05"

    def test_duration_str_long(self):
        meta = VideoMetadata(duration=3723)
        assert meta.duration_str == "01:02:03"

    def test_duration_str_zero(self):
        meta = VideoMetadata(duration=0)
        assert meta.duration_str == "00:00"

    def test_size_str_bytes(self):
        meta = VideoMetadata(estimated_size=500)
        assert "B" in meta.size_str

    def test_size_str_mb(self):
        meta = VideoMetadata(estimated_size=5 * 1024 * 1024)
        assert "MB" in meta.size_str

    def test_size_str_unknown(self):
        meta = VideoMetadata(estimated_size=0)
        assert meta.size_str == "Bilinmiyor"


class TestDetectProvider:
    """Tests for detect_provider()."""

    def test_youtube(self):
        assert detect_provider("https://www.youtube.com/watch?v=abc") == Provider.YOUTUBE

    def test_youtube_short(self):
        assert detect_provider("https://youtu.be/abc") == Provider.YOUTUBE

    def test_instagram(self):
        assert detect_provider("https://www.instagram.com/reel/abc") == Provider.INSTAGRAM

    def test_tiktok(self):
        assert detect_provider("https://www.tiktok.com/@user/video/123") == Provider.TIKTOK

    def test_unknown(self):
        assert detect_provider("https://example.com/video") == Provider.UNKNOWN
