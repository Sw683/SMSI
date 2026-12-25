"""
tests/test_waste_awareness_survey.py - Tests for SMSI Anonymous Waste Awareness Survey.

Covers:
1. Strict anonymous 5-step validation and rejection of PII or extra fields.
2. Google Sheets as the sole survey storage target (zero MongoDB survey collection/writes).
3. Honest HTTP 503 response when Google Sheets credentials are unconfigured.
4. Successful HTTP 201 submission flow when Google Sheets writer acknowledges append.
5. Accessible modal markup, footer reopen trigger, EN/HI translations, cache-busted JS,
   no exposed Google credentials in frontend code, and responsive/CSS compliance.
"""

import base64
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

from app import create_app
from db import schemas as db_schemas
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.schemas import build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from i18n.loader import find_missing_translation_keys, load_language_file
from services.education_service import _hydrate_module
from services.survey_service import (
    GoogleSheetsUnavailableError,
    OPINION_MAX_LENGTH,
    SURVEY_SHEET_HEADERS,
    SURVEY_SHEET_V2_EXTRA_HEADERS,
    SURVEY_SHEET_V2_HEADERS,
    SURVEY_V2_OPINION_FIELDS,
    SURVEY_V2_QUESTION_CHOICES,
    SURVEY_V2_SUPPORTED_LANGUAGES,
    SurveyDuplicateError,
    SurveyValidationError,
    build_google_sheets_row,
    clear_survey_runtime_caches,
    has_google_sheets_credentials,
    load_survey_v2_catalog,
    submit_anonymous_survey,
    validate_survey_payload,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

VALID_SAMPLE_SURVEY = {
    "language": "en",
    "q1_awareness": "good",
    "q2_segregation": "often",
    "q3_disposal": "composting_plus_dropoff",
    "q4_special_waste": "somewhat_confident",
    "q5_circular_habits": "composting_organics",
}

VALID_SAMPLE_SURVEY_V2 = {
    "survey_version": "2.0",
    "language": "hinglish",
    "v2_q1_household_segregation": "always",
    "v2_q2_collection_effectiveness": "moderately_effective",
    "v2_q3_plastic_reduction": "carry_reusables",
    "v2_q4_ewaste_awareness": "somewhat_unsure_location",
    "v2_q5_reuse_recycle_frequency": "weekly_often",
    "opinion_biggest_problem": "Mixed kachra aur irregular pickup timings.",
    "opinion_recommended_improvements": "Alag wet aur dry waste pickup schedule chahiye.",
    "opinion_smsi_suggestions": "Simple home composting video ya diagram add karein.",
}


def _mock_visuals():
    return [
        _hydrate_module(build_global_knowledge_document(VISUAL_MODULES[s]), from_mongodb=True)
        for s in VISUAL_MODULE_ORDER
    ]


def _mock_additional():
    return [
        _hydrate_module(build_global_knowledge_document(ADDITIONAL_MODULES[s]), from_mongodb=False)
        for s in ADDITIONAL_MODULE_ORDER
    ]


class WasteAwarenessSurveyServiceTests(unittest.TestCase):
    """Validates survey schema rules, duplicate prevention, retries, and Google-Sheets-only backend storage."""

    def setUp(self):
        clear_survey_runtime_caches()

    def tearDown(self):
        clear_survey_runtime_caches()

    def test_valid_payload_builds_anonymous_google_sheets_row(self):
        cleaned = validate_survey_payload(VALID_SAMPLE_SURVEY)
        self.assertEqual(cleaned["language"], "en")
        self.assertEqual(cleaned["q1_awareness"], "good")

        row = build_google_sheets_row(cleaned, "2026-12-16T05:30:00Z")
        self.assertEqual(
            row,
            [
                "2026-12-16T05:30:00Z",
                "1.0",
                "en",
                "good",
                "often",
                "composting_plus_dropoff",
                "somewhat_confident",
                "composting_organics",
            ],
        )

    def test_validation_rejects_pii_and_invalid_choices(self):
        for pii_field in ("name", "email", "phone", "address"):
            with self.assertRaises(SurveyValidationError):
                validate_survey_payload({**VALID_SAMPLE_SURVEY, pii_field: "blocked"})

        with self.assertRaises(SurveyValidationError):
            validate_survey_payload({"q1_awareness": "good"})

        with self.assertRaises(SurveyValidationError):
            validate_survey_payload({**VALID_SAMPLE_SURVEY, "q2_segregation": "invalid_choice"})

    def test_no_mongodb_survey_collection_or_schema_exists(self):
        schema_text = Path(db_schemas.__file__).read_text(encoding="utf-8")
        self.assertNotIn("waste_awareness_surveys", schema_text)
        self.assertNotIn("SURVEY_RESPONSES_COLLECTION", schema_text)

    def test_unconfigured_google_sheets_raises_unavailable_instead_of_fake_success(self):
        self.assertFalse(has_google_sheets_credentials({}))
        with self.assertRaises(GoogleSheetsUnavailableError):
            submit_anonymous_survey(VALID_SAMPLE_SURVEY, app_config={})

    def test_configured_writer_receives_anonymous_row(self):
        written_rows = []

        def fake_writer(row):
            written_rows.append(row)
            return {"updatedRows": 1}

        res = submit_anonymous_survey(VALID_SAMPLE_SURVEY, sheets_writer=fake_writer)
        self.assertEqual(res["status"], "submitted")
        self.assertEqual(res["storage"], "google_sheets")
        self.assertTrue(res["anonymous"])
        self.assertEqual(len(written_rows), 1)
        self.assertEqual(written_rows[0][3:], [
            "good",
            "often",
            "composting_plus_dropoff",
            "somewhat_confident",
            "composting_organics",
        ])

    def test_duplicate_submission_id_blocked_and_failed_attempt_allows_retry(self):
        sub_id = "550e8400-e29b-41d4-a716-446655440000"
        calls = 0

        def flaky_then_ok_writer(row):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise GoogleSheetsUnavailableError("Transient timeout", retryable=True)
            return {"updatedRows": 1}

        # 1st attempt fails transiently -> released so user can retry safely
        with self.assertRaises(GoogleSheetsUnavailableError) as err_ctx:
            submit_anonymous_survey(
                {**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
                sheets_writer=flaky_then_ok_writer,
            )
        self.assertTrue(err_ctx.exception.retryable)

        # Retry with same submission_id succeeds and appends 9th column
        ok_res = submit_anonymous_survey(
            {**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
            sheets_writer=flaky_then_ok_writer,
        )
        self.assertEqual(ok_res["status"], "submitted")
        self.assertEqual(calls, 2)

        # Accidental replay / double submission with same submission_id is blocked
        with self.assertRaises(SurveyDuplicateError):
            submit_anonymous_survey(
                {**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
                sheets_writer=flaky_then_ok_writer,
            )
        self.assertEqual(calls, 2)

    def test_rejects_unconfirmed_zero_updated_rows_and_pii_like_submission_id(self):
        with self.assertRaises(SurveyValidationError):
            validate_survey_payload({**VALID_SAMPLE_SURVEY, "submission_id": "user@example.com"})

        with self.assertRaises(GoogleSheetsUnavailableError):
            submit_anonymous_survey(
                VALID_SAMPLE_SURVEY,
                sheets_writer=lambda _row: {"updatedRows": 0},
            )

    def test_google_sheets_api_v4_end_to_end_retries_headers_and_remote_dedupe(self):
        fake_sa = {
            "type": "service_account",
            "client_email": "smsi-test@example-project.iam.gserviceaccount.com",
            "private_key": "-----BEGIN PRIVATE KEY-----\\nMIIEvQIBADANBg==\\n-----END PRIVATE KEY-----\\n",
        }
        app_cfg = {
            "GOOGLE_SHEETS_SPREADSHEET_ID": "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz123456/edit",
            "GOOGLE_SHEETS_SHEET_NAME": "SurveyResponses",
            "GOOGLE_SERVICE_ACCOUNT_JSON": base64.b64encode(
                json.dumps(fake_sa).encode("utf-8")
            ).decode("ascii"),
            "GOOGLE_SHEETS_TIMEOUT_SECONDS": 5.0,
            "GOOGLE_SHEETS_MAX_RETRIES": 2,
        }
        self.assertTrue(has_google_sheets_credentials(app_cfg))

        mock_session = MagicMock()

        def make_resp(status_code, payload):
            resp = MagicMock()
            resp.status_code = status_code
            resp.json.return_value = payload
            return resp

        # Sequence:
        # 1. GET headers A1:I1 -> empty sheet
        # 2. POST headers A1:I1:append -> ok
        # 3. GET remote column I -> no duplicate
        # 4. POST row A:I:append -> transient 503 first, then 200 confirmed on retry
        mock_session.request.side_effect = [
            make_resp(200, {}),
            make_resp(200, {"updates": {"updatedRows": 1}}),
            make_resp(200, {"values": []}),
            make_resp(503, {"error": "temporarily unavailable"}),
            make_resp(200, {"updates": {"updatedRows": 1}}),
        ]

        sub_id = "abcdef0123456789abcdef0123456789"
        with (
            patch(
                "services.survey_service._build_authorized_session",
                return_value=mock_session,
            ),
            patch("services.survey_service.time.sleep") as mock_sleep,
        ):
            res = submit_anonymous_survey(
                {**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
                app_config=app_cfg,
            )

        self.assertEqual(res["status"], "submitted")
        self.assertEqual(res["storage"], "google_sheets")
        mock_sleep.assert_called_once()
        self.assertEqual(mock_session.request.call_count, 5)
        # Verify header write and final row append payloads
        header_call_json = mock_session.request.call_args_list[1].kwargs["json"]
        self.assertEqual(header_call_json["values"][0], list(SURVEY_SHEET_HEADERS))
        row_call_json = mock_session.request.call_args_list[4].kwargs["json"]
        self.assertEqual(row_call_json["values"][0][-1], sub_id)

        # Simulate another Gunicorn worker with fresh memory cache catching remote duplicate in Column I
        clear_survey_runtime_caches()
        mock_session.request.side_effect = [
            make_resp(200, {"values": [list(SURVEY_SHEET_HEADERS)]}),
            make_resp(200, {"values": [[sub_id]]}),
        ]
        with patch(
            "services.survey_service._build_authorized_session",
            return_value=mock_session,
        ):
            with self.assertRaises(SurveyDuplicateError):
                submit_anonymous_survey(
                    {**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
                    app_config=app_cfg,
                )

    def test_google_sheets_permanent_403_and_exhausted_timeout_never_leak_secrets(self):
        secret_email = "secret-sa@private-proj.iam.gserviceaccount.com"
        fake_sa = {
            "type": "service_account",
            "client_email": secret_email,
            "private_key": "-----BEGIN PRIVATE KEY-----\nSECRETKEYCONTENT\n-----END PRIVATE KEY-----\n",
        }
        app_cfg = {
            "GOOGLE_SHEETS_SPREADSHEET_ID": "1AbCdEfGhIjKlMnOpQrStUvWxYz123456",
            "GOOGLE_SHEETS_SHEET_NAME": "SurveyResponses",
            "GOOGLE_SERVICE_ACCOUNT_JSON": json.dumps(fake_sa),
            "GOOGLE_SHEETS_MAX_RETRIES": 1,
        }

        mock_session = MagicMock()
        perm_resp = MagicMock()
        perm_resp.status_code = 403
        perm_resp.json.return_value = {"error": {"message": f"Denied for {secret_email}"}}
        mock_session.request.return_value = perm_resp

        with patch("services.survey_service._build_authorized_session", return_value=mock_session):
            with self.assertRaises(GoogleSheetsUnavailableError) as perm_err:
                submit_anonymous_survey(VALID_SAMPLE_SURVEY, app_config=app_cfg)
        self.assertFalse(perm_err.exception.retryable)
        self.assertNotIn(secret_email, str(perm_err.exception))
        self.assertNotIn("SECRETKEYCONTENT", str(perm_err.exception))

        mock_session.request.side_effect = requests.Timeout("timed out")
        with (
            patch("services.survey_service._build_authorized_session", return_value=mock_session),
            patch("services.survey_service.time.sleep"),
        ):
            with self.assertRaises(GoogleSheetsUnavailableError) as net_err:
                submit_anonymous_survey(VALID_SAMPLE_SURVEY, app_config=app_cfg)
        self.assertTrue(net_err.exception.retryable)

    def test_v2_multilingual_catalog_and_question_schema_parity(self):
        catalog = load_survey_v2_catalog()
        langs = [entry["code"] for entry in catalog["languages"]]
        self.assertEqual(langs, list(SURVEY_V2_SUPPORTED_LANGUAGES))
        self.assertEqual(langs, ["en", "hi", "hinglish"])

        en_bundle = catalog["bundles"]["en"]
        expected_q_ids = list(SURVEY_V2_QUESTION_CHOICES.keys())
        expected_op_ids = list(SURVEY_V2_OPINION_FIELDS)

        for code in ("en", "hi", "hinglish"):
            bundle = catalog["bundles"][code]
            self.assertEqual(find_missing_translation_keys(en_bundle, bundle), [])
            self.assertEqual(find_missing_translation_keys(bundle, en_bundle), [])
            self.assertEqual([q["id"] for q in bundle["questions"]], expected_q_ids)
            for q_obj in bundle["questions"]:
                opt_values = tuple(o["value"] for o in q_obj["options"])
                self.assertEqual(opt_values, SURVEY_V2_QUESTION_CHOICES[q_obj["id"]])
            self.assertEqual(
                [op["id"] for op in bundle["opinion_section"]["fields"]],
                expected_op_ids,
            )

    def test_v2_validation_optional_opinions_char_limits_and_pii_blocks(self):
        # All 3 languages accepted; empty/omitted opinions allowed cleanly
        for lang_code in ("en", "hi", "hinglish"):
            no_opinion_payload = {
                "survey_version": "2.0",
                "language": lang_code,
                "v2_q1_household_segregation": "always",
                "v2_q2_collection_effectiveness": "very_effective",
                "v2_q3_plastic_reduction": "carry_reusables",
                "v2_q4_ewaste_awareness": "yes_clear",
                "v2_q5_reuse_recycle_frequency": "daily_always",
            }
            cleaned = validate_survey_payload(no_opinion_payload)
            self.assertEqual(cleaned["language"], lang_code)
            self.assertEqual(cleaned["opinion_biggest_problem"], "")

            row = build_google_sheets_row(cleaned, "2026-12-16T12:00:00Z")
            self.assertEqual(len(row), 17)
            self.assertEqual(row[1], "2.0")
            self.assertEqual(row[2], lang_code)
            self.assertEqual(row[3:8], ["", "", "", "", ""])
            self.assertEqual(row[9], "always")

        # Reject missing or unsupported V2 language
        with self.assertRaises(SurveyValidationError):
            validate_survey_payload({**VALID_SAMPLE_SURVEY_V2, "language": "es"})

        # Character limit enforced cleanly (> 500 chars)
        with self.assertRaises(SurveyValidationError):
            validate_survey_payload(
                {**VALID_SAMPLE_SURVEY_V2, "opinion_biggest_problem": "a" * (OPINION_MAX_LENGTH + 1)}
            )

        # Reject PII or tracking fields
        for forbidden_key in ("name", "email", "phone", "address", "ip_address", "fingerprint"):
            with self.assertRaises(SurveyValidationError):
                validate_survey_payload({**VALID_SAMPLE_SURVEY_V2, forbidden_key: "blocked"})

    def test_v2_google_sheets_additive_migration_preserves_v1_columns_and_handles_dedupe(self):
        fake_sa = {
            "type": "service_account",
            "client_email": "smsi-v2@example-project.iam.gserviceaccount.com",
            "private_key": "-----BEGIN PRIVATE KEY-----\\nMIIEvQIBADANBg==\\n-----END PRIVATE KEY-----\\n",
        }
        app_cfg = {
            "GOOGLE_SHEETS_SPREADSHEET_ID": "1AbCdEfGhIjKlMnOpQrStUvWxYz123456",
            "GOOGLE_SHEETS_SHEET_NAME": "SurveyResponses",
            "GOOGLE_SERVICE_ACCOUNT_JSON": json.dumps(fake_sa),
            "GOOGLE_SHEETS_MAX_RETRIES": 1,
        }

        mock_session = MagicMock()

        def make_resp(status_code, payload):
            resp = MagicMock()
            resp.status_code = status_code
            resp.json.return_value = payload
            return resp

        # Sequence when upgrading an existing 9-column V1 sheet safely to V2:
        # 1. GET A1:Q1 -> returns existing 9 V1 headers (J1:Q1 empty)
        # 2. PUT J1:Q1 -> writes ONLY J1:Q1 extra V2 headers without overwriting A1:I1 or old rows
        # 3. GET I2:I -> confirms submission_id not recorded yet
        # 4. POST A:Q:append -> confirms 1 row written
        mock_session.request.side_effect = [
            make_resp(200, {"values": [list(SURVEY_SHEET_HEADERS)]}),
            make_resp(200, {"updatedCells": 8}),
            make_resp(200, {"values": [["old-v1-sub-id"]]}),
            make_resp(200, {"updates": {"updatedRows": 1}}),
        ]

        sub_id = "22223333444455556666777788889999"
        with patch(
            "services.survey_service._build_authorized_session",
            return_value=mock_session,
        ):
            res = submit_anonymous_survey(
                {**VALID_SAMPLE_SURVEY_V2, "submission_id": sub_id},
                app_config=app_cfg,
            )

        self.assertEqual(res["status"], "submitted")
        self.assertEqual(res["survey_version"], "2.0")
        self.assertEqual(res["language"], "hinglish")

        put_call = mock_session.request.call_args_list[1]
        self.assertEqual(put_call.kwargs["method"], "PUT")
        self.assertIn("J1%3AQ1", put_call.kwargs["url"])
        self.assertEqual(
            put_call.kwargs["json"]["values"][0],
            list(SURVEY_SHEET_V2_EXTRA_HEADERS),
        )

        append_call = mock_session.request.call_args_list[3]
        appended_row = append_call.kwargs["json"]["values"][0]
        self.assertEqual(len(appended_row), len(SURVEY_SHEET_V2_HEADERS))
        self.assertEqual(appended_row[1], "2.0")
        self.assertEqual(appended_row[2], "hinglish")
        self.assertEqual(appended_row[3:8], ["", "", "", "", ""])
        self.assertEqual(appended_row[8], sub_id)
        self.assertEqual(appended_row[9], "always")
        self.assertEqual(appended_row[14], VALID_SAMPLE_SURVEY_V2["opinion_biggest_problem"])

        # Duplicate attempt blocked immediately without another Google Sheets append
        with self.assertRaises(SurveyDuplicateError):
            submit_anonymous_survey(
                {**VALID_SAMPLE_SURVEY_V2, "submission_id": sub_id},
                app_config=app_cfg,
            )


class WasteAwarenessSurveyWebTests(unittest.TestCase):
    """Validates Flask endpoint, modal HTML, EN/HI parity, footer trigger, and security."""

    def setUp(self):
        clear_survey_runtime_caches()
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        clear_survey_runtime_caches()

    def test_api_returns_503_when_google_sheets_unconfigured_and_400_on_pii(self):
        pii_resp = self.client.post(
            "/api/survey/responses",
            json={**VALID_SAMPLE_SURVEY, "email": "user@example.com"},
        )
        self.assertEqual(pii_resp.status_code, 400)
        self.assertEqual(pii_resp.get_json()["status"], "invalid")
        self.assertEqual(pii_resp.headers.get("Cache-Control"), "no-store")

        unconfigured_resp = self.client.post("/api/survey/responses", json=VALID_SAMPLE_SURVEY)
        self.assertEqual(unconfigured_resp.status_code, 503)
        payload = unconfigured_resp.get_json()
        self.assertEqual(payload["status"], "unavailable")
        self.assertEqual(payload["storage"], "google_sheets")
        self.assertEqual(unconfigured_resp.headers.get("Cache-Control"), "no-store")

    def test_api_returns_201_when_google_sheets_writer_succeeds(self):
        with patch(
            "services.survey_service._default_sheets_append_writer",
            return_value={"updatedRows": 1},
        ) as mock_writer:
            resp = self.client.post("/api/survey/responses", json=VALID_SAMPLE_SURVEY)

        self.assertEqual(resp.status_code, 201)
        data = resp.get_json()
        self.assertEqual(data["status"], "submitted")
        self.assertEqual(data["storage"], "google_sheets")
        self.assertTrue(data["anonymous"])
        mock_writer.assert_called_once()

    def test_api_returns_409_on_duplicate_and_retryable_flag_on_transient_503(self):
        sub_id = "11112222333344445555666677778888"
        with patch(
            "services.survey_service._default_sheets_append_writer",
            side_effect=[
                GoogleSheetsUnavailableError("Transient outage", retryable=True),
                {"updatedRows": 1},
            ],
        ):
            transient_resp = self.client.post(
                "/api/survey/responses",
                json={**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
            )
            self.assertEqual(transient_resp.status_code, 503)
            t_json = transient_resp.get_json()
            self.assertTrue(t_json["retryable"])
            self.assertEqual(t_json["status"], "unavailable")

            ok_resp = self.client.post(
                "/api/survey/responses",
                json={**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
            )
            self.assertEqual(ok_resp.status_code, 201)

            dup_resp = self.client.post(
                "/api/survey/responses",
                json={**VALID_SAMPLE_SURVEY, "submission_id": sub_id},
            )
            self.assertEqual(dup_resp.status_code, 409)
            d_json = dup_resp.get_json()
            self.assertEqual(d_json["status"], "duplicate")
            self.assertTrue(d_json["duplicate"])
            self.assertFalse(d_json["retryable"])

    def test_api_v2_hinglish_submission_retry_duplicate_and_localized_errors(self):
        sub_id = "abcdef0123456789abcdef0123456789"
        with patch(
            "services.survey_service._default_sheets_append_writer",
            side_effect=[
                GoogleSheetsUnavailableError("Busy", retryable=True),
                {"updatedRows": 1},
            ],
        ):
            retry_resp = self.client.post(
                "/api/survey/responses",
                json={**VALID_SAMPLE_SURVEY_V2, "submission_id": sub_id},
            )
            self.assertEqual(retry_resp.status_code, 503)
            r_json = retry_resp.get_json()
            self.assertTrue(r_json["retryable"])
            self.assertIn("Google Sheets", r_json["error"])
            self.assertIn("retry", r_json["error"].lower())

            ok_resp = self.client.post(
                "/api/survey/responses",
                json={**VALID_SAMPLE_SURVEY_V2, "submission_id": sub_id},
            )
            self.assertEqual(ok_resp.status_code, 201)
            ok_json = ok_resp.get_json()
            self.assertEqual(ok_json["survey_version"], "2.0")
            self.assertEqual(ok_json["language"], "hinglish")

            dup_resp = self.client.post(
                "/api/survey/responses",
                json={**VALID_SAMPLE_SURVEY_V2, "submission_id": sub_id},
            )
            self.assertEqual(dup_resp.status_code, 409)
            self.assertIn("Shukriya", dup_resp.get_json()["error"])

    def test_homepage_renders_survey_modal_and_footer_reopen_trigger_in_en_and_hi(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
        ):
            en_resp = self.client.get("/")
            en_html = en_resp.get_data(as_text=True)
            self.assertEqual(en_resp.status_code, 200)

            self.assertIn('id="waste-survey-modal"', en_html)
            self.assertIn('role="dialog"', en_html)
            self.assertIn('aria-modal="true"', en_html)
            self.assertIn('id="open-waste-survey-btn"', en_html)
            self.assertIn("Take Anonymous Survey", en_html)
            self.assertIn("SMSI Waste Awareness &amp; Public Opinion Survey", en_html)
            self.assertIn("Choose Your Survey Language", en_html)
            self.assertIn("Hinglish", en_html)
            self.assertIn("हिन्दी", en_html)
            self.assertIn("Your Opinion Matters", en_html)
            self.assertIn('maxlength="500"', en_html)
            self.assertIn("Review Your Answers Before Submitting", en_html)
            self.assertIn("Anonymous &amp; voluntary", en_html)
            self.assertIn("Skip Survey", en_html)
            self.assertIn("Previous", en_html)
            self.assertIn("Continue", en_html)
            self.assertIn("Submit Survey", en_html)
            self.assertEqual(en_html.count('class="survey-step-fieldset"'), 5)
            # Only deferred main.js + async GA4 loader + inline GA4 config (survey.js remains lazy-loaded; JSON-LD exempt).
            executable_scripts = re.findall(
                r'<script\b(?![^>]*type="application/ld\+json")',
                en_html,
                re.IGNORECASE,
            )
            self.assertEqual(len(executable_scripts), 3)
            self.assertEqual(en_html.count("/static/js/main.js"), 1)
            self.assertNotRegex(en_html, r"<script[^>]+survey\.js")
            # Language selection screen must never pre-check a default language
            lang_step_segment = en_html.split('id="survey-lang-step"')[1].split("</fieldset>")[0]
            self.assertNotIn("checked", lang_step_segment)

            # Verify versioned survey.js and survey_v2.json URLs serve with immutable cache headers
            js_match = re.search(r'data-survey-url="(/static/js/survey\.js\?v=[0-9a-f]{10})"', en_html)
            i18n_match = re.search(r'data-survey-i18n-url="(/static/data/survey_v2\.json\?v=[0-9a-f]{10})"', en_html)
            self.assertIsNotNone(js_match)
            self.assertIsNotNone(i18n_match)
            for versioned_asset in (js_match.group(1), i18n_match.group(1)):
                with self.client.get(versioned_asset) as asset_resp:
                    self.assertEqual(asset_resp.status_code, 200)
                    self.assertEqual(
                        asset_resp.headers.get("Cache-Control"),
                        "public, max-age=31536000, immutable",
                    )

            # Switch site language to Hindi and confirm localized V2 survey markup
            self.client.post("/set-language", data={"lang": "hi", "next": "/"})
            hi_html = self.client.get("/").get_data(as_text=True)
            self.assertIn("गुमनाम सर्वेक्षण में भाग लें", hi_html)
            self.assertIn("SMSI कचरा जागरूकता और जनमत सर्वेक्षण", hi_html)
            self.assertIn("आपकी राय महत्वपूर्ण है", hi_html)
            self.assertIn("गुमनाम और स्वैच्छिक", hi_html)
            self.assertIn("सर्वेक्षण छोड़ें", hi_html)

    def test_en_and_hi_survey_keys_have_full_parity_and_no_frontend_secrets(self):
        en_bundle = load_language_file("en")
        hi_bundle = load_language_file("hi")
        self.assertEqual(find_missing_translation_keys(en_bundle, hi_bundle), [])
        self.assertEqual(find_missing_translation_keys(hi_bundle, en_bundle), [])

        survey_js = (PROJECT_ROOT / "static" / "js" / "survey.js").read_text(encoding="utf-8")
        main_js = (PROJECT_ROOT / "static" / "js" / "main.js").read_text(encoding="utf-8")
        combined_js = survey_js + "\n" + main_js
        self.assertIn("smsi_waste_survey_v2", combined_js)
        self.assertNotIn("navigator.language", combined_js)
        self.assertIn("submission_id", survey_js)
        self.assertIn("generateAnonymousSubmissionId", survey_js)
        self.assertIn("applySurveyLanguage", survey_js)
        self.assertIn("renderReviewSummary", survey_js)
        self.assertIn("bootSmsiClient", main_js)
        # ECMA-402 forbids combining dateStyle/timeStyle with timeZoneName; guard regression.
        self.assertNotIn('dateStyle: "medium"', main_js)
        self.assertNotIn("PRIVATE KEY", combined_js)
        self.assertNotIn("GOOGLE_SERVICE_ACCOUNT", combined_js)
        self.assertNotIn("AIza", combined_js)

        gitignore_text = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("*service-account*.json", gitignore_text)
        self.assertIn("credentials/", gitignore_text)
        req_text = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8")
        self.assertIn("google-auth==", req_text)
        self.assertIn("requests==", req_text)

    def test_community_page_preserves_survey_modal_footer_trigger_and_overlay_stacking(self):
        mock_feed = {"posts": [], "total": 0, "page": 1, "page_size": 12}
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
            patch("routes.community.get_database", return_value=MagicMock()),
            patch("routes.community.list_approved_community_posts", return_value=mock_feed),
        ):
            home_html = self.client.get("/").get_data(as_text=True)
            community_resp = self.client.get("/community")
            community_html = community_resp.get_data(as_text=True)

        self.assertEqual(community_resp.status_code, 200)
        for doc in (home_html, community_html):
            self.assertIn('id="waste-survey-modal"', doc)
            self.assertIn('id="open-waste-survey-btn"', doc)
            self.assertIn("Take Anonymous Survey", doc)
            self.assertIn('role="dialog"', doc)
            self.assertIn('aria-modal="true"', doc)
            # Survey modal must sit outside .app-shell so sticky sidebar/toolbar stacking cannot clip it
            self.assertGreater(doc.index('id="waste-survey-modal"'), doc.index("</footer>"))

        css_text = (PROJECT_ROOT / "static" / "css" / "styles.css").read_text(encoding="utf-8")
        self.assertIn("body.has-survey-open", css_text)
        self.assertIn("overflow: hidden;", css_text)

        survey_css_block = css_text.split(".survey-modal {")[1].split("}", 1)[0]
        sidebar_css_block = css_text.split(".site-sidebar {")[1].split("}", 1)[0]
        mobile_860_css = css_text.split("@media (max-width: 860px)")[1].split("@media (max-width: 768px)")[0]
        mobile_sidebar_block = mobile_860_css.split(".site-sidebar {")[1].split("}", 1)[0]
        mobile_backdrop_block = mobile_860_css.split(".sidebar-backdrop {")[1].split("}", 1)[0]

        def _z(block: str) -> int:
            m = re.search(r"z-index:\s*(\d+);", block)
            self.assertIsNotNone(m, msg=f"Missing z-index in CSS block: {block}")
            return int(m.group(1))

        survey_z = _z(survey_css_block)
        self.assertGreater(survey_z, _z(sidebar_css_block))
        self.assertGreater(survey_z, _z(mobile_sidebar_block))
        self.assertGreater(survey_z, _z(mobile_backdrop_block))
        self.assertIn(".survey-dialog", mobile_860_css)
        self.assertIn(".survey-modal", css_text.split("@media (max-width: 480px)")[1])

    def test_popup_mobile_sidebar_coordination_and_escape_behavior_in_js(self):
        main_js = (PROJECT_ROOT / "static" / "js" / "main.js").read_text(encoding="utf-8")
        survey_js = (PROJECT_ROOT / "static" / "js" / "survey.js").read_text(encoding="utf-8")

        self.assertIn("smsi:survey-opening", main_js)
        self.assertIn("closeDrawerOnSurveyOpen", main_js)
        self.assertIn("smsi:survey-opening", survey_js)
        self.assertIn("_smsiSurveyController", survey_js)
        self.assertIn('document.addEventListener("keydown"', survey_js)

        node_bin = shutil.which("node")
        if not node_bin:
            self.skipTest("Node.js binary not installed; skipping runtime DOM interaction check.")

        js_harness = r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const root = process.cwd();
const surveyModUrl = pathToFileURL(path.join(root, "static", "js", "survey.js")).href;
const mainSource = fs.readFileSync(path.join(root, "static", "js", "main.js"), "utf8");

function makeClassList(initial = []) {
  const set = new Set(initial);
  return {
    add: (...names) => names.forEach((n) => set.add(n)),
    remove: (...names) => names.forEach((n) => set.delete(n)),
    contains: (name) => set.has(name),
    toggle: (name, force) => {
      const next = force === undefined ? !set.has(name) : Boolean(force);
      if (next) set.add(name);
      else set.delete(name);
      return next;
    },
  };
}

function makeElement(id = "", initialClasses = []) {
  const listeners = new Map();
  const attrs = new Map();
  const el = {
    id,
    hidden: false,
    disabled: false,
    checked: false,
    value: "",
    textContent: "",
    dataset: {},
    style: {},
    classList: makeClassList(initialClasses),
    _children: [],
    setAttribute: (k, v) => attrs.set(k, String(v)),
    getAttribute: (k) => (attrs.has(k) ? attrs.get(k) : null),
    addEventListener: (type, fn) => {
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    },
    dispatchEvent: (evt) => {
      evt.target = evt.target || el;
      evt.preventDefault = evt.preventDefault || (() => {});
      for (const fn of listeners.get(evt.type) || []) {
        fn(evt);
      }
    },
    focus: () => {
      doc.activeElement = el;
    },
    reset: () => {},
    querySelector: () => null,
    querySelectorAll: () => [],
    contains: (target) => target === el || el._children.includes(target),
  };
  return el;
}

const docListeners = new Map();
const byId = new Map();
const reg = (id, classes = []) => {
  const el = makeElement(id, classes);
  if (id) byId.set(id, el);
  return el;
};

const bodyEl = reg("doc-body");
bodyEl.dataset = { i18n: "{}" };
const modalEl = reg("waste-survey-modal");
modalEl.hidden = true;
modalEl.dataset = { surveyUrl: surveyModUrl, surveyVersion: "2.0", opinionMax: "500" };
const dialogEl = makeElement("dialog");
const backdropEl = makeElement("backdrop");
const titleEl = reg("survey-modal-title");
const closeBtn = reg("survey-close-btn");
const skipBtn = reg("survey-skip-btn");
const confirmCloseBtn = reg("survey-confirm-close-btn");
const formEl = reg("waste-survey-form");
modalEl._children.push(dialogEl, backdropEl, titleEl, closeBtn, skipBtn, confirmCloseBtn, formEl);
dialogEl._children.push(titleEl, closeBtn, skipBtn, confirmCloseBtn, formEl);
modalEl.querySelector = (sel) => {
  if (sel === ".survey-dialog") return dialogEl;
  if (sel === '[data-survey-backdrop="true"]') return backdropEl;
  return null;
};

const navToggle = reg("nav-toggle");
const primaryNav = reg("primary-nav");
const siteSidebar = reg("site-sidebar");
const sidebarBackdrop = reg("sidebar-backdrop");
sidebarBackdrop.hidden = true;
const openFooterBtn = reg("open-waste-survey-btn");

const doc = {
  readyState: "complete",
  activeElement: bodyEl,
  documentElement: { lang: "en" },
  body: bodyEl,
  getElementById: (id) => byId.get(id) || null,
  querySelectorAll: () => [],
  addEventListener: (type, fn) => {
    if (!docListeners.has(type)) docListeners.set(type, []);
    docListeners.get(type).push(fn);
  },
  dispatchEvent: (evt) => {
    evt.preventDefault = evt.preventDefault || (() => {});
    for (const fn of docListeners.get(evt.type) || []) {
      fn(evt);
    }
  },
};

const store = new Map();
let mobileMode = true;
const win = {
  location: { pathname: "/" },
  matchMedia: () => ({ get matches() { return mobileMode; } }),
  localStorage: {
    getItem: (k) => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => store.set(k, String(v)),
  },
  addEventListener: () => {},
  Event,
};

globalThis.window = win;
globalThis.document = doc;
const surveyMod = await import(surveyModUrl);
globalThis.__mockSurveyMod = surveyMod;
const rewrittenMain = mainSource.replace("import(moduleUrl)", "Promise.resolve(globalThis.__mockSurveyMod)");
new Function(rewrittenMain)();

await new Promise((r) => setTimeout(r, 30));

// 1. First visit auto-opens survey popup cleanly
assert.equal(modalEl.hidden, false, "First visit should auto-open survey popup");
assert.equal(bodyEl.classList.contains("has-survey-open"), true);

// 2. Escape closes survey even when focus sits outside dialogEl (e.g., on backdrop/body)
doc.activeElement = backdropEl;
doc.dispatchEvent({ type: "keydown", key: "Escape" });
assert.equal(modalEl.hidden, true, "Escape must close survey when focus is on backdrop");
assert.equal(bodyEl.classList.contains("has-survey-open"), false);
assert.equal(JSON.parse(store.get("smsi_waste_survey_v2")).status, "dismissed");

// 3. Open mobile drawer, then click footer reopen trigger -> drawer & backdrop close before survey opens
navToggle.dispatchEvent({ type: "click" });
assert.equal(siteSidebar.classList.contains("is-open"), true);
assert.equal(primaryNav.classList.contains("is-open"), true);
assert.equal(sidebarBackdrop.hidden, false);
assert.equal(navToggle.getAttribute("aria-expanded"), "true");

openFooterBtn.dispatchEvent({ type: "click" });
await new Promise((r) => setTimeout(r, 20));
assert.equal(siteSidebar.classList.contains("is-open"), false, "Opening survey must close open mobile sidebar");
assert.equal(primaryNav.classList.contains("is-open"), false);
assert.equal(sidebarBackdrop.hidden, true, "Sidebar backdrop must hide when survey opens");
assert.equal(navToggle.getAttribute("aria-expanded"), "false");
assert.equal(modalEl.hidden, false, "Footer button must reopen survey popup");

// 4. Close via Escape when focus is on document body; ensure desktop sidebar collapse state still toggles cleanly
doc.activeElement = bodyEl;
doc.dispatchEvent({ type: "keydown", key: "Escape" });
assert.equal(modalEl.hidden, true);
assert.equal(bodyEl.classList.contains("has-survey-open"), false);

mobileMode = false;
navToggle.dispatchEvent({ type: "click" });
assert.equal(bodyEl.classList.contains("sidebar-collapsed"), true);
console.log("JS_POPUP_COORDINATION_OK");
"""
        proc = subprocess.run(
            [node_bin, "--input-type=module", "-e", js_harness],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(
            proc.returncode,
            0,
            msg=f"Node runtime popup test failed:\nSTDOUT:{proc.stdout}\nSTDERR:{proc.stderr}",
        )
        self.assertIn("JS_POPUP_COORDINATION_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
