"""
routes/ai_chat.py - Flask Blueprint for SMSI Free Smart Waste Assistant endpoints.

Zero-Paid-API Mode:
- Public chatbot requests never call Gemini, OpenAI, or any external paid LLM API.
- Uses the local rule-based Smart Waste Assistant backed by verified SMSI knowledge.
- Preserves CSRF protection, atomic per-role quotas, suspensions, and $0.00 UTC telemetry.

Exposes:
- GET  /api/chat/session : Safe session/CSRF bootstrap + remaining daily quota status.
- GET  /api/chat/status  : Read-only chat quota & availability status endpoint.
- POST /api/chat         : CSRF-protected JSON endpoint with atomic quotas & UTC telemetry.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request, session
from pymongo.errors import PyMongoError

from db.connection import get_database
from services.ai_usage_service import (
    AiAccessDeniedError,
    AiRateLimitExceededError,
    consume_chat_quota,
    get_actor_quota_status,
    get_effective_ai_limits,
    record_ai_usage_and_log,
    refund_daily_quota_reservation,
    resolve_chat_actor,
)
from services.auth_service import (
    CsrfValidationError,
    get_or_create_csrf_token,
    validate_csrf_token,
)
from services.smart_assistant_service import (
    DEFAULT_MAX_HISTORY_TURNS,
    SMART_ASSISTANT_MODEL_ID,
    AssistantValidationError,
    generate_smart_assistant_reply,
    validate_assistant_history,
    validate_assistant_message,
)

logger = logging.getLogger(__name__)
ai_chat_bp = Blueprint("ai_chat", __name__)


@ai_chat_bp.after_request
def _apply_chat_security_headers(response):
    """Ensure every chatbot response (including errors) sets X-Content-Type-Options: nosniff."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    return response


def _utc_iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get_client_ip() -> str:
    return (request.remote_addr or "").strip() or "unknown"


def _resolved_ui_lang() -> str:
    supported = current_app.config.get("SUPPORTED_LANGUAGES") or {}
    default_lang = str(current_app.config.get("DEFAULT_LANGUAGE", "en") or "en")
    q_lang = request.args.get("lang", "").strip().lower()
    s_lang = str(session.get("lang", "")).strip().lower()
    if q_lang in supported:
        return q_lang
    if s_lang in supported:
        return s_lang
    return default_lang


def _record_usage_best_effort(db, **kwargs) -> None:
    try:
        record_ai_usage_and_log(db, **kwargs)
    except (PyMongoError, ValueError) as exc:
        logger.warning("AI telemetry write skipped (%s).", type(exc).__name__)


def _build_status_payload(*, include_csrf: bool, create_guest_id: bool) -> dict:
    csrf_token = get_or_create_csrf_token(session) if include_csrf else None

    try:
        db = get_database()
        limits = get_effective_ai_limits(db, app_config=current_app.config)
        actor = resolve_chat_actor(
            db,
            session,
            client_ip=_get_client_ip(),
            app_config=current_app.config,
            create_guest_id=create_guest_id,
        )
        quota = get_actor_quota_status(
            db,
            actor,
            limits=limits,
            app_config=current_app.config,
        )
        quota_available = True
    except (PyMongoError, ValueError):
        limits = get_effective_ai_limits(None, app_config=current_app.config)
        actor = resolve_chat_actor(
            None,
            session,
            client_ip=_get_client_ip(),
            app_config=current_app.config,
            create_guest_id=create_guest_id,
        )
        daily_fallback = (
            limits["admin_daily_limit"]
            if actor["role"] == "admin"
            else (limits["member_daily_limit"] if actor["role"] == "member" else limits["guest_daily_limit"])
        )
        quota = {
            "role": actor["role"],
            "daily_limit": daily_fallback,
            "used_today": 0,
            "remaining_today": daily_fallback,
            "per_minute_limit": limits["per_minute_limit"],
            "quota_reset_utc": None,
            "seconds_until_reset": None,
        }
        quota_available = False

    body = {
        "status": "ok",
        "configured": True,
        "enabled": bool(limits.get("global_enabled", True)),
        "mode": "free_rule_based",
        "paid_api_enabled": False,
        "model": SMART_ASSISTANT_MODEL_ID,
        "max_message_length": limits["max_message_length"],
        "max_output_tokens": limits["max_output_tokens"],
        "max_history_turns": DEFAULT_MAX_HISTORY_TURNS,
        "role": actor["role"],
        "is_authenticated": actor["is_authenticated"],
        "daily_limit": quota["daily_limit"],
        "used_today": quota["used_today"],
        "remaining_today": quota["remaining_today"],
        "per_minute_limit": quota["per_minute_limit"],
        "quota_reset_utc": quota.get("quota_reset_utc"),
        "quota_available": quota_available,
        "utc_timestamp": _utc_iso_now(),
    }
    if csrf_token is not None:
        body["csrf_token"] = csrf_token
    return body


@ai_chat_bp.get("/api/chat/session")
def chat_session():
    """Bootstrap per-session CSRF token, actor role, and remaining daily quota."""
    body = _build_status_payload(include_csrf=True, create_guest_id=True)
    resp = jsonify(body)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp, 200


@ai_chat_bp.get("/api/chat/status")
def chat_status():
    """Return remaining daily requests and non-secret chat status for the active actor."""
    body = _build_status_payload(include_csrf=False, create_guest_id=False)
    resp = jsonify(body)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp, 200


