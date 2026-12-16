"""
config.py - Central configuration for the SMSI Global Platform.

Why this file exists:
Instead of scattering settings (like secret keys, supported languages, or
database URIs) across many files, we store them in one clean configuration
class. This makes the app easy to understand, maintain, and deploy worldwide.
"""

import os
from dotenv import load_dotenv

# Load variables from a local ".env" file into Python's os.environ dictionary
# if a .env file exists in the project root.
load_dotenv()


class Config:
    """Base configuration shared across all environments."""

    # Core platform branding (used across templates and API responses)
    APP_NAME = "SMSI"
    APP_PHASE = "2.3.5"
    APP_FULL_NAME = "Global Environmental Education & Waste-Management Community"
    VISION = "Connecting People Worldwide to Share Knowledge and Build a Cleaner Planet."
    MISSION = "One Planet. Shared Responsibility. Cleaner Future."

    # HTTP caching durations (in seconds)
    # - Unversioned static files: 1 hour (avoids Flask's default 'no-cache' trips)
    # - Versioned '?v=<hash>' static assets: 1 year immutable (safe cache-busting)
    # - Static informational pages / catalog API: 5 minutes
    SEND_FILE_MAX_AGE_DEFAULT = 3600
    STATIC_IMMUTABLE_MAX_AGE = 31536000
    INFO_PAGE_CACHE_MAX_AGE = 300

    # Flask secret key for signing session data.
    # For local learning, a fallback is available; on Render (RENDER=true),
    # a strong SECRET_KEY environment variable is strictly required.
    DEV_FALLBACK_SECRET = "dev-only-smsi-change-in-production"
    SECRET_KEY = os.environ.get("SECRET_KEY", DEV_FALLBACK_SECRET)

    # Debug mode defaults to False so production servers never expose tracebacks.
    # Set FLASK_DEBUG=True inside your local .env file during development.
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() == "true"

    # Server port (Render assigns PORT dynamically; defaults to 5000 locally).
    PORT = int(os.environ.get("PORT", 5000))

    # Production cookie hardening flags.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "False").lower() == "true"

    # Standard timezone for backend data storage.
    # Rule: Store every timestamp in UTC and convert to the visitor's local time
    # in the browser so users across all continents see accurate times.
    TIMEZONE_STANDARD = "UTC"

    # Server-side Google Sheets storage configuration for anonymous survey responses.
    # Credentials stay strictly on the server (never exposed in templates or JS).
    GOOGLE_SHEETS_SPREADSHEET_ID = os.environ.get("GOOGLE_SHEETS_SPREADSHEET_ID", "").strip()
    GOOGLE_SHEETS_SHEET_NAME = os.environ.get("GOOGLE_SHEETS_SHEET_NAME", "SurveyResponses").strip() or "SurveyResponses"
    GOOGLE_SERVICE_ACCOUNT_JSON = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    GOOGLE_SERVICE_ACCOUNT_FILE = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip()
    GOOGLE_SHEETS_TIMEOUT_SECONDS = max(
        2.0,
        min(30.0, float(os.environ.get("GOOGLE_SHEETS_TIMEOUT_SECONDS", "10.0") or "10.0")),
    )
    GOOGLE_SHEETS_MAX_RETRIES = max(
        0,
        min(4, int(os.environ.get("GOOGLE_SHEETS_MAX_RETRIES", "2") or "2")),
    )

    # Default language at launch
    DEFAULT_LANGUAGE = "en"

    # Translation-ready language registry.
    # - "dir": "ltr" (left-to-right) or "rtl" (right-to-left for Arabic).
    # - "status": "live" means ready at launch; "planned" means the layout and
    #   translation architecture are prepared, awaiting human-reviewed translations.
    SUPPORTED_LANGUAGES = {
        "en": {
            "code": "en",
            "name": "English",
            "native_name": "English",
            "dir": "ltr",
            "status": "live",
            "reviewed": True,
        },
        "hi": {
            "code": "hi",
            "name": "Hindi",
            "native_name": "हिन्दी",
            "dir": "ltr",
            "status": "live",
            "reviewed": False,
        },
        "es": {
            "code": "es",
            "name": "Spanish",
            "native_name": "Español",
            "dir": "ltr",
            "status": "planned",
            "reviewed": False,
        },
        "fr": {
            "code": "fr",
            "name": "French",
            "native_name": "Français",
            "dir": "ltr",
            "status": "planned",
            "reviewed": False,
        },
        "de": {
            "code": "de",
            "name": "German",
            "native_name": "Deutsch",
            "dir": "ltr",
            "status": "planned",
            "reviewed": False,
        },
        "ja": {
            "code": "ja",
            "name": "Japanese",
            "native_name": "日本語",
            "dir": "ltr",
            "status": "planned",
            "reviewed": False,
        },
        "ar": {
            "code": "ar",
            "name": "Arabic",
            "native_name": "العربية",
            "dir": "rtl",
            "status": "planned",
            "reviewed": False,
        },
        "pt": {
            "code": "pt",
            "name": "Portuguese",
            "native_name": "Português",
            "dir": "ltr",
            "status": "planned",
            "reviewed": False,
        },
        "zh": {
            "code": "zh",
            "name": "Chinese",
            "native_name": "中文",
            "dir": "ltr",
            "status": "planned",
            "reviewed": False,
        },
    }
