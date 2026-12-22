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

        # Sidebar + top toolbar + language selector + hamburger/collapse button + auth buttons
        self.assertIn('id="site-sidebar"', html)
        self.assertIn("header-masthead", html)
        self.assertIn("top-toolbar", html)
        self.assertIn("Global Waste Research Foundation", html)
        self.assertIn('id="toolbar-search-input"', html)
        self.assertIn('id="lang-select"', html)
        self.assertIn('id="nav-toggle"', html)
        self.assertIn('id="primary-nav"', html)
        self.assertIn('href="/community/auth/login"', html)
        self.assertIn('href="/community/auth/register"', html)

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

    def test_header_nav_excludes_country_guides_and_global_ideas_while_sections_remain(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
        ):
            en_html = self.client.get("/").get_data(as_text=True)
            self.client.post("/set-language", data={"lang": "hi", "next": "/"})
            hi_html = self.client.get("/").get_data(as_text=True)

        for html_doc in (en_html, hi_html):
            header_nav = html_doc.split('<nav id="primary-nav"')[1].split("</nav>")[0]
            expected_hrefs = [
                'href="/"',
                'href="/waste-to-business"',
                'href="/education"',
                'href="/resources"',
                'href="/community"',
                'href="/#education"',
                'href="/#support"',
            ]
            last_pos = -1
            for href in expected_hrefs:
                pos = header_nav.find(href)
                self.assertNotEqual(pos, -1, msg=f"Missing sidebar link: {href}")
                self.assertGreater(pos, last_pos, msg=f"Sidebar link out of order: {href}")
                last_pos = pos

            self.assertNotIn("#countries", header_nav)
            self.assertNotIn("#ideas", header_nav)
            self.assertNotIn("Country Guides", header_nav)
            self.assertNotIn("Global Ideas", header_nav)
            self.assertNotIn("देश मार्गदर्शिकाएँ", header_nav)
            self.assertNotIn("वैश्विक विचार", header_nav)

            # Active highlight on Home and mission statement pinned inside sidebar footer
            self.assertIn('class="is-active"', header_nav)
            self.assertIn('aria-current="page"', header_nav)
            sidebar_footer = html_doc.split('class="sidebar-footer"')[1].split("</aside>")[0]
            self.assertTrue(sidebar_footer.strip())

            # Mobile toggle controls and homepage target sections/footer links must stay intact.
            self.assertIn('aria-controls="primary-nav"', html_doc)
            self.assertIn('<section id="countries"', html_doc)
            self.assertIn('<section id="ideas"', html_doc)
            self.assertIn('class="footer-quick-nav"', html_doc)

        en_nav = en_html.split('<nav id="primary-nav"')[1].split("</nav>")[0]
        for label in (
            "Home",
            "Waste to Business",
            "Visual Modules",
            "Global Resources",
            "Community",
            "Global Education",
            "Open Access &amp; Support",
        ):
            self.assertIn(label, en_nav)

        self.assertIn("Country Waste Guides", en_html.split('class="footer-quick-nav"')[1].split("</nav>")[0])

    def test_mobile_responsive_breakpoints_and_header_hero_rules(self):
        css = STYLES_PATH.read_text(encoding="utf-8")
        for breakpoint in (
            "@media (max-width: 860px)",
            "@media (max-width: 768px)",
            "@media (max-width: 600px)",
            "@media (max-width: 480px)",
            "@media (max-width: 360px)",
        ):
            self.assertIn(breakpoint, css)

        self.assertIn("body.sidebar-collapsed .app-shell", css)
        self.assertIn("appearance: none;", css)
        mobile_css = css.split("@media (max-width: 600px)")[1]
        self.assertIn("line-clamp: 2;", mobile_css)
        self.assertIn("clamp(2.125rem, 8.8vw, 2.375rem)", mobile_css)
        self.assertIn("min-height: 44px;", mobile_css)
        self.assertIn("width: 132px;", mobile_css)
        self.assertIn("width: 128px;", mobile_css)
        self.assertIn("width: 126px;", mobile_css)
        self.assertNotIn("max-width: 102px;", mobile_css)
        self.assertNotIn("max-width: 94px;", mobile_css)
        self.assertIn(".pillars-grid", css.split("@media (max-width: 768px)")[1])
        self.assertIn(".countries-compact-grid", css.split("@media (max-width: 768px)")[1])

        js_path = STYLES_PATH.parent.parent / "js" / "main.js"
        js_text = js_path.read_text(encoding="utf-8")
        self.assertIn("closeDrawer", js_text)
        self.assertIn("smsi_sidebar_collapsed_v1", js_text)
        self.assertIn('event.key === "Escape"', js_text)

    def test_hero_story_background_animation_structure_and_reduced_motion(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
        ):
            resp = self.client.get("/")

        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        hero_section = html.split('<section class="hero-section">')[1].split("</section>")[0]
        backdrop_pos = hero_section.find('class="hero-story-backdrop"')
        journal_pos = hero_section.find('class="container article-container hero-journal"')
        self.assertNotEqual(backdrop_pos, -1)
        self.assertNotEqual(journal_pos, -1)
        self.assertLess(backdrop_pos, journal_pos)
        self.assertIn('class="hero-story-backdrop" aria-hidden="true"', hero_section)
        self.assertIn('class="hero-story-svg"', hero_section)
        self.assertIn('class="hero-story-mobile-svg"', hero_section)
        self.assertIn('viewBox="0 0 560 165"', hero_section)
        for stage_marker in (
            "hero-waste-drift",
            "hero-segregate-drop",
            "hero-recycle-spin",
            "hero-product-rise",
            "hero-turbine-spin",
            "hero-leaf-drift-a",
        ):
            self.assertGreaterEqual(hero_section.count(stage_marker), 2)

        # Ensure CSS-animated <g class="hero-story-anim..."> nodes never carry conflicting inline transform= attributes.
        self.assertNotRegex(hero_section, r'<g[^>]*class="[^"]*hero-story-anim[^"]*"[^>]*transform=')
        self.assertNotRegex(hero_section, r'<g[^>]*transform="[^"]*"[^>]*class="[^"]*hero-story-anim')

        css = STYLES_PATH.read_text(encoding="utf-8")
        hero_css_path = STYLES_PATH.parent / "hero_story.css"
        self.assertTrue(hero_css_path.is_file())
        self.assertIn("css/hero_story.css", html)
        hero_css = hero_css_path.read_text(encoding="utf-8")

        self.assertIn("z-index: 1;", css.split(".hero-journal {")[1].split("}")[0])
        self.assertIn("overflow: hidden;", css.split(".hero-section {")[1].split("}")[0])
        self.assertIn("pointer-events: none;", hero_css.split(".hero-story-backdrop {")[1].split("}")[0])
        for keyframe in (
            "@keyframes heroStoryStream",
            "@keyframes heroStorySpin",
            "@keyframes heroWasteDrift",
            "@keyframes heroSegregateDrop",
            "@keyframes heroProductRise",
            "@keyframes heroSunBreath",
            "@keyframes heroLeafDriftA",
            "@keyframes heroLeafDriftB",
        ):
            self.assertIn(keyframe, hero_css)
        reduced_css = hero_css.split("@media (prefers-reduced-motion: reduce)")[1]
        self.assertIn(".hero-story-anim", reduced_css)
        for bp in ("@media (max-width: 860px)", "@media (max-width: 600px)", "@media (max-width: 480px)", "@media (max-width: 360px)"):
            self.assertIn(bp, hero_css)
            self.assertIn("padding-bottom:", hero_css.split(bp)[1].split("}")[0])
        self.assertIn(".hero-story-mobile-svg", hero_css.split("@media (max-width: 860px)")[1])
        self.assertIn("display: block;", hero_css.split("@media (max-width: 860px)")[1])
        self.assertIn(".hero-story-mobile-svg", hero_css.split("@media (max-width: 600px)")[1])


if __name__ == "__main__":
    unittest.main()
