"""
services/country_service.py - Country directory, compact 6-section profiles, and
two-country comparison service for SMSI Global Waste Management.

Keeps Phase 1 GLOBAL_COUNTRIES intact while adding localized continent filtering,
slug/ISO lookup, verified official agency links, and real SMSI Waste to Business
cross-references without touching MongoDB schemas or external credentials.
"""

from __future__ import annotations

from typing import Any

from data.country_profiles import CONTINENT_DEFINITIONS, COUNTRY_PROFILES
from services.waste_to_business_service import (
    _OPPORTUNITY_MAP,
    _format_opportunity_card,
)

_CONTINENT_MAP: dict[str, dict[str, Any]] = {
    item["key"]: item for item in CONTINENT_DEFINITIONS
}

_COUNTRY_BY_CODE: dict[str, dict[str, Any]] = {
    item["code"].upper(): item for item in COUNTRY_PROFILES
}

_COUNTRY_BY_SLUG: dict[str, dict[str, Any]] = {
    item["slug"].lower(): item for item in COUNTRY_PROFILES
}

COMPARE_DIMENSION_LABELS: tuple[dict[str, Any], ...] = (
    {
        "key": "waste_segregation",
        "en": "Waste Segregation",
        "hi": "कचरा पृथक्करण",
    },
    {
        "key": "recycling_systems",
        "en": "Recycling Systems",
        "hi": "पुनर्चक्रण प्रणाली",
    },
    {
        "key": "ewaste_management",
        "en": "E-Waste Management",
        "hi": "ई-कचरा प्रबंधन",
    },
    {
        "key": "organic_waste_management",
        "en": "Organic Waste Management",
        "hi": "जैविक कचरा प्रबंधन",
    },
    {
        "key": "major_policies",
        "en": "Major Policies",
        "hi": "प्रमुख नीतियाँ",
    },
)


def _pick_lang(lang: str | None) -> str:
    """Resolve active catalog display language ('en' or 'hi')."""
    return "hi" if (lang or "").strip().lower() == "hi" else "en"


def _t(mapping: dict[str, str] | None, lang: str) -> str:
    """Return localized string with automatic English fallback."""
    if not isinstance(mapping, dict):
        return ""
    return mapping.get(lang) or mapping.get("en", "")


def list_continent_options(lang: str = "en") -> list[dict[str, str]]:
    """Return localized continent filter options with matching country counts."""
    code = _pick_lang(lang)
    counts: dict[str, int] = {}
    for entry in COUNTRY_PROFILES:
        key = entry["continent_key"]
        counts[key] = counts.get(key, 0) + 1

    return [
        {
            "key": item["key"],
            "label": item.get(code) or item["en"],
            "count": counts.get(item["key"], 0),
        }
        for item in CONTINENT_DEFINITIONS
        if counts.get(item["key"], 0) > 0
    ]


def _serialize_country_card(raw: dict[str, Any], lang: str) -> dict[str, Any]:
    """Serialize compact card metadata for directory grids and selectors."""
    continent_def = _CONTINENT_MAP.get(raw["continent_key"], {})
    return {
        "code": raw["code"],
        "slug": raw["slug"],
        "flag_emoji": raw["flag_emoji"],
        "continent_key": raw["continent_key"],
        "continent_label": _t(continent_def, lang),
        "featured": bool(raw.get("featured")),
        "profile_status": raw.get("profile_status", "partial"),
        "name": _t(raw["name"], lang),
        "name_en": raw["name"]["en"],
        "region": _t(raw["region"], lang),
        "highlight": _t(raw["highlight"], lang),
    }


def resolve_country_raw(identifier: str | None) -> dict[str, Any] | None:
    """Look up raw country profile by slug ('india') or ISO code ('IN')."""
    clean = (identifier or "").strip()
    if not clean:
        return None
    upper_code = clean.upper()
    if upper_code in _COUNTRY_BY_CODE:
        return _COUNTRY_BY_CODE[upper_code]
    return _COUNTRY_BY_SLUG.get(clean.lower())


def list_countries(
    lang: str = "en",
    q: str = "",
    continent: str = "",
    featured_only: bool = False,
) -> list[dict[str, Any]]:
    """
    Filter countries by keyword, continent key, and featured status while
    preserving priority country ordering.
    """
    code = _pick_lang(lang)
    needle = (q or "").strip().lower()
    continent_filter = (continent or "").strip().lower()

    results: list[dict[str, Any]] = []
    for raw in COUNTRY_PROFILES:
        if featured_only and not raw.get("featured"):
            continue
        if continent_filter and raw["continent_key"] != continent_filter:
            continue

        card = _serialize_country_card(raw, code)
        if needle:
            haystack = " ".join(
                [
                    raw["code"],
                    raw["slug"],
                    raw["name"]["en"],
                    raw["name"].get("hi", ""),
                    raw["region"]["en"],
                    raw["region"].get("hi", ""),
                    card["continent_label"],
                    raw["highlight"]["en"],
                    raw["highlight"].get("hi", ""),
                ]
            ).lower()
            if needle not in haystack:
                continue

        results.append(card)

    return results


