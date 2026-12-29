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

    # SMSI Community upload limits, privacy-safe rate limits, and env-only admin bootstrap
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    COMMUNITY_MAX_RAW_IMAGE_BYTES = 8 * 1024 * 1024
    COMMUNITY_MAX_IMAGE_BYTES = 2 * 1024 * 1024
    COMMUNITY_MAX_IMAGES_PER_POST = 4
    COMMUNITY_ALLOWED_IMAGE_FORMATS = ("JPEG", "PNG", "WEBP")
    COMMUNITY_LOGIN_MAX_ATTEMPTS = max(
        1, int(os.environ.get("COMMUNITY_LOGIN_MAX_ATTEMPTS", "5") or "5")
    )
    COMMUNITY_LOGIN_WINDOW_SECONDS = max(
        60, int(os.environ.get("COMMUNITY_LOGIN_WINDOW_SECONDS", "900") or "900")
    )
    COMMUNITY_GUEST_REPORT_MAX_ATTEMPTS = max(
        1, int(os.environ.get("COMMUNITY_GUEST_REPORT_MAX_ATTEMPTS", "10") or "10")
    )
    COMMUNITY_GUEST_REPORT_WINDOW_SECONDS = max(
        60, int(os.environ.get("COMMUNITY_GUEST_REPORT_WINDOW_SECONDS", "3600") or "3600")
    )
    COMMUNITY_ADMIN_EMAIL = os.environ.get("COMMUNITY_ADMIN_EMAIL", "").strip()
    COMMUNITY_ADMIN_USERNAME = os.environ.get("COMMUNITY_ADMIN_USERNAME", "").strip()
    COMMUNITY_ADMIN_PASSWORD_HASH = os.environ.get("COMMUNITY_ADMIN_PASSWORD_HASH", "").strip()
    COMMUNITY_ADMIN_PASSWORD = os.environ.get("COMMUNITY_ADMIN_PASSWORD", "").strip()

    # SMSI Community OAuth providers (server-side configuration; never commit secrets)
    GOOGLE_OAUTH_CLIENT_ID = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    # Optional future Instagram Professional Account linking (never consumer login)
    META_APP_ID = os.environ.get("META_APP_ID", "").strip()
    META_APP_SECRET = os.environ.get("META_APP_SECRET", "").strip()

    # Password reset token & email delivery configuration (server-side only)
    PASSWORD_RESET_TOKEN_TTL_SECONDS = max(
        60, min(3600, int(os.environ.get("PASSWORD_RESET_TOKEN_TTL_SECONDS", "900") or "900"))
    )
    PASSWORD_RESET_REQUEST_MAX_ATTEMPTS = max(
        1, int(os.environ.get("PASSWORD_RESET_REQUEST_MAX_ATTEMPTS", "5") or "5")
    )
    PASSWORD_RESET_VERIFY_MAX_ATTEMPTS = max(
        1, int(os.environ.get("PASSWORD_RESET_VERIFY_MAX_ATTEMPTS", "10") or "10")
    )
    PASSWORD_RESET_WINDOW_SECONDS = max(
        60, int(os.environ.get("PASSWORD_RESET_WINDOW_SECONDS", "900") or "900")
    )
    EMAIL_PROVIDER = os.environ.get("EMAIL_PROVIDER", "smtp").strip().lower() or "smtp"
    BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "").strip()
    EMAIL_HTTP_TIMEOUT_SECONDS = max(
        2.0,
        min(
            20.0,
            float(
                os.environ.get("EMAIL_HTTP_TIMEOUT_SECONDS", "").strip()
                or os.environ.get("SMTP_TIMEOUT_SECONDS", "10.0").strip()
                or "10.0"
            ),
        ),
    )
    SMTP_HOST = os.environ.get("SMTP_HOST", "").strip()
    SMTP_PORT = max(1, min(65535, int(os.environ.get("SMTP_PORT", "587") or "587")))
    SMTP_USERNAME = os.environ.get("SMTP_USERNAME", "").strip()
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL = os.environ.get("SMTP_FROM_EMAIL", "").strip()
    SMTP_FROM_NAME = os.environ.get("SMTP_FROM_NAME", "SMSI Community").strip() or "SMSI Community"
    SMTP_USE_TLS = os.environ.get("SMTP_USE_TLS", "true").strip().lower() == "true"
    SMTP_USE_SSL = os.environ.get("SMTP_USE_SSL", "false").strip().lower() == "true"
    SMTP_TIMEOUT_SECONDS = max(
        2.0, min(20.0, float(os.environ.get("SMTP_TIMEOUT_SECONDS", "10.0") or "10.0"))
    )
    PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "").strip().rstrip("/")

    # Free local Smart Assistant settings (the public chat path does not call Gemini).
    AI_CHAT_MAX_MESSAGE_LENGTH = max(
        100,
        min(4000, int(os.environ.get("AI_CHAT_MAX_MESSAGE_LENGTH", "1000") or "1000")),
    )
    AI_CHAT_MAX_OUTPUT_TOKENS = max(
        64,
        min(2048, int(os.environ.get("AI_CHAT_MAX_OUTPUT_TOKENS", "500") or "500")),
    )
    AI_CHAT_MAX_HISTORY_TURNS = 8
    AI_CHAT_GUEST_DAILY_LIMIT = max(
        0,
        min(1000, int(os.environ.get("AI_CHAT_GUEST_DAILY_LIMIT", "5") or "5")),
    )
    AI_CHAT_MEMBER_DAILY_LIMIT = max(
        0,
        min(5000, int(os.environ.get("AI_CHAT_MEMBER_DAILY_LIMIT", "20") or "20")),
    )
    AI_CHAT_ADMIN_DAILY_LIMIT = max(
        0,
        min(10000, int(os.environ.get("AI_CHAT_ADMIN_DAILY_LIMIT", "100") or "100")),
    )
    AI_CHAT_PER_MINUTE_LIMIT = max(
        1,
        min(120, int(os.environ.get("AI_CHAT_PER_MINUTE_LIMIT", "5") or "5")),
    )
    AI_CHAT_RATE_WINDOW_SECONDS = 60
    AI_LOG_RETENTION_DAYS = max(
        30,
        min(3650, int(os.environ.get("AI_LOG_RETENTION_DAYS", "365") or "365")),
    )
    # The public assistant is local; it has no selectable paid model.
    AI_ALLOWED_MODELS = ("smsi-smart-assistant-v1",)
    AI_MODEL_PRICING = {}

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
