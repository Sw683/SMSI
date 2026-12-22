"""
db/community_schemas.py - MongoDB schemas, validation rules, and indexes for SMSI Community.

Why this file exists:
1. Keeps SMSI Community collections strictly isolated from existing educational
   and Phase 0 schemas in db/schemas.py.
2. Enforces privacy-first rules at both Python and MongoDB $jsonSchema levels:
   - Never allows private address, phone, GPS coordinate, or direct-message fields.
   - Enforces HMAC-hashed identifiers on guest reports and rate-limit buckets so
     plaintext IP addresses are never stored.
   - Enforces mandatory written reasons on Good/Bad votes and admin pre-moderation
     statuses on community posts.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING

# ------------------------------------------------------------------------------
# COLLECTION & GRIDFS BUCKET NAMES
# ------------------------------------------------------------------------------
COMMUNITY_USERS_COLLECTION = "community_users"
COMMUNITY_POSTS_COLLECTION = "community_posts"
COMMUNITY_COMMENTS_COLLECTION = "community_comments"
COMMUNITY_VOTES_COLLECTION = "community_votes"
COMMUNITY_REPORTS_COLLECTION = "community_reports"
COMMUNITY_RATE_LIMITS_COLLECTION = "community_rate_limits"
COMMUNITY_PASSWORD_RESETS_COLLECTION = "community_password_resets"
COMMUNITY_IMAGES_BUCKET = "community_images"

# ------------------------------------------------------------------------------
# ENUMERATIONS & STRICT FIELD LIMITS
# ------------------------------------------------------------------------------
COMMUNITY_WASTE_CATEGORIES: tuple[str, ...] = (
    "waste-reduction",
    "reuse-repair",
    "recycling",
    "composting",
    "plastic-management",
    "e-waste",
    "hazardous-waste",
    "biomedical-waste",
    "construction-demolition",
    "agricultural-waste",
    "general-waste-management",
)

COMMUNITY_USER_ROLES: tuple[str, ...] = ("member", "admin")
COMMUNITY_USER_STATUSES: tuple[str, ...] = ("active", "suspended")
COMMUNITY_AUTH_PROVIDERS: tuple[str, ...] = ("password", "google", "linkedin")
OAUTH_SUBJECT_MAX_LEN = 255
COMMUNITY_POST_STATUSES: tuple[str, ...] = (
    "pending_review",
    "approved",
    "rejected",
    "removed",
)
COMMUNITY_COMMENT_STATUSES: tuple[str, ...] = ("approved", "removed")
COMMUNITY_VOTE_VALUES: tuple[str, ...] = ("good", "bad")
COMMUNITY_REPORT_TARGET_TYPES: tuple[str, ...] = ("post", "comment")
COMMUNITY_REPORT_REASONS: tuple[str, ...] = (
    "irrelevant",
    "spam",
    "harmful_misinformation",
    "harassment",
    "privacy_risk",
    "other",
)
COMMUNITY_REPORT_STATUSES: tuple[str, ...] = ("open", "actioned_removed", "dismissed")
COMMUNITY_EXTERNAL_PLATFORMS: tuple[str, ...] = ("youtube", "instagram")
COMMUNITY_ALLOWED_IMAGE_CONTENT_TYPES: tuple[str, ...] = (
    "image/jpeg",
    "image/png",
    "image/webp",
)

USERNAME_MIN_LEN = 3
USERNAME_MAX_LEN = 30
TITLE_MIN_LEN = 5
TITLE_MAX_LEN = 140
DESCRIPTION_MIN_LEN = 20
DESCRIPTION_MAX_LEN = 4000
COMMENT_MIN_LEN = 2
COMMENT_MAX_LEN = 1200
VOTE_REASON_MIN_LEN = 10
VOTE_REASON_MAX_LEN = 500
REPORT_DETAILS_MAX_LEN = 500
ALT_TEXT_MAX_LEN = 200
MODERATION_NOTE_MAX_LEN = 500

USERNAME_REGEX = r"^[A-Za-z0-9][A-Za-z0-9_-]{2,29}$"
USERNAME_LOWER_REGEX = r"^[a-z0-9][a-z0-9_-]{2,29}$"
EMAIL_REGEX = r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
ISO_COUNTRY_CODE_REGEX = r"^[A-Z]{2}$"
REPORTER_KEY_REGEX = r"^(?:user:[a-f0-9]{24}|guest:[a-f0-9]{64})$"
SHA256_HEX_REGEX = r"^[a-f0-9]{64}$"
UNSAFE_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def utc_now() -> datetime:
    """Return timezone-aware UTC datetime for Community MongoDB storage."""
    return datetime.now(timezone.utc)


def coerce_object_id(value: Any, field_name: str = "id") -> ObjectId:
    """Parse a string or ObjectId into a valid BSON ObjectId."""
    if isinstance(value, ObjectId):
        return value
    if isinstance(value, str) and ObjectId.is_valid(value.strip()):
        return ObjectId(value.strip())
    raise ValueError(f"Field '{field_name}' must be a valid ObjectId.")


def clean_plain_text(
    raw_value: Any,
    field_name: str,
    *,
    min_len: int = 1,
    max_len: int = 500,
    allow_empty: bool = False,
    multiline: bool = False,
) -> str:
    """Normalize plain text safely without mangling valid international UTF-8 scripts."""
    if raw_value is None:
        if allow_empty:
            return ""
        raise ValueError(f"Field '{field_name}' is required.")
    if not isinstance(raw_value, str):
        raise ValueError(f"Field '{field_name}' must be text.")

    normalized = raw_value.replace("\r\n", "\n").replace("\r", "\n")
    normalized = UNSAFE_CONTROL_CHARS_RE.sub("", normalized)
    if not multiline:
        normalized = " ".join(normalized.split())
    else:
        normalized = normalized.strip()

    if not normalized:
        if allow_empty:
            return ""
        raise ValueError(f"Field '{field_name}' cannot be empty.")
    if len(normalized) < min_len:
        raise ValueError(
            f"Field '{field_name}' must be at least {min_len} characters."
        )
    if len(normalized) > max_len:
        raise ValueError(
            f"Field '{field_name}' must be {max_len} characters or fewer."
        )
    return normalized


def normalize_optional_country_code(raw_code: Any) -> str | None:
    """Normalize optional 2-letter ISO country code without ever collecting street addresses."""
    if raw_code is None or raw_code == "":
        return None
    if not isinstance(raw_code, str):
        raise ValueError("Country code must be a 2-letter ISO code.")
    cleaned = raw_code.strip().upper()
    if not cleaned:
        return None
    if not re.fullmatch(ISO_COUNTRY_CODE_REGEX, cleaned):
        raise ValueError("Country code must be a valid 2-letter ISO code (e.g. IN, US).")
    return cleaned


# ------------------------------------------------------------------------------
# PYTHON DOCUMENT BUILDERS
# ------------------------------------------------------------------------------
def build_community_user_document(data: dict[str, Any]) -> dict[str, Any]:
    """Construct and validate a Community user document (email stored private & lowercase)."""
    username = clean_plain_text(
        data.get("username"),
        "username",
        min_len=USERNAME_MIN_LEN,
        max_len=USERNAME_MAX_LEN,
    )
    if not re.fullmatch(USERNAME_REGEX, username):
        raise ValueError(
            "Username must be 3-30 characters using letters, numbers, '-' or '_' only."
        )

    email = clean_plain_text(data.get("email"), "email", min_len=5, max_len=254)
    email_lower = email.lower()
    if not re.fullmatch(EMAIL_REGEX, email_lower):
        raise ValueError("Please provide a valid email address.")

    raw_providers = data.get("auth_providers")
    if raw_providers is None:
        auth_providers = ["password"]
    else:
        if not isinstance(raw_providers, (list, tuple, set)):
            raise ValueError("auth_providers must be a list of allowed providers.")
        auth_providers = []
        for item in raw_providers:
            cleaned_p = str(item or "").strip().lower()
            if cleaned_p not in COMMUNITY_AUTH_PROVIDERS:
                raise ValueError(f"Unsupported auth provider '{cleaned_p}'.")
            if cleaned_p not in auth_providers:
                auth_providers.append(cleaned_p)
        if not auth_providers:
            raise ValueError("At least one auth provider is required.")

    raw_google_sub = data.get("google_sub")
    google_sub = (
        clean_plain_text(raw_google_sub, "google_sub", min_len=1, max_len=OAUTH_SUBJECT_MAX_LEN)
        if raw_google_sub is not None and str(raw_google_sub).strip()
        else None
    )
    raw_linkedin_sub = data.get("linkedin_sub")
    linkedin_sub = (
        clean_plain_text(raw_linkedin_sub, "linkedin_sub", min_len=1, max_len=OAUTH_SUBJECT_MAX_LEN)
        if raw_linkedin_sub is not None and str(raw_linkedin_sub).strip()
        else None
    )

    raw_password_hash = data.get("password_hash")
    if raw_password_hash is None:
        has_social_identity = bool(
            ("google" in auth_providers and google_sub)
            or ("linkedin" in auth_providers and linkedin_sub)
        )
        if not has_social_identity or "password" in auth_providers:
            raise ValueError("Field 'password_hash' is required for password accounts.")
        password_hash = None
    else:
        password_hash = clean_plain_text(
            raw_password_hash, "password_hash", min_len=20, max_len=512
        )

    role = str(data.get("role", "member")).strip().lower()
    if role not in COMMUNITY_USER_ROLES:
        raise ValueError("Invalid community user role.")

    status = str(data.get("status", "active")).strip().lower()
    if status not in COMMUNITY_USER_STATUSES:
        raise ValueError("Invalid community user status.")

    now = utc_now()
    doc = {
        "username": username,
        "username_lower": username.lower(),
        "email_lower": email_lower,
        "password_hash": password_hash,
        "auth_providers": auth_providers,
        "google_sub": google_sub,
        "linkedin_sub": linkedin_sub,
        "email_verified": bool(data.get("email_verified", False)),
        "instagram_professional_connected": bool(
            data.get("instagram_professional_connected", False)
        ),
        "role": role,
        "status": status,
        "country_code": normalize_optional_country_code(data.get("country_code")),
        "created_at": data.get("created_at") or now,
        "updated_at": data.get("updated_at") or now,
    }
    return doc


def build_community_post_document(data: dict[str, Any]) -> dict[str, Any]:
    """Construct and validate a Community post document (defaults to 'pending_review')."""
    author_id = coerce_object_id(data.get("author_id"), "author_id")
    author_username = clean_plain_text(
        data.get("author_username"),
        "author_username",
        min_len=USERNAME_MIN_LEN,
        max_len=USERNAME_MAX_LEN,
    )
    title = clean_plain_text(
        data.get("title"),
        "title",
        min_len=TITLE_MIN_LEN,
        max_len=TITLE_MAX_LEN,
    )
    description = clean_plain_text(
        data.get("description"),
        "description",
        min_len=DESCRIPTION_MIN_LEN,
        max_len=DESCRIPTION_MAX_LEN,
        multiline=True,
    )
    category = str(data.get("category", "")).strip().lower()
    if category not in COMMUNITY_WASTE_CATEGORIES:
        raise ValueError("Please select a valid waste-management category.")

    moderation_status = str(data.get("moderation_status", "pending_review")).strip().lower()
    if moderation_status not in COMMUNITY_POST_STATUSES:
        raise ValueError("Invalid post moderation status.")

    images = list(data.get("images") or [])
    external_links = list(data.get("external_links") or [])

    now = utc_now()
    return {
        "author_id": author_id,
        "author_username": author_username,
        "title": title,
        "description": description,
        "category": category,
        "country_code": normalize_optional_country_code(data.get("country_code")),
        "images": images,
        "external_links": external_links,
        "moderation_status": moderation_status,
        "moderation_note": data.get("moderation_note"),
        "moderated_by": data.get("moderated_by"),
        "moderated_at": data.get("moderated_at"),
        "good_count": int(data.get("good_count", 0)),
        "bad_count": int(data.get("bad_count", 0)),
        "comment_count": int(data.get("comment_count", 0)),
        "report_count": int(data.get("report_count", 0)),
        "created_at": data.get("created_at") or now,
        "updated_at": data.get("updated_at") or now,
    }


def build_community_comment_document(data: dict[str, Any]) -> dict[str, Any]:
    """Construct and validate a Community comment or 1-level reply document."""
    post_id = coerce_object_id(data.get("post_id"), "post_id")
    raw_parent = data.get("parent_comment_id")
    parent_comment_id = (
        coerce_object_id(raw_parent, "parent_comment_id") if raw_parent is not None else None
    )
    author_id = coerce_object_id(data.get("author_id"), "author_id")
    author_username = clean_plain_text(
        data.get("author_username"),
        "author_username",
        min_len=USERNAME_MIN_LEN,
        max_len=USERNAME_MAX_LEN,
    )
    body = clean_plain_text(
        data.get("body"),
        "body",
        min_len=COMMENT_MIN_LEN,
        max_len=COMMENT_MAX_LEN,
        multiline=True,
    )
    moderation_status = str(data.get("moderation_status", "approved")).strip().lower()
    if moderation_status not in COMMUNITY_COMMENT_STATUSES:
        raise ValueError("Invalid comment moderation status.")

    now = utc_now()
    return {
        "post_id": post_id,
        "parent_comment_id": parent_comment_id,
        "author_id": author_id,
        "author_username": author_username,
        "body": body,
        "moderation_status": moderation_status,
        "moderation_note": data.get("moderation_note"),
        "moderated_by": data.get("moderated_by"),
        "moderated_at": data.get("moderated_at"),
        "report_count": int(data.get("report_count", 0)),
        "created_at": data.get("created_at") or now,
        "updated_at": data.get("updated_at") or now,
    }


def build_community_vote_document(data: dict[str, Any]) -> dict[str, Any]:
    """Construct and validate a Good/Bad vote requiring a written explanation."""
    post_id = coerce_object_id(data.get("post_id"), "post_id")
    user_id = coerce_object_id(data.get("user_id"), "user_id")
    vote = str(data.get("vote", "")).strip().lower()
    if vote not in COMMUNITY_VOTE_VALUES:
        raise ValueError("Vote must be 'good' or 'bad'.")
    reason = clean_plain_text(
        data.get("reason"),
        "reason",
        min_len=VOTE_REASON_MIN_LEN,
        max_len=VOTE_REASON_MAX_LEN,
        multiline=True,
    )
    now = utc_now()
    return {
        "post_id": post_id,
        "user_id": user_id,
        "vote": vote,
        "reason": reason,
        "created_at": data.get("created_at") or now,
        "updated_at": data.get("updated_at") or now,
    }


def build_community_report_document(data: dict[str, Any]) -> dict[str, Any]:
    """Construct and validate a privacy-safe report document (never holds raw IPs)."""
    target_type = str(data.get("target_type", "")).strip().lower()
    if target_type not in COMMUNITY_REPORT_TARGET_TYPES:
        raise ValueError("Report target_type must be 'post' or 'comment'.")
    target_id = coerce_object_id(data.get("target_id"), "target_id")

    reporter_key = str(data.get("reporter_key", "")).strip()
    if not re.fullmatch(REPORTER_KEY_REGEX, reporter_key):
        raise ValueError("Invalid privacy-safe reporter identifier.")

    reason_category = str(data.get("reason_category", "")).strip().lower()
    if reason_category not in COMMUNITY_REPORT_REASONS:
        raise ValueError("Invalid report reason category.")

    raw_details = clean_plain_text(
        data.get("details"),
        "details",
        min_len=0,
        max_len=REPORT_DETAILS_MAX_LEN,
        allow_empty=True,
        multiline=True,
    )
    details = raw_details if raw_details else None

    status = str(data.get("status", "open")).strip().lower()
    if status not in COMMUNITY_REPORT_STATUSES:
        raise ValueError("Invalid report status.")

    now = utc_now()
    return {
        "target_type": target_type,
        "target_id": target_id,
        "reporter_key": reporter_key,
        "reporter_is_guest": bool(data.get("reporter_is_guest", False)),
        "reason_category": reason_category,
        "details": details,
        "status": status,
        "reviewed_by": data.get("reviewed_by"),
        "reviewed_at": data.get("reviewed_at"),
        "resolution_note": data.get("resolution_note"),
        "created_at": data.get("created_at") or now,
        "updated_at": data.get("updated_at") or now,
    }


def build_password_reset_document(
    *,
    user_id: ObjectId,
    token_hash: str,
    expires_at: datetime,
    created_at: datetime | None = None,
    used_at: datetime | None = None,
    invalidated_at: datetime | None = None,
) -> dict[str, Any]:
    """Validate and assemble a MongoDB password-reset token document (SHA-256 hash only)."""
    if not isinstance(user_id, ObjectId):
        raise ValueError("Invalid password reset user reference.")
    if not isinstance(token_hash, str) or not re.fullmatch(SHA256_HEX_REGEX, token_hash):
        raise ValueError("Invalid password reset token digest.")
    if not isinstance(expires_at, datetime):
        raise ValueError("Password reset expiry timestamp must be a datetime.")

    now = created_at or utc_now()
    return {
        "user_id": user_id,
        "token_hash": token_hash,
        "expires_at": expires_at,
        "used_at": used_at,
        "invalidated_at": invalidated_at,
        "created_at": now,
    }


# ------------------------------------------------------------------------------
# MONGODB SERVER-SIDE $jsonSchema VALIDATORS
# ------------------------------------------------------------------------------
COMMUNITY_USERS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "username",
            "username_lower",
            "email_lower",
            "password_hash",
            "role",
            "status",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "username": {"bsonType": "string", "pattern": USERNAME_REGEX},
            "username_lower": {"bsonType": "string", "pattern": USERNAME_LOWER_REGEX},
            "email_lower": {"bsonType": "string", "minLength": 5, "maxLength": 254},
            "password_hash": {
                "oneOf": [
                    {"bsonType": "string", "minLength": 20, "maxLength": 512},
                    {"bsonType": "null"},
                ]
            },
            "auth_providers": {
                "bsonType": "array",
                "minItems": 1,
                "maxItems": 5,
                "items": {"enum": list(COMMUNITY_AUTH_PROVIDERS)},
            },
            "google_sub": {
                "bsonType": ["string", "null"],
                "maxLength": OAUTH_SUBJECT_MAX_LEN,
            },
            "linkedin_sub": {
                "bsonType": ["string", "null"],
                "maxLength": OAUTH_SUBJECT_MAX_LEN,
            },
            "email_verified": {"bsonType": ["bool", "null"]},
            "instagram_professional_connected": {"bsonType": ["bool", "null"]},
            "role": {"enum": list(COMMUNITY_USER_ROLES)},
            "status": {"enum": list(COMMUNITY_USER_STATUSES)},
            "country_code": {
                "bsonType": ["string", "null"],
                "pattern": ISO_COUNTRY_CODE_REGEX,
            },
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

_POST_IMAGE_SCHEMA: dict[str, Any] = {
    "bsonType": "object",
    "additionalProperties": False,
    "required": ["file_id", "content_type", "width", "height", "byte_size", "alt_text"],
    "properties": {
        "file_id": {"bsonType": "objectId"},
        "content_type": {"enum": list(COMMUNITY_ALLOWED_IMAGE_CONTENT_TYPES)},
        "width": {"bsonType": "int", "minimum": 1},
        "height": {"bsonType": "int", "minimum": 1},
        "byte_size": {"bsonType": "int", "minimum": 1, "maximum": 2097152},
        "alt_text": {"bsonType": "string", "minLength": 1, "maxLength": ALT_TEXT_MAX_LEN},
    },
}

_POST_LINK_SCHEMA: dict[str, Any] = {
    "bsonType": "object",
    "additionalProperties": False,
    "required": ["platform", "url"],
    "properties": {
        "platform": {"enum": list(COMMUNITY_EXTERNAL_PLATFORMS)},
        "url": {"bsonType": "string", "pattern": r"^https://"},
    },
}

COMMUNITY_POSTS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "author_id",
            "author_username",
            "title",
            "description",
            "category",
            "images",
            "external_links",
            "moderation_status",
            "good_count",
            "bad_count",
            "comment_count",
            "report_count",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "author_id": {"bsonType": "objectId"},
            "author_username": {"bsonType": "string", "pattern": USERNAME_REGEX},
            "title": {
                "bsonType": "string",
                "minLength": TITLE_MIN_LEN,
                "maxLength": TITLE_MAX_LEN,
            },
            "description": {
                "bsonType": "string",
                "minLength": DESCRIPTION_MIN_LEN,
                "maxLength": DESCRIPTION_MAX_LEN,
            },
            "category": {"enum": list(COMMUNITY_WASTE_CATEGORIES)},
            "country_code": {
                "bsonType": ["string", "null"],
                "pattern": ISO_COUNTRY_CODE_REGEX,
            },
            "images": {"bsonType": "array", "maxItems": 4, "items": _POST_IMAGE_SCHEMA},
            "external_links": {
                "bsonType": "array",
                "maxItems": 3,
                "items": _POST_LINK_SCHEMA,
            },
            "moderation_status": {"enum": list(COMMUNITY_POST_STATUSES)},
            "moderation_note": {"bsonType": ["string", "null"], "maxLength": MODERATION_NOTE_MAX_LEN},
            "moderated_by": {"bsonType": ["objectId", "null"]},
            "moderated_at": {"bsonType": ["date", "null"]},
            "good_count": {"bsonType": "int", "minimum": 0},
            "bad_count": {"bsonType": "int", "minimum": 0},
            "comment_count": {"bsonType": "int", "minimum": 0},
            "report_count": {"bsonType": "int", "minimum": 0},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

COMMUNITY_COMMENTS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "post_id",
            "parent_comment_id",
            "author_id",
            "author_username",
            "body",
            "moderation_status",
            "report_count",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "post_id": {"bsonType": "objectId"},
            "parent_comment_id": {"bsonType": ["objectId", "null"]},
            "author_id": {"bsonType": "objectId"},
            "author_username": {"bsonType": "string", "pattern": USERNAME_REGEX},
            "body": {
                "bsonType": "string",
                "minLength": COMMENT_MIN_LEN,
                "maxLength": COMMENT_MAX_LEN,
            },
            "moderation_status": {"enum": list(COMMUNITY_COMMENT_STATUSES)},
            "moderation_note": {"bsonType": ["string", "null"], "maxLength": MODERATION_NOTE_MAX_LEN},
            "moderated_by": {"bsonType": ["objectId", "null"]},
            "moderated_at": {"bsonType": ["date", "null"]},
            "report_count": {"bsonType": "int", "minimum": 0},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

COMMUNITY_VOTES_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": ["post_id", "user_id", "vote", "reason", "created_at", "updated_at"],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "post_id": {"bsonType": "objectId"},
            "user_id": {"bsonType": "objectId"},
            "vote": {"enum": list(COMMUNITY_VOTE_VALUES)},
            "reason": {
                "bsonType": "string",
                "minLength": VOTE_REASON_MIN_LEN,
                "maxLength": VOTE_REASON_MAX_LEN,
            },
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

COMMUNITY_REPORTS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "target_type",
            "target_id",
            "reporter_key",
            "reporter_is_guest",
            "reason_category",
            "details",
            "status",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "target_type": {"enum": list(COMMUNITY_REPORT_TARGET_TYPES)},
            "target_id": {"bsonType": "objectId"},
            "reporter_key": {"bsonType": "string", "pattern": REPORTER_KEY_REGEX},
            "reporter_is_guest": {"bsonType": "bool"},
            "reason_category": {"enum": list(COMMUNITY_REPORT_REASONS)},
            "details": {"bsonType": ["string", "null"], "maxLength": REPORT_DETAILS_MAX_LEN},
            "status": {"enum": list(COMMUNITY_REPORT_STATUSES)},
            "reviewed_by": {"bsonType": ["objectId", "null"]},
            "reviewed_at": {"bsonType": ["date", "null"]},
            "resolution_note": {"bsonType": ["string", "null"], "maxLength": MODERATION_NOTE_MAX_LEN},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

COMMUNITY_RATE_LIMITS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": ["action", "key_hash", "count", "window_start", "expires_at"],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "action": {"bsonType": "string", "minLength": 2, "maxLength": 60},
            "key_hash": {"bsonType": "string", "pattern": SHA256_HEX_REGEX},
            "count": {"bsonType": "int", "minimum": 1},
            "window_start": {"bsonType": "date"},
            "expires_at": {"bsonType": "date"},
        },
    }
}

COMMUNITY_PASSWORD_RESETS_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "user_id",
            "token_hash",
            "expires_at",
            "used_at",
            "invalidated_at",
            "created_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "user_id": {"bsonType": "objectId"},
            "token_hash": {"bsonType": "string", "pattern": SHA256_HEX_REGEX},
            "expires_at": {"bsonType": "date"},
            "used_at": {"bsonType": ["date", "null"]},
            "invalidated_at": {"bsonType": ["date", "null"]},
            "created_at": {"bsonType": "date"},
        },
    }
}


# ------------------------------------------------------------------------------
# INDEX SPECIFICATIONS
# ------------------------------------------------------------------------------
COMMUNITY_USERS_INDEXES = [
    {"keys": [("email_lower", ASCENDING)], "name": "uq_community_user_email_lower", "unique": True},
    {"keys": [("username_lower", ASCENDING)], "name": "uq_community_user_username_lower", "unique": True},
    {"keys": [("role", ASCENDING), ("status", ASCENDING)], "name": "idx_community_user_role_status", "unique": False},
    {
        "keys": [("google_sub", ASCENDING)],
        "name": "uq_community_user_google_sub",
        "unique": True,
        "partialFilterExpression": {"google_sub": {"$type": "string"}},
    },
    {
        "keys": [("linkedin_sub", ASCENDING)],
        "name": "uq_community_user_linkedin_sub",
        "unique": True,
        "partialFilterExpression": {"linkedin_sub": {"$type": "string"}},
    },
]

COMMUNITY_POSTS_INDEXES = [
    {"keys": [("moderation_status", ASCENDING), ("created_at", DESCENDING)], "name": "idx_community_posts_status_created", "unique": False},
    {"keys": [("category", ASCENDING), ("moderation_status", ASCENDING), ("created_at", DESCENDING)], "name": "idx_community_posts_cat_status_created", "unique": False},
    {"keys": [("author_id", ASCENDING), ("created_at", DESCENDING)], "name": "idx_community_posts_author_created", "unique": False},
]

COMMUNITY_COMMENTS_INDEXES = [
    {"keys": [("post_id", ASCENDING), ("moderation_status", ASCENDING), ("created_at", ASCENDING)], "name": "idx_community_comments_post_status_created", "unique": False},
    {"keys": [("moderation_status", ASCENDING), ("report_count", DESCENDING), ("created_at", DESCENDING)], "name": "idx_community_comments_status_reports", "unique": False},
]

COMMUNITY_VOTES_INDEXES = [
    {"keys": [("post_id", ASCENDING), ("user_id", ASCENDING)], "name": "uq_community_vote_post_user", "unique": True},
    {"keys": [("post_id", ASCENDING), ("created_at", DESCENDING)], "name": "idx_community_vote_post_created", "unique": False},
]

COMMUNITY_REPORTS_INDEXES = [
    {"keys": [("target_type", ASCENDING), ("target_id", ASCENDING), ("reporter_key", ASCENDING)], "name": "uq_community_report_target_reporter", "unique": True},
    {"keys": [("status", ASCENDING), ("created_at", DESCENDING)], "name": "idx_community_report_status_created", "unique": False},
]

COMMUNITY_RATE_LIMITS_INDEXES = [
    {"keys": [("action", ASCENDING), ("key_hash", ASCENDING)], "name": "uq_community_rate_limit_action_key", "unique": True},
    {"keys": [("expires_at", ASCENDING)], "name": "ttl_community_rate_limit_expires", "unique": False, "expireAfterSeconds": 0},
]

COMMUNITY_PASSWORD_RESETS_INDEXES = [
    {"keys": [("token_hash", ASCENDING)], "name": "uq_community_pw_reset_token_hash", "unique": True},
    {"keys": [("user_id", ASCENDING), ("used_at", ASCENDING), ("invalidated_at", ASCENDING), ("expires_at", DESCENDING)], "name": "idx_community_pw_reset_user_active", "unique": False},
    {"keys": [("expires_at", ASCENDING)], "name": "ttl_community_pw_reset_expires", "unique": False, "expireAfterSeconds": 0},
]

COMMUNITY_COLLECTION_SPECS: tuple[tuple[str, dict[str, Any], list[dict[str, Any]]], ...] = (
    (COMMUNITY_USERS_COLLECTION, COMMUNITY_USERS_VALIDATOR, COMMUNITY_USERS_INDEXES),
    (COMMUNITY_POSTS_COLLECTION, COMMUNITY_POSTS_VALIDATOR, COMMUNITY_POSTS_INDEXES),
    (COMMUNITY_COMMENTS_COLLECTION, COMMUNITY_COMMENTS_VALIDATOR, COMMUNITY_COMMENTS_INDEXES),
    (COMMUNITY_VOTES_COLLECTION, COMMUNITY_VOTES_VALIDATOR, COMMUNITY_VOTES_INDEXES),
    (COMMUNITY_REPORTS_COLLECTION, COMMUNITY_REPORTS_VALIDATOR, COMMUNITY_REPORTS_INDEXES),
    (COMMUNITY_RATE_LIMITS_COLLECTION, COMMUNITY_RATE_LIMITS_VALIDATOR, COMMUNITY_RATE_LIMITS_INDEXES),
    (
        COMMUNITY_PASSWORD_RESETS_COLLECTION,
        COMMUNITY_PASSWORD_RESETS_VALIDATOR,
        COMMUNITY_PASSWORD_RESETS_INDEXES,
    ),
)
