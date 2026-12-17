"""
tests/test_phase2_visual_modules.py - Automated tests for Phase 2 Step 3
(Visual Educational Learning System).

Covers:
1. Schema validation for image/video metadata, 5R hierarchy, tutorials, and quizzes.
2. Verification that local SVG infographics exist on disk and zero fake URLs exist.
3. Non-destructive visual initialization behavior (mocked + live Atlas verification).
4. Live Flask page routes (/education, /education/<slug>, /) and JSON APIs
   (/api/education/modules, /api/education/modules/<slug>) backed by MongoDB Atlas.
"""

import unittest
from pathlib import Path
from unittest.mock import MagicMock

from app import create_app
from db.connection import close_mongo_client, get_database
from db.init_db import ensure_visual_learning_modules
from db.schemas import (
    GLOBAL_KNOWLEDGE_COLLECTION,
    build_global_knowledge_document,
    build_image_metadata,
    build_video_metadata,
)
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Phase2VisualSchemaAndMediaUnitTests(unittest.TestCase):
    """Unit tests validating visual metadata fields, SVG files, and zero fake URLs."""

    def test_all_four_visual_modules_pass_schema_validation(self):
        self.assertEqual(len(VISUAL_MODULE_ORDER), 4)
        for slug in VISUAL_MODULE_ORDER:
            doc = build_global_knowledge_document(VISUAL_MODULES[slug])
            self.assertEqual(doc["slug"], slug)
            self.assertIn("topic_introduction", doc)
            self.assertGreaterEqual(len(doc["diagrams"]), 1)
            self.assertGreaterEqual(len(doc["images"]), 1)
            self.assertGreaterEqual(len(doc["tutorial_steps"]), 4)
            self.assertGreaterEqual(len(doc["videos"]), 1)
            self.assertIn("waste_hierarchy_guidance", doc)
            self.assertGreaterEqual(len(doc["quiz"]), 3)

    def test_local_svg_diagrams_exist_and_no_fake_external_urls_used(self):
        for slug, raw_mod in VISUAL_MODULES.items():
            for diag in raw_mod["diagrams"]:
                self.assertEqual(diag["media_status"], "verified")
                self.assertTrue(diag["image_url"].startswith("/static/images/diagrams/"))
                svg_path = PROJECT_ROOT / diag["image_url"].lstrip("/")
                self.assertTrue(
                    svg_path.exists(),
                    msg=f"Missing local SVG diagram for {slug}: {svg_path}",
                )

            # Confirm real photo & video slots never use invented external URLs
            for img in raw_mod["images"]:
                self.assertIsNone(img["image_url"])
                self.assertEqual(img["media_status"], "pending_verified_media")
            for step in raw_mod["tutorial_steps"]:
                self.assertIsNone(step["image"]["image_url"])
                self.assertEqual(step["image"]["media_status"], "pending_verified_media")
            for vid in raw_mod["videos"]:
                self.assertIsNone(vid["video_url"])
                self.assertEqual(vid["media_status"], "pending_verified_media")

    def test_image_and_video_metadata_validators_enforce_fields(self):
        with self.assertRaises(ValueError):
            build_image_metadata(
                {
                    "image_url": "http://insecure-unverified.example/img.jpg",
                    "alt_text": "Example",
                    "caption": "Example",
                    "license": "CC0",
                }
            )

        with self.assertRaises(ValueError):
            build_video_metadata(
                {
                    "video_url": None,
                    "title": "Sample Video",
                    "source": "Partner",
                    "duration": "3 min",
                    "media_status": "verified",
                }
            )


class Phase2VisualMockUpgradeTests(unittest.TestCase):
    """Mock tests confirming non-destructive enrichment when collMod is permitted."""

    def test_visual_upgrade_inserts_missing_and_enriches_existing_non_destructively(self):
        mock_db = MagicMock()
        mock_db.name = "mock_smsi_db"
        mock_db.list_collection_names.return_value = [GLOBAL_KNOWLEDGE_COLLECTION]
        mock_db.command.return_value = {"ok": 1}

        mock_col = MagicMock()
        mock_col.create_index.side_effect = lambda keys, name, unique: name
        mock_col.count_documents.return_value = 5

        existing_compost_doc = build_global_knowledge_document(
            {
                "slug": "composting-organic-waste",
                "title": "Composting Basics: Turning Organics into Living Soil",
                "category": "composting",
                "summary": "Existing Step 2 summary.",
                "universal_principles": ["Existing principle."],
                "practical_actions": ["Existing action."],
                "safety_notes": ["Existing safety note."],
            }
        )
        existing_compost_doc["_id"] = "existing-compost-id"

        def find_one_side_effect(query):
            if query.get("slug") == "composting-organic-waste":
                return existing_compost_doc
            return None

        mock_col.find_one.side_effect = find_one_side_effect
        mock_db.__getitem__.return_value = mock_col

        summary = ensure_visual_learning_modules(database=mock_db)

        self.assertTrue(summary["schema_upgraded"])
        self.assertEqual(summary["modules_inserted"], 3)
        self.assertEqual(summary["modules_enriched"], 1)
        mock_col.delete_many.assert_not_called()
        mock_db.drop_collection.assert_not_called()


