"""
services/ai_usage_service.py - AI quota enforcement, token/cost tracking, and UTC telemetry.

Guarantees:
1. Enforces Guest (5/day), Registered Member (20/day), Admin (100/day), and per-minute (5/min)
   limits purely on the backend using single-document atomic MongoDB updates.
2. Uses signed server-side guest session tokens + keyed HMAC-SHA256 client IP digests so
   clearing cookies or tampering with frontend requests cannot bypass quotas and raw IPs
   are never persisted in MongoDB.
3. Initializes and writes to ai_usage, ai_settings, and ai_logs with UTC timestamps.
4. Tracks daily and monthly tokens, estimated USD cost via configurable model pricing,
   and request status outcomes (success, failed, disabled, suspended, rate_limited).
"""

from __future__ import annotations

import json
import logging
import math
import os
import secrets
import threading
import time
import weakref
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from typing import Any

from flask import current_app, has_app_context
from pymongo import DESCENDING, ReturnDocument
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError, WriteError

from config import Config
from db.ai_schemas import (
    AI_COLLECTION_SPECS,
    AI_GLOBAL_SETTINGS_DOC_ID,
    AI_LOGS_COLLECTION,
    AI_SETTINGS_COLLECTION,
    AI_USAGE_COLLECTION,
    ai_utc_now,
    build_ai_log_document,
    build_default_ai_settings_document,
)
from services.auth_service import (
    USER_SESSION_KEY,
    get_current_community_user,
    hash_client_identifier,
)

AI_GUEST_SESSION_KEY = "_smsi_ai_guest_id"
DEFAULT_GUEST_DAILY_LIMIT = 5
DEFAULT_MEMBER_DAILY_LIMIT = 20
DEFAULT_ADMIN_DAILY_LIMIT = 100
DEFAULT_PER_MINUTE_LIMIT = 5
DEFAULT_RATE_WINDOW_SECONDS = 60
DEFAULT_LOG_RETENTION_DAYS = 365

DEFAULT_MODEL_PRICING: dict[str, dict[str, float]] = {}

_AI_COLS_LOCK = threading.RLock()
_AI_COLS_CACHE_TTL_SECONDS = 300.0
_ENSURED_AI_DBS: weakref.WeakKeyDictionary[Database, float] = weakref.WeakKeyDictionary()
logger = logging.getLogger(__name__)


class AiUsageError(Exception):
    """Base error for AI quota and usage operations."""


