"""
services/auth_service.py - Community user authentication, admin RBAC, CSRF, and
privacy-safe HMAC rate limiting for SMSI Community.

Security guarantees:
1. Passwords are hashed using Werkzeug scrypt/pbkdf2 and never stored or returned raw.
2. User emails remain strictly private in MongoDB ('email_lower') and are omitted
   from all public user serializers.
3. Guest identifiers and login/report rate-limit keys use HMAC-SHA256 digests keyed
   by SECRET_KEY so plaintext IP addresses are never saved in MongoDB.
4. Admin bootstrap reads configuration exclusively from environment variables with zero
   hardcoded credentials or default passwords.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import threading
import time
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from google.auth.transport import requests as google_auth_requests
from google.oauth2 import id_token as google_id_token
from pymongo import ReturnDocument
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from db.community_schemas import (
    COMMUNITY_AUTH_PROVIDERS,
    COMMUNITY_PASSWORD_RESETS_COLLECTION,
    COMMUNITY_PASSWORD_RESETS_INDEXES,
    COMMUNITY_PASSWORD_RESETS_VALIDATOR,
    COMMUNITY_RATE_LIMITS_COLLECTION,
    COMMUNITY_USERS_COLLECTION,
    EMAIL_REGEX,
    ISO_COUNTRY_CODE_REGEX,
    OAUTH_SUBJECT_MAX_LEN,
    USERNAME_REGEX,
    build_community_user_document,
    build_password_reset_document,
    clean_plain_text,
    coerce_object_id,
    utc_now,
)
from services.email_service import (
    get_email_configuration_status,
    send_oauth_only_guidance_email,
    send_password_reset_email,
)

CSRF_SESSION_KEY = "_community_csrf_token"
USER_SESSION_KEY = "community_user_id"
SESSION_AUTH_AT_KEY = "_community_session_auth_at"
GOOGLE_NONCE_SESSION_KEY = "_community_google_nonce"
PENDING_OAUTH_LINK_KEY = "_community_pending_oauth_identity"

GOOGLE_ISSUERS: tuple[str, ...] = ("accounts.google.com", "https://accounts.google.com")
_OAUTH_FLOW_TTL_SECONDS = 600
_PENDING_OAUTH_TTL_SECONDS = 900

# Precomputed dummy hash mitigates timing differences when verifying unknown emails.
_DUMMY_PASSWORD_HASH = generate_password_hash("Dummy!Timing#Mitigation99")
_WERKZEUG_HASH_PREFIX_RE = re.compile(r"^(?:scrypt|pbkdf2:sha256|pbkdf2:sha512):[^\s]+$")


class AuthError(Exception):
    """Base error for Community authentication and authorization failures."""


class AuthValidationError(AuthError):
    """Raised when registration, login, or bootstrap input fails validation."""


class InvalidResetTokenError(AuthValidationError):
    """Raised when a password reset token is malformed, expired, used, or invalidated."""


class AuthenticationFailedError(AuthError):
    """Raised when credentials are invalid or the account is suspended."""


class AuthorizationError(AuthError):
    """Raised when an anonymous or non-admin user attempts a restricted action."""


class RateLimitExceededError(AuthError):
    """Raised when privacy-safe rate limits reject excessive requests."""


class CsrfValidationError(AuthError):
    """Raised when a Community state-changing request lacks a valid CSRF token."""


def _cfg_get(app_config: Any, key: str, default: Any = "") -> Any:
    if app_config is None:
        return getattr(Config, key, default)
    if isinstance(app_config, Mapping):
        val = app_config.get(key, default)
    else:
        val = getattr(app_config, key, default)
    return default if val is None else val


def _cfg_int(app_config: Any, key: str, default: int) -> int:
    try:
        return int(_cfg_get(app_config, key, default))
    except (TypeError, ValueError):
        return default


def _is_placeholder_secret(value: str) -> bool:
    cleaned = (value or "").strip().lower()
    if not cleaned:
        return True
    if "<" in cleaned and ">" in cleaned:
        return True
    return cleaned.startswith(
        ("replace-with-", "your-", "example-", "changeme", "paste-")
    )


def hash_client_identifier(
    raw_identifier: str | None,
    action: str,
    secret_key: str | None = None,
) -> str:
    """
    Derive an irreversible 64-char hex HMAC-SHA256 digest for rate limits and guest
    reports so raw visitor IP addresses are never stored in MongoDB or logs.
    """
    clean_action = re.sub(r"[^a-z0-9_:-]", "", (action or "default").strip().lower())
    if len(clean_action) < 2:
        clean_action = "default"
    clean_ident = (raw_identifier or "").strip() or "unknown"

    effective_secret = (
        secret_key
        or os.environ.get("SECRET_KEY", "").strip()
        or Config.SECRET_KEY
        or Config.DEV_FALLBACK_SECRET
    )
    digest = hmac.new(
        effective_secret.encode("utf-8"),
        f"{clean_action}:{clean_ident}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return digest


def check_and_increment_rate_limit(
    database: Database,
    *,
    action: str,
    raw_identifier: str | None,
    max_attempts: int,
    window_seconds: int,
    secret_key: str | None = None,
) -> str:
    """
    Enforce a MongoDB-backed rate limit keyed by an HMAC-SHA256 hash.

    Returns the 64-char hashed key so callers never need to handle raw identifiers.
    Raises RateLimitExceededError when the active window reaches max_attempts.
    """
    clean_action = (action or "").strip().lower()
    if not clean_action or len(clean_action) < 2:
        raise AuthValidationError("Invalid rate limit action name.")

    key_hash = hash_client_identifier(raw_identifier, clean_action, secret_key=secret_key)
    collection = database[COMMUNITY_RATE_LIMITS_COLLECTION]
    now = utc_now()
    expires_at = now + timedelta(seconds=max(60, int(window_seconds)))
    cap = max(1, int(max_attempts))

    existing = collection.find_one({"action": clean_action, "key_hash": key_hash})
    if existing is None:
        try:
            collection.insert_one(
                {
                    "action": clean_action,
                    "key_hash": key_hash,
                    "count": 1,
                    "window_start": now,
                    "expires_at": expires_at,
                }
            )
            return key_hash
        except DuplicateKeyError:
            existing = collection.find_one({"action": clean_action, "key_hash": key_hash})

    if existing is not None and existing["expires_at"] <= now:
        collection.update_one(
            {
                "action": clean_action,
                "key_hash": key_hash,
                "expires_at": {"$lte": now},
            },
            {
                "$set": {
                    "count": 1,
                    "window_start": now,
                    "expires_at": expires_at,
                }
            },
        )
        return key_hash

    if existing is not None and int(existing.get("count", 0)) >= cap:
        raise RateLimitExceededError(
            "Too many requests detected. Please wait before trying again."
        )

    result = collection.update_one(
        {
            "action": clean_action,
            "key_hash": key_hash,
            "expires_at": {"$gt": now},
            "count": {"$lt": cap},
        },
        {"$inc": {"count": 1}},
    )
    if getattr(result, "modified_count", 0) == 0:
        raise RateLimitExceededError(
            "Too many requests detected. Please wait before trying again."
        )

    return key_hash


def reset_rate_limit(
    database: Database,
    *,
    action: str,
    raw_identifier: str | None,
    secret_key: str | None = None,
) -> None:
    """Clear a rate-limit bucket (e.g., after a valid login succeeds)."""
    clean_action = (action or "").strip().lower()
    key_hash = hash_client_identifier(raw_identifier, clean_action, secret_key=secret_key)
    database[COMMUNITY_RATE_LIMITS_COLLECTION].delete_one(
        {"action": clean_action, "key_hash": key_hash}
    )


def validate_password_strength(password: Any, *, min_length: int = 8) -> str:
    """Validate password strength without logging or exposing the raw password."""
    if not isinstance(password, str):
        raise AuthValidationError("Password must be text.")
    if len(password) < min_length or len(password) > 128:
        raise AuthValidationError(
            f"Password must be between {min_length} and 128 characters."
        )
    if password.strip() != password and not password.strip():
        raise AuthValidationError("Password cannot be blank.")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise AuthValidationError(
            "Password must contain at least one letter and one number."
        )
    if _is_placeholder_secret(password):
        raise AuthValidationError("Password cannot be a placeholder value.")
    return password


def serialize_public_user(user_doc: Mapping[str, Any]) -> dict[str, Any]:
    """
    Serialize user fields safe for templates and APIs.
    Strictly omits 'email_lower', 'password_hash', and provider subject IDs so private identity fields never leak.
    """
    raw_providers = user_doc.get("auth_providers")
    if isinstance(raw_providers, (list, tuple, set)):
        providers = [str(p) for p in raw_providers if str(p) in COMMUNITY_AUTH_PROVIDERS]
    else:
        providers = ["password"] if user_doc.get("password_hash") else []
    if not providers:
        providers = ["password"]

    return {
        "id": str(user_doc["_id"]),
        "username": user_doc["username"],
        "role": user_doc["role"],
        "status": user_doc["status"],
        "country_code": user_doc.get("country_code"),
        "auth_providers": providers,
        "has_password": bool(user_doc.get("password_hash")),
        "created_at": user_doc["created_at"],
    }


def register_community_user(
    database: Database,
    *,
    username: str,
    email: str,
    password: str,
    country_code: str | None = None,
) -> dict[str, Any]:
    """
    Register a standard Community member with unique private email and public username.
    Always forces role='member' regardless of caller input.
    """
    validated_password = validate_password_strength(password, min_length=8)
    password_hash = generate_password_hash(validated_password, method="scrypt")

    try:
        user_doc = build_community_user_document(
            {
                "username": username,
                "email": email,
                "password_hash": password_hash,
                "role": "member",
                "status": "active",
                "country_code": country_code,
            }
        )
    except ValueError as exc:
        raise AuthValidationError(str(exc)) from exc

    users_col = database[COMMUNITY_USERS_COLLECTION]
    if users_col.find_one({"email_lower": user_doc["email_lower"]}, {"_id": 1}):
        raise AuthValidationError("An account with this email already exists.")
    if users_col.find_one({"username_lower": user_doc["username_lower"]}, {"_id": 1}):
        raise AuthValidationError("This username is already taken.")

    try:
        result = users_col.insert_one(user_doc)
    except DuplicateKeyError as exc:
        raise AuthValidationError(
            "An account with that email or username already exists."
        ) from exc

    user_doc["_id"] = result.inserted_id
    return serialize_public_user(user_doc)


def authenticate_community_user(
    database: Database,
    *,
    email: str,
    password: str,
    client_ip: str | None = None,
    app_config: Any = None,
) -> dict[str, Any]:
    """
    Authenticate an existing active user via private email + password.
    Applies HMAC-hashed login rate limiting without storing plaintext IPs.
    """
    secret_key = str(_cfg_get(app_config, "SECRET_KEY", Config.SECRET_KEY))
    max_attempts = _cfg_int(app_config, "COMMUNITY_LOGIN_MAX_ATTEMPTS", 5)
    window_seconds = _cfg_int(app_config, "COMMUNITY_LOGIN_WINDOW_SECONDS", 900)

    clean_email = (email or "").strip().lower() if isinstance(email, str) else ""
    rate_ident = f"{clean_email or 'anon'}:{client_ip or 'unknown'}"
    check_and_increment_rate_limit(
        database,
        action="community_login",
        raw_identifier=rate_ident,
        max_attempts=max_attempts,
        window_seconds=window_seconds,
        secret_key=secret_key,
    )

    if not clean_email or not isinstance(password, str) or not password:
        check_password_hash(_DUMMY_PASSWORD_HASH, "invalid")
        raise AuthenticationFailedError("Invalid email or password.")

    users_col = database[COMMUNITY_USERS_COLLECTION]
    user_doc = users_col.find_one({"email_lower": clean_email})
    if user_doc is None:
        check_password_hash(_DUMMY_PASSWORD_HASH, password)
        raise AuthenticationFailedError("Invalid email or password.")

    stored_hash = user_doc.get("password_hash")
    if not stored_hash or not isinstance(stored_hash, str):
        check_password_hash(_DUMMY_PASSWORD_HASH, password)
        raise AuthenticationFailedError("Invalid email or password.")

    if not check_password_hash(stored_hash, password):
        raise AuthenticationFailedError("Invalid email or password.")

    if user_doc.get("status") != "active":
        raise AuthenticationFailedError("This account is currently suspended.")

    reset_rate_limit(
        database,
        action="community_login",
        raw_identifier=rate_ident,
        secret_key=secret_key,
    )
    return serialize_public_user(user_doc)


def get_current_community_user(
    database: Database,
    session_obj: Mapping[str, Any],
) -> dict[str, Any] | None:
    """Resolve active logged-in Community user from Flask session, or return None."""
    raw_user_id = session_obj.get(USER_SESSION_KEY)
    if not raw_user_id:
        return None
    try:
        user_oid = coerce_object_id(raw_user_id, USER_SESSION_KEY)
    except ValueError:
        return None

    user_doc = database[COMMUNITY_USERS_COLLECTION].find_one(
        {"_id": user_oid},
        {"email_lower": 0, "password_hash": 0},
    )
    if not user_doc or user_doc.get("status") != "active":
        return None

    raw_auth_at = session_obj.get(SESSION_AUTH_AT_KEY)
    user_updated_at = _as_utc_datetime(user_doc.get("updated_at"))
    if isinstance(raw_auth_at, str) and raw_auth_at and user_updated_at is not None:
        try:
            session_auth_at = _as_utc_datetime(datetime.fromisoformat(raw_auth_at))
        except ValueError:
            return None
        if session_auth_at is None or session_auth_at < user_updated_at:
            return None

    return serialize_public_user(user_doc)


def require_community_member(
    database: Database,
    session_obj: Mapping[str, Any],
) -> dict[str, Any]:
    """Ensure the request has an active authenticated Community user."""
    user = get_current_community_user(database, session_obj)
    if user is None:
        raise AuthorizationError("Please log in to participate in SMSI Community.")
    return user


def require_community_admin(
    database: Database,
    session_obj: Mapping[str, Any],
) -> dict[str, Any]:
    """Ensure the request belongs to an active authenticated Community admin."""
    user = get_current_community_user(database, session_obj)
    if user is None:
        raise AuthorizationError("Administrator authentication is required.")
    if user.get("role") != "admin":
        raise AuthorizationError("Administrator privileges are required.")
    return user


def bootstrap_community_admin(
    database: Database,
    *,
    app_config: Any = None,
    allow_unconfigured: bool = False,
    sync_password_hash: bool = False,
) -> dict[str, Any]:
    """
    Idempotently provision or verify the initial Community admin using environment
    variables only (COMMUNITY_ADMIN_EMAIL, COMMUNITY_ADMIN_USERNAME, and
    COMMUNITY_ADMIN_PASSWORD_HASH or strong COMMUNITY_ADMIN_PASSWORD).

    Never hardcodes fallback credentials and never returns secrets or raw emails.
    """
    email_raw = str(_cfg_get(app_config, "COMMUNITY_ADMIN_EMAIL", "")).strip()
    username_raw = str(_cfg_get(app_config, "COMMUNITY_ADMIN_USERNAME", "")).strip()
    hash_raw = str(_cfg_get(app_config, "COMMUNITY_ADMIN_PASSWORD_HASH", "")).strip()
    plain_raw = str(_cfg_get(app_config, "COMMUNITY_ADMIN_PASSWORD", "")).strip()

    has_any_var = any((email_raw, username_raw, hash_raw, plain_raw))
    if not has_any_var or (
        allow_unconfigured and (not email_raw or not username_raw or (not hash_raw and not plain_raw))
    ):
        if allow_unconfigured:
            return {"status": "skipped_unconfigured"}

    if _is_placeholder_secret(email_raw) or _is_placeholder_secret(username_raw):
        raise AuthValidationError(
            "COMMUNITY_ADMIN_EMAIL and COMMUNITY_ADMIN_USERNAME must be configured with non-placeholder values."
        )

    if hash_raw and not _is_placeholder_secret(hash_raw):
        if not _WERKZEUG_HASH_PREFIX_RE.fullmatch(hash_raw) or len(hash_raw) < 24:
            raise AuthValidationError(
                "COMMUNITY_ADMIN_PASSWORD_HASH must be a valid Werkzeug scrypt or pbkdf2 password hash."
            )
        password_hash = hash_raw
    elif plain_raw and not _is_placeholder_secret(plain_raw):
        validate_password_strength(plain_raw, min_length=12)
        password_hash = generate_password_hash(plain_raw, method="scrypt")
    else:
        raise AuthValidationError(
            "Configure COMMUNITY_ADMIN_PASSWORD_HASH (or a 12+ char COMMUNITY_ADMIN_PASSWORD) in the environment."
        )

    try:
        candidate = build_community_user_document(
            {
                "username": username_raw,
                "email": email_raw,
                "password_hash": password_hash,
                "role": "admin",
                "status": "active",
            }
        )
    except ValueError as exc:
        raise AuthValidationError(str(exc)) from exc

    users_col = database[COMMUNITY_USERS_COLLECTION]
    existing = users_col.find_one({"email_lower": candidate["email_lower"]})
    if existing is None:
        if users_col.find_one({"username_lower": candidate["username_lower"]}, {"_id": 1}):
            raise AuthValidationError(
                "COMMUNITY_ADMIN_USERNAME conflicts with an existing non-matching user account."
            )
        users_col.insert_one(candidate)
        return {
            "status": "created",
            "username": candidate["username"],
            "role": "admin",
        }

    updates: dict[str, Any] = {}
    if existing.get("role") != "admin":
        updates["role"] = "admin"
    if existing.get("status") != "active":
        updates["status"] = "active"
    if sync_password_hash and existing.get("password_hash") != password_hash:
        updates["password_hash"] = password_hash

    if updates:
        updates["updated_at"] = utc_now()
        users_col.update_one({"_id": existing["_id"]}, {"$set": updates})
        return {
            "status": "updated_existing",
            "username": existing["username"],
            "role": "admin",
        }

    return {
        "status": "verified_existing",
        "username": existing["username"],
        "role": "admin",
    }


def get_or_create_csrf_token(session_obj: dict[str, Any]) -> str:
    """Return existing per-session CSRF token or generate a fresh one."""
    token = session_obj.get(CSRF_SESSION_KEY)
    if isinstance(token, str) and len(token) >= 32:
        return token
    token = secrets.token_urlsafe(32)
    session_obj[CSRF_SESSION_KEY] = token
    return token


def rotate_csrf_token(session_obj: dict[str, Any]) -> str:
    """Rotate session CSRF token cleanly on login or logout."""
    token = secrets.token_urlsafe(32)
    session_obj[CSRF_SESSION_KEY] = token
    return token


def validate_csrf_token(session_obj: Mapping[str, Any], submitted_token: Any) -> None:
    """Validate a submitted CSRF token using constant-time comparison."""
    expected = session_obj.get(CSRF_SESSION_KEY)
    if (
        not isinstance(expected, str)
        or not expected
        or not isinstance(submitted_token, str)
        or not submitted_token
        or not hmac.compare_digest(expected, submitted_token)
    ):
        raise CsrfValidationError("Invalid or missing security token (CSRF).")


def refresh_session_auth_timestamp(session_obj: dict[str, Any]) -> None:
    """Record current UTC auth timestamp cleanly in Flask's signed session."""
    session_obj[SESSION_AUTH_AT_KEY] = utc_now().isoformat()


