"""
tests/test_community_phase1.py - Isolated tests for SMSI Community Phase 1 foundation.

Safety & isolation:
- Uses an isolated in-memory PyMongo/GridFS fake database implementing unique
  constraints, queries, projections, sorting, pagination, and updates—never
  connecting to or modifying production MongoDB Atlas data.
- Tests never print, commit, or use real credentials.
"""

from __future__ import annotations

import copy
import io
import re
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

from bson import ObjectId
from gridfs.errors import NoFile
from PIL import Image
from pymongo import DESCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash

from db.community_schemas import (
    COMMUNITY_COMMENTS_COLLECTION,
    COMMUNITY_IMAGES_BUCKET,
    COMMUNITY_PASSWORD_RESETS_COLLECTION,
    COMMUNITY_POSTS_COLLECTION,
    COMMUNITY_RATE_LIMITS_COLLECTION,
    COMMUNITY_REPORTS_COLLECTION,
    COMMUNITY_USERS_COLLECTION,
    COMMUNITY_VOTES_COLLECTION,
)
from db.init_db import ensure_community_database
from services.auth_service import (
    AuthValidationError,
    AuthenticationFailedError,
    AuthorizationError,
    CsrfValidationError,
    RateLimitExceededError,
    authenticate_community_user,
    bootstrap_community_admin,
    get_current_community_user,
    get_or_create_csrf_token,
    hash_client_identifier,
    login_user_session,
    logout_user_session,
    register_community_user,
    require_community_admin,
    require_community_member,
    validate_csrf_token,
)
from services.community_service import (
    CommunityConflictError,
    CommunityNotFoundError,
    CommunityPermissionError,
    CommunityValidationError,
    add_community_comment,
    create_community_post,
    get_community_post_detail,
    list_admin_moderation_queue,
    list_approved_community_posts,
    list_post_comments,
    list_post_vote_reasons,
    moderate_community_comment,
    moderate_community_post,
    read_community_image,
    resolve_community_report,
    submit_content_report,
    submit_post_vote,
    validate_external_links,
)


# ------------------------------------------------------------------------------
# ISOLATED IN-MEMORY MONGODB + GRIDFS TEST DOUBLE
# ------------------------------------------------------------------------------
def _get_nested(doc: dict, dotted_key: str):
    cur = doc
    for part in dotted_key.split("."):
        if isinstance(cur, list):
            return [item.get(part) for item in cur if isinstance(item, dict) and part in item]
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _matches_filter(doc: dict, filt: dict) -> bool:
    for key, expected in filt.items():
        if key == "$or":
            if not any(_matches_filter(doc, clause) for clause in expected):
                return False
            continue
        actual = _get_nested(doc, key)
        if isinstance(expected, dict):
            for op, val in expected.items():
                if op == "$in":
                    if isinstance(actual, list):
                        if not any(x in val for x in actual):
                            return False
                    elif actual not in val:
                        return False
                elif op == "$lte":
                    if actual is None or not (actual <= val):
                        return False
                elif op == "$lt":
                    if actual is None or not (actual < val):
                        return False
                elif op == "$gt":
                    if actual is None or not (actual > val):
                        return False
                elif op == "$ne":
                    if actual == val:
                        return False
                elif op == "$regex":
                    flags = re.IGNORECASE if "i" in expected.get("$options", "") else 0
                    if actual is None or not re.search(val, str(actual), flags):
                        return False
        else:
            if isinstance(actual, list):
                if expected not in actual:
                    return False
            elif actual != expected:
                return False
    return True


def _apply_projection(doc: dict, projection: dict | None) -> dict:
    if not projection:
        return copy.deepcopy(doc)
    include_keys = [k for k, v in projection.items() if v]
    exclude_keys = [k for k, v in projection.items() if not v]
    if include_keys:
        out = {"_id": copy.deepcopy(doc["_id"])}
        for key in include_keys:
            if key in doc:
                out[key] = copy.deepcopy(doc[key])
        return out
    out = copy.deepcopy(doc)
    for key in exclude_keys:
        out.pop(key, None)
    return out


class _FakeCursor:
    def __init__(self, docs: list[dict], projection: dict | None = None):
        self._docs = docs
        self._projection = projection

    def sort(self, specs):
        for field, direction in reversed(specs):
            reverse = direction == DESCENDING
            self._docs.sort(key=lambda d: d.get(field), reverse=reverse)
        return self

    def skip(self, count: int):
        self._docs = self._docs[count:]
        return self

    def limit(self, count: int):
        self._docs = self._docs[:count]
        return self

    def __iter__(self):
        return iter(_apply_projection(d, self._projection) for d in self._docs)


