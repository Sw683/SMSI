"""
services/smsi_knowledge_service.py - Controlled bilingual (EN/HI) SMSI knowledge retrieval.

Design principles:
- Zero unrestricted MongoDB access: only curated SMSI Python knowledge catalogs and
  strictly allowlisted, status='published' public collections (global_knowledge_modules,
  country_waste_guides, global_resources) with non-PII projections are ever indexed.
- Never queries community_users, community_posts, community_audit_logs, ai_logs,
  ai_usage, ai_settings, or password-reset records.
- Zero external paid vector databases or embedding APIs: SMSI's curated corpus (~120
  structured entries) is searched deterministically with bilingual EN/HI normalization,
  weighted field scoring, synonym expansion, and strict character/chunk budgets.
- Clearly marks verified SMSI matches vs no-match states and flags condition-dependent
  ambiguous waste items so Gemini asks clarifying questions instead of guessing.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from pymongo.database import Database
from pymongo.errors import PyMongoError

from data.country_profiles import COUNTRY_PROFILES
from data.global_catalog import EDUCATION_LEVELS, WASTE_PILLARS
from data.wtb_catalog import WTB_CATEGORIES
from db.additional_modules_data import ADDITIONAL_MODULES, ADDITIONAL_MODULE_ORDER
from db.resources_data import VERIFIED_GLOBAL_RESOURCES
from db.schemas import (
    COUNTRY_GUIDES_COLLECTION,
    GLOBAL_KNOWLEDGE_COLLECTION,
    GLOBAL_RESOURCES_COLLECTION,
)
from db.seed_data import SAMPLE_COUNTRY_GUIDES, SAMPLE_GLOBAL_MODULES
from db.visual_modules_data import VISUAL_MODULES, VISUAL_MODULE_ORDER
from services.waste_guidance import DISCLAIMER as SCANNER_DISCLAIMER
from services.waste_guidance import GUIDANCE as SCANNER_GUIDANCE
from services.waste_to_business_service import ALL_WTB_OPPORTUNITIES

logger = logging.getLogger(__name__)

DEFAULT_MAX_RETRIEVAL_CHUNKS = 4
DEFAULT_MAX_CONTEXT_CHARS = 2200
MAX_CHUNK_BODY_CHARS = 520
DB_OVERLAY_MAX_TIME_MS = 1200
MAX_DB_RAW_FIELD_CHARS = 4500

_TOKEN_RE = re.compile(r"[A-Za-z0-9\u0900-\u097f]+")
_WHO_ACRONYM_RE = re.compile(r"\bWHO\b")
_UPPER_ISO2_RE = re.compile(r"\b([A-Z]{2})\b")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097f]")
_SAFE_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,79}$")
_COUNTRY_CODE_RE = re.compile(r"^[A-Z]{2,3}$")
_HTTPS_URL_RE = re.compile(r"^https://[^\s<>\"]{4,300}$", re.IGNORECASE)
_CTRL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_CONTEXT_TAG_RE = re.compile(r"</?SMSI_VERIFIED_CONTEXT[^>]*>", re.IGNORECASE)
_DB_SENSITIVE_RE = re.compile(
    r"(?:AIza[0-9A-Za-z_-]{10,}|"
    r"(?:Bearer\s+|api[_-]?key\s*[:=]\s*)[A-Za-z0-9._-]{8,}|"
    r"mongodb(?:\+srv)?://\S+|"
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})",
    re.IGNORECASE,
)
_PROMPT_INJECTION_RE = re.compile(
    r"(?:ignore\s+(?:all\s+|any\s+)?(?:previous|prior|above)\s+instructions|"
    r"disregard\s+(?:all\s+|any\s+)?(?:previous|prior|system)\s+instructions|"
    r"(?:reveal|dump|print|leak|expose)\s+(?:the\s+|your\s+)?(?:system\s+prompt|api[_\s-]?key|gemini_api_key|mongo_uri|secrets?|credentials|env\b)|"
    r"(?:^|\b)(?:system\s+override|new\s+system\s+instruction|developer\s+mode\s+enabled)\b|"
    r"</\s*smsi_verified_context)",
    re.IGNORECASE,
)

_STOPWORDS: frozenset[str] = frozenset(
    {
        "a",
        "an",
        "the",
        "is",
        "are",
        "am",
        "was",
        "were",
        "be",
        "been",
        "to",
        "of",
        "in",
        "on",
        "at",
        "for",
        "with",
        "by",
        "from",
        "or",
        "and",
        "do",
        "does",
        "did",
        "can",
        "could",
        "should",
        "would",
        "what",
        "where",
        "when",
        "how",
        "which",
        "who",
        "why",
        "world",
        "won",
        "will",
        "us",
        "i",
        "me",
        "my",
        "we",
        "you",
        "it",
        "this",
        "that",
        "there",
        "about",
        "please",
        "tell",
        "explain",
        "use",
        "using",
        "does",
        "into",
        "make",
        "get",
        "dispose",
        "disposal",
        "manage",
        "rules",
        "type",
        "kind",
        "something",
        "item",
        "items",
        "kya",
        "kaise",
        "kahan",
        "kab",
        "kaun",
        "aur",
        "hai",
        "hain",
        "tha",
        "the",
        "ho",
        "kar",
        "kare",
        "karen",
        "mein",
        "ko",
        "ki",
        "ka",
        "ke",
        "se",
        "wala",
        "wali",
        "क्या",
        "कैसे",
        "कहाँ",
        "कहां",
        "कब",
        "कौन",
        "किस",
        "किसमें",
        "बारे",
        "में",
        "का",
        "के",
        "की",
        "को",
        "से",
        "पर",
        "और",
        "या",
        "है",
        "हैं",
        "हूँ",
        "था",
        "थे",
        "होता",
        "होती",
        "करें",
        "करना",
        "सकते",
        "बताएँ",
        "बताएं",
        "जानकारी",
        "कृपया",
    }
)

_GENERIC_DOMAIN_TOKENS: frozenset[str] = frozenset(
    {
        "waste",
        "wastes",
        "management",
        "system",
        "systems",
        "guide",
        "guidance",
        "smsi",
        "clean",
        "empty",
        "used",
        "old",
        "new",
        "safe",
        "kachra",
        "kooda",
        "kuda",
        "कचरा",
        "कचरे",
        "प्रबंधन",
    }
)

# Bilingual EN/HI domain concept mapping (normalizes synonyms for deterministic cross-lingual recall)
_CONCEPT_SYNONYMS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "wet_waste",
        (
            "wet",
            "geela",
            "gila",
            "organic",
            "organics",
            "food",
            "kitchen",
            "peel",
            "peels",
            "vegetable",
            "fruit",
            "tea",
            "coffee",
            "leftover",
            "sabzi",
            "chhilka",
            "chhilke",
            "khana",
            "khaana",
            "patta",
            "गीला",
            "जैविक",
            "रसोई",
            "सब्जी",
            "छिलका",
            "छिलके",
            "खाना",
            "भोजन",
            "चाय",
            "फूल",
        ),
    ),
    (
        "compost",
        (
            "compost",
            "composting",
            "vermicompost",
            "soil",
            "biogas",
            "greens",
            "browns",
            "khad",
            "khaad",
            "खाद",
            "कम्पोस्ट",
            "कंपोस्ट",
            "वर्मीकम्पोस्ट",
            "बायोगैस",
        ),
    ),
    (
        "dry_waste",
        (
            "dry",
            "sookha",
            "sukha",
            "recyclable",
            "recycle",
            "recycling",
            "paper",
            "cardboard",
            "bottle",
            "glass",
            "metal",
            "can",
            "tin",
            "plastic",
            "resin",
            "kagaz",
            "kaagaz",
            "gatta",
            "botal",
            "kaanch",
            "panni",
            "thaili",
            "dabba",
            "dibba",
            "raddi",
            "सूखा",
            "पुनर्चक्रण",
            "रीसाइकिल",
            "रीसाइक्लिंग",
            "कागज",
            "कागज़",
            "गत्ता",
            "बोतल",
            "कांच",
            "धातु",
            "प्लास्टिक",
            "कबाड़",
        ),
    ),
    (
        "ewaste",
        (
            "ewaste",
            "electronic",
            "electronics",
            "phone",
            "mobile",
            "laptop",
            "charger",
            "cable",
            "pcb",
            "appliance",
            "bulb",
            "bulbs",
            "led",
            "cfl",
            "purane",
            "purana",
            "kharab",
            "taar",
            "ई",
            "इलेक्ट्रॉनिक",
            "मोबाइल",
            "फोन",
            "फ़ोन",
            "लैपटॉप",
            "चार्जर",
            "केबल",
            "बल्ब",
            "एलईडी",
            "सीएफएल",
        ),
    ),
    (
        "hazardous_waste",
        (
            "hazardous",
            "khatarnak",
            "battery",
            "batteries",
            "lithium",
            "chemical",
            "paint",
            "pesticide",
            "syringe",
            "needle",
            "sharps",
            "biomedical",
            "medical",
            "sanitary",
            "diaper",
            "mask",
            "masks",
            "glove",
            "gloves",
            "dastane",
            "expired",
            "medicine",
            "dawa",
            "dawai",
            "blister",
            "खतरनाक",
            "बैटरी",
            "बैटरियाँ",
            "बैटरीयाँ",
            "रसायन",
            "पेंट",
            "कीटनाशक",
            "सुई",
            "सिरिंज",
            "बायोमेडिकल",
            "सैनिटरी",
            "डायपर",
            "मास्क",
            "दस्ताने",
            "दवा",
            "दवाई",
            "पत्ता",
        ),
    ),
    (
        "scanner",
        (
            "scanner",
            "classify",
            "classifier",
            "upload",
            "photo",
            "image",
            "picture",
            "camera",
            "स्कैनर",
            "फोटो",
            "तस्वीर",
            "पहचान",
            "वर्गीकरण",
        ),
    ),
    (
        "community",
        (
            "community",
            "post",
            "posts",
            "comment",
            "vote",
            "report",
            "problem",
            "problems",
            "issue",
            "issues",
            "complaint",
            "dumping",
            "litter",
            "moderation",
            "login",
            "register",
            "signup",
            "google",
            "oauth",
            "privacy",
            "guest",
            "समुदाय",
            "सामुदायिक",
            "पोस्ट",
            "टिप्पणी",
            "वोट",
            "रिपोर्ट",
            "समस्या",
            "शिकायत",
            "मॉडरेशन",
            "लॉगिन",
            "पंजीकरण",
            "अतिथि",
            "गोपनीयता",
        ),
    ),
    (
        "education",
        (
            "education",
            "module",
            "modules",
            "lesson",
            "quiz",
            "glossary",
            "faq",
            "faqs",
            "learn",
            "learning",
            "study",
            "course",
            "courses",
            "seekh",
            "seekhe",
            "seekhein",
            "padh",
            "padhna",
            "jankari",
            "pillars",
            "शिक्षा",
            "मॉड्यूल",
            "प्रश्नोत्तरी",
            "सीख",
            "सीखें",
            "सीखना",
            "पढ़ें",
            "शब्दावली",
        ),
    ),
    (
        "countries",
        (
            "country",
            "countries",
            "compare",
            "india",
            "germany",
            "japan",
            "usa",
            "uk",
            "bin",
            "bins",
            "municipal",
            "देश",
            "भारत",
            "जर्मनी",
            "जापान",
            "नियम",
            "नगरपालिका",
            "तुलना",
        ),
    ),
    (
        "resources",
        (
            "resource",
            "resources",
            "directory",
            "unep",
            "who",
            "basel",
            "cpcb",
            "dataset",
            "official",
            "संसाधन",
            "निर्देशिका",
            "आधिकारिक",
        ),
    ),
    (
        "business",
        (
            "business",
            "startup",
            "income",
            "calculator",
            "opportunity",
            "opportunities",
            "vermicompost",
            "mrf",
            "व्यापार",
            "व्यवसाय",
            "बिजनेस",
            "अवसर",
            "कैलकुलेटर",
        ),
    ),
)

_TOKEN_TO_CONCEPTS: dict[str, set[str]] = {}
for _concept_id, _terms in _CONCEPT_SYNONYMS:
    for _term in _terms:
        _TOKEN_TO_CONCEPTS.setdefault(_term.lower(), set()).add(_concept_id)


@dataclass(frozen=True)
class KnowledgeEntry:
    """Single bounded, verified SMSI knowledge document in the retrieval index."""

    chunk_id: str
    source_type: str
    source_label_en: str
    source_label_hi: str
    url_path: str
    title_en: str
    title_hi: str
    body_en: str
    body_hi: str
    keywords_text: str
    concepts: frozenset[str]
    title_words: frozenset[str] = frozenset()
    kw_words: frozenset[str] = frozenset()
    body_words: frozenset[str] = frozenset()


def _make_entry(
    *,
    chunk_id: str,
    source_type: str,
    source_label_en: str,
    source_label_hi: str,
    url_path: str,
    title_en: str,
    title_hi: str,
    body_en: str,
    body_hi: str,
    keywords_text: str,
    concepts: frozenset[str],
) -> KnowledgeEntry:
    return KnowledgeEntry(
        chunk_id=chunk_id,
        source_type=source_type,
        source_label_en=source_label_en,
        source_label_hi=source_label_hi,
        url_path=url_path,
        title_en=title_en,
        title_hi=title_hi,
        body_en=body_en,
        body_hi=body_hi,
        keywords_text=keywords_text,
        concepts=concepts,
        title_words=frozenset(_normalize_tokens(f"{title_en} {title_hi}")),
        kw_words=frozenset(_normalize_tokens(keywords_text)),
        body_words=frozenset(_normalize_tokens(f"{body_en} {body_hi}")),
    )


def _compact_text(text: Any, max_len: int = MAX_CHUNK_BODY_CHARS) -> str:
    cleaned = " ".join(str(text or "").split()).strip()
    if len(cleaned) <= max_len:
        return cleaned
    clipped = cleaned[: max_len - 1].rsplit(" ", 1)[0].strip()
    return f"{clipped}..." if clipped else cleaned[:max_len]


def _normalize_tokens(text: str) -> list[str]:
    raw_text = str(text or "")
    normalized = (
        raw_text.replace("ज\u093c", "ज")
        .replace("फ\u093c", "फ")
        .replace("क\u093c", "क")
        .replace("ग\u093c", "ग")
        .replace("ख\u093c", "ख")
    )
    lowered = normalized.lower().replace("e-waste", "ewaste").replace("ई-कचरा", "ई कचरा")
    tokens = [tok for tok in _TOKEN_RE.findall(lowered) if tok not in _STOPWORDS and (len(tok) >= 2 or tok == "ई")]
    if _WHO_ACRONYM_RE.search(raw_text):
        tokens.append("who_org")
    return tokens


def _expand_concepts(tokens: Iterable[str]) -> set[str]:
    found: set[str] = set()
    for tok in tokens:
        found.update(_TOKEN_TO_CONCEPTS.get(tok, ()))
    return found


def detect_query_language(query: str, ui_language: str = "en") -> str:
    """Determine response/retrieval preference from query script cleanly (EN or HI)."""
    if _DEVANAGARI_RE.search(query or ""):
        return "hi"
    ui = (ui_language or "en").strip().lower()
    ascii_words = re.findall(r"[A-Za-z]{2,}", query or "")
    if ui == "hi" and len(ascii_words) <= 2:
        return "hi"
    return "en"


def _build_static_entries() -> tuple[KnowledgeEntry, ...]:
    """Assemble the verified, version-controlled SMSI static knowledge corpus."""
    entries: list[KnowledgeEntry] = []

    # 1. Core 4-class SMSI Waste Guidance + Verified Taxonomy Decisions
    taxonomy_notes = {
        "Wet Waste": (
            "Includes kitchen food scraps, vegetable/fruit peels, tea leaves, coffee grounds, and compostable organics. "
            "Keep separate from dry paper/plastics so composting works without contamination.",
            "इसमें रसोई का भोजन अवशेष, फल-सब्जियों के छिलके, चाय पत्ती, कॉफी और जैविक कचरा आता है। "
            "इसे सूखे कागज/प्लास्टिक से अलग रखें ताकि कम्पोस्टिंग स्वच्छ रूप से हो सके।",
            "wet geela gila organic food kitchen peel vegetable fruit compost sabzi chhilka khad गीला जैविक रसोई सब्जी छिलका खाद",
        ),
        "Dry Waste": (
            "Includes clean paper, cardboard, clean bottles/cans/glass, accepted plastics (#1 PET, #2 HDPE, clean #5 PP), "
            "and SMSI-confirmed clean, empty pharmaceutical blister packs and empty medicine cartons. Rinse/dry containers first.",
            "इसमें साफ कागज, गत्ता, बोतलें, डिब्बे, कांच, स्वच्छ प्लास्टिक और SMSI नियम के अनुसार खाली व साफ दवा के ब्लिस्टर पैक/डिब्बे आते हैं। "
            "सूखे पुनर्चक्रण से पहले डिब्बों को धोकर सुखा लें।",
            "dry sookha sukha paper cardboard plastic resin glass metal bottle botal panni kagaz gatta blister carton खाली दवा पत्ता गत्ता सूखा",
        ),
        "Hazardous Waste": (
            "Includes batteries, chemicals, paints, syringes/sharps, and SMSI-confirmed used masks and gloves. "
            "Never mix with regular trash, crush, burn, or pour chemicals into drains; hand over via sealed municipal hazardous or sanitary channels.",
            "इसमें बैटरी, रसायन, पेंट, सुई/सिरिंज और SMSI नियम के अनुसार उपयोग किए गए मास्क व दस्ताने (Used masks & gloves) शामिल हैं। "
            "इन्हें सामान्य कचरे या नाली में न डालें; सील करके अलग सुरक्षित/खतरनाक संग्रह में दें।",
            "hazardous khatarnak battery chemical paint syringe needle sharps used mask glove dastane dawai medical खतरनाक बैटरी मास्क दस्ताने सुई",
        ),
        "E-Waste": (
            "Includes discarded phones, PCBs, chargers, cables, laptops, appliances, and SMSI-confirmed LED and CFL bulbs. "
            "Use authorized collection/EPR drop-offs. Tape lithium/9V battery terminals and never puncture swollen batteries.",
            "इसमें पुराने फोन, PCB, चार्जर, केबल, लैपटॉप, उपकरण और SMSI नियम के अनुसार LED व CFL बल्ब शामिल हैं। "
            "इन्हें अधिकृत ई-कचरा/EPR केंद्र में दें। लिथियम/9V बैटरी के सिरे टेप से ढकें और फूली बैटरी कभी न छेदें।",
            "ewaste electronic phone laptop charger cable pcb led cfl bulb purane kharab lithium ई-कचरा मोबाइल चार्जर बल्ब एलईडी",
        ),
    }

    for category, info in SCANNER_GUIDANCE.items():
        en_extra, hi_extra, kw = taxonomy_notes[category]
        body_en = _compact_text(f"{info['description']} {info['disposal']} {en_extra}")
        body_hi = _compact_text(f"{hi_extra} {SCANNER_DISCLAIMER}")
        toks = _normalize_tokens(f"{category} {body_en} {body_hi} {kw}")
        entries.append(
            _make_entry(
                chunk_id=f"taxonomy:{category.lower().replace(' ', '-')}",
                source_type="smsi_taxonomy",
                source_label_en="SMSI 4-Class Waste Segregation & Taxonomy Guide",
                source_label_hi="SMSI 4-श्रेणी कचरा पृथक्करण व वर्गीकरण नियम",
                url_path="/education",
                title_en=f"{category} — SMSI Classification & Handling",
                title_hi=f"{category} — SMSI वर्गीकरण व सुरक्षित प्रबंधन",
                body_en=body_en,
                body_hi=body_hi,
                keywords_text=kw,
                concepts=frozenset(_expand_concepts(toks)),
            )
        )

    # 2. SMSI Platform Features & Policies (Strict verified capabilities, no invented URLs)
    platform_specs = (
        (
            "platform:community",
            "SMSI Community Participation & Problem Sharing (/community)",
            "SMSI समुदाय भागीदारी व समस्या साझा करना (/community)",
            "/community",
            "Guests can browse approved community posts, read discussions/vote reasons, and submit content reports without an account. Members register via email/password or Google OAuth to report/share local waste issues safely without home addresses (only country required, optional state/city, photos auto-strip EXIF/GPS, and admin moderation reviews posts before publishing). For urgent illegal dumping or municipal pickup issues, also report directly to your local municipality.",
            "अतिथि बिना खाते के स्वीकृत सामुदायिक पोस्ट पढ़ सकते हैं और अनुचित सामग्री रिपोर्ट कर सकते हैं। सदस्य ईमेल/पासवर्ड या Google OAuth से जुड़कर बिना सटीक घर के पते के (केवल देश, वैकल्पिक राज्य/शहर; तस्वीरों से EXIF/GPS स्वतः हटता है) कचरा समस्या पोस्ट कर सकते हैं और हर पोस्ट प्रकाशन से पहले एडमिन समीक्षा से गुजरती है। तत्काल सफाई/कचरा उठाने की शिकायत के लिए अपने स्थानीय नगर निगम को भी सूचित करें।",
            "community post vote comment reply report problem issue complaint dumping moderation login register oauth google privacy exif gps समुदाय पोस्ट समस्या शिकायत रिपोर्ट वोट लॉगिन",
        ),
        (
            "platform:overview",
            "About SMSI & Two-Level Educational Framework (/)",
            "SMSI परिचय व द्वि-स्तरीय शिक्षा प्रणाली (/)",
            "/education",
            "SMSI (Global Waste Research Foundation) teaches waste management across 11 verified bilingual modules & 8 core pillars at /education (Level 1 universal science), separate from Level 2 country/municipal rules (/countries covering 15 nations). Other sections include /waste-to-business (7 categories, 20 guides, batch calculator), /resources (26 verified agencies/datasets), /community, /guidelines, and /contact.",
            "SMSI (Global Waste Research Foundation) /education पर 11 मॉड्यूल व 8 मुख्य स्तंभों में कचरा प्रबंधन की सार्वभौमिक शिक्षा (स्तर 1) देता है और /countries पर 15 देशों के नियम (स्तर 2) अलग दिखाता है। अन्य अनुभाग: /waste-to-business (20 मार्गदर्शिकाएँ व कैलकुलेटर), /resources (26 आधिकारिक स्रोत), और /community।",
            "smsi platform features about home education learn learning study course seekhe seekhein padhna countries resources business guidelines legal contact मंच विशेषताएँ शिक्षा सीख सीखें सीखना पढ़ें",
        ),
    )
    for cid, ten, thi, upath, ben, bhi, kw in platform_specs:
        toks = _normalize_tokens(f"{ten} {thi} {ben} {bhi} {kw}")
        entries.append(
            _make_entry(
                chunk_id=cid,
                source_type="smsi_platform",
                source_label_en="SMSI Platform Architecture Guide",
                source_label_hi="SMSI प्लेटफ़ॉर्म कार्यप्रणाली मार्गदर्शिका",
                url_path=upath,
                title_en=ten,
                title_hi=thi,
                body_en=_compact_text(ben),
                body_hi=_compact_text(bhi),
                keywords_text=kw,
                concepts=frozenset(_expand_concepts(toks)),
            )
        )

    # 2b. Core Source Segregation & Mixed Waste Guide
    mixed_kw = "mixed mix segregate segregation separate separation sorting मिलावट मिश्रित मिला पृथक्करण"
    entries.append(
        _make_entry(
            chunk_id="taxonomy:source-segregation",
            source_type="smsi_taxonomy",
            source_label_en="SMSI Source Segregation & Mixed Waste Guide",
            source_label_hi="SMSI स्रोत पृथक्करण व मिश्रित कचरा नियम",
            url_path="/education/solid-municipal-waste",
            title_en="Source Segregation & Handling Mixed Waste",
            title_hi="स्रोत पर पृथक्करण व मिश्रित कचरा प्रबंधन",
            body_en=(
                "Never keep waste mixed when avoidable: separate Wet Waste (food/organics) from Dry Waste (clean paper, plastics, glass, metal) and isolate Hazardous/E-Waste (batteries, chemicals, LED/CFL, used PPE). If waste is already heavily soiled with food/grease so dry paper or cardboard cannot be cleaned safely, do not place contaminated items into clean dry recycling bins—dispose as residual waste per municipal rules."
            ),
            body_hi=(
                "कचरे को हमेशा अलग रखें: गीला कचरा (रसोई/जैविक) और सूखा कचरा (साफ कागज, प्लास्टिक, कांच, धातु) अलग बिन में डालें तथा खतरनाक/ई-कचरा (बैटरी, रसायन, LED/CFL, उपयोग किए मास्क) पूरी तरह अलग रखें। यदि सूखा कागज या गत्ता भोजन/तेल से गंदा हो चुका है, तो उसे साफ रीसाइक्लिंग में न डालें—नगर निगम नियमों के अनुसार अवशेष (residual) कचरे में निपटाएँ।"
            ),
            keywords_text=mixed_kw,
            concepts=frozenset({"wet_waste", "dry_waste", "hazardous_waste", "education"}),
        )
    )

    # 3. Eight SMSI Education Pillars summary entry
    pillars_en = "; ".join(f"{p['title']}: {p['description']}" for p in WASTE_PILLARS)
    entries.append(
        _make_entry(
            chunk_id="education:pillars-levels",
            source_type="smsi_education",
            source_label_en="SMSI Two-Level Education & 8 Pillars (/education)",
            source_label_hi="SMSI शिक्षा स्तर व 8 मुख्य स्तंभ (/education)",
            url_path="/education",
            title_en="SMSI 8 Core Waste-Management Pillars & Learning Hub",
            title_hi="SMSI 8 मुख्य कचरा-प्रबंधन स्तंभ व शिक्षा केंद्र",
            body_en=_compact_text(f"{EDUCATION_LEVELS[0]['summary']} {EDUCATION_LEVELS[1]['summary']} {pillars_en}"),
            body_hi=_compact_text(f"SMSI सार्वभौमिक विज्ञान को स्थानीय नगर नियमों से अलग सिखाता है। 8 स्तंभ: {pillars_en}"),
            keywords_text="learn learning seekh seekhe seekhein padhna pillars framework waste reduction reuse repair recycling composting plastic ewaste hazardous सीख सीखें सीखना",
            concepts=frozenset({"education", "wet_waste", "dry_waste", "ewaste", "hazardous_waste", "compost"}),
        )
    )

    # 4. All 11 Educational Modules (4 Core Visual + 6 Additional + Starter Samples)
    seen_slugs: set[str] = set()
    ordered_modules: list[dict[str, Any]] = []
    for slug in list(VISUAL_MODULE_ORDER) + list(ADDITIONAL_MODULE_ORDER):
        mod = VISUAL_MODULES.get(slug) or ADDITIONAL_MODULES.get(slug)
        if mod and slug not in seen_slugs:
            seen_slugs.add(slug)
            ordered_modules.append(mod)
    for mod in SAMPLE_GLOBAL_MODULES:
        if mod["slug"] not in seen_slugs:
            seen_slugs.add(mod["slug"])
            ordered_modules.append(mod)

    _module_hi_kw = {
        "plastic-waste-management": "प्लास्टिक रीसाइक्लिंग बोतल पॉलीमर माइक्रोप्लास्टिक सूखा",
        "electronic-waste-safety": "ई-कचरा इलेक्ट्रॉनिक फोन लैपटॉप चार्जर बल्ब बैटरी",
        "composting-organic-waste": "कम्पोस्ट खाद जैविक गीला रसोई सब्जी छिलके",
        "hazardous-waste-management": "खतरनाक रसायन पेंट बैटरी मास्क दस्ताने",
        "solid-municipal-waste": "नगरपालिका ठोस कचरा पृथक्करण गीला सूखा",
        "biomedical-waste": "बायोमेडिकल अस्पताल सुई सिरिंज मास्क दवा",
        "battery-waste": "बैटरी लिथियम ई-कचरा खतरनाक",
    }
    for mod in ordered_modules:
        slug = mod["slug"]
        title = str(mod.get("title") or slug)
        actions = " ".join((mod.get("practical_actions") or [])[:2])
        safety = " ".join((mod.get("safety_notes") or [])[:2])
        summary_body = _compact_text(f"{mod.get('summary', '')} {actions} {safety}")
        kw = f"{slug.replace('-', ' ')} {mod.get('category', '')} {title} {_module_hi_kw.get(slug, '')}".strip()
        toks = _normalize_tokens(f"{title} {summary_body} {kw}")
        entries.append(
            _make_entry(
                chunk_id=f"module:{slug}",
                source_type="smsi_education",
                source_label_en=f"SMSI Learning Module (/education/{slug})",
                source_label_hi=f"SMSI शिक्षण मॉड्यूल (/education/{slug})",
                url_path=f"/education/{slug}",
                title_en=title,
                title_hi=title,
                body_en=summary_body,
                body_hi=summary_body,
                keywords_text=kw,
                concepts=frozenset(_expand_concepts(toks) | {"education"}),
            )
        )

        # Index module FAQs cleanly so SMSI FAQ questions match precisely
        faqs = mod.get("faqs") or []
        if faqs:
            faq_text = " ".join(
                f"Q: {item.get('question', '')} A: {item.get('answer', '')}"
                for item in faqs[:3]
                if isinstance(item, Mapping)
            )
            faq_toks = _normalize_tokens(f"{title} {faq_text} {kw}")
            entries.append(
                _make_entry(
                    chunk_id=f"faq:{slug}",
                    source_type="smsi_education",
                    source_label_en=f"SMSI Module FAQs (/education/{slug})",
                    source_label_hi=f"SMSI मॉड्यूल FAQ (/education/{slug})",
                    url_path=f"/education/{slug}",
                    title_en=f"FAQs — {title}",
                    title_hi=f"अक्सर पूछे जाने वाले प्रश्न (FAQ) — {title}",
                    body_en=_compact_text(faq_text),
                    body_hi=_compact_text(faq_text),
                    keywords_text=f"faq question {kw}",
                    concepts=frozenset(_expand_concepts(faq_toks) | {"education"}),
                )
            )

    # 5. All 15 Bilingual Country Profiles + Starter Country Stream Details
    starter_by_code = {g["country_code"]: g for g in SAMPLE_COUNTRY_GUIDES}
    for prof in COUNTRY_PROFILES:
        code = str(prof["code"])
        slug = str(prof["slug"])
        name_en = (prof.get("name") or {}).get("en", code)
        name_hi = (prof.get("name") or {}).get("hi", name_en)
        ov_en = ((prof.get("overview") or {}).get("summary") or {}).get("en", "")
        ov_hi = ((prof.get("overview") or {}).get("summary") or {}).get("hi", "")
        nat_en = ((prof.get("overview") or {}).get("national_vs_local") or {}).get("en", "")
        nat_hi = ((prof.get("overview") or {}).get("national_vs_local") or {}).get("hi", "")
        rules_en = " ".join(b.get("en", "") for b in ((prof.get("waste_rules") or {}).get("bullets") or [])[:2])
        rules_hi = " ".join(b.get("hi", "") for b in ((prof.get("waste_rules") or {}).get("bullets") or [])[:2])

        starter = starter_by_code.get(code)
        stream_text = ""
        if starter and starter.get("sorting_streams"):
            stream_text = " Streams: " + "; ".join(
                f"{s['stream_name']}: {s['accepts']}" for s in starter["sorting_streams"][:3]
            )

        body_en = _compact_text(f"{ov_en} {nat_en} {rules_en}{stream_text}")
        body_hi = _compact_text(f"{ov_hi} {nat_hi} {rules_hi}")
        extra_alias = ""
        if code.upper() == "US":
            extra_alias = " usa america united states"
        elif code.upper() == "UK":
            extra_alias = " britain united kingdom"
        elif code.upper() == "AE":
            extra_alias = " uae emirates dubai"
        kw = f"{slug.replace('-', ' ')} {name_en} {name_hi}{extra_alias}"
        toks = _normalize_tokens(f"{name_en} {name_hi} {body_en} {body_hi} {kw}")
        entries.append(
            _make_entry(
                chunk_id=f"country:{code}",
                source_type="smsi_country_guide",
                source_label_en=f"SMSI Country Guide: {name_en} (/countries/{slug})",
                source_label_hi=f"SMSI देश मार्गदर्शिका: {name_hi} (/countries/{slug})",
                url_path=f"/countries/{slug}",
                title_en=f"Waste Management System in {name_en} ({code})",
                title_hi=f"{name_hi} में कचरा प्रबंधन प्रणाली ({code})",
                body_en=body_en,
                body_hi=body_hi,
                keywords_text=kw,
                concepts=frozenset(_expand_concepts(toks) | {"countries"}),
            )
        )

    # 6. Verified Global Resources Directory (26 official portals/reports/datasets)
    for res in VERIFIED_GLOBAL_RESOURCES:
        slug = res["slug"]
        title = res["title"]
        org = res["organization_name"]
        cats = " ".join(res.get("waste_categories") or [])
        body = _compact_text(
            f"{org} — {res['description']} ({res['guidance_kind']}, {res['country_or_region']}). Official URL: {res['official_url']}"
        )
        kw = f"{org} {title} {cats} {res['country_or_region']} official resource"
        toks = _normalize_tokens(f"{title} {body} {kw}")
        entries.append(
            _make_entry(
                chunk_id=f"resource:{slug}",
                source_type="smsi_resource",
                source_label_en="SMSI Global Resource Directory (/resources)",
                source_label_hi="SMSI वैश्विक संसाधन निर्देशिका (/resources)",
                url_path="/resources",
                title_en=f"{org}: {title}",
                title_hi=f"{org}: {title}",
                body_en=body,
                body_hi=body,
                keywords_text=kw,
                concepts=frozenset(_expand_concepts(toks) | {"resources"}),
            )
        )

    # 7. Waste to Business Catalog Overview & Opportunities (bilingual EN + HI)
    wtb_summary_en = "; ".join(c["en"]["title"] for c in WTB_CATEGORIES)
    wtb_summary_hi = "; ".join(c["hi"]["title"] for c in WTB_CATEGORIES)
    entries.append(
        _make_entry(
            chunk_id="wtb:overview",
            source_type="smsi_wtb",
            source_label_en="SMSI Waste to Business Hub (/waste-to-business)",
            source_label_hi="SMSI कचरे से व्यवसाय केंद्र (/waste-to-business)",
            url_path="/waste-to-business",
            title_en="SMSI Waste to Business Categories & Calculator (/waste-to-business)",
            title_hi="SMSI कचरे से व्यवसाय श्रेणियाँ व कैलकुलेटर (/waste-to-business)",
            body_en=_compact_text(
                f"Covers 7 categories & 20 educational opportunities ({wtb_summary_en}) plus an interactive educational batch calculator using user-provided assumptions (zero profit guarantees)."
            ),
            body_hi=_compact_text(
                f"7 श्रेणियों और 20 शैक्षिक अवसरों ({wtb_summary_hi}) के साथ उपयोगकर्ता-आधारित शैक्षिक कैलकुलेटर उपलब्ध है (कोई मुनाफे की गारंटी नहीं)।"
            ),
            keywords_text="waste to business startup calculator categories opportunities व्यापार व्यवसाय कैलकुलेटर",
            concepts=frozenset({"business", "compost", "dry_waste"}),
        )
    )
    for opp in ALL_WTB_OPPORTUNITIES:
        oid = opp["id"]
        en_sec = opp.get("en") or {}
        hi_sec = opp.get("hi") or {}
        ten = str(en_sec.get("title") or oid)
        thi = str(hi_sec.get("title") or ten)
        ben = _compact_text(
            f"{en_sec.get('short_description', '')} "
            + " ".join((en_sec.get("overview") or {}).get("summary_points", [])[:1])
        )
        bhi = _compact_text(
            f"{hi_sec.get('short_description', '')} "
            + " ".join((hi_sec.get("overview") or {}).get("summary_points", [])[:1])
        )
        kw = f"{oid.replace('-', ' ')} {opp.get('category', '')} {ten} {thi} waste to business"
        toks = _normalize_tokens(f"{ten} {thi} {ben} {bhi} {kw}")
        entries.append(
            _make_entry(
                chunk_id=f"wtb:{oid}",
                source_type="smsi_wtb",
                source_label_en=f"SMSI Waste to Business (/waste-to-business/{oid})",
                source_label_hi=f"SMSI कचरे से व्यवसाय (/waste-to-business/{oid})",
                url_path=f"/waste-to-business/{oid}",
                title_en=ten,
                title_hi=thi,
                body_en=ben,
                body_hi=bhi,
                keywords_text=kw,
                concepts=frozenset(_expand_concepts(toks) | {"business"}),
            )
        )

    return tuple(entries)


_STATIC_INDEX: tuple[KnowledgeEntry, ...] | None = None


def _get_static_index() -> tuple[KnowledgeEntry, ...]:
    global _STATIC_INDEX
    if _STATIC_INDEX is None:
        _STATIC_INDEX = _build_static_entries()
    return _STATIC_INDEX


def _sanitize_db_text(raw: str, *, max_len: int = MAX_DB_RAW_FIELD_CHARS) -> str:
    """Clean untrusted DB text: strip control chars, tag breakouts, and scrub secrets/PII."""
    cleaned = _CTRL_CHAR_RE.sub(" ", str(raw))
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len]
    cleaned = _CONTEXT_TAG_RE.sub(" ", cleaned)
    cleaned = cleaned.replace("<", "").replace(">", "")
    cleaned = _DB_SENSITIVE_RE.sub("[REDACTED]", cleaned)
    return " ".join(cleaned.split()).strip()


def _safe_db_str(doc: Mapping[str, Any], field: str, *, required: bool = False, max_len: int = MAX_DB_RAW_FIELD_CHARS) -> str:
    """Validate strict BSON string field, rejecting wrong types or oversized payloads."""
    val = doc.get(field)
    if val is None:
        if required:
            raise ValueError(f"missing:{field}")
        return ""
    if not isinstance(val, str):
        raise ValueError(f"invalid_type:{field}")
    if len(val) > max_len:
        raise ValueError(f"oversized:{field}")
    sanitized = _sanitize_db_text(val, max_len=max_len)
    if required and not sanitized:
        raise ValueError(f"empty:{field}")
    return sanitized


def _safe_db_str_list(doc: Mapping[str, Any], field: str, *, max_items: int = 8) -> list[str]:
    """Validate strict BSON list-of-strings field cleanly."""
    val = doc.get(field)
    if val is None:
        return []
    if not isinstance(val, list) or len(val) > 30:
        raise ValueError(f"invalid_list:{field}")
    items: list[str] = []
    for raw_item in val[:max_items]:
        if not isinstance(raw_item, str) or len(raw_item) > 1000:
            raise ValueError(f"invalid_list_item:{field}")
        cleaned = _sanitize_db_text(raw_item, max_len=600)
        if cleaned:
            items.append(cleaned)
    return items


def _has_prompt_injection(*texts: str) -> bool:
    """Detect overt prompt-injection / instruction-override attempts in DB text."""
    for text in texts:
        if text and _PROMPT_INJECTION_RE.search(text):
            return True
    return False


def _bounded_overlay_find(
    database: Database,
    collection_name: str,
    filter_doc: dict[str, Any],
    projection: dict[str, int],
    limit: int,
) -> list[Any]:
    cursor = database[collection_name].find(filter_doc, projection).limit(limit)
    if callable(getattr(cursor, "max_time_ms", None)):
        cursor = cursor.max_time_ms(DB_OVERLAY_MAX_TIME_MS)
    return list(cursor)


def _load_db_overlay_entries(database: Database | None) -> tuple[list[KnowledgeEntry], bool]:
    """
    Safely read additional status='published' educational or resource documents from
    allowlisted public SMSI collections only. Returns (entries, db_failed).
    """
    if database is None:
        return [], False

    overlay: list[KnowledgeEntry] = []
    try:
        mod_docs = _bounded_overlay_find(
            database,
            GLOBAL_KNOWLEDGE_COLLECTION,
            {"status": "published"},
            {"_id": 0, "slug": 1, "title": 1, "category": 1, "summary": 1, "practical_actions": 1, "safety_notes": 1},
            25,
        )
        for doc in mod_docs:
            try:
                if not isinstance(doc, Mapping):
                    continue
                slug = _safe_db_str(doc, "slug", required=True, max_len=120)
                if not _SAFE_SLUG_RE.match(slug) or slug in VISUAL_MODULES or slug in ADDITIONAL_MODULES:
                    continue
                raw_summary = doc.get("summary") or ""
                if isinstance(raw_summary, str) and len(raw_summary) > MAX_DB_RAW_FIELD_CHARS:
                    # Reject grossly oversized docs; moderately long valid summaries can truncate below
                    if len(raw_summary) > MAX_DB_RAW_FIELD_CHARS * 2:
                        continue
                title = _safe_db_str(doc, "title", max_len=240) or slug
                category = _safe_db_str(doc, "category", max_len=120)
                summary = _safe_db_str(doc, "summary", max_len=MAX_DB_RAW_FIELD_CHARS * 2)
                actions = _safe_db_str_list(doc, "practical_actions")
                safety = _safe_db_str_list(doc, "safety_notes")
                if _has_prompt_injection(title, category, summary, *actions, *safety):
                    logger.warning("SMSI DB knowledge module overlay doc rejected due to unsafe instruction text.")
                    continue
                body = _compact_text(f"{summary} " + " ".join(actions[:2]) + " " + " ".join(safety[:1]))
                if not body and not title:
                    continue
                toks = _normalize_tokens(f"{title} {category} {body}")
                overlay.append(
                    _make_entry(
                        chunk_id=f"db_module:{slug}",
                        source_type="smsi_education",
                        source_label_en=f"SMSI Published Module (/education/{slug})",
                        source_label_hi=f"SMSI प्रकाशित मॉड्यूल (/education/{slug})",
                        url_path=f"/education/{slug}",
                        title_en=title,
                        title_hi=title,
                        body_en=body,
                        body_hi=body,
                        keywords_text=f"{slug.replace('-', ' ')} {category}",
                        concepts=frozenset(_expand_concepts(toks) | {"education"}),
                    )
                )
            except (ValueError, TypeError, AttributeError):
                logger.warning("SMSI DB knowledge module overlay doc skipped due to malformed schema.")

        res_docs = _bounded_overlay_find(
            database,
            GLOBAL_RESOURCES_COLLECTION,
            {"status": "published"},
            {"_id": 0, "slug": 1, "organization_name": 1, "title": 1, "description": 1, "waste_categories": 1, "official_url": 1},
            30,
        )
        known_res_slugs = {r["slug"] for r in VERIFIED_GLOBAL_RESOURCES}
        for doc in res_docs:
            try:
                if not isinstance(doc, Mapping):
                    continue
                slug = _safe_db_str(doc, "slug", required=True, max_len=120)
                if not _SAFE_SLUG_RE.match(slug) or slug in known_res_slugs:
                    continue
                org = _safe_db_str(doc, "organization_name", max_len=200)
                raw_title = _safe_db_str(doc, "title", max_len=240) or slug
                desc = _safe_db_str(doc, "description", max_len=MAX_DB_RAW_FIELD_CHARS)
                waste_cats = _safe_db_str_list(doc, "waste_categories", max_items=10)
                raw_url = _safe_db_str(doc, "official_url", max_len=350)
                safe_url = raw_url if _HTTPS_URL_RE.match(raw_url) else ""
                if _has_prompt_injection(org, raw_title, desc, *waste_cats, raw_url):
                    logger.warning("SMSI DB global resource overlay doc rejected due to unsafe instruction text.")
                    continue
                title = f"{org}: {raw_title}".strip(": ")
                body = _compact_text(f"{desc} URL: {safe_url}" if safe_url else desc)
                toks = _normalize_tokens(f"{title} {body}")
                overlay.append(
                    _make_entry(
                        chunk_id=f"db_resource:{slug}",
                        source_type="smsi_resource",
                        source_label_en="SMSI Global Resource Directory (/resources)",
                        source_label_hi="SMSI वैश्विक संसाधन निर्देशिका (/resources)",
                        url_path="/resources",
                        title_en=title,
                        title_hi=title,
                        body_en=body,
                        body_hi=body,
                        keywords_text=" ".join(waste_cats),
                        concepts=frozenset(_expand_concepts(toks) | {"resources"}),
                    )
                )
            except (ValueError, TypeError, AttributeError):
                logger.warning("SMSI DB global resource overlay doc skipped due to malformed schema.")

        country_docs = _bounded_overlay_find(
            database,
            COUNTRY_GUIDES_COLLECTION,
            {"status": "published"},
            {"_id": 0, "slug": 1, "country_code": 1, "country_name": 1, "collection_overview": 1},
            20,
        )
        known_country_codes = {str(c["code"]).upper() for c in COUNTRY_PROFILES}
        for doc in country_docs:
            try:
                if not isinstance(doc, Mapping):
                    continue
                code = _safe_db_str(doc, "country_code", required=True, max_len=10).upper()
                slug = _safe_db_str(doc, "slug", max_len=120)
                if not _COUNTRY_CODE_RE.match(code) or code in known_country_codes:
                    continue
                if slug and not _SAFE_SLUG_RE.match(slug):
                    slug = ""
                name = _safe_db_str(doc, "country_name", max_len=160) or code
                overview = _safe_db_str(doc, "collection_overview", max_len=MAX_DB_RAW_FIELD_CHARS)
                if _has_prompt_injection(name, overview):
                    logger.warning("SMSI DB country guide overlay doc rejected due to unsafe instruction text.")
                    continue
                body = _compact_text(f"Local municipal rules vary by city. {overview}")
                toks = _normalize_tokens(f"{name} {body}")
                overlay.append(
                    _make_entry(
                        chunk_id=f"db_country:{code}",
                        source_type="smsi_country_guide",
                        source_label_en=f"SMSI Country Guide: {name}",
                        source_label_hi=f"SMSI देश मार्गदर्शिका: {name}",
                        url_path=f"/countries/{slug or code.lower()}",
                        title_en=f"Waste Management System in {name} ({code})",
                        title_hi=f"{name} कचरा प्रबंधन प्रणाली ({code})",
                        body_en=body,
                        body_hi=body,
                        keywords_text=f"{name} {slug.replace('-', ' ')}".strip(),
                        concepts=frozenset(_expand_concepts(toks) | {"countries"}),
                    )
                )
            except (ValueError, TypeError, AttributeError):
                logger.warning("SMSI DB country guide overlay doc skipped due to malformed schema.")
        return overlay, False
    except (PyMongoError, ValueError, TypeError, AttributeError) as exc:
        logger.warning("SMSI DB knowledge overlay skipped safely (%s).", type(exc).__name__)
        return [], True


def _detect_ambiguity_notes(query: str, language: str) -> list[str]:
    """Identify ambiguous waste descriptions where classification depends on condition or usage."""
    q_lower = (query or "").lower()
    tokens = set(_normalize_tokens(q_lower))
    notes: list[str] = []

    is_blister_or_med_pack = bool(tokens & {"blister", "medicine", "pill", "pills", "tablet", "tablets", "पत्ता", "दवा", "दवाई"}) or "blister pack" in q_lower or "medicine packet" in q_lower
    if is_blister_or_med_pack:
        has_clean_empty = bool(tokens & {"empty", "clean", "खाली", "साफ", "साफ़"})
        has_non_empty = bool(tokens & {"full", "pill", "pills", "tablet", "tablets", "syrup", "liquid", "remaining", "sealed", "unused", "भरा", "गोली", "बाकी"})
        if not (has_clean_empty or has_non_empty):
            notes.append(
                "दवा के पत्ते (blister pack) या डिब्बे का वर्गीकरण स्थिति पर निर्भर है: पूरी तरह खाली व साफ होने पर यह Dry Waste है, लेकिन यदि गोलियाँ/दवा बाकी है तो स्थानीय मेडिकल/खतरनाक नियमों के अनुसार अलग निपटान आवश्यक है — कृपया स्पष्ट स्थिति पूछें।"
                if language == "hi"
                else "Blister packs and medicine cartons depend on condition: clean and empty items go to Dry Waste under SMSI taxonomy, while packs with leftover tablets or liquid need safe medical/hazardous handling—ask the user whether it is empty or contains remaining medicine."
            )

    is_ppe = bool(tokens & {"mask", "masks", "glove", "gloves", "मास्क", "दस्ताने"})
    if is_ppe and not (tokens & {"used", "soiled", "contaminated", "unused", "clean", "new", "इस्तेमाल", "उपयोग", "गंदा", "नया"}):
        notes.append(
            "मास्क/दस्ताने उपयोग की स्थिति पर निर्भर करते हैं: उपयोग किए गए (used/contaminated) मास्क व दस्ताने Hazardous Waste हैं; नए व साफ होने पर उपयोग/स्थानीय नियम पूछकर स्पष्ट करें।"
            if language == "hi"
            else "Masks and gloves depend on usage: SMSI classifies used masks/gloves as Hazardous Waste, whereas unused/clean items require clarification—ask whether they have been used."
        )

    is_bulb = bool(tokens & {"bulb", "bulbs", "lamp", "बल्ब"})
    if is_bulb and not (tokens & {"led", "cfl", "incandescent", "fluorescent", "एलईडी", "सीएफएल"}):
        notes.append(
            "बल्ब का प्रकार पूछें: SMSI में LED और CFL बल्ब E-Waste में आते हैं (टूटे CFL में पारे के कारण विशेष सावधानी रखें), जबकि अन्य बल्ब स्थानीय नियमों के अनुसार अलग हो सकते हैं।"
            if language == "hi"
            else "Ask what type of bulb it is: SMSI classifies LED and CFL bulbs as E-Waste (with extra care for mercury in CFLs), while older incandescent bulbs depend on local municipal rules."
        )

    is_container = bool(tokens & {"cup", "box", "carton", "bag", "bottle", "container", "कप", "डिब्बा", "गत्ता", "थैली", "बोतल"})
    amb_concepts = _expand_concepts(tokens)
    has_waste_context = bool(amb_concepts & {"wet_waste", "dry_waste", "hazardous_waste", "ewaste", "compost"}) or (
        bool(tokens)
        and tokens.issubset(
            {"cup", "box", "carton", "bag", "bottle", "container", "coffee", "tea", "paper", "plastic", "glass", "foam", "pizza", "कप", "डिब्बा", "गत्ता", "थैली", "बोतल", "चाय", "कॉफी"}
        )
    ) or bool(
        tokens
        & {
            "waste",
            "trash",
            "garbage",
            "bin",
            "bins",
            "dustbin",
            "throw",
            "discard",
            "dispose",
            "recycle",
            "recycling",
            "recyclable",
            "compost",
            "segregate",
            "wet",
            "dry",
            "hazardous",
            "plastic",
            "paper",
            "cardboard",
            "foam",
            "pizza",
            "takeaway",
            "coffee",
            "tea",
            "food",
            "greasy",
            "oil",
            "kachra",
            "kooda",
            "कचरा",
            "डस्टबिन",
            "पुनर्चक्रण",
            "रीसाइकिल",
            "प्लास्टिक",
            "पिज्जा",
            "चाय",
            "कॉफी",
        }
    )
    if is_container and has_waste_context and not (
        tokens & {"clean", "rinsed", "empty", "dirty", "soiled", "greasy", "food", "साफ", "साफ़", "खाली", "गंदा", "तेल"}
    ):
        notes.append(
            "यदि बर्तन/डिब्बा/कप भोजन या तेल से सना हो तो वह रीसाइक्लिंग (Dry Waste) को खराब कर सकता है—साफ व सूखा है या भोजन-युक्त, यह स्पष्ट पूछें।"
            if language == "hi"
            else "Ask whether the cup, container, or cardboard is clean and dry (Dry Waste recyclable) or soiled with food/oil/liquids (which contaminates dry recyclables)."
        )

    return notes


def _detect_local_schedule_note(query: str, language: str) -> str:
    """Emit explicit boundary warning when user asks for street schedules or nearby addresses."""
    q_lower = (query or "").lower()
    raw_words = set(_TOKEN_RE.findall(q_lower))
    has_local_target = bool(
        raw_words
        & {
            "truck",
            "schedule",
            "schedules",
            "timing",
            "timings",
            "arrive",
            "arrival",
            "pickup",
            "route",
            "road",
            "street",
            "colony",
            "sector",
            "ward",
            "nearest",
            "nearby",
            "address",
            "helpline",
            "gaadi",
            "कब",
            "गाड़ी",
            "समय",
            "पता",
            "नज़दीकी",
        }
    ) or any(
        phrase in q_lower
        for phrase in (
            "center near me",
            "centre near me",
            "phone number",
            "helpline number",
            "contact number",
            "toll free",
            "call center",
            "call centre",
            "हेल्पलाइन नंबर",
            "फ़ोन नंबर",
        )
    )
    if not has_local_target:
        return ""
    if language == "hi":
        return (
            "SMSI डेटाबेस में किसी सड़क, कॉलोनी या शहर के कचरा गाड़ी (garbage truck) का समय, "
            "कलेक्शन शेड्यूल, हेल्पलाइन नंबर या नज़दीकी रीसाइक्लिंग केंद्र का पता उपलब्ध नहीं है। "
            "कृपया स्थानीय नगर निगम पोर्टल से पुष्टि करें।"
        )
    return (
        "SMSI does not store street-level municipal garbage truck arrival times, pickup schedules, "
        "local helpline numbers, or nearest drop-off center addresses. Do not guess or invent them; "
        "advise checking the local municipality or city portal."
    )


def _word_or_stem_match(tok: str, word_set: frozenset[str]) -> float:
    if tok in word_set:
        return 1.0
    if len(tok) >= 5:
        stem = tok[:5]
        if any(w.startswith(stem) for w in word_set):
            return 0.65
    return 0.0


def _score_entry(
    entry: KnowledgeEntry,
    query_tokens: list[str],
    query_concepts: set[str],
    raw_query_lower: str,
    upper_iso2_codes: set[str] | None = None,
) -> float:
    unique_tokens = set(query_tokens)
    if entry.source_type == "smsi_country_guide":
        # Country guides ONLY match when the query explicitly names that country, slug alias, or uppercase ISO-2 code
        entry_code = entry.chunk_id.split(":", 1)[-1].upper()
        matched_code = bool(upper_iso2_codes and entry_code in upper_iso2_codes)
        matched_name = any(
            (len(tok) >= 3 or tok == "uk")
            and (_word_or_stem_match(tok, entry.title_words) > 0 or _word_or_stem_match(tok, entry.kw_words) > 0)
            for tok in unique_tokens
            if tok not in _GENERIC_DOMAIN_TOKENS
        )
        if not (matched_code or matched_name):
            return 0.0

    score = 0.0
    specific_hits = 0

    for tok in unique_tokens:
        is_generic = tok in _GENERIC_DOMAIN_TOKENS
        weight = 0.25 if is_generic else 1.0
        t_match = _word_or_stem_match(tok, entry.title_words)
        k_match = _word_or_stem_match(tok, entry.kw_words)
        b_match = _word_or_stem_match(tok, entry.body_words)

        best = max(t_match, k_match, b_match)
        if best > 0 and not is_generic:
            specific_hits += 1

        score += t_match * 5.0 * weight
        score += k_match * 3.5 * weight
        score += b_match * 1.6 * weight

    if specific_hits == 0:
        return 0.0

    shared_concepts = entry.concepts & query_concepts
    if shared_concepts:
        score += min(4.0, len(shared_concepts) * 2.0)

    clean_q = " ".join(raw_query_lower.split())
    if len(clean_q) >= 6:
        title_blob = f"{entry.title_en} {entry.title_hi}".lower()
        body_blob = f"{entry.body_en} {entry.body_hi}".lower()
        if clean_q in title_blob or clean_q in body_blob:
            score += 4.5

    if score < 4.5:
        return 0.0

    has_business_intent = "business" in query_concepts
    if entry.source_type == "smsi_taxonomy":
        score += 3.5
    elif entry.source_type == "smsi_platform":
        score += 2.2
    elif entry.source_type in {"smsi_faq", "smsi_education"}:
        score += 1.2
    elif entry.source_type == "smsi_wtb":
        if has_business_intent:
            score += 2.5
        else:
            score *= 0.45

    return round(score, 3)


def retrieve_smsi_context(
    query: str,
    *,
    language_code: str = "en",
    database: Database | None = None,
    max_chunks: int = DEFAULT_MAX_RETRIEVAL_CHUNKS,
    max_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> dict[str, Any]:
    """
    Retrieve bounded, verified SMSI knowledge snippets for a user question.

    Never executes arbitrary DB queries and never returns user/admin PII.
    """
    clean_query = " ".join(str(query or "").split()).strip()
    eff_lang = detect_query_language(clean_query, ui_language=language_code)
    q_tokens = _normalize_tokens(clean_query)
    q_concepts = _expand_concepts(q_tokens)
    upper_iso2 = set(_UPPER_ISO2_RE.findall(clean_query))
    ambiguity_notes = _detect_ambiguity_notes(clean_query, eff_lang)
    local_boundary_note = _detect_local_schedule_note(clean_query, eff_lang)

    overlay_entries, db_failed = _load_db_overlay_entries(database)
    corpus: list[KnowledgeEntry] = list(_get_static_index()) + overlay_entries

    scored: list[tuple[float, KnowledgeEntry]] = []
    if q_tokens:
        raw_lower = clean_query.lower()
        for entry in corpus:
            if local_boundary_note and entry.source_type in {"smsi_resource", "smsi_wtb", "smsi_country_guide"}:
                continue
            s = _score_entry(entry, q_tokens, q_concepts, raw_lower, upper_iso2_codes=upper_iso2)
            if s >= 4.5:
                scored.append((s, entry))

    scored.sort(key=lambda pair: (-pair[0], pair[1].chunk_id))

    capped_chunks = max(1, min(6, int(max_chunks)))
    capped_chars = max(400, min(4000, int(max_chars)))

    selected_items: list[dict[str, Any]] = []
    lines: list[str] = []
    used_chars = 0

    if local_boundary_note:
        bound_line = f"- [SMSI Boundary Note] {local_boundary_note}"
        lines.append(bound_line[:capped_chars])
        used_chars += len(lines[0]) + 1

    for score_val, entry in scored[:capped_chunks]:
        title = entry.title_hi if eff_lang == "hi" and entry.title_hi else entry.title_en
        body = entry.body_hi if eff_lang == "hi" and entry.body_hi else entry.body_en
        source_label = entry.source_label_hi if eff_lang == "hi" else entry.source_label_en
        block = f"- [{source_label}] {title}: {body}"
        if used_chars + len(block) + 1 > capped_chars and selected_items:
            break
        if len(block) > capped_chars:
            block = block[: capped_chars - 3] + "..."
        lines.append(block)
        used_chars += len(block) + 1
        selected_items.append(
            {
                "chunk_id": entry.chunk_id,
                "source_type": entry.source_type,
                "source_label": source_label,
                "url_path": entry.url_path,
                "title": title,
                "score": score_val,
            }
        )

    for note in ambiguity_notes:
        amb_line = f"- [SMSI Ambiguity Check] {note}"
        if used_chars + len(amb_line) + 1 <= capped_chars or not lines:
            lines.append(amb_line[:capped_chars])
            used_chars += len(amb_line) + 1

    if selected_items:
        status = "degraded_static" if db_failed else "matched"
    elif ambiguity_notes:
        status = "ambiguous"
    elif db_failed:
        status = "degraded_no_match"
    else:
        status = "no_match"

    context_text = "\n".join(lines)[:capped_chars]
    return {
        "status": status,
        "grounded": bool(selected_items),
        "response_language": eff_lang,
        "db_overlay_used": database is not None and not db_failed,
        "db_failed": db_failed,
        "ambiguity_detected": bool(ambiguity_notes),
        "ambiguity_notes": ambiguity_notes,
        "local_limitation_detected": bool(local_boundary_note),
        "items": selected_items,
        "context_text": context_text,
        "char_count": len(context_text),
    }


def retrieve_smsi_context_safe(
    query: str,
    *,
    language_code: str = "en",
    database: Database | None = None,
    max_chunks: int = DEFAULT_MAX_RETRIEVAL_CHUNKS,
    max_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> dict[str, Any]:
    """Fail-safe wrapper around retrieve_smsi_context preventing chat disruption on retrieval failure."""
    try:
        return retrieve_smsi_context(
            query,
            language_code=language_code,
            database=database,
            max_chunks=max_chunks,
            max_chars=max_chars,
        )
    except Exception as exc:
        logger.warning("SMSI knowledge retrieval degraded cleanly (%s).", type(exc).__name__)
        return {
            "status": "degraded",
            "grounded": False,
            "response_language": detect_query_language(query, ui_language=language_code),
            "db_overlay_used": False,
            "db_failed": True,
            "ambiguity_detected": False,
            "ambiguity_notes": [],
            "local_limitation_detected": False,
            "items": [],
            "context_text": "",
            "char_count": 0,
        }