def login_user_session(
    session_obj: dict[str, Any],
    user_summary: Mapping[str, Any],
    *,
    preserve_pending_oauth: bool = False,
) -> None:
    """Bind authenticated user ID to session while preserving non-auth language preference."""
    lang = session_obj.get("lang")
    pending = session_obj.get(PENDING_OAUTH_LINK_KEY) if preserve_pending_oauth else None
    session_obj.clear()
    if lang:
        session_obj["lang"] = lang
    if isinstance(pending, dict):
        session_obj[PENDING_OAUTH_LINK_KEY] = pending
    session_obj[USER_SESSION_KEY] = str(user_summary["id"])
    refresh_session_auth_timestamp(session_obj)
    rotate_csrf_token(session_obj)


def logout_user_session(session_obj: dict[str, Any]) -> None:
    """Remove Community authentication identity cleanly while preserving language setting."""
    lang = session_obj.get("lang")
    session_obj.clear()
    if lang:
        session_obj["lang"] = lang
    rotate_csrf_token(session_obj)


# ------------------------------------------------------------------------------
# OAUTH & EXPLICIT SOCIAL ACCOUNT LINKING
# ------------------------------------------------------------------------------
def get_oauth_provider_status(app_config: Any = None) -> dict[str, Any]:
    """
    Determine which Community identity providers are cleanly configured via env vars.
    Returns only public status flags (plus public Google client_id); never returns secrets.
    """
    google_client_id = str(_cfg_get(app_config, "GOOGLE_OAUTH_CLIENT_ID", "")).strip()
    google_enabled = bool(google_client_id) and not _is_placeholder_secret(google_client_id)

    meta_id = str(_cfg_get(app_config, "META_APP_ID", "")).strip()
    meta_secret = str(_cfg_get(app_config, "META_APP_SECRET", "")).strip()
    instagram_professional_enabled = (
        bool(meta_id and meta_secret)
        and not _is_placeholder_secret(meta_id)
        and not _is_placeholder_secret(meta_secret)
    )

    return {
        "google_enabled": google_enabled,
        "google_client_id": google_client_id if google_enabled else "",
        "instagram_professional_enabled": instagram_professional_enabled,
    }


