"""
services/resource_service.py - Search and filter service for Global Resource Directory.

Queries the MongoDB 'global_resources' collection safely, supporting:
- Keyword search (?q=) across organization, title, description, and topics
- Resource type filter (?type=government, international_organization, research_report, dataset, etc.)
- Waste category filter (?category=)
- Country/region filter (?country=)
- Guidance kind filter (?guidance=official_guidance, educational_publication, dataset)
"""

import re
from typing import Any

from db.connection import get_database
from db.schemas import GLOBAL_RESOURCES_COLLECTION

RESOURCE_TYPE_LABELS = {
    "international_organization": "International Organization",
    "government": "Government Agency",
    "research_report": "Research Report",
    "dataset": "Verified Dataset",
    "ngo": "NGO Resource",
    "academic": "Academic Publication",
}

GUIDANCE_KIND_LABELS = {
    "official_guidance": "Official Regulatory / Agency Guidance",
    "educational_publication": "Educational & Policy Publication",
    "dataset": "Verified Empirical Dataset",
}


def _serialize_resource(doc: dict[str, Any]) -> dict[str, Any]:
    """Format a MongoDB global_resources document for HTML templates and JSON APIs."""
    return {
        "id": str(doc["_id"]),
        "slug": doc["slug"],
        "organization_name": doc["organization_name"],
        "title": doc["title"],
        "description": doc["description"],
        "resource_type": doc["resource_type"],
        "resource_type_label": RESOURCE_TYPE_LABELS.get(
            doc["resource_type"], doc["resource_type"]
        ),
        "guidance_kind": doc["guidance_kind"],
        "guidance_kind_label": GUIDANCE_KIND_LABELS.get(
            doc["guidance_kind"], doc["guidance_kind"]
        ),
        "waste_categories": doc.get("waste_categories", []),
        "country_or_region": doc["country_or_region"],
        "country_code": doc["country_code"],
        "language": doc["language"],
        "official_url": doc["official_url"],
        "last_verified_date": doc["last_verified_date"],
        "status": doc.get("status", "published"),
    }


def search_global_resources(
    keyword: str = "",
    resource_type: str = "",
    category: str = "",
    country: str = "",
    guidance_kind: str = "",
    database=None,
) -> tuple[list[dict[str, Any]], dict[str, list[dict[str, str]]]]:
    """
    Search and filter verified resources stored in MongoDB 'global_resources'.
    Returns (matching_resources, filter_facets).
    """
    target_db = database if database is not None else get_database()
    collection = target_db[GLOBAL_RESOURCES_COLLECTION]

    query: dict[str, Any] = {"status": "published"}

    clean_type = (resource_type or "").strip().lower()
    if clean_type:
        query["resource_type"] = clean_type

    clean_category = (category or "").strip().lower()
    if clean_category:
        query["waste_categories"] = clean_category

    clean_country = (country or "").strip().upper()
    if clean_country:
        query["country_code"] = clean_country

    clean_guidance = (guidance_kind or "").strip().lower()
    if clean_guidance:
        query["guidance_kind"] = clean_guidance

    clean_keyword = (keyword or "").strip()
    if clean_keyword:
        safe_pattern = re.escape(clean_keyword)
        regex = {"$regex": safe_pattern, "$options": "i"}
        query["$or"] = [
            {"organization_name": regex},
            {"title": regex},
            {"description": regex},
            {"country_or_region": regex},
            {"waste_categories": regex},
        ]

    docs = list(collection.find(query).sort("organization_name", 1))
    resources = [_serialize_resource(doc) for doc in docs]

    # Build facet options from all published records so filter dropdowns always stay complete.
    all_docs = list(
        collection.find(
            {"status": "published"},
            {"resource_type": 1, "waste_categories": 1, "country_code": 1, "country_or_region": 1, "guidance_kind": 1},
        )
    )

    types_seen = sorted({d["resource_type"] for d in all_docs})
    categories_seen = sorted({cat for d in all_docs for cat in d.get("waste_categories", [])})
    countries_map = {d["country_code"]: d["country_or_region"] for d in all_docs}
    guidance_seen = sorted({d["guidance_kind"] for d in all_docs})

    facets = {
        "resource_types": [
            {"value": t, "label": RESOURCE_TYPE_LABELS.get(t, t)} for t in types_seen
        ],
        "categories": [
            {"value": c, "label": c.replace("-", " ").title()} for c in categories_seen
        ],
        "countries": sorted(
            [{"value": code, "label": name} for code, name in countries_map.items()],
            key=lambda x: x["label"],
        ),
        "guidance_kinds": [
            {"value": g, "label": GUIDANCE_KIND_LABELS.get(g, g)} for g in guidance_seen
        ],
    }

    return resources, facets
