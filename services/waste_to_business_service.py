"""
services/waste_to_business_service.py - Knowledge catalog, search, validation,
and educational calculation logic for SMSI's "Waste to Business" section.

Design notes:
1. Content stays in clean structured Python modules under data/ so every detail
   is bilingual (EN + HI), version-controlled, and does not touch MongoDB
   schemas prematurely.
2. Zero invented prices, profit guarantees, market sizes, or fake external media.
3. All calculator outputs depend strictly on user-supplied values and carry an
   explicit educational-estimate flag.
"""

from __future__ import annotations

import math
from typing import Any

from data.wtb_catalog import (
    ALLOWED_DIFFICULTIES,
    ALLOWED_INVESTMENTS,
    VERIFIED_DATE,
    WTB_CATEGORIES,
)
from data.wtb_opportunities_bio import WTB_OPPORTUNITIES_BIO
from data.wtb_opportunities_dry import WTB_OPPORTUNITIES_DRY

ALL_WTB_OPPORTUNITIES: tuple[dict[str, Any], ...] = tuple(
    list(WTB_OPPORTUNITIES_BIO) + list(WTB_OPPORTUNITIES_DRY)
)

_CATEGORY_ORDER = {cat["id"]: cat["order"] for cat in WTB_CATEGORIES}
_CATEGORY_MAP = {cat["id"]: cat for cat in WTB_CATEGORIES}
_OPPORTUNITY_MAP = {opp["id"]: opp for opp in ALL_WTB_OPPORTUNITIES}

REQUIRED_EN_SECTIONS = (
    "title",
    "short_description",
    "overview",
    "materials_required",
    "products_services",
    "skills_required",
    "tools_equipment",
    "safe_process",
    "business_model",
    "estimated_investment",
    "revenue_and_expense",
    "potential_customers",
    "environmental_benefits",
    "faqs",
    "safety_and_regulations",
)


def _pick_lang(lang: str | None) -> str:
    """Normalize language choice to supported SMSI catalog languages ('en' or 'hi')."""
    if (lang or "").strip().lower() == "hi":
        return "hi"
    return "en"


def _localize_image(img: dict[str, Any], lang: str) -> dict[str, Any]:
    """Return a JSON-safe image descriptor with localized alt text and caption."""
    alt_map = img.get("alt") or {}
    cap_map = img.get("caption") or {}
    return {
        "path": img.get("path", ""),
        "width": int(img.get("width", 480)),
        "height": int(img.get("height", 280)),
        "license": img.get("license", "CC BY 4.0 (SMSI)"),
        "alt": alt_map.get(lang) or alt_map.get("en", ""),
        "caption": cap_map.get(lang) or cap_map.get("en", ""),
    }


def _localize_youtube(video: dict[str, Any], lang: str) -> dict[str, Any]:
    """Return a curated verified YouTube reference entry localized for UI rendering."""
    summary_map = video.get("summary") or {}
    return {
        "url": video.get("url", ""),
        "title": video.get("title", ""),
        "channel": video.get("channel", ""),
        "language": video.get("language", ""),
        "verified_date": video.get("verified_date", VERIFIED_DATE),
        "summary": summary_map.get(lang) or summary_map.get("en", ""),
    }


def _localize_reference(ref: dict[str, Any], lang: str) -> dict[str, Any]:
    """Return a verified external official reference entry."""
    title_map = ref.get("title") or {}
    return {
        "organization": ref.get("organization", ""),
        "url": ref.get("url", ""),
        "title": title_map.get(lang) or title_map.get("en", ""),
        "verified_date": VERIFIED_DATE,
    }


def _count_category_opportunities() -> dict[str, int]:
    """Count opportunities belonging to each waste category."""
    counts: dict[str, int] = {cat_id: 0 for cat_id in _CATEGORY_MAP}
    for opp in ALL_WTB_OPPORTUNITIES:
        cat_id = opp.get("category", "")
        counts[cat_id] = counts.get(cat_id, 0) + 1
    return counts


