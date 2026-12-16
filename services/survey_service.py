"""
services/survey_service.py - Validation & Google Sheets storage service for SMSI survey.

Why this file exists:
1. Validates the 5 anonymous multiple-choice waste awareness survey responses
   strictly on the server while rejecting unexpected or personal data fields.
2. Routes validated responses exclusively to Google Sheets via the official
   Google Sheets API v4 using server-side OAuth2 service-account credentials
   (never to MongoDB, and never exposing Google credentials in frontend code).
3. Enforces accidental duplicate prevention (client attempt ID + thread-safe
   in-flight/confirmed deduplication + remote Sheet check across workers).
4. Implements retry-friendly transient API handling and confirms success ONLY
   after Google Sheets acknowledges appending the row.
"""

from __future__ import annotations

import base64
from collections.abc import Mapping
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import re
import threading
import time
from typing import Any, Callable
from urllib.parse import quote

from google.auth import exceptions as google_auth_exceptions
from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account
import requests

from config import Config

logger = logging.getLogger(__name__)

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

# Column headers automatically created if the target Google Sheet tab is empty.
SURVEY_SHEET_HEADERS: tuple[str, ...] = (
    "submitted_at_utc",
    "survey_version",
    "language",
    "q1_awareness",
    "q2_segregation",
    "q3_disposal",
    "q4_special_waste",
    "q5_circular_habits",
    "submission_id",
)

ALLOWED_PAYLOAD_FIELDS = frozenset(
    set(SURVEY_QUESTION_CHOICES.keys()) | {"language", "submission_id"}
)

SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets"
SHEETS_API_BASE = "https://sheets.googleapis.com/v4/spreadsheets"

# Strict opaque hex/hyphen token format (never arbitrary user text or PII).
SUBMISSION_ID_RE = re.compile(r"^[a-f0-9-]{16,64}$")
SPREADSHEET_URL_RE = re.compile(r"/spreadsheets/d/([A-Za-z0-9-_]+)")
SPREADSHEET_ID_RE = re.compile(r"^[A-Za-z0-9-_]{10,128}$")

RETRYABLE_HTTP_STATUS_CODES = frozenset({429, 500, 502, 503, 504})

# In-process thread-safe deduplication & header initialization tracking.
_SUBMISSION_TTL_SECONDS = 86400.0
_MAX_CACHED_SUBMISSIONS = 5000
_SUBMISSION_LOCK = threading.Lock()
_IN_FLIGHT_SUBMISSION_IDS: set[str] = set()
_CONFIRMED_SUBMISSION_IDS: dict[str, float] = {}
_INITIALIZED_HEADERS: set[tuple[str, str]] = set()


class SurveyValidationError(ValueError):
    """Raised when incoming survey data fails strict anonymous schema validation."""


class SurveyDuplicateError(RuntimeError):
    """Raised when an anonymous attempt ID was already recorded or is currently saving."""


class GoogleSheetsUnavailableError(RuntimeError):
    """
    Raised when Google Sheets credentials or API storage cannot save the row.

    retryable=True indicates a transient timeout/5xx/network hiccup where keeping
    answers enabled for user retry is helpful; retryable=False indicates missing
    or misconfigured server credentials/permissions.
    """

    def __init__(self, message: str, retryable: bool = True) -> None:
        super().__init__(message)
        self.retryable = bool(retryable)


def clear_survey_runtime_caches() -> None:
    """Reset in-memory deduplication and header caches cleanly (mainly for tests)."""
    with _SUBMISSION_LOCK:
        _IN_FLIGHT_SUBMISSION_IDS.clear()
        _CONFIRMED_SUBMISSION_IDS.clear()
        _INITIALIZED_HEADERS.clear()


