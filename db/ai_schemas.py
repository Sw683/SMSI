"""
db/ai_schemas.py - MongoDB schemas, validation rules, builders, and indexes for SMSI AI.

Collections:
- ai_usage    : Atomic per-actor daily, monthly, and rolling-minute counters + token/cost rollups.
- ai_settings : Singleton platform-wide AI runtime settings, limits, pricing overrides, and suspensions.
- ai_logs     : Privacy-safe UTC telemetry log per request (zero raw IPs, API keys, or prompt text).
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any

from pymongo import ASCENDING, DESCENDING

AI_USAGE_COLLECTION = "ai_usage"
AI_SETTINGS_COLLECTION = "ai_settings"
AI_LOGS_COLLECTION = "ai_logs"
AI_GLOBAL_SETTINGS_DOC_ID = "global_ai_config"

AI_USER_ROLES: tuple[str, ...] = ("guest", "member", "admin")
AI_USAGE_SCOPES: tuple[str, ...] = ("daily", "minute", "monthly")
AI_LOG_STATUSES: tuple[str, ...] = (
    "success",
    "failed",
    "rate_limited",
    "disabled",
    "suspended",
    "invalid",
)
AI_USAGE_METADATA_STATUSES: tuple[str, ...] = (
    "reported",
    "partial",
    "unavailable",
    "not_applicable",
)
AI_COST_STATUSES: tuple[str, ...] = (
    "estimated",
    "unknown_model",
    "unknown_usage",
    "zero_tokens",
)

DATE_UTC_REGEX = r"^\d{4}-\d{2}-\d{2}$"
MONTH_UTC_REGEX = r"^\d{4}-\d{2}$"
_ERROR_CAT_RE = re.compile(r"^[a-z0-9_:-]{2,64}$")
_ACTOR_KEY_RE = re.compile(r"^(?:user:[a-f0-9]{24}|guest_sid:[a-f0-9]{64}|guest_ip:[a-f0-9]{64})$")


def ai_utc_now() -> datetime:
    """Return timezone-aware UTC datetime for AI telemetry and quota records."""
    return datetime.now(timezone.utc)


def build_default_ai_settings_document(
    *,
    guest_daily_limit: int = 5,
    member_daily_limit: int = 20,
    admin_daily_limit: int = 100,
    per_minute_limit: int = 5,
    max_message_length: int = 1000,
    max_output_tokens: int = 500,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Build validated default global ai_settings singleton document."""
    ts = now or ai_utc_now()
    return {
        "_id": AI_GLOBAL_SETTINGS_DOC_ID,
        "global_enabled": True,
        "guest_enabled": True,
        "registered_enabled": True,
        "daily_limits": {
            "guest": max(0, int(guest_daily_limit)),
            "member": max(0, int(member_daily_limit)),
            "admin": max(0, int(admin_daily_limit)),
        },
        "per_minute_limit": max(1, int(per_minute_limit)),
        "max_message_length": max(100, min(4000, int(max_message_length))),
        "max_output_tokens": max(64, min(2048, int(max_output_tokens))),
        "suspended_user_ids": [],
        "selected_model": None,
        "model_pricing": None,
        "updated_by_id": None,
        "created_at": ts,
        "updated_at": ts,
    }


