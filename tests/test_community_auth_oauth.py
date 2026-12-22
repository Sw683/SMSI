"""
tests/test_community_auth_oauth.py - Security, Google OAuth, UI, and Schema Tests for
SMSI Community Authentication.

Covers:
1. Backward-compatible social user schema + partial unique indexes in fake isolated DB.
2. Google Identity Services backend ID token verification (issuer, aud, exp, nonce, email_verified).
3. Rejection of removed/unsupported OAuth providers (including LinkedIn) and 404 on removed routes.
4. Anti-takeover rules: no email-only auto-linking, admin isolation, explicit authenticated linking,
   and passwordless login protection.
5. Modernized Community Auth UI (Google Sign-In above divider, email/password, Forgot Password
   guidance, Guest Mode card, optional disabled Instagram Professional notice, EN/HI parity,
   preserved V2 survey popup + GA4, zero LinkedIn references, and zero leaked secrets).
"""

from __future__ import annotations

import re
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash

from app import create_app
from db.community_schemas import COMMUNITY_USERS_COLLECTION, build_community_user_document
from db.init_db import ensure_community_database
from services.auth_service import (
    AuthValidationError,
    AuthenticationFailedError,
    AuthorizationError,
    authenticate_community_user,
    bootstrap_community_admin,
    complete_oauth_registration,
    consume_google_oauth_nonce,
    get_oauth_provider_status,
    issue_google_oauth_nonce,
    link_oauth_identity_to_member,
    register_community_user,
    resolve_oauth_identity,
    verify_google_id_token,
)
from tests.test_community_phase1 import _FakeDatabase

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _extract_csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert match is not None, "Expected hidden CSRF token in HTML"
    return match.group(1)


