"""
services/education_service.py - Read & hydration service for SMSI Educational Modules.

Handles:
1. Core 4 visual learning modules (Plastic Waste, E-Waste, Organic Waste, Hazardous Waste).
2. 6 specialized waste modules (Solid Municipal, Biomedical, C&D, Agricultural, Battery, Industrial).
3. Foundational modules already in 'global_knowledge_modules' (such as waste-reduction-fundamentals).

Always queries MongoDB first; merges expanded 21-section data seamlessly if
Atlas collMod has not yet updated the server schema on 'global_knowledge_modules'.
"""

from datetime import datetime, timezone
from time import monotonic
from typing import Any

from data.education_media_catalog import get_module_media_bundle
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.connection import get_database
from db.schemas import (
    COUNTRY_GUIDES_COLLECTION,
    GLOBAL_KNOWLEDGE_COLLECTION,
    build_global_knowledge_document,
)
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER

ALL_EXPANDED_MODULES: dict[str, dict[str, Any]] = {
    **VISUAL_MODULES,
    **ADDITIONAL_MODULES,
}

# Target starter countries stored in Level 2 collection 'country_waste_guides'
COUNTRY_GUIDE_CODES: tuple[str, ...] = ("IN", "DE", "JP", "KE")

# Cache TTL (seconds) for lightweight projected cards and country guide summaries.
EDUCATION_CACHE_TTL_SECONDS = 300.0

# MongoDB projections keeping homepage/hub and Level 2 summaries lightweight.
CARD_PROJECTION: dict[str, Any] = {
    "_id": 1,
    "slug": 1,
    "title": 1,
    "category": 1,
    "language": 1,
    "translation_status": 1,
    "status": 1,
    "summary": 1,
    "images": {"$slice": 1},
    "diagrams": {"$slice": 1},
    "tutorial_steps.step_number": 1,
    "quiz.question": 1,
    "universal_principles": {"$slice": 1},
    "practical_actions": {"$slice": 1},
    "safety_notes": {"$slice": 1},
}

COUNTRY_GUIDE_SUMMARY_PROJECTION: dict[str, Any] = {
    "_id": 0,
    "country_code": 1,
    "country_name": 1,
    "region": 1,
    "language": 1,
    "collection_overview": 1,
    "sorting_streams": 1,
    "special_disposal_rules": 1,
    "categories_covered": 1,
    "local_variation_disclaimer": 1,
    "official_reference_note": 1,
}

# Module-level TTL caches keyed cleanly by language (bypassed when custom database is injected).
_CARD_DOCS_CACHE: dict[str, tuple[float, dict[str, dict[str, Any]]]] = {}
_COUNTRY_GUIDES_CACHE: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def clear_education_caches() -> None:
    """Clear in-memory education card and country-guide caches cleanly."""
    _CARD_DOCS_CACHE.clear()
    _COUNTRY_GUIDES_CACHE.clear()

MODULE_BADGES = {
    "plastic-waste-management": {"short_name": "Plastic Waste", "accent": "plastic"},
    "electronic-waste-safety": {"short_name": "E-Waste", "accent": "ewaste"},
    "composting-organic-waste": {"short_name": "Organic Waste", "accent": "organic"},
    "hazardous-waste-management": {"short_name": "Hazardous Waste", "accent": "hazardous"},
    "solid-municipal-waste": {"short_name": "Solid Municipal Waste", "accent": "general"},
    "biomedical-waste": {"short_name": "Biomedical Waste", "accent": "hazardous"},
    "construction-demolition-waste": {"short_name": "C&D Waste", "accent": "general"},
    "agricultural-waste": {"short_name": "Agricultural Waste", "accent": "organic"},
    "battery-waste": {"short_name": "Battery Waste", "accent": "ewaste"},
    "industrial-waste": {"short_name": "Industrial Waste", "accent": "plastic"},
}

