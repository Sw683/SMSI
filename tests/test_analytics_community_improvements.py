"""Tests for SMSI Analytics-Based UX, Community Growth, Funnel GA4 & SEO improvements."""

from __future__ import annotations

import html as html_lib
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from app import create_app
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.community_schemas import COMMUNITY_COMMENTS_COLLECTION, COMMUNITY_POSTS_COLLECTION
from db.init_db import ensure_community_database
from db.schemas import build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from services.auth_service import bootstrap_community_admin
from services.education_service import _hydrate_module
from tests.test_community_phase1 import _FakeDatabase

REPO_ROOT = Path(__file__).resolve().parents[1]


def _extract_csrf_token(html_doc: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html_doc)
    assert match is not None, "Expected csrf_token hidden input"
    return match.group(1)


def _extract_body_json_attr(html_doc: str, attr_name: str):
    match = re.search(rf'{attr_name}="([^"]*)"', html_doc)
    if not match or not match.group(1):
        return None
    return json.loads(html_lib.unescape(match.group(1)))


def _mock_visuals():
    return [
        _hydrate_module(build_global_knowledge_document(VISUAL_MODULES[s]), from_mongodb=True)
        for s in VISUAL_MODULE_ORDER
    ]


def _mock_additional():
    return [
        _hydrate_module(build_global_knowledge_document(ADDITIONAL_MODULES[s]), from_mongodb=False)
        for s in ADDITIONAL_MODULE_ORDER
    ]


