"""
tests/test_password_reset.py - Isolated security & functional tests for SMSI
Community Forgot Password & Password Reset flow.

Safety & isolation guarantees:
- Uses the isolated in-memory _FakeDatabase from tests/test_community_phase1.py.
- Uses mocked SMTP / email transport objects so zero real emails or network
  connections ever occur.
- Never reads, prints, or modifies .env, real credentials, or production MongoDB.
"""

from __future__ import annotations

import os
import re
import smtplib
import ssl
import unittest
from datetime import timedelta
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

import requests
from pymongo.errors import OperationFailure
from werkzeug.security import generate_password_hash

from app import create_app
from db.community_schemas import (
    COMMUNITY_PASSWORD_RESETS_COLLECTION,
    COMMUNITY_RATE_LIMITS_COLLECTION,
    COMMUNITY_USERS_COLLECTION,
    SHA256_HEX_REGEX,
    build_community_user_document,
    utc_now,
)
from db.init_db import ensure_community_database
from services.auth_service import (
    COMMUNITY_USERS_COLLECTION as _USERS_COL,
    bootstrap_community_admin,
    complete_oauth_registration,
    hash_password_reset_token,
    register_community_user,
    validate_password_reset_token,
)
from services.email_service import (
    BREVO_API_ENDPOINT,
    EmailDeliveryError,
    EmailNotConfiguredError,
    build_oauth_guidance_email_content,
    build_password_reset_email_content,
    get_email_configuration_diagnostics,
    get_email_configuration_status,
    send_email,
)
from tests.test_community_phase1 import _FakeDatabase


def _extract_csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        raise AssertionError("CSRF token hidden field missing from rendered HTML")
    return match.group(1)


class _RecordingSMTP:
    """In-memory SMTP stub verifying STARTTLS, login, and captured EmailMessage payloads."""

    def __init__(self, outbox: list, *, fail_on_send: Exception | None = None):
        self._outbox = outbox
        self._fail_on_send = fail_on_send
        self.ehlo_calls = 0
        self.starttls_calls = 0
        self.login_calls: list[tuple[str, str]] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def ehlo(self):
        self.ehlo_calls += 1

    def starttls(self, context=None):
        self.starttls_calls += 1

    def login(self, username: str, password: str):
        self.login_calls.append((username, password))

    def send_message(self, message):
        if self._fail_on_send is not None:
            raise self._fail_on_send
        text_part = message.get_body(preferencelist=("plain",))
        html_part = message.get_body(preferencelist=("html",))
        self._outbox.append(
            {
                "subject": str(message["Subject"]),
                "from": str(message["From"]),
                "to": str(message["To"]),
                "text": text_part.get_content() if text_part else "",
                "html": html_part.get_content() if html_part else "",
            }
        )


def _extract_reset_url(email_text: str) -> tuple[str, str]:
    match = re.search(r"https?://[^\s<>\"]+/community/auth/reset-password\?token=([A-Za-z0-9_-]+)", email_text)
    if not match:
        raise AssertionError(f"Expected reset link with token in email text, got: {email_text!r}")
    return match.group(0), match.group(1)