class _FakeUpdateResult:
    def __init__(self, matched_count: int, modified_count: int, upserted_id=None):
        self.matched_count = matched_count
        self.modified_count = modified_count
        self.upserted_id = upserted_id


class _FakeInsertResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


class _FakeCollection:
    def __init__(self, name: str):
        self.name = name
        self._docs: list[dict] = []
        self._indexes: dict[str, dict] = {}

    def create_index(self, keys, name: str, unique: bool = False, **kwargs):
        self._indexes[name] = {"keys": list(keys), "unique": unique, **kwargs}
        return name

    def index_information(self):
        return copy.deepcopy(self._indexes)

    def _matches_partial(doc: dict, partial_expr: dict | None) -> bool:
        if not partial_expr:
            return True
        for field, cond in partial_expr.items():
            if isinstance(cond, dict) and cond.get("$type") == "string":
                if not isinstance(doc.get(field), str):
                    return False
        return True

    def _check_unique(self, candidate: dict, ignore_id=None):
        for idx in self._indexes.values():
            if not idx.get("unique"):
                continue
            partial_expr = idx.get("partialFilterExpression")
            if not _FakeCollection._matches_partial(candidate, partial_expr):
                continue
            key_fields = [k for k, _ in idx["keys"]]
            cand_tuple = tuple(candidate.get(f) for f in key_fields)
            for existing in self._docs:
                if ignore_id is not None and existing["_id"] == ignore_id:
                    continue
                if not _FakeCollection._matches_partial(existing, partial_expr):
                    continue
                if tuple(existing.get(f) for f in key_fields) == cand_tuple:
                    raise DuplicateKeyError("Duplicate key error in fake collection")

    def insert_one(self, doc: dict):
        stored = copy.deepcopy(doc)
        stored.setdefault("_id", ObjectId())
        self._check_unique(stored)
        self._docs.append(stored)
        return _FakeInsertResult(stored["_id"])

    def find_one(self, filt: dict, projection: dict | None = None):
        for doc in self._docs:
            if _matches_filter(doc, filt):
                return _apply_projection(doc, projection)
        return None

    def find(self, filt: dict | None = None, projection: dict | None = None):
        matched = [
            copy.deepcopy(d) for d in self._docs if _matches_filter(d, filt or {})
        ]
        return _FakeCursor(matched, projection)

    def count_documents(self, filt: dict | None = None) -> int:
        return sum(1 for d in self._docs if _matches_filter(d, filt or {}))

    def _apply_update(self, doc: dict, update: dict):
        for k, v in (update.get("$set") or {}).items():
            doc[k] = copy.deepcopy(v)
        for k, v in (update.get("$inc") or {}).items():
            doc[k] = doc.get(k, 0) + v

    def update_one(self, filt: dict, update: dict, upsert: bool = False):
        for doc in self._docs:
            if _matches_filter(doc, filt):
                self._apply_update(doc, update)
                self._check_unique(doc, ignore_id=doc["_id"])
                return _FakeUpdateResult(1, 1)
        if not upsert:
            return _FakeUpdateResult(0, 0)
        new_doc = {"_id": ObjectId()}
        for k, v in (update.get("$setOnInsert") or {}).items():
            new_doc[k] = copy.deepcopy(v)
        self._apply_update(new_doc, update)
        self._check_unique(new_doc)
        self._docs.append(new_doc)
        return _FakeUpdateResult(0, 0, upserted_id=new_doc["_id"])

    def update_many(self, filt: dict, update: dict):
        modified = 0
        for doc in self._docs:
            if _matches_filter(doc, filt):
                self._apply_update(doc, update)
                modified += 1
        return _FakeUpdateResult(modified, modified)

    def find_one_and_update(
        self,
        filt: dict,
        update: dict,
        return_document=ReturnDocument.BEFORE,
        projection: dict | None = None,
    ):
        for doc in self._docs:
            if _matches_filter(doc, filt):
                before = copy.deepcopy(doc)
                self._apply_update(doc, update)
                self._check_unique(doc, ignore_id=doc["_id"])
                target = doc if return_document == ReturnDocument.AFTER else before
                return _apply_projection(target, projection)
        return None

    def delete_one(self, filt: dict):
        for idx, doc in enumerate(self._docs):
            if _matches_filter(doc, filt):
                del self._docs[idx]
                return MagicMock(deleted_count=1)
        return MagicMock(deleted_count=0)