def issue_google_oauth_nonce(session_obj: dict[str, Any]) -> str:
    """Issue or reuse an active short-lived session nonce for Google Identity Services."""
    now_ts = int(time.time())
    existing = session_obj.get(GOOGLE_NONCE_SESSION_KEY)
    if (
        isinstance(existing, dict)
        and isinstance(existing.get("nonce"), str)
        and len(existing["nonce"]) >= 24
        and int(existing.get("expires_at", 0)) > now_ts + 60
    ):
        return existing["nonce"]

    nonce = secrets.token_urlsafe(32)
    session_obj[GOOGLE_NONCE_SESSION_KEY] = {
        "nonce": nonce,
        "expires_at": now_ts + _OAUTH_FLOW_TTL_SECONDS,
    }
    return nonce


def consume_google_oauth_nonce(session_obj: dict[str, Any]) -> str:
    """Pop and validate the active session nonce (single-use against ID token replay)."""
    raw = session_obj.pop(GOOGLE_NONCE_SESSION_KEY, None)
    now_ts = int(time.time())
    if (
        not isinstance(raw, dict)
        or not isinstance(raw.get("nonce"), str)
        or int(raw.get("expires_at", 0)) <= now_ts
    ):
        raise AuthValidationError("Your Google sign-in session expired. Please try again.")
    return raw["nonce"]