def build_ai_log_document(
    *,
    actor_key: str,
    user_role: str,
    model_name: str,
    status: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    thought_tokens: int | None = None,
    total_tokens: int | None = None,
    usage_status: str | None = None,
    estimated_cost_usd: float | None = None,
    cost_status: str | None = None,
    user_id: str | None = None,
    error_category: str | None = None,
    latency_ms: float | None = None,
    timestamp: datetime | None = None,
    retention_days: int = 365,
) -> dict[str, Any]:
    """Validate and construct one privacy-safe UTC ai_logs telemetry document."""
    clean_actor_key = str(actor_key or "").strip()
    if not _ACTOR_KEY_RE.fullmatch(clean_actor_key):
        raise ValueError("Invalid ai_logs actor_key format.")

    clean_role = str(user_role or "").strip().lower()
    if clean_role not in AI_USER_ROLES:
        raise ValueError(f"Invalid AI user_role: {clean_role!r}")

    clean_status = str(status or "").strip().lower()
    if clean_status not in AI_LOG_STATUSES:
        raise ValueError(f"Invalid AI log status: {clean_status!r}")

    clean_model = str(model_name or "").strip()[:80]
    if not clean_model:
        raise ValueError("model_name must be a non-empty string.")

    ts = timestamp or ai_utc_now()
    ts_utc = ts.astimezone(timezone.utc) if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
    expires_at = ts_utc + timedelta(days=max(30, min(3650, int(retention_days))))

    def _opt_nonneg_int(val: Any) -> int | None:
        if val is None:
            return None
        if isinstance(val, bool) or not isinstance(val, int) or val < 0:
            raise ValueError("Token count must be a non-negative integer or None.")
        return val

    in_tok = _opt_nonneg_int(input_tokens)
    out_tok = _opt_nonneg_int(output_tokens)
    th_tok = _opt_nonneg_int(thought_tokens)
    tot_tok = _opt_nonneg_int(total_tokens)

    if in_tok is not None and out_tok is not None:
        if tot_tok is None or tot_tok < in_tok + out_tok:
            tot_tok = in_tok + out_tok

    if usage_status is not None:
        clean_usage_status = str(usage_status).strip().lower()
    elif clean_status != "success" and in_tok in (None, 0) and out_tok in (None, 0):
        clean_usage_status = "not_applicable"
        in_tok = 0
        out_tok = 0
        tot_tok = 0
    elif in_tok is not None and out_tok is not None:
        clean_usage_status = "reported"
    elif in_tok is not None or out_tok is not None or tot_tok is not None:
        clean_usage_status = "partial"
    else:
        clean_usage_status = "unavailable"
    if clean_usage_status not in AI_USAGE_METADATA_STATUSES:
        raise ValueError(f"Invalid AI usage_status: {clean_usage_status!r}")

    if estimated_cost_usd is None:
        cost: float | None = None
    else:
        cost = round(max(0.0, float(estimated_cost_usd)), 8)

    if cost_status is not None:
        clean_cost_status = str(cost_status).strip().lower()
    elif cost is not None:
        clean_cost_status = "zero_tokens" if (in_tok == 0 and out_tok == 0) else "estimated"
    elif clean_usage_status in ("unavailable", "partial"):
        clean_cost_status = "unknown_usage"
    else:
        clean_cost_status = "unknown_model"
    if clean_cost_status not in AI_COST_STATUSES:
        raise ValueError(f"Invalid AI cost_status: {clean_cost_status!r}")

    clean_user_id: str | None = None
    if user_id is not None and str(user_id).strip():
        clean_user_id = str(user_id).strip()[:64]

    clean_err: str | None = None
    if error_category is not None and str(error_category).strip():
        candidate = str(error_category).strip().lower()
        clean_err = candidate if _ERROR_CAT_RE.fullmatch(candidate) else "unspecified_error"

    clean_latency: float | None = None
    if latency_ms is not None:
        clean_latency = round(max(0.0, float(latency_ms)), 2)

    return {
        "actor_key": clean_actor_key,
        "user_id": clean_user_id,
        "user_role": clean_role,
        "timestamp": ts_utc,
        "date_utc": ts_utc.strftime("%Y-%m-%d"),
        "month_utc": ts_utc.strftime("%Y-%m"),
        "model_name": clean_model,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "thought_tokens": th_tok,
        "total_tokens": tot_tok,
        "usage_status": clean_usage_status,
        "estimated_cost_usd": cost,
        "cost_status": clean_cost_status,
        "cost_is_estimated": True,
        "status": clean_status,
        "error_category": clean_err,
        "latency_ms": clean_latency,
        "expires_at": expires_at,
    }


