"""
tests/test_phase2_education_db.py - Automated tests for Phase 2 Step 2.

Safety guarantee:
- Schema unit tests and mock tests never modify production data.
- Live Atlas verification tests against 'smsi_db' run non-destructive idempotent
  initialization and read-only inspection of collections, validators, indexes,
  and seeded documents—never deleting or overwriting production records.
"""

import unittest
from datetime import timedelta, timezone
from unittest.mock import MagicMock

from pymongo.errors import OperationFailure

from db.connection import close_mongo_client, get_database
from db.init_db import (
    ensure_collection_with_validator,
    initialize_educational_database,
)
from db.schemas import (
    COUNTRY_GUIDES_COLLECTION,
    COUNTRY_GUIDE_VALIDATOR,
    GLOBAL_KNOWLEDGE_COLLECTION,
    GLOBAL_KNOWLEDGE_VALIDATOR,
    build_country_guide_document,
    build_global_knowledge_document,
)
from db.seed_data import SAMPLE_COUNTRY_GUIDES, SAMPLE_GLOBAL_MODULES


class Phase2EducationSchemaUnitTests(unittest.TestCase):
    """Unit tests for Python schema validation and Level 1 vs Level 2 separation."""

    def test_global_module_builder_normalizes_and_sets_utc(self):
        doc = build_global_knowledge_document(
            {
                "slug": "Plastic-Sorting-Basics",
                "title": "Understanding Plastic Resin Codes",
                "category": "PLASTIC-MANAGEMENT",
                "language": "EN",
                "status": "published",
                "summary": "Learn common resin numbers before checking local rules.",
                "universal_principles": ["Resin codes identify polymer type, not local recyclability."],
                "practical_actions": ["Rinse bottles before placing them in clean streams."],
            }
        )

        self.assertEqual(doc["level"], 1)
        self.assertEqual(doc["slug"], "plastic-sorting-basics")
        self.assertEqual(doc["category"], "plastic-management")
        self.assertEqual(doc["language"], "en")
        self.assertEqual(doc["created_at"].tzinfo, timezone.utc)
        self.assertEqual(doc["updated_at"].tzinfo, timezone.utc)

    def test_global_module_builder_rejects_invalid_category_and_slug(self):
        with self.assertRaises(ValueError):
            build_global_knowledge_document(
                {
                    "slug": "Invalid Slug With Spaces",
                    "title": "Test",
                    "category": "composting",
                    "summary": "Test summary",
                    "universal_principles": ["Principle"],
                    "practical_actions": ["Action"],
                }
            )

        with self.assertRaises(ValueError):
            build_global_knowledge_document(
                {
                    "slug": "valid-slug",
                    "title": "Test",
                    "category": "unknown-category",
                    "summary": "Test summary",
                    "universal_principles": ["Principle"],
                    "practical_actions": ["Action"],
                }
            )

    def test_country_guide_builder_normalizes_country_code_and_streams(self):
        doc = build_country_guide_document(
            {
                "slug": "brazil-en",
                "country_code": "br",
                "country_name": "Brazil",
                "region": "South America",
                "language": "EN",
                "collection_overview": "Municipal coleta seletiva and cooperative hubs.",
                "sorting_streams": [
                    {
                        "stream_name": "Lixo Seco (Recyclables)",
                        "accepts": "Clean paper, plastics, glass, and metals",
                    }
                ],
                "special_disposal_rules": ["Take batteries to pharmacy/retail collection bins."],
                "categories_covered": ["recycling"],
                "local_variation_disclaimer": "Rules vary across Brazilian municipalities.",
                "official_reference_note": "Check your prefeitura environmental portal.",
            }
        )

        self.assertEqual(doc["level"], 2)
        self.assertEqual(doc["country_code"], "BR")
        self.assertEqual(doc["language"], "en")
        self.assertEqual(len(doc["sorting_streams"]), 1)
        self.assertEqual(doc["sorting_streams"][0]["notes"], "Check local municipal guidelines.")

    def test_country_guide_builder_rejects_bad_country_code_or_empty_streams(self):
        with self.assertRaises(ValueError):
            build_country_guide_document(
                {
                    "slug": "bad-country",
                    "country_code": "BRA",
                    "country_name": "Brazil",
                    "region": "South America",
                    "collection_overview": "Overview",
                    "sorting_streams": [{"stream_name": "Bin", "accepts": "Paper"}],
                    "special_disposal_rules": ["Rule"],
                    "local_variation_disclaimer": "Disclaimer",
                    "official_reference_note": "Reference",
                }
            )

        with self.assertRaises(ValueError):
            build_country_guide_document(
                {
                    "slug": "empty-streams",
                    "country_code": "BR",
                    "country_name": "Brazil",
                    "region": "South America",
                    "collection_overview": "Overview",
                    "sorting_streams": [],
                    "special_disposal_rules": ["Rule"],
                    "local_variation_disclaimer": "Disclaimer",
                    "official_reference_note": "Reference",
                }
            )

    def test_sample_datasets_keep_level1_and_level2_distinct(self):
        self.assertEqual(len(SAMPLE_GLOBAL_MODULES), 3)
        self.assertEqual(len(SAMPLE_COUNTRY_GUIDES), 4)

        for module in SAMPLE_GLOBAL_MODULES:
            self.assertNotIn("country_code", module)

        country_codes = {guide["country_code"] for guide in SAMPLE_COUNTRY_GUIDES}
        self.assertEqual(country_codes, {"IN", "DE", "JP", "KE"})


