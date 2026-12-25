"""
services/community_service.py - Core backend logic for SMSI Community MVP.

Handles:
1. Waste-management community posts with mandatory admin pre-moderation ('pending_review').
2. MongoDB GridFS image validation, EXIF/GPS metadata stripping, and <= 2 MB JPEG/PNG/WebP re-encoding.
3. Strict Instagram & YouTube https:// URL validation (no direct video uploads).
4. Public comments & 1-level replies with server-side abuse filtering.
5. Mandatory written explanations on Good/Bad votes with atomic score counts.
6. Authenticated & rate-limited privacy-safe guest reporting and admin moderation workflows.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import parse_qs, urlsplit

from bson import ObjectId
from gridfs import GridFSBucket
from gridfs.errors import NoFile
from PIL import Image, ImageOps, UnidentifiedImageError
from pymongo import ASCENDING, DESCENDING
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from config import Config
from db.community_schemas import (
    ALT_TEXT_MAX_LEN,
    COMMUNITY_COMMENTS_COLLECTION,
    COMMUNITY_IMAGES_BUCKET,
    COMMUNITY_POSTS_COLLECTION,
    COMMUNITY_REPORTS_COLLECTION,
    COMMUNITY_REPORT_REASONS,
    COMMUNITY_USERS_COLLECTION,
    COMMUNITY_VOTES_COLLECTION,
    COMMUNITY_WASTE_CATEGORIES,
    MODERATION_NOTE_MAX_LEN,
    REPORT_DETAILS_MAX_LEN,
    build_community_comment_document,
    build_community_post_document,
    build_community_report_document,
    build_community_vote_document,
    clean_plain_text,
    coerce_object_id,
    utc_now,
)
from services.auth_service import check_and_increment_rate_limit

# Cap Pillow pixel decoding cleanly below memory-exhaustion limits (~20 MP).
_MAX_IMAGE_PIXELS = 20_000_000
_MAX_IMAGE_EDGE_PX = 1600
_MAX_EXTERNAL_LINKS_PER_POST = 3
_DUPLICATE_SUBMISSION_WINDOW_SECONDS = 180

_DISALLOWED_UPLOAD_EXTENSIONS = frozenset(
    {
        ".mp4",
        ".mov",
        ".avi",
        ".mkv",
        ".webm",
        ".m4v",
        ".flv",
        ".wmv",
        ".svg",
        ".svgz",
        ".html",
        ".htm",
        ".js",
    }
)

_FORMAT_METADATA: dict[str, tuple[str, str, str]] = {
    "JPEG": ("image/jpeg", "jpg", "RGB"),
    "PNG": ("image/png", "png", "RGBA"),
    "WEBP": ("image/webp", "webp", "RGBA"),
}

_YOUTUBE_HOSTS = frozenset({"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"})
_INSTAGRAM_HOSTS = frozenset({"instagram.com", "www.instagram.com"})
_YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,20}$")
_YOUTUBE_PATH_RE = re.compile(r"^/(shorts|embed|live)/([A-Za-z0-9_-]{6,20})/?$")
_INSTAGRAM_PATH_RE = re.compile(r"^/(p|reel|reels|tv)/([A-Za-z0-9_-]{5,40})/?$")

_REPEATED_CHAR_RE = re.compile(r"(.)\1{14,}")
_HTML_SCRIPT_RE = re.compile(
    r"<\s*/?\s*script\b|javascript:|vbscript:|on(?:load|error|click|mouseover)\s*=",
    re.IGNORECASE,
)
_URL_IN_TEXT_RE = re.compile(r"(?:https?://|www\.)", re.IGNORECASE)


class CommunityError(Exception):
    """Base error for SMSI Community operations."""


class CommunityValidationError(CommunityError):
    """Raised when post, comment, image, link, vote, or report input is invalid."""


class CommunityNotFoundError(CommunityError):
    """Raised when a requested Community post, comment, report, or image does not exist."""


class CommunityPermissionError(CommunityError):
    """Raised when a user lacks permission (e.g. non-admin moderation or unapproved media)."""


class CommunityConflictError(CommunityError):
    """Raised when a duplicate action (such as double reporting) is blocked."""


def _cfg_int(app_config: Any, key: str, default: int) -> int:
    if app_config is None:
        return int(getattr(Config, key, default))
    if isinstance(app_config, Mapping):
        raw = app_config.get(key, default)
    else:
        raw = getattr(app_config, key, default)
    try:
        return int(default if raw is None else raw)
    except (TypeError, ValueError):
        return default


def _cfg_str(app_config: Any, key: str, default: str = "") -> str:
    if app_config is None:
        return str(getattr(Config, key, default))
    if isinstance(app_config, Mapping):
        raw = app_config.get(key, default)
    else:
        raw = getattr(app_config, key, default)
    return default if raw is None else str(raw).strip()


def _ensure_admin_actor(actor_user: Mapping[str, Any] | None) -> ObjectId:
    """Verify an active authenticated administrator is performing a moderation action."""
    if not isinstance(actor_user, Mapping) or actor_user.get("status") != "active":
        raise CommunityPermissionError("Active administrator session is required.")
    if actor_user.get("role") != "admin":
        raise CommunityPermissionError("Only administrators can moderate Community content.")
    try:
        return coerce_object_id(actor_user.get("id"), "admin_id")
    except ValueError as exc:
        raise CommunityPermissionError("Invalid administrator identity.") from exc


def _validate_clean_non_spam_text(
    raw_value: Any,
    field_name: str,
    *,
    min_len: int,
    max_len: int,
    multiline: bool = True,
) -> str:
    """Normalize text and enforce basic anti-abuse rules (script/link-spam/repetition)."""
    try:
        cleaned = clean_plain_text(
            raw_value,
            field_name,
            min_len=min_len,
            max_len=max_len,
            multiline=multiline,
        )
    except ValueError as exc:
        raise CommunityValidationError(str(exc)) from exc

    if _HTML_SCRIPT_RE.search(cleaned):
        raise CommunityValidationError(
            f"Field '{field_name}' contains unsafe script or HTML markup."
        )
    if _REPEATED_CHAR_RE.search(cleaned):
        raise CommunityValidationError(
            f"Field '{field_name}' contains excessive repeated characters."
        )
    if _URL_IN_TEXT_RE.search(cleaned):
        raise CommunityValidationError(
            f"Field '{field_name}' cannot contain embedded URLs; use the dedicated external links field for approved YouTube or Instagram links."
        )
    return cleaned


# ------------------------------------------------------------------------------
# EXTERNAL LINK VALIDATION (YOUTUBE & INSTAGRAM ONLY)
# ------------------------------------------------------------------------------
def validate_external_links(raw_links: Any) -> list[dict[str, str]]:
    """
    Validate optional external URLs, strictly permitting HTTPS YouTube and Instagram
    video/post links only. Rejects all other domains, HTTP links, and JS/data URIs.
    """
    if raw_links is None:
        return []
    if isinstance(raw_links, str):
        candidates = [line.strip() for line in raw_links.splitlines() if line.strip()]
    elif isinstance(raw_links, (list, tuple)):
        candidates = []
        for item in raw_links:
            if isinstance(item, Mapping):
                val = str(item.get("url", "")).strip()
            elif isinstance(item, str):
                val = item.strip()
            else:
                raise CommunityValidationError("External link entries must be URL strings.")
            if val:
                candidates.append(val)
    else:
        raise CommunityValidationError("External links must be a list of URLs.")

    if len(candidates) > _MAX_EXTERNAL_LINKS_PER_POST:
        raise CommunityValidationError(
            f"A maximum of {_MAX_EXTERNAL_LINKS_PER_POST} external links is allowed per post."
        )

    validated: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for raw_url in candidates:
        parsed = urlsplit(raw_url)
        if parsed.scheme.lower() != "https" or not parsed.netloc:
            raise CommunityValidationError(
                "External links must use https:// and point to YouTube or Instagram."
            )
        if parsed.username or parsed.password or parsed.port is not None:
            raise CommunityValidationError("External link contains an unsupported host format.")

        host = (parsed.hostname or "").lower()
        canonical_url: str | None = None
        platform: str | None = None

        if host in _YOUTUBE_HOSTS:
            platform = "youtube"
            if host == "youtu.be":
                vid = parsed.path.lstrip("/").split("/")[0]
                if parsed.path.count("/") == 1 and _YOUTUBE_ID_RE.fullmatch(vid):
                    canonical_url = f"https://www.youtube.com/watch?v={vid}"
            elif parsed.path == "/watch":
                params = parse_qs(parsed.query, keep_blank_values=False)
                v_list = params.get("v", [])
                if len(v_list) == 1 and _YOUTUBE_ID_RE.fullmatch(v_list[0]):
                    canonical_url = f"https://www.youtube.com/watch?v={v_list[0]}"
            else:
                match = _YOUTUBE_PATH_RE.fullmatch(parsed.path)
                if match:
                    canonical_url = f"https://www.youtube.com/{match.group(1)}/{match.group(2)}"
        elif host in _INSTAGRAM_HOSTS:
            platform = "instagram"
            match = _INSTAGRAM_PATH_RE.fullmatch(parsed.path)
            if match:
                canonical_url = f"https://www.instagram.com/{match.group(1)}/{match.group(2)}/"
        else:
            raise CommunityValidationError(
                "Only approved YouTube and Instagram URLs are allowed."
            )

        if not canonical_url or not platform:
            raise CommunityValidationError(
                "Invalid YouTube video or Instagram post/reel URL format."
            )

        if canonical_url not in seen_urls:
            seen_urls.add(canonical_url)
            validated.append({"platform": platform, "url": canonical_url})

    return validated


# ------------------------------------------------------------------------------
# SECURE GRIDFS IMAGE PROCESSING & EXIF/GPS STRIPPING
# ------------------------------------------------------------------------------
def _extract_upload_payload(upload_item: Any) -> tuple[bytes, str, str, str]:
    """Normalize uploaded file dict or Werkzeug FileStorage without executing untrusted data."""
    alt_text_raw = "Community waste-management visual"
    if isinstance(upload_item, Mapping):
        raw_data = upload_item.get("bytes")
        if raw_data is None:
            raw_data = upload_item.get("data")
        filename = str(upload_item.get("filename") or "")
        content_type = str(upload_item.get("content_type") or "")
        if upload_item.get("alt_text"):
            alt_text_raw = str(upload_item.get("alt_text"))
    else:
        filename = str(getattr(upload_item, "filename", "") or "")
        content_type = str(
            getattr(upload_item, "content_type", "")
            or getattr(upload_item, "mimetype", "")
            or ""
        )
        stream = getattr(upload_item, "stream", None)
        if stream is not None and hasattr(stream, "seek"):
            stream.seek(0)
            raw_data = stream.read(Config.COMMUNITY_MAX_RAW_IMAGE_BYTES + 1)
        elif hasattr(upload_item, "read"):
            raw_data = upload_item.read(Config.COMMUNITY_MAX_RAW_IMAGE_BYTES + 1)
        else:
            raw_data = None

    if not isinstance(raw_data, (bytes, bytearray)) or len(raw_data) == 0:
        raise CommunityValidationError("Uploaded image file is empty.")

    return bytes(raw_data), filename.strip(), content_type.strip().lower(), alt_text_raw


def process_and_store_community_image(
    database: Database,
    upload_item: Any,
    *,
    uploaded_by: ObjectId,
    app_config: Any = None,
) -> dict[str, Any]:
    """
    Validate an uploaded image (JPEG, PNG, or WebP only), reject videos/SVGs,
    strip all EXIF/GPS metadata via clean bitmap re-encoding, enforce <= 2 MB output,
    and persist in MongoDB Atlas GridFS.
    """
    max_raw_bytes = _cfg_int(
        app_config, "COMMUNITY_MAX_RAW_IMAGE_BYTES", Config.COMMUNITY_MAX_RAW_IMAGE_BYTES
    )
    max_out_bytes = _cfg_int(
        app_config, "COMMUNITY_MAX_IMAGE_BYTES", Config.COMMUNITY_MAX_IMAGE_BYTES
    )

    raw_bytes, filename, declared_mime, alt_text_raw = _extract_upload_payload(upload_item)

    if declared_mime.startswith("video/") or any(
        filename.lower().endswith(ext) for ext in _DISALLOWED_UPLOAD_EXTENSIONS
    ):
        raise CommunityValidationError(
            "Direct video and SVG/HTML uploads are not allowed. Upload JPEG, PNG, or WebP images only."
        )
    if declared_mime and declared_mime in ("image/svg+xml", "text/html", "application/pdf"):
        raise CommunityValidationError("Only JPEG, PNG, and WebP images are permitted.")

    if len(raw_bytes) > max_raw_bytes:
        raise CommunityValidationError("Uploaded image exceeds the maximum input size limit.")

    try:
        alt_text = clean_plain_text(
            alt_text_raw, "alt_text", min_len=3, max_len=ALT_TEXT_MAX_LEN
        )
    except ValueError as exc:
        raise CommunityValidationError(str(exc)) from exc

    previous_pixel_limit = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = _MAX_IMAGE_PIXELS
    try:
        with Image.open(io.BytesIO(raw_bytes)) as probe:
            fmt = (probe.format or "").upper()
            if fmt not in _FORMAT_METADATA:
                raise CommunityValidationError(
                    "Unsupported image format. Only JPEG, PNG, and WebP are allowed."
                )
            probe.verify()

        with Image.open(io.BytesIO(raw_bytes)) as decoded:
            fmt = (decoded.format or "").upper()
            if fmt not in _FORMAT_METADATA:
                raise CommunityValidationError(
                    "Unsupported image format. Only JPEG, PNG, and WebP are allowed."
                )
            # Apply camera EXIF orientation visually before wiping all metadata tags.
            oriented = ImageOps.exif_transpose(decoded)
            mime_type, ext, target_mode = _FORMAT_METADATA[fmt]

            if fmt == "PNG":
                if oriented.mode not in ("RGB", "RGBA"):
                    converted = oriented.convert("RGBA" if "A" in oriented.getbands() else "RGB")
                else:
                    converted = oriented.copy()
            elif fmt == "WEBP":
                if oriented.mode not in ("RGB", "RGBA"):
                    converted = oriented.convert("RGBA" if "A" in oriented.getbands() else "RGB")
                else:
                    converted = oriented.copy()
            else:
                converted = oriented.convert("RGB")

            if max(converted.size) > _MAX_IMAGE_EDGE_PX:
                converted.thumbnail((_MAX_IMAGE_EDGE_PX, _MAX_IMAGE_EDGE_PX), Image.Resampling.LANCZOS)

            # Build a fresh Image surface with no EXIF, GPS, XMP, IPTC, or comment info.
            stripped = Image.new(converted.mode, converted.size)
            stripped.paste(converted)
            width, height = stripped.size

            processed_bytes = _encode_within_limit(stripped, fmt, max_out_bytes)
    except CommunityValidationError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError) as exc:
        raise CommunityValidationError(
            "Invalid or corrupted image file. Upload a valid JPEG, PNG, or WebP image."
        ) from exc
    finally:
        Image.MAX_IMAGE_PIXELS = previous_pixel_limit

    sha256_hex = hashlib.sha256(processed_bytes).hexdigest()
    safe_gridfs_name = f"community_{sha256_hex[:16]}.{ext}"
    bucket = GridFSBucket(database, bucket_name=COMMUNITY_IMAGES_BUCKET)
    now = utc_now()
    file_id = bucket.upload_from_stream(
        safe_gridfs_name,
        io.BytesIO(processed_bytes),
        metadata={
            "content_type": mime_type,
            "format": fmt,
            "width": int(width),
            "height": int(height),
            "byte_size": len(processed_bytes),
            "sha256": sha256_hex,
            "uploaded_by": uploaded_by,
            "created_at": now,
        },
    )

    return {
        "file_id": file_id,
        "content_type": mime_type,
        "width": int(width),
        "height": int(height),
        "byte_size": len(processed_bytes),
        "alt_text": alt_text,
    }


def _encode_within_limit(image: Image.Image, fmt: str, max_bytes: int) -> bytes:
    """Re-encode pixel image safely with zero metadata and enforce the 2 MB size cap."""
    if fmt == "PNG":
        buf = io.BytesIO()
        image.save(buf, format="PNG", optimize=True)
        out = buf.getvalue()
        if len(out) <= max_bytes:
            return out
        raise CommunityValidationError(
            "Processed PNG image exceeds the 2 MB limit. Please upload a smaller PNG or use JPEG/WebP."
        )

    for quality in (84, 74, 62, 50):
        buf = io.BytesIO()
        if fmt == "JPEG":
            image.save(buf, format="JPEG", quality=quality, optimize=True)
        else:
            image.save(buf, format="WEBP", quality=quality, method=4)
        out = buf.getvalue()
        if len(out) <= max_bytes:
            return out

    raise CommunityValidationError(
        "Processed image still exceeds the 2 MB limit. Please upload a smaller image."
    )


def read_community_image(
    database: Database,
    file_id: Any,
    *,
    viewer_user: Mapping[str, Any] | None = None,
) -> tuple[bytes, str, dict[str, Any]]:
    """
    Retrieve a GridFS image safely, enforcing that guests can only fetch images
    linked to admin-approved Community posts.
    """
    try:
        file_oid = coerce_object_id(file_id, "file_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Image not found.") from exc

    post_doc = database[COMMUNITY_POSTS_COLLECTION].find_one(
        {"images.file_id": file_oid},
        {"moderation_status": 1, "author_id": 1},
    )
    if post_doc is None:
        raise CommunityNotFoundError("Image not found.")

    status = post_doc.get("moderation_status")
    is_admin = isinstance(viewer_user, Mapping) and viewer_user.get("role") == "admin"
    is_author = (
        isinstance(viewer_user, Mapping)
        and viewer_user.get("id") == str(post_doc.get("author_id"))
    )
    if status != "approved" and not (is_admin or (is_author and status == "pending_review")):
        raise CommunityPermissionError("This image is not publicly available.")

    bucket = GridFSBucket(database, bucket_name=COMMUNITY_IMAGES_BUCKET)
    try:
        grid_out = bucket.open_download_stream(file_oid)
        data = grid_out.read()
    except NoFile as exc:
        raise CommunityNotFoundError("Image binary not found.") from exc

    metadata = dict(grid_out.metadata or {})
    content_type = str(metadata.get("content_type") or "application/octet-stream")
    if content_type not in ("image/jpeg", "image/png", "image/webp"):
        content_type = "application/octet-stream"
    return data, content_type, metadata


def _cleanup_uploaded_images(database: Database, image_refs: list[dict[str, Any]]) -> None:
    if not image_refs:
        return
    bucket = GridFSBucket(database, bucket_name=COMMUNITY_IMAGES_BUCKET)
    for item in image_refs:
        try:
            bucket.delete(item["file_id"])
        except Exception:
            pass


# ------------------------------------------------------------------------------
# PUBLIC SERIALIZERS (NEVER INCLUDE EMAIL, HASHES, OR RAW IPS)
# ------------------------------------------------------------------------------
def _serialize_post(doc: Mapping[str, Any], *, include_moderation_meta: bool = False) -> dict[str, Any]:
    serialized = {
        "id": str(doc["_id"]),
        "author_username": doc["author_username"],
        "title": doc["title"],
        "description": doc["description"],
        "category": doc["category"],
        "country_code": doc.get("country_code"),
        "images": [
            {
                "file_id": str(img["file_id"]),
                "content_type": img["content_type"],
                "width": img["width"],
                "height": img["height"],
                "byte_size": img["byte_size"],
                "alt_text": img["alt_text"],
            }
            for img in (doc.get("images") or [])
        ],
        "external_links": [
            {"platform": link["platform"], "url": link["url"]}
            for link in (doc.get("external_links") or [])
        ],
        "moderation_status": doc["moderation_status"],
        "good_count": int(doc.get("good_count", 0)),
        "bad_count": int(doc.get("bad_count", 0)),
        "comment_count": int(doc.get("comment_count", 0)),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }
    if include_moderation_meta:
        serialized["moderation_note"] = doc.get("moderation_note")
        serialized["report_count"] = int(doc.get("report_count", 0))
    return serialized


def _serialize_comment(doc: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": str(doc["_id"]),
        "post_id": str(doc["post_id"]),
        "parent_comment_id": (
            str(doc["parent_comment_id"]) if doc.get("parent_comment_id") else None
        ),
        "author_username": doc["author_username"],
        "body": doc["body"],
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


# ------------------------------------------------------------------------------
# POSTS, COMMENTS, VOTES WITH REASON, REPORTING & ADMIN MODERATION
# ------------------------------------------------------------------------------
def create_community_post(
    database: Database,
    *,
    author_user: Mapping[str, Any],
    title: str,
    description: str,
    category: str,
    country_code: str | None = None,
    uploaded_files: list[Any] | None = None,
    external_links: Any = None,
    app_config: Any = None,
) -> dict[str, Any]:
    """
    Create a new waste-management post requiring admin approval before publishing.
    """
    if not isinstance(author_user, Mapping) or author_user.get("status") != "active":
        raise CommunityPermissionError("Active login is required to create a post.")
    try:
        author_oid = coerce_object_id(author_user.get("id"), "author_id")
    except ValueError as exc:
        raise CommunityPermissionError("Invalid author session.") from exc

    clean_title = _validate_clean_non_spam_text(
        title, "title", min_len=5, max_len=140, multiline=False
    )
    clean_description = _validate_clean_non_spam_text(
        description, "description", min_len=20, max_len=4000, multiline=True
    )
    validated_links = validate_external_links(external_links)

    norm_cat = (category or "").strip().lower()
    recent_posts = list(
        database[COMMUNITY_POSTS_COLLECTION]
        .find({"author_id": author_oid, "title": clean_title})
        .sort([("created_at", DESCENDING)])
        .limit(1)
    )
    if recent_posts:
        latest_post = recent_posts[0]
        latest_created = latest_post.get("created_at")
        if latest_created is not None:
            if latest_created.tzinfo is None:
                latest_created = latest_created.replace(tzinfo=timezone.utc)
            age_secs = (utc_now() - latest_created).total_seconds()
            if (
                0 <= age_secs <= _DUPLICATE_SUBMISSION_WINDOW_SECONDS
                and latest_post.get("category") == norm_cat
                and latest_post.get("description") == clean_description
            ):
                raise CommunityConflictError(
                    "Duplicate submission blocked: you already submitted this exact post moments ago."
                )

    max_images = _cfg_int(
        app_config, "COMMUNITY_MAX_IMAGES_PER_POST", Config.COMMUNITY_MAX_IMAGES_PER_POST
    )
    files_list = [item for item in (uploaded_files or []) if item is not None]
    if len(files_list) > max_images:
        raise CommunityValidationError(
            f"You can attach up to {max_images} images per post."
        )

    stored_images: list[dict[str, Any]] = []
    try:
        for file_item in files_list:
            stored_images.append(
                process_and_store_community_image(
                    database,
                    file_item,
                    uploaded_by=author_oid,
                    app_config=app_config,
                )
            )

        post_doc = build_community_post_document(
            {
                "author_id": author_oid,
                "author_username": author_user["username"],
                "title": clean_title,
                "description": clean_description,
                "category": category,
                "country_code": country_code,
                "images": stored_images,
                "external_links": validated_links,
                "moderation_status": "pending_review",
            }
        )
        result = database[COMMUNITY_POSTS_COLLECTION].insert_one(post_doc)
        post_doc["_id"] = result.inserted_id
        return _serialize_post(post_doc)
    except CommunityError:
        _cleanup_uploaded_images(database, stored_images)
        raise
    except ValueError as exc:
        _cleanup_uploaded_images(database, stored_images)
        raise CommunityValidationError(str(exc)) from exc
    except Exception:
        _cleanup_uploaded_images(database, stored_images)
        raise


def list_approved_community_posts(
    database: Database,
    *,
    category: str = "",
    keyword: str = "",
    sort: str = "newest",
    page: int = 1,
    page_size: int = 20,
) -> dict[str, Any]:
    """Return publicly approved Community posts using indexed filters and safe projection."""
    query: dict[str, Any] = {"moderation_status": "approved"}
    clean_cat = (category or "").strip().lower()
    if clean_cat:
        if clean_cat not in COMMUNITY_WASTE_CATEGORIES:
            raise CommunityValidationError("Invalid waste-management category filter.")
        query["category"] = clean_cat

    clean_q = (keyword or "").strip()
    if clean_q:
        escaped = re.escape(clean_q[:80])
        query["$or"] = [
            {"title": {"$regex": escaped, "$options": "i"}},
            {"description": {"$regex": escaped, "$options": "i"}},
        ]

    sort_key = (sort or "newest").strip().lower()
    if sort_key == "top":
        sort_spec = [("good_count", DESCENDING), ("created_at", DESCENDING)]
    elif sort_key == "discussed":
        sort_spec = [("comment_count", DESCENDING), ("created_at", DESCENDING)]
    else:
        sort_spec = [("created_at", DESCENDING)]

    safe_page = max(1, int(page))
    safe_size = max(1, min(50, int(page_size)))
    skip_n = (safe_page - 1) * safe_size

    col = database[COMMUNITY_POSTS_COLLECTION]
    total = col.count_documents(query)
    docs = list(col.find(query).sort(sort_spec).skip(skip_n).limit(safe_size))
    return {
        "posts": [_serialize_post(doc) for doc in docs],
        "total": total,
        "page": safe_page,
        "page_size": safe_size,
    }


def list_member_recent_submissions(
    database: Database,
    *,
    author_user: Mapping[str, Any] | None,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Return a logged-in member's own recent submissions and moderation statuses safely."""
    if not isinstance(author_user, Mapping) or author_user.get("status") != "active":
        return []
    try:
        author_oid = coerce_object_id(author_user.get("id"), "author_id")
    except ValueError:
        return []

    docs = list(
        database[COMMUNITY_POSTS_COLLECTION]
        .find({"author_id": author_oid})
        .sort([("created_at", DESCENDING)])
        .limit(max(1, min(10, int(limit))))
    )
    items: list[dict[str, Any]] = []
    for doc in docs:
        status = str(doc.get("moderation_status") or "pending_review")
        items.append(
            {
                "id": str(doc["_id"]),
                "title": doc["title"],
                "category": doc["category"],
                "moderation_status": status,
                "created_at": doc["created_at"],
                "moderation_note": doc.get("moderation_note") if status != "approved" else None,
            }
        )
    return items