class AiRateLimitExceededError(AiUsageError):
    """Raised when daily or per-minute AI rate limits are reached."""

    def __init__(
        self,
        message: str,
        *,
        limit_scope: str,
        retry_after_seconds: int = 60,
        quota: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.limit_scope = limit_scope
        self.retry_after_seconds = max(1, int(retry_after_seconds))
        self.quota = quota or {}


class AiAccessDeniedError(AiUsageError):
    """Raised when global/role AI access is disabled or the actor is suspended."""

    def __init__(self, message: str, *, reason_code: str = "disabled") -> None:
        super().__init__(message)
        self.reason_code = reason_code


def _resolve_app_config(app_config: Any) -> Any:
    if app_config is not None:
        return app_config
    if has_app_context():
        return current_app.config
    return Config


def _cfg_int(app_config: Any, key: str, default: int, *, minimum: int = 0, maximum: int = 100000) -> int:
    resolved = _resolve_app_config(app_config)
    raw = resolved.get(key) if isinstance(resolved, Mapping) else getattr(resolved, key, None)
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        env_val = os.environ.get(key)
        raw = env_val.strip() if env_val is not None and env_val.strip() else default
    try:
        parsed = int(raw)
    except (TypeError, ValueError):
        parsed = default
    return max(minimum, min(maximum, parsed))


def _resolve_hmac_secret(app_config: Any = None) -> str:
    resolved = _resolve_app_config(app_config)
    secret = (
        resolved.get("SECRET_KEY")
        if isinstance(resolved, Mapping)
        else getattr(resolved, "SECRET_KEY", None)
    )
    return str(secret or os.environ.get("SECRET_KEY", "") or Config.SECRET_KEY or Config.DEV_FALLBACK_SECRET)


def get_allowed_ai_models(app_config: Any = None) -> tuple[str, ...]:
    """Return the server-side allowlist of assistant model identifiers."""
    resolved = _resolve_app_config(app_config)
    raw_allowed = (
        resolved.get("AI_ALLOWED_MODELS")
        if isinstance(resolved, Mapping)
        else getattr(resolved, "AI_ALLOWED_MODELS", None)
    )
    source = raw_allowed if isinstance(raw_allowed, (list, tuple, set)) else Config.AI_ALLOWED_MODELS
    cleaned: list[str] = []
    for item in source:
        name = str(item or "").strip()
        if name and len(name) <= 80 and name not in cleaned:
            cleaned.append(name)
    if not cleaned:
        return tuple(Config.AI_ALLOWED_MODELS)
    return tuple(cleaned)


def _is_schema_validation_write_error(exc: WriteError) -> bool:
    """Return True only for MongoDB $jsonSchema validation rejections, never duplicates/auth/IO."""
    if isinstance(exc, DuplicateKeyError):
        return False
    if getattr(exc, "code", None) == 121:
        return True
    if getattr(exc, "code", None) is None:
        msg = str(exc).lower()
        return "validat" in msg or "schema" in msg or "additionalproperties" in msg
    return False


def ensure_ai_collections(database: Database, *, force: bool = False) -> None:
    """
    Idempotently ensure ai_usage, ai_settings, and ai_logs collections and missing
    indexes exist without dropping or resetting existing collections/indexes.

    Caches verified Database instances briefly (TTL 300s) to avoid repeated
    list_collection_names/index_information round-trips on every request.
    """
    from db.init_db import ensure_collection_with_validator, ensure_indexes

    with _AI_COLS_LOCK:
        now_mono = time.monotonic()
        if not force:
            try:
                verified_at = _ENSURED_AI_DBS.get(database)
                if verified_at is not None and (now_mono - verified_at) < _AI_COLS_CACHE_TTL_SECONDS:
                    return
            except TypeError:
                pass

        existing = set(database.list_collection_names())
        for col_name, validator, index_specs in AI_COLLECTION_SPECS:
            if col_name not in existing:
                ensure_collection_with_validator(database, col_name, validator)
                ensure_indexes(database[col_name], index_specs)
            elif index_specs:
                col = database[col_name]
                existing_idx_names = set((col.index_information() or {}).keys())
                missing_specs = [
                    spec for spec in index_specs if spec["name"] not in existing_idx_names
                ]
                if missing_specs:
                    ensure_indexes(col, missing_specs)

        try:
            _ENSURED_AI_DBS[database] = now_mono
        except TypeError:
            pass


def ensure_ai_usage_collection(database: Database) -> None:
    """Backward-compatible alias ensuring all AI tracking collections and indexes exist."""
    ensure_ai_collections(database)


def _validate_rate_value(raw: Any, field_name: str) -> float:
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise ValueError(f"Pricing rate '{field_name}' must be a finite number.")
    val = float(raw)
    if not math.isfinite(val) or val < 0.0 or val > 1000.0:
        raise ValueError(f"Pricing rate '{field_name}' must be between 0.0 and 1000.0 USD per 1M tokens.")
    return val


def validate_model_pricing_override(raw_table: Any) -> dict[str, dict[str, float]]:
    """Strictly validate model-specific pricing overrides (rejects NaN/Inf/negatives/booleans)."""
    if not isinstance(raw_table, Mapping):
        raise ValueError("Model pricing override must be a JSON object mapping model names to rates.")
    normalized: dict[str, dict[str, float]] = {}
    for model_key, entry in raw_table.items():
        if not isinstance(model_key, str) or not model_key.strip():
            raise ValueError("Model pricing key must be a non-empty string.")
        clean_model = model_key.strip().lower()[:80]
        if clean_model == "default":
            raise ValueError("Wildcard 'default' pricing is not permitted; specify explicit model names.")
        if not isinstance(entry, Mapping):
            raise ValueError(f"Pricing entry for '{clean_model}' must be an object.")
        if "input_per_1m_usd" not in entry or "output_per_1m_usd" not in entry:
            raise ValueError(
                f"Pricing entry for '{clean_model}' requires input_per_1m_usd and output_per_1m_usd."
            )
        in_rate = _validate_rate_value(entry["input_per_1m_usd"], f"{clean_model}.input_per_1m_usd")
        out_rate = _validate_rate_value(entry["output_per_1m_usd"], f"{clean_model}.output_per_1m_usd")
        normalized[clean_model] = {"input_per_1m_usd": in_rate, "output_per_1m_usd": out_rate}
    return normalized


def _normalize_pricing_table(raw_table: Any) -> dict[str, dict[str, float]]:
    table: dict[str, dict[str, float]] = {}
    if not isinstance(raw_table, Mapping):
        return table
    for model_key, entry in raw_table.items():
        if not isinstance(model_key, str) or not model_key.strip() or not isinstance(entry, Mapping):
            continue
        clean_model = model_key.strip().lower()[:80]
        if clean_model == "default":
            continue
        try:
            in_rate = _validate_rate_value(entry.get("input_per_1m_usd"), "input_per_1m_usd")
            out_rate = _validate_rate_value(entry.get("output_per_1m_usd"), "output_per_1m_usd")
        except ValueError:
            continue
        table[clean_model] = {"input_per_1m_usd": in_rate, "output_per_1m_usd": out_rate}
    return table


def get_effective_model_pricing_map(
    database: Database | None = None,
    *,
    app_config: Any = None,
) -> dict[str, dict[str, float]]:
    """Merge default pricing, config/env JSON pricing, and ai_settings pricing overrides."""
    merged = {k: dict(v) for k, v in DEFAULT_MODEL_PRICING.items()}
    resolved = _resolve_app_config(app_config)

    cfg_map = (
        resolved.get("AI_MODEL_PRICING")
        if isinstance(resolved, Mapping)
        else getattr(resolved, "AI_MODEL_PRICING", None)
    )
    merged.update(_normalize_pricing_table(cfg_map))

    raw_json = (
        resolved.get("AI_MODEL_PRICING_JSON")
        if isinstance(resolved, Mapping)
        else getattr(resolved, "AI_MODEL_PRICING_JSON", None)
    )
    if not raw_json:
        raw_json = os.environ.get("AI_MODEL_PRICING_JSON", "")
    if isinstance(raw_json, str) and raw_json.strip():
        try:
            merged.update(validate_model_pricing_override(json.loads(raw_json)))
        except (ValueError, TypeError):
            logger.warning("Ignoring invalid AI_MODEL_PRICING_JSON configuration.")

    if database is not None:
        settings_doc = database[AI_SETTINGS_COLLECTION].find_one({"_id": AI_GLOBAL_SETTINGS_DOC_ID})
        if isinstance(settings_doc, Mapping) and isinstance(settings_doc.get("model_pricing"), Mapping):
            merged.update(_normalize_pricing_table(settings_doc["model_pricing"]))

    return merged


def calculate_estimated_cost_details(
    *,
    model_name: str,
    input_tokens: int | None,
    output_tokens: int | None,
    database: Database | None = None,
    app_config: Any = None,
    pricing_map: Mapping[str, Mapping[str, float]] | None = None,
) -> dict[str, Any]:
    """
    Compute estimated USD API cost from configured per-1M-token rates (not provider billing).

    Returns explicit None / status codes for unknown models or missing token metadata
    so unmeasured values are never misrepresented as $0.00.
    """
    if input_tokens is None or output_tokens is None:
        return {
            "estimated_cost_usd": None,
            "cost_status": "unknown_usage",
            "cost_is_estimated": True,
            "matched_pricing_model": None,
        }

    in_tok = max(0, int(input_tokens))
    out_tok = max(0, int(output_tokens))
    if in_tok == 0 and out_tok == 0:
        return {
            "estimated_cost_usd": 0.0,
            "cost_status": "zero_tokens",
            "cost_is_estimated": True,
            "matched_pricing_model": None,
        }

    resolved_map = (
        pricing_map
        if pricing_map is not None
        else get_effective_model_pricing_map(database, app_config=app_config)
    )
    clean_model = str(model_name or "").strip().lower()

    matched_key: str | None = clean_model if clean_model in resolved_map else None
    rates = resolved_map.get(clean_model)
    if rates is None and clean_model:
        matching = sorted(
            (k for k in resolved_map if k != "default" and clean_model.startswith(k)),
            key=len,
            reverse=True,
        )
        if matching:
            matched_key = matching[0]
            rates = resolved_map.get(matched_key)

    if rates is None:
        return {
            "estimated_cost_usd": None,
            "cost_status": "unknown_model",
            "cost_is_estimated": True,
            "matched_pricing_model": None,
        }

    in_cost = (in_tok / 1_000_000.0) * float(rates["input_per_1m_usd"])
    out_cost = (out_tok / 1_000_000.0) * float(rates["output_per_1m_usd"])
    return {
        "estimated_cost_usd": round(max(0.0, in_cost + out_cost), 8),
        "cost_status": "estimated",
        "cost_is_estimated": True,
        "matched_pricing_model": matched_key,
    }


def calculate_estimated_cost_usd(
    *,
    model_name: str,
    input_tokens: int | None,
    output_tokens: int | None,
    database: Database | None = None,
    app_config: Any = None,
    pricing_map: Mapping[str, Mapping[str, float]] | None = None,
) -> float | None:
    """Return estimated USD cost when model pricing and token counts are known, else None."""
    return calculate_estimated_cost_details(
        model_name=model_name,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        database=database,
        app_config=app_config,
        pricing_map=pricing_map,
    )["estimated_cost_usd"]


def get_effective_ai_limits(
    database: Database | None,
    *,
    app_config: Any = None,
) -> dict[str, Any]:
    """Resolve configurable AI limits from ai_settings (if present) or Flask config."""
    defaults = {
        "global_enabled": True,
        "guest_enabled": True,
        "registered_enabled": True,
        "guest_daily_limit": _cfg_int(
            app_config, "AI_CHAT_GUEST_DAILY_LIMIT", DEFAULT_GUEST_DAILY_LIMIT, maximum=5000
        ),
        "member_daily_limit": _cfg_int(
            app_config, "AI_CHAT_MEMBER_DAILY_LIMIT", DEFAULT_MEMBER_DAILY_LIMIT, maximum=10000
        ),
        "admin_daily_limit": _cfg_int(
            app_config, "AI_CHAT_ADMIN_DAILY_LIMIT", DEFAULT_ADMIN_DAILY_LIMIT, maximum=50000
        ),
        "per_minute_limit": _cfg_int(
            app_config, "AI_CHAT_PER_MINUTE_LIMIT", DEFAULT_PER_MINUTE_LIMIT, minimum=1, maximum=120
        ),
        "rate_window_seconds": _cfg_int(
            app_config, "AI_CHAT_RATE_WINDOW_SECONDS", DEFAULT_RATE_WINDOW_SECONDS, minimum=10, maximum=3600
        ),
        "max_message_length": _cfg_int(
            app_config, "AI_CHAT_MAX_MESSAGE_LENGTH", 1000, minimum=100, maximum=4000
        ),
        "max_output_tokens": _cfg_int(
            app_config, "AI_CHAT_MAX_OUTPUT_TOKENS", 500, minimum=64, maximum=2048
        ),
        "selected_model": None,
        "suspended_user_ids": [],
    }
    if database is None:
        return defaults

    settings_doc = database[AI_SETTINGS_COLLECTION].find_one({"_id": AI_GLOBAL_SETTINGS_DOC_ID})
    if not isinstance(settings_doc, Mapping):
        return defaults

    for bool_key in ("global_enabled", "guest_enabled", "registered_enabled"):
        if isinstance(settings_doc.get(bool_key), bool):
            defaults[bool_key] = settings_doc[bool_key]

    daily_limits = settings_doc.get("daily_limits")
    if isinstance(daily_limits, Mapping):
        for role_key, target_key in (
            ("guest", "guest_daily_limit"),
            ("member", "member_daily_limit"),
            ("admin", "admin_daily_limit"),
        ):
            val = daily_limits.get(role_key)
            if isinstance(val, int) and not isinstance(val, bool) and val >= 0:
                defaults[target_key] = val

    for num_key, min_v, max_v in (
        ("per_minute_limit", 1, 120),
        ("max_message_length", 100, 4000),
        ("max_output_tokens", 64, 2048),
    ):
        val = settings_doc.get(num_key)
        if isinstance(val, int) and not isinstance(val, bool):
            defaults[num_key] = max(min_v, min(max_v, val))

    suspended = settings_doc.get("suspended_user_ids")
    if isinstance(suspended, list):
        defaults["suspended_user_ids"] = [
            str(uid).strip() for uid in suspended if isinstance(uid, str) and uid.strip()
        ]

    allowed_models = get_allowed_ai_models(app_config)
    raw_selected_model = settings_doc.get("selected_model")
    if isinstance(raw_selected_model, str):
        clean_selected = raw_selected_model.strip()
        if clean_selected in allowed_models:
            defaults["selected_model"] = clean_selected

    return defaults


def resolve_chat_actor(
    database: Database | None,
    session_obj: dict[str, Any],
    *,
    client_ip: str | None = None,
    app_config: Any = None,
    create_guest_id: bool = True,
) -> dict[str, Any]:
    """
    Determine verified actor role and privacy-safe server-side tracking keys.

    Authenticated members/admins resolve strictly from MongoDB community_users;
    guests use BOTH a server-signed guest session token HMAC and client IP HMAC.
    """
    if database is not None and session_obj.get(USER_SESSION_KEY):
        user = get_current_community_user(database, session_obj)
        if user is not None:
            role = "admin" if user.get("role") == "admin" else "member"
            user_id = str(user["id"])
            user_key = f"user:{user_id}"
            return {
                "role": role,
                "is_authenticated": True,
                "actor_id": user_id,
                "primary_actor_key": user_key,
                "actor_keys": (user_key,),
                "username": user.get("username", ""),
            }

    secret_key = _resolve_hmac_secret(app_config=app_config)
    guest_secret = session_obj.get(AI_GUEST_SESSION_KEY)
    if create_guest_id and (not isinstance(guest_secret, str) or len(guest_secret) < 24):
        guest_secret = secrets.token_urlsafe(24)
        session_obj[AI_GUEST_SESSION_KEY] = guest_secret

    ip_hash = hash_client_identifier(client_ip, "ai_guest_ip", secret_key=secret_key)
    ip_key = f"guest_ip:{ip_hash}"

    if isinstance(guest_secret, str) and len(guest_secret) >= 24:
        sid_hash = hash_client_identifier(guest_secret, "ai_guest_sid", secret_key=secret_key)
        sid_key = f"guest_sid:{sid_hash}"
        return {
            "role": "guest",
            "is_authenticated": False,
            "actor_id": None,
            "primary_actor_key": sid_key,
            "actor_keys": (sid_key, ip_key),
            "username": "",
        }

    return {
        "role": "guest",
        "is_authenticated": False,
        "actor_id": None,
        "primary_actor_key": ip_key,
        "actor_keys": (ip_key,),
        "username": "",
    }


def _utc_periods(now: datetime) -> tuple[str, str, datetime]:
    now_utc = now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)
    date_key = now_utc.strftime("%Y-%m-%d")
    month_key = now_utc.strftime("%Y-%m")
    next_midnight = (now_utc + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    return date_key, month_key, next_midnight


def _daily_limit_for_role(role: str, limits: Mapping[str, Any]) -> int:
    if role == "admin":
        return int(limits["admin_daily_limit"])
    if role == "member":
        return int(limits["member_daily_limit"])
    return int(limits["guest_daily_limit"])


def _seed_usage_doc_idempotent(
    collection,
    *,
    scope: str,
    actor_key: str,
    period_key: str,
    actor_id: str | None,
    user_role: str,
    now: datetime,
    window_start: datetime | None = None,
    expires_at: datetime | None = None,
) -> None:
    filter_doc = {"scope": scope, "actor_key": actor_key, "period_key": period_key}
    base_fields = {
        "scope": scope,
        "actor_key": actor_key,
        "actor_id": actor_id,
        "user_role": user_role,
        "period_key": period_key,
        "request_count": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "estimated_cost_usd": 0.0,
        "window_start": window_start,
        "expires_at": expires_at,
        "created_at": now,
        "updated_at": now,
    }
    doc = {
        **base_fields,
        "success_count": 0,
        "failed_count": 0,
        "rate_limited_count": 0,
        "disabled_count": 0,
        "suspended_count": 0,
    }
    try:
        collection.update_one(filter_doc, {"$setOnInsert": doc}, upsert=True)
    except DuplicateKeyError:
        pass
    except WriteError as exc:
        if not _is_schema_validation_write_error(exc):
            raise
        logger.warning(
            "ai_usage collection rejected extended status counters (%s); "
            "using legacy Phase 2 schema compatibility until db.init_db runs with dbAdmin.",
            getattr(exc, "code", "validation"),
        )
        try:
            collection.update_one(filter_doc, {"$setOnInsert": base_fields}, upsert=True)
        except DuplicateKeyError:
            pass


def _release_usage_slot(
    collection,
    *,
    scope: str,
    actor_key: str,
    period_key: str,
    now: datetime,
) -> None:
    collection.find_one_and_update(
        {
            "scope": scope,
            "actor_key": actor_key,
            "period_key": period_key,
            "request_count": {"$gt": 0},
        },
        {"$inc": {"request_count": -1}, "$set": {"updated_at": now}},
        return_document=ReturnDocument.AFTER,
    )


def get_actor_quota_status(
    database: Database,
    actor: Mapping[str, Any],
    *,
    limits: Mapping[str, Any] | None = None,
    app_config: Any = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Return read-only daily and per-minute quota status for an actor in UTC."""
    resolved_limits = (
        dict(limits)
        if limits is not None
        else get_effective_ai_limits(database, app_config=app_config)
    )
    now_utc = now or ai_utc_now()
    date_key, month_key, next_midnight = _utc_periods(now_utc)
    daily_limit = _daily_limit_for_role(str(actor["role"]), resolved_limits)
    per_minute_limit = int(resolved_limits["per_minute_limit"])

    col = database[AI_USAGE_COLLECTION]
    used_counts: list[int] = [0]
    for key in actor["actor_keys"]:
        doc = col.find_one({"scope": "daily", "actor_key": key, "period_key": date_key})
        if doc is not None:
            used_counts.append(max(0, int(doc.get("request_count", 0) or 0)))

    used_today = max(used_counts)
    remaining_today = max(0, daily_limit - used_today)
    seconds_until_reset = max(1, int((next_midnight - now_utc).total_seconds()))

    return {
        "role": actor["role"],
        "daily_limit": daily_limit,
        "used_today": used_today,
        "remaining_today": remaining_today,
        "per_minute_limit": per_minute_limit,
        "date_utc": date_key,
        "month_utc": month_key,
        "quota_reset_utc": next_midnight.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seconds_until_reset": seconds_until_reset,
    }


def _reserve_minute_slot(
    collection,
    *,
    actor_key: str,
    actor_id: str | None,
    user_role: str,
    per_minute_limit: int,
    window_seconds: int,
    now: datetime,
) -> dict[str, Any] | None:
    """Atomically reserve one slot inside the actor's rolling 60-second UTC window."""
    period_key = "rolling_60s"
    _seed_usage_doc_idempotent(
        collection,
        scope="minute",
        actor_key=actor_key,
        period_key=period_key,
        actor_id=actor_id,
        user_role=user_role,
        now=now,
        window_start=now,
        expires_at=now,
    )

    new_expires_at = now + timedelta(seconds=window_seconds)
    reset_doc = collection.find_one_and_update(
        {
            "scope": "minute",
            "actor_key": actor_key,
            "period_key": period_key,
            "expires_at": {"$lte": now},
        },
        {
            "$set": {
                "request_count": 1,
                "window_start": now,
                "expires_at": new_expires_at,
                "updated_at": now,
                "user_role": user_role,
                "actor_id": actor_id,
            }
        },
        return_document=ReturnDocument.AFTER,
    )
    if reset_doc is not None:
        return reset_doc

    inc_doc = collection.find_one_and_update(
        {
            "scope": "minute",
            "actor_key": actor_key,
            "period_key": period_key,
            "expires_at": {"$gt": now},
            "request_count": {"$lt": per_minute_limit},
        },
        {"$inc": {"request_count": 1}, "$set": {"updated_at": now}},
        return_document=ReturnDocument.AFTER,
    )
    return inc_doc


def consume_chat_quota(
    database: Database,
    actor: Mapping[str, Any],
    *,
    limits: Mapping[str, Any] | None = None,
    app_config: Any = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """
    Atomically verify and increment both daily and per-minute quotas in MongoDB.

    Rolls back earlier increments cleanly if any quota check rejects.
    """
    ensure_ai_collections(database)
    resolved_limits = (
        dict(limits)
        if limits is not None
        else get_effective_ai_limits(database, app_config=app_config)
    )
    now_utc = now or ai_utc_now()
    date_key, month_key, next_midnight = _utc_periods(now_utc)
    seconds_until_reset = max(1, int((next_midnight - now_utc).total_seconds()))

    user_role = str(actor["role"])
    actor_id = actor.get("actor_id")
    actor_keys = tuple(actor["actor_keys"])
    daily_limit = _daily_limit_for_role(user_role, resolved_limits)
    per_minute_limit = int(resolved_limits["per_minute_limit"])
    window_seconds = int(resolved_limits["rate_window_seconds"])

    if not resolved_limits.get("global_enabled", True):
        raise AiAccessDeniedError(
            "SMSI AI Assistant is currently disabled by administrator settings.",
            reason_code="global_disabled",
        )
    if actor_id and actor_id in set(resolved_limits.get("suspended_user_ids") or []):
        raise AiAccessDeniedError(
            "AI access for this account has been suspended by an administrator.",
            reason_code="user_suspended",
        )
    if user_role == "guest" and not resolved_limits.get("guest_enabled", True):
        raise AiAccessDeniedError(
            "Guest access to SMSI AI Assistant is currently disabled. Please log in.",
            reason_code="guest_disabled",
        )
    if user_role == "member" and not resolved_limits.get("registered_enabled", True):
        raise AiAccessDeniedError(
            "Member access to SMSI AI Assistant is temporarily disabled.",
            reason_code="member_disabled",
        )

    col = database[AI_USAGE_COLLECTION]
    reserved_daily: list[str] = []
    reserved_minute: list[str] = []

    try:
        daily_counts: list[int] = []
        for key in actor_keys:
            if daily_limit <= 0:
                raise AiRateLimitExceededError(
                    "Daily AI chat limit reached. Please try again after 00:00 UTC.",
                    limit_scope="daily",
                    retry_after_seconds=seconds_until_reset,
                    quota=get_actor_quota_status(database, actor, limits=resolved_limits, now=now_utc),
                )
            _seed_usage_doc_idempotent(
                col,
                scope="daily",
                actor_key=key,
                period_key=date_key,
                actor_id=actor_id,
                user_role=user_role,
                now=now_utc,
            )
            updated = col.find_one_and_update(
                {
                    "scope": "daily",
                    "actor_key": key,
                    "period_key": date_key,
                    "request_count": {"$lt": daily_limit},
                },
                {"$inc": {"request_count": 1}, "$set": {"updated_at": now_utc}},
                return_document=ReturnDocument.AFTER,
            )
            if updated is None:
                raise AiRateLimitExceededError(
                    f"Daily limit of {daily_limit} AI requests reached for today. Resets at {next_midnight.strftime('%H:%M UTC')}.",
                    limit_scope="daily",
                    retry_after_seconds=seconds_until_reset,
                    quota={
                        "role": user_role,
                        "daily_limit": daily_limit,
                        "used_today": daily_limit,
                        "remaining_today": 0,
                        "per_minute_limit": per_minute_limit,
                        "date_utc": date_key,
                        "month_utc": month_key,
                        "quota_reset_utc": next_midnight.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "seconds_until_reset": seconds_until_reset,
                    },
                )
            reserved_daily.append(key)
            daily_counts.append(int(updated.get("request_count", 0) or 0))

        for key in actor_keys:
            minute_doc = _reserve_minute_slot(
                col,
                actor_key=key,
                actor_id=actor_id,
                user_role=user_role,
                per_minute_limit=per_minute_limit,
                window_seconds=window_seconds,
                now=now_utc,
            )
            if minute_doc is None:
                for r_key in reserved_daily:
                    _release_usage_slot(col, scope="daily", actor_key=r_key, period_key=date_key, now=now_utc)
                reserved_daily.clear()
                for m_key in reserved_minute:
                    _release_usage_slot(col, scope="minute", actor_key=m_key, period_key="rolling_60s", now=now_utc)
                reserved_minute.clear()

                existing_win = col.find_one({"scope": "minute", "actor_key": key, "period_key": "rolling_60s"})
                exp = existing_win.get("expires_at") if existing_win else None
                if isinstance(exp, datetime):
                    exp_utc = (
                        exp.replace(tzinfo=timezone.utc)
                        if exp.tzinfo is None
                        else exp.astimezone(timezone.utc)
                    )
                    retry_s = max(1, int((exp_utc - now_utc).total_seconds()))
                else:
                    retry_s = window_seconds
                current_quota = get_actor_quota_status(database, actor, limits=resolved_limits, now=now_utc)
                raise AiRateLimitExceededError(
                    f"Too many chat requests. Maximum {per_minute_limit} requests per minute allowed.",
                    limit_scope="minute",
                    retry_after_seconds=retry_s,
                    quota=current_quota,
                )
            reserved_minute.append(key)

        used_today = max(daily_counts) if daily_counts else 0
        remaining_today = max(0, daily_limit - used_today)
        return {
            "role": user_role,
            "daily_limit": daily_limit,
            "used_today": used_today,
            "remaining_today": remaining_today,
            "per_minute_limit": per_minute_limit,
            "date_utc": date_key,
            "month_utc": month_key,
            "quota_reset_utc": next_midnight.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "seconds_until_reset": seconds_until_reset,
            "_reserved_at_utc": now_utc,
            "_reserved_daily_keys": tuple(reserved_daily),
        }
    except AiRateLimitExceededError:
        for r_key in reserved_daily:
            _release_usage_slot(col, scope="daily", actor_key=r_key, period_key=date_key, now=now_utc)
        for m_key in reserved_minute:
            _release_usage_slot(col, scope="minute", actor_key=m_key, period_key="rolling_60s", now=now_utc)
        raise


def refund_daily_quota_reservation(
    database: Database,
    reservation: Mapping[str, Any] | None,
    *,
    now: datetime | None = None,
) -> None:
    """Refund daily reservation slots when local assistant generation fails."""
    if not reservation:
        return
    date_key = str(reservation.get("date_utc") or "")
    keys = reservation.get("_reserved_daily_keys") or ()
    if not date_key or not keys:
        return
    now_utc = now or ai_utc_now()
    col = database[AI_USAGE_COLLECTION]
    for key in keys:
        _release_usage_slot(col, scope="daily", actor_key=str(key), period_key=date_key, now=now_utc)


def record_ai_usage_and_log(
    database: Database,
    *,
    actor: Mapping[str, Any],
    model_name: str,
    status: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    thought_tokens: int | None = None,
    total_tokens: int | None = None,
    usage_status: str | None = None,
    error_category: str | None = None,
    latency_ms: float | None = None,
    app_config: Any = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """
    Record an ai_logs UTC event and atomically aggregate daily + monthly usage/cost.

    Aggregates tokens, estimated costs, and outcome counters strictly once per request under
    actor["primary_actor_key"], gracefully preserving Phase 2 compatibility under legacy schemas.
    """
    ensure_ai_collections(database)
    now_utc = now or ai_utc_now()
    date_key, month_key, _ = _utc_periods(now_utc)
    retention_days = _cfg_int(
        app_config, "AI_LOG_RETENTION_DAYS", DEFAULT_LOG_RETENTION_DAYS, minimum=30, maximum=3650
    )

    clean_status = str(status or "").strip().lower()
    if clean_status == "success":
        eff_in = input_tokens
        eff_out = output_tokens
        eff_th = thought_tokens
        eff_tot = total_tokens
        if eff_tot is None and eff_in is not None and eff_out is not None:
            eff_tot = eff_in + eff_out
        eff_usage_status = usage_status or (
            "reported"
            if (eff_in is not None and eff_out is not None)
            else ("partial" if (eff_in is not None or eff_out is not None or eff_tot is not None) else "unavailable")
        )
    else:
        eff_in = 0 if input_tokens is None else max(0, int(input_tokens))
        eff_out = 0 if output_tokens is None else max(0, int(output_tokens))
        eff_th = 0 if thought_tokens is None else max(0, int(thought_tokens))
        eff_tot = 0 if total_tokens is None else max(0, int(total_tokens))
        eff_usage_status = usage_status or "not_applicable"

    cost_details = calculate_estimated_cost_details(
        model_name=model_name,
        input_tokens=eff_in if eff_usage_status == "reported" else (0 if eff_usage_status == "not_applicable" else None),
        output_tokens=eff_out if eff_usage_status == "reported" else (0 if eff_usage_status == "not_applicable" else None),
        database=database,
        app_config=app_config,
    )

    primary_key = str(actor["primary_actor_key"])
    user_role = str(actor["role"])
    actor_id = actor.get("actor_id")

    log_doc = build_ai_log_document(
        actor_key=primary_key,
        user_id=actor_id,
        user_role=user_role,
        model_name=model_name,
        status=clean_status,
        input_tokens=eff_in,
        output_tokens=eff_out,
        thought_tokens=eff_th,
        total_tokens=eff_tot,
        usage_status=eff_usage_status,
        estimated_cost_usd=cost_details["estimated_cost_usd"],
        cost_status=cost_details["cost_status"],
        error_category=error_category,
        latency_ms=latency_ms,
        timestamp=now_utc,
        retention_days=retention_days,
    )
    database[AI_LOGS_COLLECTION].insert_one(log_doc)

    status_field_map = {
        "success": "success_count",
        "failed": "failed_count",
        "rate_limited": "rate_limited_count",
        "disabled": "disabled_count",
        "suspended": "suspended_count",
    }
    status_counter_field = status_field_map.get(log_doc["status"])

    usage_col = database[AI_USAGE_COLLECTION]
    for scope_name, period_key in (("daily", date_key), ("monthly", month_key)):
        _seed_usage_doc_idempotent(
            usage_col,
            scope=scope_name,
            actor_key=primary_key,
            period_key=period_key,
            actor_id=actor_id,
            user_role=user_role,
            now=now_utc,
        )

        base_inc: dict[str, Any] = {
            "input_tokens": int(eff_in or 0) if eff_usage_status in ("reported", "not_applicable") else 0,
            "output_tokens": int(eff_out or 0) if eff_usage_status in ("reported", "not_applicable") else 0,
            "total_tokens": int(eff_tot or 0) if eff_usage_status in ("reported", "not_applicable") else 0,
            "estimated_cost_usd": float(cost_details["estimated_cost_usd"] or 0.0),
        }
        if scope_name == "monthly" and log_doc["status"] == "success":
            base_inc["request_count"] = 1

        ext_inc = dict(base_inc)
        if status_counter_field:
            ext_inc[status_counter_field] = 1
        if eff_th:
            ext_inc["thought_tokens"] = int(eff_th)
        if eff_usage_status in ("unavailable", "partial"):
            ext_inc["unknown_usage_count"] = 1
        if cost_details["cost_status"] in ("unknown_model", "unknown_usage"):
            ext_inc["unknown_cost_count"] = 1

        try:
            usage_col.find_one_and_update(
                {"scope": scope_name, "actor_key": primary_key, "period_key": period_key},
                {"$inc": ext_inc, "$set": {"updated_at": now_utc}},
                return_document=ReturnDocument.AFTER,
            )
        except WriteError as exc:
            if not _is_schema_validation_write_error(exc):
                raise
            usage_col.find_one_and_update(
                {"scope": scope_name, "actor_key": primary_key, "period_key": period_key},
                {"$inc": base_inc, "$set": {"updated_at": now_utc}},
                return_document=ReturnDocument.AFTER,
            )

    return {
        "status": log_doc["status"],
        "date_utc": date_key,
        "month_utc": month_key,
        "model_name": log_doc["model_name"],
        "input_tokens": log_doc["input_tokens"],
        "output_tokens": log_doc["output_tokens"],
        "thought_tokens": log_doc["thought_tokens"],
        "total_tokens": log_doc["total_tokens"],
        "usage_status": log_doc["usage_status"],
        "estimated_cost_usd": log_doc["estimated_cost_usd"],
        "cost_status": log_doc["cost_status"],
        "cost_is_estimated": True,
    }


def get_ai_usage_analytics(
    database: Database,
    *,
    date_utc: str | None = None,
    month_utc: str | None = None,
    recent_limit: int = 25,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Summarize daily and monthly AI requests, token counts, estimated costs, and recent issues."""
    now_utc = now or ai_utc_now()
    default_date, default_month, _ = _utc_periods(now_utc)
    target_date = (date_utc or default_date).strip()
    target_month = (month_utc or default_month).strip()

    usage_col = database[AI_USAGE_COLLECTION]
    logs_col = database[AI_LOGS_COLLECTION]

    def _summarize_scope(scope_name: str, period_key: str) -> dict[str, Any]:
        docs = list(usage_col.find({"scope": scope_name, "period_key": period_key}))
        totals = {
            "period_key": period_key,
            "success_requests": 0,
            "failed_requests": 0,
            "rate_limited_requests": 0,
            "disabled_requests": 0,
            "suspended_requests": 0,
            "unknown_usage_requests": 0,
            "unknown_cost_requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "thought_tokens": 0,
            "total_tokens": 0,
            "estimated_cost_usd": 0.0,
            "cost_is_estimated": True,
            "unique_actors": 0,
        }
        seen_actors: set[str] = set()
        for doc in docs:
            akey = str(doc.get("actor_key") or "")
            if scope_name == "monthly" or not akey.startswith("guest_ip:"):
                seen_actors.add(akey)
            totals["success_requests"] += int(doc.get("success_count", 0) or 0)
            totals["failed_requests"] += int(doc.get("failed_count", 0) or 0)
            totals["rate_limited_requests"] += int(doc.get("rate_limited_count", 0) or 0)
            totals["disabled_requests"] += int(doc.get("disabled_count", 0) or 0)
            totals["suspended_requests"] += int(doc.get("suspended_count", 0) or 0)
            totals["unknown_usage_requests"] += int(doc.get("unknown_usage_count", 0) or 0)
            totals["unknown_cost_requests"] += int(doc.get("unknown_cost_count", 0) or 0)
            totals["input_tokens"] += int(doc.get("input_tokens", 0) or 0)
            totals["output_tokens"] += int(doc.get("output_tokens", 0) or 0)
            totals["thought_tokens"] += int(doc.get("thought_tokens", 0) or 0)
            totals["total_tokens"] += int(doc.get("total_tokens", 0) or 0)
            totals["estimated_cost_usd"] += float(doc.get("estimated_cost_usd", 0.0) or 0.0)
        totals["estimated_cost_usd"] = round(totals["estimated_cost_usd"], 8)
        totals["unique_actors"] = len(seen_actors)
        return totals

    daily_summary = _summarize_scope("daily", target_date)
    monthly_summary = _summarize_scope("monthly", target_month)

    recent_issues_cursor = (
        logs_col.find(
            {"status": {"$in": ["failed", "rate_limited", "disabled", "suspended"]}},
            {
                "_id": 0,
                "actor_key": 1,
                "user_id": 1,
                "user_role": 1,
                "timestamp": 1,
                "model_name": 1,
                "status": 1,
                "usage_status": 1,
                "cost_status": 1,
                "error_category": 1,
                "latency_ms": 1,
            },
        )
        .sort([("timestamp", DESCENDING)])
        .limit(max(1, min(100, int(recent_limit))))
    )
    recent_issues = list(recent_issues_cursor)

    return {
        "daily": daily_summary,
        "monthly": monthly_summary,
        "cost_is_estimated": True,
        "cost_note": "Estimated USD from configured per-1M-token rates; not official Google provider billing.",
        "recent_issues": recent_issues,
    }
