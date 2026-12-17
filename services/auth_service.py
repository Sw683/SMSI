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
from collections.abc import Mapping
from datetime import timedelta
from typing import Any

from pymongo.database import Database
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from db.community_schemas import (
    COMMUNITY_RATE_LIMITS_COLLECTION,
    COMMUNITY_USERS_COLLECTION,
    ISO_COUNTRY_CODE_REGEX,
    USERNAME_REGEX,
    build_community_user_document,
    coerce_object_id,
    utc_now,
)

CSRF_SESSION_KEY = "_community_csrf_token"
USER_SESSION_KEY = "community_user_id"

# Precomputed dummy hash mitigates timing differences when verifying unknown emails.
_DUMMY_PASSWORD_HASH = generate_password_hash("Dummy!Timing#Mitigation99")
_WERKZEUG_HASH_PREFIX_RE = re.compile(r"^(?:scrypt|pbkdf2:sha256|pbkdf2:sha512):[^\s]+$")


class AuthError(Exception):
    """Base error for Community authentication and authorization failures."""


class AuthValidationError(AuthError):
    """Raised when registration, login, or bootstrap input fails validation."""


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
    Strictly omits 'email_lower' and 'password_hash' so emails stay private.
    """
    return {
        "id": str(user_doc["_id"]),
        "username": user_doc["username"],
        "role": user_doc["role"],
        "status": user_doc["status"],
        "country_code": user_doc.get("country_code"),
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

    if not check_password_hash(user_doc["password_hash"], password):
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


def login_user_session(session_obj: dict[str, Any], user_summary: Mapping[str, Any]) -> None:
    """Bind authenticated user ID to session while preserving non-auth language preference."""
    lang = session_obj.get("lang")
    session_obj.clear()
    if lang:
        session_obj["lang"] = lang
    session_obj[USER_SESSION_KEY] = str(user_summary["id"])
    rotate_csrf_token(session_obj)


def logout_user_session(session_obj: dict[str, Any]) -> None:
    """Remove Community authentication identity cleanly while preserving language setting."""
    lang = session_obj.get("lang")
    session_obj.clear()
    if lang:
        session_obj["lang"] = lang
    rotate_csrf_token(session_obj)