def verify_google_id_token(
    credential: str,
    *,
    expected_nonce: str,
    app_config: Any = None,
    verifier_fn: Any = None,
) -> dict[str, Any]:
    """
    Verify a Google Identity Services ID token cryptographically on the backend.
    Validates signature, issuer, audience, expiry, single-use nonce, and email_verified.
    """
    status = get_oauth_provider_status(app_config)
    if not status["google_enabled"]:
        raise AuthValidationError("Google Sign-In is not configured on this server.")

    raw_token = (credential or "").strip() if isinstance(credential, str) else ""
    if not raw_token or len(raw_token) > 8192:
        raise AuthValidationError("Invalid Google authentication credential.")

    client_id = status["google_client_id"]
    verifier = verifier_fn or google_id_token.verify_oauth2_token
    try:
        claims = verifier(raw_token, google_auth_requests.Request(), client_id)
    except Exception as exc:
        raise AuthenticationFailedError("Could not verify Google authentication token.") from exc

    if not isinstance(claims, Mapping):
        raise AuthenticationFailedError("Invalid Google authentication payload.")

    if str(claims.get("iss") or "").strip() not in GOOGLE_ISSUERS:
        raise AuthenticationFailedError("Invalid Google token issuer.")
    if str(claims.get("aud") or "").strip() != client_id:
        raise AuthenticationFailedError("Invalid Google token audience.")

    now_ts = int(time.time())
    try:
        exp_ts = int(claims.get("exp") or 0)
    except (TypeError, ValueError) as exc:
        raise AuthenticationFailedError("Invalid Google token expiration.") from exc
    if exp_ts <= now_ts:
        raise AuthenticationFailedError("Google authentication token has expired.")

    token_nonce = claims.get("nonce")
    if (
        not isinstance(token_nonce, str)
        or not isinstance(expected_nonce, str)
        or not hmac.compare_digest(token_nonce, expected_nonce)
    ):
        raise AuthenticationFailedError("Invalid Google authentication nonce.")

    if claims.get("email_verified") is not True:
        raise AuthenticationFailedError(
            "A verified Google email address is required to continue."
        )

    sub = str(claims.get("sub") or "").strip()
    if not sub or len(sub) > OAUTH_SUBJECT_MAX_LEN:
        raise AuthenticationFailedError("Missing Google account subject identifier.")

    email_lower = str(claims.get("email") or "").strip().lower()
    if not email_lower or len(email_lower) > 254 or not re.fullmatch(EMAIL_REGEX, email_lower):
        raise AuthenticationFailedError("Google account did not return a valid verified email.")

    return {
        "provider": "google",
        "sub": sub,
        "email_lower": email_lower,
        "email_verified": True,
    }


