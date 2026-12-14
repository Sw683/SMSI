"""
i18n/loader.py - Multilingual dictionary loader with deep key fallback.

Why this file exists:
1. Keeps all UI text outside Python/HTML so new languages can be added cleanly.
2. Reads JSON files with explicit UTF-8 encoding and in-memory mtime caching
   to support global scripts (Devanagari, Arabic, Japanese, Chinese, etc.)
   without repeated disk I/O per request.
3. Deep-merges requested translations over English defaults so a missing key in a
   partial translation never crashes templates, while still flagging fallback state.
"""

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

# Path to the directory containing this loader and translation JSON files
I18N_DIR = Path(__file__).resolve().parent

# In-memory cache: lang_code -> (st_mtime_ns, st_size, parsed_dict)
_LANGUAGE_CACHE: dict[str, tuple[int, int, dict[str, Any]]] = {}


def load_language_file(lang_code: str) -> dict[str, Any] | None:
    """
    Read and cache a translation JSON file (for example 'en.json' or 'hi.json').

    Returns a copy of the parsed dictionary if the file exists and is valid JSON,
    or None if that language file has not been created yet.
    """
    # Allow only simple alphabetic codes to prevent unsafe file path lookups
    if not lang_code or not lang_code.isalpha():
        return None

    clean_code = lang_code.lower()
    file_path = I18N_DIR / f"{clean_code}.json"
    if not file_path.exists():
        return None

    stat_info = file_path.stat()
    cached = _LANGUAGE_CACHE.get(clean_code)
    if (
        cached is not None
        and cached[0] == stat_info.st_mtime_ns
        and cached[1] == stat_info.st_size
    ):
        return deepcopy(cached[2])

    with file_path.open("r", encoding="utf-8") as file_handle:
        parsed = json.load(file_handle)

    _LANGUAGE_CACHE[clean_code] = (stat_info.st_mtime_ns, stat_info.st_size, parsed)
    return deepcopy(parsed)


def _deep_merge_translations(
    base_bundle: dict[str, Any],
    override_bundle: dict[str, Any],
) -> dict[str, Any]:
    """
    Recursively merge translation dictionaries so missing keys in a language file
    safely inherit the base (English) text without duplicating lookups in templates.
    """
    merged = deepcopy(base_bundle)
    for key, value in override_bundle.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge_translations(merged[key], value)
        elif value is not None:
            merged[key] = deepcopy(value)
    return merged


def find_missing_translation_keys(
    reference_bundle: dict[str, Any],
    target_bundle: dict[str, Any],
    prefix: str = "",
) -> list[str]:
    """
    Compare a target translation dictionary against a reference dictionary (e.g., en.json)
    and return dotted paths of any missing, empty, or mismatched-type keys.
    """
    missing: list[str] = []
    for key, ref_val in reference_bundle.items():
        if key == "_meta":
            continue
        full_key = f"{prefix}.{key}" if prefix else key
        if key not in target_bundle:
            missing.append(full_key)
            continue

        target_val = target_bundle[key]
        if isinstance(ref_val, dict):
            if not isinstance(target_val, dict):
                missing.append(full_key)
            else:
                missing.extend(
                    find_missing_translation_keys(ref_val, target_val, full_key)
                )
        elif isinstance(ref_val, list):
            if not isinstance(target_val, list) or len(target_val) != len(ref_val):
                missing.append(full_key)
        elif isinstance(ref_val, str) and not str(target_val).strip():
            missing.append(full_key)

    return missing


def get_translations(
    requested_lang: str,
    supported_languages: dict[str, dict[str, Any]],
    default_lang: str = "en",
) -> dict[str, Any]:
    """
    Return UI translations and language metadata for the requested language.

    If a translation file exists, deep-merges it over English defaults so templates
    never fail on missing nested keys. If no file exists yet (planned languages),
    preserves language metadata (such as RTL direction) with verified English strings.
    """
    clean_code = (requested_lang or default_lang).strip().lower()
    if clean_code not in supported_languages:
        clean_code = default_lang

    lang_meta = supported_languages[clean_code]
    default_bundle = load_language_file(default_lang) or {}

    if clean_code == default_lang:
        return {
            "requested_language": clean_code,
            "served_language": default_lang,
            "is_fallback": False,
            "meta": lang_meta,
            "strings": default_bundle,
        }

    requested_bundle = load_language_file(clean_code)
    if requested_bundle is not None:
        merged_strings = _deep_merge_translations(default_bundle, requested_bundle)
        return {
            "requested_language": clean_code,
            "served_language": clean_code,
            "is_fallback": False,
            "meta": lang_meta,
            "strings": merged_strings,
        }

    # Safe fallback to English when a planned language file does not exist yet
    return {
        "requested_language": clean_code,
        "served_language": default_lang,
        "is_fallback": True,
        "meta": lang_meta,
        "strings": default_bundle,
    }