_EXPANDED_KEYS = (
    "topic_introduction",
    "learning_objectives",
    "definition_and_classification",
    "sources_and_causes",
    "environmental_impacts",
    "human_health_considerations",
    "waste_lifecycle",
    "prevention_methods",
    "images",
    "tutorial_steps",
    "diagrams",
    "videos",
    "waste_hierarchy_guidance",
    "case_studies",
    "facts_and_statistics",
    "common_misconceptions",
    "faqs",
    "glossary",
    "official_references",
    "quiz",
)


def _format_utc_iso(value: Any) -> str | None:
    """Convert a MongoDB datetime to an ISO-8601 string ending in 'Z'."""
    if not isinstance(value, datetime):
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def _hydrate_module(doc: dict[str, Any], from_mongodb: bool = True) -> dict[str, Any]:
    """
    Merge MongoDB document fields with expanded 21-section curriculum data
    (only filling fields not yet present on the stored document).
    """
    slug = doc["slug"]
    supplement = ALL_EXPANDED_MODULES.get(slug, {})
    has_db_expanded = from_mongodb and bool(doc.get("facts_and_statistics") or doc.get("diagrams"))

    if not from_mongodb:
        data_source = "expanded_catalog_pending_collmod"
    elif has_db_expanded:
        data_source = "mongodb"
    elif supplement:
        data_source = "mongodb_core_with_expanded_supplement"
    else:
        data_source = "mongodb"

    hydrated: dict[str, Any] = {
        "id": str(doc.get("_id", slug)),
        "level": doc.get("level", 1),
        "slug": slug,
        "short_name": MODULE_BADGES.get(slug, {}).get("short_name", doc["title"]),
        "accent": MODULE_BADGES.get(slug, {}).get("accent", "general"),
        "title": doc["title"],
        "category": doc["category"],
        "language": doc.get("language", "en"),
        "translation_status": doc.get("translation_status", "human_reviewed"),
        "status": doc.get("status", "published"),
        "summary": doc["summary"],
        "universal_principles": doc.get("universal_principles", []),
        "practical_actions": doc.get("practical_actions", []),
        "safety_notes": doc.get("safety_notes", []),
        "created_at_utc": _format_utc_iso(doc.get("created_at")),
        "updated_at_utc": _format_utc_iso(doc.get("updated_at")),
        "data_source": data_source,
    }

    for key in _EXPANDED_KEYS:
        if key in doc and doc[key]:
            hydrated[key] = doc[key]
        elif key in supplement:
            hydrated[key] = supplement[key]
        else:
            hydrated[key] = [] if key != "waste_hierarchy_guidance" else None

    if not hydrated.get("topic_introduction"):
        hydrated["topic_introduction"] = doc["summary"]

    return hydrated


def _resolve_verified_photo(images_raw: list[dict[str, Any]] | None) -> dict[str, Any] | None:
    """
    Return the first verified educational photograph metadata dictionary when
    both media_status == 'verified' and a local_asset or image_url is present.
    Returns None while photographs are still pending verification.
    """
    if not isinstance(images_raw, list):
        return None
    for item in images_raw:
        if not isinstance(item, dict):
            continue
        resolved_src = item.get("local_asset") or item.get("image_url")
        if item.get("media_status") == "verified" and resolved_src:
            return {
                "image_url": resolved_src,
                "local_asset": item.get("local_asset"),
                "alt_text": item.get("alt_text", ""),
                "caption": item.get("caption", ""),
                "author": item.get("author"),
                "source_name": item.get("source_name"),
                "source_url": item.get("source_url"),
                "license": item.get("license", ""),
                "width": item.get("width"),
                "height": item.get("height"),
                "media_status": "verified",
            }
    return None