def list_wtb_categories(lang: str = "en") -> list[dict[str, Any]]:
    """Return all 7 Waste to Business categories localized cleanly and sorted by order."""
    code = _pick_lang(lang)
    counts = _count_category_opportunities()
    categories: list[dict[str, Any]] = []

    for raw in sorted(WTB_CATEGORIES, key=lambda c: c.get("order", 99)):
        loc = raw.get(code) or raw["en"]
        categories.append(
            {
                "id": raw["id"],
                "order": raw["order"],
                "restricted_education_only": bool(raw.get("restricted_education_only")),
                "opportunity_count": counts.get(raw["id"], 0),
                "image": _localize_image(raw["image"], code),
                "title": loc["title"],
                "intro": loc["intro"],
                "examples": list(loc.get("examples", [])),
                "opportunities_overview": list(loc.get("opportunities_overview", [])),
                "products_services": list(loc.get("products_services", [])),
                "environmental_benefits": list(loc.get("environmental_benefits", [])),
            }
        )

    return categories


def _format_opportunity_card(raw_opp: dict[str, Any], lang: str) -> dict[str, Any]:
    """Project compact fields needed for opportunity cards and search results."""
    code = _pick_lang(lang)
    loc = raw_opp.get(code) or raw_opp["en"]
    raw_cat = _CATEGORY_MAP.get(raw_opp["category"], {})
    cat_loc = (raw_cat.get(code) or raw_cat.get("en") or {}) if raw_cat else {}

    return {
        "id": raw_opp["id"],
        "category": raw_opp["category"],
        "category_title": cat_loc.get("title", raw_opp["category"]),
        "difficulty": raw_opp["difficulty"],
        "investment": raw_opp["investment"],
        "restricted_education_only": bool(raw_opp.get("restricted_education_only")),
        "last_verified_date": raw_opp.get("last_verified_date", VERIFIED_DATE),
        "main_image": _localize_image(raw_opp["main_image"], code),
        "title": loc["title"],
        "short_description": loc["short_description"],
        "tutorial_count": len(raw_opp.get("youtube_tutorials", [])),
        "reference_count": len(raw_opp.get("references", [])),
    }


def _format_opportunity_detail(raw_opp: dict[str, Any], lang: str) -> dict[str, Any]:
    """Build the full 16-section Waste to Business detail payload in the requested language."""
    code = _pick_lang(lang)
    loc = raw_opp.get(code) or raw_opp["en"]
    raw_cat = _CATEGORY_MAP[raw_opp["category"]]
    cat_loc = raw_cat.get(code) or raw_cat["en"]

    return {
        "id": raw_opp["id"],
        "category": raw_opp["category"],
        "category_title": cat_loc["title"],
        "category_overview": {
            "intro": cat_loc["intro"],
            "examples": list(cat_loc.get("examples", [])),
            "opportunities_overview": list(cat_loc.get("opportunities_overview", [])),
            "environmental_benefits": list(cat_loc.get("environmental_benefits", [])),
        },
        "difficulty": raw_opp["difficulty"],
        "investment": raw_opp["investment"],
        "restricted_education_only": bool(raw_opp.get("restricted_education_only")),
        "last_verified_date": raw_opp.get("last_verified_date", VERIFIED_DATE),
        "main_image": _localize_image(raw_opp["main_image"], code),
        "supporting_images": [
            _localize_image(img, code) for img in raw_opp.get("supporting_images", [])
        ],
        "title": loc["title"],
        "short_description": loc["short_description"],
        "overview": loc["overview"],
        "materials_required": loc["materials_required"],
        "products_services": loc["products_services"],
        "skills_required": loc["skills_required"],
        "tools_equipment": loc["tools_equipment"],
        "safe_process": loc["safe_process"],
        "business_model": loc["business_model"],
        "estimated_investment": loc["estimated_investment"],
        "revenue_and_expense": loc["revenue_and_expense"],
        "potential_customers": loc["potential_customers"],
        "environmental_benefits": loc["environmental_benefits"],
        "youtube_tutorials": [
            _localize_youtube(v, code) for v in raw_opp.get("youtube_tutorials", [])
        ],
        "references": [
            _localize_reference(r, code) for r in raw_opp.get("references", [])
        ],
        "faqs": list(loc.get("faqs", [])),
        "safety_and_regulations": loc["safety_and_regulations"],
    }