class _FakeGridOut:
    def __init__(self, data: bytes, metadata: dict):
        self._data = data
        self.metadata = copy.deepcopy(metadata)

    def read(self) -> bytes:
        return self._data


class _FakeGridFSBucket:
    def __init__(self, database: "_FakeDatabase", bucket_name: str = COMMUNITY_IMAGES_BUCKET):
        self._store = database._gridfs.setdefault(bucket_name, {})

    def upload_from_stream(self, filename: str, stream, metadata: dict | None = None):
        file_id = ObjectId()
        self._store[file_id] = {
            "filename": filename,
            "data": stream.read(),
            "metadata": copy.deepcopy(metadata or {}),
        }
        return file_id

    def open_download_stream(self, file_id: ObjectId):
        if file_id not in self._store:
            raise NoFile()
        entry = self._store[file_id]
        return _FakeGridOut(entry["data"], entry["metadata"])

    def delete(self, file_id: ObjectId):
        if file_id not in self._store:
            raise NoFile()
        del self._store[file_id]


class _FakeDatabase:
    def __init__(self, name: str = "smsi_community_test_db"):
        self.name = name
        self._collections: dict[str, _FakeCollection] = {}
        self._validators: dict[str, dict] = {}
        self._gridfs: dict[str, dict[ObjectId, dict]] = {}

    def list_collection_names(self) -> list[str]:
        return list(self._collections.keys())

    def create_collection(self, name: str, **kwargs):
        col = _FakeCollection(name)
        self._collections[name] = col
        self._validators[name] = kwargs
        return col

    def command(self, cmd: dict):
        if "collMod" in cmd:
            name = cmd["collMod"]
            if name in self._collections:
                self._validators[name] = cmd
                return {"ok": 1}
        raise ValueError(f"Unsupported command in fake db: {cmd}")

    def __getitem__(self, name: str) -> _FakeCollection:
        if name not in self._collections:
            self._collections[name] = _FakeCollection(name)
        return self._collections[name]


# ------------------------------------------------------------------------------
# HELPER FACTORIES FOR TEST IMAGES
# ------------------------------------------------------------------------------
def _make_jpeg_with_gps_exif(width: int = 80, height: int = 60) -> bytes:
    img = Image.new("RGB", (width, height), (20, 92, 64))
    exif = img.getexif()
    exif[271] = "TestPhoneBrand"
    exif[272] = "ModelX"
    exif[34853] = {1: "N", 2: (28.0, 36.0, 0.0), 3: "E", 4: (77.0, 12.0, 0.0)}
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif.tobytes(), quality=90)
    return buf.getvalue()


def _make_png_rgba(width: int = 50, height: int = 40) -> bytes:
    img = Image.new("RGBA", (width, height), (20, 92, 64, 180))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_webp(width: int = 50, height: int = 40) -> bytes:
    img = Image.new("RGB", (width, height), (38, 115, 79))
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=85)
    return buf.getvalue()


