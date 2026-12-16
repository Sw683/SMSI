"""
services/survey_service.py - Validation & Google Sheets storage service for SMSI survey.

Supports both:
- Survey V2 (Multilingual Language-First Public Opinion Survey: en, hi, hinglish,
  5 neutral waste-awareness questions, plus 3 optional anonymous opinion fields)
- Legacy Survey V1 payloads (backward compatibility during browser cache rollouts)

Storage & privacy design:
1. Validates all choices, language codes, and opinion lengths strictly on the
   server while rejecting unexpected fields, personal identifiers, or raw IPs.
2. Appends new V2 columns cleanly in Columns J:Q after preserved V1 Columns A:I,
   never modifying or overwriting historical V1 rows.
3. Confirms success ONLY after Google Sheets acknowledges appending the row
   (`updates.updatedRows >= 1`), with bounded retries and duplicate protection.
4. Never saves survey responses to MongoDB or exposes credentials to clients.
"""

from __future__ import annotations

import base64
from collections.abc import Mapping
from copy import deepcopy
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

# Allowed fields and fixed schema versions (enforces anonymous-only collection).
SURVEY_VERSION = "1.0"
SURVEY_V2_VERSION = "2.0"
SURVEY_V2_SUPPORTED_LANGUAGES: tuple[str, ...] = ("en", "hi", "hinglish")
OPINION_MAX_LENGTH = 500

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

SURVEY_V2_QUESTION_CHOICES: dict[str, tuple[str, ...]] = {
    "v2_q1_household_segregation": (
        "always",
        "most_times",
        "sometimes",
        "rarely_no",
        "no_separate_collection",
    ),
    "v2_q2_collection_effectiveness": (
        "very_effective",
        "moderately_effective",
        "inconsistent",
        "ineffective",
        "no_organized_service",
    ),
    "v2_q3_plastic_reduction": (
        "carry_reusables",
        "refuse_single_use",
        "clean_segregation_recycling",
        "producer_policy_refills",
        "community_awareness",
    ),
    "v2_q4_ewaste_awareness": (
        "yes_clear",
        "somewhat_unsure_location",
        "no_unclear",
        "stored_no_options",
    ),
    "v2_q5_reuse_recycle_frequency": (
        "daily_always",
        "weekly_often",
        "occasionally",
        "rarely",
        "not_yet",
    ),
}

SURVEY_V2_OPINION_FIELDS: tuple[str, ...] = (
    "opinion_biggest_problem",
    "opinion_recommended_improvements",
    "opinion_smsi_suggestions",
)

# Legacy V1 Columns A:I (preserved identically for historical data compatibility).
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

# Additive V2 Columns J:Q (appended cleanly after existing V1 Columns A:I).
SURVEY_SHEET_V2_EXTRA_HEADERS: tuple[str, ...] = (
    "v2_q1_household_segregation",
    "v2_q2_collection_effectiveness",
    "v2_q3_plastic_reduction",
    "v2_q4_ewaste_awareness",
    "v2_q5_reuse_recycle_frequency",
    "opinion_biggest_problem",
    "opinion_recommended_improvements",
    "opinion_smsi_suggestions",
)

SURVEY_SHEET_V2_HEADERS: tuple[str, ...] = (
    SURVEY_SHEET_HEADERS + SURVEY_SHEET_V2_EXTRA_HEADERS
)

ALLOWED_PAYLOAD_FIELDS = frozenset(
    set(SURVEY_QUESTION_CHOICES.keys()) | {"language", "submission_id", "survey_version"}
)

ALLOWED_V2_PAYLOAD_FIELDS = frozenset(
    set(SURVEY_V2_QUESTION_CHOICES.keys())
    | set(SURVEY_V2_OPINION_FIELDS)
    | {"language", "submission_id", "survey_version"}
)

SHEETS_SCOPE = "https://www.googleapis.com/auth/spreadsheets"
SHEETS_API_BASE = "https://sheets.googleapis.com/v4/spreadsheets"

SURVEY_V2_I18N_PATH = (
    Path(__file__).resolve().parent.parent / "static" / "data" / "survey_v2.json"
)
_SURVEY_V2_I18N_CACHE: tuple[int, int, dict[str, Any]] | None = None

# Strict opaque hex/hyphen token format (never arbitrary user text or PII).
SUBMISSION_ID_RE = re.compile(r"^[a-f0-9-]{16,64}$")
SPREADSHEET_URL_RE = re.compile(r"/spreadsheets/d/([A-Za-z0-9-_]+)")
SPREADSHEET_ID_RE = re.compile(r"^[A-Za-z0-9-_]{10,128}$")
UNSAFE_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