def _matches_keyword(raw_opp: dict[str, Any], needle: str, code: str) -> bool:
    """Case-insensitive search across localized title, description, products, and materials."""
    if not needle:
        return True

    searchable_parts: list[str] = [raw_opp["id"], raw_opp["category"]]
    for lang_key in ({code, "en"}):
        block = raw_opp.get(lang_key) or {}
        searchable_parts.append(block.get("title", ""))
        searchable_parts.append(block.get("short_description", ""))
        searchable_parts.extend((block.get("products_services") or {}).get("points", []))
        searchable_parts.extend((block.get("materials_required") or {}).get("points", []))

    haystack = " ".join(searchable_parts).lower()
    return needle in haystack


def search_wtb_opportunities(
    keyword: str = "",
    category: str = "",
    difficulty: str = "",
    investment: str = "",
    lang: str = "en",
) -> list[dict[str, Any]]:
    """
    Search and filter Waste to Business opportunities by keyword, category,
    difficulty level, and investment tier. Sorted deterministically by category order.
    """
    code = _pick_lang(lang)
    needle = (keyword or "").strip().lower()
    cat_filter = (category or "").strip().lower()
    diff_filter = (difficulty or "").strip().lower()
    inv_filter = (investment or "").strip().lower()

    results: list[dict[str, Any]] = []
    sorted_raw = sorted(
        ALL_WTB_OPPORTUNITIES,
        key=lambda o: (_CATEGORY_ORDER.get(o["category"], 99), o["id"]),
    )

    for raw_opp in sorted_raw:
        if cat_filter and raw_opp["category"].lower() != cat_filter:
            continue
        if diff_filter and raw_opp["difficulty"].lower() != diff_filter:
            continue
        if inv_filter and raw_opp["investment"].lower() != inv_filter:
            continue
        if not _matches_keyword(raw_opp, needle, code):
            continue
        results.append(_format_opportunity_card(raw_opp, code))

    return results


def get_wtb_opportunity_by_id(opp_id: str, lang: str = "en") -> dict[str, Any] | None:
    """Return full localized opportunity details by unique ID, or None if not found."""
    clean_id = (opp_id or "").strip().lower()
    raw_opp = _OPPORTUNITY_MAP.get(clean_id)
    if not raw_opp:
        return None
    return _format_opportunity_detail(raw_opp, lang)


def get_wtb_facets(lang: str = "en") -> dict[str, Any]:
    """Return filter options (categories, difficulties, investment tiers) for UI & APIs."""
    code = _pick_lang(lang)
    categories = [
        {
            "id": cat["id"],
            "title": (cat.get(code) or cat["en"])["title"],
        }
        for cat in sorted(WTB_CATEGORIES, key=lambda c: c.get("order", 99))
    ]
    return {
        "categories": categories,
        "difficulties": list(ALLOWED_DIFFICULTIES),
        "investments": list(ALLOWED_INVESTMENTS),
    }