def _serialize_compact_card(doc: dict[str, Any], from_mongodb: bool = True) -> dict[str, Any]:
    """
    Build a lightweight card dictionary containing ONLY fields required for
    scannable homepage and Education Hub cards (verified photo or diagram preview,
    title, short summary hook, lesson & quiz counts, and module link metadata).
    """
    slug = doc["slug"]
    supplement = ALL_EXPANDED_MODULES.get(slug, {})

    images_raw = doc.get("images") or supplement.get("images") or []
    preview_photo = _resolve_verified_photo(images_raw)

    diagrams_raw = doc.get("diagrams") or supplement.get("diagrams") or []
    preview_diagrams = [diagrams_raw[0]] if diagrams_raw else []

    steps_raw = doc.get("tutorial_steps") or supplement.get("tutorial_steps") or []
    quiz_raw = doc.get("quiz") or supplement.get("quiz") or []

    if steps_raw:
        lesson_count = len(steps_raw)
    else:
        lesson_count = sum(
            1
            for field_name in ("universal_principles", "practical_actions", "safety_notes")
            if doc.get(field_name)
        )

    quiz_count = len(quiz_raw)

    return {
        "id": str(doc.get("_id", slug)),
        "slug": slug,
        "short_name": MODULE_BADGES.get(slug, {}).get("short_name", doc["title"]),
        "accent": MODULE_BADGES.get(slug, {}).get("accent", "general"),
        "title": doc["title"],
        "category": doc["category"],
        "language": doc.get("language", "en"),
        "summary": doc["summary"],
        "preview_photo": preview_photo,
        "diagrams": preview_diagrams,
        "lesson_count": lesson_count,
        "quiz_count": quiz_count,
        "data_source": "mongodb_card_projection" if from_mongodb else "catalog_summary",
    }


def _get_published_card_docs(
    language: str = "en",
    database=None,
) -> dict[str, dict[str, Any]]:
    """
    Load published module card projections in one MongoDB round-trip and cache
    for EDUCATION_CACHE_TTL_SECONDS when querying the default database.
    """
    now = monotonic()
    if database is None:
        cached = _CARD_DOCS_CACHE.get(language)
        if cached is not None and cached[0] > now:
            return cached[1]

    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]
    query: dict[str, Any] = {"status": "published", "language": language}
    db_docs = {doc["slug"]: doc for doc in collection.find(query, CARD_PROJECTION)}

    if database is None:
        _CARD_DOCS_CACHE[language] = (now + EDUCATION_CACHE_TTL_SECONDS, db_docs)
    return db_docs


def _has_verified_media(items: list[dict[str, Any]] | None, url_key: str) -> bool:
    """Return True if at least one media entry is marked verified with a media path/URL."""
    if not isinstance(items, list):
        return False
    for item in items:
        if not isinstance(item, dict):
            continue
        if item.get("media_status") == "verified" and (
            item.get("local_asset") or item.get(url_key)
        ):
            return True
    return False


def _apply_education_media_catalog(
    record: dict[str, Any],
    *,
    summary_only: bool = False,
) -> dict[str, Any]:
    """
    Merge verified local photographs, step photos, and verified educational video
    resources into hydrated modules or compact cards without altering underlying
    MongoDB documents or raw pending schema fixtures.
    """
    media_bundle = get_module_media_bundle(record.get("slug", ""))
    if not media_bundle:
        return record

    if summary_only:
        if not record.get("preview_photo"):
            record["preview_photo"] = _resolve_verified_photo(media_bundle.get("images"))
        return record

    catalog_images = media_bundle.get("images") or []
    if catalog_images and not _has_verified_media(record.get("images"), "image_url"):
        record["images"] = catalog_images

    step_images = media_bundle.get("tutorial_step_images") or {}
    if step_images and record.get("tutorial_steps"):
        updated_steps: list[dict[str, Any]] = []
        for step in record["tutorial_steps"]:
            if not isinstance(step, dict):
                updated_steps.append(step)
                continue
            step_num = step.get("step_number")
            verified_step_img = step_images.get(step_num)
            existing_step_img = step.get("image")
            if verified_step_img and (
                not isinstance(existing_step_img, dict)
                or existing_step_img.get("media_status") != "verified"
            ):
                step_copy = dict(step)
                step_copy["image"] = verified_step_img
                updated_steps.append(step_copy)
            else:
                updated_steps.append(step)
        record["tutorial_steps"] = updated_steps

    catalog_videos = media_bundle.get("videos") or []
    if catalog_videos and not _has_verified_media(record.get("videos"), "video_url"):
        record["videos"] = catalog_videos

    return record