AI_USAGE_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "scope",
            "actor_key",
            "period_key",
            "user_role",
            "request_count",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "scope": {"enum": list(AI_USAGE_SCOPES)},
            "actor_key": {"bsonType": "string", "minLength": 3, "maxLength": 120},
            "actor_id": {"bsonType": ["string", "null"], "maxLength": 64},
            "user_role": {"enum": list(AI_USER_ROLES)},
            "period_key": {"bsonType": "string", "minLength": 4, "maxLength": 40},
            "request_count": {"bsonType": ["int", "long"], "minimum": 0},
            "success_count": {"bsonType": ["int", "long"], "minimum": 0},
            "failed_count": {"bsonType": ["int", "long"], "minimum": 0},
            "rate_limited_count": {"bsonType": ["int", "long"], "minimum": 0},
            "disabled_count": {"bsonType": ["int", "long"], "minimum": 0},
            "suspended_count": {"bsonType": ["int", "long"], "minimum": 0},
            "unknown_usage_count": {"bsonType": ["int", "long"], "minimum": 0},
            "unknown_cost_count": {"bsonType": ["int", "long"], "minimum": 0},
            "input_tokens": {"bsonType": ["int", "long"], "minimum": 0},
            "output_tokens": {"bsonType": ["int", "long"], "minimum": 0},
            "thought_tokens": {"bsonType": ["int", "long"], "minimum": 0},
            "total_tokens": {"bsonType": ["int", "long"], "minimum": 0},
            "estimated_cost_usd": {"bsonType": ["double", "int", "decimal"], "minimum": 0},
            "window_start": {"bsonType": ["date", "null"]},
            "expires_at": {"bsonType": ["date", "null"]},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
        "additionalProperties": False,
    }
}

AI_SETTINGS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "_id",
            "global_enabled",
            "guest_enabled",
            "registered_enabled",
            "daily_limits",
            "per_minute_limit",
            "max_message_length",
            "max_output_tokens",
            "suspended_user_ids",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "string", "minLength": 3, "maxLength": 64},
            "global_enabled": {"bsonType": "bool"},
            "guest_enabled": {"bsonType": "bool"},
            "registered_enabled": {"bsonType": "bool"},
            "daily_limits": {
                "bsonType": "object",
                "required": ["guest", "member", "admin"],
                "properties": {
                    "guest": {"bsonType": ["int", "long"], "minimum": 0, "maximum": 5000},
                    "member": {"bsonType": ["int", "long"], "minimum": 0, "maximum": 10000},
                    "admin": {"bsonType": ["int", "long"], "minimum": 0, "maximum": 50000},
                },
                "additionalProperties": False,
            },
            "per_minute_limit": {"bsonType": ["int", "long"], "minimum": 1, "maximum": 120},
            "max_message_length": {"bsonType": ["int", "long"], "minimum": 100, "maximum": 4000},
            "max_output_tokens": {"bsonType": ["int", "long"], "minimum": 64, "maximum": 2048},
            "suspended_user_ids": {
                "bsonType": "array",
                "uniqueItems": True,
                "items": {"bsonType": "string", "minLength": 1, "maxLength": 64},
            },
            "selected_model": {"bsonType": ["string", "null"], "maxLength": 80},
            "model_pricing": {"bsonType": ["object", "null"]},
            "updated_by_id": {"bsonType": ["string", "null"], "maxLength": 64},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
        "additionalProperties": False,
    }
}