class Phase2EducationMockDbTests(unittest.TestCase):
    """Mocked PyMongo tests verifying collection creation, indexes, $setOnInsert, and safety."""

    def test_fresh_database_creates_validators_indexes_and_seeds_once(self):
        mock_db = MagicMock()
        mock_db.name = "mock_smsi_db"
        mock_db.list_collection_names.return_value = []

        global_col = MagicMock()
        country_col = MagicMock()
        global_col.create_index.side_effect = lambda keys, name, unique: name
        country_col.create_index.side_effect = lambda keys, name, unique: name
        global_col.update_one.return_value = MagicMock(upserted_id="new-id")
        country_col.update_one.return_value = MagicMock(upserted_id="new-id")
        global_col.count_documents.return_value = 3
        country_col.count_documents.return_value = 4

        def create_collection_side_effect(name, **kwargs):
            return global_col if name == GLOBAL_KNOWLEDGE_COLLECTION else country_col

        def getitem_side_effect(name):
            return global_col if name == GLOBAL_KNOWLEDGE_COLLECTION else country_col

        mock_db.create_collection.side_effect = create_collection_side_effect
        mock_db.__getitem__.side_effect = getitem_side_effect

        summary = initialize_educational_database(database=mock_db, seed_samples=True)

        self.assertTrue(summary["collections"][GLOBAL_KNOWLEDGE_COLLECTION]["newly_created"])
        self.assertTrue(summary["collections"][COUNTRY_GUIDES_COLLECTION]["newly_created"])
        self.assertEqual(summary["seed_summary"]["global_inserted"], 3)
        self.assertEqual(summary["seed_summary"]["country_inserted"], 4)

        # Ensure $jsonSchema validators were passed during creation and never dropped.
        mock_db.create_collection.assert_any_call(
            GLOBAL_KNOWLEDGE_COLLECTION,
            validator=GLOBAL_KNOWLEDGE_VALIDATOR,
            validationLevel="strict",
            validationAction="error",
        )
        mock_db.create_collection.assert_any_call(
            COUNTRY_GUIDES_COLLECTION,
            validator=COUNTRY_GUIDE_VALIDATOR,
            validationLevel="strict",
            validationAction="error",
        )
        mock_db.drop_collection.assert_not_called()
        global_col.delete_many.assert_not_called()
        country_col.delete_many.assert_not_called()

    def test_existing_collection_handles_atlas_collmod_permission_gracefully(self):
        mock_db = MagicMock()
        mock_db.list_collection_names.return_value = [GLOBAL_KNOWLEDGE_COLLECTION]
        mock_db.command.side_effect = OperationFailure(
            "user is not allowed to do action [collMod]", code=8000
        )

        col, created, validator_updated = ensure_collection_with_validator(
            mock_db, GLOBAL_KNOWLEDGE_COLLECTION, GLOBAL_KNOWLEDGE_VALIDATOR
        )

        self.assertFalse(created)
        self.assertFalse(validator_updated)
        self.assertIsNotNone(col)
        mock_db.create_collection.assert_not_called()