def _format_module_record(
    doc: dict[str, Any],
    from_mongodb: bool,
    summary_only: bool,
) -> dict[str, Any]:
    """Return either a compact card record or full 21-section hydrated module."""
    if summary_only:
        return _serialize_compact_card(doc, from_mongodb=from_mongodb)
    return _hydrate_module(doc, from_mongodb=from_mongodb)


def list_visual_modules(
    language: str = "en",
    category: str | None = None,
    database=None,
    summary_only: bool = False,
) -> list[dict[str, Any]]:
    """Fetch the 4 core visual learning modules from MongoDB 'global_knowledge_modules'."""
    clean_category = category.strip().lower() if category else None

    if summary_only:
        db_docs = _get_published_card_docs(language=language, database=database)
        results = []
        for slug in VISUAL_MODULE_ORDER:
            doc = db_docs.get(slug)
            if doc is None:
                continue
            if clean_category and doc.get("category") != clean_category:
                continue
            results.append(
                _apply_education_media_catalog(
                    _serialize_compact_card(doc, from_mongodb=True), summary_only=True
                )
            )
        return results

    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]

    query: dict[str, Any] = {
        "slug": {"$in": list(VISUAL_MODULE_ORDER)},
        "status": "published",
        "language": language,
    }
    if clean_category:
        query["category"] = clean_category

    docs = list(collection.find(query))
    order_index = {slug: idx for idx, slug in enumerate(VISUAL_MODULE_ORDER)}
    docs.sort(key=lambda item: order_index.get(item["slug"], 99))

    return [
        _apply_education_media_catalog(
            _hydrate_module(doc, from_mongodb=True), summary_only=False
        )
        for doc in docs
    ]


def list_additional_modules(
    language: str = "en",
    category: str | None = None,
    database=None,
    summary_only: bool = False,
) -> list[dict[str, Any]]:
    """
    Fetch the 6 specialized modules (Solid Municipal, Biomedical, C&D,
    Agricultural, Battery, Industrial). Reads from MongoDB first; falls back
    transparently to validated ADDITIONAL_MODULES if collMod has not yet enabled
    expanded category enums in Atlas.
    """
    clean_category = category.strip().lower() if category else None

    if summary_only:
        db_docs = _get_published_card_docs(language=language, database=database)
    else:
        target_db = database if database is not None else get_database()
        collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]
        query: dict[str, Any] = {
            "slug": {"$in": list(ADDITIONAL_MODULE_ORDER)},
            "status": "published",
            "language": language,
        }
        if clean_category:
            query["category"] = clean_category
        db_docs = {doc["slug"]: doc for doc in collection.find(query)}

    results = []
    for slug in ADDITIONAL_MODULE_ORDER:
        if slug in db_docs:
            doc = db_docs[slug]
            if clean_category and doc.get("category") != clean_category:
                continue
            formatted = _format_module_record(doc, from_mongodb=True, summary_only=summary_only)
            results.append(_apply_education_media_catalog(formatted, summary_only=summary_only))
        else:
            raw_mod = ADDITIONAL_MODULES[slug]
            if clean_category and raw_mod["category"] != clean_category:
                continue
            validated_doc = (
                raw_mod if summary_only else build_global_knowledge_document(raw_mod)
            )
            formatted = _format_module_record(
                validated_doc, from_mongodb=False, summary_only=summary_only
            )
            results.append(_apply_education_media_catalog(formatted, summary_only=summary_only))

    return results


