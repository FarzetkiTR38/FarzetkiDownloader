"""
Path Validator
==============
Validates and sanitizes file paths and filenames for Windows.
"""

import os
import re
from pathlib import Path

# Windows reserved characters
_INVALID_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

# Windows reserved filenames
_RESERVED_NAMES = frozenset({
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
})

# Maximum path length on Windows
_MAX_PATH = 255


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename for safe use on Windows.

    Args:
        filename: The filename to sanitize.

    Returns:
        A safe filename string.
    """
    if not filename:
        return "unnamed"

    # Remove/replace invalid characters
    sanitized = _INVALID_CHARS.sub("_", filename)

    # Remove leading/trailing dots and spaces
    sanitized = sanitized.strip(". ")

    # Handle reserved names
    name_part = sanitized.split(".")[0].upper()
    if name_part in _RESERVED_NAMES:
        sanitized = f"_{sanitized}"

    # Truncate if too long
    if len(sanitized) > _MAX_PATH:
        name, ext = os.path.splitext(sanitized)
        sanitized = name[:_MAX_PATH - len(ext)] + ext

    return sanitized or "unnamed"


def is_valid_directory(path: str) -> bool:
    """
    Check if a path is a valid, writable directory.

    Args:
        path: The directory path to check.

    Returns:
        True if the directory exists and is writable.
    """
    if not path:
        return False
    try:
        p = Path(path)
        return p.is_dir() and os.access(p, os.W_OK)
    except (OSError, ValueError):
        return False


def ensure_directory(path: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: The directory path.

    Returns:
        Path object for the directory.

    Raises:
        OSError: If the directory cannot be created.
    """
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_unique_filepath(directory: str, filename: str) -> str:
    """
    Get a unique file path, appending a counter if the file exists.

    Args:
        directory: Target directory.
        filename: Desired filename.

    Returns:
        Unique file path string.
    """
    sanitized = sanitize_filename(filename)
    filepath = Path(directory) / sanitized

    if not filepath.exists():
        return str(filepath)

    name, ext = os.path.splitext(sanitized)
    counter = 1
    while True:
        new_name = f"{name} ({counter}){ext}"
        filepath = Path(directory) / new_name
        if not filepath.exists():
            return str(filepath)
        counter += 1
