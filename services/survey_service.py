"""
services/survey_service.py - Validation & Google Sheets storage service for SMSI survey.

Why this file exists:
1. Validates the 5 anonymous multiple-choice waste awareness survey responses
   strictly on the server while rejecting unexpected or personal data fields.
2. Routes validated responses exclusively to Google Sheets on the server side
   (never to MongoDB, and never exposing Google credentials in frontend code).
3. Fails cleanly and honestly when Google Sheets credentials are not yet
   configured, so the UI never displays a false submission confirmation.
"""

from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any, Callable

from config import Config

# Allowed fields and fixed schema version (enforces anonymous-only collection).
SURVEY_VERSION = "1.0"

SURVEY_QUESTION_CHOICES: dict[str, tuple[str, ...]] = {
    "q1_awareness": (
        "very_good",
        "good",
        "moderate",
        "limited",
        "very_little",
    ),
    "q2_segregation": (
        "always",
        "often",
        "sometimes",
        "rarely_never",
        "service_unavailable",
    ),
    "q3_disposal": (
        "segregated_collection",
        "mixed_collection",
        "dropoff_or_recycling",
        "composting_plus_dropoff",
        "unsure_or_varies",
    ),
    "q4_special_waste": (
        "very_confident",
        "somewhat_confident",
        "unsure_local_options",
        "usually_mixed_or_stored",
    ),
    "q5_circular_habits": (
        "reuse_and_repair",
        "clean_recycling",
        "composting_organics",
        "donate_or_return",
        "none_yet_learning",
    ),
}

ALLOWED_PAYLOAD_FIELDS = frozenset(set(SURVEY_QUESTION_CHOICES.keys()) | {"language"})


class SurveyValidationError(ValueError):
    """Raised when incoming survey data fails strict anonymous schema validation."""


class GoogleSheetsUnavailableError(RuntimeError):
    """Raised when Google Sheets server credentials or client adapter are unavailable."""


def _utc_iso_timestamp() -> str:
    """Return current UTC timestamp in ISO-8601 format ending in 'Z'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def validate_survey_payload(
    payload: Any,
    supported_languages: dict[str, Any] | None = None,
) -> dict[str, str]:
    """
    Validate incoming anonymous survey answers and strip/reject any PII fields.

    Accepts ONLY the 5 predefined option codes plus an optional supported UI language.
    Raises SurveyValidationError if personal data keys or invalid choices appear.
    """
    if not isinstance(payload, dict):
        raise SurveyValidationError("Survey submission must be a JSON object.")

    extra_fields = sorted(set(payload.keys()) - ALLOWED_PAYLOAD_FIELDS)
    if extra_fields:
        raise SurveyValidationError(
            "Unexpected fields are not accepted; responses must remain strictly anonymous."
        )

    cleaned: dict[str, str] = {}
    for question_key, allowed_options in SURVEY_QUESTION_CHOICES.items():
        raw_val = payload.get(question_key)
        if not isinstance(raw_val, str) or raw_val.strip() not in allowed_options:
            raise SurveyValidationError(
                f"Invalid or missing response option for '{question_key}'."
            )
        cleaned[question_key] = raw_val.strip()

    lang_registry = supported_languages or Config.SUPPORTED_LANGUAGES
    raw_lang = str(payload.get("language", Config.DEFAULT_LANGUAGE)).strip().lower()
    cleaned["language"] = raw_lang if raw_lang in lang_registry else Config.DEFAULT_LANGUAGE
    return cleaned


def build_google_sheets_row(validated: dict[str, str], submitted_at_utc: str) -> list[str]:
    """
    Convert a validated anonymous response into a flat ordered spreadsheet row.

    Column order:
    [submitted_at_utc, survey_version, language, q1, q2, q3, q4, q5]
    """
    return [
        submitted_at_utc,
        SURVEY_VERSION,
        validated["language"],
        validated["q1_awareness"],
        validated["q2_segregation"],
        validated["q3_disposal"],
        validated["q4_special_waste"],
        validated["q5_circular_habits"],
    ]


def _cfg_get(app_config: Any, key: str) -> str:
    """Safely read a string setting from either Flask app.config or a Config class."""
    if isinstance(app_config, Mapping):
        return str(app_config.get(key, "")).strip()
    return str(getattr(app_config, key, "")).strip()


def has_google_sheets_credentials(app_config: Any = Config) -> bool:
    """
    Check whether server-side Google Sheets spreadsheet ID and service-account
    settings are configured (never exposing secret contents).
    """
    spreadsheet_id = _cfg_get(app_config, "GOOGLE_SHEETS_SPREADSHEET_ID")
    sa_json = _cfg_get(app_config, "GOOGLE_SERVICE_ACCOUNT_JSON")
    sa_file = _cfg_get(app_config, "GOOGLE_SERVICE_ACCOUNT_FILE")
    return bool(spreadsheet_id and (sa_json or sa_file))


def _default_sheets_append_writer(
    row: list[str],
    app_config: Any = Config,
) -> dict[str, Any]:
    """
    Server-side Google Sheets writer seam.

    Currently enforces strict credential gating: if Google Sheets credentials are
    not configured on the server, raises GoogleSheetsUnavailableError cleanly.
    When credentials and an official Google Sheets API client are enabled later,
    append execution plugs in right here without modifying frontend code.
    """
    if not has_google_sheets_credentials(app_config):
        raise GoogleSheetsUnavailableError(
            "Google Sheets storage is not configured on the server yet."
        )

    raise GoogleSheetsUnavailableError(
        "Google Sheets API client adapter is not yet activated on this server."
    )


def submit_anonymous_survey(
    payload: Any,
    supported_languages: dict[str, Any] | None = None,
    sheets_writer: Callable[[list[str]], dict[str, Any]] | None = None,
    app_config: Any = Config,
) -> dict[str, Any]:
    """
    Validate an anonymous 5-step survey response and send it to Google Sheets.

    Never writes to MongoDB and never returns success unless Google Sheets
    storage acknowledges the append operation.
    """
    validated = validate_survey_payload(payload, supported_languages=supported_languages)
    submitted_at_utc = _utc_iso_timestamp()
    row = build_google_sheets_row(validated, submitted_at_utc)

    if sheets_writer is not None:
        sheets_writer(row)
    else:
        _default_sheets_append_writer(row, app_config=app_config)

    return {
        "status": "submitted",
        "storage": "google_sheets",
        "anonymous": True,
        "survey_version": SURVEY_VERSION,
        "submitted_at_utc": submitted_at_utc,
    }
