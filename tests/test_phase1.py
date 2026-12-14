"""
tests/test_phase1.py - Automated tests for SMSI Phase 1.

Why this file exists:
Testing verifies that our Flask routes, templates, UTC timestamps, and
multilingual fallback logic actually work before we move to Phase 2.
We use Python's built-in 'unittest' framework and Flask's test_client().
"""

import json
import unittest

from app import create_app


class Phase1FoundationTestCase(unittest.TestCase):
    """Test suite covering Phase 1 pages, API endpoints, and i18n behavior."""

    def setUp(self):
        """Create a fresh Flask test client before each test method runs."""
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_home_page_renders_global_content(self):
        """GET / should return 200 OK with SMSI's global vision, mission, and pillars."""
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('lang="en" dir="ltr"', html)
        self.assertIn(
            "Connecting People Worldwide to Share Knowledge and Build a Cleaner Planet.",
            html,
        )
        self.assertIn("One Planet. Shared Responsibility. Cleaner Future.", html)
        self.assertIn("Electronic Waste Management", html)
        self.assertIn("Germany", html)
        self.assertIn("Kenya", html)

    def test_arabic_preview_sets_rtl_and_fallback_banner(self):
        """GET /?lang=ar should switch HTML direction to RTL and show fallback notice."""
        response = self.client.get("/?lang=ar")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('lang="ar" dir="rtl"', html)
        self.assertIn("Language Preview (Arabic / العربية)", html)

    def test_api_health_returns_utc_and_language_counts(self):
        """GET /api/health should return valid UTC timestamp and language readiness."""
        response = self.client.get("/api/health")
        payload = json.loads(response.get_data(as_text=True))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["timezone_standard"], "UTC")
        self.assertTrue(payload["utc_timestamp"].endswith("Z"))
        self.assertEqual(payload["languages"]["live"], ["en", "hi"])
        self.assertEqual(len(payload["languages"]["planned"]), 7)

    def test_api_i18n_live_and_planned_languages(self):
        """GET /api/i18n/<lang> should handle live English/Hindi, planned fallback, and 404."""
        en_resp = self.client.get("/api/i18n/en")
        en_data = en_resp.get_json()
        self.assertEqual(en_resp.status_code, 200)
        self.assertFalse(en_data["is_fallback"])
        self.assertTrue(en_data["meta"]["reviewed"])

        hi_resp = self.client.get("/api/i18n/hi")
        hi_text = hi_resp.get_data(as_text=True)
        hi_data = hi_resp.get_json()
        self.assertEqual(hi_resp.status_code, 200)
        self.assertFalse(hi_data["is_fallback"])
        self.assertEqual(hi_data["meta"]["status"], "live")
        self.assertFalse(hi_data["meta"]["reviewed"])
        self.assertIn("हिन्दी", hi_text)

        ar_resp = self.client.get("/api/i18n/ar")
        ar_text = ar_resp.get_data(as_text=True)
        ar_data = ar_resp.get_json()
        self.assertEqual(ar_resp.status_code, 200)
        self.assertTrue(ar_data["is_fallback"])
        self.assertFalse(ar_data["meta"]["reviewed"])
        self.assertIn("العربية", ar_text)

        bad_resp = self.client.get("/api/i18n/xx")
        self.assertEqual(bad_resp.status_code, 404)

    def test_api_catalog_returns_all_pillars_and_levels(self):
        """GET /api/catalog should expose the 2 education levels and 8 waste pillars."""
        response = self.client.get("/api/catalog")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data["education_levels"]), 2)
        self.assertEqual(len(data["waste_pillars"]), 8)
        self.assertEqual(len(data["discovery_filters"]), 8)
        self.assertGreaterEqual(len(data["countries"]), 15)


if __name__ == "__main__":
    unittest.main()