class Phase2EducationLiveAtlasVerificationTests(unittest.TestCase):
    """
    Non-destructive verification against live MongoDB Atlas ('smsi_db').
    Confirms idempotent runs, server-side $jsonSchema, indexes, and UTC docs.
    """

    @classmethod
    def setUpClass(cls):
        cls.database = get_database()

    @classmethod
    def tearDownClass(cls):
        close_mongo_client()

    def test_01_idempotent_init_runs_safely_on_atlas(self):
        """Running initialize_educational_database twice leaves existing data untouched."""
        summary = initialize_educational_database(database=self.database, seed_samples=True)

        self.assertEqual(summary["database"], "smsi_db")
        self.assertFalse(summary["collections"][GLOBAL_KNOWLEDGE_COLLECTION]["newly_created"])
        self.assertFalse(summary["collections"][COUNTRY_GUIDES_COLLECTION]["newly_created"])
        self.assertEqual(summary["seed_summary"]["global_inserted"], 0)
        self.assertEqual(summary["seed_summary"]["country_inserted"], 0)
        self.assertGreaterEqual(
            summary["collections"][GLOBAL_KNOWLEDGE_COLLECTION]["total_documents"], 3
        )
        self.assertGreaterEqual(
            summary["collections"][COUNTRY_GUIDES_COLLECTION]["total_documents"], 4
        )

    def test_02_atlas_collections_have_json_schema_validators(self):
        """Inspect Atlas collection metadata to confirm $jsonSchema validators exist."""
        global_meta = list(
            self.database.list_collections(filter={"name": GLOBAL_KNOWLEDGE_COLLECTION})
        )
        country_meta = list(
            self.database.list_collections(filter={"name": COUNTRY_GUIDES_COLLECTION})
        )

        self.assertEqual(len(global_meta), 1)
        self.assertEqual(len(country_meta), 1)
        self.assertIn("$jsonSchema", global_meta[0]["options"]["validator"])
        self.assertIn("$jsonSchema", country_meta[0]["options"]["validator"])
        self.assertEqual(global_meta[0]["options"].get("validationLevel"), "strict")
        self.assertEqual(global_meta[0]["options"].get("validationAction"), "error")
        self.assertEqual(country_meta[0]["options"].get("validationLevel"), "strict")
        self.assertEqual(country_meta[0]["options"].get("validationAction"), "error")

    def test_03_atlas_collections_have_unique_and_query_indexes(self):
        """Confirm unique constraints and query indexes exist in MongoDB Atlas."""
        global_indexes = self.database[GLOBAL_KNOWLEDGE_COLLECTION].index_information()
        country_indexes = self.database[COUNTRY_GUIDES_COLLECTION].index_information()

        self.assertIn("uq_global_module_slug", global_indexes)
        self.assertTrue(global_indexes["uq_global_module_slug"].get("unique"))
        self.assertIn("idx_global_category", global_indexes)
        self.assertIn("idx_global_language_status", global_indexes)
        self.assertIn("idx_global_status_created", global_indexes)

        self.assertIn("uq_country_guide_country_lang", country_indexes)
        self.assertTrue(country_indexes["uq_country_guide_country_lang"].get("unique"))
        self.assertIn("uq_country_guide_slug", country_indexes)
        self.assertTrue(country_indexes["uq_country_guide_slug"].get("unique"))
        self.assertIn("idx_country_code_status", country_indexes)
        self.assertIn("idx_country_language_status", country_indexes)
        self.assertIn("idx_country_region_categories", country_indexes)

    def test_04_atlas_sample_documents_are_queryable_and_utc_aware(self):
        """Read sample docs via indexed fields and check Level 1/Level 2 separation + UTC."""
        compost_doc = self.database[GLOBAL_KNOWLEDGE_COLLECTION].find_one(
            {"category": "composting", "language": "en", "status": "published"}
        )
        self.assertIsNotNone(compost_doc)
        self.assertEqual(compost_doc["level"], 1)
        self.assertNotIn("country_code", compost_doc)
        self.assertIsNotNone(compost_doc["created_at"].tzinfo)
        self.assertEqual(compost_doc["created_at"].utcoffset(), timedelta(0))

        germany_doc = self.database[COUNTRY_GUIDES_COLLECTION].find_one(
            {"country_code": "DE", "language": "en", "status": "published"}
        )
        self.assertIsNotNone(germany_doc)
        self.assertEqual(germany_doc["level"], 2)
        self.assertEqual(germany_doc["country_name"], "Germany")
        self.assertIn("local_variation_disclaimer", germany_doc)
        self.assertIsNotNone(germany_doc["created_at"].tzinfo)
        self.assertEqual(germany_doc["created_at"].utcoffset(), timedelta(0))


if __name__ == "__main__":
    unittest.main()