class CommunityOAuthServiceTests(unittest.TestCase):
    def setUp(self):
        self.db = _FakeDatabase()
        ensure_community_database(self.db)
        bootstrap_community_admin(
            self.db,
            app_config={
                "COMMUNITY_ADMIN_EMAIL": "admin.test@smsi-example.org",
                "COMMUNITY_ADMIN_USERNAME": "SMSIAdminAuthTest",
                "COMMUNITY_ADMIN_PASSWORD_HASH": generate_password_hash(
                    "AdminStrongPass#2026", method="scrypt"
                ),
            },
        )
        self.oauth_cfg = {
            "GOOGLE_OAUTH_CLIENT_ID": "12345-testclient.apps.googleusercontent.com",
            "META_APP_ID": "",
            "META_APP_SECRET": "",
        }

    def test_01_schema_partial_indexes_and_passwordless_login_protection(self):
        # Multiple password accounts with google_sub=None never collide
        u1 = register_community_user(
            self.db, username="UserAlpha1", email="alpha@example.org", password="CleanPassword1"
        )
        u2 = register_community_user(
            self.db, username="UserBeta2", email="beta@example.org", password="CleanPassword2"
        )
        self.assertEqual(u1["has_password"], True)
        self.assertEqual(u2["auth_providers"], ["password"])

        # Social-only user requires no password_hash
        social = complete_oauth_registration(
            self.db,
            provider="google",
            sub="google-sub-1001",
            email_lower="social.only@example.org",
            username="SocialMember1",
            country_code="IN",
        )
        self.assertFalse(social["has_password"])
        self.assertEqual(social["auth_providers"], ["google"])

        # Duplicate provider subject rejected by unique partial index
        dup_doc = build_community_user_document(
            {
                "username": "OtherName",
                "email": "other.email@example.org",
                "password_hash": None,
                "auth_providers": ["google"],
                "google_sub": "google-sub-1001",
            }
        )
        with self.assertRaises(DuplicateKeyError):
            self.db[COMMUNITY_USERS_COLLECTION].insert_one(dup_doc)

        # Passwordless login attempt returns uniform generic auth failure cleanly
        with self.assertRaises(AuthenticationFailedError) as err:
            authenticate_community_user(
                self.db,
                email="social.only@example.org",
                password="SomeGuessPassword1",
                app_config={"SECRET_KEY": "test-secret"},
            )
        self.assertEqual(str(err.exception), "Invalid email or password.")

        # Admin password authentication continues working cleanly
        admin_ok = authenticate_community_user(
            self.db,
            email="admin.test@smsi-example.org",
            password="AdminStrongPass#2026",
            app_config={"SECRET_KEY": "test-secret"},
        )
        self.assertEqual(admin_ok["role"], "admin")

    def test_02_google_id_token_validation_checks_claims_strictly(self):
        future_exp = int(time.time()) + 300
        base_claims = {
            "iss": "https://accounts.google.com",
            "aud": self.oauth_cfg["GOOGLE_OAUTH_CLIENT_ID"],
            "exp": future_exp,
            "nonce": "nonce_abc_123456",
            "email_verified": True,
            "sub": "goog_sub_777",
            "email": "Verified.Google@Example.Org",
        }
        verified = verify_google_id_token(
            "fake.jwt.token",
            expected_nonce="nonce_abc_123456",
            app_config=self.oauth_cfg,
            verifier_fn=lambda _tok, _req, _aud: dict(base_claims),
        )
        self.assertEqual(verified["provider"], "google")
        self.assertEqual(verified["sub"], "goog_sub_777")
        self.assertEqual(verified["email_lower"], "verified.google@example.org")

        # Reject bad nonce, wrong issuer, wrong audience, expired exp, unverified email
        bad_cases = [
            {**base_claims, "nonce": "wrong_nonce"},
            {**base_claims, "iss": "https://evil.example.com"},
            {**base_claims, "aud": "wrong-client-id"},
            {**base_claims, "exp": int(time.time()) - 10},
            {**base_claims, "email_verified": False},
        ]
        for bad in bad_cases:
            with self.assertRaises(AuthenticationFailedError):
                verify_google_id_token(
                    "fake.jwt.token",
                    expected_nonce="nonce_abc_123456",
                    app_config=self.oauth_cfg,
                    verifier_fn=lambda _tok, _req, _aud, c=bad: dict(c),
                )

        # Session nonce issuance is single-use and status exposes only Google/Instagram flags
        sess: dict = {}
        nonce = issue_google_oauth_nonce(sess)
        self.assertGreaterEqual(len(nonce), 24)
        self.assertEqual(consume_google_oauth_nonce(sess), nonce)
        with self.assertRaises(AuthValidationError):
            consume_google_oauth_nonce(sess)

        status = get_oauth_provider_status(self.oauth_cfg)
        self.assertTrue(status["google_enabled"])
        self.assertNotIn("linkedin_enabled", status)

    def test_03_unsupported_oauth_provider_rejected(self):
        with self.assertRaises(AuthValidationError):
            resolve_oauth_identity(
                self.db,
                provider="linkedin",
                sub="li-removed-1",
                email_lower="removed@example.org",
            )
        with self.assertRaises(AuthValidationError):
            complete_oauth_registration(
                self.db,
                provider="linkedin",
                sub="li-removed-1",
                email_lower="removed@example.org",
                username="RemovedMember1",
            )
        existing = register_community_user(
            self.db,
            username="MemberKeep1",
            email="keep@example.org",
            password="MemberPassword1",
        )
        with self.assertRaises(AuthValidationError):
            link_oauth_identity_to_member(
                self.db,
                authenticated_user_id=existing["id"],
                provider="linkedin",
                sub="li-removed-1",
                provider_email_lower="keep@example.org",
            )

    def test_04_account_takeover_prevention_and_admin_isolation(self):
        existing_member = register_community_user(
            self.db,
            username="ExistingMember1",
            email="target@example.org",
            password="MemberPassword1",
        )

        # Same email via unseen Google sub must NEVER log in or silently auto-link
        outcome = resolve_oauth_identity(
            self.db,
            provider="google",
            sub="new-google-sub-55",
            email_lower="target@example.org",
        )
        self.assertEqual(outcome["outcome"], "link_requires_auth")
        stored_doc = self.db[COMMUNITY_USERS_COLLECTION].find_one({"email_lower": "target@example.org"})
        self.assertIsNone(stored_doc.get("google_sub"))

        # Same email as existing admin is explicitly blocked from social linking
        with self.assertRaises(AuthorizationError):
            resolve_oauth_identity(
                self.db,
                provider="google",
                sub="attacker-goog-admin",
                email_lower="admin.test@smsi-example.org",
            )

        admin_doc = self.db[COMMUNITY_USERS_COLLECTION].find_one({"role": "admin"})
        with self.assertRaises(AuthorizationError):
            link_oauth_identity_to_member(
                self.db,
                authenticated_user_id=str(admin_doc["_id"]),
                provider="google",
                sub="goog-admin-attempt",
                provider_email_lower="admin.test@smsi-example.org",
            )

        # Mismatched email cannot be linked even by an authenticated member
        with self.assertRaises(AuthValidationError):
            link_oauth_identity_to_member(
                self.db,
                authenticated_user_id=existing_member["id"],
                provider="google",
                sub="new-google-sub-55",
                provider_email_lower="different.person@example.org",
            )

        # Explicit authenticated linking with matching email binds google_sub cleanly
        linked = link_oauth_identity_to_member(
            self.db,
            authenticated_user_id=existing_member["id"],
            provider="google",
            sub="new-google-sub-55",
            provider_email_lower="target@example.org",
        )
        self.assertEqual(sorted(linked["auth_providers"]), ["google", "password"])
        self.assertTrue(linked["has_password"])