def _utc_iso_timestamp() -> str:
    """Return current UTC timestamp in ISO-8601 format ending in 'Z'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cfg_get(app_config: Any, key: str, default: Any = "") -> Any:
    """Safely read a setting from either Flask app.config or a Config class."""
    if isinstance(app_config, Mapping):
        val = app_config.get(key, default)
    else:
        val = getattr(app_config, key, default)
    return default if val is None else val


def _cfg_str(app_config: Any, key: str, default: str = "") -> str:
    """Read a trimmed string setting safely from config."""
    return str(_cfg_get(app_config, key, default)).strip()


def _is_placeholder(value: str) -> bool:
    """Detect unedited example/template placeholders so they are never treated as live keys."""
    lower = value.strip().lower()
    if not lower:
        return True
    if "<" in lower and ">" in lower:
        return True
    return lower.startswith(("replace-with-", "your-google-", "paste-"))


def _normalize_spreadsheet_id(raw_value: str) -> str:
    """Accept either a Spreadsheet ID or full Google Sheets URL and validate its format."""
    cleaned = raw_value.strip()
    if _is_placeholder(cleaned):
        return ""
    url_match = SPREADSHEET_URL_RE.search(cleaned)
    if url_match:
        cleaned = url_match.group(1)
    if not SPREADSHEET_ID_RE.fullmatch(cleaned):
        return ""
    return cleaned


def validate_survey_payload(
    payload: Any,
    supported_languages: dict[str, Any] | None = None,
) -> dict[str, str]:
    """
    Validate incoming anonymous survey answers and strip/reject any PII fields.

    Accepts ONLY the 5 predefined option codes, an optional supported UI language,
    and an optional opaque random hex/UUID `submission_id` for duplicate protection.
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

    if "submission_id" in payload and payload["submission_id"] is not None:
        raw_sub_id = payload["submission_id"]
        if not isinstance(raw_sub_id, str):
            raise SurveyValidationError("Invalid anonymous submission identifier format.")
        normalized_sub_id = raw_sub_id.strip().lower()
        if normalized_sub_id:
            if not SUBMISSION_ID_RE.fullmatch(normalized_sub_id):
                raise SurveyValidationError(
                    "Invalid anonymous submission identifier format."
                )
            cleaned["submission_id"] = normalized_sub_id

    return cleaned


def build_google_sheets_row(validated: dict[str, str], submitted_at_utc: str) -> list[str]:
    """
    Convert a validated anonymous response into a flat ordered spreadsheet row.

    Base columns (A:H):
    [submitted_at_utc, survey_version, language, q1, q2, q3, q4, q5]
    Optional column I (`submission_id`) is appended when provided by clients so
    multi-worker deployments can also detect duplicate retries on the sheet.
    """
    row = [
        submitted_at_utc,
        SURVEY_VERSION,
        validated["language"],
        validated["q1_awareness"],
        validated["q2_segregation"],
        validated["q3_disposal"],
        validated["q4_special_waste"],
        validated["q5_circular_habits"],
    ]
    submission_id = validated.get("submission_id", "").strip()
    if submission_id:
        row.append(submission_id)
    return row


def has_google_sheets_credentials(app_config: Any = Config) -> bool:
    """
    Check whether server-side Google Sheets spreadsheet ID and service-account
    settings appear configured (never reading or exposing secret contents).
    """
    spreadsheet_id = _normalize_spreadsheet_id(
        _cfg_str(app_config, "GOOGLE_SHEETS_SPREADSHEET_ID")
    )
    sa_json = _cfg_str(app_config, "GOOGLE_SERVICE_ACCOUNT_JSON")
    sa_file = _cfg_str(app_config, "GOOGLE_SERVICE_ACCOUNT_FILE")
    has_json = bool(sa_json and not _is_placeholder(sa_json))
    has_file = bool(sa_file and not _is_placeholder(sa_file))
    return bool(spreadsheet_id and (has_json or has_file))


def _parse_service_account_json_text(raw_text: str) -> dict[str, Any]:
    """
    Parse service-account JSON cleanly from raw JSON text, multiline env pastes,
    or base64-encoded JSON strings without logging secret contents on failure.
    """
    candidate = raw_text.strip()
    if (
        len(candidate) >= 2
        and candidate[0] == candidate[-1]
        and candidate[0] in ("'", '"')
        and not candidate.startswith('{"')
    ):
        candidate = candidate[1:-1].strip()

    parsed: Any = None
    if candidate.startswith("{"):
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            try:
                # Tolerates pasted env vars containing literal newlines inside private_key.
                parsed = json.loads(candidate, strict=False)
            except json.JSONDecodeError:
                parsed = None
    else:
        try:
            decoded = base64.b64decode(candidate, validate=True).decode("utf-8").strip()
            parsed = json.loads(decoded, strict=False)
        except Exception:
            parsed = None

    if not isinstance(parsed, dict):
        raise GoogleSheetsUnavailableError(
            "Google Sheets service account JSON on the server could not be parsed.",
            retryable=False,
        )
    return parsed


