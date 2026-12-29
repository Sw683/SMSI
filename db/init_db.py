"""
db/init_db.py - Idempotent initialization for SMSI's MongoDB collections.

Initializes and safely upgrades:
1. 'global_knowledge_modules' (Level 1 universal education: starter + 4 core + 6 additional modules).
2. 'country_waste_guides' (Level 2 country-specific municipal disposal guides).
3. 'global_resources' (Verified official Global Resource Directory).

Safety guarantees:
- Idempotent: safe to run repeatedly without errors or duplicate documents.
- Non-destructive: NEVER drops collections or deletes existing documents.
- Credential-safe: prints only safe collection counts and statuses, never MONGO_URI.
"""

from typing import Any

from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import OperationFailure, WriteError

from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.ai_schemas import (
    AI_COLLECTION_SPECS,
    AI_GLOBAL_SETTINGS_DOC_ID,
    AI_SETTINGS_COLLECTION,
    build_default_ai_settings_document,
)
from db.community_schemas import COMMUNITY_COLLECTION_SPECS
from db.connection import close_mongo_client, get_database
from db.resources_data import VERIFIED_GLOBAL_RESOURCES
from db.schemas import (
    COUNTRY_GUIDES_COLLECTION,
    COUNTRY_GUIDE_INDEXES,
    COUNTRY_GUIDE_VALIDATOR,
    GLOBAL_KNOWLEDGE_COLLECTION,
    GLOBAL_KNOWLEDGE_INDEXES,
    GLOBAL_KNOWLEDGE_VALIDATOR,
    GLOBAL_RESOURCES_COLLECTION,
    GLOBAL_RESOURCES_INDEXES,
    GLOBAL_RESOURCES_VALIDATOR,
    build_country_guide_document,
    build_global_knowledge_document,
    build_global_resource_document,
    utc_now,
)
from db.seed_data import SAMPLE_COUNTRY_GUIDES, SAMPLE_GLOBAL_MODULES
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER

_CORE_GLOBAL_KEYS = (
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
)

