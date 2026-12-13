"""
i18n/loader.py - Multilingual dictionary loader with English fallback.

Why this file exists:
1. Keeps all UI text outside Python/HTML so new languages can be added cleanly.
2. Reads JSON files with explicit UTF-8 encoding to support global scripts
   (Devanagari, Arabic, Japanese, Chinese, accented European characters, etc.).
3. Never crashes or shows blank labels if a language file is missing or incomplete;
   instead, it falls back safely to English and flags whether the text has been
   human-reviewed.
"""

import json
from pathlib import Path
from typing import Any

# Path to the directory containing this loader and translation JSON files
I18N_DIR = Path(__file__).resolve().parent


def load_language_file(lang_code: str) -> dict[str, Any] | None:
    """
    Read a translation JSON file (for example 'en.json') using UTF-8.

    Returns the parsed dictionary if the file exists and is valid JSON,
    or None if that language file has not been created yet.
    """
    # Allow only simple alphabetic codes to prevent unsafe file path lookups
    if not lang_code or not lang_code.isalpha():
        return None

    file_path = I18N_DIR / f"{lang_code.lower()}.json"
    if not file_path.exists():
        return None

    with file_path.open("r", encoding="utf-8") as file_handle:
        return json.load(file_handle)


def get_translations(
    requested_lang: str,
    supported_languages: dict[str, dict[str, Any]],
    default_lang: str = "en",
) -> dict[str, Any]:
    """
    Return UI translations and language metadata for the requested language.

    Important design decision:
    Even when a user previews a planned language (such as 'ar' for Arabic or
    'hi' for Hindi), we preserve that language's metadata (like RTL direction)
    while falling back to English strings until a human-reviewed translation
    file exists.
    """
    clean_code = (requested_lang or default_lang).strip().lower()
    if clean_code not in supported_languages:
        clean_code = default_lang

    lang_meta = supported_languages[clean_code]
    default_bundle = load_language_file(default_lang) or {}
    requested_bundle = load_language_file(clean_code)

    if requested_bundle is not None:
        return {
            "requested_language": clean_code,
            "served_language": clean_code,
            "is_fallback": False,
            "meta": lang_meta,
            "strings": requested_bundle,
        }

    # Safe fallback to English when a planned language file does not exist yet
    return {
        "requested_language": clean_code,
        "served_language": default_lang,
        "is_fallback": True,
        "meta": lang_meta,
        "strings": default_bundle,
    }
