"""
Provider Detection
==================
Detect the download provider from a URL and return
provider-specific capabilities.
"""

import re
from core.downloader.models import Provider


# Compiled patterns for fast matching
_PATTERNS: list[tuple[re.Pattern, Provider]] = [
    (re.compile(r"(?:https?://)?(?:www\.|m\.)?(?:youtube\.com|youtu\.be)/", re.IGNORECASE), Provider.YOUTUBE),
    (re.compile(r"(?:https?://)?(?:www\.)?instagram\.com/", re.IGNORECASE), Provider.INSTAGRAM),
    (re.compile(r"(?:https?://)?(?:www\.|vm\.)?tiktok\.com/", re.IGNORECASE), Provider.TIKTOK),
]


def detect_provider(url: str) -> Provider:
    """
    Detect the download provider from a URL.

    Args:
        url: The URL to analyze.

    Returns:
        The detected Provider enum value.
    """
    for pattern, provider in _PATTERNS:
        if pattern.search(url):
            return provider
    return Provider.UNKNOWN


def is_supported_url(url: str) -> bool:
    """
    Check if a URL belongs to a supported provider.

    Args:
        url: The URL to check.

    Returns:
        True if the URL is from a supported provider.
    """
    return detect_provider(url) != Provider.UNKNOWN


def is_playlist_url(url: str) -> bool:
    """
    Check if a URL appears to be a playlist.

    Args:
        url: The URL to check.

    Returns:
        True if the URL looks like a playlist.
    """
    return "list=" in url or "/playlist" in url


def get_provider_name(provider: Provider) -> str:
    """
    Get the display name for a provider.

    Args:
        provider: The Provider enum value.

    Returns:
        Human-readable provider name.
    """
    names = {
        Provider.YOUTUBE: "YouTube",
        Provider.INSTAGRAM: "Instagram",
        Provider.TIKTOK: "TikTok",
        Provider.UNKNOWN: "Bilinmiyor",
    }
    return names.get(provider, "Bilinmiyor")
