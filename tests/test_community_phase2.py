"""
tests/test_community_phase2.py - End-to-end Flask web & security tests for SMSI Community Phase 2.

Covers:
1. Community hub UI (heading, tagline, exact 3 lines, Create Post CTA, hidden empty ad slot).
2. Guest browsing, guest restrictions, CSRF 403 enforcement, and private email isolation.
3. Registration, login, logout (preserving language), and rate-limited guest reporting (429).
4. Authenticated post creation -> pending_review gating -> GridFS EXIF-stripped image serving.
5. Good/Bad voting with mandatory reason, comments, 1-level replies, and admin comment removal.
6. Admin moderation dashboard (pending posts + reported comments), strict 403 for non-admins.
7. EN/HI translations, Community CSS/JS isolation (community.js only on Community pages), GA4 presence.
"""

from __future__ import annotations

import io
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from werkzeug.security import generate_password_hash

from app import create_app
from db.community_schemas import (
    COMMUNITY_COMMENTS_COLLECTION,
    COMMUNITY_IMAGES_BUCKET,
    COMMUNITY_POSTS_COLLECTION,
    COMMUNITY_RATE_LIMITS_COLLECTION,
    COMMUNITY_REPORTS_COLLECTION,
)
from db.init_db import ensure_community_database
from services.auth_service import bootstrap_community_admin
from tests.test_community_phase1 import (
    _FakeDatabase,
    _FakeGridFSBucket,
    _make_jpeg_with_gps_exif,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _extract_csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert match is not None, "Expected CSRF token hidden input in HTML"
    return match.group(1)


class CommunityPhase2WebTests(unittest.TestCase):
    def setUp(self):
        self.db = _FakeDatabase()
        ensure_community_database(self.db)
        bootstrap_community_admin(
            self.db,
            app_config={
                "COMMUNITY_ADMIN_EMAIL": "admin.mod@smsi-test.org",
                "COMMUNITY_ADMIN_USERNAME": "SMSIModerator",
                "COMMUNITY_ADMIN_PASSWORD_HASH": generate_password_hash(
                    "AdminStrongPass#2026", method="scrypt"
                ),
            },
        )

        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["COMMUNITY_GUEST_REPORT_MAX_ATTEMPTS"] = 2
        self.app.config["COMMUNITY_GUEST_REPORT_WINDOW_SECONDS"] = 3600
        self.client = self.app.test_client()

        self.db_patch = patch("routes.community.get_database", return_value=self.db)
        self.app_db_patch = patch("app.get_database", return_value=self.db)
        self.gridfs_patch = patch(
            "services.community_service.GridFSBucket",
            side_effect=lambda database, bucket_name=COMMUNITY_IMAGES_BUCKET: _FakeGridFSBucket(
                database, bucket_name=bucket_name
            ),
        )
        self.db_patch.start()
        self.app_db_patch.start()
        self.gridfs_patch.start()
        self.addCleanup(self.db_patch.stop)
        self.addCleanup(self.app_db_patch.stop)
        self.addCleanup(self.gridfs_patch.stop)

    def _get_csrf(self, path: str = "/community") -> str:
        resp = self.client.get(path)
        self.assertEqual(resp.status_code, 200)
        return _extract_csrf_token(resp.get_data(as_text=True))

    def test_01_community_intro_hidden_ad_slot_hindi_and_asset_isolation(self):
        resp = self.client.get("/community")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")

        # Required heading, tagline, exact 3 lines, and Create Post CTA
        self.assertIn("SMSI Community", html)
        self.assertIn("Share ideas. Learn together. Create a cleaner future.", html)
        self.assertIn("Post waste-management ideas, projects, research and photos.", html)
        self.assertIn("Comment, exchange feedback and vote with a reason.", html)
        self.assertIn("Report irrelevant or harmful content and help keep this community useful.", html)
        self.assertIn('href="/community/new"', html)

        # No breadcrumb or browsing-as-guest banner on /community
        self.assertNotIn("Browsing as Guest", html)
        self.assertNotIn('class="breadcrumb"', html)
        self.assertIn("Latest Posts", html)
        self.assertIn('href="/community/auth/login"', html)
        self.assertIn('href="/community/auth/register"', html)

        # No empty advertisement slot or fake dummy posts on public hub
        self.assertNotIn('id="community-ad-slot"', html)
        self.assertNotIn("community-ad-card", html)
        self.assertIn("No approved community posts yet", html)

        # community.js loads on Community pages, GA4 loads cleanly in <head>
        self.assertIn("/static/js/community.js", html)
        self.assertIn("G-R0Y240JLXX", html)
        self.assertIn('href="/community"', html)

        # Hindi UI rendering
        hi_resp = self.client.get("/community?lang=hi")
        hi_html = hi_resp.get_data(as_text=True)
        self.assertEqual(hi_resp.status_code, 200)
        self.assertIn("SMSI समुदाय", hi_html)
        self.assertIn("विचार साझा करें। साथ सीखें। स्वच्छ भविष्य बनाएँ।", hi_html)
        self.assertIn("नई पोस्ट बनाएँ", hi_html)
        self.assertIn("नवीनतम पोस्ट", hi_html)
        self.assertNotIn("आप अतिथि मोड में हैं", hi_html)

        # Verify community.js is NOT loaded on unrelated non-community pages
        with (
            patch("app.list_visual_modules", return_value=[]),
            patch("app.list_additional_modules", return_value=[]),
        ):
            home_html = self.client.get("/").get_data(as_text=True)
        self.assertNotIn("community.js", home_html)
        self.assertIn('href="/community"', home_html)
        self.assertIn('<section id="countries"', home_html)
        self.assertIn('<section id="ideas"', home_html)

    def test_02_guest_restrictions_csrf_403_and_admin_403(self):
        # Guest redirected when visiting /community/new GET, blocked with 401 on POST
        new_get = self.client.get("/community/new")
        self.assertEqual(new_get.status_code, 302)
        self.assertIn("/community/auth/login", new_get.headers.get("Location", ""))

        # Missing CSRF returns 403
        no_csrf = self.client.post("/community/new", data={"title": "Test"})
        self.assertEqual(no_csrf.status_code, 403)
        self.assertEqual(self.client.post("/community/report", data={}).status_code, 403)
        self.assertEqual(
            self.client.post("/community/admin/posts/507f1f77bcf86cd799439011/moderate", data={}).status_code,
            403,
        )

        # Valid CSRF on guest protected POSTs returns 401 / 403
        csrf = self._get_csrf("/community/auth/login")
        self.assertEqual(
            self.client.post("/community/new", data={"csrf_token": csrf, "title": "Test"}).status_code,
            401,
        )
        self.assertEqual(
            self.client.post(
                "/community/posts/507f1f77bcf86cd799439011/vote",
                data={"csrf_token": csrf, "vote": "good", "reason": "Ten chars minimum."},
            ).status_code,
            401,
        )
        self.assertEqual(
            self.client.post(
                "/community/posts/507f1f77bcf86cd799439011/comments",
                data={"csrf_token": csrf, "body": "Hello"},
            ).status_code,
            401,
        )

        # Guest accessing admin dashboard or moderation routes receives 403
        self.assertEqual(self.client.get("/community/admin").status_code, 403)
        self.assertEqual(
            self.client.post(
                "/community/admin/posts/507f1f77bcf86cd799439011/moderate",
                data={"csrf_token": csrf, "decision": "approved"},
            ).status_code,
            403,
        )

    def test_03_end_to_end_registration_post_moderation_vote_comments_and_guest_reports(self):
        # 1. Member registers via /community/auth/register (keeps email private)
        reg_csrf = self._get_csrf("/community/auth/register")
        private_email = "secret.member@smsi-example.org"
        reg_resp = self.client.post(
            "/community/auth/register",
            data={
                "csrf_token": reg_csrf,
                "username": "CleanEarthMember",
                "email": private_email,
                "password": "RecycleSafe2026",
                "country_code": "IN",
            },
            follow_redirects=True,
        )
        self.assertEqual(reg_resp.status_code, 200)
        reg_html = reg_resp.get_data(as_text=True)
        self.assertIn("CleanEarthMember", reg_html)
        self.assertNotIn(private_email, reg_html)

        # Member cannot access /community/admin (403)
        self.assertEqual(self.client.get("/community/admin").status_code, 403)

        # 2. Member uploads JPEG with GPS EXIF + YouTube + Instagram links
        new_csrf = self._get_csrf("/community/new")
        jpeg_bytes = _make_jpeg_with_gps_exif()

        # Direct video upload rejected (400)
        bad_vid = self.client.post(
            "/community/new",
            data={
                "csrf_token": new_csrf,
                "title": "Blocked Direct Video Test",
                "description": "Attempting to upload an mp4 video clip must be blocked cleanly.",
                "category": "recycling",
                "image": (io.BytesIO(b"ftypmp42..."), "video.mp4", "video/mp4"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(bad_vid.status_code, 400)

        # Valid post succeeds and enters pending_review
        create_resp = self.client.post(
            "/community/new",
            data={
                "csrf_token": new_csrf,
                "title": "Zero-Waste Leaf Compost Cage",
                "description": "Simple bamboo enclosure for dry municipal leaf litter recovery in residential parks.",
                "category": "composting",
                "country_code": "IN",
                "image_alt": "Bamboo compost enclosure",
                "instagram_url": "https://www.instagram.com/p/C9xAbCd1234/?igsh=track1",
                "youtube_url": "https://youtu.be/dQw4w9WgXcQ",
                "image": (io.BytesIO(jpeg_bytes), "leaf_cage.jpg", "image/jpeg"),
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertEqual(create_resp.status_code, 200)
        pending_html = create_resp.get_data(as_text=True)
        self.assertIn("Awaiting Admin Approval", pending_html)
        self.assertIn("Zero-Waste Leaf Compost Cage", pending_html)
        self.assertNotIn(private_email, pending_html)

        posts_in_db = list(self.db[COMMUNITY_POSTS_COLLECTION].find())
        self.assertEqual(len(posts_in_db), 1)
        post_id = str(posts_in_db[0]["_id"])
        file_id = str(posts_in_db[0]["images"][0]["file_id"])

        # Author also submits a second post to test rejection path
        self.client.post(
            "/community/new",
            data={
                "csrf_token": self._get_csrf("/community/new"),
                "title": "Off-Topic Rejected Candidate",
                "description": "Second pending submission used to confirm rejection hides it from guests.",
                "category": "waste-reduction",
            },
        )
        rejected_post_id = str(
            [p["_id"] for p in self.db[COMMUNITY_POSTS_COLLECTION].find() if p["title"] == "Off-Topic Rejected Candidate"][0]
        )

        # 3. Switch to fresh guest client: pending posts & images are blocked!
        guest = self.app.test_client()
        self.assertNotIn("Zero-Waste Leaf Compost Cage", guest.get("/community").get_data(as_text=True))
        self.assertEqual(guest.get(f"/community/posts/{post_id}").status_code, 404)
        self.assertEqual(guest.get(f"/community/media/{file_id}").status_code, 403)

        # 4. Admin logs in, reviews pending queue, approves post #1 and rejects post #2
        admin_client = self.app.test_client()
        login_csrf = _extract_csrf_token(admin_client.get("/community/auth/login").get_data(as_text=True))
        admin_login = admin_client.post(
            "/community/auth/login",
            data={
                "csrf_token": login_csrf,
                "email": "admin.mod@smsi-test.org",
                "password": "AdminStrongPass#2026",
            },
            follow_redirects=True,
        )
        self.assertEqual(admin_login.status_code, 200)
        admin_dash = admin_client.get("/community/admin")
        self.assertEqual(admin_dash.status_code, 200)
        admin_html = admin_dash.get_data(as_text=True)
        self.assertIn("Zero-Waste Leaf Compost Cage", admin_html)
        mod_csrf = _extract_csrf_token(admin_html)

        admin_client.post(
            f"/community/admin/posts/{post_id}/moderate",
            data={"csrf_token": mod_csrf, "decision": "approved", "moderation_note": "Helpful waste guide."},
            follow_redirects=True,
        )
        admin_client.post(
            f"/community/admin/posts/{rejected_post_id}/moderate",
            data={"csrf_token": mod_csrf, "decision": "rejected", "moderation_note": "Rejected sample."},
            follow_redirects=True,
        )

        # Rejected post remains hidden from guests (404)
        self.assertEqual(guest.get(f"/community/posts/{rejected_post_id}").status_code, 404)

        # 5. Approved post & EXIF-stripped image are now publicly accessible to guests
        feed_html = guest.get("/community?category=composting").get_data(as_text=True)
        self.assertIn("Zero-Waste Leaf Compost Cage", feed_html)
        self.assertIn("CleanEarthMember", feed_html)
        self.assertNotIn(private_email, feed_html)

        img_resp = guest.get(f"/community/media/{file_id}")
        self.assertEqual(img_resp.status_code, 200)
        self.assertEqual(img_resp.headers.get("Content-Type"), "image/jpeg")
        self.assertEqual(img_resp.headers.get("X-Content-Type-Options"), "nosniff")
        served_img = Image.open(io.BytesIO(img_resp.data))
        self.assertEqual(len(served_img.getexif()), 0)

        detail_html = guest.get(f"/community/posts/{post_id}").get_data(as_text=True)
        self.assertIn("https://www.instagram.com/p/C9xAbCd1234/", detail_html)
        self.assertIn("https://www.youtube.com/watch?v=dQw4w9WgXcQ", detail_html)
        self.assertIn("Report Post", detail_html)
        self.assertIn("Log in as a member to submit Good/Bad feedback", detail_html)

        # 6. Member votes with mandatory explanation, posts comment & 1-level reply
        member_csrf = _extract_csrf_token(self.client.get(f"/community/posts/{post_id}").get_data(as_text=True))
        self.client.post(
            f"/community/posts/{post_id}/vote",
            data={"csrf_token": member_csrf, "vote": "good", "reason": "No reason"},
            follow_redirects=True,
        )
        # Short reason rejected (0 votes)
        self.assertEqual(self.db[COMMUNITY_POSTS_COLLECTION].find_one({"_id": posts_in_db[0]["_id"]})["good_count"], 0)

        vote_resp = self.client.post(
            f"/community/posts/{post_id}/vote",
            data={
                "csrf_token": member_csrf,
                "vote": "good",
                "reason": "Low-cost bamboo airflow stops anaerobic odors cleanly.",
            },
            follow_redirects=True,
        )
        vote_html = vote_resp.get_data(as_text=True)
        self.assertIn("Low-cost bamboo airflow stops anaerobic odors cleanly.", vote_html)

        self.client.post(
            f"/community/posts/{post_id}/comments",
            data={"csrf_token": member_csrf, "body": "How often should we turn the leaf pile?"},
            follow_redirects=True,
        )
        comments_docs = list(self.db[COMMUNITY_COMMENTS_COLLECTION].find())
        self.assertEqual(len(comments_docs), 1)
        parent_comment_id = str(comments_docs[0]["_id"])

        reply_resp = self.client.post(
            f"/community/posts/{post_id}/comments",
            data={
                "csrf_token": member_csrf,
                "body": "Turning once every 10 days keeps oxygen high.",
                "parent_comment_id": parent_comment_id,
            },
            follow_redirects=True,
        )
        self.assertIn("Turning once every 10 days keeps oxygen high.", reply_resp.get_data(as_text=True))

        # 7. Guest reports comment safely (no raw IP stored), hits rate limit on excess, admin removes comment
        guest_ip = "198.51.100.88"
        guest_csrf = _extract_csrf_token(
            guest.get(f"/community/posts/{post_id}", environ_base={"REMOTE_ADDR": guest_ip}).get_data(as_text=True)
        )
        rep_resp = guest.post(
            "/community/report",
            data={
                "csrf_token": guest_csrf,
                "target_type": "comment",
                "target_id": parent_comment_id,
                "post_id": post_id,
                "reason_category": "irrelevant",
                "details": "Test report from guest.",
            },
            environ_base={"REMOTE_ADDR": guest_ip},
            follow_redirects=True,
        )
        self.assertEqual(rep_resp.status_code, 200)
        self.assertIn("queued for admin moderation review", rep_resp.get_data(as_text=True))

        for doc in list(self.db[COMMUNITY_REPORTS_COLLECTION].find()) + list(
            self.db[COMMUNITY_RATE_LIMITS_COLLECTION].find()
        ):
            self.assertNotIn(guest_ip, str(doc))

        # 2nd guest report (on reply) succeeds cleanly; 3rd exceeds max=2 -> HTTP 429
        reply_id = str(
            [c["_id"] for c in self.db[COMMUNITY_COMMENTS_COLLECTION].find() if c["parent_comment_id"] is not None][0]
        )
        guest.post(
            "/community/report",
            data={
                "csrf_token": guest_csrf,
                "target_type": "comment",
                "target_id": reply_id,
                "post_id": post_id,
                "reason_category": "spam",
            },
            environ_base={"REMOTE_ADDR": guest_ip},
        )
        rate_limited = guest.post(
            "/community/report",
            data={
                "csrf_token": guest_csrf,
                "target_type": "post",
                "target_id": post_id,
                "post_id": post_id,
                "reason_category": "spam",
            },
            environ_base={"REMOTE_ADDR": guest_ip},
        )
        self.assertEqual(rate_limited.status_code, 429)

        # Admin sees reported comment in dashboard and removes it cleanly
        admin_queue_html = admin_client.get("/community/admin").get_data(as_text=True)
        self.assertIn("How often should we turn the leaf pile?", admin_queue_html)
        report_id = str(self.db[COMMUNITY_REPORTS_COLLECTION].find_one({"target_id": comments_docs[0]["_id"]})["_id"])

        admin_client.post(
            f"/community/admin/reports/{report_id}/resolve",
            data={
                "csrf_token": mod_csrf,
                "action": "remove_target",
                "resolution_note": "Removed in moderation test.",
            },
            follow_redirects=True,
        )

        post_after = guest.get(f"/community/posts/{post_id}").get_data(as_text=True)
        self.assertNotIn("How often should we turn the leaf pile?", post_after)

        # 8. Member logout preserves language choice cleanly
        self.client.post("/set-language", data={"lang": "hi", "next": "/community"})
        out_csrf = _extract_csrf_token(self.client.get("/community").get_data(as_text=True))
        out_resp = self.client.post(
            "/community/auth/logout",
            data={"csrf_token": out_csrf},
            follow_redirects=True,
        )
        self.assertIn('<html lang="hi" dir="ltr">', out_resp.get_data(as_text=True))

    def test_04_community_desktop_and_mobile_css_guardrails(self):
        css_text = (PROJECT_ROOT / "static" / "css" / "styles.css").read_text(encoding="utf-8")
        self.assertIn(".app-shell", css_text)
        self.assertIn(".site-sidebar", css_text)
        self.assertIn(".community-hero-card", css_text)
        self.assertIn(".community-inline-filters", css_text)
        self.assertIn(".community-post-body-row.has-media", css_text)
        self.assertIn(".community-hub-grid.has-ads", css_text)
        self.assertIn("grid-template-columns: minmax(0, 1fr) 300px;", css_text)
        self.assertIn(".community-ad-slot[hidden]", css_text)

        # Single-column mobile breakdown inside existing media breakpoints
        media_860_section = css_text.split("@media (max-width: 860px)")[1].split("@media (max-width: 768px)")[0]
        self.assertIn(".app-shell", media_860_section)
        self.assertIn(".site-sidebar.is-open", media_860_section)
        self.assertIn(".community-hub-grid.has-ads", media_860_section)

        media_600_section = css_text.split("@media (max-width: 600px)")[1]
        self.assertIn(".community-inline-filters", media_600_section)
        self.assertIn(".community-post-body-row.has-media", media_600_section)
        self.assertIn(".toolbar-auth-group", media_600_section)

        # Preserve single @media (max-width: 860px) guardrail and zero new !important hacks
        clean_css = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
        self.assertEqual(clean_css.count("@media (max-width: 860px)"), 1)
        self.assertEqual(clean_css.count("!important"), 3)

        # No fake ads / hardcoded private secrets in community JS or templates
        js_text = (PROJECT_ROOT / "static" / "js" / "community.js").read_text(encoding="utf-8")
        self.assertIn("image/jpeg", js_text)
        self.assertIn("image/png", js_text)
        self.assertIn("image/webp", js_text)
        self.assertNotIn("innerHTML", js_text)


if __name__ == "__main__":
    unittest.main()