def get_country_detail(identifier: str, lang: str = "en") -> dict[str, Any] | None:
    """
    Return compact 6-section country profile payload:
    1. Overview
    2. Waste Rules
    3. Recycling System
    4. Policies
    5. Business Opportunities (real links to SMSI Waste to Business)
    6. Learn More (verified agency links, /resources link, & verified videos)
    """
    raw = resolve_country_raw(identifier)
    if raw is None:
        return None

    code = _pick_lang(lang)
    card = _serialize_country_card(raw, code)

    # 1. Overview
    ov = raw["overview"]
    overview_section = {
        "summary": _t(ov["summary"], code),
        "national_vs_local": _t(ov["national_vs_local"], code),
        "details": _t(ov.get("details"), code),
    }

    # 2. Waste Rules
    wr = raw["waste_rules"]
    waste_rules_section = {
        "bullets": [_t(item, code) for item in wr.get("bullets", [])],
        "details": _t(wr.get("details"), code),
    }

    # 3. Recycling System
    rs = raw["recycling_system"]
    metric_raw = rs.get("metric")
    metric_section = None
    if isinstance(metric_raw, dict):
        metric_section = {
            "value": _t(metric_raw.get("value"), code),
            "source": metric_raw.get("source", ""),
            "reporting_date": metric_raw.get("reporting_date", ""),
            "url": metric_raw.get("url", ""),
        }
    recycling_section = {
        "bullets": [_t(item, code) for item in rs.get("bullets", [])],
        "metric": metric_section,
        "details": _t(rs.get("details"), code),
    }

    # 4. Policies
    pol = raw["policies"]
    policy_items = [
        {
            "title": _t(item["title"], code),
            "year": item.get("year", ""),
            "scope": _t(item.get("scope"), code),
            "summary": _t(item["summary"], code),
            "url": item.get("url", ""),
        }
        for item in pol.get("items", [])
    ]
    policies_section = {
        "items": policy_items,
        "details": _t(pol.get("details"), code),
    }

    # 5. Business Opportunities (real links into Waste to Business)
    business_items: list[dict[str, Any]] = []
    for ref in raw.get("business_links", []):
        raw_opp = _OPPORTUNITY_MAP.get(ref.get("id", ""))
        if raw_opp is None:
            continue
        opp_card = _format_opportunity_card(raw_opp, code)
        business_items.append(
            {
                "id": opp_card["id"],
                "title": opp_card["title"],
                "category_title": opp_card["category_title"],
                "difficulty": opp_card["difficulty"],
                "investment": opp_card["investment"],
                "reason": _t(ref.get("reason"), code),
            }
        )

    # 6. Learn More
    lm = raw["learn_more"]
    learn_more_section = {
        "official_links": [
            {
                "org": item.get("org", ""),
                "title": _t(item.get("title"), code),
                "url": item.get("url", ""),
                "verified_date": item.get("verified_date", ""),
            }
            for item in lm.get("official_links", [])
        ],
        "videos": [
            {
                "title": v.get("title", ""),
                "channel": v.get("channel", ""),
                "url": v.get("url", ""),
                "verified_date": v.get("verified_date", ""),
                "note": _t(v.get("note"), code),
            }
            for v in lm.get("videos", [])
        ],
        "resources_country_code": raw["code"],
    }

    return {
        **card,
        "overview": overview_section,
        "waste_rules": waste_rules_section,
        "recycling_system": recycling_section,
        "policies": policies_section,
        "business_opportunities": business_items,
        "learn_more": learn_more_section,
    }


def compare_countries(
    identifier_a: str | None = "IN",
    identifier_b: str | None = "DE",
    lang: str = "en",
) -> dict[str, Any]:
    """
    Build a 5-dimension comparison table between two selected countries.
    Defaults cleanly to India (IN) vs Germany (DE) if omitted or unrecognized.
    """
    code = _pick_lang(lang)
    raw_a = resolve_country_raw(identifier_a) or _COUNTRY_BY_CODE["IN"]
    raw_b = resolve_country_raw(identifier_b) or _COUNTRY_BY_CODE["DE"]

    card_a = _serialize_country_card(raw_a, code)
    card_b = _serialize_country_card(raw_b, code)

    comp_a = raw_a.get("compare", {})
    comp_b = raw_b.get("compare", {})

    rows = [
        {
            "key": dim["key"],
            "label": dim.get(code) or dim["en"],
            "value_a": _t(comp_a.get(dim["key"]), code),
            "value_b": _t(comp_b.get(dim["key"]), code),
        }
        for dim in COMPARE_DIMENSION_LABELS
    ]

    return {
        "country_a": card_a,
        "country_b": card_b,
        "rows": rows,
    }