def _load_service_account_info(app_config: Any = Config) -> dict[str, Any]:
    """
    Load and validate service-account JSON credentials strictly on the server.
    Never puts private keys or service-account emails into exceptions or logs.
    """
    sa_json = _cfg_str(app_config, "GOOGLE_SERVICE_ACCOUNT_JSON")
    sa_file = _cfg_str(app_config, "GOOGLE_SERVICE_ACCOUNT_FILE")

    info: dict[str, Any] | None = None
    if sa_json and not _is_placeholder(sa_json):
        info = _parse_service_account_json_text(sa_json)
    elif sa_file and not _is_placeholder(sa_file):
        file_path = Path(sa_file)
        if not file_path.is_file():
            raise GoogleSheetsUnavailableError(
                "Configured Google Sheets service account file was not found on the server.",
                retryable=False,
            )
        try:
            raw_file_text = file_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise GoogleSheetsUnavailableError(
                "Unable to read configured Google Sheets service account file.",
                retryable=False,
            ) from exc
        info = _parse_service_account_json_text(raw_file_text)
    else:
        raise GoogleSheetsUnavailableError(
            "Google Sheets storage is not configured on the server yet.",
            retryable=False,
        )

    sa_type = str(info.get("type", "")).strip()
    client_email = str(info.get("client_email", "")).strip()
    private_key = str(info.get("private_key", "")).replace("\\n", "\n").strip()

    if (
        sa_type != "service_account"
        or not client_email
        or "BEGIN" not in private_key
        or "PRIVATE KEY" not in private_key
    ):
        raise GoogleSheetsUnavailableError(
            "Google Sheets service account credentials on the server are incomplete or invalid.",
            retryable=False,
        )

    normalized = dict(info)
    normalized["private_key"] = private_key
    return normalized


def _build_authorized_session(service_account_info: dict[str, Any]) -> AuthorizedSession:
    """Create a scoped Google OAuth2 AuthorizedSession for server-side Sheets writes."""
    try:
        creds = service_account.Credentials.from_service_account_info(
            service_account_info,
            scopes=[SHEETS_SCOPE],
        )
    except Exception as exc:
        raise GoogleSheetsUnavailableError(
            "Failed to initialize Google Sheets service-account credentials on the server.",
            retryable=False,
        ) from exc
    return AuthorizedSession(creds)


def _quote_sheet_title(sheet_name: str) -> str:
    """Safely format a Google Sheet tab title for A1 range notation."""
    cleaned = sheet_name.strip() or "SurveyResponses"
    escaped = cleaned.replace("'", "''")
    return f"'{escaped}'"


def _request_with_retry(
    session: AuthorizedSession,
    method: str,
    url: str,
    *,
    params: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout: float = 10.0,
    max_retries: int = 2,
) -> requests.Response:
    """
    Execute a bounded Google Sheets HTTP request with exponential backoff on
    transient network, rate-limit (429), and 5xx errors.
    """
    attempts = max(1, max_retries + 1)
    for attempt in range(attempts):
        try:
            response = session.request(
                method=method,
                url=url,
                params=params,
                json=json_body,
                timeout=timeout,
            )
        except (
            requests.Timeout,
            requests.ConnectionError,
            google_auth_exceptions.TransportError,
        ) as exc:
            if attempt + 1 < attempts:
                time.sleep(0.35 * (2**attempt))
                continue
            logger.warning("Google Sheets transient network error (%s).", type(exc).__name__)
            raise GoogleSheetsUnavailableError(
                "Could not reach Google Sheets right now. Please try submitting again.",
                retryable=True,
            ) from exc
        except google_auth_exceptions.GoogleAuthError as exc:
            logger.warning("Google Sheets authentication error (%s).", type(exc).__name__)
            raise GoogleSheetsUnavailableError(
                "Google Sheets server authentication failed; please check service account setup.",
                retryable=False,
            ) from exc

        if 200 <= response.status_code < 300:
            return response

        if response.status_code in RETRYABLE_HTTP_STATUS_CODES:
            if attempt + 1 < attempts:
                time.sleep(0.35 * (2**attempt))
                continue
            logger.warning("Google Sheets returned transient HTTP %s.", response.status_code)
            raise GoogleSheetsUnavailableError(
                "Google Sheets is temporarily busy. Please try submitting again shortly.",
                retryable=True,
            )

        # Permanent client/config errors (400 bad tab/range, 401/403 permissions, 404 missing sheet).
        logger.warning("Google Sheets rejected request with HTTP %s.", response.status_code)
        raise GoogleSheetsUnavailableError(
            "Google Sheets rejected the write request. Check Spreadsheet ID, tab name, and service-account sharing permissions.",
            retryable=False,
        )

    raise GoogleSheetsUnavailableError(
        "Google Sheets could not complete the request.",
        retryable=True,
    )