AI_LOGS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "actor_key",
            "user_role",
            "timestamp",
            "date_utc",
            "month_utc",
            "model_name",
            "input_tokens",
            "output_tokens",
            "total_tokens",
            "usage_status",
            "estimated_cost_usd",
            "cost_status",
            "cost_is_estimated",
            "status",
            "expires_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "actor_key": {"bsonType": "string", "pattern": r"^(?:user:[a-f0-9]{24}|guest_sid:[a-f0-9]{64}|guest_ip:[a-f0-9]{64})$"},
            "user_id": {"bsonType": ["string", "null"], "maxLength": 64},
            "user_role": {"enum": list(AI_USER_ROLES)},
            "timestamp": {"bsonType": "date"},
            "date_utc": {"bsonType": "string", "pattern": DATE_UTC_REGEX},
            "month_utc": {"bsonType": "string", "pattern": MONTH_UTC_REGEX},
            "model_name": {"bsonType": "string", "minLength": 1, "maxLength": 80},
            "input_tokens": {"bsonType": ["int", "long", "null"], "minimum": 0},
            "output_tokens": {"bsonType": ["int", "long", "null"], "minimum": 0},
            "thought_tokens": {"bsonType": ["int", "long", "null"], "minimum": 0},
            "total_tokens": {"bsonType": ["int", "long", "null"], "minimum": 0},
            "usage_status": {"enum": list(AI_USAGE_METADATA_STATUSES)},
            "estimated_cost_usd": {"bsonType": ["double", "int", "decimal", "null"], "minimum": 0},
            "cost_status": {"enum": list(AI_COST_STATUSES)},
            "cost_is_estimated": {"bsonType": "bool"},
            "status": {"enum": list(AI_LOG_STATUSES)},
            "error_category": {"bsonType": ["string", "null"], "maxLength": 64},
            "latency_ms": {"bsonType": ["double", "int", "null"], "minimum": 0},
            "expires_at": {"bsonType": "date"},
        },
        "additionalProperties": False,
    }
}

AI_USAGE_INDEXES: list[dict[str, Any]] = [
    {
        "keys": [("scope", ASCENDING), ("actor_key", ASCENDING), ("period_key", ASCENDING)],
        "name": "uq_ai_usage_scope_actor_period",
        "unique": True,
    },
    {
        "keys": [("scope", ASCENDING), ("period_key", ASCENDING)],
        "name": "idx_ai_usage_scope_period",
        "unique": False,
    },
    {
        "keys": [("expires_at", ASCENDING)],
        "name": "ttl_ai_usage_expires",
        "unique": False,
        "expireAfterSeconds": 0,
    },
]

AI_SETTINGS_INDEXES: list[dict[str, Any]] = []

AI_LOGS_INDEXES: list[dict[str, Any]] = [
    {"keys": [("timestamp", DESCENDING)], "name": "idx_ai_logs_timestamp", "unique": False},
    {
        "keys": [("date_utc", ASCENDING), ("status", ASCENDING), ("timestamp", DESCENDING)],
        "name": "idx_ai_logs_date_status",
        "unique": False,
    },
    {
        "keys": [("month_utc", ASCENDING), ("user_role", ASCENDING), ("timestamp", DESCENDING)],
        "name": "idx_ai_logs_month_role",
        "unique": False,
    },
    {
        "keys": [("actor_key", ASCENDING), ("timestamp", DESCENDING)],
        "name": "idx_ai_logs_actor_ts",
        "unique": False,
    },
    {
        "keys": [("expires_at", ASCENDING)],
        "name": "ttl_ai_logs_expires",
        "unique": False,
        "expireAfterSeconds": 0,
    },
]

AI_COLLECTION_SPECS: tuple[tuple[str, dict[str, Any], list[dict[str, Any]]], ...] = (
    (AI_USAGE_COLLECTION, AI_USAGE_VALIDATOR, AI_USAGE_INDEXES),
    (AI_SETTINGS_COLLECTION, AI_SETTINGS_VALIDATOR, AI_SETTINGS_INDEXES),
    (AI_LOGS_COLLECTION, AI_LOGS_VALIDATOR, AI_LOGS_INDEXES),
)
