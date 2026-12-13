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
from typing import Any

from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.connection import get_database
from db.schemas import GLOBAL_KNOWLEDGE_COLLECTION, build_global_knowledge_document
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER

ALL_EXPANDED_MODULES: dict[str, dict[str, Any]] = {
    **VISUAL_MODULES,
    **ADDITIONAL_MODULES,
}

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


def list_visual_modules(
    language: str = "en",
    category: str | None = None,
    database=None,
) -> list[dict[str, Any]]:
    """Fetch the 4 core visual learning modules from MongoDB 'global_knowledge_modules'."""
    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]

    query: dict[str, Any] = {
        "slug": {"$in": list(VISUAL_MODULE_ORDER)},
        "status": "published",
        "language": language,
    }
    if category:
        query["category"] = category.strip().lower()

    docs = list(collection.find(query))
    order_index = {slug: idx for idx, slug in enumerate(VISUAL_MODULE_ORDER)}
    docs.sort(key=lambda item: order_index.get(item["slug"], 99))

    return [_hydrate_module(doc, from_mongodb=True) for doc in docs]


def list_additional_modules(
    language: str = "en",
    category: str | None = None,
    database=None,
) -> list[dict[str, Any]]:
    """
    Fetch the 6 specialized modules (Solid Municipal, Biomedical, C&D,
    Agricultural, Battery, Industrial). Reads from MongoDB first; falls back
    transparently to validated ADDITIONAL_MODULES if collMod has not yet enabled
    expanded category enums in Atlas.
    """
    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]

    query: dict[str, Any] = {
        "slug": {"$in": list(ADDITIONAL_MODULE_ORDER)},
        "status": "published",
        "language": language,
    }
    if category:
        query["category"] = category.strip().lower()

    db_docs = {doc["slug"]: doc for doc in collection.find(query)}
    results = []

    for slug in ADDITIONAL_MODULE_ORDER:
        if slug in db_docs:
            results.append(_hydrate_module(db_docs[slug], from_mongodb=True))
        else:
            raw_mod = ADDITIONAL_MODULES[slug]
            if category and raw_mod["category"] != category.strip().lower():
                continue
            validated_doc = build_global_knowledge_document(raw_mod)
            results.append(_hydrate_module(validated_doc, from_mongodb=False))

    return results


def list_all_published_global_modules(
    language: str = "en",
    category: str | None = None,
    database=None,
) -> list[dict[str, Any]]:
    """Return all published educational modules across core, specialized, and foundational items."""
    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_KNOWLEDGE_COLLECTION]

    query: dict[str, Any] = {"status": "published", "language": language}
    if category:
        query["category"] = category.strip().lower()

    db_docs = {doc["slug"]: doc for doc in collection.find(query)}
    ordered_results: list[dict[str, Any]] = []
    seen_slugs: set[str] = set()

    for slug in VISUAL_MODULE_ORDER + ADDITIONAL_MODULE_ORDER:
        if slug in db_docs:
            ordered_results.append(_hydrate_module(db_docs[slug], from_mongodb=True))
            seen_slugs.add(slug)
        elif slug in ADDITIONAL_MODULES:
            raw_mod = ADDITIONAL_MODULES[slug]
            if category and raw_mod["category"] != category.strip().lower():
                continue
            ordered_results.append(
                _hydrate_module(build_global_knowledge_document(raw_mod), from_mongodb=False)
            )
            seen_slugs.add(slug)

    for slug, doc in db_docs.items():
        if slug not in seen_slugs:
            ordered_results.append(_hydrate_module(doc, from_mongodb=True))

    return ordered_results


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
        return _hydrate_module(doc, from_mongodb=True)

    if clean_slug in ADDITIONAL_MODULES:
        validated_doc = build_global_knowledge_document(ADDITIONAL_MODULES[clean_slug])
        return _hydrate_module(validated_doc, from_mongodb=False)

    return None