RETRYABLE_HTTP_STATUS_CODES = frozenset({429, 500, 502, 503, 504})

# In-process thread-safe deduplication & header initialization tracking.
_SUBMISSION_TTL_SECONDS = 86400.0
_MAX_CACHED_SUBMISSIONS = 5000
_SUBMISSION_LOCK = threading.Lock()
_IN_FLIGHT_SUBMISSION_IDS: set[str] = set()
_CONFIRMED_SUBMISSION_IDS: dict[str, float] = {}
_INITIALIZED_HEADER_WIDTHS: dict[tuple[str, str], int] = {}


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
        _INITIALIZED_HEADER_WIDTHS.clear()


def load_survey_v2_catalog() -> dict[str, Any]:
    """Read and cache the multilingual Survey V2 translation dictionary (`en`, `hi`, `hinglish`)."""
    global _SURVEY_V2_I18N_CACHE
    stat_info = SURVEY_V2_I18N_PATH.stat()
    if (
        _SURVEY_V2_I18N_CACHE is not None
        and _SURVEY_V2_I18N_CACHE[0] == stat_info.st_mtime_ns
        and _SURVEY_V2_I18N_CACHE[1] == stat_info.st_size
    ):
        return deepcopy(_SURVEY_V2_I18N_CACHE[2])

    with SURVEY_V2_I18N_PATH.open("r", encoding="utf-8") as fh:
        parsed = json.load(fh)
    _SURVEY_V2_I18N_CACHE = (stat_info.st_mtime_ns, stat_info.st_size, parsed)
    return deepcopy(parsed)


def get_survey_v2_bundle(lang_code: str) -> dict[str, Any]:
    """Return the localized Survey V2 UI/error text bundle with safe English fallback."""
    clean = (lang_code or "en").strip().lower()
    if clean not in SURVEY_V2_SUPPORTED_LANGUAGES:
        clean = "en"
    catalog = load_survey_v2_catalog()
    bundles = catalog.get("bundles", {})
    return dict(bundles.get(clean) or bundles.get("en") or {})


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


def _validate_optional_submission_id(payload: Mapping[str, Any]) -> str:
    """Validate optional opaque hex/UUID deduplication token (never arbitrary user text)."""
    if "submission_id" not in payload or payload["submission_id"] is None:
        return ""
    raw_sub_id = payload["submission_id"]
    if not isinstance(raw_sub_id, str):
        raise SurveyValidationError("Invalid anonymous submission identifier format.")
    normalized = raw_sub_id.strip().lower()
    if not normalized:
        return ""
    if not SUBMISSION_ID_RE.fullmatch(normalized):
        raise SurveyValidationError("Invalid anonymous submission identifier format.")
    return normalized


def _sanitize_optional_opinion_text(raw_val: Any, field_name: str) -> str:
    """
    Validate and normalize an optional open-ended opinion response without
    corrupting valid UTF-8 English, Hindi, or Hinglish text.
    """
    if raw_val is None:
        return ""
    if not isinstance(raw_val, str):
        raise SurveyValidationError(
            f"Opinion field '{field_name}' must be plain text."
        )
    normalized = raw_val.replace("\r\n", "\n").replace("\r", "\n")
    normalized = UNSAFE_CONTROL_CHARS_RE.sub("", normalized).strip()
    if len(normalized) > OPINION_MAX_LENGTH:
        raise SurveyValidationError(
            f"Opinion field '{field_name}' must be {OPINION_MAX_LENGTH} characters or fewer."
        )
    return normalized


def _is_v2_payload(payload: Mapping[str, Any]) -> bool:
    """Determine whether an incoming payload targets Survey V2 or legacy V1."""
    version_val = payload.get("survey_version")
    if isinstance(version_val, str) and version_val.strip() == SURVEY_V2_VERSION:
        return True
    v2_keys = set(SURVEY_V2_QUESTION_CHOICES.keys()) | set(SURVEY_V2_OPINION_FIELDS)
    return any(key in payload for key in v2_keys)


