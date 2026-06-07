"""
Path Validator Tests
====================
Unit tests for path validation and filename sanitization.
"""

import os
import tempfile

import pytest

from core.validators.path_validator import (
    sanitize_filename,
    is_valid_directory,
    ensure_directory,
    get_unique_filepath,
)


class TestSanitizeFilename:
    """Tests for sanitize_filename()."""

    def test_normal_filename(self):
        assert sanitize_filename("video.mp4") == "video.mp4"

    def test_removes_invalid_chars(self):
        result = sanitize_filename('video<>:"/\\|?*.mp4')
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result
        assert '"' not in result
        assert "|" not in result
        assert "?" not in result
        assert "*" not in result

    def test_handles_reserved_names(self):
        result = sanitize_filename("CON.mp4")
        assert result.startswith("_")

    def test_handles_empty_string(self):
        assert sanitize_filename("") == "unnamed"

    def test_strips_dots_and_spaces(self):
        result = sanitize_filename("...video.mp4...")
        assert not result.startswith(".")
        assert not result.endswith(".")

    def test_truncates_long_name(self):
        long_name = "a" * 300 + ".mp4"
        result = sanitize_filename(long_name)
        assert len(result) <= 255

    def test_unicode_filename(self):
        result = sanitize_filename("müzik_dosyası.mp3")
        assert result == "müzik_dosyası.mp3"

    def test_nul_reserved(self):
        result = sanitize_filename("NUL")
        assert result.startswith("_")


class TestIsValidDirectory:
    """Tests for is_valid_directory()."""

    def test_valid_temp_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            assert is_valid_directory(tmpdir)

    def test_empty_path(self):
        assert not is_valid_directory("")

    def test_nonexistent_path(self):
        assert not is_valid_directory("/nonexistent/directory/path")

    def test_file_path(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            try:
                assert not is_valid_directory(f.name)
            finally:
                os.unlink(f.name)


class TestEnsureDirectory:
    """Tests for ensure_directory()."""

    def test_creates_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "subdir", "nested")
            result = ensure_directory(new_dir)
            assert result.is_dir()

    def test_existing_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = ensure_directory(tmpdir)
            assert result.is_dir()


class TestGetUniqueFilepath:
    """Tests for get_unique_filepath()."""

    def test_unique_when_no_conflict(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = get_unique_filepath(tmpdir, "video.mp4")
            assert result.endswith("video.mp4")

    def test_increments_counter(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create existing file
            existing = os.path.join(tmpdir, "video.mp4")
            with open(existing, "w") as f:
                f.write("test")

            result = get_unique_filepath(tmpdir, "video.mp4")
            assert "video (1).mp4" in result
