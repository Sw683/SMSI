"""
tests/test_design_system_stage2.py - Tests for Stage 2 Central Design System.

Verifies:
1. All required Scientific Journal CSS custom property tokens exist in styles.css.
2. Accessible text contrast checks meet WCAG AA (>= 4.5:1) against target backgrounds.
3. Reusable scientific content component classes, motion tokens, and
   prefers-reduced-motion support exist without duplicate selectors or page breakage.
4. Versioned static CSS route serves updated styles with immutable Cache-Control.
"""

import re
import unittest
from collections import Counter
from pathlib import Path

from app import create_app

STYLES_PATH = Path(__file__).resolve().parent.parent / "static" / "css" / "styles.css"


def _relative_luminance(hex_color: str) -> float:
    cleaned = hex_color.lstrip("#")
    channels = []
    for idx in (0, 2, 4):
        val = int(cleaned[idx : idx + 2], 16) / 255.0
        channels.append(val / 12.92 if val <= 0.03928 else ((val + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


class Stage2DesignSystemTests(unittest.TestCase):
    """Validates centralized tokens, components, contrast, and motion rules."""

    @classmethod
    def setUpClass(cls):
        cls.css_text = STYLES_PATH.read_text(encoding="utf-8")
        cls.clean_css = re.sub(r"/\*.*?\*/", "", cls.css_text, flags=re.S)

    def test_scientific_journal_color_tokens_exist(self):
        required_tokens = (
            "--color-primary: #145C40;",
            "--color-primary-dark: #103F2D;",
            "--color-secondary-green: #26734F;",
            "--color-soft-green: #EAF4ED;",
            "--color-pale-green: #F3F8F4;",
            "--color-bg: #FFFFFF;",
            "--color-bg-secondary: #F3F6F3;",
            "--color-surface: #FFFFFF;",
            "--color-text: #17251D;",
            "--color-text-secondary: #52665B;",
            "--color-text-muted: #5A6860;",
            "--color-border: #D7E5DC;",
            "--color-info: #245E8A;",
            "--color-caution: #A66A18;",
            "--color-caution-text: #8A5610;",
            "--color-error: #A83232;",
        )
        for token_line in required_tokens:
            self.assertIn(token_line, self.css_text)

    def test_wcag_aa_contrast_on_text_palette(self):
        text_colors = ("#17251D", "#52665B", "#5A6860", "#145C40", "#103F2D", "#245E8A", "#8A5610", "#A83232")
        surfaces = ("#FFFFFF", "#F3F6F3", "#EAF4ED", "#F3F8F4")
        for fg in text_colors:
            for bg in surfaces:
                self.assertGreaterEqual(
                    _contrast_ratio(fg, bg),
                    4.5,
                    msg=f"WCAG AA failed for {fg} on {bg}",
                )

    def test_reusable_scientific_components_and_typography_rules_defined(self):
        self.assertIn("Inter", self.css_text)
        self.assertIn("Noto Sans Devanagari", self.css_text)
        expected_selectors = (
            ".journal-heading",
            ".journal-subheading",
            ".article-container",
            ".reading-measure",
            ".sci-definition-box",
            ".sci-info-box",
            ".sci-stats-grid",
            ".sci-stat-card",
            ".sci-warning-box",
            ".sci-solution-box",
            ".sci-diagram",
            ".sci-references",
            ".table-responsive",
            ".sci-table",
            ".sci-findings",
            ".sci-term-highlight",
            ".error-card",
            ".mb-md",
            ".motion-reveal",
            ".card-interactive",
            "@media (prefers-reduced-motion: reduce)",
        )
        for selector in expected_selectors:
            self.assertIn(selector, self.css_text, msg=f"Missing selector: {selector}")

    def test_no_duplicate_media_blocks_and_reduced_importance_hacks(self):
        self.assertEqual(self.clean_css.count("@media (max-width: 860px)"), 1)
        # Strip @media blocks cleanly to verify zero duplicate top-level rules
        # and zero !important hacks outside @media (prefers-reduced-motion: reduce).
        top_level_only = re.sub(r"@media[^{]+\{(?:[^{}]|\{[^{}]*\})*\}", "", self.clean_css, flags=re.S)
        self.assertEqual(top_level_only.count("!important"), 0)
        self.assertEqual(self.clean_css.count("!important"), 3)
        top_blocks = [b.strip() for b in re.findall(r"([^{}]+)\{", top_level_only)]
        dupes = [k for k, v in Counter(top_blocks).items() if v > 1]
        self.assertEqual(dupes, [], msg=f"Unexpected duplicate top-level CSS blocks: {dupes}")

    def test_static_css_endpoint_serves_updated_styles_with_versioned_cache_headers(self):
        app = create_app()
        app.config["TESTING"] = True
        client = app.test_client()

        with app.test_request_context("/"):
            versioned_css = app.jinja_env.globals["static_asset_url"]("css/styles.css")

        self.assertRegex(versioned_css, r"^/static/css/styles\.css\?v=[0-9a-f]{10}$")
        with client.get(versioned_css) as resp:
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.headers.get("Cache-Control"), "public, max-age=31536000, immutable")
            self.assertIn("--color-primary: #145C40;", resp.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