def _ensure_sheet_headers(
    session: AuthorizedSession,
    spreadsheet_id: str,
    sheet_name: str,
    timeout: float,
    max_retries: int,
) -> None:
    """Ensure Row 1 in the target tab has clean column headers if the sheet is blank."""
    cache_key = (spreadsheet_id, sheet_name)
    with _SUBMISSION_LOCK:
        if cache_key in _INITIALIZED_HEADERS:
            return

    quoted = _quote_sheet_title(sheet_name)
    header_range = quote(f"{quoted}!A1:I1", safe="")
    get_url = f"{SHEETS_API_BASE}/{spreadsheet_id}/values/{header_range}"
    get_resp = _request_with_retry(
        session,
        "GET",
        get_url,
        timeout=timeout,
        max_retries=max_retries,
    )
    payload = get_resp.json()
    existing_values = payload.get("values") if isinstance(payload, Mapping) else None
    if not existing_values:
        append_url = f"{SHEETS_API_BASE}/{spreadsheet_id}/values/{header_range}:append"
        _request_with_retry(
            session,
            "POST",
            append_url,
            params={
                "valueInputOption": "RAW",
                "insertDataOption": "INSERT_ROWS",
            },
            json_body={"values": [list(SURVEY_SHEET_HEADERS)]},
            timeout=timeout,
            max_retries=max_retries,
        )

    with _SUBMISSION_LOCK:
        _INITIALIZED_HEADERS.add(cache_key)


def _check_remote_duplicate_submission_id(
    session: AuthorizedSession,
    spreadsheet_id: str,
    sheet_name: str,
    submission_id: str,
    timeout: float,
    max_retries: int,
) -> None:
    """
    Inspect Column I (`submission_id`) remotely so duplicate retries across
    multiple Gunicorn workers or after server restarts never create a second row.
    """
    if not submission_id:
        return

    quoted = _quote_sheet_title(sheet_name)
    id_col_range = quote(f"{quoted}!I2:I", safe="")
    get_url = f"{SHEETS_API_BASE}/{spreadsheet_id}/values/{id_col_range}"
    resp = _request_with_retry(
        session,
        "GET",
        get_url,
        params={"majorDimension": "COLUMNS"},
        timeout=timeout,
        max_retries=max_retries,
    )
    payload = resp.json()
    columns = payload.get("values") if isinstance(payload, Mapping) else None
    recorded_ids = columns[0] if isinstance(columns, list) and columns else []
    if submission_id in recorded_ids:
        with _SUBMISSION_LOCK:
            _record_confirmed_submission_locked(submission_id)
        raise SurveyDuplicateError(
            "This anonymous survey response has already been recorded. Thank you!"
        )


def _default_sheets_append_writer(
    row: list[str],
    app_config: Any = Config,
) -> dict[str, Any]:
    """
    Server-side Google Sheets API v4 append implementation.

    Validates server credentials, ensures sheet headers exist if blank,
    prevents multi-worker duplicate writes for the same `submission_id`,
    appends the row with explicit retries on transient errors, and confirms
    `updates.updatedRows >= 1` before returning.
    """
    spreadsheet_id = _normalize_spreadsheet_id(
        _cfg_str(app_config, "GOOGLE_SHEETS_SPREADSHEET_ID")
    )
    if not spreadsheet_id:
        raise GoogleSheetsUnavailableError(
            "Google Sheets storage is not configured on the server yet.",
            retryable=False,
        )

    service_account_info = _load_service_account_info(app_config)
    sheet_name = _cfg_str(app_config, "GOOGLE_SHEETS_SHEET_NAME", "SurveyResponses") or "SurveyResponses"
    timeout = float(_cfg_get(app_config, "GOOGLE_SHEETS_TIMEOUT_SECONDS", 10.0) or 10.0)
    max_retries = int(_cfg_get(app_config, "GOOGLE_SHEETS_MAX_RETRIES", 2) or 2)
    submission_id = row[8].strip().lower() if len(row) >= 9 else ""

    session = _build_authorized_session(service_account_info)
    try:
        _ensure_sheet_headers(session, spreadsheet_id, sheet_name, timeout, max_retries)
        if submission_id:
            _check_remote_duplicate_submission_id(
                session,
                spreadsheet_id,
                sheet_name,
                submission_id,
                timeout,
                max_retries,
            )

        quoted = _quote_sheet_title(sheet_name)
        append_range = quote(f"{quoted}!A:I", safe="")
        append_url = f"{SHEETS_API_BASE}/{spreadsheet_id}/values/{append_range}:append"
        resp = _request_with_retry(
            session,
            "POST",
            append_url,
            params={
                "valueInputOption": "RAW",
                "insertDataOption": "INSERT_ROWS",
            },
            json_body={"values": [row]},
            timeout=timeout,
            max_retries=max_retries,
        )
        try:
            body = resp.json()
        except ValueError as exc:
            raise GoogleSheetsUnavailableError(
                "Google Sheets returned an unreadable confirmation response.",
                retryable=True,
            ) from exc

        updates = body.get("updates") if isinstance(body, Mapping) else None
        if not isinstance(updates, Mapping) or int(updates.get("updatedRows", 0) or 0) < 1:
            raise GoogleSheetsUnavailableError(
                "Google Sheets did not confirm appending the survey response.",
                retryable=True,
            )
        return dict(updates)
    finally:
        close_fn = getattr(session, "close", None)
        if callable(close_fn):
            close_fn()


