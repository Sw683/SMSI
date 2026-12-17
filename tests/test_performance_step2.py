"""
tests/test_performance_step2.py - Tests for Performance Audit Step 2 optimizations.

Covers:
1. Content-hashed '?v=<hash>' static URLs and immutable vs unversioned Cache-Control headers.
2. Cache invalidation when a static asset file is updated on disk.
3. Caching on static informational routes without caching dynamic or error responses.
4. Deferred loading of main.js, SVG <img> width/height attributes, and AbortController search.
5. Server-rendered database status badge on '/' replacing homepage /api/health calls,
   while preserving GET /api/health.
"""

import re
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from pymongo.errors import PyMongoError

from app import create_app
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.schemas import build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from services.education_service import _hydrate_module

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _build_mock_visual_modules():
    return [
        _hydrate_module(
            build_global_knowledge_document(VISUAL_MODULES[slug]),
            from_mongodb=True,
        )
        for slug in VISUAL_MODULE_ORDER
    ]


def _build_mock_additional_modules():
    return [
        _hydrate_module(
            build_global_knowledge_document(ADDITIONAL_MODULES[slug]),
            from_mongodb=False,
        )
        for slug in ADDITIONAL_MODULE_ORDER
    ]


class Step2PerformanceOptimizationTests(unittest.TestCase):
    """Validates Step 2 caching, cache-busting, frontend attributes, and SSR status."""

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_versioned_static_assets_and_cache_control_headers(self):
        with (
            patch("app.list_visual_modules", return_value=_build_mock_visual_modules()),
            patch("app.list_additional_modules", return_value=_build_mock_additional_modules()),
        ):
            home_resp = self.client.get("/")

        html = home_resp.get_data(as_text=True)
        css_match = re.search(r'href="(/static/css/styles\.css\?v=[0-9a-f]{10})"', html)
        js_match = re.search(r'src="(/static/js/main\.js\?v=[0-9a-f]{10})" defer', html)
        svg_match = re.search(
            r'src="(/static/images/diagrams/plastic-waste-lifecycle\.svg\?v=[0-9a-f]{10})"',
            html,
        )

        self.assertIsNotNone(css_match, "Expected versioned styles.css URL in HTML")
        self.assertIsNotNone(js_match, "Expected versioned deferred main.js URL in HTML")
        self.assertIsNotNone(svg_match, "Expected versioned SVG URL in HTML")

        for versioned_url in (css_match.group(1), js_match.group(1), svg_match.group(1)):
            with self.client.get(versioned_url) as resp:
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(
                    resp.headers.get("Cache-Control"),
                    "public, max-age=31536000, immutable",
                )

        # Unversioned or stale-version static requests must never receive immutable 1-year caching.
        with self.client.get("/static/css/styles.css") as unversioned_resp:
            self.assertEqual(unversioned_resp.status_code, 200)
            self.assertEqual(unversioned_resp.headers.get("Cache-Control"), "public, max-age=3600")

        with self.client.get("/static/css/styles.css?v=stale00000") as stale_resp:
            self.assertEqual(stale_resp.status_code, 200)
            self.assertEqual(stale_resp.headers.get("Cache-Control"), "public, max-age=60")

    def test_cache_busting_hash_updates_when_static_file_changes(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            asset_file = Path(tmp_dir) / "sample.css"
            asset_file.write_text("body { color: #111; }", encoding="utf-8")

            test_app = create_app()
            test_app.static_folder = tmp_dir
            helper = test_app.jinja_env.globals["static_asset_url"]

            with test_app.test_request_context("/"):
                first_url = helper("sample.css")
                time.sleep(0.02)
                asset_file.write_text("body { color: #222; }", encoding="utf-8")
                second_url = helper("sample.css")

            self.assertRegex(first_url, r"\?v=[0-9a-f]{10}$")
            self.assertRegex(second_url, r"\?v=[0-9a-f]{10}$")
            self.assertNotEqual(first_url, second_url)

    def test_static_informational_pages_cached_and_dynamic_or_error_routes_not_cached(self):
        static_routes = (
            "/solutions",
            "/about",
            "/about?lang=ar",
            "/contact",
            "/contribute",
            "/guidelines",
            "/legal",
            "/api/catalog",
        )
        for route in static_routes:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, msg=f"Failed {route}")
            self.assertEqual(resp.headers.get("Cache-Control"), "public, max-age=300")

        # Dynamic routes must remain uncached.
        with (
            patch("app.list_visual_modules", return_value=_build_mock_visual_modules()),
            patch("app.list_additional_modules", return_value=_build_mock_additional_modules()),
        ):
            home_resp = self.client.get("/")
            self.assertEqual(home_resp.status_code, 200)
            self.assertEqual(home_resp.headers.get("Cache-Control"), "no-store")

        with patch(
            "app.test_database_connection",
            return_value={
                "connected": True,
                "ping_ok": True,
                "database": "smsi_db",
                "latency_ms": 12.0,
                "message": "ok",
            },
        ):
            health_resp = self.client.get("/api/health")
            self.assertEqual(health_resp.status_code, 200)
            self.assertEqual(health_resp.headers.get("Cache-Control"), "no-store")

        # Error responses must never be cached.
        for missing_route in ("/education/non-existent-slug", "/static/missing-file.css"):
            with patch("app.get_visual_module_by_slug", return_value=None), patch(
                "app.list_all_published_global_modules", return_value=[]
            ):
                err_resp = self.client.get(missing_route)
            self.assertEqual(err_resp.status_code, 404)
            self.assertEqual(err_resp.headers.get("Cache-Control"), "no-store")

        with patch("app.search_global_resources", side_effect=PyMongoError("timeout")):
            api_err_resp = self.client.get("/api/resources")
            self.assertEqual(api_err_resp.status_code, 503)
            self.assertEqual(api_err_resp.headers.get("Cache-Control"), "no-store")

    def test_svg_images_have_dimensions_and_main_js_uses_defer_and_abort_controller(self):
        visuals = _build_mock_visual_modules()
        additional = _build_mock_additional_modules()
        with (
            patch("app.list_visual_modules", return_value=visuals),
            patch("app.list_additional_modules", return_value=additional),
            patch("app.list_all_published_global_modules", return_value=visuals + additional),
            patch("app.get_visual_module_by_slug", return_value=visuals[0]),
        ):
            hub_html = self.client.get("/education").get_data(as_text=True)
            detail_html = self.client.get("/education/plastic-waste-management").get_data(
                as_text=True
            )

        self.assertIn('width="960"', hub_html)
        self.assertIn('height="440"', hub_html)
        self.assertIn('width="960"', detail_html)
        self.assertIn('height="440"', detail_html)

        # Ensure main.js is the single local deferred <script> (plus async GA4 gtag.js + config inside <head>).
        self.assertEqual(hub_html.count("<script"), 3)
        self.assertEqual(hub_html.count("/static/js/main.js"), 1)
        self.assertNotRegex(hub_html, r"<script[^>]+survey\.js")
        self.assertEqual(hub_html.count("https://www.googletagmanager.com/gtag/js?id=G-R0Y240JLXX"), 1)
        self.assertRegex(
            hub_html,
            r"(?s)<head>.*?<script[^>]+main\.js\?v=[0-9a-f]{10}[^>]+defer[^>]*></script>.*?</head>",
        )

        js_text = (PROJECT_ROOT / "static" / "js" / "main.js").read_text(encoding="utf-8")
        self.assertIn("new AbortController()", js_text)
        self.assertIn("AbortError", js_text)
        self.assertNotIn("/api/health", js_text)

    def test_homepage_renders_db_status_on_server_for_connected_and_offline_states(self):
        with (
            patch("app.list_visual_modules", return_value=_build_mock_visual_modules()),
            patch("app.list_additional_modules", return_value=_build_mock_additional_modules()),
            patch("app.test_database_connection") as mock_ping,
        ):
            ok_html = self.client.get("/").get_data(as_text=True)

        mock_ping.assert_not_called()
        self.assertNotIn("Checking /api/health...", ok_html)
        self.assertIn('class="status-badge is-healthy"', ok_html)
        self.assertIn("Online (Phase 2.3.5 &bull; MongoDB Connected)", ok_html)

        with patch("app.list_visual_modules", side_effect=PyMongoError("offline")):
            offline_resp = self.client.get("/")
        offline_html = offline_resp.get_data(as_text=True)

        self.assertEqual(offline_resp.status_code, 200)
        self.assertIn('class="status-badge"', offline_html)
        self.assertIn("Online (Phase 2.3.5 &bull; DB Offline)", offline_html)


if __name__ == "__main__":
    unittest.main()
