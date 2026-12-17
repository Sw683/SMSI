"""Automated tests for SMSI's compact Global Waste Management country section."""

from __future__ import annotations

import unittest

from app import create_app
from data.country_profiles import COUNTRY_PROFILES
from data.global_catalog import GLOBAL_COUNTRIES
from i18n.loader import find_missing_translation_keys, load_language_file
from services.country_service import compare_countries, get_country_detail, list_countries


class GlobalCountriesSectionTests(unittest.TestCase):
    """Verify compact country cards, filtering, 6-section detail pages, comparison, EN/HI, and regressions."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.testing = True
        cls.client = cls.app.test_client()

    def test_01_all_catalog_countries_present_and_8_priority_featured(self):
        catalog_codes = {item["code"] for item in GLOBAL_COUNTRIES}
        profile_codes = {item["code"] for item in COUNTRY_PROFILES}
        self.assertEqual(profile_codes, catalog_codes)
        self.assertEqual(len(COUNTRY_PROFILES), 15)

        featured = list_countries(lang="en", featured_only=True)
        self.assertEqual(
            {c["code"] for c in featured},
            {"IN", "DE", "JP", "US", "GB", "AU", "CA", "FR"},
        )

        # Continent filter
        oceania = list_countries(lang="en", continent="oceania")
        self.assertEqual([c["code"] for c in oceania], ["AU"])
        europe = list_countries(lang="en", continent="europe")
        self.assertEqual({c["code"] for c in europe}, {"DE", "GB", "FR"})

        # Bilingual keyword search (English & Hindi)
        self.assertEqual([c["code"] for c in list_countries(lang="en", q="Australia")], ["AU"])
        self.assertEqual([c["code"] for c in list_countries(lang="hi", q="जर्मनी")], ["DE"])

    def test_02_homepage_renders_compact_global_waste_management_section(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)

        self.assertIn("Global Waste Management", html)
        self.assertIn("Learn how different countries manage waste and recycling.", html)
        self.assertNotIn("Built for Every Country Worldwide", html)
        self.assertIn('id="country-search-input"', html)
        self.assertIn('id="country-continent-select"', html)
        self.assertIn('id="country-featured-checkbox"', html)
        self.assertIn('id="country-compare-box"', html)
        self.assertIn("Compare Countries", html)
        self.assertIn("Explore &rarr;", html)
        self.assertIn("header language selector only translates display text", html)

    def test_03_all_15_country_detail_pages_and_apis_render_six_sections(self):
        for raw in COUNTRY_PROFILES:
            slug = raw["slug"]
            code = raw["code"]

            for identifier in (slug, code):
                resp = self.client.get(f"/countries/{identifier}")
                self.assertEqual(resp.status_code, 200, msg=f"Failed /countries/{identifier}")
                html = resp.get_data(as_text=True)
                for section_heading in (
                    "1. Overview",
                    "2. Waste Rules",
                    "3. Recycling System",
                    "4. Policies",
                    "5. Business Opportunities",
                    "6. Learn More",
                ):
                    self.assertIn(section_heading, html, msg=f"Missing {section_heading} on {identifier}")
                self.assertIn("Read More", html)
                self.assertIn("National Policy vs Local Rules:", html)

            detail = get_country_detail(slug, lang="en")
            self.assertIsNotNone(detail)
            for biz in detail["business_opportunities"]:
                wtb_resp = self.client.get(f"/waste-to-business/{biz['id']}")
                self.assertEqual(wtb_resp.status_code, 200, msg=f"Broken WTB link {biz['id']} on {slug}")

            api_resp = self.client.get(f"/api/countries/{slug}")
            self.assertEqual(api_resp.status_code, 200)
            self.assertEqual(api_resp.get_json()["country"]["code"], code)

        # Partial countries transparently flag pending national stats/policies without inventing data
        partial_html = self.client.get("/countries/nigeria").get_data(as_text=True)
        self.assertIn("Verified Metric Pending", partial_html)
        self.assertIn("Policy Verification Pending", partial_html)

        # 404 on unknown country
        self.assertEqual(self.client.get("/countries/unknown-land").status_code, 404)
        self.assertEqual(self.client.get("/api/countries/unknown-land").status_code, 404)

    def test_04_country_directory_compare_route_and_api(self):
        comp = compare_countries("US", "FR", lang="en")
        self.assertEqual(comp["country_a"]["code"], "US")
        self.assertEqual(comp["country_b"]["code"], "FR")
        self.assertEqual(len(comp["rows"]), 5)
        self.assertEqual(
            [r["key"] for r in comp["rows"]],
            [
                "waste_segregation",
                "recycling_systems",
                "ewaste_management",
                "organic_waste_management",
                "major_policies",
            ],
        )

        api_resp = self.client.get("/api/countries/compare?a=JP&b=AU&lang=en")
        self.assertEqual(api_resp.status_code, 200)
        payload = api_resp.get_json()
        self.assertEqual(payload["country_a"]["code"], "JP")
        self.assertEqual(payload["country_b"]["code"], "AU")
        self.assertEqual(len(payload["rows"]), 5)

        page_resp = self.client.get("/countries?continent=asia&a=IN&b=JP")
        self.assertEqual(page_resp.status_code, 200)
        page_html = page_resp.get_data(as_text=True)
        self.assertIn("India", page_html)
        self.assertIn("Japan", page_html)

    def test_05_en_hi_translation_parity_hindi_pages_and_no_regressions(self):
        en_bundle = load_language_file("en")
        hi_bundle = load_language_file("hi")
        self.assertEqual(find_missing_translation_keys(en_bundle, hi_bundle), [])
        self.assertEqual(find_missing_translation_keys(hi_bundle, en_bundle), [])

        hi_home = self.client.get("/?lang=hi")
        self.assertEqual(hi_home.status_code, 200)
        hi_home_html = hi_home.get_data(as_text=True)
        self.assertIn("वैश्विक कचरा प्रबंधन", hi_home_html)
        self.assertIn("देशों की तुलना करें", hi_home_html)
        self.assertIn("विस्तार से जानें", hi_home_html)

        hi_detail = self.client.get("/countries/germany?lang=hi")
        self.assertEqual(hi_detail.status_code, 200)
        hi_detail_html = hi_detail.get_data(as_text=True)
        self.assertIn("जर्मनी", hi_detail_html)
        self.assertIn("1. अवलोकन", hi_detail_html)
        self.assertIn("4. नीतियाँ", hi_detail_html)
        self.assertIn("और पढ़ें", hi_detail_html)

        # Ensure existing platform sections remain completely healthy
        for existing_route in ("/education", "/education/plastic-waste-management", "/waste-to-business", "/resources", "/api/catalog"):
            self.assertEqual(self.client.get(existing_route).status_code, 200, msg=f"Regression on {existing_route}")
        self.assertEqual(self.client.post("/api/survey/responses", json={}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
