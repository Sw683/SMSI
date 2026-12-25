"""
tests/test_google_analytics.py - Verify Google Analytics 4 (gtag.js) integration.

Ensures:
1. Only templates/base.html defines <head> and the GA4 G-R0Y240JLXX snippet (no duplicates).
2. All public pages (including Hindi, detail views, and 404) render the GA4 tag once inside <head>.
3. JSON API endpoints do not emit HTML or Google Analytics tags.
"""

import re
import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app
from data.country_profiles import COUNTRY_PROFILES
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.schemas import build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from services.education_service import _hydrate_module
from services.waste_to_business_service import ALL_WTB_OPPORTUNITIES

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
GA_MEASUREMENT_ID = "G-R0Y240JLXX"
GA_SCRIPT_SRC = f"https://www.googletagmanager.com/gtag/js?id={GA_MEASUREMENT_ID}"


def _mock_visual_modules():
    return [
        _hydrate_module(
            build_global_knowledge_document(VISUAL_MODULES[slug]),
            from_mongodb=True,
        )
        for slug in VISUAL_MODULE_ORDER
    ]


def _mock_additional_modules():
    return [
        _hydrate_module(
            build_global_knowledge_document(ADDITIONAL_MODULES[slug]),
            from_mongodb=False,
        )
        for slug in ADDITIONAL_MODULE_ORDER
    ]


class GoogleAnalyticsIntegrationTests(unittest.TestCase):
    """Validates clean single-instance GA4 integration across templates and routes."""

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_only_base_template_contains_head_and_ga4_tag(self):
        template_files = sorted(TEMPLATES_DIR.rglob("*.html"))
        self.assertGreater(len(template_files), 0)

        head_owners = []
        ga_owners = []
        for path in template_files:
            rel_name = path.relative_to(TEMPLATES_DIR).as_posix()
            if rel_name.startswith("dataset_review"):
                # Isolated loopback-only dataset review tool template
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r"<head[\s>]", text, re.IGNORECASE):
                head_owners.append(rel_name)
            if GA_MEASUREMENT_ID in text or "googletagmanager.com/gtag/js" in text:
                ga_owners.append(rel_name)

        self.assertEqual(head_owners, ["base.html"])
        self.assertEqual(ga_owners, ["base.html"])

        base_html = (TEMPLATES_DIR / "base.html").read_text(encoding="utf-8")
        self.assertIn("https://www.googletagmanager.com/gtag/js?id={{ active_ga4_id }}", base_html)
        self.assertIn("gtag('config', '{{ active_ga4_id }}');", base_html)
        self.assertIn("ga4_measurement_id | default('G-R0Y240JLXX'", base_html)

    def test_ga4_measurement_id_is_configurable_without_losing_default(self):
        self.assertEqual(self.app.config["GA4_MEASUREMENT_ID"], GA_MEASUREMENT_ID)
        with patch.object(self.app, "config", {**self.app.config, "GA4_MEASUREMENT_ID": "G-CUSTOM9999"}):
            resp = self.client.get("/about")
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            self.assertIn("https://www.googletagmanager.com/gtag/js?id=G-CUSTOM9999", html)
            self.assertIn("gtag('config', 'G-CUSTOM9999');", html)

    def test_public_html_pages_include_single_ga4_tag_inside_head(self):
        visual_modules = _mock_visual_modules()
        additional_modules = _mock_additional_modules()
        all_modules = visual_modules + additional_modules
        sample_module = visual_modules[0]
        empty_facets = {
            "resource_types": [],
            "categories": [],
            "countries": [],
            "guidance_kinds": [],
        }

        routes = [
            ("/", 200),
            ("/?lang=hi", 200),
            ("/education", 200),
            (f"/education/{sample_module['slug']}", 200),
            ("/resources", 200),
            ("/solutions", 200),
            ("/waste-to-business", 200),
            (f"/waste-to-business/{ALL_WTB_OPPORTUNITIES[0]['id']}", 200),
            ("/countries", 200),
            (f"/countries/{COUNTRY_PROFILES[0]['slug']}", 200),
            ("/about", 200),
            ("/contact", 200),
            ("/contribute", 200),
            ("/guidelines", 200),
            ("/legal", 200),
            ("/nonexistent-ga4-check-route", 404),
        ]

        with (
            patch("app.list_visual_modules", return_value=visual_modules),
            patch("app.list_additional_modules", return_value=additional_modules),
            patch("app.list_all_published_global_modules", return_value=all_modules),
            patch("app.get_visual_module_by_slug", return_value=sample_module),
            patch("app.get_country_guides_for_category", return_value=[]),
            patch("app.search_global_resources", return_value=([], empty_facets)),
        ):
            for route, expected_status in routes:
                resp = self.client.get(route)
                self.assertEqual(resp.status_code, expected_status, msg=f"Unexpected status on {route}")
                html = resp.get_data(as_text=True)

                head_match = re.search(r"<head[\s>].*?</head>", html, re.IGNORECASE | re.DOTALL)
                self.assertIsNotNone(head_match, msg=f"Missing <head> block on {route}")
                head_html = head_match.group(0)

                # GA4 tag must appear exactly once overall and be located inside <head>.
                self.assertEqual(html.count(GA_SCRIPT_SRC), 1, msg=f"Wrong gtag script count on {route}")
                self.assertEqual(head_html.count(GA_SCRIPT_SRC), 1, msg=f"gtag script not inside <head> on {route}")
                self.assertEqual(
                    head_html.count(f"gtag('config', '{GA_MEASUREMENT_ID}')"),
                    1,
                    msg=f"Missing gtag config inside <head> on {route}",
                )

    def test_json_endpoints_do_not_contain_ga4_html(self):
        with patch(
            "app.test_database_connection",
            return_value={
                "connected": True,
                "ping_ok": True,
                "database": "smsi_db",
                "latency_ms": 5.0,
                "message": "ok",
            },
        ):
            health_resp = self.client.get("/api/health")
        self.assertEqual(health_resp.status_code, 200)
        self.assertNotIn(GA_MEASUREMENT_ID, health_resp.get_data(as_text=True))

        catalog_resp = self.client.get("/api/catalog")
        self.assertEqual(catalog_resp.status_code, 200)
        self.assertNotIn(GA_MEASUREMENT_ID, catalog_resp.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