class AnalyticsCommunityUxSeoTests(unittest.TestCase):
    def setUp(self):
        self.db = _FakeDatabase()
        ensure_community_database(self.db)
        self.admin_email = "mod.lead@smsi-test.org"
        self.admin_password = "StrongAdmin99!Pass"
        bootstrap_community_admin(
            self.db,
            app_config={
                "COMMUNITY_ADMIN_ALLOWED_EMAILS": self.admin_email,
                "COMMUNITY_ADMIN_EMAIL": self.admin_email,
                "COMMUNITY_ADMIN_USERNAME": "SMSIAdminLead",
                "COMMUNITY_ADMIN_PASSWORD": self.admin_password,
            },
        )
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["COMMUNITY_ADMIN_ALLOWED_EMAILS"] = self.admin_email
        self.app.config["COMMUNITY_ADMIN_EMAIL"] = self.admin_email
        self.app.config["GOOGLE_OAUTH_CLIENT_ID"] = "ux-ga4-client.apps.googleusercontent.com"
        self.client = self.app.test_client()

        self.db_patch = patch("routes.community.get_database", return_value=self.db)
        self.app_db_patch = patch("app.get_database", return_value=self.db)
        self.db_patch.start()
        self.app_db_patch.start()
        self.addCleanup(self.db_patch.stop)
        self.addCleanup(self.app_db_patch.stop)

    def _csrf(self, url_path: str = "/community") -> str:
        resp = self.client.get(url_path)
        self.assertEqual(resp.status_code, 200)
        return _extract_csrf_token(resp.get_data(as_text=True))

    def test_ga4_funnel_events_fire_once_strictly_on_server_success_without_pii(self):
        # 1. Guest Community view emits community_view once
        comm_resp = self.client.get("/community")
        comm_html = comm_resp.get_data(as_text=True)
        page_ev = _extract_body_json_attr(comm_html, "data-ga4-page-event")
        self.assertIsNotNone(page_ev)
        self.assertEqual(page_ev["name"], "community_view")
        self.assertEqual(page_ev["params"]["viewer_status"], "guest")
        self.assertEqual(_extract_body_json_attr(comm_html, "data-ga4-events"), [])

        # 2. Failed registration must NOT queue sign_up
        reg_csrf = self._csrf("/community/auth/register")
        bad_reg = self.client.post(
            "/community/auth/register",
            data={
                "csrf_token": reg_csrf,
                "username": "ab",
                "email": "invalid-email",
                "password": "123",
            },
            follow_redirects=True,
        )
        self.assertEqual(bad_reg.status_code, 400)
        self.assertEqual(_extract_body_json_attr(bad_reg.get_data(as_text=True), "data-ga4-events"), [])

        # 3. Successful registration queues sign_up ONCE and clears on reload
        private_email = "analytics.user@smsi-example.org"
        ok_reg = self.client.post(
            "/community/auth/register",
            data={
                "csrf_token": reg_csrf,
                "username": "GreenAnalyst01",
                "email": private_email,
                "password": "StrongPassword2026",
                "country_code": "IN",
            },
            follow_redirects=True,
        )
        self.assertEqual(ok_reg.status_code, 200)
        reg_html = ok_reg.get_data(as_text=True)
        reg_events = _extract_body_json_attr(reg_html, "data-ga4-events")
        self.assertEqual(len(reg_events), 1)
        self.assertEqual(reg_events[0]["name"], "sign_up")
        self.assertEqual(reg_events[0]["params"]["method"], "email")
        self.assertNotIn(private_email, reg_html)
        self.assertNotIn("GreenAnalyst01", json.dumps(reg_events))

        # Reloading must NOT replay sign_up
        reload_html = self.client.get("/community").get_data(as_text=True)
        self.assertEqual(_extract_body_json_attr(reload_html, "data-ga4-events"), [])

        # 4. Failed login must NOT queue login; valid login queues login ONCE
        out_csrf = _extract_csrf_token(reload_html)
        self.client.post("/community/auth/logout", data={"csrf_token": out_csrf})
        login_csrf = self._csrf("/community/auth/login")
        bad_login = self.client.post(
            "/community/auth/login",
            data={"csrf_token": login_csrf, "email": private_email, "password": "WrongPassword99"},
            follow_redirects=True,
        )
        self.assertEqual(bad_login.status_code, 401)
        self.assertEqual(_extract_body_json_attr(bad_login.get_data(as_text=True), "data-ga4-events"), [])

        ok_login = self.client.post(
            "/community/auth/login",
            data={"csrf_token": login_csrf, "email": private_email, "password": "StrongPassword2026"},
            follow_redirects=True,
        )
        login_events = _extract_body_json_attr(ok_login.get_data(as_text=True), "data-ga4-events")
        self.assertEqual(len(login_events), 1)
        self.assertEqual(login_events[0]["name"], "login")
        self.assertEqual(login_events[0]["params"]["method"], "email")

        # 5. Post creation queues post_create once; duplicate exact post is blocked (409) without firing event
        new_csrf = self._csrf("/community/new")
        ok_post = self.client.post(
            "/community/new",
            data={
                "csrf_token": new_csrf,
                "title": "Apartment Bokashi Wet Waste Buckets",
                "description": "Using airtight fermented bran buckets reduces wet kitchen waste odor in high-rise kitchens.",
                "category": "composting",
                "country_code": "IN",
            },
            follow_redirects=True,
        )
        self.assertEqual(ok_post.status_code, 200)
        post_events = _extract_body_json_attr(ok_post.get_data(as_text=True), "data-ga4-events")
        self.assertEqual(len(post_events), 1)
        self.assertEqual(post_events[0]["name"], "post_create")
        self.assertEqual(post_events[0]["params"]["waste_category"], "composting")
        self.assertEqual(post_events[0]["params"]["moderation_status"], "pending_review")

        # Reloading /community shows author's own pending submission card safely (invisible to guests)
        author_feed_html = self.client.get("/community").get_data(as_text=True)
        self.assertIn("Your Submitted Posts", author_feed_html)
        self.assertIn("Apartment Bokashi Wet Waste Buckets", author_feed_html)
        guest = self.app.test_client()
        self.assertNotIn("Apartment Bokashi Wet Waste Buckets", guest.get("/community").get_data(as_text=True))

        # Identical accidental duplicate submit blocked cleanly with 409 & zero GA4 event
        dup_post = self.client.post(
            "/community/new",
            data={
                "csrf_token": self._csrf("/community/new"),
                "title": "Apartment Bokashi Wet Waste Buckets",
                "description": "Using airtight fermented bran buckets reduces wet kitchen waste odor in high-rise kitchens.",
                "category": "composting",
            },
            follow_redirects=True,
        )
        self.assertEqual(dup_post.status_code, 409)
        self.assertEqual(self.db[COMMUNITY_POSTS_COLLECTION].count_documents({}), 1)
        self.assertEqual(_extract_body_json_attr(dup_post.get_data(as_text=True), "data-ga4-events"), [])

        post_id = str(self.db[COMMUNITY_POSTS_COLLECTION].find_one({})["_id"])

        # 6. Admin login suppresses GA4 on /community/admin and does NOT emit user login conversion
        admin_client = self.app.test_client()
        adm_csrf = _extract_csrf_token(admin_client.get("/community/auth/login").get_data(as_text=True))
        with patch(
            "routes.community.verify_google_id_token",
            return_value={
                "provider": "google",
                "sub": "goog-analytics-admin-1",
                "email_lower": self.admin_email,
                "email_verified": True,
            },
        ):
            adm_login = admin_client.post(
                "/community/auth/google",
                data={"csrf_token": adm_csrf, "credential": "adm.jwt", "next": "/community/admin"},
                follow_redirects=True,
            )
        if admin_client.get("/community/admin").status_code != 200:
            pw_csrf = _extract_csrf_token(
                admin_client.get("/community/auth/login").get_data(as_text=True)
            )
            adm_login = admin_client.post(
                "/community/auth/login",
                data={
                    "csrf_token": pw_csrf,
                    "email": self.admin_email,
                    "password": self.admin_password,
                    "next": "/community/admin",
                },
                follow_redirects=True,
            )
        adm_html = adm_login.get_data(as_text=True)
        self.assertEqual(adm_login.status_code, 200)
        self.assertNotIn("G-R0Y240JLXX", adm_html)
        self.assertEqual(_extract_body_json_attr(adm_html, "data-ga4-events"), [])

        # Approve post cleanly
        mod_csrf = _extract_csrf_token(adm_html)
        admin_client.post(
            f"/community/admin/posts/{post_id}/moderate",
            data={"csrf_token": mod_csrf, "decision": "approved"},
        )

        # 7. Approved post: "bad" vote fires 0 post_like; "good" vote fires 1 post_like; duplicate comment blocked
        post_csrf = self._csrf(f"/community/posts/{post_id}")
        bad_vote = self.client.post(
            f"/community/posts/{post_id}/vote",
            data={
                "csrf_token": post_csrf,
                "vote": "bad",
                "reason": "Need clearer drainage instructions for humid monsoon apartments.",
            },
            follow_redirects=True,
        )
        self.assertEqual(_extract_body_json_attr(bad_vote.get_data(as_text=True), "data-ga4-events"), [])

        good_vote = self.client.post(
            f"/community/posts/{post_id}/vote",
            data={
                "csrf_token": post_csrf,
                "vote": "good",
                "reason": "Airtight buckets stop flies cleanly when kitchen space is limited.",
            },
            follow_redirects=True,
        )
        vote_events = _extract_body_json_attr(good_vote.get_data(as_text=True), "data-ga4-events")
        self.assertEqual(len(vote_events), 1)
        self.assertEqual(vote_events[0]["name"], "post_like")
        self.assertEqual(vote_events[0]["params"]["vote_type"], "good")
        self.assertEqual(vote_events[0]["params"]["waste_category"], "composting")

        ok_comment = self.client.post(
            f"/community/posts/{post_id}/comments",
            data={"csrf_token": post_csrf, "body": "How many days does fermentation usually take?"},
            follow_redirects=True,
        )
        comment_events = _extract_body_json_attr(ok_comment.get_data(as_text=True), "data-ga4-events")
        self.assertEqual(len(comment_events), 1)
        self.assertEqual(comment_events[0]["name"], "comment_create")
        self.assertEqual(comment_events[0]["params"]["is_reply"], False)

        # Duplicate comment blocked silently with warning & zero GA4 event
        dup_comment = self.client.post(
            f"/community/posts/{post_id}/comments",
            data={"csrf_token": post_csrf, "body": "How many days does fermentation usually take?"},
            follow_redirects=True,
        )
        self.assertIn("Duplicate comment blocked", dup_comment.get_data(as_text=True))
        self.assertEqual(self.db[COMMUNITY_COMMENTS_COLLECTION].count_documents({}), 1)
        self.assertEqual(_extract_body_json_attr(dup_comment.get_data(as_text=True), "data-ga4-events"), [])

    def test_community_ux_and_low_engagement_pages_improvements_en_and_hi(self):
        visuals = _mock_visuals()
        additional = _mock_additional()
        with (
            patch("app.list_visual_modules", return_value=visuals),
            patch("app.list_additional_modules", return_value=additional),
            patch("app.list_all_published_global_modules", return_value=visuals + additional),
            patch("app.search_global_resources", return_value=([], {"resource_types": [], "categories": [], "countries": [], "guidance_kinds": []})),
        ):
            # Homepage links clearly into Community
            home_html = self.client.get("/").get_data(as_text=True)
            self.assertIn('href="/community"', home_html)
            self.assertIn("Explore SMSI Community", home_html)
            self.assertIn('href="/community/auth/register"', home_html)

            # Education Hub quick nav, fixed heading level, & next-step links
            edu_html = self.client.get("/education").get_data(as_text=True)
            self.assertIn('class="hub-quick-bar', edu_html)
            self.assertIn("Continue Beyond the Modules", edu_html)
            self.assertIn('href="/waste-to-business"', edu_html)
            self.assertIn('href="/community"', edu_html)

            # Resources quick filter presets & cross-links
            res_html = self.client.get("/resources").get_data(as_text=True)
            self.assertIn("Verified Datasets", res_html)
            self.assertIn("Official Agencies", res_html)
            self.assertIn("Apply Verified Guidance With SMSI Tools", res_html)

        # Waste to Business replaces low-contrast light-card .btn-secondary / .btn-primary with .btn-dark / .btn-outline
        wtb_html = self.client.get("/waste-to-business").get_data(as_text=True)
        self.assertIn("wtb-cross-link-heading", wtb_html)
        wtb_cards_area = wtb_html.split('id="wtb-categories"', 1)[1]
        self.assertNotIn("btn btn-secondary", wtb_cards_area)
        self.assertNotIn("btn btn-primary", wtb_cards_area)
        self.assertIn("btn btn-dark", wtb_cards_area)
        self.assertIn("btn btn-outline", wtb_cards_area)

        # Community Hub onboarding strip & quick topic pills in EN & HI
        for route, expected_heading in (
            ("/community", "Start Participating in 3 Simple Steps"),
            ("/community?lang=hi", "3 सरल चरणों में भागीदारी शुरू करें"),
        ):
            html_doc = self.client.get(route).get_data(as_text=True)
            self.assertIn(expected_heading, html_doc)
            self.assertIn("community-topic-pill", html_doc)

    def test_seo_metadata_canonical_jsonld_robots_and_sitemap(self):
        visuals = _mock_visuals()
        additional = _mock_additional()
        with (
            patch("app.list_visual_modules", return_value=visuals),
            patch("app.list_additional_modules", return_value=additional),
            patch("app.list_all_published_global_modules", return_value=visuals + additional),
            patch("app.get_visual_module_by_slug", return_value=visuals[0]),
            patch("app.get_country_guides_for_category", return_value=[]),
            patch("app.search_global_resources", return_value=([], {"resource_types": [], "categories": [], "countries": [], "guidance_kinds": []})),
        ):
            descriptions = set()
            for route in ("/", "/education", "/waste-to-business", "/resources", "/countries", "/community"):
                resp = self.client.get(route)
                self.assertEqual(resp.status_code, 200)
                html_doc = resp.get_data(as_text=True)
                self.assertIn('rel="canonical"', html_doc)
                self.assertIn('property="og:title"', html_doc)
                self.assertIn('property="og:description"', html_doc)
                desc_m = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', html_doc, re.S)
                self.assertIsNotNone(desc_m, msg=f"Missing meta description on {route}")
                descriptions.add(" ".join(desc_m.group(1).split()))
            self.assertEqual(len(descriptions), 6)

            mod_html = self.client.get(f"/education/{visuals[0]['slug']}").get_data(as_text=True)
            self.assertIn('application/ld+json', mod_html)
            self.assertIn('"@type": "Article"', mod_html)

            # Countries standalone page includes <h2> before directory & compare
            countries_html = self.client.get("/countries").get_data(as_text=True)
            self.assertIn("<h2", countries_html)

        # robots.txt & sitemap.xml
        robots = self.client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        self.assertEqual(robots.mimetype, "text/plain")
        robots_txt = robots.get_data(as_text=True)
        self.assertIn("Disallow: /community/admin", robots_txt)
        self.assertIn("Disallow: /community/auth/", robots_txt)
        self.assertIn("Sitemap:", robots_txt)

        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertEqual(sitemap.mimetype, "application/xml")
        root = ET.fromstring(sitemap.get_data(as_text=True))
        locs = [el.text for el in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertTrue(any(loc.endswith("/education") for loc in locs))
        self.assertTrue(any(loc.endswith("/waste-to-business") for loc in locs))
        self.assertTrue(any(loc.endswith("/resources") for loc in locs))
        self.assertTrue(any(loc.endswith("/community") for loc in locs))
        self.assertFalse(any("/community/admin" in loc for loc in locs))
        self.assertFalse(any("/community/auth/" in loc for loc in locs))

    def test_client_analytics_sanitizer_and_no_fake_reserved_events_in_code(self):
        main_js = (REPO_ROOT / "static" / "js" / "main.js").read_text(encoding="utf-8")
        self.assertIn("window.smsiAnalytics", main_js)
        self.assertIn("_GA4_BLOCKED_KEY_RE", main_js)
        self.assertIn("_dispatchedGa4EventIds", main_js)

        comm_js = (REPO_ROOT / "static" / "js" / "community.js").read_text(encoding="utf-8")
        self.assertIn("initCommunityTopicStarters", comm_js)
        self.assertIn("initCommunitySubmitGuard", comm_js)
        self.assertNotIn("innerHTML", comm_js)

        routes_text = (REPO_ROOT / "routes" / "community.py").read_text(encoding="utf-8")
        self.assertNotIn('"booking_start"', routes_text)
        self.assertNotIn('"booking_complete"', routes_text)
        self.assertNotIn('"waste_report_submit"', routes_text)


if __name__ == "__main__":
    unittest.main()
