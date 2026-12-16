"""
tests/test_education_hub_optimization.py - Tests for Compact Cards, IA & DB Projections.

Verifies:
1. All compact cards show ONLY preview diagram, title, short <=20-word description,
   lesson & quiz counts, and 'Explore Module' link across '/' and '/education'.
2. All 11 EN and HI card_summary texts stay within 20 words and keep full key parity.
3. MongoDB projections exclude bulky 21-section fields and cached hub reads reduce queries.
4. 100% of existing detailed educational content (including all 21 fields) is preserved
   across the 14 structured sections on /education/<slug>.
5. Section 10 displays matching Level 2 country_waste_guides (IN, DE, JP, KE) safely
   with projection & caching and never invents rules for uncovered categories.
"""

import html as html_lib
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app import create_app
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.schemas import COUNTRY_GUIDES_COLLECTION, GLOBAL_KNOWLEDGE_COLLECTION
from db.seed_data import SAMPLE_COUNTRY_GUIDES, SAMPLE_GLOBAL_MODULES
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from i18n.loader import find_missing_translation_keys, load_language_file
from services.education_service import (
    CARD_PROJECTION,
    COUNTRY_GUIDE_SUMMARY_PROJECTION,
    clear_education_caches,
    get_country_guides_for_category,
    get_visual_module_by_slug,
    list_additional_modules,
    list_visual_modules,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class EducationHubOptimizationTests(unittest.TestCase):
    """Validates compact cards, MongoDB projections, caching, and zero content loss."""

    def setUp(self):
        clear_education_caches()
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        clear_education_caches()

    def test_all_card_summaries_under_20_words_with_en_hi_parity(self):
        en_bundle = load_language_file("en")
        hi_bundle = load_language_file("hi")
        self.assertEqual(find_missing_translation_keys(en_bundle, hi_bundle), [])
        self.assertEqual(find_missing_translation_keys(hi_bundle, en_bundle), [])

        for lang_code, bundle in (("en", en_bundle), ("hi", hi_bundle)):
            for slug, mod_entry in bundle["catalog"]["modules"].items():
                self.assertIn("card_summary", mod_entry, msg=f"Missing card_summary for {lang_code}:{slug}")
                word_count = len(mod_entry["card_summary"].split())
                self.assertLessEqual(
                    word_count,
                    20,
                    msg=f"card_summary exceeds 20 words ({word_count}) in {lang_code}:{slug}",
                )
                # Ensure original full summary text remains preserved
                self.assertTrue(mod_entry["summary"].strip())

    def test_compact_cards_and_projected_queries_on_home_and_education_hub(self):
        # Verify projection omits bulky arrays cleanly
        for heavy_field in (
            "topic_introduction",
            "definition_and_classification",
            "environmental_impacts",
            "facts_and_statistics",
            "case_studies",
            "faqs",
            "glossary",
            "official_references",
        ):
            self.assertNotIn(heavy_field, CARD_PROJECTION)

        # Verify single cached projected query across home/hub card reads
        mock_col = MagicMock()
        seed_docs = []
        for s in VISUAL_MODULE_ORDER:
            raw = VISUAL_MODULES[s]
            seed_docs.append(
                {
                    "_id": s,
                    "slug": s,
                    "title": raw["title"],
                    "category": raw["category"],
                    "language": "en",
                    "summary": raw["summary"],
                    "diagrams": [raw["diagrams"][0]],
                    "tutorial_steps": [{"step_number": st["step_number"]} for st in raw["tutorial_steps"]],
                    "quiz": [{"question": q["question"]} for q in raw["quiz"]],
                }
            )
        mock_col.find.return_value = seed_docs
        mock_db = MagicMock()
        mock_db.__getitem__.return_value = mock_col

        with patch("services.education_service.get_database", return_value=mock_db):
            core_cards = list_visual_modules(language="en", summary_only=True)
            spec_cards = list_additional_modules(language="en", summary_only=True)

        # Both calls share 1 single projected query on global_knowledge_modules
        self.assertEqual(mock_col.find.call_count, 1)
        called_args = mock_col.find.call_args[0]
        self.assertEqual(called_args[1], CARD_PROJECTION)
        self.assertEqual(len(core_cards), 4)
        self.assertEqual(len(spec_cards), 6)
        self.assertEqual(core_cards[0]["lesson_count"], 4)
        self.assertEqual(core_cards[0]["quiz_count"], 3)
        self.assertNotIn("facts_and_statistics", core_cards[0])

        # Verify rendered homepage & Education Hub show strictly compact card layout
        for route in ("/", "/education"):
            resp = self.client.get(route)
            html = resp.get_data(as_text=True)
            self.assertEqual(resp.status_code, 200)
            self.assertIn('class="card edu-card', html)
            self.assertIn("Explore Module →", html)
            self.assertIn("Lessons", html)
            self.assertIn("Quizzes", html)
            # Detailed glossary / safety lists should NOT bloat homepage or hub cards
            self.assertNotIn('id="module-quiz-form"', html)
            self.assertNotIn('class="sci-definition-box"', html)

        # Verify refined compact card CSS rules prevent cropping and preserve equal height
        css_text = (Path(__file__).resolve().parent.parent / "static" / "css" / "styles.css").read_text(
            encoding="utf-8"
        )
        self.assertIn("grid-auto-rows: 1fr;", css_text)
        self.assertIn("height: 114px;", css_text)
        self.assertIn("object-fit: contain;", css_text)
        self.assertIn("-webkit-line-clamp: 3;", css_text)
        self.assertIn("line-clamp: 3;", css_text)

    def test_section_10_country_guides_projected_cached_and_truthful(self):
        mock_col = MagicMock()
        mock_col.find.return_value = [dict(g) for g in SAMPLE_COUNTRY_GUIDES]
        mock_db = MagicMock()
        mock_db.__getitem__.return_value = mock_col

        with patch("services.education_service.get_database", return_value=mock_db):
            plastic_guides = get_country_guides_for_category("plastic-management")
            bio_guides = get_country_guides_for_category("biomedical-waste")

        # 2 calls use 1 single projected query via TTL cache
        self.assertEqual(mock_col.find.call_count, 1)
        self.assertEqual(mock_col.find.call_args[0][1], COUNTRY_GUIDE_SUMMARY_PROJECTION)
        self.assertEqual([g["country_code"] for g in plastic_guides], ["DE", "JP", "KE"])
        self.assertEqual(bio_guides, [])

        # Live detail page renders matching guides cleanly for plastic & none fabricated for biomedical
        plastic_html = self.client.get("/education/plastic-waste-management").get_data(as_text=True)
        self.assertIn("Section 10", plastic_html)
        self.assertIn("Germany", plastic_html)
        self.assertIn("Japan", plastic_html)
        self.assertIn("Kenya", plastic_html)

        bio_html = self.client.get("/education/biomedical-waste").get_data(as_text=True)
        self.assertIn("No starter country guide entry covers this specific category yet", bio_html)

    def test_100_percent_educational_content_preserved_across_all_11_modules(self):
        all_slugs = list(VISUAL_MODULE_ORDER) + list(ADDITIONAL_MODULE_ORDER) + [
            SAMPLE_GLOBAL_MODULES[0]["slug"]
        ]
        for slug in all_slugs:
            expected_mod = get_visual_module_by_slug(slug=slug, language="en")
            self.assertIsNotNone(expected_mod, msg=f"Module missing: {slug}")
            html = html_lib.unescape(self.client.get(f"/education/{slug}").get_data(as_text=True))

            self.assertIn(expected_mod["topic_introduction"], html, msg=f"Missing intro in {slug}")
            self.assertIn(expected_mod["summary"], html, msg=f"Missing summary in {slug}")
            for field in (
                "learning_objectives",
                "universal_principles",
                "practical_actions",
                "safety_notes",
                "sources_and_causes",
                "environmental_impacts",
                "human_health_considerations",
                "waste_lifecycle",
                "prevention_methods",
            ):
                for item in expected_mod.get(field) or []:
                    self.assertIn(item, html, msg=f"Missing {field} item in {slug}")

            if expected_mod.get("definition_and_classification"):
                self.assertIn(expected_mod["definition_and_classification"], html)

            if expected_mod.get("waste_hierarchy_guidance"):
                for step_val in expected_mod["waste_hierarchy_guidance"].values():
                    self.assertIn(step_val, html)

            for item in expected_mod.get("facts_and_statistics") or []:
                self.assertIn(item["stat"], html)
            for item in expected_mod.get("case_studies") or []:
                self.assertIn(item["title"], html)
            for item in expected_mod.get("common_misconceptions") or []:
                self.assertIn(item["myth"], html)
            for item in expected_mod.get("faqs") or []:
                self.assertIn(item["question"], html)
            for item in expected_mod.get("glossary") or []:
                self.assertIn(item["term"], html)
            for item in expected_mod.get("official_references") or []:
                self.assertIn(item["title"], html)
            for item in expected_mod.get("tutorial_steps") or []:
                self.assertIn(item["title"], html)
            for item in expected_mod.get("quiz") or []:
                self.assertIn(item["question"], html)


if __name__ == "__main__":
    unittest.main()
