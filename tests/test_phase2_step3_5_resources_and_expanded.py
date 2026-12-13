"""
tests/test_phase2_step3_5_resources_and_expanded.py - Tests for Phase 2 Step 3.5.

Covers:
1. Verified Global Resource Directory schema, MongoDB collection, indexes, and search/filter APIs.
2. Expanded 21-section curriculum across all 4 core modules + 6 new specialized modules.
3. 10 original local SVG infographics serving cleanly on Flask routes.
4. Professional 7-section global footer across pages and all governance/solution routes.
"""

import unittest
from pathlib import Path

from app import create_app
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.connection import close_mongo_client, get_database
from db.init_db import ensure_global_resources
from db.resources_data import VERIFIED_GLOBAL_RESOURCES
from db.schemas import (
    GLOBAL_RESOURCES_COLLECTION,
    build_global_knowledge_document,
    build_global_resource_document,
)
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Phase2Step35ExpandedDataTests(unittest.TestCase):
    """Validates all 10 expanded educational modules and verified global resources."""

    def test_all_ten_modules_contain_all_21_required_sections(self):
        all_modules = {**VISUAL_MODULES, **ADDITIONAL_MODULES}
        self.assertEqual(len(all_modules), 10)

        required_expanded_keys = (
            "topic_introduction",
            "learning_objectives",
            "definition_and_classification",
            "sources_and_causes",
            "environmental_impacts",
            "human_health_considerations",
            "waste_lifecycle",
            "prevention_methods",
            "waste_hierarchy_guidance",
            "tutorial_steps",
            "diagrams",
            "images",
            "videos",
            "safety_notes",
            "case_studies",
            "facts_and_statistics",
            "common_misconceptions",
            "faqs",
            "glossary",
            "official_references",
            "quiz",
        )

        for slug, raw_mod in all_modules.items():
            doc = build_global_knowledge_document(raw_mod)
            for key in required_expanded_keys:
                self.assertIn(key, doc, msg=f"Missing section '{key}' on module '{slug}'")
                self.assertTrue(doc[key], msg=f"Empty section '{key}' on module '{slug}'")

            # Every stat must have a source name, year, and HTTPS source URL
            for stat_item in doc["facts_and_statistics"]:
                self.assertGreaterEqual(stat_item["year"], 2015)
                self.assertTrue(stat_item["source_url"].startswith("https://"))

            # Confirm SVG file exists on disk
            for diag in doc["diagrams"]:
                svg_path = PROJECT_ROOT / diag["image_url"].lstrip("/")
                self.assertTrue(svg_path.exists(), msg=f"Missing SVG {svg_path}")

            # Confirm real photo/video slots remain cleanly pending verified media
            for img in doc["images"]:
                self.assertIsNone(img["image_url"])
                self.assertEqual(img["media_status"], "pending_verified_media")
            for vid in doc["videos"]:
                self.assertIsNone(vid["video_url"])
                self.assertEqual(vid["media_status"], "pending_verified_media")

    def test_all_verified_resources_pass_schema_validation(self):
        self.assertGreaterEqual(len(VERIFIED_GLOBAL_RESOURCES), 25)
        verified_urls = set()
        for raw_res in VERIFIED_GLOBAL_RESOURCES:
            doc = build_global_resource_document(raw_res)
            self.assertTrue(doc["official_url"].startswith("https://"))
            verified_urls.add(doc["official_url"])

        # Ensure key required portals are present with canonical HTTPS URLs
        expected_urls = {
            "https://www.unep.org/en/solid-waste-management",
            "https://www.who.int/news-room/fact-sheets/detail/health-care-waste",
            "https://www.basel.int/",
            "https://cpcb.gov.in/",
            "https://swm.cpcb.gov.in/",
            "https://cpcb.gov.in/e-waste-rules",
            "https://pwm.cpcb.gov.in/",
            "https://www.epa.gov/international-cooperation/directory-waste-resources-web",
            "https://wedocs.unep.org/handle/20.500.11822/44939",
        }
        self.assertTrue(expected_urls.issubset(verified_urls))


