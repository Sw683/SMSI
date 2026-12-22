"""Tests for official SMSI logo branding, responsive CSS rules, and favicons."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from app import create_app
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.schemas import build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from services.education_service import _hydrate_module

REPO_ROOT = Path(__file__).resolve().parents[1]
STATIC_IMAGES = REPO_ROOT / "static" / "images"
STYLES_PATH = REPO_ROOT / "static" / "css" / "styles.css"
EXPECTED_ALT = "SMSI - Smart Waste Management &amp; Sustainability Initiative"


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


class BrandingLogoAndFaviconTests(unittest.TestCase):
    """Validates smsi-logo.webp, extracted symbol favicon assets, templates, and CSS."""

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_logo_and_favicon_assets_exist_with_intact_rgba_and_dark_green_details(self):
        logo_path = STATIC_IMAGES / "smsi-logo.webp"
        sym_path = STATIC_IMAGES / "smsi-symbol.webp"
        fav_ico = STATIC_IMAGES / "favicon.ico"
        fav_32 = STATIC_IMAGES / "favicon-32x32.png"
        fav_16 = STATIC_IMAGES / "favicon-16x16.png"
        apple_icon = STATIC_IMAGES / "apple-touch-icon.png"

        for asset in (logo_path, sym_path, fav_ico, fav_32, fav_16, apple_icon):
            self.assertTrue(asset.is_file(), msg=f"Missing branding asset: {asset.name}")
            self.assertGreater(asset.stat().st_size, 100)

        with Image.open(logo_path) as logo_im:
            self.assertEqual(logo_im.format, "WEBP")
            self.assertEqual(logo_im.mode, "RGBA")
            w, h = logo_im.size
            # Preserve transparent backdrop and non-corrupted dark forest-green details.
            self.assertEqual(logo_im.getpixel((0, 0))[3], 0)
            self.assertEqual(logo_im.getpixel((w - 1, h - 1))[3], 0)
            # Sample pixels across middle band containing "SMSi" wordmark & emblem
            dark_green_hits = 0
            for y in range(int(h * 0.2), int(h * 0.8), 6):
                for x in range(int(w * 0.1), int(w * 0.9), 6):
                    r, g, b, a = logo_im.getpixel((x, y))
                    if a > 200 and g > r and g > b and r < 40 and g > 20:
                        dark_green_hits += 1
            self.assertGreater(dark_green_hits, 25, msg="Dark forest-green logo details missing")

        with Image.open(sym_path) as sym_im:
            self.assertEqual(sym_im.format, "WEBP")
            self.assertEqual(sym_im.mode, "RGBA")
            self.assertEqual(sym_im.size[0], sym_im.size[1])
            self.assertEqual(sym_im.getpixel((0, 0))[3], 0)

        with Image.open(fav_ico) as ico_im:
            self.assertEqual(ico_im.format, "ICO")
            self.assertGreaterEqual(len(getattr(ico_im, "ico").sizes()), 2)

        with Image.open(fav_32) as png32:
            self.assertEqual((png32.format, png32.mode, png32.size), ("PNG", "RGBA", (32, 32)))

        with Image.open(apple_icon) as apple_im:
            self.assertEqual((apple_im.format, apple_im.mode, apple_im.size), ("PNG", "RGB", (180, 180)))

    def test_navbar_footer_and_favicon_render_on_public_pages(self):
        with (
            patch("app.list_visual_modules", return_value=_mock_visuals()),
            patch("app.list_additional_modules", return_value=_mock_additional()),
            patch("app.list_all_published_global_modules", return_value=_mock_visuals() + _mock_additional()),
            patch("app.search_global_resources", return_value=([], {"resource_types": [], "categories": [], "countries": [], "guidance_kinds": []})),
            patch("routes.community.get_database", return_value=object()),
            patch(
                "routes.community.list_approved_community_posts",
                return_value={"posts": [], "total": 0, "page": 1, "page_size": 12},
            ),
        ):
            for route in ("/", "/education", "/resources", "/community", "/about", "/solutions", "/contact"):
                resp = self.client.get(route)
                self.assertEqual(resp.status_code, 200, msg=f"Route failed: {route}")
                html = resp.get_data(as_text=True)

                # Favicons present in <head>
                self.assertIn("images/favicon.ico", html)
                self.assertIn("images/favicon-32x32.png", html)
                self.assertIn("images/favicon-16x16.png", html)
                self.assertIn("images/apple-touch-icon.png", html)

                # Navbar sidebar full logo + collapsed symbol + mobile toolbar logo + footer logo
                self.assertGreaterEqual(html.count("images/smsi-logo.webp"), 3, msg=f"Missing nav/footer logo on {route}")
                self.assertIn("images/smsi-symbol.webp", html)
                self.assertGreaterEqual(html.count(f'alt="{EXPECTED_ALT}"'), 3)

        # Verify served asset endpoints return 200 with immutable caching
        with self.app.test_request_context("/"):
            for asset_rel in ("images/smsi-logo.webp", "images/smsi-symbol.webp", "images/favicon.ico", "images/favicon-32x32.png"):
                url = self.app.jinja_env.globals["static_asset_url"](asset_rel)
                with self.client.get(url) as asset_resp:
                    self.assertEqual(asset_resp.status_code, 200)
                    self.assertEqual(asset_resp.headers.get("Cache-Control"), "public, max-age=31536000, immutable")

    def test_login_register_and_forgot_password_render_official_logo(self):
        for route in ("/community/auth/login", "/community/auth/register", "/community/auth/forgot-password"):
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, msg=f"Auth route failed: {route}")
            html = resp.get_data(as_text=True)
            auth_card = html.split('class="card community-auth-card"')[1].split("</section>")[0]
            self.assertIn("auth-brand-lockup", auth_card)
            self.assertIn("images/smsi-logo.webp", auth_card)
            self.assertIn(f'alt="{EXPECTED_ALT}"', auth_card)

    def test_css_object_fit_contain_and_responsive_logo_rules(self):
        css = STYLES_PATH.read_text(encoding="utf-8")
        self.assertIn("object-fit: contain;", css)
        for cls in (
            ".brand-logo",
            ".brand-logo-full",
            ".brand-logo-compact",
            ".toolbar-logo-img",
            ".footer-logo-img",
            ".auth-logo-img",
        ):
            self.assertIn(cls, css)
        self.assertIn("object-fit: contain;", css.split(".brand-logo {")[1].split("}")[0])


if __name__ == "__main__":
    unittest.main()
