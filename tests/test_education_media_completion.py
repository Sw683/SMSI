"""Automated verification tests for SMSI Education Hub media completion."""

from __future__ import annotations

import json
import os
import struct
import unittest
from unittest.mock import patch

from app import create_app
from data.education_media_catalog import EDUCATION_MEDIA_CATALOG
from db.additional_modules_data import ADDITIONAL_MODULE_ORDER
from db.visual_modules_data import VISUAL_MODULE_ORDER
from services.education_service import clear_education_caches, list_all_published_global_modules

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL_MODULE_SLUGS = ("waste-reduction-fundamentals",) + VISUAL_MODULE_ORDER + ADDITIONAL_MODULE_ORDER


def _read_image_dimensions(file_path: str) -> tuple[int | None, int | None]:
    """Read PNG or JPEG pixel dimensions directly from local binary image headers."""
    with open(file_path, "rb") as handle:
        data = handle.read(65536)
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        idx = 2
        while idx < len(data) - 9:
            if data[idx] != 0xFF:
                break
            marker = data[idx + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                height, width = struct.unpack(">HH", data[idx + 5 : idx + 9])
                return width, height
            if marker in (0xD8, 0xD9):
                idx += 2
            else:
                seg_len = struct.unpack(">H", data[idx + 2 : idx + 4])[0]
                idx += 2 + seg_len
    return None, None


class EducationMediaCompletionTests(unittest.TestCase):
    """Verify real local photographs, step tutorials, verified videos, attribution, and fallbacks."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.testing = True
        cls.client = cls.app.test_client()

    def setUp(self):
        clear_education_caches()

    def test_01_all_11_modules_have_verified_photos_with_exact_files_and_attribution(self):
        self.assertEqual(set(EDUCATION_MEDIA_CATALOG.keys()), set(ALL_MODULE_SLUGS))
        seen_assets: set[str] = set()

        for slug in ALL_MODULE_SLUGS:
            bundle = EDUCATION_MEDIA_CATALOG[slug]
            all_photos = list(bundle["images"]) + list(bundle["tutorial_step_images"].values())
            self.assertGreaterEqual(len(bundle["images"]), 1, msg=f"Missing main photo on {slug}")

            for item in all_photos:
                self.assertEqual(item["media_status"], "verified")
                local_asset = item["local_asset"]
                self.assertTrue(
                    local_asset.startswith(f"/static/images/education/{slug}/"),
                    msg=f"Unexpected path {local_asset} for module {slug}",
                )
                self.assertEqual(item["image_url"], local_asset)
                self.assertNotIn("wikimedia.org", item["image_url"])
                self.assertNotIn(local_asset, seen_assets, msg=f"Duplicate photo asset {local_asset}")
                seen_assets.add(local_asset)

                abs_path = os.path.join(PROJECT_ROOT, local_asset.lstrip("/").replace("/", os.sep))
                self.assertTrue(os.path.isfile(abs_path), msg=f"Missing image file on disk: {abs_path}")
                self.assertGreater(os.path.getsize(abs_path), 10_000, msg=f"File too small: {abs_path}")

                real_w, real_h = _read_image_dimensions(abs_path)
                self.assertEqual((item["width"], item["height"]), (real_w, real_h))

                for field in (
                    "alt_text",
                    "caption",
                    "source_url",
                    "source_name",
                    "author",
                    "license",
                    "attribution_text",
                    "verified_date",
                ):
                    self.assertTrue(str(item.get(field, "")).strip(), msg=f"Empty {field} on {local_asset}")
                self.assertTrue(item["source_url"].startswith("https://commons.wikimedia.org/wiki/File:"))

        self.assertEqual(len(seen_assets), 44)

    def test_02_all_11_modules_have_unique_verified_educational_videos(self):
        seen_urls: set[str] = set()
        for slug in ALL_MODULE_SLUGS:
            videos = EDUCATION_MEDIA_CATALOG[slug]["videos"]
            self.assertGreaterEqual(len(videos), 1, msg=f"Missing video entry on {slug}")
            for vid in videos:
                self.assertEqual(vid["media_status"], "verified")
                self.assertTrue(vid["video_url"].startswith("https://www.youtube.com/watch?v="))
                self.assertTrue(vid["embed_allowed"])
                self.assertTrue(vid["embed_url"].startswith("https://www.youtube-nocookie.com/embed/"))
                self.assertNotIn(vid["video_url"], seen_urls, msg=f"Duplicate video {vid['video_url']}")
                seen_urls.add(vid["video_url"])
                for field in ("title", "source", "duration", "language", "description", "verified_date"):
                    self.assertTrue(str(vid.get(field, "")).strip(), msg=f"Empty {field} on {slug}")

    def test_03_compact_cards_and_all_11_module_pages_render_verified_media_live(self):
        hub_html = self.client.get("/education").get_data(as_text=True)
        home_html = self.client.get("/").get_data(as_text=True)
        for slug in ALL_MODULE_SLUGS[:4]:
            self.assertIn(f"/static/images/education/", home_html)
            self.assertIn(f"/education/{slug}", hub_html)
        self.assertIn("edu-card-img-photo", hub_html)
        self.assertNotIn("upload.wikimedia.org", hub_html)

        for slug in ALL_MODULE_SLUGS:
            resp = self.client.get(f"/education/{slug}")
            self.assertEqual(resp.status_code, 200, msg=f"Failed HTTP GET /education/{slug}")
            html = resp.get_data(as_text=True)
            bundle = EDUCATION_MEDIA_CATALOG[slug]
            first_photo = bundle["images"][0]
            first_video = bundle["videos"][0]

            self.assertIn(first_photo["local_asset"], html)
            self.assertIn(first_photo["source_url"], html)
            self.assertIn(first_photo["license"], html)
            self.assertIn(first_photo["verified_date"], html)
            self.assertNotIn("upload.wikimedia.org", html)

            self.assertIn(first_video["embed_url"], html)
            self.assertIn(first_video["video_url"], html)
            self.assertIn("Watch Video", html)
            self.assertIn('target="_blank"', html)
            self.assertIn('rel="noopener noreferrer"', html)

            # Confirm local asset URL actually returns 200 OK from Flask static serving
            asset_resp = self.client.get(first_photo["local_asset"])
            asset_resp.close()
            self.assertEqual(asset_resp.status_code, 200)

    def test_04_unverified_tutorial_steps_remain_honestly_marked_pending(self):
        for slug in ("plastic-waste-management", "electronic-waste-safety", "industrial-waste"):
            html = self.client.get(f"/education/{slug}").get_data(as_text=True)
            self.assertIn("Step Photo Pending Verification", html)

    def test_05_missing_media_fallback_renders_clean_pending_state(self):
        # Artificial pending module with no catalog match confirms honest fallback works cleanly
        fake_mod = {
            "id": "pending-test",
            "slug": "unverified-test-topic",
            "title": "Unverified Test Topic",
            "category": "general-awareness",
            "language": "en",
            "summary": "Fallback summary.",
            "topic_introduction": "Fallback topic introduction.",
            "universal_principles": ["Universal check"],
            "practical_actions": ["Action check"],
            "safety_notes": [],
            "diagrams": [],
            "images": [
                {
                    "image_url": "",
                    "alt_text": "Future placeholder photograph",
                    "caption": "Pending verification",
                    "source_url": "",
                    "license": "Pending open license",
                    "media_status": "pending_verified_media",
                }
            ],
            "videos": [
                {
                    "video_url": "",
                    "title": "Future educational video",
                    "source": "Pending Source",
                    "duration": "Pending duration",
                    "media_status": "pending_verified_media",
                }
            ],
            "tutorial_steps": [],
            "quiz": [],
            "resources": [],
            "faqs": [],
            "case_studies": [],
        }
        with patch("app.get_visual_module_by_slug", return_value=fake_mod):
            html = self.client.get("/education/unverified-test-topic").get_data(as_text=True)
            self.assertIn("Verified Photo Pending", html)
            self.assertIn("Verified Video Pending", html)

    def test_06_non_embeddable_video_flag_omits_iframe_and_keeps_watch_button(self):
        non_embed_mod = {
            "id": "non-embed-test",
            "slug": "non-embed-test",
            "title": "Non Embed Test",
            "category": "general-awareness",
            "language": "en",
            "summary": "Non-embed summary.",
            "topic_introduction": "Non-embed intro.",
            "universal_principles": ["Principle"],
            "practical_actions": ["Action"],
            "safety_notes": [],
            "diagrams": [],
            "images": [],
            "videos": [
                {
                    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "embed_url": None,
                    "embed_allowed": False,
                    "title": "Direct Link Only Video",
                    "source": "Official Org",
                    "duration": "4 min 00 sec",
                    "language": "en",
                    "description": "Opens safely in new tab without broken embed.",
                    "verified_date": "2026-12-17",
                    "media_status": "verified",
                }
            ],
            "tutorial_steps": [],
            "quiz": [],
            "resources": [],
            "faqs": [],
            "case_studies": [],
        }
        with patch("app.get_visual_module_by_slug", return_value=non_embed_mod):
            html = self.client.get("/education/non-embed-test").get_data(as_text=True)
            self.assertNotIn("<iframe", html)
            self.assertIn('href="https://www.youtube.com/watch?v=dQw4w9WgXcQ"', html)
            self.assertIn("Watch Video", html)

    def test_07_english_hindi_media_labels_css_guardrails_and_zero_regressions(self):
        with open(os.path.join(PROJECT_ROOT, "i18n", "en.json"), encoding="utf-8") as en_f:
            en_data = json.load(en_f)
        with open(os.path.join(PROJECT_ROOT, "i18n", "hi.json"), encoding="utf-8") as hi_f:
            hi_data = json.load(hi_f)
        self.assertEqual(set(en_data["education"].keys()), set(hi_data["education"].keys()))
        for key in (
            "attribution_label",
            "verified_date_label",
            "video_language_label",
            "watch_video_btn",
            "video_opens_new_tab",
        ):
            self.assertIn(key, en_data["education"])
            self.assertIn(key, hi_data["education"])

        hi_html = self.client.get("/education/plastic-waste-management?lang=hi").get_data(as_text=True)
        self.assertIn("वीडियो देखें", hi_html)
        self.assertIn("सत्यापन तिथि:", hi_html)
        self.assertIn("श्रेय:", hi_html)

        with open(os.path.join(PROJECT_ROOT, "static", "css", "styles.css"), encoding="utf-8") as css_f:
            css = css_f.read()
        self.assertEqual(css.count("@media (max-width: 860px)"), 1)
        self.assertIn(".video-watch-btn", css)
        self.assertIn(".edu-video-title-link", css)
        self.assertEqual(self.client.get("/waste-to-business").status_code, 200)
        survey_json_resp = self.client.get("/static/data/survey_v2.json")
        survey_json_resp.close()
        self.assertEqual(survey_json_resp.status_code, 200)
        self.assertEqual(
            self.client.post("/api/survey/responses", json={}).status_code,
            400,
        )

        modules = list_all_published_global_modules(summary_only=True)
        verified_cards = [m for m in modules if m.get("preview_photo")]
        self.assertGreaterEqual(len(verified_cards), 11)


if __name__ == "__main__":
    unittest.main()
