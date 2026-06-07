"""
URL Validator
=============
Validates and sanitizes URLs for supported providers.
"""

import re
from urllib.parse import urlparse


# General URL pattern
_URL_PATTERN = re.compile(
    r"^https?://"
    r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"
    r"localhost|"
    r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
    r"(?::\d+)?"
    r"(?:/?|[/?]\S+)$",
    re.IGNORECASE,
)


def is_valid_url(url: str) -> bool:
    """
    Check if a string is a valid URL.

    Args:
        url: The string to validate.

    Returns:
        True if valid URL format.
    """
    if not url or not isinstance(url, str):
        return False
    url = url.strip()
    return bool(_URL_PATTERN.match(url))


def sanitize_url(url: str) -> str:
    """
    Sanitize and normalize a URL.

    Args:
        url: The URL to sanitize.

    Returns:
        Cleaned URL string.
    """
    url = url.strip()
    # Remove trailing whitespace and common copy-paste artifacts
    url = url.rstrip("/")
    # Ensure scheme
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def validate_batch_urls(urls: list[str]) -> tuple[list[str], list[tuple[int, str]]]:
    """
    Validate a list of URLs.

    Args:
        urls: List of URL strings.

    Returns:
        Tuple of (valid_urls, invalid_entries) where invalid_entries
        is a list of (line_number, url) tuples.
    """
    valid: list[str] = []
    invalid: list[tuple[int, str]] = []

    for i, url in enumerate(urls, 1):
        url = url.strip()
        if not url or url.startswith("#"):
            continue
        sanitized = sanitize_url(url)
        if is_valid_url(sanitized):
            valid.append(sanitized)
        else:
            invalid.append((i, url))

    return valid, invalid
