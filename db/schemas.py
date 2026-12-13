"""
db/schemas.py - MongoDB collection schemas, validation rules, and index specs.

Why this file exists:
Defines strict server-side $jsonSchema validators, Python document builders,
and indexes for:
1. 'global_knowledge_modules' (Level 1 universal modules — expanded 21-section schema)
2. 'country_waste_guides' (Level 2 country-specific municipal disposal guides)
3. 'global_resources' (Global Resource Directory of verified official organizations & datasets)
"""

import re
from datetime import datetime, timezone
from typing import Any

from pymongo import ASCENDING, DESCENDING

from config import Config
from data.global_catalog import WASTE_PILLARS

# ------------------------------------------------------------------------------
# COLLECTION NAMES
# ------------------------------------------------------------------------------
GLOBAL_KNOWLEDGE_COLLECTION = "global_knowledge_modules"
COUNTRY_GUIDES_COLLECTION = "country_waste_guides"
GLOBAL_RESOURCES_COLLECTION = "global_resources"

# ------------------------------------------------------------------------------
# ALLOWED ENUMERATION VALUES
# ------------------------------------------------------------------------------
ADDITIONAL_WASTE_CATEGORIES = (
    "solid-municipal-waste",
    "biomedical-waste",
    "construction-demolition-waste",
    "agricultural-waste",
    "battery-waste",
    "industrial-waste",
)

VALID_WASTE_CATEGORIES = tuple(pillar["slug"] for pillar in WASTE_PILLARS) + ADDITIONAL_WASTE_CATEGORIES
VALID_LANGUAGE_CODES = tuple(Config.SUPPORTED_LANGUAGES.keys())
VALID_PUBLICATION_STATUSES = ("draft", "published", "archived")
VALID_TRANSLATION_STATUSES = ("human_reviewed", "machine_draft", "needs_review")
VALID_MEDIA_STATUSES = ("verified", "pending_verified_media")
VALID_RESOURCE_TYPES = (
    "international_organization",
    "government",
    "research_report",
    "dataset",
    "ngo",
    "academic",
)
VALID_GUIDANCE_KINDS = ("official_guidance", "educational_publication", "dataset")

SLUG_REGEX = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
COUNTRY_CODE_REGEX = r"^[A-Z]{2}$"
RESOURCE_COUNTRY_CODE_REGEX = r"^(?:[A-Z]{2}|GLOBAL|EU)$"
DATE_YYYY_MM_DD_REGEX = r"^\d{4}-\d{2}-\d{2}$"


def utc_now() -> datetime:
    """Return a timezone-aware UTC datetime object for MongoDB storage."""
    return datetime.now(timezone.utc)