def _parse_finite_number(value: Any, field_name: str) -> tuple[float | None, str | None]:
    """Parse an input value into a finite float, returning (number, error_key)."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None, f"missing:{field_name}"
    if isinstance(value, bool):
        return None, f"invalid:{field_name}"
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None, f"invalid:{field_name}"
    if not math.isfinite(parsed):
        return None, f"invalid:{field_name}"
    return parsed, None


def calculate_business_estimate(
    *,
    material_quantity: Any = None,
    material_cost: Any = None,
    other_expenses: Any = None,
    packaging_transport: Any = None,
    num_products: Any = None,
    selling_price: Any = None,
) -> dict[str, Any]:
    """
    Compute educational batch cost, revenue, profit/loss, and cost per product
    strictly from user-entered numbers.

    Returns a dictionary:
      - ok: True with computed estimates on valid input
      - ok: False with structured error_code for missing, non-numeric, negative,
        or zero-product inputs (never fabricating fallback estimates).
    """
    raw_fields = {
        "material_quantity": material_quantity,
        "material_cost": material_cost,
        "other_expenses": other_expenses,
        "packaging_transport": packaging_transport,
        "num_products": num_products,
        "selling_price": selling_price,
    }

    parsed: dict[str, float] = {}
    for field_name, raw_val in raw_fields.items():
        val, err = _parse_finite_number(raw_val, field_name)
        if err is not None:
            err_kind = "wtb_calc_err_missing" if err.startswith("missing:") else "wtb_calc_err_invalid"
            return {
                "ok": False,
                "error_code": err_kind,
                "field": field_name,
            }
        assert val is not None
        if val < 0:
            return {
                "ok": False,
                "error_code": "wtb_calc_err_negative",
                "field": field_name,
            }
        parsed[field_name] = val

    if parsed["num_products"] <= 0:
        return {
            "ok": False,
            "error_code": "wtb_calc_err_products",
            "field": "num_products",
        }

    total_cost = round(
        parsed["material_cost"] + parsed["other_expenses"] + parsed["packaging_transport"],
        2,
    )
    estimated_revenue = round(parsed["num_products"] * parsed["selling_price"], 2)
    estimated_profit_or_loss = round(estimated_revenue - total_cost, 2)
    cost_per_product = round(total_cost / parsed["num_products"], 2)

    if estimated_profit_or_loss > 0:
        outcome_status = "profit"
    elif estimated_profit_or_loss < 0:
        outcome_status = "loss"
    else:
        outcome_status = "breakeven"

    return {
        "ok": True,
        "user_estimate_only": True,
        "material_quantity": round(parsed["material_quantity"], 2),
        "total_cost": total_cost,
        "estimated_revenue": estimated_revenue,
        "estimated_profit_or_loss": estimated_profit_or_loss,
        "cost_per_product": cost_per_product,
        "outcome_status": outcome_status,
    }


def validate_wtb_catalog() -> list[str]:
    """
    Validate structural integrity, word-count constraints, URL hygiene, and EN/HI
    bilingual completeness of WTB_CATEGORIES and ALL_WTB_OPPORTUNITIES.
    Returns a list of error strings (empty when valid).
    """
    errors: list[str] = []

    if len(WTB_CATEGORIES) != 7:
        errors.append(f"Expected 7 categories, found {len(WTB_CATEGORIES)}")

    seen_cats: set[str] = set()
    for cat in WTB_CATEGORIES:
        cid = cat.get("id", "")
        if cid in seen_cats:
            errors.append(f"Duplicate category ID: {cid}")
        seen_cats.add(cid)
        for lang_code in ("en", "hi"):
            if lang_code not in cat or not (cat[lang_code].get("title") or "").strip():
                errors.append(f"Category {cid} missing {lang_code}.title")

    seen_opps: set[str] = set()
    for opp in ALL_WTB_OPPORTUNITIES:
        oid = opp.get("id", "")
        if oid in seen_opps:
            errors.append(f"Duplicate opportunity ID: {oid}")
        seen_opps.add(oid)

        if opp.get("category") not in seen_cats:
            errors.append(f"Opportunity {oid} has unknown category {opp.get('category')}")
        if opp.get("difficulty") not in ALLOWED_DIFFICULTIES:
            errors.append(f"Opportunity {oid} has invalid difficulty {opp.get('difficulty')}")
        if opp.get("investment") not in ALLOWED_INVESTMENTS:
            errors.append(f"Opportunity {oid} has invalid investment {opp.get('investment')}")

        main_img = opp.get("main_image") or {}
        if not str(main_img.get("path", "")).startswith("/static/images/waste-to-business/"):
            errors.append(f"Opportunity {oid} main_image must point to local WTB assets")

        for yt in opp.get("youtube_tutorials", []):
            url = yt.get("url", "")
            if not (
                url.startswith("https://www.youtube.com/watch?v=")
                or url.startswith("https://youtu.be/")
            ):
                errors.append(f"Opportunity {oid} has unverified YouTube URL format: {url}")

        for ref in opp.get("references", []):
            if not str(ref.get("url", "")).startswith("https://"):
                errors.append(f"Opportunity {oid} reference must use https://: {ref.get('url')}")

        for lang_code in ("en", "hi"):
            loc = opp.get(lang_code)
            if not isinstance(loc, dict):
                errors.append(f"Opportunity {oid} missing '{lang_code}' dictionary")
                continue
            for key in REQUIRED_EN_SECTIONS:
                if key not in loc or not loc[key]:
                    errors.append(f"Opportunity {oid} ({lang_code}) missing section '{key}'")

        en_desc_words = len(((opp.get("en") or {}).get("short_description") or "").split())
        if not (20 <= en_desc_words <= 35):
            errors.append(
                f"Opportunity {oid} en.short_description has {en_desc_words} words (expected 20-35)"
            )

    return errors
