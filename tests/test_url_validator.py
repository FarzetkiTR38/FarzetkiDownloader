"""
URL Validator Tests
===================
Unit tests for URL validation and sanitization.
"""

import pytest

from core.validators.url_validator import is_valid_url, sanitize_url, validate_batch_urls


class TestIsValidUrl:
    """Tests for is_valid_url()."""

    def test_valid_youtube_url(self):
        assert is_valid_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_valid_youtube_short(self):
        assert is_valid_url("https://youtu.be/dQw4w9WgXcQ")

    def test_valid_instagram_url(self):
        assert is_valid_url("https://www.instagram.com/reel/ABC123/")

    def test_valid_tiktok_url(self):
        assert is_valid_url("https://www.tiktok.com/@user/video/1234567890")

    def test_http_url(self):
        assert is_valid_url("http://example.com/video")

    def test_empty_string(self):
        assert not is_valid_url("")

    def test_none_value(self):
        assert not is_valid_url(None)

    def test_plain_text(self):
        assert not is_valid_url("not a url")

    def test_just_domain(self):
        assert not is_valid_url("youtube.com")

    def test_whitespace(self):
        assert not is_valid_url("   ")


class TestSanitizeUrl:
    """Tests for sanitize_url()."""

    def test_strips_whitespace(self):
        assert sanitize_url("  https://youtube.com  ") == "https://youtube.com"

    def test_removes_trailing_slash(self):
        assert sanitize_url("https://youtube.com/") == "https://youtube.com"

    def test_adds_https_scheme(self):
        assert sanitize_url("youtube.com/watch?v=123") == "https://youtube.com/watch?v=123"

    def test_preserves_existing_scheme(self):
        assert sanitize_url("http://example.com") == "http://example.com"


class TestValidateBatchUrls:
    """Tests for validate_batch_urls()."""

    def test_all_valid(self):
        urls = [
            "https://www.youtube.com/watch?v=abc",
            "https://www.youtube.com/watch?v=def",
        ]
        valid, invalid = validate_batch_urls(urls)
        assert len(valid) == 2
        assert len(invalid) == 0

    def test_mixed_valid_invalid(self):
        urls = [
            "https://www.youtube.com/watch?v=abc",
            "not a url",
            "https://www.youtube.com/watch?v=def",
        ]
        valid, invalid = validate_batch_urls(urls)
        assert len(valid) == 2
        assert len(invalid) == 1
        assert invalid[0][0] == 2  # Line number

    def test_empty_lines_skipped(self):
        urls = ["", "  ", "https://www.youtube.com/watch?v=abc", ""]
        valid, invalid = validate_batch_urls(urls)
        assert len(valid) == 1
        assert len(invalid) == 0

    def test_comments_skipped(self):
        urls = ["# This is a comment", "https://www.youtube.com/watch?v=abc"]
        valid, invalid = validate_batch_urls(urls)
        assert len(valid) == 1
        assert len(invalid) == 0

    def test_all_empty(self):
        valid, invalid = validate_batch_urls(["", "  "])
        assert len(valid) == 0
        assert len(invalid) == 0