def list_all_published_global_modules(
    language: str = "en",
    category: str | None = None,
    database=None,
    summary_only: bool = False,
) -> list[dict[str, Any]]:
    """Return all published educational modules across core, specialized, and foundational items."""
    clean_category = category.strip().lower() if category else None

    if summary_only:
        db_docs = _get_published_card_docs(language=language, database=database)
    else:
        target_db = database if database is not None else get_database()
        collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]
        query: dict[str, Any] = {"status": "published", "language": language}
        if clean_category:
            query["category"] = clean_category
        db_docs = {doc["slug"]: doc for doc in collection.find(query)}

    ordered_results: list[dict[str, Any]] = []
    seen_slugs: set[str] = set()

    for slug in VISUAL_MODULE_ORDER + ADDITIONAL_MODULE_ORDER:
        if slug in db_docs:
            doc = db_docs[slug]
            if clean_category and doc.get("category") != clean_category:
                continue
            ordered_results.append(
                _apply_education_media_catalog(
                    _format_module_record(doc, from_mongodb=True, summary_only=summary_only),
                    summary_only=summary_only,
                )
            )
            seen_slugs.add(slug)
        elif slug in ADDITIONAL_MODULES:
            raw_mod = ADDITIONAL_MODULES[slug]
            if clean_category and raw_mod["category"] != clean_category:
                continue
            fallback_doc = (
                raw_mod if summary_only else build_global_knowledge_document(raw_mod)
            )
            ordered_results.append(
                _apply_education_media_catalog(
                    _format_module_record(fallback_doc, from_mongodb=False, summary_only=summary_only),
                    summary_only=summary_only,
                )
            )
            seen_slugs.add(slug)

    for slug, doc in db_docs.items():
        if slug in seen_slugs:
            continue
        if clean_category and doc.get("category") != clean_category:
            continue
        ordered_results.append(
            _apply_education_media_catalog(
                _format_module_record(doc, from_mongodb=True, summary_only=summary_only),
                summary_only=summary_only,
            )
        )

    return ordered_results


def get_country_guides_for_category(
    category: str | None = None,
    language: str = "en",
    database=None,
) -> list[dict[str, Any]]:
    """
    Fetch Level 2 country-specific guide summaries (India, Germany, Japan, Kenya)
    using MongoDB projection and TTL caching, returning only countries whose
    verified dataset covers the requested category without inventing rules.
    """
    now = monotonic()
    guides: list[dict[str, Any]] | None = None

    if database is None:
        cached = _COUNTRY_GUIDES_CACHE.get(language)
        if cached is not None and cached[0] > now:
            guides = cached[1]

    if guides is None:
        target_db = database if database is not None else get_database()
        collection = target_db[COUNTRY_GUIDES_COLLECTION]
        query: dict[str, Any] = {
            "country_code": {"$in": list(COUNTRY_GUIDE_CODES)},
            "status": "published",
            "language": "en",
        }
        docs = list(collection.find(query, COUNTRY_GUIDE_SUMMARY_PROJECTION))
        order_idx = {code: idx for idx, code in enumerate(COUNTRY_GUIDE_CODES)}
        docs.sort(key=lambda item: order_idx.get(item.get("country_code", ""), 99))
        guides = docs
        if database is None:
            _COUNTRY_GUIDES_CACHE[language] = (now + EDUCATION_CACHE_TTL_SECONDS, guides)

    clean_category = (category or "").strip().lower()
    if not clean_category:
        return list(guides)

    return [
        guide
        for guide in guides
        if clean_category in (guide.get("categories_covered") or [])
    ]


def get_visual_module_by_slug(
    slug: str,
    language: str = "en",
    database=None,
) -> dict[str, Any] | None:
    """
    Fetch a single educational module by slug. Queries MongoDB first, and
    serves validated ADDITIONAL_MODULES transparently if collMod is pending.
    """
    clean_slug = (slug or "").strip().lower()
    if not clean_slug:
        return None

    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]

    doc = collection.find_one(
        {"slug": clean_slug, "status": "published", "language": language}
    )
    if doc is None and language != "en":
        doc = collection.find_one(
            {"slug": clean_slug, "status": "published", "language": "en"}
        )

    if doc is not None:
        return _apply_education_media_catalog(
            _hydrate_module(doc, from_mongodb=True), summary_only=False
        )

    if clean_slug in ADDITIONAL_MODULES:
        validated_doc = build_global_knowledge_document(ADDITIONAL_MODULES[clean_slug])
        return _apply_education_media_catalog(
            _hydrate_module(validated_doc, from_mongodb=False), summary_only=False
        )

    return None