_EXPANDED_ONLY_KEYS = (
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


def ensure_collection_with_validator(
    database: Database,
    collection_name: str,
    validator: dict[str, Any],
) -> tuple[Collection, bool, bool]:
    """
    Create a collection with $jsonSchema validation if missing, or safely attempt
    to update the validator on an existing collection without touching data.
    """
    existing_collections = database.list_collection_names()

    if collection_name not in existing_collections:
        collection = database.create_collection(
            collection_name,
            validator=validator,
            validationLevel="strict",
            validationAction="error",
        )
        return collection, True, True

    try:
        database.command(
            {
                "collMod": collection_name,
                "validator": validator,
                "validationLevel": "strict",
                "validationAction": "error",
            }
        )
        return database[collection_name], False, True
    except OperationFailure as exc:
        if exc.code in (13, 8000) or "collMod" in str(exc):
            return database[collection_name], False, False
        raise


def ensure_indexes(
    collection: Collection,
    index_specs: list[dict[str, Any]],
) -> list[str]:
    """Create each configured index idempotently."""
    created_or_verified = []
    for spec in index_specs:
        # Preserve the 2-keyword signature (name, unique) unless TTL or partial options exist
        # so existing mock-based tests stay compatible.
        extra_kwargs: dict[str, Any] = {}
        if "expireAfterSeconds" in spec:
            extra_kwargs["expireAfterSeconds"] = spec["expireAfterSeconds"]
        if "partialFilterExpression" in spec:
            extra_kwargs["partialFilterExpression"] = spec["partialFilterExpression"]
        index_name = collection.create_index(
            spec["keys"],
            name=spec["name"],
            unique=spec["unique"],
            **extra_kwargs,
        )
        created_or_verified.append(index_name)
    return created_or_verified


def seed_sample_documents(database: Database) -> dict[str, int]:
    """Insert starter educational sample documents only if they do not exist yet."""
    global_col = database[GLOBAL_KNOWLEDGE_COLLECTION]
    country_col = database[COUNTRY_GUIDES_COLLECTION]

    counts = {
        "global_inserted": 0,
        "global_existing": 0,
        "country_inserted": 0,
        "country_existing": 0,
    }

    for raw_module in SAMPLE_GLOBAL_MODULES:
        document = build_global_knowledge_document(raw_module)
        result = global_col.update_one(
            {"slug": document["slug"]},
            {"$setOnInsert": document},
            upsert=True,
        )
        if result.upserted_id is not None:
            counts["global_inserted"] += 1
        else:
            counts["global_existing"] += 1

    for raw_guide in SAMPLE_COUNTRY_GUIDES:
        document = build_country_guide_document(raw_guide)
        result = country_col.update_one(
            {
                "country_code": document["country_code"],
                "language": document["language"],
            },
            {"$setOnInsert": document},
            upsert=True,
        )
        if result.upserted_id is not None:
            counts["country_inserted"] += 1
        else:
            counts["country_existing"] += 1

    return counts


def _upsert_and_enrich_modules(
    target_db: Database,
    module_order: tuple[str, ...],
    module_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Helper to insert or non-destructively enrich a set of educational modules."""
    global_col, _, validator_updated = ensure_collection_with_validator(
        target_db,
        GLOBAL_KNOWLEDGE_COLLECTION,
        GLOBAL_KNOWLEDGE_VALIDATOR,
    )
    ensure_indexes(global_col, GLOBAL_KNOWLEDGE_INDEXES)

    summary = {
        "database": target_db.name,
        "schema_upgraded": validator_updated,
        "modules_inserted": 0,
        "modules_enriched": 0,
        "modules_unchanged": 0,
        "modules_pending_schema": 0,
    }

    for slug in module_order:
        full_doc = build_global_knowledge_document(module_map[slug])
        existing_doc = global_col.find_one({"slug": slug})

        if existing_doc is None:
            try:
                global_col.insert_one(full_doc)
                summary["modules_inserted"] += 1
            except WriteError:
                # Older server validator may reject expanded fields or new category enums
                # until collMod (dbAdmin) runs; fall back to 13-field core insert if allowed.
                core_doc = {key: full_doc[key] for key in _CORE_GLOBAL_KEYS}
                try:
                    global_col.insert_one(core_doc)
                    summary["modules_inserted"] += 1
                except WriteError:
                    summary["modules_pending_schema"] += 1
            continue

        missing_fields = {
            key: full_doc[key]
            for key in _EXPANDED_ONLY_KEYS
            if key in full_doc and key not in existing_doc
        }
        if not missing_fields:
            summary["modules_unchanged"] += 1
            continue

        try:
            missing_fields["updated_at"] = utc_now()
            global_col.update_one({"_id": existing_doc["_id"]}, {"$set": missing_fields})
            summary["modules_enriched"] += 1
        except WriteError:
            summary["modules_unchanged"] += 1

    return summary


def ensure_visual_learning_modules(database: Database | None = None) -> dict[str, Any]:
    """Ensure the 4 core visual learning modules exist in global_knowledge_modules."""
    target_db = database if database is not None else get_database()
    summary = _upsert_and_enrich_modules(target_db, VISUAL_MODULE_ORDER, VISUAL_MODULES)
    summary["total_visual_modules_in_db"] = target_db[
        GLOBAL_KNOWLEDGE_COLLECTION
    ].count_documents({"slug": {"$in": list(VISUAL_MODULE_ORDER)}})
    return summary


def ensure_additional_educational_modules(database: Database | None = None) -> dict[str, Any]:
    """Ensure the 6 additional specialized waste-topic modules are synced when schema permits."""
    target_db = database if database is not None else get_database()
    summary = _upsert_and_enrich_modules(
        target_db, ADDITIONAL_MODULE_ORDER, ADDITIONAL_MODULES
    )
    summary["total_additional_modules_in_db"] = target_db[
        GLOBAL_KNOWLEDGE_COLLECTION
    ].count_documents({"slug": {"$in": list(ADDITIONAL_MODULE_ORDER)}})
    return summary


def ensure_global_resources(database: Database | None = None) -> dict[str, Any]:
    """
    Create the 'global_resources' collection, indexes, and verified official
    organization records idempotently (never deleting or overwriting existing docs).
    """
    target_db = database if database is not None else get_database()
    res_col, newly_created, validator_updated = ensure_collection_with_validator(
        target_db,
        GLOBAL_RESOURCES_COLLECTION,
        GLOBAL_RESOURCES_VALIDATOR,
    )
    indexes = ensure_indexes(res_col, GLOBAL_RESOURCES_INDEXES)

    inserted = 0
    existing = 0
    for raw_resource in VERIFIED_GLOBAL_RESOURCES:
        doc = build_global_resource_document(raw_resource)
        result = res_col.update_one(
            {"slug": doc["slug"]},
            {"$setOnInsert": doc},
            upsert=True,
        )
        if result.upserted_id is not None:
            inserted += 1
        else:
            existing += 1

    return {
        "database": target_db.name,
        "collection": GLOBAL_RESOURCES_COLLECTION,
        "newly_created": newly_created,
        "validator_updated": validator_updated,
        "indexes": indexes,
        "inserted": inserted,
        "existing": existing,
        "total_documents": res_col.count_documents({}),
    }


def initialize_educational_database(
    database: Database | None = None,
    seed_samples: bool = True,
) -> dict[str, Any]:
    """Initialize Level 1 and Level 2 educational collections, indexes, and starter docs."""
    target_db = database if database is not None else get_database()

    global_col, global_created, global_validator_updated = (
        ensure_collection_with_validator(
            target_db,
            GLOBAL_KNOWLEDGE_COLLECTION,
            GLOBAL_KNOWLEDGE_VALIDATOR,
        )
    )
    country_col, country_created, country_validator_updated = (
        ensure_collection_with_validator(
            target_db,
            COUNTRY_GUIDES_COLLECTION,
            COUNTRY_GUIDE_VALIDATOR,
        )
    )

    global_indexes = ensure_indexes(global_col, GLOBAL_KNOWLEDGE_INDEXES)
    country_indexes = ensure_indexes(country_col, COUNTRY_GUIDE_INDEXES)

    seed_counts = (
        seed_sample_documents(target_db)
        if seed_samples
        else {
            "global_inserted": 0,
            "global_existing": 0,
            "country_inserted": 0,
            "country_existing": 0,
        }
    )

    return {
        "database": target_db.name,
        "collections": {
            GLOBAL_KNOWLEDGE_COLLECTION: {
                "newly_created": global_created,
                "validator_updated": global_validator_updated,
                "indexes": global_indexes,
                "total_documents": global_col.count_documents({}),
            },
            COUNTRY_GUIDES_COLLECTION: {
                "newly_created": country_created,
                "validator_updated": country_validator_updated,
                "indexes": country_indexes,
                "total_documents": country_col.count_documents({}),
            },
        },
        "seed_summary": seed_counts,
    }


def ensure_community_database(database: Database | None = None) -> dict[str, Any]:
    """
    Idempotently initialize SMSI Community collections, strict $jsonSchema
    validators, and unique/query/TTL indexes without seeding fake content or
    exposing credentials.
    """
    target_db = database if database is not None else get_database()
    collections_summary: dict[str, dict[str, Any]] = {}

    for col_name, validator, index_specs in COMMUNITY_COLLECTION_SPECS:
        collection, newly_created, validator_updated = ensure_collection_with_validator(
            target_db,
            col_name,
            validator,
        )
        indexes = ensure_indexes(collection, index_specs)
        collections_summary[col_name] = {
            "newly_created": newly_created,
            "validator_updated": validator_updated,
            "indexes": indexes,
            "total_documents": collection.count_documents({}),
        }

    return {
        "database": target_db.name,
        "collections": collections_summary,
    }



def ensure_ai_database(database: Database | None = None) -> dict[str, Any]:
    """
    Idempotently initialize SMSI AI collections (ai_usage, ai_settings, ai_logs),
    strict $jsonSchema validators, indexes, and default ai_settings singleton
    without overwriting existing configuration or documents.
    """
    target_db = database if database is not None else get_database()
    collections_summary: dict[str, dict[str, Any]] = {}

    for col_name, validator, index_specs in AI_COLLECTION_SPECS:
        collection, newly_created, validator_updated = ensure_collection_with_validator(
            target_db,
            col_name,
            validator,
        )
        indexes = ensure_indexes(collection, index_specs)
        collections_summary[col_name] = {
            "newly_created": newly_created,
            "validator_updated": validator_updated,
            "indexes": indexes,
            "total_documents": collection.count_documents({}),
        }

    if collections_summary[AI_SETTINGS_COLLECTION]["validator_updated"]:
        settings_result = target_db[AI_SETTINGS_COLLECTION].update_one(
            {"_id": AI_GLOBAL_SETTINGS_DOC_ID},
            {"$setOnInsert": build_default_ai_settings_document()},
            upsert=True,
        )
        default_seeded = settings_result.upserted_id is not None
    else:
        default_seeded = False

    collections_summary[AI_SETTINGS_COLLECTION]["total_documents"] = target_db[
        AI_SETTINGS_COLLECTION
    ].count_documents({})
    collections_summary[AI_SETTINGS_COLLECTION]["default_seeded"] = default_seeded

    all_validators_updated = all(
        info["validator_updated"] for info in collections_summary.values()
    )
    summary: dict[str, Any] = {
        "database": target_db.name,
        "collections": collections_summary,
        "all_validators_updated": all_validators_updated,
    }
    if not all_validators_updated:
        summary["required_privilege"] = "collMod (dbAdmin)"
        summary["migration_warning"] = (
            "One or more existing AI collection validators could not be updated because "
            "collMod requires dbAdmin privileges. On existing databases, rerun "
            "python -m db.init_db with temporary dbAdmin privileges; for a fresh staging "
            "database, run python -m db.init_db once during initial setup."
        )
    return summary


if __name__ == "__main__":
    summary = initialize_educational_database(seed_samples=True)
    visual_summary = ensure_visual_learning_modules()
    additional_summary = ensure_additional_educational_modules()
    resources_summary = ensure_global_resources()
    community_summary = ensure_community_database()
    ai_summary = ensure_ai_database()

    print("SMSI Educational & Global Resources Database Initialization")
    print("-----------------------------------------------------------")
    print(f"Database : {summary['database']}")
    for name, info in summary["collections"].items():
        print(
            f"- {name}: created={info['newly_created']}, "
            f"docs={info['total_documents']}, indexes={len(info['indexes'])}"
        )
    print(f"Seed summary       : {summary['seed_summary']}")
    print(f"Visual summary     : {visual_summary}")
    print(f"Additional summary : {additional_summary}")
    print(f"Resources summary  : {resources_summary}")
    print("Community collections:")
    for name, info in community_summary["collections"].items():
        print(
            f"- {name}: created={info['newly_created']}, "
            f"docs={info['total_documents']}, indexes={len(info['indexes'])}"
        )
    print("AI collections:")
    for name, info in ai_summary["collections"].items():
        print(f"- {name}: created={info['newly_created']}, docs={info['total_documents']}, indexes={len(info['indexes'])}")
    close_mongo_client()
