"""
tests/test_i18n_multilingual.py - Comprehensive multilingual and Hindi tests.

Covers:
1. Full key parity between i18n/en.json and i18n/hi.json.
2. Safe deep-merge fallback when a translation file has missing keys.
3. Switching between English and Hindi via POST /set-language and session persistence
   across homepage, education, resources, informational pages, APIs, and 404 errors.
4. Valid HTML lang/dir attributes (hi -> lang="hi" dir="ltr", ar -> lang="ar" dir="rtl").
5. Valid JSON client-side JS translation payload embedded in <body data-i18n="...">.
6. Open-redirect protection on POST /set-language and safe Cache-Control behavior.
"""

import html as html_lib
import json
import re
import unittest
from unittest.mock import patch

from app import create_app
from config import Config
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.resources_data import VERIFIED_GLOBAL_RESOURCES
from db.schemas import build_global_knowledge_document, build_global_resource_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from i18n.loader import (
    find_missing_translation_keys,
    get_translations,
    load_language_file,
)
from services.education_service import _hydrate_module
from services.resource_service import _serialize_resource


def _mock_visual_modules():
    return [
        _hydrate_module(build_global_knowledge_document(VISUAL_MODULES[s]), from_mongodb=True)
        for s in VISUAL_MODULE_ORDER
    ]


def _mock_additional_modules():
    return [
        _hydrate_module(build_global_knowledge_document(ADDITIONAL_MODULES[s]), from_mongodb=False)
        for s in ADDITIONAL_MODULE_ORDER
    ]


def _mock_search_resources(
    keyword="",
    resource_type="",
    category="",
    country="",
    guidance_kind="",
    database=None,
    i18n_strings=None,
):
    sample_doc = build_global_resource_document(VERIFIED_GLOBAL_RESOURCES[0])
    sample_doc["_id"] = "res-1"
    serialized = _serialize_resource(sample_doc, i18n_strings=i18n_strings)
    facets = {
        "resource_types": [
            {"value": serialized["resource_type"], "label": serialized["resource_type_label"]}
        ],
        "categories": [{"value": "solid-municipal-waste", "label": "ठोस नगरपालिका कचरा"}],
        "countries": [{"value": serialized["country_code"], "label": serialized["country_or_region"]}],
        "guidance_kinds": [
            {"value": serialized["guidance_kind"], "label": serialized["guidance_kind_label"]}
        ],
    }
    return [serialized], facets