class CommunityOAuthWebTests(unittest.TestCase):
    def setUp(self):
        self.db = _FakeDatabase()
        ensure_community_database(self.db)
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["GOOGLE_OAUTH_CLIENT_ID"] = ""
        self.app.config["META_APP_ID"] = ""
        self.app.config["META_APP_SECRET"] = ""
        self.client = self.app.test_client()

        self.db_patch = patch("routes.community.get_database", return_value=self.db)
        self.app_db_patch = patch("app.get_database", return_value=self.db)
        self.db_patch.start()
        self.app_db_patch.start()
        self.addCleanup(self.db_patch.stop)
        self.addCleanup(self.app_db_patch.stop)

    def test_01_modern_auth_ui_forgot_password_instagram_policy_and_popups(self):
        resp = self.client.get("/community/auth/login")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)

        # Modern SaaS elements, order (Google above email divider), forgot password & Guest Mode
        self.assertIn("Continue with Google", html)
        self.assertNotIn("LinkedIn", html)
        self.assertNotIn("/community/auth/linkedin", html)
        self.assertIn("Or continue with email", html)
        self.assertIn("Setup Pending", html)
        self.assertIn("/community/auth/forgot-password", html)
        self.assertIn("Forgot password?", html)
        self.assertIn("Continue as Guest", html)
        self.assertIn("Guest Mode &amp; Privacy Commitment", html)

        self.assertLess(html.index("Continue with Google"), html.index("Or continue with email"))
        self.assertLess(html.index("Or continue with email"), html.index('name="password"'))

        # Register page and removed LinkedIn routes
        reg_html = self.client.get("/community/auth/register").get_data(as_text=True)
        self.assertIn("Continue with Google", reg_html)
        self.assertNotIn("LinkedIn", reg_html)
        self.assertEqual(self.client.get("/community/auth/linkedin/start").status_code, 404)
        self.assertEqual(self.client.get("/community/auth/linkedin/callback").status_code, 404)

        # No consumer Instagram login button; optional Professional note present
        self.assertNotIn("Continue with Instagram", html)
        self.assertIn("Connect Instagram Professional Account (Optional)", html)

        # Existing popups, survey trigger, sidebar & GA4 preserved
        self.assertIn('id="waste-survey-modal"', html)
        self.assertIn('id="open-waste-survey-btn"', html)
        self.assertIn('id="site-sidebar"', html)
        self.assertIn("G-R0Y240JLXX", html)

        # Forgot password route now renders the real CSRF-protected reset form & OAuth guidance
        fp_resp = self.client.get("/community/auth/forgot-password")
        fp_html = fp_resp.get_data(as_text=True)
        self.assertEqual(fp_resp.status_code, 200)
        self.assertIn("Reset Your Password", fp_html)
        self.assertIn("Send Password Reset Link", fp_html)
        self.assertIn("Continue with Google", fp_html)
        self.assertNotIn("LinkedIn", fp_html)
        self.assertIn('href="/contact"', fp_html)

        # Hindi localization
        hi_html = self.client.get("/community/auth/login?lang=hi").get_data(as_text=True)
        self.assertIn("Google के साथ जारी रखें", hi_html)
        self.assertNotIn("LinkedIn", hi_html)
        self.assertIn("या ईमेल से जारी रखें", hi_html)
        self.assertIn("पासवर्ड भूल गए?", hi_html)

    def test_02_configured_oauth_end_to_end_onboarding_and_explicit_link_routes(self):
        self.app.config["GOOGLE_OAUTH_CLIENT_ID"] = "goog-client-pub-123.apps.googleusercontent.com"
        self.app.config["META_APP_ID"] = ""
        self.app.config["META_APP_SECRET"] = ""

        login_resp = self.client.get("/community/auth/login")
        login_html = login_resp.get_data(as_text=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn("https://accounts.google.com/gsi/client", login_html)
        self.assertIn("goog-client-pub-123.apps.googleusercontent.com", login_html)
        self.assertEqual(login_html.count('id="google-gis-button-slot"'), 1)
        self.assertNotIn("google-gis-fallback-btn", login_html)
        self.assertNotIn("social-auth-google", login_html)
        self.assertNotIn("Google sign-in activates automatically", login_html)
        self.assertNotIn("LinkedIn", login_html)

        reg_html = self.client.get("/community/auth/register").get_data(as_text=True)
        self.assertEqual(reg_html.count('id="google-gis-button-slot"'), 1)
        self.assertNotIn("google-gis-fallback-btn", reg_html)
        self.assertNotIn("social-auth-google", reg_html)
        self.assertNotIn("LinkedIn", reg_html)

        csrf = _extract_csrf_token(login_html)

        # 1. Google GIS sign-in for a brand-new user enters username onboarding first
        with patch(
            "routes.community.verify_google_id_token",
            return_value={
                "provider": "google",
                "sub": "goog-new-888",
                "email_lower": "fresh.oauth@example.org",
                "email_verified": True,
            },
        ):
            g_resp = self.client.post(
                "/community/auth/google",
                data={"csrf_token": csrf, "credential": "valid.mock.jwt", "next": "/community"},
                follow_redirects=False,
            )
        self.assertEqual(g_resp.status_code, 302)
        self.assertIn("/community/auth/oauth/complete", g_resp.headers["Location"])

        complete_get = self.client.get("/community/auth/oauth/complete")
        complete_html = complete_get.get_data(as_text=True)
        self.assertIn("Choose Your Public Community Username", complete_html)
        complete_csrf = _extract_csrf_token(complete_html)

        complete_post = self.client.post(
            "/community/auth/oauth/complete",
            data={"csrf_token": complete_csrf, "username": "CleanOAuthUser", "country_code": "JP"},
            follow_redirects=True,
        )
        self.assertEqual(complete_post.status_code, 200)
        self.assertIn("CleanOAuthUser", complete_post.get_data(as_text=True))

        # 2. Existing member email collision via Google requires password + explicit CSRF confirm
        register_community_user(
            self.db, username="PasswordOwner", email="owner@example.org", password="OwnerPass2026"
        )
        link_client = self.app.test_client()
        link_login_html = link_client.get("/community/auth/login").get_data(as_text=True)
        link_csrf = _extract_csrf_token(link_login_html)

        with patch(
            "routes.community.verify_google_id_token",
            return_value={
                "provider": "google",
                "sub": "goog-owner-44",
                "email_lower": "owner@example.org",
                "email_verified": True,
            },
        ):
            cb_resp = link_client.post(
                "/community/auth/google",
                data={"csrf_token": link_csrf, "credential": "valid.mock.jwt", "next": "/community"},
                follow_redirects=True,
            )
        cb_html = cb_resp.get_data(as_text=True)
        self.assertIn("log in with your password first", cb_html)
        self.assertIn('href="/community/auth/login"', cb_html)

        # Still NOT authenticated before password verification
        unauth_user = self.db[COMMUNITY_USERS_COLLECTION].find_one({"email_lower": "owner@example.org"})
        self.assertIsNone(unauth_user.get("google_sub"))

        # Authenticate with existing password -> prompts explicit CSRF link confirmation
        pw_resp = link_client.post(
            "/community/auth/login",
            data={
                "csrf_token": _extract_csrf_token(cb_html),
                "email": "owner@example.org",
                "password": "OwnerPass2026",
            },
            follow_redirects=True,
        )
        confirm_html = pw_resp.get_data(as_text=True)
        self.assertIn("Confirm Verified Account Linking", confirm_html)

        confirm_resp = link_client.post(
            "/community/auth/link/confirm",
            data={"csrf_token": _extract_csrf_token(confirm_html), "next": "/community"},
            follow_redirects=True,
        )
        self.assertEqual(confirm_resp.status_code, 200)
        linked_owner = self.db[COMMUNITY_USERS_COLLECTION].find_one({"email_lower": "owner@example.org"})
        self.assertEqual(linked_owner.get("google_sub"), "goog-owner-44")
        self.assertEqual(sorted(linked_owner.get("auth_providers", [])), ["google", "password"])


if __name__ == "__main__":
    unittest.main()