class Phase2VisualWebAndApiIntegrationTests(unittest.TestCase):
    """Live Atlas + Flask test_client verification for Phase 2 Step 3 pages and APIs."""

    @classmethod
    def setUpClass(cls):
        # Ensure all 4 base/visual modules exist in Atlas without touching existing data.
        ensure_visual_learning_modules()
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

    @classmethod
    def tearDownClass(cls):
        close_mongo_client()

    def test_01_atlas_preserves_waste_reduction_and_has_all_four_visual_slugs(self):
        db = get_database()
        slugs = {
            doc["slug"]
            for doc in db[GLOBAL_KNOWLEDGE_COLLECTION].find({}, {"slug": 1})
        }
        self.assertIn("waste-reduction-fundamentals", slugs)
        for required_slug in VISUAL_MODULE_ORDER:
            self.assertIn(required_slug, slugs)

    def test_02_homepage_contains_links_to_visual_modules_and_hub(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("/education", html)
        for slug in VISUAL_MODULE_ORDER:
            self.assertIn(f"/education/{slug}", html)

    def test_03_education_hub_renders_all_four_modules(self):
        response = self.client.get("/education")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("SMSI Visual Educational Learning System", html)
        self.assertIn("Plastic Waste", html)
        self.assertIn("E-Waste", html)
        self.assertIn("Organic Waste", html)
        self.assertIn("Hazardous Waste", html)
        self.assertIn("waste-reduction-fundamentals", html)

    def test_04_all_four_module_detail_pages_and_svgs_render_cleanly(self):
        for slug in VISUAL_MODULE_ORDER:
            response = self.client.get(f"/education/{slug}")
            html = response.get_data(as_text=True)

            self.assertEqual(response.status_code, 200, msg=f"Failed loading /education/{slug}")
            self.assertIn("Topic Introduction", html)
            self.assertIn("Process Diagram", html)
            self.assertIn("Step-by-Step Visual Tutorial", html)
            self.assertIn("Educational Video Resources", html)
            self.assertIn("Important Safety Guidelines", html)
            self.assertIn("Reduce, Reuse, Repair, Recycle", html)
            self.assertIn('id="module-quiz-form"', html)
            self.assertIn("Wikimedia Commons", html)
            self.assertIn("Watch Video", html)
            self.assertIn("https://www.youtube-nocookie.com/embed/", html)
            self.assertIn("Universal Guidance Only (Separate from Country Rules)", html)

            # Verify local SVG asset serves with 200 OK and SVG content
            svg_url = VISUAL_MODULES[slug]["diagrams"][0]["image_url"]
            with self.client.get(svg_url) as svg_resp:
                self.assertEqual(svg_resp.status_code, 200)
                self.assertIn("image/svg+xml", svg_resp.content_type)
                self.assertIn(
                    "Attribution: Original Infographic by SMSI",
                    svg_resp.get_data(as_text=True),
                )

    def test_05_unknown_module_returns_404(self):
        response = self.client.get("/education/unknown-module-slug")
        self.assertEqual(response.status_code, 404)

    def test_06_education_json_apis_return_metadata_and_utc_timestamps(self):
        list_resp = self.client.get("/api/education/modules")
        list_data = list_resp.get_json()
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(list_data["count"], 4)

        plastic_resp = self.client.get("/api/education/modules?category=plastic-management")
        plastic_data = plastic_resp.get_json()
        self.assertEqual(plastic_resp.status_code, 200)
        self.assertEqual(plastic_data["count"], 1)
        self.assertEqual(plastic_data["modules"][0]["slug"], "plastic-waste-management")

        detail_resp = self.client.get("/api/education/modules/hazardous-waste-management")
        detail_data = detail_resp.get_json()
        self.assertEqual(detail_resp.status_code, 200)
        module = detail_data["module"]
        self.assertTrue(module["created_at_utc"].endswith("Z"))
        self.assertIn("image_url", module["images"][0])
        self.assertIn("alt_text", module["images"][0])
        self.assertIn("caption", module["images"][0])
        self.assertIn("source_url", module["images"][0])
        self.assertIn("license", module["images"][0])
        self.assertIn("video_url", module["videos"][0])
        self.assertIn("title", module["videos"][0])
        self.assertIn("source", module["videos"][0])
        self.assertIn("duration", module["videos"][0])

        not_found = self.client.get("/api/education/modules/nonexistent")
        self.assertEqual(not_found.status_code, 404)


if __name__ == "__main__":
    unittest.main()