def resolve_oauth_identity(
    database: Database,
    *,
    provider: str,
    sub: str,
    email_lower: str,
) -> dict[str, Any]:
    """
    Resolve a verified OAuth identity without permitting email-based account takeover:
    1. Match strictly by immutable provider subject ID ('google_sub').
    2. If subject unseen and email_lower exists: block admin auto-linking and require
       explicit authenticated ownership verification for existing member accounts.
    3. Otherwise return 'needs_username' for privacy-safe profile completion.
    """
    clean_provider = (provider or "").strip().lower()
    if clean_provider != "google":
        raise AuthValidationError("Unsupported social identity provider.")

    sub_field = f"{clean_provider}_sub"
    users_col = database[COMMUNITY_USERS_COLLECTION]

    linked_doc = users_col.find_one({sub_field: sub})
    if linked_doc is not None:
        if linked_doc.get("status") != "active":
            raise AuthenticationFailedError("This account is currently suspended.")
        return {
            "outcome": "authenticated",
            "user": serialize_public_user(linked_doc),
        }

    existing_email_doc = users_col.find_one({"email_lower": email_lower.lower()})
    if existing_email_doc is not None:
        if existing_email_doc.get("role") == "admin":
            raise AuthorizationError(
                "Administrator accounts cannot be linked to social logins."
            )
        return {
            "outcome": "link_requires_auth",
            "provider": clean_provider,
            "sub": sub,
            "email_lower": email_lower.lower(),
        }

    return {
        "outcome": "needs_username",
        "provider": clean_provider,
        "sub": sub,
        "email_lower": email_lower.lower(),
    }


def store_pending_oauth_identity(
    session_obj: dict[str, Any],
    *,
    provider: str,
    sub: str,
    email_lower: str,
    outcome: str,
    next_url: str = "/community",
) -> None:
    """Persist a verified temporary OAuth claim in signed server session memory."""
    session_obj[PENDING_OAUTH_LINK_KEY] = {
        "provider": provider,
        "sub": sub,
        "email_lower": email_lower.lower(),
        "outcome": outcome,
        "next_url": next_url,
        "expires_at": int(time.time()) + _PENDING_OAUTH_TTL_SECONDS,
    }