def _require_non_empty_string(value: Any, field_name: str) -> str:
    """Ensure a string field is present and non-empty after stripping spaces."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Field '{field_name}' must be a non-empty string.")
    return value.strip()


def _optional_url_or_none(value: Any, field_name: str) -> str | None:
    """
    Validate an optional URL or local static path ('/static/...', 'https://...').
    Returns None when verified media is pending/unavailable.
    """
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError(f"Field '{field_name}' must be a string URL or None.")
    cleaned = value.strip()
    if not (
        cleaned.startswith("/static/")
        or cleaned.startswith("/")
        or cleaned.startswith("https://")
    ):
        raise ValueError(
            f"Field '{field_name}' must start with '/static/', '/', or 'https://'."
        )
    return cleaned


def _require_string_list(
    values: Any, field_name: str, allow_empty: bool = False
) -> list[str]:
    """Validate a list of non-empty strings."""
    if not isinstance(values, list):
        raise ValueError(f"Field '{field_name}' must be a list of strings.")
    cleaned = [_require_non_empty_string(item, f"{field_name}[]") for item in values]
    if not allow_empty and not cleaned:
        raise ValueError(f"Field '{field_name}' must contain at least one item.")
    return cleaned


# ------------------------------------------------------------------------------
# VISUAL & EXPANDED EDUCATIONAL SECTION VALIDATORS
# ------------------------------------------------------------------------------
def build_image_metadata(data: dict[str, Any], field_prefix: str = "image") -> dict[str, Any]:
    """Validate required educational image attribution fields."""
    if not isinstance(data, dict):
        raise ValueError(f"'{field_prefix}' must be a dictionary.")

    image_url = _optional_url_or_none(data.get("image_url"), f"{field_prefix}.image_url")
    source_url = _optional_url_or_none(data.get("source_url"), f"{field_prefix}.source_url")
    media_status = _require_non_empty_string(
        data.get("media_status", "verified" if image_url else "pending_verified_media"),
        f"{field_prefix}.media_status",
    ).lower()
    if media_status not in VALID_MEDIA_STATUSES:
        raise ValueError(f"Invalid media_status '{media_status}' in '{field_prefix}'.")

    if media_status == "verified" and not image_url:
        raise ValueError(f"'{field_prefix}.image_url' is required when media_status='verified'.")

    return {
        "image_url": image_url,
        "alt_text": _require_non_empty_string(data.get("alt_text"), f"{field_prefix}.alt_text"),
        "caption": _require_non_empty_string(data.get("caption"), f"{field_prefix}.caption"),
        "source_url": source_url,
        "license": _require_non_empty_string(data.get("license"), f"{field_prefix}.license"),
        "media_status": media_status,
    }


def build_video_metadata(data: dict[str, Any], field_prefix: str = "video") -> dict[str, Any]:
    """Validate educational video metadata fields."""
    if not isinstance(data, dict):
        raise ValueError(f"'{field_prefix}' must be a dictionary.")

    video_url = _optional_url_or_none(data.get("video_url"), f"{field_prefix}.video_url")
    media_status = _require_non_empty_string(
        data.get("media_status", "verified" if video_url else "pending_verified_media"),
        f"{field_prefix}.media_status",
    ).lower()
    if media_status not in VALID_MEDIA_STATUSES:
        raise ValueError(f"Invalid media_status '{media_status}' in '{field_prefix}'.")

    if media_status == "verified" and not video_url:
        raise ValueError(f"'{field_prefix}.video_url' is required when media_status='verified'.")

    return {
        "video_url": video_url,
        "title": _require_non_empty_string(data.get("title"), f"{field_prefix}.title"),
        "source": _require_non_empty_string(data.get("source"), f"{field_prefix}.source"),
        "duration": _require_non_empty_string(data.get("duration"), f"{field_prefix}.duration"),
        "media_status": media_status,
    }


def _build_tutorial_steps(steps: Any) -> list[dict[str, Any]]:
    """Validate step-by-step visual tutorial entries."""
    if not isinstance(steps, list):
        raise ValueError("'tutorial_steps' must be a list.")
    validated = []
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ValueError(f"tutorial_steps[{index}] must be a dictionary.")
        step_num = step.get("step_number", index + 1)
        if not isinstance(step_num, int) or step_num < 1:
            raise ValueError(f"tutorial_steps[{index}].step_number must be a positive int.")
        image_data = build_image_metadata(
            step.get("image", {}), field_prefix=f"tutorial_steps[{index}].image"
        )
        validated.append(
            {
                "step_number": step_num,
                "title": _require_non_empty_string(
                    step.get("title"), f"tutorial_steps[{index}].title"
                ),
                "instruction": _require_non_empty_string(
                    step.get("instruction"), f"tutorial_steps[{index}].instruction"
                ),
                "image": image_data,
            }
        )
    return validated


def _build_waste_hierarchy_guidance(guidance: Any) -> dict[str, str]:
    """Validate Reduce, Reuse, Repair, Recycle, and Disposal guidance sections."""
    if not isinstance(guidance, dict):
        raise ValueError("'waste_hierarchy_guidance' must be a dictionary.")
    required_keys = ("reduce", "reuse", "repair", "recycle", "disposal")
    return {
        key: _require_non_empty_string(
            guidance.get(key), f"waste_hierarchy_guidance.{key}"
        )
        for key in required_keys
    }


def _build_quiz_questions(quiz: Any) -> list[dict[str, Any]]:
    """Validate interactive knowledge quiz questions and answers."""
    if not isinstance(quiz, list):
        raise ValueError("'quiz' must be a list.")
    validated = []
    for index, item in enumerate(quiz):
        if not isinstance(item, dict):
            raise ValueError(f"quiz[{index}] must be a dictionary.")
        options = _require_string_list(item.get("options"), f"quiz[{index}].options")
        if len(options) < 2:
            raise ValueError(f"quiz[{index}].options must have at least 2 choices.")
        correct_index = item.get("correct_index")
        if not isinstance(correct_index, int) or not (0 <= correct_index < len(options)):
            raise ValueError(f"quiz[{index}].correct_index is out of bounds.")
        validated.append(
            {
                "question": _require_non_empty_string(
                    item.get("question"), f"quiz[{index}].question"
                ),
                "options": options,
                "correct_index": correct_index,
                "explanation": _require_non_empty_string(
                    item.get("explanation"), f"quiz[{index}].explanation"
                ),
            }
        )
    return validated


def _build_case_studies(items: Any) -> list[dict[str, Any]]:
    """Validate real-world documented waste-management case studies."""
    if not isinstance(items, list):
        raise ValueError("'case_studies' must be a list.")
    validated = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"case_studies[{idx}] must be a dictionary.")
        validated.append(
            {
                "title": _require_non_empty_string(item.get("title"), f"case_studies[{idx}].title"),
                "location": _require_non_empty_string(item.get("location"), f"case_studies[{idx}].location"),
                "summary": _require_non_empty_string(item.get("summary"), f"case_studies[{idx}].summary"),
                "outcome": _require_non_empty_string(item.get("outcome"), f"case_studies[{idx}].outcome"),
                "reference_url": _optional_url_or_none(item.get("reference_url"), f"case_studies[{idx}].reference_url"),
            }
        )
    return validated


def _build_facts_and_statistics(items: Any) -> list[dict[str, Any]]:
    """Validate empirical facts/statistics requiring both source name and publication year."""
    if not isinstance(items, list):
        raise ValueError("'facts_and_statistics' must be a list.")
    validated = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"facts_and_statistics[{idx}] must be a dictionary.")
        year = item.get("year")
        if not isinstance(year, int) or not (1990 <= year <= 2030):
            raise ValueError(f"facts_and_statistics[{idx}].year must be a valid integer year.")
        ref_url = _require_non_empty_string(item.get("source_url"), f"facts_and_statistics[{idx}].source_url")
        if not ref_url.startswith("https://"):
            raise ValueError(f"facts_and_statistics[{idx}].source_url must start with https://.")
        validated.append(
            {
                "stat": _require_non_empty_string(item.get("stat"), f"facts_and_statistics[{idx}].stat"),
                "source_name": _require_non_empty_string(
                    item.get("source_name"), f"facts_and_statistics[{idx}].source_name"
                ),
                "year": year,
                "source_url": ref_url,
            }
        )
    return validated


def _build_pair_list(
    items: Any, field_name: str, key_a: str, key_b: str
) -> list[dict[str, str]]:
    """Validate structured 2-string objects (misconceptions, FAQs, glossary)."""
    if not isinstance(items, list):
        raise ValueError(f"'{field_name}' must be a list.")
    validated = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"{field_name}[{idx}] must be a dictionary.")
        validated.append(
            {
                key_a: _require_non_empty_string(item.get(key_a), f"{field_name}[{idx}].{key_a}"),
                key_b: _require_non_empty_string(item.get(key_b), f"{field_name}[{idx}].{key_b}"),
            }
        )
    return validated


def _build_official_references(items: Any) -> list[dict[str, str]]:
    """Validate further-reading official reference links."""
    if not isinstance(items, list):
        raise ValueError("'official_references' must be a list.")
    validated = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"official_references[{idx}] must be a dictionary.")
        url = _require_non_empty_string(item.get("url"), f"official_references[{idx}].url")
        if not url.startswith("https://"):
            raise ValueError(f"official_references[{idx}].url must start with https://.")
        validated.append(
            {
                "title": _require_non_empty_string(item.get("title"), f"official_references[{idx}].title"),
                "organization": _require_non_empty_string(
                    item.get("organization"), f"official_references[{idx}].organization"
                ),
                "url": url,
            }
        )
    return validated


# ------------------------------------------------------------------------------
# PYTHON DOCUMENT BUILDERS & VALIDATORS
# ------------------------------------------------------------------------------
def build_global_knowledge_document(data: dict[str, Any]) -> dict[str, Any]:
    """
    Validate and build a Level 1 document for 'global_knowledge_modules'.
    Supports starter summary docs, Phase 2 Step 3 visual modules, and Phase 2
    Step 3.5 expanded 21-section modules.
    """
    slug = _require_non_empty_string(data.get("slug"), "slug").lower()
    if not re.match(SLUG_REGEX, slug):
        raise ValueError("Field 'slug' must be lowercase letters, digits, and hyphens.")

    category = _require_non_empty_string(data.get("category"), "category").lower()
    if category not in VALID_WASTE_CATEGORIES:
        raise ValueError(f"Unsupported category '{category}'.")

    language = _require_non_empty_string(data.get("language", "en"), "language").lower()
    if language not in VALID_LANGUAGE_CODES:
        raise ValueError(f"Unsupported language '{language}'.")

    status = _require_non_empty_string(data.get("status", "published"), "status").lower()
    if status not in VALID_PUBLICATION_STATUSES:
        raise ValueError(f"Unsupported publication status '{status}'.")

    translation_status = _require_non_empty_string(
        data.get("translation_status", "human_reviewed"), "translation_status"
    ).lower()
    if translation_status not in VALID_TRANSLATION_STATUSES:
        raise ValueError(f"Unsupported translation_status '{translation_status}'.")

    now = utc_now()
    created_at = data.get("created_at") or now
    updated_at = data.get("updated_at") or now
    if not isinstance(created_at, datetime) or not isinstance(updated_at, datetime):
        raise ValueError("'created_at' and 'updated_at' must be datetime objects.")

    document: dict[str, Any] = {
        "level": 1,
        "slug": slug,
        "title": _require_non_empty_string(data.get("title"), "title"),
        "category": category,
        "language": language,
        "translation_status": translation_status,
        "status": status,
        "summary": _require_non_empty_string(data.get("summary"), "summary"),
        "universal_principles": _require_string_list(
            data.get("universal_principles"), "universal_principles"
        ),
        "practical_actions": _require_string_list(
            data.get("practical_actions"), "practical_actions"
        ),
        "safety_notes": _require_string_list(
            data.get("safety_notes", []), "safety_notes", allow_empty=True
        ),
        "created_at": created_at,
        "updated_at": updated_at,
    }

    if "topic_introduction" in data:
        document["topic_introduction"] = _require_non_empty_string(
            data["topic_introduction"], "topic_introduction"
        )
    if "learning_objectives" in data:
        document["learning_objectives"] = _require_string_list(
            data["learning_objectives"], "learning_objectives"
        )
    if "definition_and_classification" in data:
        document["definition_and_classification"] = _require_non_empty_string(
            data["definition_and_classification"], "definition_and_classification"
        )
    if "sources_and_causes" in data:
        document["sources_and_causes"] = _require_string_list(
            data["sources_and_causes"], "sources_and_causes"
        )
    if "environmental_impacts" in data:
        document["environmental_impacts"] = _require_string_list(
            data["environmental_impacts"], "environmental_impacts"
        )
    if "human_health_considerations" in data:
        document["human_health_considerations"] = _require_string_list(
            data["human_health_considerations"], "human_health_considerations"
        )
    if "waste_lifecycle" in data:
        document["waste_lifecycle"] = _require_string_list(
            data["waste_lifecycle"], "waste_lifecycle"
        )
    if "prevention_methods" in data:
        document["prevention_methods"] = _require_string_list(
            data["prevention_methods"], "prevention_methods"
        )
    if "images" in data:
        if not isinstance(data["images"], list):
            raise ValueError("'images' must be a list.")
        document["images"] = [
            build_image_metadata(img, f"images[{i}]")
            for i, img in enumerate(data["images"])
        ]
    if "tutorial_steps" in data:
        document["tutorial_steps"] = _build_tutorial_steps(data["tutorial_steps"])
    if "diagrams" in data:
        if not isinstance(data["diagrams"], list):
            raise ValueError("'diagrams' must be a list.")
        document["diagrams"] = [
            build_image_metadata(diag, f"diagrams[{i}]")
            for i, diag in enumerate(data["diagrams"])
        ]
    if "videos" in data:
        if not isinstance(data["videos"], list):
            raise ValueError("'videos' must be a list.")
        document["videos"] = [
            build_video_metadata(vid, f"videos[{i}]")
            for i, vid in enumerate(data["videos"])
        ]
    if "waste_hierarchy_guidance" in data:
        document["waste_hierarchy_guidance"] = _build_waste_hierarchy_guidance(
            data["waste_hierarchy_guidance"]
        )
    if "case_studies" in data:
        document["case_studies"] = _build_case_studies(data["case_studies"])
    if "facts_and_statistics" in data:
        document["facts_and_statistics"] = _build_facts_and_statistics(
            data["facts_and_statistics"]
        )
    if "common_misconceptions" in data:
        document["common_misconceptions"] = _build_pair_list(
            data["common_misconceptions"], "common_misconceptions", "myth", "reality"
        )
    if "faqs" in data:
        document["faqs"] = _build_pair_list(data["faqs"], "faqs", "question", "answer")
    if "glossary" in data:
        document["glossary"] = _build_pair_list(
            data["glossary"], "glossary", "term", "definition"
        )
    if "official_references" in data:
        document["official_references"] = _build_official_references(
            data["official_references"]
        )
    if "quiz" in data:
        document["quiz"] = _build_quiz_questions(data["quiz"])

    return document


def build_country_guide_document(data: dict[str, Any]) -> dict[str, Any]:
    """Validate and build a Level 2 document for 'country_waste_guides'."""
    slug = _require_non_empty_string(data.get("slug"), "slug").lower()
    if not re.match(SLUG_REGEX, slug):
        raise ValueError("Field 'slug' must be lowercase letters, digits, and hyphens.")

    country_code = _require_non_empty_string(
        data.get("country_code"), "country_code"
    ).upper()
    if not re.match(COUNTRY_CODE_REGEX, country_code):
        raise ValueError("Field 'country_code' must be a 2-letter uppercase ISO code (e.g. IN, DE).")

    language = _require_non_empty_string(data.get("language", "en"), "language").lower()
    if language not in VALID_LANGUAGE_CODES:
        raise ValueError(f"Unsupported language '{language}'.")

    status = _require_non_empty_string(data.get("status", "published"), "status").lower()
    if status not in VALID_PUBLICATION_STATUSES:
        raise ValueError(f"Unsupported publication status '{status}'.")

    translation_status = _require_non_empty_string(
        data.get("translation_status", "human_reviewed"), "translation_status"
    ).lower()
    if translation_status not in VALID_TRANSLATION_STATUSES:
        raise ValueError(f"Unsupported translation_status '{translation_status}'.")

    raw_streams = data.get("sorting_streams")
    if not isinstance(raw_streams, list) or not raw_streams:
        raise ValueError("Field 'sorting_streams' must be a non-empty list of bin/stream rules.")

    sorting_streams = []
    for index, stream in enumerate(raw_streams):
        if not isinstance(stream, dict):
            raise ValueError(f"sorting_streams[{index}] must be a dictionary.")
        sorting_streams.append(
            {
                "stream_name": _require_non_empty_string(
                    stream.get("stream_name"), f"sorting_streams[{index}].stream_name"
                ),
                "accepts": _require_non_empty_string(
                    stream.get("accepts"), f"sorting_streams[{index}].accepts"
                ),
                "notes": _require_non_empty_string(
                    stream.get("notes", "Check local municipal guidelines."),
                    f"sorting_streams[{index}].notes",
                ),
            }
        )

    categories_covered = _require_string_list(
        data.get("categories_covered", []), "categories_covered", allow_empty=True
    )
    for cat in categories_covered:
        if cat not in VALID_WASTE_CATEGORIES:
            raise ValueError(f"Unsupported category '{cat}' in 'categories_covered'.")

    now = utc_now()
    created_at = data.get("created_at") or now
    updated_at = data.get("updated_at") or now
    if not isinstance(created_at, datetime) or not isinstance(updated_at, datetime):
        raise ValueError("'created_at' and 'updated_at' must be datetime objects.")

    return {
        "level": 2,
        "slug": slug,
        "country_code": country_code,
        "country_name": _require_non_empty_string(data.get("country_name"), "country_name"),
        "region": _require_non_empty_string(data.get("region"), "region"),
        "language": language,
        "translation_status": translation_status,
        "status": status,
        "collection_overview": _require_non_empty_string(
            data.get("collection_overview"), "collection_overview"
        ),
        "sorting_streams": sorting_streams,
        "special_disposal_rules": _require_string_list(
            data.get("special_disposal_rules"), "special_disposal_rules"
        ),
        "categories_covered": categories_covered,
        "local_variation_disclaimer": _require_non_empty_string(
            data.get("local_variation_disclaimer"), "local_variation_disclaimer"
        ),
        "official_reference_note": _require_non_empty_string(
            data.get("official_reference_note"), "official_reference_note"
        ),
        "created_at": created_at,
        "updated_at": updated_at,
    }


def build_global_resource_document(data: dict[str, Any]) -> dict[str, Any]:
    """Validate and build a document for the 'global_resources' directory collection."""
    slug = _require_non_empty_string(data.get("slug"), "slug").lower()
    if not re.match(SLUG_REGEX, slug):
        raise ValueError("Field 'slug' must be lowercase letters, digits, and hyphens.")

    resource_type = _require_non_empty_string(
        data.get("resource_type"), "resource_type"
    ).lower()
    if resource_type not in VALID_RESOURCE_TYPES:
        raise ValueError(f"Unsupported resource_type '{resource_type}'.")

    guidance_kind = _require_non_empty_string(
        data.get("guidance_kind"), "guidance_kind"
    ).lower()
    if guidance_kind not in VALID_GUIDANCE_KINDS:
        raise ValueError(f"Unsupported guidance_kind '{guidance_kind}'.")

    country_code = _require_non_empty_string(
        data.get("country_code", "GLOBAL"), "country_code"
    ).upper()
    if not re.match(RESOURCE_COUNTRY_CODE_REGEX, country_code):
        raise ValueError("Field 'country_code' must be ISO-2, 'GLOBAL', or 'EU'.")

    language = _require_non_empty_string(data.get("language", "en"), "language").lower()
    if language not in VALID_LANGUAGE_CODES:
        raise ValueError(f"Unsupported language '{language}'.")

    status = _require_non_empty_string(data.get("status", "published"), "status").lower()
    if status not in VALID_PUBLICATION_STATUSES:
        raise ValueError(f"Unsupported publication status '{status}'.")

    official_url = _require_non_empty_string(data.get("official_url"), "official_url")
    if not official_url.startswith("https://"):
        raise ValueError("Field 'official_url' must be an HTTPS URL.")

    last_verified_date = _require_non_empty_string(
        data.get("last_verified_date"), "last_verified_date"
    )
    if not re.match(DATE_YYYY_MM_DD_REGEX, last_verified_date):
        raise ValueError("Field 'last_verified_date' must use YYYY-MM-DD format.")

    waste_categories = _require_string_list(
        data.get("waste_categories"), "waste_categories"
    )
    for cat in waste_categories:
        if cat not in VALID_WASTE_CATEGORIES:
            raise ValueError(f"Unsupported category '{cat}' in 'waste_categories'.")

    now = utc_now()
    created_at = data.get("created_at") or now
    updated_at = data.get("updated_at") or now
    if not isinstance(created_at, datetime) or not isinstance(updated_at, datetime):
        raise ValueError("'created_at' and 'updated_at' must be datetime objects.")

    return {
        "slug": slug,
        "organization_name": _require_non_empty_string(
            data.get("organization_name"), "organization_name"
        ),
        "title": _require_non_empty_string(data.get("title"), "title"),
        "description": _require_non_empty_string(data.get("description"), "description"),
        "resource_type": resource_type,
        "guidance_kind": guidance_kind,
        "waste_categories": waste_categories,
        "country_or_region": _require_non_empty_string(
            data.get("country_or_region"), "country_or_region"
        ),
        "country_code": country_code,
        "language": language,
        "official_url": official_url,
        "last_verified_date": last_verified_date,
        "status": status,
        "created_at": created_at,
        "updated_at": updated_at,
    }


# ------------------------------------------------------------------------------
# MONGODB SERVER-SIDE $jsonSchema VALIDATORS
# ------------------------------------------------------------------------------
_IMAGE_ITEM_SCHEMA: dict[str, Any] = {
    "bsonType": "object",
    "additionalProperties": False,
    "required": ["image_url", "alt_text", "caption", "source_url", "license", "media_status"],
    "properties": {
        "image_url": {"bsonType": ["string", "null"]},
        "alt_text": {"bsonType": "string", "minLength": 1},
        "caption": {"bsonType": "string", "minLength": 1},
        "source_url": {"bsonType": ["string", "null"]},
        "license": {"bsonType": "string", "minLength": 1},
        "media_status": {"enum": list(VALID_MEDIA_STATUSES)},
    },
}

_VIDEO_ITEM_SCHEMA: dict[str, Any] = {
    "bsonType": "object",
    "additionalProperties": False,
    "required": ["video_url", "title", "source", "duration", "media_status"],
    "properties": {
        "video_url": {"bsonType": ["string", "null"]},
        "title": {"bsonType": "string", "minLength": 1},
        "source": {"bsonType": "string", "minLength": 1},
        "duration": {"bsonType": "string", "minLength": 1},
        "media_status": {"enum": list(VALID_MEDIA_STATUSES)},
    },
}

GLOBAL_KNOWLEDGE_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "level",
            "slug",
            "title",
            "category",
            "language",
            "translation_status",
            "status",
            "summary",
            "universal_principles",
            "practical_actions",
            "safety_notes",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "level": {"enum": [1]},
            "slug": {"bsonType": "string", "pattern": SLUG_REGEX},
            "title": {"bsonType": "string", "minLength": 1},
            "category": {"enum": list(VALID_WASTE_CATEGORIES)},
            "language": {"enum": list(VALID_LANGUAGE_CODES)},
            "translation_status": {"enum": list(VALID_TRANSLATION_STATUSES)},
            "status": {"enum": list(VALID_PUBLICATION_STATUSES)},
            "summary": {"bsonType": "string", "minLength": 1},
            "topic_introduction": {"bsonType": "string", "minLength": 1},
            "learning_objectives": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "definition_and_classification": {"bsonType": "string", "minLength": 1},
            "sources_and_causes": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "environmental_impacts": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "human_health_considerations": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "waste_lifecycle": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "prevention_methods": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "universal_principles": {
                "bsonType": "array",
                "minItems": 1,
                "items": {"bsonType": "string", "minLength": 1},
            },
            "practical_actions": {
                "bsonType": "array",
                "minItems": 1,
                "items": {"bsonType": "string", "minLength": 1},
            },
            "safety_notes": {
                "bsonType": "array",
                "items": {"bsonType": "string", "minLength": 1},
            },
            "images": {"bsonType": "array", "items": _IMAGE_ITEM_SCHEMA},
            "tutorial_steps": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["step_number", "title", "instruction", "image"],
                    "properties": {
                        "step_number": {"bsonType": "int", "minimum": 1},
                        "title": {"bsonType": "string", "minLength": 1},
                        "instruction": {"bsonType": "string", "minLength": 1},
                        "image": _IMAGE_ITEM_SCHEMA,
                    },
                },
            },
            "diagrams": {"bsonType": "array", "items": _IMAGE_ITEM_SCHEMA},
            "videos": {"bsonType": "array", "items": _VIDEO_ITEM_SCHEMA},
            "waste_hierarchy_guidance": {
                "bsonType": "object",
                "additionalProperties": False,
                "required": ["reduce", "reuse", "repair", "recycle", "disposal"],
                "properties": {
                    "reduce": {"bsonType": "string", "minLength": 1},
                    "reuse": {"bsonType": "string", "minLength": 1},
                    "repair": {"bsonType": "string", "minLength": 1},
                    "recycle": {"bsonType": "string", "minLength": 1},
                    "disposal": {"bsonType": "string", "minLength": 1},
                },
            },
            "case_studies": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["title", "location", "summary", "outcome", "reference_url"],
                    "properties": {
                        "title": {"bsonType": "string", "minLength": 1},
                        "location": {"bsonType": "string", "minLength": 1},
                        "summary": {"bsonType": "string", "minLength": 1},
                        "outcome": {"bsonType": "string", "minLength": 1},
                        "reference_url": {"bsonType": ["string", "null"]},
                    },
                },
            },
            "facts_and_statistics": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["stat", "source_name", "year", "source_url"],
                    "properties": {
                        "stat": {"bsonType": "string", "minLength": 1},
                        "source_name": {"bsonType": "string", "minLength": 1},
                        "year": {"bsonType": "int", "minimum": 1990},
                        "source_url": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "common_misconceptions": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["myth", "reality"],
                    "properties": {
                        "myth": {"bsonType": "string", "minLength": 1},
                        "reality": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "faqs": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["question", "answer"],
                    "properties": {
                        "question": {"bsonType": "string", "minLength": 1},
                        "answer": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "glossary": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["term", "definition"],
                    "properties": {
                        "term": {"bsonType": "string", "minLength": 1},
                        "definition": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "official_references": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["title", "organization", "url"],
                    "properties": {
                        "title": {"bsonType": "string", "minLength": 1},
                        "organization": {"bsonType": "string", "minLength": 1},
                        "url": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "quiz": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["question", "options", "correct_index", "explanation"],
                    "properties": {
                        "question": {"bsonType": "string", "minLength": 1},
                        "options": {
                            "bsonType": "array",
                            "minItems": 2,
                            "items": {"bsonType": "string", "minLength": 1},
                        },
                        "correct_index": {"bsonType": "int", "minimum": 0},
                        "explanation": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

COUNTRY_GUIDE_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "level",
            "slug",
            "country_code",
            "country_name",
            "region",
            "language",
            "translation_status",
            "status",
            "collection_overview",
            "sorting_streams",
            "special_disposal_rules",
            "categories_covered",
            "local_variation_disclaimer",
            "official_reference_note",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "level": {"enum": [2]},
            "slug": {"bsonType": "string", "pattern": SLUG_REGEX},
            "country_code": {"bsonType": "string", "pattern": COUNTRY_CODE_REGEX},
            "country_name": {"bsonType": "string", "minLength": 1},
            "region": {"bsonType": "string", "minLength": 1},
            "language": {"enum": list(VALID_LANGUAGE_CODES)},
            "translation_status": {"enum": list(VALID_TRANSLATION_STATUSES)},
            "status": {"enum": list(VALID_PUBLICATION_STATUSES)},
            "collection_overview": {"bsonType": "string", "minLength": 1},
            "sorting_streams": {
                "bsonType": "array",
                "minItems": 1,
                "items": {
                    "bsonType": "object",
                    "additionalProperties": False,
                    "required": ["stream_name", "accepts", "notes"],
                    "properties": {
                        "stream_name": {"bsonType": "string", "minLength": 1},
                        "accepts": {"bsonType": "string", "minLength": 1},
                        "notes": {"bsonType": "string", "minLength": 1},
                    },
                },
            },
            "special_disposal_rules": {
                "bsonType": "array",
                "minItems": 1,
                "items": {"bsonType": "string", "minLength": 1},
            },
            "categories_covered": {
                "bsonType": "array",
                "items": {"enum": list(VALID_WASTE_CATEGORIES)},
            },
            "local_variation_disclaimer": {"bsonType": "string", "minLength": 1},
            "official_reference_note": {"bsonType": "string", "minLength": 1},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

GLOBAL_RESOURCES_VALIDATOR: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "additionalProperties": False,
        "required": [
            "slug",
            "organization_name",
            "title",
            "description",
            "resource_type",
            "guidance_kind",
            "waste_categories",
            "country_or_region",
            "country_code",
            "language",
            "official_url",
            "last_verified_date",
            "status",
            "created_at",
            "updated_at",
        ],
        "properties": {
            "_id": {"bsonType": "objectId"},
            "slug": {"bsonType": "string", "pattern": SLUG_REGEX},
            "organization_name": {"bsonType": "string", "minLength": 1},
            "title": {"bsonType": "string", "minLength": 1},
            "description": {"bsonType": "string", "minLength": 1},
            "resource_type": {"enum": list(VALID_RESOURCE_TYPES)},
            "guidance_kind": {"enum": list(VALID_GUIDANCE_KINDS)},
            "waste_categories": {
                "bsonType": "array",
                "minItems": 1,
                "items": {"enum": list(VALID_WASTE_CATEGORIES)},
            },
            "country_or_region": {"bsonType": "string", "minLength": 1},
            "country_code": {"bsonType": "string", "pattern": RESOURCE_COUNTRY_CODE_REGEX},
            "language": {"enum": list(VALID_LANGUAGE_CODES)},
            "official_url": {"bsonType": "string", "minLength": 1},
            "last_verified_date": {"bsonType": "string", "pattern": DATE_YYYY_MM_DD_REGEX},
            "status": {"enum": list(VALID_PUBLICATION_STATUSES)},
            "created_at": {"bsonType": "date"},
            "updated_at": {"bsonType": "date"},
        },
    }
}

# ------------------------------------------------------------------------------
# INDEX SPECIFICATIONS
# ------------------------------------------------------------------------------
GLOBAL_KNOWLEDGE_INDEXES = [
    {"keys": [("slug", ASCENDING)], "name": "uq_global_module_slug", "unique": True},
    {"keys": [("category", ASCENDING)], "name": "idx_global_category", "unique": False},
    {"keys": [("language", ASCENDING), ("status", ASCENDING)], "name": "idx_global_language_status", "unique": False},
    {"keys": [("status", ASCENDING), ("created_at", DESCENDING)], "name": "idx_global_status_created", "unique": False},
]

COUNTRY_GUIDE_INDEXES = [
    {"keys": [("country_code", ASCENDING), ("language", ASCENDING)], "name": "uq_country_guide_country_lang", "unique": True},
    {"keys": [("slug", ASCENDING)], "name": "uq_country_guide_slug", "unique": True},
    {"keys": [("country_code", ASCENDING), ("status", ASCENDING)], "name": "idx_country_code_status", "unique": False},
    {"keys": [("language", ASCENDING), ("status", ASCENDING)], "name": "idx_country_language_status", "unique": False},
    {"keys": [("region", ASCENDING), ("categories_covered", ASCENDING)], "name": "idx_country_region_categories", "unique": False},
]

GLOBAL_RESOURCES_INDEXES = [
    {"keys": [("slug", ASCENDING)], "name": "uq_resource_slug", "unique": True},
    {"keys": [("resource_type", ASCENDING), ("status", ASCENDING)], "name": "idx_resource_type_status", "unique": False},
    {"keys": [("country_code", ASCENDING), ("status", ASCENDING)], "name": "idx_resource_country_status", "unique": False},
    {"keys": [("waste_categories", ASCENDING), ("status", ASCENDING)], "name": "idx_resource_categories_status", "unique": False},
]
