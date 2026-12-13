"""
tests/test_production_config.py - Production readiness tests for Render deployment.

Verifies:
1. FLASK_DEBUG defaults safely to False when unset in production.
2. Render environment (RENDER=true) refuses to boot without a strong SECRET_KEY.
3. ProxyFix middleware handles X-Forwarded-Proto HTTPS headers cleanly.
4. Cookie hardening flags (HttpOnly, SameSite) are enabled.
5. requirements.txt, .gitignore, render.yaml, and DEPLOYMENT.md follow security rules
   and never expose credentials.
"""

import importlib
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import config
from flask import request as flask_request
from app import create_app

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class ProductionConfigurationTests(unittest.TestCase):
    """Test suite validating Render production safety and configuration."""

    def test_debug_defaults_to_false_when_env_var_missing(self):
        """If FLASK_DEBUG is omitted in production, Config.DEBUG must default to False."""
        with patch("dotenv.load_dotenv"), patch.dict(os.environ, {}, clear=True):
            reloaded = importlib.reload(config)
            self.assertFalse(reloaded.Config.DEBUG)
            self.assertTrue(reloaded.Config.SESSION_COOKIE_HTTPONLY)
            self.assertEqual(reloaded.Config.SESSION_COOKIE_SAMESITE, "Lax")

        # Restore original module state cleanly for subsequent tests
        importlib.reload(config)

    def test_render_requires_non_default_secret_key(self):
        """When RENDER=true, create_app() must reject missing or default fallback SECRET_KEY."""
        with patch.dict(
            os.environ,
            {"RENDER": "true", "SECRET_KEY": config.Config.DEV_FALLBACK_SECRET},
            clear=False,
        ):
            with self.assertRaises(RuntimeError):
                create_app()

        with patch.dict(
            os.environ,
            {"RENDER": "true", "SECRET_KEY": "a-real-production-secret-key-for-testing"},
            clear=False,
        ):
            app = create_app()
            self.assertIsNotNone(app)

    def test_proxy_fix_respects_https_forwarded_headers(self):
        """ProxyFix should recognize Render's X-Forwarded-Proto: https header."""
        app = create_app()
        app.config["TESTING"] = True
        client = app.test_client()

        with client:
            resp = client.get("/", headers={"X-Forwarded-Proto": "https"})
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(flask_request.scheme, "https")
            self.assertTrue(flask_request.is_secure)

    def test_deployment_files_exist_and_contain_no_secrets(self):
        """Verify gunicorn, .gitignore, render.yaml, and DEPLOYMENT.md are properly configured."""
        req_text = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8")
        self.assertIn("gunicorn==", req_text)

        gitignore_text = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".env", gitignore_text)
        self.assertIn("venv/", gitignore_text)

        render_yaml = (PROJECT_ROOT / "render.yaml").read_text(encoding="utf-8")
        self.assertIn("gunicorn app:app", render_yaml)
        self.assertIn("healthCheckPath: /api/health", render_yaml)
        self.assertIn("sync: false", render_yaml)
        self.assertNotIn("mongodb+srv://", render_yaml)
        self.assertNotIn("mongodb://", render_yaml)

        deployment_doc = (PROJECT_ROOT / "DEPLOYMENT.md").read_text(encoding="utf-8")
        self.assertIn("pip install -r requirements.txt", deployment_doc)
        self.assertIn("gunicorn app:app --bind 0.0.0.0:$PORT", deployment_doc)
        self.assertNotIn("mongodb+srv://smsi_dev:real", deployment_doc)


if __name__ == "__main__":
    unittest.main()