# ------------------------------------------------------------------------------
# TEST SUITE
# ------------------------------------------------------------------------------
class CommunityPhase1Tests(unittest.TestCase):
    def setUp(self):
        self.db = _FakeDatabase()
        ensure_community_database(self.db)
        self.gridfs_patch = patch(
            "services.community_service.GridFSBucket",
            side_effect=lambda database, bucket_name=COMMUNITY_IMAGES_BUCKET: _FakeGridFSBucket(
                database, bucket_name=bucket_name
            ),
        )
        self.gridfs_patch.start()
        self.addCleanup(self.gridfs_patch.stop)

    def test_01_idempotent_collection_validator_and_index_setup(self):
        summary = ensure_community_database(self.db)
        expected_cols = {
            COMMUNITY_USERS_COLLECTION,
            COMMUNITY_POSTS_COLLECTION,
            COMMUNITY_COMMENTS_COLLECTION,
            COMMUNITY_VOTES_COLLECTION,
            COMMUNITY_REPORTS_COLLECTION,
            COMMUNITY_RATE_LIMITS_COLLECTION,
            COMMUNITY_PASSWORD_RESETS_COLLECTION,
        }
        self.assertEqual(set(summary["collections"].keys()), expected_cols)
        for col_name in expected_cols:
            self.assertFalse(summary["collections"][col_name]["newly_created"])
            self.assertEqual(self.db._validators[col_name]["validationLevel"], "strict")
            self.assertEqual(self.db._validators[col_name]["validationAction"], "error")

        rate_indexes = self.db[COMMUNITY_RATE_LIMITS_COLLECTION].index_information()
        self.assertIn("ttl_community_rate_limit_expires", rate_indexes)
        self.assertEqual(rate_indexes["ttl_community_rate_limit_expires"]["expireAfterSeconds"], 0)
        reset_indexes = self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].index_information()
        self.assertIn("uq_community_pw_reset_token_hash", reset_indexes)
        self.assertIn("ttl_community_pw_reset_expires", reset_indexes)
        self.assertEqual(reset_indexes["ttl_community_pw_reset_expires"]["expireAfterSeconds"], 0)
        self.assertIn("uq_community_vote_post_user", self.db[COMMUNITY_VOTES_COLLECTION].index_information())
        self.assertIn(
            "uq_community_report_target_reporter",
            self.db[COMMUNITY_REPORTS_COLLECTION].index_information(),
        )

    def test_02_registration_private_email_and_login_rate_limiting(self):
        user = register_community_user(
            self.db,
            username="EcoResearcher_1",
            email="PrivateUser@Example.Org",
            password="CleanPlanet2026",
            country_code="in",
        )
        self.assertEqual(user["username"], "EcoResearcher_1")
        self.assertEqual(user["role"], "member")
        self.assertEqual(user["country_code"], "IN")
        self.assertNotIn("email", user)
        self.assertNotIn("email_lower", user)
        self.assertNotIn("password_hash", user)

        # Duplicate email or case-insensitive username rejected
        with self.assertRaises(AuthValidationError):
            register_community_user(
                self.db, username="AnotherName", email="privateuser@example.org", password="CleanPlanet2026"
            )
        with self.assertRaises(AuthValidationError):
            register_community_user(
                self.db, username="ecoresearcher_1", email="other@example.org", password="CleanPlanet2026"
            )

        cfg = {"SECRET_KEY": "test-secret-for-unit-tests", "COMMUNITY_LOGIN_MAX_ATTEMPTS": 3, "COMMUNITY_LOGIN_WINDOW_SECONDS": 300}
        raw_ip = "203.0.113.77"
        for _ in range(3):
            with self.assertRaises(AuthenticationFailedError):
                authenticate_community_user(
                    self.db, email="privateuser@example.org", password="WrongPassword99", client_ip=raw_ip, app_config=cfg
                )

        # Verify raw IP was NEVER saved inside MongoDB rate-limit documents
        for doc in self.db[COMMUNITY_RATE_LIMITS_COLLECTION].find():
            self.assertNotIn(raw_ip, str(doc))
            self.assertRegex(doc["key_hash"], r"^[a-f0-9]{64}$")

        with self.assertRaises(RateLimitExceededError):
            authenticate_community_user(
                self.db, email="privateuser@example.org", password="CleanPlanet2026", client_ip=raw_ip, app_config=cfg
            )

        # Clear/fresh IP authenticates cleanly and never leaks email
        authed = authenticate_community_user(
            self.db, email="privateuser@example.org", password="CleanPlanet2026", client_ip="198.51.100.12", app_config=cfg
        )
        self.assertEqual(authed["username"], "EcoResearcher_1")
        self.assertNotIn("email_lower", authed)

    def test_03_csrf_and_session_lifecycle(self):
        session_obj = {"lang": "hi"}
        token = get_or_create_csrf_token(session_obj)
        validate_csrf_token(session_obj, token)

        with self.assertRaises(CsrfValidationError):
            validate_csrf_token(session_obj, "bad-token")
        with self.assertRaises(CsrfValidationError):
            validate_csrf_token({}, token)

        member = register_community_user(
            self.db, username="SessionTester", email="sess@example.org", password="CleanPlanet2026"
        )
        login_user_session(session_obj, member)
        self.assertEqual(session_obj["lang"], "hi")
        self.assertNotEqual(session_obj["_community_csrf_token"], token)

        loaded = require_community_member(self.db, session_obj)
        self.assertEqual(loaded["username"], "SessionTester")
        with self.assertRaises(AuthorizationError):
            require_community_admin(self.db, session_obj)

        logout_user_session(session_obj)
        self.assertIsNone(get_current_community_user(self.db, session_obj))
        self.assertEqual(session_obj["lang"], "hi")

    def test_04_idempotent_admin_bootstrap_from_env_only(self):
        skipped = bootstrap_community_admin(self.db, app_config={}, allow_unconfigured=True)
        self.assertEqual(skipped["status"], "skipped_unconfigured")

        with self.assertRaises(AuthValidationError):
            bootstrap_community_admin(
                self.db,
                app_config={
                    "COMMUNITY_ADMIN_EMAIL": "admin@example.org",
                    "COMMUNITY_ADMIN_USERNAME": "smsi_admin",
                    "COMMUNITY_ADMIN_PASSWORD_HASH": "replace-with-hash",
                },
            )

        prehashed = generate_password_hash("VeryStrongEnvSecret#2026", method="scrypt")
        env_cfg = {
            "COMMUNITY_ADMIN_EMAIL": "moderator@smsi.example.org",
            "COMMUNITY_ADMIN_USERNAME": "smsi_admin",
            "COMMUNITY_ADMIN_PASSWORD_HASH": prehashed,
        }
        first = bootstrap_community_admin(self.db, app_config=env_cfg)
        self.assertEqual(first["status"], "created")
        self.assertEqual(first["role"], "admin")
        self.assertNotIn("password", str(first).lower())

        second = bootstrap_community_admin(self.db, app_config=env_cfg)
        self.assertEqual(second["status"], "verified_existing")
        self.assertEqual(self.db[COMMUNITY_USERS_COLLECTION].count_documents({"role": "admin"}), 1)

        admin_session = {}
        admin_user = authenticate_community_user(
            self.db, email="moderator@smsi.example.org", password="VeryStrongEnvSecret#2026", client_ip="127.0.0.1"
        )
        login_user_session(admin_session, admin_user)
        self.assertEqual(require_community_admin(self.db, admin_session)["role"], "admin")

    def test_05_post_pre_moderation_image_exif_stripping_and_link_validation(self):
        member = register_community_user(
            self.db, username="CompostBuilder", email="compost@example.org", password="CleanPlanet2026"
        )
        admin_hash = generate_password_hash("StrongModPass#2026", method="scrypt")
        bootstrap_community_admin(
            self.db,
            app_config={
                "COMMUNITY_ADMIN_EMAIL": "mod@example.org",
                "COMMUNITY_ADMIN_USERNAME": "LeadModerator",
                "COMMUNITY_ADMIN_PASSWORD_HASH": admin_hash,
            },
        )
        admin_user = authenticate_community_user(
            self.db, email="mod@example.org", password="StrongModPass#2026", client_ip="127.0.0.1"
        )

        # Validate allowed & disallowed external URLs
        links = validate_external_links(
            [
                "https://youtu.be/dQw4w9WgXcQ?t=12",
                "https://www.instagram.com/reel/CxYz12345/?igsh=trackingtoken",
            ]
        )
        self.assertEqual(
            links,
            [
                {"platform": "youtube", "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
                {"platform": "instagram", "url": "https://www.instagram.com/reel/CxYz12345/"},
            ],
        )
        for bad_url in (
            "http://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://vimeo.com/123456",
            "https://evil.example/redirect",
            "javascript:alert(1)",
        ):
            with self.assertRaises(CommunityValidationError):
                validate_external_links([bad_url])

        # Create post with JPEG (GPS EXIF), PNG (RGBA), and WebP
        post = create_community_post(
            self.db,
            author_user=member,
            title="Community Leaf Mulching Pit Guide",
            description="We built a ventilated leaf-composting enclosure using bamboo slats to cut wet waste burning.",
            category="composting",
            country_code="IN",
            uploaded_files=[
                {"bytes": _make_jpeg_with_gps_exif(), "filename": "pit.jpg", "content_type": "image/jpeg", "alt_text": "Bamboo leaf pit"},
                {"bytes": _make_png_rgba(), "filename": "diagram.png", "content_type": "image/png", "alt_text": "Airflow sketch"},
                {"bytes": _make_webp(), "filename": "result.webp", "content_type": "image/webp", "alt_text": "Finished compost"},
            ],
            external_links=["https://www.youtube.com/watch?v=abcDEF12345"],
        )
        self.assertEqual(post["moderation_status"], "pending_review")
        self.assertEqual(len(post["images"]), 3)
        self.assertEqual(list_approved_community_posts(self.db)["total"], 0)

        # Guest cannot view pending post or its images
        with self.assertRaises(CommunityNotFoundError):
            get_community_post_detail(self.db, post["id"], viewer_user=None)
        with self.assertRaises(CommunityPermissionError):
            read_community_image(self.db, post["images"][0]["file_id"], viewer_user=None)

        # Non-admin cannot approve posts
        with self.assertRaises(CommunityPermissionError):
            moderate_community_post(self.db, post_id=post["id"], admin_user=member, decision="approved")

        # Admin approves post -> visible publicly, images EXIF-free
        approved = moderate_community_post(
            self.db, post_id=post["id"], admin_user=admin_user, decision="approved", note="Verified waste guide"
        )
        self.assertEqual(approved["moderation_status"], "approved")
        self.assertEqual(list_approved_community_posts(self.db, category="composting")["total"], 1)

        img_bytes, content_type, meta = read_community_image(self.db, post["images"][0]["file_id"], viewer_user=None)
        self.assertEqual(content_type, "image/jpeg")
        self.assertLessEqual(len(img_bytes), 2 * 1024 * 1024)
        stripped_img = Image.open(io.BytesIO(img_bytes))
        self.assertEqual(len(stripped_img.getexif()), 0)
        self.assertNotIn("gps", str(stripped_img.info).lower())

        # Direct video, SVG, corrupt bytes, and >2 MB post-encoded PNG rejected cleanly
        for bad_file in (
            {"bytes": b"ftypmp42...", "filename": "clip.mp4", "content_type": "video/mp4"},
            {"bytes": b"<svg><script>alert(1)</script></svg>", "filename": "bad.svg", "content_type": "image/svg+xml"},
            {"bytes": b"not-an-image", "filename": "fake.jpg", "content_type": "image/jpeg"},
        ):
            with self.assertRaises(CommunityValidationError):
                create_community_post(
                    self.db,
                    author_user=member,
                    title="Invalid Upload Test Post",
                    description="Testing strict media rejection for videos, SVGs, and invalid binaries.",
                    category="recycling",
                    uploaded_files=[bad_file],
                )

        # Verify custom 2 MB byte limit enforcement using tiny app_config cap
        with self.assertRaises(CommunityValidationError):
            create_community_post(
                self.db,
                author_user=member,
                title="Oversized Image Rejection Test",
                description="Ensuring processed images above the configured byte limit are rejected cleanly.",
                category="recycling",
                uploaded_files=[{"bytes": _make_png_rgba(), "filename": "big.png", "content_type": "image/png"}],
                app_config={"COMMUNITY_MAX_IMAGE_BYTES": 100, "COMMUNITY_MAX_RAW_IMAGE_BYTES": 1024 * 1024},
            )

    def test_06_comments_votes_with_reason_guest_reports_and_admin_removal(self):
        member1 = register_community_user(
            self.db, username="SorterOne", email="s1@example.org", password="CleanPlanet2026"
        )
        member2 = register_community_user(
            self.db, username="SorterTwo", email="s2@example.org", password="CleanPlanet2026"
        )
        bootstrap_community_admin(
            self.db,
            app_config={
                "COMMUNITY_ADMIN_EMAIL": "admin@example.org",
                "COMMUNITY_ADMIN_USERNAME": "AdminOne",
                "COMMUNITY_ADMIN_PASSWORD_HASH": generate_password_hash("AdminSecret#2026", method="scrypt"),
            },
        )
        admin_user = authenticate_community_user(
            self.db, email="admin@example.org", password="AdminSecret#2026", client_ip="127.0.0.1"
        )

        post = create_community_post(
            self.db,
            author_user=member1,
            title="Household E-Waste Collection Box Idea",
            description="Using labeled ventilated bins at apartment entrances keeps batteries separated cleanly.",
            category="e-waste",
        )
        moderate_community_post(self.db, post_id=post["id"], admin_user=admin_user, decision="approved")

        # Voting requires login + written reason >= 10 chars
        with self.assertRaises(CommunityPermissionError):
            submit_post_vote(self.db, post_id=post["id"], voter_user=None, vote="good", reason="Clear practical design.")
        with self.assertRaises(CommunityValidationError):
            submit_post_vote(self.db, post_id=post["id"], voter_user=member2, vote="good", reason="Good")

        vote_res = submit_post_vote(
            self.db,
            post_id=post["id"],
            voter_user=member2,
            vote="good",
            reason="Clear separation reduces lithium battery fire risk in collection carts.",
        )
        self.assertEqual(vote_res["good_count"], 1)
        reasons = list_post_vote_reasons(self.db, post["id"])
        self.assertEqual(reasons["reasons"][0]["username"], "SorterTwo")
        self.assertNotIn("email", str(reasons))

        # Comments & 1-level replies publish directly; abuse links & depth > 1 rejected
        parent_comment = add_community_comment(
            self.db,
            post_id=post["id"],
            author_user=member2,
            body="We added tape over battery terminals before dropping them off.",
        )
        reply = add_community_comment(
            self.db,
            post_id=post["id"],
            author_user=member1,
            body="Great safety addition, especially for 9V cells.",
            parent_comment_id=parent_comment["id"],
        )
        self.assertEqual(reply["parent_comment_id"], parent_comment["id"])
        with self.assertRaises(CommunityValidationError):
            add_community_comment(
                self.db,
                post_id=post["id"],
                author_user=member2,
                body="Depth 2 test reply.",
                parent_comment_id=reply["id"],
            )
        with self.assertRaises(CommunityValidationError):
            add_community_comment(
                self.db,
                post_id=post["id"],
                author_user=member2,
                body="Buy cheap stuff at https://spam-domain.example",
            )

        self.assertEqual(len(list_post_comments(self.db, post["id"])), 2)

        # Guest report works without storing raw IP; duplicate report blocked; rate limit enforced
        guest_ip = "192.0.2.44"
        report_cfg = {
            "SECRET_KEY": "test-hmac-secret",
            "COMMUNITY_GUEST_REPORT_MAX_ATTEMPTS": 3,
            "COMMUNITY_GUEST_REPORT_WINDOW_SECONDS": 3600,
        }
        rep = submit_content_report(
            self.db,
            target_type="comment",
            target_id=reply["id"],
            reason_category="irrelevant",
            details="Off-topic reply test report.",
            viewer_user=None,
            client_ip=guest_ip,
            app_config=report_cfg,
        )
        self.assertEqual(rep["status"], "open")

        report_docs = list(self.db[COMMUNITY_REPORTS_COLLECTION].find())
        self.assertEqual(len(report_docs), 1)
        expected_hash = hash_client_identifier(guest_ip, "guest_report", "test-hmac-secret")
        self.assertEqual(report_docs[0]["reporter_key"], f"guest:{expected_hash}")
        self.assertNotIn(guest_ip, str(report_docs))

        with self.assertRaises(CommunityConflictError):
            submit_content_report(
                self.db,
                target_type="comment",
                target_id=reply["id"],
                reason_category="spam",
                viewer_user=None,
                client_ip=guest_ip,
                app_config=report_cfg,
            )

        # Second distinct target consumes 2nd guest report slot; 3rd hits rate limit
        submit_content_report(
            self.db,
            target_type="comment",
            target_id=parent_comment["id"],
            reason_category="spam",
            viewer_user=None,
            client_ip=guest_ip,
            app_config=report_cfg,
        )
        with self.assertRaises(RateLimitExceededError):
            submit_content_report(
                self.db,
                target_type="post",
                target_id=post["id"],
                reason_category="spam",
                viewer_user=None,
                client_ip=guest_ip,
                app_config=report_cfg,
            )

        # Admin moderation queue shows reported comment and removes it cleanly
        queue = list_admin_moderation_queue(self.db, admin_user=admin_user)
        self.assertEqual(len(queue["open_reports"]), 2)

        resolved = resolve_community_report(
            self.db,
            report_id=rep["id"],
            admin_user=admin_user,
            action="remove_target",
            note="Removed after review.",
        )
        self.assertEqual(resolved["status"], "actioned_removed")

        remaining_comments = list_post_comments(self.db, post["id"])
        self.assertEqual(len(remaining_comments), 1)
        self.assertEqual(remaining_comments[0]["id"], parent_comment["id"])
        updated_post = get_community_post_detail(self.db, post["id"])
        self.assertEqual(updated_post["comment_count"], 1)


if __name__ == "__main__":
    unittest.main()