def validate_survey_payload(
    payload: Any,
    supported_languages: dict[str, Any] | None = None,
) -> dict[str, str]:
    """
    Validate incoming anonymous survey answers (V2 or legacy V1) and reject any
    unexpected fields, PII keys, invalid choices, or oversized opinion text.
    """
    if not isinstance(payload, dict):
        raise SurveyValidationError("Survey submission must be a JSON object.")

    raw_version = payload.get("survey_version")
    if raw_version is not None:
        if not isinstance(raw_version, str) or raw_version.strip() not in (
            SURVEY_VERSION,
            SURVEY_V2_VERSION,
        ):
            raise SurveyValidationError("Unsupported survey schema version.")

    if _is_v2_payload(payload):
        extra_fields = sorted(set(payload.keys()) - ALLOWED_V2_PAYLOAD_FIELDS)
        if extra_fields:
            raise SurveyValidationError(
                "Unexpected fields are not accepted; responses must remain strictly anonymous."
            )

        raw_lang = payload.get("language")
        if not isinstance(raw_lang, str) or raw_lang.strip().lower() not in SURVEY_V2_SUPPORTED_LANGUAGES:
            raise SurveyValidationError(
                "Please select a supported survey language (en, hi, or hinglish)."
            )

        cleaned_v2: dict[str, str] = {
            "survey_version": SURVEY_V2_VERSION,
            "language": raw_lang.strip().lower(),
        }

        for question_key, allowed_options in SURVEY_V2_QUESTION_CHOICES.items():
            raw_val = payload.get(question_key)
            if not isinstance(raw_val, str) or raw_val.strip() not in allowed_options:
                raise SurveyValidationError(
                    f"Invalid or missing response option for '{question_key}'."
                )
            cleaned_v2[question_key] = raw_val.strip()

        for opinion_key in SURVEY_V2_OPINION_FIELDS:
            cleaned_v2[opinion_key] = _sanitize_optional_opinion_text(
                payload.get(opinion_key),
                opinion_key,
            )

        sub_id = _validate_optional_submission_id(payload)
        if sub_id:
            cleaned_v2["submission_id"] = sub_id

        return cleaned_v2

    # Legacy V1 validation preserved for backward compatibility
    extra_fields = sorted(set(payload.keys()) - ALLOWED_PAYLOAD_FIELDS)
    if extra_fields:
        raise SurveyValidationError(
            "Unexpected fields are not accepted; responses must remain strictly anonymous."
        )

    cleaned_v1: dict[str, str] = {}
    for question_key, allowed_options in SURVEY_QUESTION_CHOICES.items():
        raw_val = payload.get(question_key)
        if not isinstance(raw_val, str) or raw_val.strip() not in allowed_options:
            raise SurveyValidationError(
                f"Invalid or missing response option for '{question_key}'."
            )
        cleaned_v1[question_key] = raw_val.strip()

    lang_registry = supported_languages or Config.SUPPORTED_LANGUAGES
    raw_lang = str(payload.get("language", Config.DEFAULT_LANGUAGE)).strip().lower()
    cleaned_v1["language"] = raw_lang if raw_lang in lang_registry else Config.DEFAULT_LANGUAGE

    sub_id = _validate_optional_submission_id(payload)
    if sub_id:
        cleaned_v1["submission_id"] = sub_id

    return cleaned_v1


