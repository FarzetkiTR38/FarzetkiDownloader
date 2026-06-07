"""
Converter Tests
===============
Unit tests for the FFmpeg converter module.
"""

import os
import tempfile

import pytest

from core.converter.ffmpeg_converter import FFmpegConverter


@pytest.fixture
def converter():
    """Create an FFmpegConverter instance."""
    return FFmpegConverter()


class TestFFmpegConverter:
    """Tests for FFmpegConverter."""

    def test_can_convert_mkv_to_mp4(self, converter):
        assert converter.can_convert("video.mkv", "mp4")

    def test_can_convert_webm_to_mp4(self, converter):
        assert converter.can_convert("video.webm", "mp4")

    def test_can_convert_mp4_to_mp3(self, converter):
        assert converter.can_convert("video.mp4", "mp3")

    def test_can_convert_mp4_to_wav(self, converter):
        assert converter.can_convert("video.mp4", "wav")

    def test_cannot_convert_mp3_to_mp4(self, converter):
        assert not converter.can_convert("audio.mp3", "mp4")

    def test_cannot_convert_mp4_to_mkv(self, converter):
        assert not converter.can_convert("video.mp4", "mkv")

    def test_can_convert_with_dot_prefix(self, converter):
        assert converter.can_convert("video.mkv", ".mp4")

    def test_can_convert_case_insensitive(self, converter):
        assert converter.can_convert("video.MKV", "mp4")

    def test_convert_nonexistent_file_raises(self, converter):
        with pytest.raises(FileNotFoundError):
            converter.convert("/nonexistent/file.mkv", "mp4")

    def test_convert_unsupported_raises(self, converter):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            f.write(b"test")
            temp_path = f.name

        try:
            with pytest.raises(ValueError):
                converter.convert(temp_path, "mp4")
        finally:
            os.unlink(temp_path)

    def test_valid_conversions_dict(self, converter):
        assert ".mkv" in converter.VALID_CONVERSIONS
        assert ".webm" in converter.VALID_CONVERSIONS
        assert ".mp4" in converter.VALID_CONVERSIONS
        assert ".avi" in converter.VALID_CONVERSIONS
        assert ".mov" in converter.VALID_CONVERSIONS

    def test_set_ffmpeg_path(self, converter):
        converter.set_ffmpeg_path("/custom/path/ffmpeg")
        # Should not crash, just update internal path
        assert True