def get_pending_oauth_identity(
    session_obj: Mapping[str, Any],
    *,
    expected_outcome: str | None = None,
) -> dict[str, Any] | None:
    """Retrieve a non-expired verified OAuth claim from signed Flask session."""
    raw = session_obj.get(PENDING_OAUTH_LINK_KEY)
    if not isinstance(raw, dict):
        return None
    if int(raw.get("expires_at", 0)) <= int(time.time()):
        return None
    if expected_outcome and raw.get("outcome") != expected_outcome:
        return None
    if raw.get("provider") != "google":
        return None
    return dict(raw)


def clear_pending_oauth_identity(session_obj: dict[str, Any]) -> None:
    """Remove any pending OAuth onboarding or linking claim from session."""
    session_obj.pop(PENDING_OAUTH_LINK_KEY, None)


def complete_oauth_registration(
    database: Database,
    *,
    provider: str,
    sub: str,
    email_lower: str,
    username: str,
    country_code: str | None = None,
) -> dict[str, Any]:
    """Finalize a verified passwordless OAuth account after explicit public username selection."""
    clean_provider = (provider or "").strip().lower()
    if clean_provider != "google":
        raise AuthValidationError("Unsupported social identity provider.")

    sub_field = f"{clean_provider}_sub"
    users_col = database[COMMUNITY_USERS_COLLECTION]
    if users_col.find_one({sub_field: sub}, {"_id": 1}):
        raise AuthValidationError("This social identity is already registered.")
    if users_col.find_one({"email_lower": email_lower.lower()}, {"_id": 1}):
        raise AuthValidationError("An account with this email already exists.")

    try:
        user_doc = build_community_user_document(
            {
                "username": username,
                "email": email_lower.lower(),
                "password_hash": None,
                "auth_providers": [clean_provider],
                sub_field: sub,
                "email_verified": True,
                "role": "member",
                "status": "active",
                "country_code": country_code,
            }
        )
    except ValueError as exc:
        raise AuthValidationError(str(exc)) from exc

    if users_col.find_one({"username_lower": user_doc["username_lower"]}, {"_id": 1}):
        raise AuthValidationError("This username is already taken.")

    try:
        result = users_col.insert_one(user_doc)
    except DuplicateKeyError as exc:
        raise AuthValidationError("That account or username is already registered.") from exc

    user_doc["_id"] = result.inserted_id
    return serialize_public_user(user_doc)


def link_oauth_identity_to_member(
    database: Database,
    *,
    authenticated_user_id: str,
    provider: str,
    sub: str,
    provider_email_lower: str,
) -> dict[str, Any]:
    """
    Explicitly link a verified OAuth identity to an already-authenticated non-admin member.
    Enforces matching verified email ownership and forbids linking admin accounts.
    """
    clean_provider = (provider or "").strip().lower()
    if clean_provider != "google":
        raise AuthValidationError("Unsupported social identity provider.")

    user_oid = coerce_object_id(authenticated_user_id, "user_id")
    users_col = database[COMMUNITY_USERS_COLLECTION]
    user_doc = users_col.find_one({"_id": user_oid})
    if not user_doc or user_doc.get("status") != "active":
        raise AuthorizationError("An active authenticated account is required to link logins.")
    if user_doc.get("role") == "admin":
        raise AuthorizationError("Administrator accounts cannot be linked to social logins.")

    if user_doc["email_lower"] != provider_email_lower.strip().lower():
        raise AuthValidationError(
            "The authenticated account email must match the verified social account email."
        )

    sub_field = f"{clean_provider}_sub"
    existing_sub_owner = users_col.find_one(
        {sub_field: sub, "_id": {"$ne": user_oid}},
        {"_id": 1},
    )
    if existing_sub_owner is not None:
        raise AuthValidationError(
            "This social account is already linked to a different SMSI member."
        )

    current_providers = list(user_doc.get("auth_providers") or [])
    if not current_providers and user_doc.get("password_hash"):
        current_providers.append("password")
    if clean_provider not in current_providers:
        current_providers.append(clean_provider)

    users_col.update_one(
        {"_id": user_oid},
        {
            "$set": {
                sub_field: sub,
                "auth_providers": current_providers,
                "email_verified": True,
                "updated_at": utc_now(),
            }
        },
    )
    updated_doc = users_col.find_one({"_id": user_oid})
    return serialize_public_user(updated_doc)


_PASSWORD_RESET_COL_LOCK = threading.RLock()
_RESET_TOKEN_FORMAT_RE = re.compile(r"^[A-Za-z0-9_-]{32,128}$")