def get_community_post_detail(
    database: Database,
    post_id: Any,
    *,
    viewer_user: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Return one Community post if approved, or if viewed by its author/admin."""
    try:
        post_oid = coerce_object_id(post_id, "post_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community post not found.") from exc

    doc = database[COMMUNITY_POSTS_COLLECTION].find_one({"_id": post_oid})
    if doc is None:
        raise CommunityNotFoundError("Community post not found.")

    status = doc.get("moderation_status")
    is_admin = isinstance(viewer_user, Mapping) and viewer_user.get("role") == "admin"
    is_author = (
        isinstance(viewer_user, Mapping)
        and viewer_user.get("id") == str(doc.get("author_id"))
    )
    if status != "approved" and not (is_admin or is_author):
        raise CommunityNotFoundError("Community post not found.")

    return _serialize_post(doc, include_moderation_meta=is_admin)


def _recompute_post_comment_count(database: Database, post_oid: ObjectId) -> int:
    active_count = int(
        database[COMMUNITY_COMMENTS_COLLECTION].count_documents(
            {"post_id": post_oid, "moderation_status": "approved"}
        )
    )
    database[COMMUNITY_POSTS_COLLECTION].update_one(
        {"_id": post_oid},
        {"$set": {"comment_count": active_count, "updated_at": utc_now()}},
    )
    return active_count


def add_community_comment(
    database: Database,
    *,
    post_id: Any,
    author_user: Mapping[str, Any],
    body: str,
    parent_comment_id: Any = None,
) -> dict[str, Any]:
    """Publish a validated member comment or 1-level reply on an approved post."""
    if not isinstance(author_user, Mapping) or author_user.get("status") != "active":
        raise CommunityPermissionError("Please log in to post a comment.")
    try:
        author_oid = coerce_object_id(author_user.get("id"), "author_id")
    except ValueError as exc:
        raise CommunityPermissionError("Invalid user session.") from exc

    try:
        post_oid = coerce_object_id(post_id, "post_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community post not found.") from exc

    post_doc = database[COMMUNITY_POSTS_COLLECTION].find_one(
        {"_id": post_oid, "moderation_status": "approved"},
        {"_id": 1},
    )
    if post_doc is None:
        raise CommunityNotFoundError("Cannot comment on a post that is not publicly approved.")

    parent_oid = None
    if parent_comment_id is not None and str(parent_comment_id).strip():
        try:
            parent_oid = coerce_object_id(parent_comment_id, "parent_comment_id")
        except ValueError as exc:
            raise CommunityValidationError("Invalid parent comment reference.") from exc
        parent_doc = database[COMMUNITY_COMMENTS_COLLECTION].find_one(
            {
                "_id": parent_oid,
                "post_id": post_oid,
                "moderation_status": "approved",
            },
            {"parent_comment_id": 1},
        )
        if parent_doc is None:
            raise CommunityNotFoundError("Parent comment was not found on this post.")
        if parent_doc.get("parent_comment_id") is not None:
            raise CommunityValidationError("Replies are limited to one nested level.")

    clean_body = _validate_clean_non_spam_text(
        body, "body", min_len=2, max_len=1200, multiline=True
    )

    recent_comments = list(
        database[COMMUNITY_COMMENTS_COLLECTION]
        .find({"post_id": post_oid, "author_id": author_oid})
        .sort([("created_at", DESCENDING)])
        .limit(1)
    )
    if recent_comments:
        latest_c = recent_comments[0]
        latest_c_at = latest_c.get("created_at")
        if latest_c_at is not None:
            if latest_c_at.tzinfo is None:
                latest_c_at = latest_c_at.replace(tzinfo=timezone.utc)
            if (
                0 <= (utc_now() - latest_c_at).total_seconds() <= _DUPLICATE_SUBMISSION_WINDOW_SECONDS
                and latest_c.get("parent_comment_id") == parent_oid
                and latest_c.get("body") == clean_body
            ):
                raise CommunityConflictError(
                    "Duplicate comment blocked: your identical comment was already posted."
                )

    try:
        comment_doc = build_community_comment_document(
            {
                "post_id": post_oid,
                "parent_comment_id": parent_oid,
                "author_id": author_oid,
                "author_username": author_user["username"],
                "body": clean_body,
                "moderation_status": "approved",
            }
        )
    except ValueError as exc:
        raise CommunityValidationError(str(exc)) from exc

    res = database[COMMUNITY_COMMENTS_COLLECTION].insert_one(comment_doc)
    comment_doc["_id"] = res.inserted_id
    _recompute_post_comment_count(database, post_oid)
    return _serialize_comment(comment_doc)


def list_post_comments(database: Database, post_id: Any) -> list[dict[str, Any]]:
    """Return active public comments for an approved post in chronological order."""
    try:
        post_oid = coerce_object_id(post_id, "post_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community post not found.") from exc

    post_exists = database[COMMUNITY_POSTS_COLLECTION].find_one(
        {"_id": post_oid, "moderation_status": "approved"},
        {"_id": 1},
    )
    if post_exists is None:
        raise CommunityNotFoundError("Community post not found.")

    docs = list(
        database[COMMUNITY_COMMENTS_COLLECTION]
        .find({"post_id": post_oid, "moderation_status": "approved"})
        .sort([("created_at", ASCENDING)])
    )
    return [_serialize_comment(doc) for doc in docs]


def submit_post_vote(
    database: Database,
    *,
    post_id: Any,
    voter_user: Mapping[str, Any],
    vote: str,
    reason: str,
) -> dict[str, Any]:
    """
    Record or update a logged-in member's Good/Bad vote with a mandatory written reason.
    """
    if not isinstance(voter_user, Mapping) or voter_user.get("status") != "active":
        raise CommunityPermissionError("Please log in to vote on posts.")
    try:
        user_oid = coerce_object_id(voter_user.get("id"), "user_id")
        post_oid = coerce_object_id(post_id, "post_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community post not found.") from exc

    post_doc = database[COMMUNITY_POSTS_COLLECTION].find_one(
        {"_id": post_oid, "moderation_status": "approved"},
        {"_id": 1},
    )
    if post_doc is None:
        raise CommunityNotFoundError("Cannot vote on a post that is not publicly approved.")

    clean_reason = _validate_clean_non_spam_text(
        reason, "reason", min_len=10, max_len=500, multiline=True
    )
    try:
        vote_doc = build_community_vote_document(
            {
                "post_id": post_oid,
                "user_id": user_oid,
                "vote": vote,
                "reason": clean_reason,
            }
        )
    except ValueError as exc:
        raise CommunityValidationError(str(exc)) from exc

    votes_col = database[COMMUNITY_VOTES_COLLECTION]
    now = utc_now()
    votes_col.update_one(
        {"post_id": post_oid, "user_id": user_oid},
        {
            "$set": {
                "vote": vote_doc["vote"],
                "reason": vote_doc["reason"],
                "updated_at": now,
            },
            "$setOnInsert": {
                "post_id": post_oid,
                "user_id": user_oid,
                "created_at": now,
            },
        },
        upsert=True,
    )

    good_count = int(votes_col.count_documents({"post_id": post_oid, "vote": "good"}))
    bad_count = int(votes_col.count_documents({"post_id": post_oid, "vote": "bad"}))
    database[COMMUNITY_POSTS_COLLECTION].update_one(
        {"_id": post_oid},
        {
            "$set": {
                "good_count": good_count,
                "bad_count": bad_count,
                "updated_at": now,
            }
        },
    )

    return {
        "post_id": str(post_oid),
        "vote": vote_doc["vote"],
        "reason": vote_doc["reason"],
        "good_count": good_count,
        "bad_count": bad_count,
    }


def list_post_vote_reasons(database: Database, post_id: Any) -> dict[str, Any]:
    """Return vote totals and public written reasons for an approved post."""
    try:
        post_oid = coerce_object_id(post_id, "post_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community post not found.") from exc

    post_doc = database[COMMUNITY_POSTS_COLLECTION].find_one(
        {"_id": post_oid, "moderation_status": "approved"},
        {"good_count": 1, "bad_count": 1},
    )
    if post_doc is None:
        raise CommunityNotFoundError("Community post not found.")

    vote_docs = list(
        database[COMMUNITY_VOTES_COLLECTION]
        .find({"post_id": post_oid})
        .sort([("created_at", DESCENDING)])
    )
    user_ids = list({doc["user_id"] for doc in vote_docs})
    username_map: dict[ObjectId, str] = {}
    if user_ids:
        for u in database[COMMUNITY_USERS_COLLECTION].find(
            {"_id": {"$in": user_ids}},
            {"username": 1},
        ):
            username_map[u["_id"]] = u["username"]

    return {
        "good_count": int(post_doc.get("good_count", 0)),
        "bad_count": int(post_doc.get("bad_count", 0)),
        "reasons": [
            {
                "vote": v["vote"],
                "reason": v["reason"],
                "username": username_map.get(v["user_id"], "Member"),
                "created_at": v["created_at"],
            }
            for v in vote_docs
        ],
    }


def submit_content_report(
    database: Database,
    *,
    target_type: str,
    target_id: Any,
    reason_category: str,
    details: str = "",
    viewer_user: Mapping[str, Any] | None = None,
    client_ip: str | None = None,
    app_config: Any = None,
) -> dict[str, Any]:
    """
    Submit a post or comment report. Logged-in users are keyed by user ID; guests are
    allowed with HMAC-hashed IP rate limiting so raw IP addresses are never stored.
    """
    clean_type = (target_type or "").strip().lower()
    if clean_type not in ("post", "comment"):
        raise CommunityValidationError("Report target_type must be 'post' or 'comment'.")

    try:
        target_oid = coerce_object_id(target_id, "target_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Reported content not found.") from exc

    if clean_type == "post":
        target_col = database[COMMUNITY_POSTS_COLLECTION]
        target_doc = target_col.find_one(
            {"_id": target_oid, "moderation_status": "approved"},
            {"_id": 1},
        )
        if target_doc is None:
            raise CommunityNotFoundError("Reported post not found.")
    else:
        target_col = database[COMMUNITY_COMMENTS_COLLECTION]
        target_doc = target_col.find_one(
            {"_id": target_oid, "moderation_status": "approved"},
            {"_id": 1, "post_id": 1},
        )
        if target_doc is None:
            raise CommunityNotFoundError("Reported comment not found.")

    clean_details = ""
    if details and str(details).strip():
        clean_details = _validate_clean_non_spam_text(
            details, "details", min_len=2, max_len=REPORT_DETAILS_MAX_LEN, multiline=True
        )

    is_member = isinstance(viewer_user, Mapping) and viewer_user.get("status") == "active"
    if is_member:
        reporter_oid = coerce_object_id(viewer_user["id"], "reporter_id")
        reporter_key = f"user:{reporter_oid}"
        reporter_is_guest = False
    else:
        secret_key = _cfg_str(app_config, "SECRET_KEY", Config.SECRET_KEY)
        max_reports = _cfg_int(
            app_config,
            "COMMUNITY_GUEST_REPORT_MAX_ATTEMPTS",
            Config.COMMUNITY_GUEST_REPORT_MAX_ATTEMPTS,
        )
        window_seconds = _cfg_int(
            app_config,
            "COMMUNITY_GUEST_REPORT_WINDOW_SECONDS",
            Config.COMMUNITY_GUEST_REPORT_WINDOW_SECONDS,
        )
        key_hash = check_and_increment_rate_limit(
            database,
            action="guest_report",
            raw_identifier=client_ip or "unknown",
            max_attempts=max_reports,
            window_seconds=window_seconds,
            secret_key=secret_key,
        )
        reporter_key = f"guest:{key_hash}"
        reporter_is_guest = True

    try:
        report_doc = build_community_report_document(
            {
                "target_type": clean_type,
                "target_id": target_oid,
                "reporter_key": reporter_key,
                "reporter_is_guest": reporter_is_guest,
                "reason_category": reason_category,
                "details": clean_details,
                "status": "open",
            }
        )
    except ValueError as exc:
        raise CommunityValidationError(str(exc)) from exc

    reports_col = database[COMMUNITY_REPORTS_COLLECTION]
    if reports_col.find_one(
        {
            "target_type": clean_type,
            "target_id": target_oid,
            "reporter_key": reporter_key,
        },
        {"_id": 1},
    ):
        raise CommunityConflictError("You have already reported this item.")

    try:
        res = reports_col.insert_one(report_doc)
    except DuplicateKeyError as exc:
        raise CommunityConflictError("You have already reported this item.") from exc

    open_count = int(
        reports_col.count_documents(
            {"target_type": clean_type, "target_id": target_oid, "status": "open"}
        )
    )
    target_col.update_one(
        {"_id": target_oid},
        {"$set": {"report_count": open_count, "updated_at": utc_now()}},
    )

    return {
        "id": str(res.inserted_id),
        "target_type": clean_type,
        "target_id": str(target_oid),
        "reason_category": report_doc["reason_category"],
        "status": "open",
    }


# ------------------------------------------------------------------------------
# ADMIN MODERATION QUEUE & DECISIONS
# ------------------------------------------------------------------------------
def list_admin_moderation_queue(
    database: Database,
    *,
    admin_user: Mapping[str, Any],
) -> dict[str, Any]:
    """Return pending posts and open reports (including reported comments) for admin review."""
    _ensure_admin_actor(admin_user)

    pending_docs = list(
        database[COMMUNITY_POSTS_COLLECTION]
        .find({"moderation_status": "pending_review"})
        .sort([("created_at", ASCENDING)])
    )
    open_report_docs = list(
        database[COMMUNITY_REPORTS_COLLECTION]
        .find({"status": "open"})
        .sort([("created_at", DESCENDING)])
    )

    reported_post_ids = [
        r["target_id"] for r in open_report_docs if r["target_type"] == "post"
    ]
    reported_comment_ids = [
        r["target_id"] for r in open_report_docs if r["target_type"] == "comment"
    ]

    post_lookup: dict[ObjectId, dict[str, Any]] = {}
    if reported_post_ids:
        for doc in database[COMMUNITY_POSTS_COLLECTION].find({"_id": {"$in": reported_post_ids}}):
            post_lookup[doc["_id"]] = doc

    comment_lookup: dict[ObjectId, dict[str, Any]] = {}
    if reported_comment_ids:
        for doc in database[COMMUNITY_COMMENTS_COLLECTION].find(
            {"_id": {"$in": reported_comment_ids}}
        ):
            comment_lookup[doc["_id"]] = doc

    enriched_reports: list[dict[str, Any]] = []
    for report in open_report_docs:
        item: dict[str, Any] = {
            "id": str(report["_id"]),
            "target_type": report["target_type"],
            "target_id": str(report["target_id"]),
            "reason_category": report["reason_category"],
            "details": report.get("details"),
            "reporter_is_guest": bool(report.get("reporter_is_guest")),
            "status": report["status"],
            "created_at": report["created_at"],
        }
        if report["target_type"] == "post" and report["target_id"] in post_lookup:
            post_ref = post_lookup[report["target_id"]]
            item["target_preview"] = {
                "title": post_ref["title"],
                "author_username": post_ref["author_username"],
                "moderation_status": post_ref["moderation_status"],
            }
        elif report["target_type"] == "comment" and report["target_id"] in comment_lookup:
            comment_ref = comment_lookup[report["target_id"]]
            item["target_preview"] = {
                "post_id": str(comment_ref["post_id"]),
                "body": comment_ref["body"],
                "author_username": comment_ref["author_username"],
                "moderation_status": comment_ref["moderation_status"],
            }
        enriched_reports.append(item)

    return {
        "pending_posts": [
            _serialize_post(doc, include_moderation_meta=True) for doc in pending_docs
        ],
        "open_reports": enriched_reports,
    }


def moderate_community_post(
    database: Database,
    *,
    post_id: Any,
    admin_user: Mapping[str, Any],
    decision: str,
    note: str = "",
) -> dict[str, Any]:
    """Approve, reject, or remove a Community post and update matching open reports."""
    admin_oid = _ensure_admin_actor(admin_user)
    clean_decision = (decision or "").strip().lower()
    if clean_decision not in ("approved", "rejected", "removed"):
        raise CommunityValidationError(
            "Post moderation decision must be 'approved', 'rejected', or 'removed'."
        )

    try:
        post_oid = coerce_object_id(post_id, "post_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community post not found.") from exc

    clean_note = (
        clean_plain_text(
            note, "moderation_note", min_len=0, max_len=MODERATION_NOTE_MAX_LEN, allow_empty=True
        )
        or None
    )
    now = utc_now()
    posts_col = database[COMMUNITY_POSTS_COLLECTION]
    existing = posts_col.find_one({"_id": post_oid})
    if existing is None:
        raise CommunityNotFoundError("Community post not found.")

    posts_col.update_one(
        {"_id": post_oid},
        {
            "$set": {
                "moderation_status": clean_decision,
                "moderation_note": clean_note,
                "moderated_by": admin_oid,
                "moderated_at": now,
                "updated_at": now,
            }
        },
    )

    if clean_decision in ("rejected", "removed"):
        database[COMMUNITY_REPORTS_COLLECTION].update_many(
            {"target_type": "post", "target_id": post_oid, "status": "open"},
            {
                "$set": {
                    "status": "actioned_removed",
                    "reviewed_by": admin_oid,
                    "reviewed_at": now,
                    "resolution_note": clean_note,
                    "updated_at": now,
                }
            },
        )
        posts_col.update_one({"_id": post_oid}, {"$set": {"report_count": 0}})

    updated = posts_col.find_one({"_id": post_oid})
    return _serialize_post(updated, include_moderation_meta=True)


def moderate_community_comment(
    database: Database,
    *,
    comment_id: Any,
    admin_user: Mapping[str, Any],
    decision: str,
    note: str = "",
) -> dict[str, Any]:
    """Approve or remove a Community comment/reply and update post counts & reports."""
    admin_oid = _ensure_admin_actor(admin_user)
    clean_decision = (decision or "").strip().lower()
    if clean_decision not in ("approved", "removed"):
        raise CommunityValidationError(
            "Comment moderation decision must be 'approved' or 'removed'."
        )

    try:
        comment_oid = coerce_object_id(comment_id, "comment_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community comment not found.") from exc

    comments_col = database[COMMUNITY_COMMENTS_COLLECTION]
    existing = comments_col.find_one({"_id": comment_oid})
    if existing is None:
        raise CommunityNotFoundError("Community comment not found.")

    clean_note = (
        clean_plain_text(
            note, "moderation_note", min_len=0, max_len=MODERATION_NOTE_MAX_LEN, allow_empty=True
        )
        or None
    )
    now = utc_now()
    comments_col.update_one(
        {"_id": comment_oid},
        {
            "$set": {
                "moderation_status": clean_decision,
                "moderation_note": clean_note,
                "moderated_by": admin_oid,
                "moderated_at": now,
                "updated_at": now,
            }
        },
    )

    if clean_decision == "removed":
        database[COMMUNITY_REPORTS_COLLECTION].update_many(
            {"target_type": "comment", "target_id": comment_oid, "status": "open"},
            {
                "$set": {
                    "status": "actioned_removed",
                    "reviewed_by": admin_oid,
                    "reviewed_at": now,
                    "resolution_note": clean_note,
                    "updated_at": now,
                }
            },
        )
        comments_col.update_one({"_id": comment_oid}, {"$set": {"report_count": 0}})

    _recompute_post_comment_count(database, existing["post_id"])
    updated = comments_col.find_one({"_id": comment_oid})
    serialized = _serialize_comment(updated)
    serialized["moderation_status"] = updated["moderation_status"]
    return serialized


def resolve_community_report(
    database: Database,
    *,
    report_id: Any,
    admin_user: Mapping[str, Any],
    action: str,
    note: str = "",
) -> dict[str, Any]:
    """
    Resolve an open report either by removing the reported post/comment or dismissing
    the report as unfounded.
    """
    admin_oid = _ensure_admin_actor(admin_user)
    clean_action = (action or "").strip().lower()
    if clean_action not in ("remove_target", "dismiss"):
        raise CommunityValidationError(
            "Report resolution action must be 'remove_target' or 'dismiss'."
        )

    try:
        report_oid = coerce_object_id(report_id, "report_id")
    except ValueError as exc:
        raise CommunityNotFoundError("Community report not found.") from exc

    reports_col = database[COMMUNITY_REPORTS_COLLECTION]
    report = reports_col.find_one({"_id": report_oid})
    if report is None:
        raise CommunityNotFoundError("Community report not found.")

    if clean_action == "remove_target":
        if report["target_type"] == "post":
            moderate_community_post(
                database,
                post_id=report["target_id"],
                admin_user=admin_user,
                decision="removed",
                note=note or "Removed following report review.",
            )
        else:
            moderate_community_comment(
                database,
                comment_id=report["target_id"],
                admin_user=admin_user,
                decision="removed",
                note=note or "Removed following report review.",
            )
        updated = reports_col.find_one({"_id": report_oid})
        return {"id": str(updated["_id"]), "status": updated["status"]}

    now = utc_now()
    clean_note = (
        clean_plain_text(
            note, "resolution_note", min_len=0, max_len=MODERATION_NOTE_MAX_LEN, allow_empty=True
        )
        or None
    )
    reports_col.update_one(
        {"_id": report_oid},
        {
            "$set": {
                "status": "dismissed",
                "reviewed_by": admin_oid,
                "reviewed_at": now,
                "resolution_note": clean_note,
                "updated_at": now,
            }
        },
    )

    open_remaining = int(
        reports_col.count_documents(
            {
                "target_type": report["target_type"],
                "target_id": report["target_id"],
                "status": "open",
            }
        )
    )
    target_col = (
        database[COMMUNITY_POSTS_COLLECTION]
        if report["target_type"] == "post"
        else database[COMMUNITY_COMMENTS_COLLECTION]
    )
    target_col.update_one(
        {"_id": report["target_id"]},
        {"$set": {"report_count": open_remaining, "updated_at": now}},
    )

    return {"id": str(report_oid), "status": "dismissed"}