@ai_chat_bp.post("/api/chat")
def chat():
    """Validate CSRF, enforce atomic quotas, generate a local reply and record UTC usage."""
    submitted_csrf = request.headers.get("X-CSRF-Token")
    try:
        validate_csrf_token(session, submitted_csrf)
    except CsrfValidationError:
        return (
            jsonify(
                {
                    "status": "forbidden",
                    "error_code": "csrf_invalid",
                    "error": "Security token (CSRF) missing or invalid. Please refresh and try again.",
                }
            ),
            403,
        )

    if not request.is_json:
        return (
            jsonify(
                {
                    "status": "invalid",
                    "error": "Request content type must be application/json.",
                }
            ),
            415,
        )

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return (
            jsonify(
                {
                    "status": "invalid",
                    "error": "Request body must be a valid JSON object.",
                }
            ),
            400,
        )

    try:
        db = get_database()
        limits = get_effective_ai_limits(db, app_config=current_app.config)
        actor = resolve_chat_actor(
            db,
            session,
            client_ip=_get_client_ip(),
            app_config=current_app.config,
            create_guest_id=True,
        )
    except (PyMongoError, ValueError):
        return (
            jsonify(
                {
                    "status": "unavailable",
                    "error": "AI quota service is temporarily unavailable. Please try again later.",
                }
            ),
            503,
        )

    active_model = SMART_ASSISTANT_MODEL_ID
    try:
        validate_assistant_message(
            payload.get("message"),
            max_length=limits["max_message_length"],
        )
        validate_assistant_history(
            payload.get("history"),
            max_turns=DEFAULT_MAX_HISTORY_TURNS,
            max_message_length=limits["max_message_length"],
        )
    except AssistantValidationError as exc:
        return (
            jsonify(
                {
                    "status": "invalid",
                    "error": str(exc),
                    "max_message_length": limits["max_message_length"],
                }
            ),
            400,
        )

    try:
        reservation = consume_chat_quota(
            db,
            actor,
            limits=limits,
            app_config=current_app.config,
        )
    except AiAccessDeniedError as exc:
        log_status = "suspended" if exc.reason_code == "user_suspended" else "disabled"
        _record_usage_best_effort(
            db,
            actor=actor,
            model_name=active_model,
            status=log_status,
            error_category=exc.reason_code,
            app_config=current_app.config,
        )
        return jsonify({"status": "forbidden", "error_code": exc.reason_code, "error": str(exc)}), 403
    except AiRateLimitExceededError as exc:
        _record_usage_best_effort(
            db,
            actor=actor,
            model_name=active_model,
            status="rate_limited",
            error_category=f"rate_limit_{exc.limit_scope}",
            app_config=current_app.config,
        )
        resp = jsonify(
            {
                "status": "rate_limited",
                "limit_scope": exc.limit_scope,
                "error": str(exc),
                "retry_after_seconds": exc.retry_after_seconds,
                "daily_limit": exc.quota.get("daily_limit"),
                "used_today": exc.quota.get("used_today"),
                "remaining_today": exc.quota.get("remaining_today"),
                "per_minute_limit": exc.quota.get("per_minute_limit"),
                "quota_reset_utc": exc.quota.get("quota_reset_utc"),
            }
        )
        resp.headers["Retry-After"] = str(exc.retry_after_seconds)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        return resp, 429
    except (PyMongoError, ValueError):
        return (
            jsonify(
                {
                    "status": "unavailable",
                    "error": "AI quota service is temporarily unavailable. Please try again later.",
                }
            ),
            503,
        )

    request_ts = reservation.get("_reserved_at_utc")
    lang_code = _resolved_ui_lang()

    try:
        result = generate_smart_assistant_reply(
            message=payload.get("message"),
            history=payload.get("history"),
            language_code=lang_code,
            database=db,
            max_message_length=limits["max_message_length"],
            max_history_turns=DEFAULT_MAX_HISTORY_TURNS,
            app_config=current_app.config,
        )
    except AssistantValidationError as exc:
        refund_daily_quota_reservation(db, reservation, now=request_ts)
        _record_usage_best_effort(
            db,
            actor=actor,
            model_name=active_model,
            status="failed",
            error_category="validation_error",
            app_config=current_app.config,
            now=request_ts,
        )
        return (
            jsonify(
                {
                    "status": "invalid",
                    "error": str(exc),
                    "max_message_length": limits["max_message_length"],
                }
            ),
            400,
        )

    usage = result["usage"]
    _record_usage_best_effort(
        db,
        actor=actor,
        model_name=result["model"],
        status="success",
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        thought_tokens=usage.get("thought_tokens"),
        total_tokens=usage["total_tokens"],
        usage_status=usage.get("usage_status"),
        latency_ms=result["latency_ms"],
        app_config=current_app.config,
        now=request_ts,
    )

    resp = jsonify(
        {
            "status": "ok",
            "reply": result["reply"],
            "links": result["links"],
            "intent": result["intent"],
            "paid_api_used": False,
            "cost": result["cost"],
            "model": result["model"],
            "role": actor["role"],
            "usage": usage,
            "daily_limit": reservation["daily_limit"],
            "used_today": reservation["used_today"],
            "remaining_today": reservation["remaining_today"],
            "per_minute_limit": reservation["per_minute_limit"],
            "quota_reset_utc": reservation["quota_reset_utc"],
            "max_message_length": limits["max_message_length"],
            "grounding": result.get("grounding"),
            "latency_ms": result["latency_ms"],
            "utc_timestamp": _utc_iso_now(),
        }
    )
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp, 200
