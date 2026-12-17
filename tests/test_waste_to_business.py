"""
tests/test_waste_to_business.py - Comprehensive automated verification for SMSI's
"Waste to Business" ("Turn Waste Into Opportunity.") educational knowledge hub.

Covers:
1. Main hub & detail HTML routes, HTTP status codes, and unknown-ID 404 handling.
2. Navigation placement in header primary nav and footer quick links.
3. All 7 waste categories and all 20 structured opportunities (including 20-35
   word card descriptions, valid SVG images on disk, and all 16 detail sections).
4. Progressive-enhancement search/filter routes and JSON API endpoints.
5. Educational Business Estimator calculations & error validation (profit, loss,
   breakeven, zero products, negative values, NaN/missing values).
6. Verified YouTube URLs vs honest pending-video fallback, CPCB/DIY safety alerts,
   and full English/Hindi (en/hi) rendering parity.
"""

from __future__ import annotations

import html as html_lib
import os
import re
import unittest
from unittest.mock import patch

from app import create_app
from services.waste_to_business_service import (
    ALL_WTB_OPPORTUNITIES,
    calculate_business_estimate,
    get_wtb_opportunity_by_id,
    list_wtb_categories,
    search_wtb_opportunities,
    validate_wtb_catalog,
)


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class WasteToBusinessTestCase(unittest.TestCase):
    """Test suite verifying Waste to Business hub, APIs, safety rules, i18n, and calculator."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

    def test_catalog_validation_passes_with_zero_errors(self):
        """All 7 categories and 20 opportunities pass strict structural, image, URL, and EN/HI checks."""
        errors = validate_wtb_catalog()
        self.assertEqual(errors, [])
        self.assertEqual(len(list_wtb_categories("en")), 7)
        self.assertEqual(len(ALL_WTB_OPPORTUNITIES), 20)

    def test_all_svg_assets_exist_on_disk(self):
        """Hero SVG plus every category and opportunity SVG image exists under static/."""
        expected_paths = {"/static/images/waste-to-business/wtb-hero-circular.svg"}
        for cat in list_wtb_categories("en"):
            expected_paths.add(cat["image"]["path"])
        for opp in ALL_WTB_OPPORTUNITIES:
            expected_paths.add(opp["main_image"]["path"])
            for sup in opp.get("supporting_images", []):
                expected_paths.add(sup["path"])

        for rel_web_path in expected_paths:
            fs_path = os.path.join(PROJECT_ROOT, rel_web_path.lstrip("/").replace("/", os.sep))
            self.assertTrue(os.path.isfile(fs_path), f"Missing SVG file on disk: {fs_path}")

    def test_main_page_and_navigation_links(self):
        """Homepage header/footer link cleanly to /waste-to-business and hub page renders completely."""
        home_resp = self.client.get("/")
        self.assertEqual(home_resp.status_code, 200)
        home_html = home_resp.get_data(as_text=True)
        self.assertIn('href="/waste-to-business"', home_html)

        hub_resp = self.client.get("/waste-to-business")
        self.assertEqual(hub_resp.status_code, 200)
        hub_html = html_lib.unescape(hub_resp.get_data(as_text=True))
        self.assertIn("Waste to Business", hub_html)
        self.assertIn("Turn Waste Into Opportunity.", hub_html)
        self.assertIn("wtb-hero-circular.svg", hub_html)
        self.assertIn('width="960"', hub_html)
        self.assertIn('height="320"', hub_html)
        self.assertIn('id="wtb-calculator-form"', hub_html)

        for cat in list_wtb_categories("en"):
            self.assertIn(cat["title"], hub_html)

    def test_all_20_detail_pages_render_16_sections(self):
        """Every single opportunity detail page loads HTTP 200 with all 16 section headings."""
        for opp in ALL_WTB_OPPORTUNITIES:
            resp = self.client.get(f"/waste-to-business/{opp['id']}")
            self.assertEqual(resp.status_code, 200, f"Detail page failed for {opp['id']}")
            page_html = html_lib.unescape(resp.get_data(as_text=True))
            for idx in range(1, 17):
                self.assertIn(f'id="sec-{idx}"', page_html, f"Missing sec-{idx} on {opp['id']}")
            self.assertIn(opp["en"]["title"], page_html)
            self.assertIn("2026-12-17", page_html)

    def test_unknown_opportunity_returns_404(self):
        """Unknown opportunity ID returns 404 on HTML and JSON endpoints."""
        html_resp = self.client.get("/waste-to-business/unknown-sample-id")
        self.assertEqual(html_resp.status_code, 404)

        api_resp = self.client.get("/api/waste-to-business/unknown-sample-id")
        self.assertEqual(api_resp.status_code, 404)
        self.assertEqual(api_resp.get_json()["opportunity_id"], "unknown-sample-id")

    def test_search_and_filters_on_service_page_and_api(self):
        """Category, difficulty, investment, and keyword filtering return accurate subsets."""
        organic_opps = search_wtb_opportunities(category="organic-waste", lang="en")
        self.assertEqual(len(organic_opps), 3)
        self.assertTrue(all(o["category"] == "organic-waste" for o in organic_opps))

        page_resp = self.client.get("/waste-to-business?category=paper-cardboard&investment=low")
        self.assertEqual(page_resp.status_code, 200)
        page_html = html_lib.unescape(page_resp.get_data(as_text=True))
        self.assertIn("Folded Newspaper & Reclaimed Kraft Paper Carry Bags", page_html)
        self.assertNotIn("Composting & Vermicompost Production Unit", page_html)

        api_resp = self.client.get("/api/waste-to-business?q=coir&difficulty=intermediate")
        self.assertEqual(api_resp.status_code, 200)
        payload = api_resp.get_json()
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["opportunities"][0]["id"], "coconut-coir-products")

        empty_resp = self.client.get("/api/waste-to-business?q=zzznonexistentmaterial999")
        self.assertEqual(empty_resp.status_code, 200)
        self.assertEqual(empty_resp.get_json()["count"], 0)

    def test_ewaste_special_care_safety_and_pending_videos(self):
        """Special-care E-Waste enforces authorization notice; pending-video items render honest notice."""
        ewaste_resp = self.client.get("/waste-to-business/ewaste-authorized-collection-point")
        self.assertEqual(ewaste_resp.status_code, 200)
        ewaste_html = ewaste_resp.get_data(as_text=True)
        self.assertIn("Safety Boundary:", ewaste_html)
        self.assertIn("CPCB", ewaste_html)
        self.assertIn('rel="noopener noreferrer"', ewaste_html)

        # Opportunity verified to have empty curated YouTube tutorials renders honest pending notice
        pending_opp_id = "agri-residue-pressed-boards-briquettes"
        pending_resp = self.client.get(f"/waste-to-business/{pending_opp_id}")
        self.assertEqual(pending_resp.status_code, 200)
        pending_html = pending_resp.get_data(as_text=True)
        self.assertIn("Verified Video Tutorial Pending Curation", pending_html)

    def test_youtube_tutorials_direct_links_security_and_en_hi_parity(self):
        """
        Every curated tutorial across all 7 categories and 20 opportunities renders
        a clickable title link, visible Watch on YouTube button, external-link SVG,
        metadata, and rel='noopener noreferrer' matching its exact stored URL;
        empty/missing tutorials show pending curation without any fake links.
        """
        categories_with_videos = set()
        sec13_pattern = re.compile(r'<article id="sec-13"[^>]*>(.*?)</article>', re.DOTALL)
        href_pattern = re.compile(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>', re.DOTALL)

        for lang, btn_text, pending_text in (
            ("en", "Watch on YouTube", "Verified Video Tutorial Pending Curation"),
            ("hi", "YouTube पर देखें", "सत्यापित वीडियो ट्यूटोरियल प्रतीक्षारत"),
        ):
            for raw_opp in ALL_WTB_OPPORTUNITIES:
                opp_id = raw_opp["id"]
                resp = self.client.get(f"/waste-to-business/{opp_id}?lang={lang}")
                self.assertEqual(resp.status_code, 200)
                page_html = html_lib.unescape(resp.get_data(as_text=True))

                sec13_match = sec13_pattern.search(page_html)
                self.assertIsNotNone(sec13_match, f"Missing sec-13 on {opp_id} ({lang})")
                sec13_html = sec13_match.group(1)

                stored_videos = raw_opp.get("youtube_tutorials", [])
                rendered_hrefs = href_pattern.findall(sec13_html)

                if stored_videos:
                    categories_with_videos.add(raw_opp["category"])
                    expected_urls = {v["url"] for v in stored_videos}
                    self.assertEqual(set(rendered_hrefs), expected_urls)
                    self.assertEqual(len(rendered_hrefs), len(stored_videos) * 2)
                    self.assertIn(btn_text, sec13_html)
                    self.assertIn("wtb-video-title-link", sec13_html)
                    self.assertIn("wtb-youtube-btn", sec13_html)
                    self.assertIn("wtb-external-icon", sec13_html)
                    self.assertIn('target="_blank"', sec13_html)
                    self.assertIn('rel="noopener noreferrer"', sec13_html)
                    for video in stored_videos:
                        self.assertIn(video["title"], sec13_html)
                        self.assertIn(video["channel"], sec13_html)
                        self.assertIn(video["language"], sec13_html)
                        self.assertIn(video["verified_date"], sec13_html)
                        self.assertIn(video["summary"][lang], sec13_html)
                else:
                    self.assertEqual(rendered_hrefs, [])
                    self.assertIn(pending_text, sec13_html)
                    self.assertNotIn("youtube.com", sec13_html)

        self.assertEqual(len(categories_with_videos), 7)

    def test_tutorial_with_missing_url_shows_pending_without_fake_link(self):
        """Defensive template branch: if a single tutorial entry has an empty url, emit no anchor."""
        sample = get_wtb_opportunity_by_id("vermicompost-composting", lang="en")
        self.assertIsNotNone(sample)
        assert sample is not None
        sample["youtube_tutorials"] = [
            {
                "url": "",
                "title": "Pending Institutional Workshop Recording",
                "channel": "Curated Institutional Queue",
                "language": "English",
                "verified_date": "2026-12-17",
                "summary": "Awaiting official URL confirmation.",
            }
        ]

        with patch("app.get_wtb_opportunity_by_id", return_value=sample):
            resp = self.client.get("/waste-to-business/vermicompost-composting")
        self.assertEqual(resp.status_code, 200)
        page_html = html_lib.unescape(resp.get_data(as_text=True))
        sec13 = re.search(r'<article id="sec-13"[^>]*>(.*?)</article>', page_html, re.DOTALL).group(1)
        self.assertNotIn("<a ", sec13)
        self.assertIn("Pending Institutional Workshop Recording", sec13)
        self.assertIn("Verified Video Tutorial Pending Curation", sec13)

    def test_business_calculator_accuracy_and_validation(self):
        """Educational calculator computes batch metrics accurately and rejects invalid inputs."""
        profit_res = calculate_business_estimate(
            material_quantity=100,
            material_cost=500,
            other_expenses=400,
            packaging_transport=100,
            num_products=50,
            selling_price=30,
        )
        self.assertTrue(profit_res["ok"])
        self.assertTrue(profit_res["user_estimate_only"])
        self.assertEqual(profit_res["total_cost"], 1000.0)
        self.assertEqual(profit_res["estimated_revenue"], 1500.0)
        self.assertEqual(profit_res["estimated_profit_or_loss"], 500.0)
        self.assertEqual(profit_res["cost_per_product"], 20.0)
        self.assertEqual(profit_res["outcome_status"], "profit")

        loss_res = calculate_business_estimate(
            material_quantity="50",
            material_cost="800",
            other_expenses="300",
            packaging_transport="100",
            num_products="20",
            selling_price="40",
        )
        self.assertTrue(loss_res["ok"])
        self.assertEqual(loss_res["total_cost"], 1200.0)
        self.assertEqual(loss_res["estimated_revenue"], 800.0)
        self.assertEqual(loss_res["estimated_profit_or_loss"], -400.0)
        self.assertEqual(loss_res["outcome_status"], "loss")

        breakeven_res = calculate_business_estimate(
            material_quantity=10,
            material_cost=300,
            other_expenses=100,
            packaging_transport=100,
            num_products=25,
            selling_price=20,
        )
        self.assertTrue(breakeven_res["ok"])
        self.assertEqual(breakeven_res["estimated_profit_or_loss"], 0.0)
        self.assertEqual(breakeven_res["outcome_status"], "breakeven")

        missing_err = calculate_business_estimate(
            material_quantity="",
            material_cost=100,
            other_expenses=50,
            packaging_transport=50,
            num_products=10,
            selling_price=25,
        )
        self.assertFalse(missing_err["ok"])
        self.assertEqual(missing_err["error_code"], "wtb_calc_err_missing")

        neg_err = calculate_business_estimate(
            material_quantity=10,
            material_cost=-1,
            other_expenses=0,
            packaging_transport=0,
            num_products=5,
            selling_price=10,
        )
        self.assertFalse(neg_err["ok"])
        self.assertEqual(neg_err["error_code"], "wtb_calc_err_negative")

        zero_prod_err = calculate_business_estimate(
            material_quantity=10,
            material_cost=100,
            other_expenses=0,
            packaging_transport=0,
            num_products=0,
            selling_price=10,
        )
        self.assertFalse(zero_prod_err["ok"])
        self.assertEqual(zero_prod_err["error_code"], "wtb_calc_err_products")

        nan_err = calculate_business_estimate(
            material_quantity="abc",
            material_cost=100,
            other_expenses=0,
            packaging_transport=0,
            num_products=5,
            selling_price=10,
        )
        self.assertFalse(nan_err["ok"])
        self.assertEqual(nan_err["error_code"], "wtb_calc_err_invalid")

    def test_hindi_translations_on_hub_detail_and_api(self):
        """Hindi ?lang=hi renders localized categories, 20 opportunities, and calculator UI."""
        hub_hi = self.client.get("/waste-to-business?lang=hi")
        self.assertEqual(hub_hi.status_code, 200)
        hub_hi_html = hub_hi.get_data(as_text=True)
        self.assertIn('<html lang="hi"', hub_hi_html)
        self.assertIn("कचरे से व्यवसाय", hub_hi_html)
        self.assertIn("शैक्षिक व्यवसाय लागत एवं लाभ अनुमान उपकरण", hub_hi_html)

        detail_hi = self.client.get("/waste-to-business/vermicompost-composting?lang=hi")
        self.assertEqual(detail_hi.status_code, 200)
        detail_hi_html = detail_hi.get_data(as_text=True)
        self.assertIn("कम्पोस्टिंग और वर्मीकम्पोस्ट उत्पादन इकाई", detail_hi_html)
        self.assertIn("16 व्यवस्थित शिक्षण अनुभाग", detail_hi_html)

        api_hi = self.client.get("/api/waste-to-business/flower-waste-reuse?lang=hi")
        self.assertEqual(api_hi.status_code, 200)
        self.assertEqual(api_hi.get_json()["language"], "hi")
        self.assertIn("मंदिर", api_hi.get_json()["opportunity"]["title"])

    def test_frontend_js_and_responsive_css_wtb_hooks(self):
        """Frontend main.js uses AbortController + tJs and styles.css defines mobile WTB grids."""
        js_path = os.path.join(PROJECT_ROOT, "static", "js", "main.js")
        with open(js_path, encoding="utf-8") as fh:
            js_source = fh.read()
        self.assertIn("initWtbDirectoryFilter", js_source)
        self.assertIn("initWtbCalculator", js_source)
        self.assertIn('tJs("wtb_count_template"', js_source)
        self.assertIn('"wtb_calc_err_products"', js_source)
        self.assertIn("tJs(key,", js_source)

        css_path = os.path.join(PROJECT_ROOT, "static", "css", "styles.css")
        with open(css_path, encoding="utf-8") as fh:
            css_source = fh.read()
        self.assertIn(".wtb-categories-grid", css_source)
        self.assertIn(".wtb-calc-grid", css_source)
        self.assertIn(".wtb-youtube-btn", css_source)
        self.assertIn(".wtb-video-title-link:focus-visible", css_source)


if __name__ == "__main__":
    unittest.main()