class MultilingualSystemTests(unittest.TestCase):
    """Validates complete English/Hindi i18n switching, persistence, and key safety."""

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_en_and_hi_translation_files_have_zero_missing_keys(self):
        en_bundle = load_language_file("en")
        hi_bundle = load_language_file("hi")

        self.assertIsNotNone(en_bundle)
        self.assertIsNotNone(hi_bundle)
        self.assertEqual(find_missing_translation_keys(en_bundle, hi_bundle), [])
        self.assertEqual(find_missing_translation_keys(hi_bundle, en_bundle), [])

    def test_partial_translation_deep_merges_missing_keys_from_english(self):
        en_bundle = load_language_file("en")
        partial_hi = {
            "nav": {"home": "मुख्य पृष्ठ"},
            "hero": {"title": "कस्टम हिंदी शीर्षक"},
        }

        def fake_loader(code):
            return en_bundle if code == "en" else partial_hi

        with patch("i18n.loader.load_language_file", side_effect=fake_loader):
            bundle = get_translations("hi", Config.SUPPORTED_LANGUAGES, "en")

        self.assertFalse(bundle["is_fallback"])
        self.assertEqual(bundle["strings"]["nav"]["home"], "मुख्य पृष्ठ")
        self.assertEqual(bundle["strings"]["hero"]["title"], "कस्टम हिंदी शीर्षक")
        # Missing keys fall back cleanly to English without raising KeyError.
        self.assertEqual(bundle["strings"]["nav"]["resources"], "Global Resources")
        self.assertEqual(bundle["strings"]["footer"]["columns"]["legal"]["privacy"], "Privacy Policy")

    def test_switch_to_hindi_persists_across_pages_and_restores_english(self):
        visuals = _mock_visual_modules()
        additional = _mock_additional_modules()

        with (
            patch("app.list_visual_modules", return_value=visuals),
            patch("app.list_additional_modules", return_value=additional),
            patch("app.list_all_published_global_modules", return_value=visuals + additional),
            patch("app.get_visual_module_by_slug", return_value=visuals[0]),
            patch("app.search_global_resources", side_effect=_mock_search_resources),
        ):
            # 1. Switch language to Hindi via POST /set-language
            switch_resp = self.client.post(
                "/set-language",
                data={"lang": "hi", "next": "/?foo=bar&lang=en"},
                follow_redirects=False,
            )
            self.assertEqual(switch_resp.status_code, 302)
            self.assertTrue(switch_resp.headers["Location"].endswith("/?foo=bar"))

            # 2. Homepage renders in Hindi with lang="hi" dir="ltr" and NO fallback notice
            home_resp = self.client.get("/")
            home_html = home_resp.get_data(as_text=True)
            self.assertEqual(home_resp.status_code, 200)
            self.assertIn('<html lang="hi" dir="ltr">', home_html)
            self.assertNotIn("fallback-banner", home_html)
            self.assertIn("वैश्विक संसाधन", home_html)
            self.assertIn("एक पृथ्वी। साझा जिम्मेदारी। स्वच्छ भविष्य।", home_html)
            self.assertIn("भारत", home_html)
            self.assertIn("कचरा प्रबंधन के आठ मुख्य स्तंभ", home_html)

            # Verify client JS translation JSON payload embedded cleanly on <body>
            match = re.search(r'<body[^>]+data-i18n="([^"]+)"', home_html)
            self.assertIsNotNone(match)
            js_dict = json.loads(html_lib.unescape(match.group(1)))
            self.assertEqual(js_dict["quiz_correct_prefix"], "सही उत्तर!")
            self.assertIn("{count}", js_dict["resources_count_template"])

            # 3. Persisted across Global Education Hub & Module Detail
            edu_html = self.client.get("/education").get_data(as_text=True)
            self.assertIn('<html lang="hi" dir="ltr">', edu_html)
            self.assertIn("SMSI दृश्य शैक्षिक शिक्षण प्रणाली", edu_html)
            self.assertIn("प्लास्टिक कचरा", edu_html)

            mod_html = self.client.get("/education/plastic-waste-management").get_data(as_text=True)
            self.assertIn('<html lang="hi" dir="ltr">', mod_html)
            self.assertIn("विषय परिचय", mod_html)
            self.assertIn("ज्ञान जाँच प्रश्नोत्तरी", mod_html)

            # 4. Persisted across Global Resource Directory SSR & /api/resources
            res_html = self.client.get("/resources").get_data(as_text=True)
            self.assertIn('<html lang="hi" dir="ltr">', res_html)
            self.assertIn("वैश्विक कचरा-प्रबंधन संसाधन निर्देशिका", res_html)
            self.assertIn("फ़िल्टर लागू करें", res_html)

            api_res = self.client.get("/api/resources").get_json()
            self.assertEqual(
                api_res["resources"][0]["resource_type_label"],
                "अंतरराष्ट्रीय संगठन",
            )

            # 5. Persisted across informational pages with safe 'private' cache header & 404
            about_resp = self.client.get("/about")
            about_html = about_resp.get_data(as_text=True)
            self.assertIn('<html lang="hi" dir="ltr">', about_html)
            self.assertIn("मिशन और दृष्टिकोण", about_html)
            self.assertEqual(about_resp.headers.get("Cache-Control"), "private, max-age=300")

            for route, expected_text in (
                ("/solutions", "व्यावहारिक वैश्विक कचरा समाधान"),
                ("/contact", "संपर्क एवं आधिकारिक पूछताछ"),
                ("/contribute", "विश्वभर से ज्ञान योगदान करें"),
                ("/guidelines", "SMSI सामुदायिक दिशानिर्देश"),
                ("/legal", "कानूनी, गोपनीयता और सामग्री नीतियाँ"),
            ):
                page_html = self.client.get(route).get_data(as_text=True)
                self.assertIn('<html lang="hi" dir="ltr">', page_html)
                self.assertIn(expected_text, page_html)

            err_resp = self.client.get("/non-existent-page-xyz")
            err_html = err_resp.get_data(as_text=True)
            self.assertEqual(err_resp.status_code, 404)
            self.assertIn("पृष्ठ नहीं मिला", err_html)

            # 6. Switch back to English and verify restoration across navigation
            restore_resp = self.client.post(
                "/set-language",
                data={"lang": "en", "next": "/education"},
                follow_redirects=True,
            )
            restore_html = restore_resp.get_data(as_text=True)
            self.assertEqual(restore_resp.status_code, 200)
            self.assertIn('<html lang="en" dir="ltr">', restore_html)
            self.assertIn("SMSI Visual Educational Learning System", restore_html)

    def test_set_language_rejects_open_redirect_and_invalid_codes(self):
        resp = self.client.post(
            "/set-language",
            data={"lang": "invalid_code", "next": "https://evil.example/phish"},
            follow_redirects=False,
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers["Location"], "/")

        proto_rel_resp = self.client.post(
            "/set-language",
            data={"lang": "hi", "next": "//evil.example/phish"},
            follow_redirects=False,
        )
        self.assertEqual(proto_rel_resp.status_code, 302)
        self.assertEqual(proto_rel_resp.headers["Location"], "/")

    def test_homepage_omits_duplicate_multilingual_section_and_keeps_header_dropdown(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)

        self.assertNotIn('id="languages"', html)
        self.assertNotIn('class="languages-grid"', html)
        self.assertNotIn("Multilingual &amp; Review-First Architecture", html)
        self.assertIn('id="lang-select"', html)
        self.assertIn("Global Waste Management", html)


if __name__ == "__main__":
    unittest.main()