def _prune_confirmed_submissions_locked(now_monotonic: float) -> None:
    """Keep the in-memory deduplication map bounded in size and age."""
    expired = [
        key
        for key, expires_at in _CONFIRMED_SUBMISSION_IDS.items()
        if expires_at <= now_monotonic
    ]
    for key in expired:
        _CONFIRMED_SUBMISSION_IDS.pop(key, None)

    while len(_CONFIRMED_SUBMISSION_IDS) >= _MAX_CACHED_SUBMISSIONS:
        oldest_key = next(iter(_CONFIRMED_SUBMISSION_IDS))
        _CONFIRMED_SUBMISSION_IDS.pop(oldest_key, None)


def _record_confirmed_submission_locked(submission_id: str) -> None:
    """Store one confirmed anonymous submission_id under _SUBMISSION_LOCK."""
    if not submission_id:
        return
    now_monotonic = time.monotonic()
    _prune_confirmed_submissions_locked(now_monotonic)
    _CONFIRMED_SUBMISSION_IDS[submission_id] = now_monotonic + _SUBMISSION_TTL_SECONDS


def _verify_append_confirmation(writer_result: Any) -> None:
    """Confirm success ONLY after Google Sheets writer confirms writing at least 1 row."""
    if writer_result is False:
        raise GoogleSheetsUnavailableError(
            "Google Sheets did not confirm saving the survey row.",
            retryable=True,
        )

    if isinstance(writer_result, Mapping):
        updates = writer_result.get("updates")
        if isinstance(updates, Mapping):
            rows_written = int(updates.get("updatedRows", 0) or 0)
            if rows_written < 1:
                raise GoogleSheetsUnavailableError(
                    "Google Sheets did not confirm saving the survey row.",
                    retryable=True,
                )
        elif "updatedRows" in writer_result:
            rows_written = int(writer_result.get("updatedRows", 0) or 0)
            if rows_written < 1:
                raise GoogleSheetsUnavailableError(
                    "Google Sheets did not confirm saving the survey row.",
                    retryable=True,
                )


def submit_anonymous_survey(
    payload: Any,
    supported_languages: dict[str, Any] | None = None,
    sheets_writer: Callable[[list[str]], Any] | None = None,
    app_config: Any = Config,
) -> dict[str, Any]:
    """
    Validate an anonymous 5-step survey response and save it to Google Sheets.

    Never writes to MongoDB, prevents accidental duplicate writes for the same
    anonymous `submission_id`, and never returns success unless Google Sheets
    storage acknowledges appending the row.
    """
    validated = validate_survey_payload(payload, supported_languages=supported_languages)
    submission_id = validated.get("submission_id", "")

    if submission_id:
        with _SUBMISSION_LOCK:
            now_monotonic = time.monotonic()
            _prune_confirmed_submissions_locked(now_monotonic)
            if (
                submission_id in _CONFIRMED_SUBMISSION_IDS
                or submission_id in _IN_FLIGHT_SUBMISSION_IDS
            ):
                raise SurveyDuplicateError(
                    "This anonymous survey response has already been recorded. Thank you!"
                )
            _IN_FLIGHT_SUBMISSION_IDS.add(submission_id)

    try:
        submitted_at_utc = _utc_iso_timestamp()
        row = build_google_sheets_row(validated, submitted_at_utc)

        if sheets_writer is not None:
            writer_result = sheets_writer(row)
        else:
            writer_result = _default_sheets_append_writer(row, app_config=app_config)

        _verify_append_confirmation(writer_result)

        if submission_id:
            with _SUBMISSION_LOCK:
                _record_confirmed_submission_locked(submission_id)

        return {
            "status": "submitted",
            "storage": "google_sheets",
            "anonymous": True,
            "survey_version": SURVEY_VERSION,
            "submitted_at_utc": submitted_at_utc,
        }
    finally:
        if submission_id:
            with _SUBMISSION_LOCK:
                _IN_FLIGHT_SUBMISSION_IDS.discard(submission_id)
