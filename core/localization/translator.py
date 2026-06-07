"""
Translator
==========
JSON-based translation engine with language switching support.
Provides a global `tr()` function for easy string translation.
"""

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger("farzetki.core.localization")

_LOCALES_DIR = Path(__file__).parent
_current_language: str = "tr"
_translations: dict[str, str] = {}
_loaded_languages: dict[str, dict[str, str]] = {}


def load_language(lang: str) -> dict[str, str]:
    """
    Load a language file.

    Args:
        lang: Language code (e.g., "tr", "en").

    Returns:
        Dictionary of translation key → translated string.
    """
    if lang in _loaded_languages:
        return _loaded_languages[lang]

    lang_file = _LOCALES_DIR / f"{lang}.json"
    try:
        with open(lang_file, "r", encoding="utf-8") as f:
            translations = json.load(f)
        _loaded_languages[lang] = translations
        logger.info("Language loaded: %s (%d keys)", lang, len(translations))
        return translations
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logger.error("Failed to load language '%s': %s", lang, e)
        return {}


def set_language(lang: str) -> None:
    """
    Set the active language.

    Args:
        lang: Language code (e.g., "tr", "en").
    """
    global _current_language, _translations
    _current_language = lang
    _translations = load_language(lang)
    logger.info("Language set to: %s", lang)


def get_language() -> str:
    """Return the current language code."""
    return _current_language


def tr(key: str, **kwargs: Any) -> str:
    """
    Translate a key to the current language.

    Args:
        key: Translation key (e.g., "nav.dashboard").
        **kwargs: Format arguments for the translated string.

    Returns:
        Translated string, or the key itself if not found.

    Examples:
        tr("nav.dashboard")        → "Dashboard"
        tr("batch.count", count=5) → "5 URL girildi"
    """
    if not _translations:
        set_language(_current_language)

    text = _translations.get(key, key)
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError):
            pass
    return text


# Initialize with default language
set_language("tr")
