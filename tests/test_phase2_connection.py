"""
tests/test_phase2_connection.py - Tests for SMSI MongoDB Atlas connection (Phase 2 - Step 1).

Why this file exists:
1. Confirms missing, placeholder, or angle-bracketed MONGO_URI values produce clear errors.
2. Confirms credential masking never leaks usernames or passwords in error text.
3. Confirms get_mongo_client() reuses one connection pool and enables UTC tz_aware.
4. Verifies live MongoDB Atlas ping connectivity and Flask /api/health integration
   without ever printing or exposing secrets.
"""

import json
import os
import unittest
from unittest.mock import patch

from app import create_app
from db.connection import (
    _sanitize_error_message,
    close_mongo_client,
    get_database,
    get_mongo_client,
    test_database_connection,
)


class Phase2DatabaseConnectionTestCase(unittest.TestCase):
    """Test suite verifying db/connection.py behavior and live Atlas ping."""

    def setUp(self):
        """Ensure each test starts with a fresh, uncached MongoClient."""
        close_mongo_client()

    def tearDown(self):
        """Close the MongoClient after each test to release network sockets cleanly."""
        close_mongo_client()

    def test_missing_mongo_uri_returns_helpful_error(self):
        """Missing MONGO_URI should return connected=False with clear setup instructions."""
        with patch("db.connection.load_dotenv"), patch.dict(
            os.environ, {"MONGO_URI": ""}, clear=False
        ):
            result = test_database_connection()

        self.assertFalse(result["connected"])
        self.assertFalse(result["ping_ok"])
        self.assertIsNone(result["database"])
        self.assertIn("MONGO_URI is missing", result["message"])

    def test_placeholder_mongo_uri_rejected_safely(self):
        """Unedited <username>/<password> placeholders must be caught before connecting."""
        placeholder_uri = "mongodb+srv://<username>:<password>@cluster.mongodb.net/smsi_db"
        with patch("db.connection.load_dotenv"), patch.dict(
            os.environ, {"MONGO_URI": placeholder_uri}, clear=False
        ):
            result = test_database_connection()

        self.assertFalse(result["connected"])
        self.assertIn("placeholder text", result["message"])
        self.assertNotIn("mongodb+srv://", result["message"])

    def test_angle_bracket_wrapped_password_rejected_safely(self):
        """Passwords accidentally left inside <...> brackets should produce a clear hint."""
        bracket_uri = "mongodb+srv://smsi_dev:<secret123>@cluster.mongodb.net/smsi_db"
        with patch("db.connection.load_dotenv"), patch.dict(
            os.environ, {"MONGO_URI": bracket_uri}, clear=False
        ):
            result = test_database_connection()

        self.assertFalse(result["connected"])
        self.assertIn("angle brackets", result["message"])
        self.assertNotIn("secret123", result["message"])

    def test_error_sanitization_masks_credentials(self):
        """_sanitize_error_message must mask credentials in any connection URI string."""
        raw_error = (
            "Failed connecting to mongodb+srv://fakeuser:FakeSecretPass99@cluster.example.net/smsi_db"
        )
        cleaned = _sanitize_error_message(raw_error)

        self.assertNotIn("fakeuser", cleaned)
        self.assertNotIn("FakeSecretPass99", cleaned)
        self.assertIn("mongodb+srv://***:***@", cleaned)

    def test_client_reuse_and_tz_aware_settings(self):
        """get_mongo_client() should reuse one MongoClient and enable UTC tz_aware."""
        test_uri = "mongodb://testuser:testpass@localhost:27017/smsi_db"
        with patch("db.connection.load_dotenv"), patch.dict(
            os.environ, {"MONGO_URI": test_uri}, clear=False
        ):
            client_one = get_mongo_client()
            client_two = get_mongo_client()
            database = get_database()

        self.assertIs(client_one, client_two)
        self.assertTrue(client_one.codec_options.tz_aware)
        self.assertEqual(database.name, "smsi_db")

    def test_live_atlas_ping_succeeds_without_exposing_secrets(self):
        """Live ping to MongoDB Atlas should succeed and expose only safe metadata."""
        result = test_database_connection()
        serialized = json.dumps(result)

        self.assertTrue(result["connected"], msg=result["message"])
        self.assertTrue(result["ping_ok"])
        self.assertEqual(result["database"], "smsi_db")
        self.assertIsInstance(result["latency_ms"], float)
        self.assertNotIn("mongodb+srv", serialized.lower())
        self.assertNotIn("@", serialized)

    def test_flask_health_endpoint_reports_connected_atlas_db(self):
        """GET /api/health should report database_connected=True without leaking URI."""
        app = create_app()
        app.config["TESTING"] = True
        client = app.test_client()

        response = client.get("/api/health")
        raw_body = response.get_data(as_text=True)
        payload = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(payload["database_connected"], msg=payload.get("database_note"))
        self.assertEqual(payload["database_name"], "smsi_db")
        self.assertNotIn("mongodb+srv", raw_body.lower())
        self.assertNotIn("@", raw_body)


if __name__ == "__main__":
    unittest.main()