def build_google_sheets_row(validated: dict[str, str], submitted_at_utc: str) -> list[str]:
    """
    Convert a validated anonymous response into a flat ordered spreadsheet row.

    - V1 rows (A:I): [submitted_at_utc, "1.0", language, q1..q5, (optional submission_id)]
    - V2 rows (A:Q): Preserves Columns A:I positions cleanly (leaving D:H empty so old V1
      data is never mixed with V2 meanings) and appends V2 questions + opinions into J:Q.
    """
    if validated.get("survey_version") == SURVEY_V2_VERSION:
        return [
            submitted_at_utc,
            SURVEY_V2_VERSION,
            validated["language"],
            "",
            "",
            "",
            "",
            "",
            validated.get("submission_id", ""),
            validated["v2_q1_household_segregation"],
            validated["v2_q2_collection_effectiveness"],
            validated["v2_q3_plastic_reduction"],
            validated["v2_q4_ewaste_awareness"],
            validated["v2_q5_reuse_recycle_frequency"],
            validated.get("opinion_biggest_problem", ""),
            validated.get("opinion_recommended_improvements", ""),
            validated.get("opinion_smsi_suggestions", ""),
        ]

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
    target_headers: tuple[str, ...],
    timeout: float,
    max_retries: int,
) -> None:
    """
    Ensure Row 1 headers exist safely without overwriting existing historical V1 headers:
    - Blank sheet -> write all headers into A1:I1 or A1:Q1.
    - Existing V1 sheet (<= 9 header cells populated, J1:Q1 empty) -> populate ONLY
      empty cells J1:Q1 via PUT when upgrading cleanly to V2.
    - Existing headers already extending past column I -> leave Row 1 untouched.
    """
    required_width = len(target_headers)
    cache_key = (spreadsheet_id, sheet_name)
    with _SUBMISSION_LOCK:
        cached_width = _INITIALIZED_HEADER_WIDTHS.get(cache_key, 0)
        if cached_width >= required_width:
            return

    quoted = _quote_sheet_title(sheet_name)
    inspect_end_col = "Q" if required_width > len(SURVEY_SHEET_HEADERS) else "I"
    header_range = quote(f"{quoted}!A1:{inspect_end_col}1", safe="")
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
    existing_row1 = (
        existing_values[0]
        if isinstance(existing_values, list) and existing_values and isinstance(existing_values[0], list)
        else []
    )
    non_empty_row1 = [c for c in existing_row1 if str(c).strip()]

    if not non_empty_row1:
        append_url = f"{SHEETS_API_BASE}/{spreadsheet_id}/values/{header_range}:append"
        _request_with_retry(
            session,
            "POST",
            append_url,
            params={
                "valueInputOption": "RAW",
                "insertDataOption": "INSERT_ROWS",
            },
            json_body={"values": [list(target_headers)]},
            timeout=timeout,
            max_retries=max_retries,
        )
    elif (
        required_width > len(SURVEY_SHEET_HEADERS)
        and len(existing_row1) <= len(SURVEY_SHEET_HEADERS)
    ):
        # Historical V1 headers occupy A1:I1; safely write ONLY empty J1:Q1 cells.
        v2_extra_range = quote(f"{quoted}!J1:Q1", safe="")
        put_url = f"{SHEETS_API_BASE}/{spreadsheet_id}/values/{v2_extra_range}"
        _request_with_retry(
            session,
            "PUT",
            put_url,
            params={"valueInputOption": "RAW"},
            json_body={"values": [list(SURVEY_SHEET_V2_EXTRA_HEADERS)]},
            timeout=timeout,
            max_retries=max_retries,
        )

    with _SUBMISSION_LOCK:
        prev = _INITIALIZED_HEADER_WIDTHS.get(cache_key, 0)
        _INITIALIZED_HEADER_WIDTHS[cache_key] = max(prev, required_width)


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

    Validates server credentials, ensures sheet headers exist safely without
    overwriting historical data, prevents multi-worker duplicate writes for the
    same `submission_id`, appends the row cleanly, and confirms `updatedRows >= 1`.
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
    sheet_name = (
        _cfg_str(app_config, "GOOGLE_SHEETS_SHEET_NAME", "SurveyResponses")
        or "SurveyResponses"
    )
    timeout = float(_cfg_get(app_config, "GOOGLE_SHEETS_TIMEOUT_SECONDS", 10.0) or 10.0)
    max_retries = int(_cfg_get(app_config, "GOOGLE_SHEETS_MAX_RETRIES", 2) or 2)
    submission_id = row[8].strip().lower() if len(row) >= 9 else ""
    is_v2_row = len(row) > len(SURVEY_SHEET_HEADERS)
    target_headers = SURVEY_SHEET_V2_HEADERS if is_v2_row else SURVEY_SHEET_HEADERS
    end_col = "Q" if is_v2_row else "I"

    session = _build_authorized_session(service_account_info)
    try:
        _ensure_sheet_headers(
            session,
            spreadsheet_id,
            sheet_name,
            target_headers,
            timeout,
            max_retries,
        )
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
        append_range = quote(f"{quoted}!A:{end_col}", safe="")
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
    Validate an anonymous survey response (V2 or legacy V1) and save it to Google Sheets.

    Never writes to MongoDB, prevents accidental duplicate writes for the same
    anonymous `submission_id`, and never returns success unless Google Sheets
    storage acknowledges appending the row.
    """
    validated = validate_survey_payload(payload, supported_languages=supported_languages)
    submission_id = validated.get("submission_id", "")
    survey_version = validated.get("survey_version", SURVEY_VERSION)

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
            "survey_version": survey_version,
            "language": validated["language"],
            "submitted_at_utc": submitted_at_utc,
        }
    finally:
        if submission_id:
            with _SUBMISSION_LOCK:
                _IN_FLIGHT_SUBMISSION_IDS.discard(submission_id)