def _as_utc_datetime(value: Any) -> datetime | None:
    """Normalize naive or aware datetimes from MongoDB/test mocks to UTC-aware."""
    if not isinstance(value, datetime):
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def hash_password_reset_token(raw_token: str) -> str:
    """Return lowercase SHA-256 hex digest of a password reset token."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _next_monotonic_utc(prior_dt: Any) -> datetime:
    """Advance past prior_dt (and 1ms BSON date boundary) so post-reset timestamps invalidate old sessions."""
    now = utc_now()
    prior = _as_utc_datetime(prior_dt)
    if prior is None:
        return now
    deadline = time.monotonic() + 0.05
    while (
        now <= prior
        or now.strftime("%Y-%m-%dT%H:%M:%S.%f")[:23]
        <= prior.strftime("%Y-%m-%dT%H:%M:%S.%f")[:23]
    ) and time.monotonic() < deadline:
        time.sleep(0.002)
        now = utc_now()
    if now <= prior:
        return prior + timedelta(milliseconds=2)
    return now


def _is_valid_reset_token_format(raw_token: Any) -> bool:
    if not isinstance(raw_token, str):
        return False
    return bool(_RESET_TOKEN_FORMAT_RE.fullmatch(raw_token.strip()))


def _user_has_password_login(user_doc: Mapping[str, Any]) -> bool:
    stored = user_doc.get("password_hash")
    return isinstance(stored, str) and bool(stored.strip())


def _user_uses_google_oauth_only(user_doc: Mapping[str, Any]) -> bool:
    if _user_has_password_login(user_doc):
        return False
    providers = list(user_doc.get("auth_providers") or [])
    return "google" in providers


def ensure_password_reset_collection(database: Database) -> None:
    """
    Idempotently create community_password_resets with strict schema validation and TTL index.
    Never issues collMod on an existing collection so readWrite roles work safely.
    """
    from db.init_db import ensure_collection_with_validator, ensure_indexes

    with _PASSWORD_RESET_COL_LOCK:
        existing = set(database.list_collection_names())
        if COMMUNITY_PASSWORD_RESETS_COLLECTION not in existing:
            ensure_collection_with_validator(
                database,
                COMMUNITY_PASSWORD_RESETS_COLLECTION,
                COMMUNITY_PASSWORD_RESETS_VALIDATOR,
            )
            ensure_indexes(
                database[COMMUNITY_PASSWORD_RESETS_COLLECTION],
                COMMUNITY_PASSWORD_RESETS_INDEXES,
            )


def request_password_reset(
    database: Database,
    *,
    email: str,
    reset_url_builder: Callable[[str], str],
    login_url: str,
    lang: str = "en",
    client_ip: str | None = None,
    config: Any = None,
    smtp_factory: Callable[..., Any] | None = None,
) -> dict[str, bool]:
    """
    Process a password reset request safely without exposing account existence or role.

    - Checks email service configuration before user lookup (prevents unconfigured enumeration).
    - Applies privacy-safe HMAC rate limiting by client IP and normalized email.
    - For active password-enabled users (member or admin), stores only a SHA-256 hash of a
      256-bit random token with a 15-minute expiry, sends the reset link, and invalidates
      prior unused tokens only after email delivery succeeds.
    - For Google OAuth-only users without a password, generates zero reset tokens and sends
      sign-in guidance pointing to Continue with Google.
    - For unknown or inactive emails, returns the exact same {"accepted": True} result.
    """
    from services.email_service import EmailNotConfiguredError

    email_status = get_email_configuration_status(config)
    if not email_status["configured"]:
        raise EmailNotConfiguredError(
            "Password reset email delivery is not configured on the server."
        )

    secret_key = str(_cfg_get(config, "SECRET_KEY", Config.SECRET_KEY))
    max_attempts = _cfg_int(config, "PASSWORD_RESET_REQUEST_MAX_ATTEMPTS", 5)
    window_seconds = _cfg_int(config, "PASSWORD_RESET_WINDOW_SECONDS", 900)
    ttl_seconds = max(
        60, min(3600, _cfg_int(config, "PASSWORD_RESET_TOKEN_TTL_SECONDS", 900))
    )

    check_and_increment_rate_limit(
        database,
        action="community_pw_reset_ip",
        raw_identifier=client_ip or "unknown",
        max_attempts=max_attempts,
        window_seconds=window_seconds,
        secret_key=secret_key,
    )

    clean_email = email.strip().lower() if isinstance(email, str) else ""
    if (
        not clean_email
        or any(ch in clean_email for ch in ("\r", "\n", "\x00"))
        or not re.fullmatch(EMAIL_REGEX, clean_email)
    ):
        raise AuthValidationError("Please enter a valid email address.")

    check_and_increment_rate_limit(
        database,
        action="community_pw_reset_email",
        raw_identifier=clean_email,
        max_attempts=max_attempts,
        window_seconds=window_seconds,
        secret_key=secret_key,
    )

    ensure_password_reset_collection(database)
    users_col = database[COMMUNITY_USERS_COLLECTION]
    user_doc = users_col.find_one({"email_lower": clean_email})

    if not user_doc or user_doc.get("status") != "active":
        return {"accepted": True}

    resets_col = database[COMMUNITY_PASSWORD_RESETS_COLLECTION]

    if _user_uses_google_oauth_only(user_doc):
        # Never store reset tokens for Google OAuth-only accounts without a password.
        now = utc_now()
        resets_col.update_many(
            {
                "user_id": user_doc["_id"],
                "used_at": None,
                "invalidated_at": None,
            },
            {"$set": {"invalidated_at": now}},
        )
        send_oauth_only_guidance_email(
            to_email=clean_email,
            login_url=login_url,
            lang=lang,
            config=config,
            smtp_factory=smtp_factory,
        )
        return {"accepted": True}

    if not _user_has_password_login(user_doc):
        return {"accepted": True}

    now = utc_now()
    expires_at = now + timedelta(seconds=ttl_seconds)
    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_password_reset_token(raw_token)
    reset_url = reset_url_builder(raw_token)
    reset_doc = build_password_reset_document(
        user_id=user_doc["_id"],
        token_hash=token_hash,
        expires_at=expires_at,
        created_at=now,
    )
    inserted = resets_col.insert_one(reset_doc)

    try:
        send_password_reset_email(
            to_email=clean_email,
            reset_url=reset_url,
            expires_minutes=max(1, ttl_seconds // 60),
            lang=lang,
            config=config,
            smtp_factory=smtp_factory,
        )
    except Exception:
        # Invalidate undelivered token immediately so failed emails never leave dangling tokens.
        resets_col.update_one(
            {"_id": inserted.inserted_id, "used_at": None},
            {"$set": {"invalidated_at": utc_now()}},
        )
        raise

    # Single active link policy: invalidate older unused tokens once replacement email succeeded.
    resets_col.update_many(
        {
            "user_id": user_doc["_id"],
            "_id": {"$ne": inserted.inserted_id},
            "used_at": None,
            "invalidated_at": None,
        },
        {"$set": {"invalidated_at": utc_now()}},
    )
    return {"accepted": True}


def validate_password_reset_token(
    database: Database,
    *,
    raw_token: Any,
    client_ip: str | None = None,
    config: Any = None,
    consume_rate_limit: bool = True,
) -> dict[str, Any]:
    """
    Validate a password reset token without consuming it.
    Returns non-secret token metadata {'reset_id', 'user_id', 'expires_at'} when valid.
    """
    if consume_rate_limit:
        secret_key = str(_cfg_get(config, "SECRET_KEY", Config.SECRET_KEY))
        max_attempts = _cfg_int(config, "PASSWORD_RESET_VERIFY_MAX_ATTEMPTS", 10)
        window_seconds = _cfg_int(config, "PASSWORD_RESET_WINDOW_SECONDS", 900)
        check_and_increment_rate_limit(
            database,
            action="community_pw_reset_verify_ip",
            raw_identifier=client_ip or "unknown",
            max_attempts=max_attempts,
            window_seconds=window_seconds,
            secret_key=secret_key,
        )

    cleaned = raw_token.strip() if isinstance(raw_token, str) else ""
    if not _is_valid_reset_token_format(cleaned):
        raise InvalidResetTokenError("This password reset link is invalid or has expired.")

    ensure_password_reset_collection(database)
    token_hash = hash_password_reset_token(cleaned)
    reset_doc = database[COMMUNITY_PASSWORD_RESETS_COLLECTION].find_one(
        {"token_hash": token_hash}
    )
    if not reset_doc:
        raise InvalidResetTokenError("This password reset link is invalid or has expired.")
    if reset_doc.get("used_at") is not None or reset_doc.get("invalidated_at") is not None:
        raise InvalidResetTokenError("This password reset link has already been used or expired.")

    expires_at = _as_utc_datetime(reset_doc.get("expires_at"))
    if expires_at is None or expires_at <= utc_now():
        raise InvalidResetTokenError("This password reset link is invalid or has expired.")

    user_doc = database[COMMUNITY_USERS_COLLECTION].find_one({"_id": reset_doc["user_id"]})
    if (
        not user_doc
        or user_doc.get("status") != "active"
        or not _user_has_password_login(user_doc)
    ):
        raise InvalidResetTokenError("This password reset link is invalid or has expired.")

    return {
        "reset_id": reset_doc["_id"],
        "user_id": user_doc["_id"],
        "expires_at": expires_at,
    }


def reset_password_with_token(
    database: Database,
    *,
    raw_token: Any,
    new_password: str,
    confirm_password: str,
    client_ip: str | None = None,
    config: Any = None,
) -> dict[str, Any]:
    """
    Validate token and new password, atomically consume single-use token, update password_hash
    with Werkzeug scrypt without modifying role/status, and invalidate remaining user tokens.
    """
    secret_key = str(_cfg_get(config, "SECRET_KEY", Config.SECRET_KEY))
    max_attempts = _cfg_int(config, "PASSWORD_RESET_VERIFY_MAX_ATTEMPTS", 10)
    window_seconds = _cfg_int(config, "PASSWORD_RESET_WINDOW_SECONDS", 900)
    check_and_increment_rate_limit(
        database,
        action="community_pw_reset_verify_ip",
        raw_identifier=client_ip or "unknown",
        max_attempts=max_attempts,
        window_seconds=window_seconds,
        secret_key=secret_key,
    )

    verified = validate_password_reset_token(
        database,
        raw_token=raw_token,
        client_ip=client_ip,
        config=config,
        consume_rate_limit=False,
    )

    if not isinstance(new_password, str) or not isinstance(confirm_password, str):
        raise AuthValidationError("Password must be text.")
    if new_password != confirm_password:
        raise AuthValidationError("New password and confirmation password do not match.")

    validated_password = validate_password_strength(new_password, min_length=8)
    new_hash = generate_password_hash(validated_password, method="scrypt")

    resets_col = database[COMMUNITY_PASSWORD_RESETS_COLLECTION]
    now = utc_now()
    claimed = resets_col.find_one_and_update(
        {
            "_id": verified["reset_id"],
            "used_at": None,
            "invalidated_at": None,
            "expires_at": {"$gt": now},
        },
        {"$set": {"used_at": now}},
        return_document=ReturnDocument.BEFORE,
    )
    if not claimed:
        raise InvalidResetTokenError("This password reset link has already been used or expired.")

    users_col = database[COMMUNITY_USERS_COLLECTION]
    prior_doc = users_col.find_one(
        {"_id": verified["user_id"], "status": "active"},
        {"updated_at": 1},
    )
    if not prior_doc:
        raise InvalidResetTokenError("This password reset link is invalid or has expired.")

    reset_at = _next_monotonic_utc(prior_doc.get("updated_at"))
    updated_user = users_col.find_one_and_update(
        {
            "_id": verified["user_id"],
            "status": "active",
        },
        {
            "$set": {
                "password_hash": new_hash,
                "updated_at": reset_at,
            }
        },
        return_document=ReturnDocument.AFTER,
    )
    if not updated_user:
        raise InvalidResetTokenError("This password reset link is invalid or has expired.")

    resets_col.update_many(
        {
            "user_id": verified["user_id"],
            "used_at": None,
            "invalidated_at": None,
        },
        {"$set": {"invalidated_at": reset_at}},
    )

    # Clear lockouts for this legitimate password owner from the same IP after verified reset.
    reset_rate_limit(
        database,
        action="community_login",
        raw_identifier=f"{updated_user['email_lower']}:{client_ip or 'unknown'}",
        secret_key=secret_key,
    )
    return serialize_public_user(updated_user)