class EmailServiceUnitTests(unittest.TestCase):
    def test_01_unconfigured_smtp_fails_closed(self):
        cfg = {
            "EMAIL_PROVIDER": "smtp",
            "SMTP_HOST": "",
            "SMTP_FROM_EMAIL": "",
        }
        status = get_email_configuration_status(cfg)
        self.assertFalse(status["configured"])
        with self.assertRaises(EmailNotConfiguredError):
            send_email(
                to_email="member@example.org",
                subject="Subject",
                text_body="Body",
                config=cfg,
            )

        placeholder_cfg = {
            "EMAIL_PROVIDER": "smtp",
            "SMTP_HOST": "smtp.example.org",
            "SMTP_FROM_EMAIL": "noreply@smsi.example.org",
            "SMTP_USERNAME": "noreply@smsi.example.org",
            "SMTP_PASSWORD": "replace-with-smtp-app-password-or-secret",
        }
        self.assertFalse(get_email_configuration_status(placeholder_cfg)["configured"])

    def test_02_header_injection_and_transport_errors_are_blocked_safely(self):
        outbox: list = []
        valid_cfg = {
            "EMAIL_PROVIDER": "smtp",
            "SMTP_HOST": "smtp.smsi-test.org",
            "SMTP_PORT": 587,
            "SMTP_USERNAME": "mailer-user",
            "SMTP_PASSWORD": "super-secret-smtp-value",
            "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            "SMTP_FROM_NAME": "SMSI Community",
            "SMTP_USE_TLS": True,
            "SMTP_USE_SSL": False,
        }
        self.assertTrue(get_email_configuration_status(valid_cfg)["configured"])

        def good_factory(host, port, timeout=10.0):
            return _RecordingSMTP(outbox)

        with self.assertRaises(EmailDeliveryError):
            send_email(
                to_email="victim@example.org\r\nBcc: attacker@evil.test",
                subject="Reset",
                text_body="Hi",
                config=valid_cfg,
                smtp_factory=good_factory,
            )
        with self.assertRaises(EmailDeliveryError):
            send_email(
                to_email="victim@example.org",
                subject="Bad\nSubject",
                text_body="Hi",
                config=valid_cfg,
                smtp_factory=good_factory,
            )
        self.assertEqual(len(outbox), 0)

        def broken_factory(host, port, timeout=10.0):
            return _RecordingSMTP(outbox, fail_on_send=smtplib.SMTPServerDisconnected("down"))

        with self.assertRaises(EmailDeliveryError) as ctx:
            send_email(
                to_email="victim@example.org",
                subject="Password Reset",
                text_body="Hello",
                config=valid_cfg,
                smtp_factory=broken_factory,
            )
        self.assertNotIn("super-secret-smtp-value", str(ctx.exception))
        self.assertNotIn("victim@example.org", str(ctx.exception))

        send_email(
            to_email="victim@example.org",
            subject="Password Reset",
            text_body="Plain body",
            html_body="<p>HTML body</p>",
            config=valid_cfg,
            smtp_factory=good_factory,
        )
        self.assertEqual(len(outbox), 1)
        self.assertEqual(outbox[0]["to"], "victim@example.org")

        en_sub, en_txt, en_html = build_password_reset_email_content(
            reset_url="https://smsi.onrender.com/community/auth/reset-password?token=abc",
            expires_minutes=15,
            lang="en",
        )
        hi_sub, hi_txt, hi_html = build_password_reset_email_content(
            reset_url="https://smsi.onrender.com/community/auth/reset-password?token=abc",
            expires_minutes=15,
            lang="hi",
        )
        self.assertIn("15 minutes", en_txt)
        self.assertIn("15 मिनट", hi_txt)
        self.assertNotEqual(en_sub, hi_sub)
        self.assertIn("Continue with Google", build_oauth_guidance_email_content(login_url="https://smsi.onrender.com/community/auth/login", lang="en")[1])

        # Password containing 'example' must NOT trigger domain-placeholder rejection
        pw_example_cfg = {
            **valid_cfg,
            "SMTP_PASSWORD": "my-real-example-pass-42!",
        }
        self.assertTrue(get_email_configuration_status(pw_example_cfg)["configured"])

    def test_03_smtp_diagnostic_logging_distinguishes_causes_without_leaking_secrets(self):
        unconfigured_cfg = {
            "EMAIL_PROVIDER": "smtp",
            "SMTP_HOST": "smtp.example.org",
            "SMTP_PORT": 587,
            "SMTP_USERNAME": "secret-mailer-user",
            "SMTP_PASSWORD": "super-secret-smtp-value",
            "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            "SMTP_USE_TLS": True,
            "SMTP_USE_SSL": False,
        }
        diag = get_email_configuration_diagnostics(unconfigured_cfg)
        self.assertFalse(diag["configured"])
        self.assertFalse(diag["host_valid"])

        with self.assertLogs("services.email_service", level="WARNING") as cm:
            with self.assertRaises(EmailNotConfiguredError):
                send_email(
                    to_email="victim@example.org",
                    subject="Reset Password",
                    text_body="Reset link",
                    config=unconfigured_cfg,
                )
        unconfig_logs = "\n".join(cm.output)
        self.assertIn("category=email_not_configured", unconfig_logs)
        self.assertIn("host_valid=False", unconfig_logs)
        self.assertIn("port=587", unconfig_logs)
        self.assertIn("tls_mode=starttls", unconfig_logs)
        for sensitive in (
            "smtp.example.org",
            "secret-mailer-user",
            "super-secret-smtp-value",
            "noreply@smsi-foundation.org",
            "victim@example.org",
        ):
            self.assertNotIn(sensitive, unconfig_logs)

        valid_cfg = {
            "EMAIL_PROVIDER": "smtp",
            "SMTP_HOST": "smtp.smsi-test.org",
            "SMTP_PORT": 587,
            "SMTP_USERNAME": "secret-mailer-user",
            "SMTP_PASSWORD": "super-secret-smtp-value",
            "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            "SMTP_FROM_NAME": "SMSI Community",
            "SMTP_USE_TLS": True,
            "SMTP_USE_SSL": False,
        }
        outbox: list = []
        cases = [
            (
                smtplib.SMTPAuthenticationError(535, b"5.7.8 Auth failed secret-mailer-user"),
                "smtp_authentication",
                "SMTPAuthenticationError",
                "535",
            ),
            (
                smtplib.SMTPSenderRefused(
                    550, b"5.7.1 Sender rejected", "noreply@smsi-foundation.org"
                ),
                "smtp_sender_rejected",
                "SMTPSenderRefused",
                "550",
            ),
            (
                smtplib.SMTPRecipientsRefused(
                    {"victim@example.org": (550, b"User unknown")}
                ),
                "smtp_recipient_rejected",
                "SMTPRecipientsRefused",
                "none",
            ),
            (
                smtplib.SMTPDataError(554, b"5.7.1 Message rejected"),
                "smtp_data_rejected",
                "SMTPDataError",
                "554",
            ),
            (
                smtplib.SMTPNotSupportedError("STARTTLS extension not supported"),
                "smtp_starttls_unsupported",
                "SMTPNotSupportedError",
                "none",
            ),
            (
                ssl.SSLError("TLS handshake failure on smtp.smsi-test.org"),
                "tls_ssl_error",
                "SSLError",
                "none",
            ),
            (
                TimeoutError("Timed out talking to smtp.smsi-test.org"),
                "network_timeout",
                "TimeoutError",
                "none",
            ),
            (
                OSError("Network unreachable to smtp.smsi-test.org"),
                "network_os_error",
                "OSError",
                "none",
            ),
            (
                smtplib.SMTPConnectError(421, b"Service temporarily unavailable"),
                "smtp_other",
                "SMTPConnectError",
                "421",
            ),
            (
                smtplib.SMTPServerDisconnected("Server disconnected"),
                "smtp_other",
                "SMTPServerDisconnected",
                "none",
            ),
        ]

        for raised_exc, expected_category, expected_exc_name, expected_code in cases:
            with self.subTest(exc=expected_exc_name):
                def _failing_factory(host, port, timeout=10.0, _exc=raised_exc):
                    return _RecordingSMTP(outbox, fail_on_send=_exc)

                with self.assertLogs("services.email_service", level="WARNING") as err_logs:
                    with self.assertRaises(EmailDeliveryError):
                        send_email(
                            to_email="victim@example.org",
                            subject="Password Reset",
                            text_body="Hello",
                            config=valid_cfg,
                            smtp_factory=_failing_factory,
                        )
                joined = "\n".join(err_logs.output)
                self.assertIn(f"category={expected_category}", joined)
                self.assertIn(f"exc={expected_exc_name}", joined)
                self.assertIn(f"code={expected_code}", joined)
                for sensitive in (
                    "smtp.smsi-test.org",
                    "secret-mailer-user",
                    "super-secret-smtp-value",
                    "noreply@smsi-foundation.org",
                    "victim@example.org",
                ):
                    self.assertNotIn(sensitive, joined)

    def test_04_brevo_api_configuration_and_delivery(self):
        # 1. Incomplete or placeholder Brevo configs fail closed
        for bad_cfg in (
            {
                "EMAIL_PROVIDER": "brevo_api",
                "BREVO_API_KEY": "",
                "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            },
            {
                "EMAIL_PROVIDER": "brevo_api",
                "BREVO_API_KEY": "replace-with-brevo-transactional-api-key",
                "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            },
            {
                "EMAIL_PROVIDER": "brevo_api",
                "BREVO_API_KEY": "<your-brevo-key>",
                "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            },
            {
                "EMAIL_PROVIDER": "brevo_api",
                "BREVO_API_KEY": "brevo key with spaces",
                "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            },
            {
                "EMAIL_PROVIDER": "brevo_api",
                "BREVO_API_KEY": "brevo-real-test-key-value",
                "SMTP_FROM_EMAIL": "",
            },
            {
                "EMAIL_PROVIDER": "unsupported_mailer_secret_string",
                "BREVO_API_KEY": "brevo-real-test-key-value",
                "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            },
        ):
            status = get_email_configuration_status(bad_cfg)
            self.assertFalse(status["configured"])
            with self.assertLogs("services.email_service", level="WARNING") as cm:
                with self.assertRaises(EmailNotConfiguredError):
                    send_email(
                        to_email="victim@example.org",
                        subject="Reset Password",
                        text_body="Body",
                        config=bad_cfg,
                    )
            logs = "\n".join(cm.output)
            self.assertIn("category=email_not_configured", logs)
            self.assertNotIn("brevo-real-test-key-value", logs)
            self.assertNotIn("unsupported_mailer_secret_string", logs)
            self.assertNotIn("noreply@smsi-foundation.org", logs)
            self.assertNotIn("victim@example.org", logs)

        # 2. Valid Brevo API config requires only BREVO_API_KEY + bare SMTP_FROM_EMAIL
        brevo_cfg = {
            "EMAIL_PROVIDER": "brevo_api",
            "BREVO_API_KEY": "xkeysib-test-brevo-api-key-value",
            "SMTP_HOST": "",
            "SMTP_USERNAME": "",
            "SMTP_PASSWORD": "",
            "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            "SMTP_FROM_NAME": "SMSI Community",
            "EMAIL_HTTP_TIMEOUT_SECONDS": 45,  # Clamped down to 20.0
        }
        status = get_email_configuration_status(brevo_cfg)
        self.assertTrue(status["configured"])
        self.assertEqual(status["provider"], "brevo_api")
        self.assertEqual(status["tls_mode"], "https")
        self.assertTrue(status["from_email_configured"])

        captured_requests: list[dict] = []

        class _FakeResp:
            def __init__(self, code=201, text='{"messageId":"<123>"}'):
                self.status_code = code
                self.text = text

        def _fake_post(url, *, headers=None, json=None, timeout=None):
            captured_requests.append(
                {
                    "url": url,
                    "headers": dict(headers or {}),
                    "json": dict(json or {}),
                    "timeout": timeout,
                }
            )
            return _FakeResp(201)

        # Header injection blocked BEFORE any HTTP POST occurs
        with self.assertLogs("services.email_service", level="WARNING"):
            with self.assertRaises(EmailDeliveryError):
                send_email(
                    to_email="victim@example.org\r\nBcc: attacker@evil.test",
                    subject="Reset",
                    text_body="Hi",
                    config=brevo_cfg,
                    http_post=_fake_post,
                )
        self.assertEqual(len(captured_requests), 0)

        # Successful delivery verifies HTTPS endpoint, api-key header, sender/recipient & timeout clamp
        send_email(
            to_email="victim@example.org",
            subject="Password Reset",
            text_body="Reset text body",
            html_body="<p>Reset HTML body</p>",
            config=brevo_cfg,
            http_post=_fake_post,
        )
        self.assertEqual(len(captured_requests), 1)
        req = captured_requests[0]
        self.assertEqual(req["url"], BREVO_API_ENDPOINT)
        self.assertTrue(req["url"].startswith("https://api.brevo.com/v3/smtp/email"))
        self.assertEqual(req["headers"]["api-key"], "xkeysib-test-brevo-api-key-value")
        self.assertEqual(req["headers"]["accept"], "application/json")
        self.assertEqual(req["headers"]["content-type"], "application/json")
        self.assertEqual(req["timeout"], 20.0)
        self.assertEqual(
            req["json"]["sender"],
            {"name": "SMSI Community", "email": "noreply@smsi-foundation.org"},
        )
        self.assertEqual(req["json"]["to"], [{"email": "victim@example.org"}])
        self.assertEqual(req["json"]["subject"], "Password Reset")
        self.assertEqual(req["json"]["textContent"], "Reset text body")
        self.assertEqual(req["json"]["htmlContent"], "<p>Reset HTML body</p>")

        # Lower timeout clamp verified cleanly (0.5 -> 2.0)
        low_timeout_cfg = {**brevo_cfg, "EMAIL_HTTP_TIMEOUT_SECONDS": 0.5}
        send_email(
            to_email="victim@example.org",
            subject="Password Reset",
            text_body="Reset text body",
            config=low_timeout_cfg,
            http_post=_fake_post,
        )
        self.assertEqual(captured_requests[-1]["timeout"], 2.0)

    def test_05_brevo_api_errors_timeouts_and_secret_safety(self):
        brevo_cfg = {
            "EMAIL_PROVIDER": "brevo_api",
            "BREVO_API_KEY": "xkeysib-secret-key-must-never-leak",
            "SMTP_FROM_EMAIL": "noreply@smsi-foundation.org",
            "SMTP_FROM_NAME": "SMSI Community",
            "EMAIL_HTTP_TIMEOUT_SECONDS": 8,
        }

        class _ErrResp:
            def __init__(self, status_code, body_text):
                self.status_code = status_code
                self.text = body_text

        status_cases = [
            (401, "brevo_api_auth_error", "401"),
            (403, "brevo_api_auth_error", "403"),
            (400, "brevo_api_client_error", "400"),
            (429, "brevo_api_client_error", "429"),
            (500, "brevo_api_server_error", "500"),
            (502, "brevo_api_server_error", "502"),
            (503, "brevo_api_server_error", "503"),
        ]
        for code, expected_category, expected_status in status_cases:
            with self.subTest(http_status=code):
                def _post_err(url, *, headers=None, json=None, timeout=None, _c=code):
                    return _ErrResp(
                        _c,
                        "Echo xkeysib-secret-key-must-never-leak victim@example.org noreply@smsi-foundation.org",
                    )

                with self.assertLogs("services.email_service", level="WARNING") as cm:
                    with self.assertRaises(EmailDeliveryError) as ctx:
                        send_email(
                            to_email="victim@example.org",
                            subject="Password Reset",
                            text_body="https://smsi.onrender.com/community/auth/reset-password?token=tok123",
                            config=brevo_cfg,
                            http_post=_post_err,
                        )
                logs = "\n".join(cm.output)
                self.assertIn(f"category={expected_category}", logs)
                self.assertIn(f"status={expected_status}", logs)
                for sensitive in (
                    "xkeysib-secret-key-must-never-leak",
                    "noreply@smsi-foundation.org",
                    "victim@example.org",
                    "tok123",
                    "reset-password?token=",
                ):
                    self.assertNotIn(sensitive, logs)
                    self.assertNotIn(sensitive, str(ctx.exception))

        exc_cases = [
            (requests.ReadTimeout("timed out xkeysib-secret-key-must-never-leak"), "http_timeout", "ReadTimeout"),
            (requests.ConnectTimeout("connect timed out"), "http_timeout", "ConnectTimeout"),
            (requests.ConnectionError("dns fail api.brevo.com"), "http_network_error", "ConnectionError"),
        ]
        for raised_exc, expected_category, expected_exc_name in exc_cases:
            with self.subTest(exc=expected_exc_name):
                def _post_exc(url, *, headers=None, json=None, timeout=None, _e=raised_exc):
                    raise _e

                with self.assertLogs("services.email_service", level="WARNING") as cm:
                    with self.assertRaises(EmailDeliveryError):
                        send_email(
                            to_email="victim@example.org",
                            subject="Password Reset",
                            text_body="https://smsi.onrender.com/community/auth/reset-password?token=tok456",
                            config=brevo_cfg,
                            http_post=_post_exc,
                        )
                logs = "\n".join(cm.output)
                self.assertIn(f"category={expected_category}", logs)
                self.assertIn(f"exc={expected_exc_name}", logs)
                self.assertIn("status=none", logs)
                for sensitive in (
                    "xkeysib-secret-key-must-never-leak",
                    "noreply@smsi-foundation.org",
                    "victim@example.org",
                    "tok456",
                ):
                    self.assertNotIn(sensitive, logs)


class PasswordResetWebFlowTests(unittest.TestCase):
    def setUp(self):
        self.db = _FakeDatabase()
        ensure_community_database(self.db)

        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["SECRET_KEY"] = "test-secret-smsi-password-reset-key"
        self.app.config["EMAIL_PROVIDER"] = "smtp"
        self.app.config["SMTP_HOST"] = "smtp.smsi-test.org"
        self.app.config["SMTP_PORT"] = 587
        self.app.config["SMTP_USERNAME"] = "mailer-account"
        self.app.config["SMTP_PASSWORD"] = "smtp-test-secret-key"
        self.app.config["SMTP_FROM_EMAIL"] = "noreply@smsi-foundation.org"
        self.app.config["SMTP_FROM_NAME"] = "SMSI Community"
        self.app.config["SMTP_USE_TLS"] = True
        self.app.config["SMTP_USE_SSL"] = False
        self.app.config["PASSWORD_RESET_TOKEN_TTL_SECONDS"] = 900
        self.app.config["PASSWORD_RESET_REQUEST_MAX_ATTEMPTS"] = 5
        self.app.config["PASSWORD_RESET_VERIFY_MAX_ATTEMPTS"] = 10
        self.app.config["PASSWORD_RESET_WINDOW_SECONDS"] = 900
        self.app.config["PUBLIC_BASE_URL"] = ""
        self.client = self.app.test_client()

        self.outbox: list[dict] = []
        self.smtp_fail_error: Exception | None = None

        self.db_patch = patch("db.connection.get_database", return_value=self.db)
        self.app_db_patch = patch("routes.community.get_database", return_value=self.db)
        self.smtp_patch = patch("services.email_service.smtplib.SMTP", side_effect=self._make_smtp)
        self.db_patch.start()
        self.app_db_patch.start()
        self.smtp_patch.start()
        self.addCleanup(self.db_patch.stop)
        self.addCleanup(self.app_db_patch.stop)
        self.addCleanup(self.smtp_patch.stop)

        # Standard password-enabled member
        self.member_email = "member.one@example.org"
        self.member_password = "OldPassword123"
        self.member = register_community_user(
            self.db,
            username="MemberOne",
            email=self.member_email,
            password=self.member_password,
            country_code="IN",
        )

        # Google OAuth-only user (password_hash=None, auth_providers=["google"])
        self.oauth_email = "google.only@example.org"
        self.oauth_user = complete_oauth_registration(
            self.db,
            username="GoogleEcoUser",
            email_lower=self.oauth_email,
            provider="google",
            sub="google-sub-pw-reset-test-1",
            country_code="IN",
        )

        # Suspended password user
        self.suspended_email = "suspended.user@example.org"
        self.db[COMMUNITY_USERS_COLLECTION].insert_one(
            build_community_user_document(
                {
                    "username": "SuspendedOne",
                    "email": self.suspended_email,
                    "password_hash": generate_password_hash("SuspendedPass9", method="scrypt"),
                    "role": "member",
                    "status": "suspended",
                }
            )
        )

        # Active administrator with password hash
        self.admin_email = "admin.lead@smsi.org"
        self.admin_password = "AdminInitialPassword99"
        admin_env = {
            "COMMUNITY_ADMIN_EMAIL": self.admin_email,
            "COMMUNITY_ADMIN_USERNAME": "SMSI_AdminLead",
            "COMMUNITY_ADMIN_PASSWORD_HASH": generate_password_hash(
                self.admin_password, method="scrypt"
            ),
        }
        with patch.dict(os.environ, admin_env, clear=False):
            bootstrap_community_admin(
                self.db,
                app_config=admin_env,
                sync_password_hash=True,
            )

    def _make_smtp(self, host, port, timeout=10.0):
        return _RecordingSMTP(self.outbox, fail_on_send=self.smtp_fail_error)

    def _get_forgot_csrf(self, lang: str = "en") -> str:
        resp = self.client.get(f"/community/auth/forgot-password?lang={lang}")
        self.assertEqual(resp.status_code, 200)
        return _extract_csrf_token(resp.get_data(as_text=True))

    def test_01_valid_reset_flow_single_use_and_old_password_rejected(self):
        csrf = self._get_forgot_csrf()
        fp_post = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": "MEMBER.ONE@Example.Org"},
        )
        fp_html = fp_post.get_data(as_text=True)
        self.assertEqual(fp_post.status_code, 200)
        self.assertIn("Check Your Inbox", fp_html)
        self.assertNotIn("MemberOne", fp_html)
        self.assertNotIn("member.one@example.org", fp_html)
        self.assertEqual(len(self.outbox), 1)

        reset_url, raw_token = _extract_reset_url(self.outbox[0]["text"])

        # Raw token must NEVER be stored in MongoDB; only SHA-256 hex digest is stored
        reset_docs = list(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].find({}))
        self.assertEqual(len(reset_docs), 1)
        stored_doc = reset_docs[0]
        self.assertRegex(stored_doc["token_hash"], SHA256_HEX_REGEX)
        self.assertNotEqual(stored_doc["token_hash"], raw_token)
        self.assertEqual(stored_doc["token_hash"], hash_password_reset_token(raw_token))
        self.assertIsNone(stored_doc["used_at"])
        self.assertIsNone(stored_doc["invalidated_at"])
        delta_seconds = (stored_doc["expires_at"] - stored_doc["created_at"]).total_seconds()
        self.assertEqual(int(delta_seconds), 900)

        # GET /community/auth/reset-password must include anti-leakage headers
        get_reset = self.client.get(f"/community/auth/reset-password?token={raw_token}")
        get_reset_html = get_reset.get_data(as_text=True)
        self.assertEqual(get_reset.status_code, 200)
        self.assertIn("no-store", get_reset.headers.get("Cache-Control", ""))
        self.assertEqual(get_reset.headers.get("Referrer-Policy"), "no-referrer")
        self.assertIn("Choose a New Password", get_reset_html)
        reset_csrf = _extract_csrf_token(get_reset_html)

        # Mismatched confirm password keeps token alive (HTTP 400) so user can retry cleanly
        mismatch_resp = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": reset_csrf,
                "token": raw_token,
                "new_password": "BrandNewPass99",
                "confirm_password": "DifferentPass99",
            },
        )
        self.assertEqual(mismatch_resp.status_code, 400)
        self.assertIn("do not match", mismatch_resp.get_data(as_text=True))
        self.assertEqual(
            validate_password_reset_token(self.db, raw_token=raw_token, consume_rate_limit=False)["user_id"],
            stored_doc["user_id"],
        )

        # Weak password keeps token alive too (existing 8+ char + letter + digit rule)
        weak_resp = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": _extract_csrf_token(mismatch_resp.get_data(as_text=True)),
                "token": raw_token,
                "new_password": "onlyletters",
                "confirm_password": "onlyletters",
            },
        )
        self.assertEqual(weak_resp.status_code, 400)

        # Valid new password updates password hash via Werkzeug scrypt and consumes token
        success_resp = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": _extract_csrf_token(weak_resp.get_data(as_text=True)),
                "token": raw_token,
                "new_password": "UpdatedCleanPassword2026",
                "confirm_password": "UpdatedCleanPassword2026",
            },
        )
        self.assertEqual(success_resp.status_code, 302)
        self.assertIn("/community/auth/login", success_resp.headers["Location"])
        self.assertEqual(success_resp.headers.get("Referrer-Policy"), "no-referrer")

        updated_user = self.db[COMMUNITY_USERS_COLLECTION].find_one({"email_lower": self.member_email})
        self.assertTrue(updated_user["password_hash"].startswith("scrypt:"))
        self.assertEqual(updated_user["role"], "member")
        self.assertEqual(updated_user["status"], "active")

        # Token replay must be blocked cleanly (single-use)
        replay_get = self.client.get(f"/community/auth/reset-password?token={raw_token}")
        self.assertEqual(replay_get.status_code, 400)
        self.assertIn("Reset Link Unavailable", replay_get.get_data(as_text=True))

        replay_post = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": self._get_forgot_csrf(),
                "token": raw_token,
                "new_password": "AnotherPassword999",
                "confirm_password": "AnotherPassword999",
            },
        )
        self.assertEqual(replay_post.status_code, 400)

        # Old password must fail, new password must succeed
        login_page_csrf = _extract_csrf_token(
            self.client.get("/community/auth/login").get_data(as_text=True)
        )
        old_login = self.client.post(
            "/community/auth/login",
            data={
                "csrf_token": login_page_csrf,
                "email": self.member_email,
                "password": self.member_password,
            },
        )
        self.assertEqual(old_login.status_code, 401)

        new_login = self.client.post(
            "/community/auth/login",
            data={
                "csrf_token": _extract_csrf_token(old_login.get_data(as_text=True)),
                "email": self.member_email,
                "password": "UpdatedCleanPassword2026",
            },
        )
        self.assertEqual(new_login.status_code, 302)
        self.assertNotIn("bad-url", reset_url)

    def test_02_non_enumeration_across_unknown_suspended_and_oauth_only_users(self):
        csrf = self._get_forgot_csrf()

        # Unknown email -> same generic HTTP 200 response, zero tokens, zero emails
        unknown_resp = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": "nobody.registered@example.org"},
        )
        unknown_html = unknown_resp.get_data(as_text=True)
        self.assertEqual(unknown_resp.status_code, 200)
        self.assertIn("Check Your Inbox", unknown_html)
        self.assertEqual(len(self.outbox), 0)
        self.assertEqual(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents({}), 0)

        # Suspended email -> identical generic response, zero tokens, zero emails
        suspended_resp = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": self.suspended_email},
        )
        self.assertEqual(suspended_resp.status_code, 200)
        self.assertEqual(unknown_html, suspended_resp.get_data(as_text=True))
        self.assertEqual(len(self.outbox), 0)
        self.assertEqual(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents({}), 0)

        # Google OAuth-only account -> zero reset tokens stored; sends Google guidance email
        oauth_resp = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": self.oauth_email},
        )
        self.assertEqual(oauth_resp.status_code, 200)
        self.assertEqual(unknown_html, oauth_resp.get_data(as_text=True))
        self.assertEqual(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents({}), 0)
        self.assertEqual(len(self.outbox), 1)
        self.assertIn("Continue with Google", self.outbox[0]["text"])
        self.assertNotIn("reset-password?token=", self.outbox[0]["text"])

    def test_03_expired_invalid_and_superseded_tokens_fail_securely(self):
        csrf = self._get_forgot_csrf()

        # Request 1 then Request 2 for same user -> Token 1 must be invalidated!
        self.assertEqual(
            self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf, "email": self.member_email},
            ).status_code,
            200,
        )
        _, first_token = _extract_reset_url(self.outbox[0]["text"])

        self.assertEqual(
            self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf, "email": self.member_email},
            ).status_code,
            200,
        )
        _, second_token = _extract_reset_url(self.outbox[1]["text"])

        self.assertEqual(
            self.client.get(f"/community/auth/reset-password?token={first_token}").status_code,
            400,
        )
        self.assertEqual(
            self.client.get(f"/community/auth/reset-password?token={second_token}").status_code,
            200,
        )

        # Simulate token expiry (16 minutes elapsed) directly in MongoDB
        self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].update_one(
            {"token_hash": hash_password_reset_token(second_token)},
            {"$set": {"expires_at": utc_now() - timedelta(minutes=1)}},
        )
        expired_get = self.client.get(f"/community/auth/reset-password?token={second_token}")
        self.assertEqual(expired_get.status_code, 400)
        self.assertIn("Reset Link Unavailable", expired_get.get_data(as_text=True))

        # Invalid malformed / forged tokens
        self.assertEqual(
            self.client.get("/community/auth/reset-password?token=not-valid").status_code,
            400,
        )
        self.assertEqual(
            self.client.get(
                "/community/auth/reset-password?token=" + ("a" * 44)
            ).status_code,
            400,
        )

    def test_04_admin_recovery_supported_and_preserves_role_without_exposing_it(self):
        admins_before = self.db[_USERS_COL].count_documents({"role": "admin"})
        self.assertEqual(admins_before, 1)

        csrf = self._get_forgot_csrf()
        resp = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": self.admin_email},
        )
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("admin", html.lower())
        self.assertEqual(len(self.outbox), 1)
        self.assertNotIn("admin", self.outbox[0]["subject"].lower())

        _, admin_token = _extract_reset_url(self.outbox[0]["text"])
        reset_get = self.client.get(f"/community/auth/reset-password?token={admin_token}")
        self.assertEqual(reset_get.status_code, 200)
        reset_html = reset_get.get_data(as_text=True)
        self.assertNotIn("administrator", reset_html.lower())

        reset_post = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": _extract_csrf_token(reset_html),
                "token": admin_token,
                "new_password": "AdminRecoveredPassword2026!",
                "confirm_password": "AdminRecoveredPassword2026!",
            },
        )
        self.assertEqual(reset_post.status_code, 302)

        # Verify role, status, count, old password fails, new password accesses /community/admin
        self.assertEqual(self.db[_USERS_COL].count_documents({"role": "admin"}), 1)
        admin_doc = self.db[_USERS_COL].find_one({"email_lower": self.admin_email})
        self.assertEqual(admin_doc["role"], "admin")
        self.assertEqual(admin_doc["status"], "active")
        self.assertTrue(admin_doc["password_hash"].startswith("scrypt:"))

        login_csrf = _extract_csrf_token(self.client.get("/community/auth/login").get_data(as_text=True))
        self.assertEqual(
            self.client.post(
                "/community/auth/login",
                data={
                    "csrf_token": login_csrf,
                    "email": self.admin_email,
                    "password": self.admin_password,
                },
            ).status_code,
            401,
        )
        admin_login = self.client.post(
            "/community/auth/login",
            data={
                "csrf_token": login_csrf,
                "email": self.admin_email,
                "password": "AdminRecoveredPassword2026!",
            },
        )
        self.assertEqual(admin_login.status_code, 302)
        self.assertEqual(self.client.get("/community/admin").status_code, 200)

    def test_05_csrf_and_rate_limiting_for_reset_requests_and_token_verification(self):
        # Missing CSRF rejected with 403
        self.assertEqual(
            self.client.post(
                "/community/auth/forgot-password",
                data={"email": self.member_email},
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                "/community/auth/reset-password",
                data={
                    "token": "A" * 43,
                    "new_password": "Password123",
                    "confirm_password": "Password123",
                },
            ).status_code,
            403,
        )

        # Request rate limiting (5 attempts permitted, 6th returns 429) and no raw IP/email stored
        csrf = self._get_forgot_csrf()
        for idx in range(5):
            r = self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf, "email": f"nobody.{idx}@example.org"},
                environ_base={"REMOTE_ADDR": "203.0.113.77"},
            )
            self.assertEqual(r.status_code, 200)

        rate_limited = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": "nobody.extra@example.org"},
            environ_base={"REMOTE_ADDR": "203.0.113.77"},
        )
        self.assertEqual(rate_limited.status_code, 429)

        # Confirm raw IP and raw email never appear in community_rate_limits
        for doc in self.db[COMMUNITY_RATE_LIMITS_COLLECTION].find({}):
            self.assertNotIn("203.0.113.77", str(doc))
            self.assertNotIn("@example.org", str(doc))

        # Verification endpoint rate limiting from distinct IP (10 attempts allowed, 11th returns 429)
        for _ in range(10):
            r = self.client.get(
                "/community/auth/reset-password?token=" + ("Z" * 43),
                environ_base={"REMOTE_ADDR": "198.51.100.88"},
            )
            self.assertEqual(r.status_code, 400)
        verify_limited = self.client.get(
            "/community/auth/reset-password?token=" + ("Z" * 43),
            environ_base={"REMOTE_ADDR": "198.51.100.88"},
        )
        self.assertEqual(verify_limited.status_code, 429)

    def test_06_unconfigured_or_failing_email_delivery_never_claims_success(self):
        csrf = self._get_forgot_csrf()

        # Unconfigured SMTP returns HTTP 503 uniformly for both registered and unknown emails
        self.app.config["SMTP_HOST"] = ""
        unconf_real = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": self.member_email},
        )
        unconf_unknown = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": "missing@example.org"},
        )
        self.assertEqual(unconf_real.status_code, 503)
        self.assertEqual(unconf_unknown.status_code, 503)
        self.assertNotIn("Check Your Inbox", unconf_real.get_data(as_text=True))
        self.assertEqual(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents({}), 0)

        # Transient SMTP failure returns HTTP 503 and invalidates undelivered token
        self.app.config["SMTP_HOST"] = "smtp.smsi-test.org"
        self.smtp_fail_error = smtplib.SMTPException("temporary 421 failure")
        failed_resp = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": csrf, "email": self.member_email},
        )
        self.assertEqual(failed_resp.status_code, 503)
        self.assertNotIn("Check Your Inbox", failed_resp.get_data(as_text=True))
        docs = list(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].find({}))
        self.assertEqual(len(docs), 1)
        self.assertIsNotNone(docs[0]["invalidated_at"])

    def test_07_production_https_links_and_hindi_rendering(self):
        # Production HTTPS configuration produces https:// links even behind TLS proxy headers
        self.app.config["SESSION_COOKIE_SECURE"] = True
        self.app.config["PUBLIC_BASE_URL"] = "https://smsi.onrender.com"

        csrf = self._get_forgot_csrf(lang="hi")
        hi_page = self.client.get("/community/auth/forgot-password?lang=hi").get_data(as_text=True)
        self.assertIn("अपना पासवर्ड रीसेट करें", hi_page)
        self.assertIn("पासवर्ड रीसेट लिंक भेजें", hi_page)

        hi_post = self.client.post(
            "/community/auth/forgot-password?lang=hi",
            data={"csrf_token": csrf, "email": self.member_email},
        )
        self.assertEqual(hi_post.status_code, 200)
        self.assertIn("अपना इनबॉक्स जाँचें", hi_post.get_data(as_text=True))
        self.assertEqual(len(self.outbox), 1)
        self.assertIn("15 मिनट", self.outbox[0]["text"])

        reset_url, tok = _extract_reset_url(self.outbox[0]["text"])
        parsed = urlsplit(reset_url)
        self.assertEqual(parsed.scheme, "https")
        self.assertEqual(parsed.netloc, "smsi.onrender.com")
        self.assertEqual(parse_qs(parsed.query)["token"][0], tok)

        hi_reset = self.client.get(f"/community/auth/reset-password?token={tok}&lang=hi").get_data(as_text=True)
        self.assertIn("नया पासवर्ड चुनें", hi_reset)
        self.assertIn("पासवर्ड अपडेट करें", hi_reset)

    def test_08_user_document_creation_and_registration_regression(self):
        built = build_community_user_document(
            {
                "username": "SchemaCheckUser",
                "email": "Schema.Check@Example.Org",
                "password_hash": generate_password_hash("SchemaCheck123", method="scrypt"),
                "country_code": "us",
            }
        )
        self.assertIsInstance(built, dict)
        self.assertEqual(built["username"], "SchemaCheckUser")
        self.assertEqual(built["email_lower"], "schema.check@example.org")
        self.assertEqual(built["country_code"], "US")
        self.assertEqual(built["role"], "member")
        self.assertTrue(built["password_hash"].startswith("scrypt:"))

        registered = register_community_user(
            self.db,
            username="RegFlowUser",
            email="regflow@example.org",
            password="RegFlowPass2026",
            country_code="DE",
        )
        self.assertEqual(registered["username"], "RegFlowUser")
        self.assertEqual(registered["role"], "member")
        self.assertNotIn("email_lower", registered)

    def test_09_ga4_suppressed_on_reset_page_host_header_protected_and_cross_session_invalidated(self):
        # 1. Host / X-Forwarded-Host header poisoning blocked when PUBLIC_BASE_URL is empty
        evil_client = self.app.test_client()
        evil_csrf = _extract_csrf_token(
            evil_client.get(
                "/community/auth/forgot-password",
                headers={"Host": "evil.attacker.test"},
            ).get_data(as_text=True)
        )
        poisoned = evil_client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": evil_csrf, "email": self.member_email},
            headers={"Host": "evil.attacker.test"},
        )
        self.assertEqual(poisoned.status_code, 400)
        self.assertEqual(len(self.outbox), 0)
        self.assertEqual(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents({}), 0)

        # Also block X-Forwarded-Host spoofing via ProxyFix when PUBLIC_BASE_URL is empty
        fwd_client = self.app.test_client()
        fwd_csrf = _extract_csrf_token(
            fwd_client.get(
                "/community/auth/forgot-password",
                headers={"X-Forwarded-Host": "evil.attacker.test"},
            ).get_data(as_text=True)
        )
        fwd_poisoned = fwd_client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": fwd_csrf, "email": self.member_email},
            headers={"X-Forwarded-Host": "evil.attacker.test"},
        )
        self.assertEqual(fwd_poisoned.status_code, 400)
        self.assertEqual(len(self.outbox), 0)
        self.assertEqual(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents({}), 0)

        # When PUBLIC_BASE_URL is configured, forged Host / X-Forwarded-Host is ignored completely
        self.app.config["PUBLIC_BASE_URL"] = "https://smsi.onrender.com"
        safe_csrf = self._get_forgot_csrf()
        safe_resp = self.client.post(
            "/community/auth/forgot-password",
            data={"csrf_token": safe_csrf, "email": self.member_email},
            headers={"X-Forwarded-Host": "evil.attacker.test"},
        )
        self.assertEqual(safe_resp.status_code, 200)
        self.assertEqual(len(self.outbox), 1)
        self.assertTrue(
            self.outbox[0]["text"].find("https://smsi.onrender.com/community/auth/reset-password?token=") >= 0
        )
        self.assertNotIn("evil.attacker.test", self.outbox[0]["text"])
        _, reset_tok = _extract_reset_url(self.outbox[0]["text"])

        # 2. GA4 must NOT render on /community/auth/reset-password?token=...
        login_html = self.client.get("/community/auth/login").get_data(as_text=True)
        forgot_html = self.client.get("/community/auth/forgot-password").get_data(as_text=True)
        reset_get = self.client.get(f"/community/auth/reset-password?token={reset_tok}")
        reset_html = reset_get.get_data(as_text=True)
        self.assertIn("G-R0Y240JLXX", login_html)
        self.assertIn("G-R0Y240JLXX", forgot_html)
        self.assertEqual(reset_get.status_code, 200)
        self.assertNotIn("G-R0Y240JLXX", reset_html)
        self.assertNotIn("googletagmanager.com/gtag/js", reset_html)

        # 3. Cross-session invalidation: Device A logged in BEFORE reset gets logged out AFTER reset on Device B
        client_a = self.app.test_client()
        client_a_csrf = _extract_csrf_token(client_a.get("/community/auth/login").get_data(as_text=True))
        login_a = client_a.post(
            "/community/auth/login",
            data={
                "csrf_token": client_a_csrf,
                "email": self.member_email,
                "password": self.member_password,
            },
        )
        self.assertEqual(login_a.status_code, 302)
        self.assertEqual(client_a.get("/community/new").status_code, 200)

        # Device B completes password reset
        reset_post = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": _extract_csrf_token(reset_html),
                "token": reset_tok,
                "new_password": "RotatedSecurePassword2026!",
                "confirm_password": "RotatedSecurePassword2026!",
            },
        )
        self.assertEqual(reset_post.status_code, 302)

        # Device A's stale session is now rejected cleanly on protected routes
        stale_new = client_a.get("/community/new")
        self.assertEqual(stale_new.status_code, 302)
        self.assertIn("/community/auth/login", stale_new.headers["Location"])

        # New login on Device C with rotated password succeeds cleanly
        client_c = self.app.test_client()
        client_c_csrf = _extract_csrf_token(client_c.get("/community/auth/login").get_data(as_text=True))
        login_c = client_c.post(
            "/community/auth/login",
            data={
                "csrf_token": client_c_csrf,
                "email": self.member_email,
                "password": "RotatedSecurePassword2026!",
            },
        )
        self.assertEqual(login_c.status_code, 302)
        self.assertEqual(client_c.get("/community/new").status_code, 200)

    def test_10_forgot_password_503_logging_and_zero_secret_leakage(self):
        # 1. Missing/incomplete SMTP config -> 503 with non-sensitive boolean flags logged
        csrf_1 = self._get_forgot_csrf()
        session_cookie = self.client.get_cookie("session")
        session_val = session_cookie.value if session_cookie and session_cookie.value else None
        self.app.config["SMTP_FROM_EMAIL"] = ""
        with self.assertLogs("routes.community", level="WARNING") as cm_cfg:
            resp_cfg = self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf_1, "email": self.member_email},
            )
        self.assertEqual(resp_cfg.status_code, 503)
        self.assertIn(
            "Password reset email delivery is not configured on the server yet",
            resp_cfg.get_data(as_text=True),
        )
        cfg_logs = "\n".join(cm_cfg.output)
        self.assertIn("category=email_not_configured", cfg_logs)
        self.assertIn("from_valid=False", cfg_logs)
        self.assertIn("port=587", cfg_logs)
        self.assertIn("tls_mode=starttls", cfg_logs)
        for sensitive in (
            self.member_email,
            "smtp.smsi-test.org",
            "mailer-account",
            "smtp-test-secret-key",
            csrf_1,
        ):
            self.assertNotIn(sensitive, cfg_logs)
        self.assertTrue(session_val)
        self.assertNotIn(session_val, cfg_logs)

        # 2. SMTP transport failure during POST -> 503 with distinct category/code logged
        self.app.config["SMTP_FROM_EMAIL"] = "noreply@smsi-foundation.org"
        csrf_2 = self._get_forgot_csrf()
        self.smtp_fail_error = smtplib.SMTPAuthenticationError(
            535, b"5.7.8 Bad credentials mailer-account"
        )
        with self.assertLogs("services.email_service", level="WARNING") as cm_smtp:
            resp_smtp = self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf_2, "email": self.member_email},
            )
        self.smtp_fail_error = None
        self.assertEqual(resp_smtp.status_code, 503)
        self.assertIn(
            "Unable to send the reset email right now",
            resp_smtp.get_data(as_text=True),
        )
        smtp_logs = "\n".join(cm_smtp.output)
        self.assertIn("category=smtp_authentication", smtp_logs)
        self.assertIn("exc=SMTPAuthenticationError", smtp_logs)
        self.assertIn("code=535", smtp_logs)
        for sensitive in (
            self.member_email,
            "smtp.smsi-test.org",
            "mailer-account",
            "smtp-test-secret-key",
            "noreply@smsi-foundation.org",
            "reset-password?token=",
            csrf_2,
        ):
            self.assertNotIn(sensitive, smtp_logs)
        self.assertTrue(session_val)
        self.assertNotIn(session_val, smtp_logs)

        # 3. Database / Mongo config error -> 503 logged without exposing URI or PII
        csrf_3 = self._get_forgot_csrf()
        with patch(
            "routes.community.get_database",
            side_effect=OperationFailure("not authorized on smsi_db", code=13),
        ):
            with self.assertLogs("routes.community", level="WARNING") as cm_db:
                resp_db = self.client.post(
                    "/community/auth/forgot-password",
                    data={"csrf_token": csrf_3, "email": self.member_email},
                )
        self.assertEqual(resp_db.status_code, 503)
        self.assertIn(
            "Community database services are temporarily unavailable",
            resp_db.get_data(as_text=True),
        )
        db_logs = "\n".join(cm_db.output)
        self.assertIn("category=db_or_config_error", db_logs)
        self.assertIn("exc=OperationFailure", db_logs)
        self.assertIn("code=13", db_logs)
        self.assertNotIn(self.member_email, db_logs)
        self.assertNotIn(csrf_3, db_logs)

        csrf_4 = self._get_forgot_csrf()
        with patch(
            "routes.community.get_database",
            side_effect=ValueError(
                "Invalid MONGO_URI mongodb+srv://admin:SuperSecretPass@cluster.mongodb.net/smsi_db"
            ),
        ):
            with self.assertLogs("routes.community", level="WARNING") as cm_val:
                resp_val = self.client.post(
                    "/community/auth/forgot-password",
                    data={"csrf_token": csrf_4, "email": self.member_email},
                )
        self.assertEqual(resp_val.status_code, 503)
        val_logs = "\n".join(cm_val.output)
        self.assertIn("category=db_or_config_error", val_logs)
        self.assertIn("exc=ValueError", val_logs)
        self.assertIn("code=none", val_logs)
        for sensitive in (
            "mongodb+srv://",
            "SuperSecretPass",
            self.member_email,
            csrf_4,
        ):
            self.assertNotIn(sensitive, val_logs)

    def test_11_brevo_api_end_to_end_reset_flow_and_error_handling(self):
        self.app.config["EMAIL_PROVIDER"] = "brevo_api"
        self.app.config["BREVO_API_KEY"] = "xkeysib-web-flow-secret-key"
        self.app.config["EMAIL_HTTP_TIMEOUT_SECONDS"] = 9.0
        self.app.config["SMTP_HOST"] = ""
        self.app.config["SMTP_USERNAME"] = ""
        self.app.config["SMTP_PASSWORD"] = ""
        self.app.config["SMTP_FROM_EMAIL"] = "noreply@smsi-foundation.org"
        self.app.config["PUBLIC_BASE_URL"] = "https://smsi.onrender.com"

        sent_calls: list[dict] = []

        class _OkResp:
            status_code = 201
            text = '{"messageId":"<brevo-ok-1>"}'

        def _fake_brevo_post(url, *, headers=None, json=None, timeout=None):
            sent_calls.append(
                {
                    "url": url,
                    "headers": dict(headers or {}),
                    "json": dict(json or {}),
                    "timeout": timeout,
                }
            )
            return _OkResp()

        # 1. End-to-end Forgot Password + Reset Password over Brevo HTTP API (EN)
        with patch("services.email_service.requests.post", side_effect=_fake_brevo_post):
            csrf_req = self._get_forgot_csrf()
            resp = self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf_req, "email": self.member_email},
            )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(sent_calls), 1)
        call = sent_calls[0]
        self.assertEqual(call["url"], BREVO_API_ENDPOINT)
        self.assertEqual(call["headers"]["api-key"], "xkeysib-web-flow-secret-key")
        self.assertEqual(call["timeout"], 9.0)
        self.assertEqual(call["json"]["to"], [{"email": self.member_email}])
        self.assertEqual(
            call["json"]["sender"],
            {"name": "SMSI Community", "email": "noreply@smsi-foundation.org"},
        )
        self.assertIn("15 minutes", call["json"]["textContent"])
        self.assertIn("Reset Password", call["json"]["htmlContent"])

        reset_url, raw_token = _extract_reset_url(call["json"]["textContent"])
        self.assertTrue(reset_url.startswith("https://smsi.onrender.com/community/auth/reset-password?token="))
        stored_token = self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].find_one(
            {"token_hash": hash_password_reset_token(raw_token)}
        )
        self.assertIsNotNone(stored_token)

        # Complete password reset & verify single-use + login with new password
        reset_get = self.client.get(f"/community/auth/reset-password?token={raw_token}")
        self.assertEqual(reset_get.status_code, 200)
        reset_csrf = _extract_csrf_token(reset_get.get_data(as_text=True))
        reset_post = self.client.post(
            "/community/auth/reset-password",
            data={
                "csrf_token": reset_csrf,
                "token": raw_token,
                "new_password": "BrevoResetPassword2026!",
                "confirm_password": "BrevoResetPassword2026!",
            },
        )
        self.assertEqual(reset_post.status_code, 302)
        self.assertEqual(
            self.client.get(f"/community/auth/reset-password?token={raw_token}").status_code,
            400,
        )

        # 1b. Bilingual Hindi email delivery over Brevo API preserves Hindi template content
        with patch("services.email_service.requests.post", side_effect=_fake_brevo_post):
            csrf_hi = self._get_forgot_csrf(lang="hi")
            resp_hi = self.client.post(
                "/community/auth/forgot-password?lang=hi",
                data={"csrf_token": csrf_hi, "email": self.member_email},
            )
        self.assertEqual(resp_hi.status_code, 200)
        self.assertEqual(len(sent_calls), 2)
        hi_call = sent_calls[-1]
        self.assertIn("15 मिनट", hi_call["json"]["textContent"])
        self.assertIn("पासवर्ड रीसेट करें", hi_call["json"]["htmlContent"])

        # 2. Missing BREVO_API_KEY fails closed with 503 and non-secret log
        csrf_missing = self._get_forgot_csrf()
        self.app.config["BREVO_API_KEY"] = ""
        with self.assertLogs("routes.community", level="WARNING") as cm_missing:
            resp_missing = self.client.post(
                "/community/auth/forgot-password",
                data={"csrf_token": csrf_missing, "email": self.member_email},
            )
        self.assertEqual(resp_missing.status_code, 503)
        missing_logs = "\n".join(cm_missing.output)
        self.assertIn("provider=brevo_api", missing_logs)
        self.assertIn("api_key_set=False", missing_logs)
        self.assertNotIn(self.member_email, missing_logs)
        self.assertNotIn(csrf_missing, missing_logs)

        # 3. Brevo HTTP 401 and Timeout invalidate token immediately, return 503, and never leak secrets
        self.app.config["BREVO_API_KEY"] = "xkeysib-web-flow-secret-key"

        class _UnauthResp:
            status_code = 401
            text = '{"message":"Key not found xkeysib-web-flow-secret-key"}'

        csrf_unauth = self._get_forgot_csrf()
        session_cookie = self.client.get_cookie("session")
        session_val = session_cookie.value if session_cookie and session_cookie.value else None
        self.assertTrue(session_val)
        before_docs = list(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].find({}))
        before_ids = {doc["_id"] for doc in before_docs}
        before_active = self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents(
            {"used_at": None, "invalidated_at": None}
        )

        with patch("services.email_service.requests.post", return_value=_UnauthResp()):
            with self.assertLogs("services.email_service", level="WARNING") as cm_401:
                resp_401 = self.client.post(
                    "/community/auth/forgot-password",
                    data={"csrf_token": csrf_unauth, "email": self.member_email},
                )
        self.assertEqual(resp_401.status_code, 503)
        self.assertIn("Unable to send the reset email right now", resp_401.get_data(as_text=True))
        logs_401 = "\n".join(cm_401.output)
        self.assertIn("category=brevo_api_auth_error", logs_401)
        self.assertIn("status=401", logs_401)
        for sensitive in (
            "xkeysib-web-flow-secret-key",
            self.member_email,
            "noreply@smsi-foundation.org",
            csrf_unauth,
            session_val,
        ):
            self.assertNotIn(sensitive, logs_401)

        after_docs = list(self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].find({}))
        new_failed_docs = [doc for doc in after_docs if doc["_id"] not in before_ids]
        self.assertEqual(len(new_failed_docs), 1)
        self.assertIsNotNone(new_failed_docs[0]["invalidated_at"])
        after_active = self.db[COMMUNITY_PASSWORD_RESETS_COLLECTION].count_documents(
            {"used_at": None, "invalidated_at": None}
        )
        self.assertEqual(after_active, before_active)

        csrf_timeout = self._get_forgot_csrf()
        with patch(
            "services.email_service.requests.post",
            side_effect=requests.Timeout("Brevo HTTP timeout"),
        ):
            with self.assertLogs("services.email_service", level="WARNING") as cm_to:
                resp_to = self.client.post(
                    "/community/auth/forgot-password",
                    data={"csrf_token": csrf_timeout, "email": self.member_email},
                )
        self.assertEqual(resp_to.status_code, 503)
        logs_to = "\n".join(cm_to.output)
        self.assertIn("category=http_timeout", logs_to)
        self.assertIn("exc=Timeout", logs_to)
        self.assertNotIn("xkeysib-web-flow-secret-key", logs_to)
        self.assertNotIn(self.member_email, logs_to)


if __name__ == "__main__":
    unittest.main()