class Phase2Step35WebAndAtlasIntegrationTests(unittest.TestCase):
    """Verifies MongoDB global_resources collection, /resources filters, 10 modules, and footer."""

    @classmethod
    def setUpClass(cls):
        ensure_global_resources()
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls):
        close_mongo_client()

    def test_01_atlas_global_resources_collection_and_indexes_exist(self):
        db = get_database()
        self.assertIn(GLOBAL_RESOURCES_COLLECTION, db.list_collection_names())
        indexes = db[GLOBAL_RESOURCES_COLLECTION].index_information()
        self.assertIn("uq_resource_slug", indexes)
        self.assertTrue(indexes["uq_resource_slug"].get("unique"))
        self.assertIn("idx_resource_type_status", indexes)
        self.assertIn("idx_resource_country_status", indexes)
        self.assertIn("idx_resource_categories_status", indexes)
        self.assertGreaterEqual(db[GLOBAL_RESOURCES_COLLECTION].count_documents({}), 25)

    def test_02_resources_page_and_api_search_filters(self):
        resp = self.client.get("/resources")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Global Waste-Management Resource Directory", html)
        self.assertIn("Official Regulatory / Agency Guidance", html)
        self.assertIn("2026-12-13", html)

        # Search by keyword + country + category via API
        unep_resp = self.client.get("/api/resources?q=UNEP")
        unep_data = unep_resp.get_json()
        self.assertEqual(unep_resp.status_code, 200)
        self.assertGreaterEqual(unep_data["count"], 3)

        india_resp = self.client.get("/api/resources?country=IN&type=government")
        india_data = india_resp.get_json()
        self.assertEqual(india_resp.status_code, 200)
        self.assertGreaterEqual(india_data["count"], 6)
        for item in india_data["resources"]:
            self.assertEqual(item["country_code"], "IN")
            self.assertEqual(item["resource_type"], "government")

        bio_resp = self.client.get("/api/resources?category=biomedical-waste")
        bio_data = bio_resp.get_json()
        self.assertEqual(bio_resp.status_code, 200)
        self.assertGreaterEqual(bio_data["count"], 2)

    def test_03_all_ten_module_pages_and_svgs_render_21_sections(self):
        all_slugs = VISUAL_MODULE_ORDER + ADDITIONAL_MODULE_ORDER
        for slug in all_slugs:
            resp = self.client.get(f"/education/{slug}")
            html = resp.get_data(as_text=True)
            self.assertEqual(resp.status_code, 200, msg=f"Failed rendering /education/{slug}")
            self.assertIn("Learning Objectives", html)
            self.assertIn("Definition &amp; Classification", html)
            self.assertIn("Environmental Impacts", html)
            self.assertIn("Human Health Considerations", html)
            self.assertIn("Waste Lifecycle", html)
            self.assertIn("Prevention Methods", html)
            self.assertIn("Facts &amp; Statistics (With Verified Citations)", html)
            self.assertIn("Real-World Case Studies", html)
            self.assertIn("Common Misconceptions", html)
            self.assertIn("Frequently Asked Questions", html)
            self.assertIn("Glossary of Key Terms", html)
            self.assertIn("Further Reading &amp; Official References", html)
            self.assertIn('id="module-quiz-form"', html)

            mod = {**VISUAL_MODULES, **ADDITIONAL_MODULES}[slug]
            svg_url = mod["diagrams"][0]["image_url"]
            with self.client.get(svg_url) as svg_resp:
                self.assertEqual(svg_resp.status_code, 200)
                self.assertIn("image/svg+xml", svg_resp.content_type)

    def test_04_education_api_scopes_and_specialized_modules(self):
        core_data = self.client.get("/api/education/modules").get_json()
        self.assertEqual(core_data["count"], 4)

        spec_data = self.client.get("/api/education/modules?scope=specialized").get_json()
        self.assertEqual(spec_data["count"], 6)

        all_data = self.client.get("/api/education/modules?scope=all").get_json()
        self.assertEqual(all_data["count"], 11)

        bat_resp = self.client.get("/api/education/modules/battery-waste")
        self.assertEqual(bat_resp.status_code, 200)
        self.assertEqual(bat_resp.get_json()["module"]["category"], "battery-waste")

    def test_05_professional_footer_and_governance_routes_return_200(self):
        home_html = self.client.get("/").get_data(as_text=True)
        for footer_heading in (
            "Learn",
            "Waste Solutions",
            "Global Organizations",
            "Government Resources",
            "Research &amp; Reports",
            "About SMSI",
            "Legal",
        ):
            self.assertIn(footer_heading, home_html)

        for route in ("/solutions", "/about", "/contact", "/contribute", "/guidelines", "/legal"):
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, msg=f"Footer route failed: {route}")


if __name__ == "__main__":
    unittest.main()
