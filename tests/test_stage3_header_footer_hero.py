"""
tests/test_stage3_header_footer_hero.py - Tests for Stage 3 redesign.

Covers:
1. White + Forest Green Scientific Journal header masthead, centered nav, and language switcher.
2. Shared footer with mission, quick nav (education, resources, country guides, contact),
   and 7 publication link columns preserving all routes.
3. Redesigned centered homepage hero, circular-economy SVG illustration with explicit
   dimensions, and lightweight CSS animations with prefers-reduced-motion support.
4. Full English and Hindi rendering across header, footer, and hero, plus route checks.
"""

import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.schemas import build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from services.education_service import _hydrate_module

STYLES_PATH = Path(__file__).resolve().parent.parent / "static" / "css" / "styles.css"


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


class Stage3HeaderFooterHeroTests(unittest.TestCase):
    """Validates redesigned shared header, footer, and centered homepage hero."""

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_header_footer_and_homepage_hero_render_scientific_journal_identity(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
        ):
            resp = self.client.get("/")

        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)

        # Header masthead + language selector + mobile menu button
        self.assertIn("header-masthead", html)
        self.assertIn("Global Waste Research Foundation", html)
        self.assertIn('id="lang-select"', html)
        self.assertIn('id="nav-toggle"', html)
        self.assertIn('id="primary-nav"', html)

        # Centered scientific journal homepage hero + 2 CTAs + SVG circular-economy diagram
        self.assertIn("Building a Sustainable Future", html)
        self.assertIn("One Planet. Shared Responsibility. Cleaner Future.", html)
        self.assertIn("Connecting People Worldwide to Share Knowledge and Build a Cleaner Planet.", html)
        self.assertIn("Explore Global Research", html)
        self.assertIn("Explore Waste Categories", html)
        self.assertIn('class="hero-cycle-svg"', html)
        self.assertIn('width="720"', html)
        self.assertIn('height="250"', html)
        self.assertIn('class="hero-cycle-orbit"', html)
        self.assertIn('class="hero-center-halo"', html)
        self.assertIn("Reduce &amp; Reuse", html)
        self.assertIn("Source Segregation", html)
        self.assertIn("Clean Recovery", html)
        self.assertIn("Compost &amp; Recycle", html)

        # Shared publication footer with mission, quick nav, and colophon
        self.assertIn("footer-quick-nav", html)
        self.assertIn("Global Education Hub", html)
        self.assertIn("Global Resource Directory", html)
        self.assertIn("Country Waste Guides", html)
        self.assertIn("Contact &amp; Inquiries", html)
        self.assertIn("footer-colophon", html)

    def test_hindi_hero_header_and_footer_render_without_fallback_banner(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
        ):
            self.client.post("/set-language", data={"lang": "hi", "next": "/"})
            resp = self.client.get("/")

        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('<html lang="hi" dir="ltr">', html)
        self.assertNotIn("fallback-banner", html)
        self.assertIn("एक टिकाऊ भविष्य का निर्माण", html)
        self.assertIn("वैश्विक शोध देखें", html)
        self.assertIn("कचरा श्रेणियाँ देखें", html)
        self.assertIn("न्यूनीकरण और पुनः उपयोग", html)
        self.assertIn("देश कचरा मार्गदर्शिकाएँ", html)

    def test_hero_motion_keyframes_and_reduced_motion_rules_present(self):
        css = STYLES_PATH.read_text(encoding="utf-8")
        self.assertIn("@keyframes heroOrbitFlow", css)
        self.assertIn("@keyframes heroHaloPulse", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn(".hero-journal", css)
        self.assertIn(".footer-colophon", css)

    def test_all_header_and_footer_internal_routes_return_200(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
            patch("app.list_all_published_global_modules", return_value=_mock_visuals() + _mock_additional()),
            patch("app.get_visual_module_by_slug", return_value=_mock_visuals()[0]),
            patch("app.search_global_resources", return_value=([], {"resource_types": [], "categories": [], "countries": [], "guidance_kinds": []})),
        ):
            for route in (
                "/",
                "/education",
                "/education/plastic-waste-management",
                "/resources",
                "/solutions",
                "/about",
                "/contact",
                "/contribute",
                "/guidelines",
                "/legal",
            ):
                resp = self.client.get(route)
                self.assertEqual(resp.status_code, 200, msg=f"Route failed: {route}")
                html = resp.get_data(as_text=True)
                self.assertIn("header-masthead", html)
                self.assertIn("footer-colophon", html)


if __name__ == "__main__":
    unittest.main()
