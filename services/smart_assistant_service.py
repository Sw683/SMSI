"""
services/smart_assistant_service.py - Zero-Paid-API Rule-Based SMSI Smart Waste Assistant.

Guarantees:
- Zero external paid LLM calls: never imports or calls google-genai, OpenAI, or HTTP LLM APIs.
- Works cleanly with or without GEMINI_API_KEY and degrades safely when MongoDB overlay is down.
- Reuses verified SMSI knowledge retrieval (services/smsi_knowledge_service.py),
  4-class taxonomy guidance (services/waste_guidance.py), Waste-to-Business catalog
  (services/waste_to_business_service.py), and verified Flask routes only.
- Supports English, Hindi (Devanagari), and common Hinglish with multi-turn follow-up resolution.
"""

from __future__ import annotations

import logging
import re
import time
from collections.abc import Mapping
from typing import Any

from pymongo.database import Database

from services.smsi_knowledge_service import (
    _expand_concepts,
    _normalize_tokens,
    detect_query_language,
    retrieve_smsi_context_safe,
)
from services.waste_guidance import GUIDANCE as WASTE_CLASS_GUIDANCE
from services.waste_to_business_service import (
    get_wtb_opportunity_by_id,
    list_wtb_categories,
    search_wtb_opportunities,
)

logger = logging.getLogger(__name__)

_ASSISTANT_DISCLAIMER_EN = (
    "Educational guidance only: always inspect product labels and follow your local municipal disposal rules."
)
_ASSISTANT_DISCLAIMER_HI = (
    "यह केवल शैक्षिक मार्गदर्शन है: अंतिम निपटान से पहले हमेशा उत्पाद लेबल और अपने स्थानीय नगरपालिका नियम अवश्य जांचें।"
)

SMART_ASSISTANT_MODEL_ID = "smsi-smart-assistant-v1"
DEFAULT_MAX_MESSAGE_LENGTH = 1000
DEFAULT_MAX_HISTORY_TURNS = 8
MAX_REPLY_CHARS = 1800

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_SENSITIVE_KEY_RE = re.compile(
    r"(?:AIza[0-9A-Za-z_-]{10,}|Bearer\s+[A-Za-z0-9._-]{10,}|mongodb(?:\+srv)?://\S+)",
    re.IGNORECASE,
)
_SAFE_INTERNAL_ROUTE_RE = re.compile(
    r"^/(?:education(?:/[a-z0-9-]+)?|waste-to-business(?:/[a-z0-9-]+)?|community|resources|countries(?:/[a-z0-9-]+)?)$"
)

_VERIFIED_NAV_ROUTES: dict[str, dict[str, str]] = {
    "education": {
        "url": "/education",
        "label_en": "Education Hub (/education)",
        "label_hi": "शिक्षा केंद्र (/education)",
    },
    "wtb": {
        "url": "/waste-to-business",
        "label_en": "Waste to Business (/waste-to-business)",
        "label_hi": "कचरे से व्यवसाय (/waste-to-business)",
    },
    "community": {
        "url": "/community",
        "label_en": "SMSI Community (/community)",
        "label_hi": "SMSI समुदाय (/community)",
    },
    "resources": {
        "url": "/resources",
        "label_en": "Official Resources (/resources)",
        "label_hi": "आधिकारिक संसाधन (/resources)",
    },
    "countries": {
        "url": "/countries",
        "label_en": "Country Waste Guides (/countries)",
        "label_hi": "देश-वार नियम (/countries)",
    },
}

_HINGLISH_MARKERS: frozenset[str] = frozenset(
    {
        "geela",
        "gila",
        "sookha",
        "sukha",
        "kachra",
        "kooda",
        "kuda",
        "khad",
        "khaad",
        "dawai",
        "dawa",
        "dastane",
        "purane",
        "purana",
        "kharab",
        "tuta",
        "toota",
        "kahan",
        "kaise",
        "feinke",
        "phenke",
        "daale",
        "daalein",
        "alag",
        "kamai",
        "paisa",
        "paise",
        "vyapar",
        "rozgar",
        "botal",
        "kagaz",
        "kaagaz",
        "panni",
        "chhilke",
        "chhilka",
        "sabzi",
        "khana",
        "khaana",
        "namaste",
        "namaskar",
        "kya",
        "kare",
        "karen",
    }
)

_BUSINESS_INTENT_TOKENS: frozenset[str] = frozenset(
    {
        "earn",
        "earning",
        "earnings",
        "money",
        "income",
        "profit",
        "profits",
        "revenue",
        "startup",
        "business",
        "entrepreneur",
        "calculator",
        "opportunity",
        "opportunities",
        "commercial",
        "sell",
        "selling",
        "kamai",
        "kama",
        "kamana",
        "kamate",
        "paisa",
        "paise",
        "rupees",
        "inr",
        "vyapar",
        "rozgar",
        "व्यापार",
        "व्यवसाय",
        "बिजनेस",
        "कमाई",
        "कमा",
        "कमाना",
        "कमाते",
        "पैसे",
        "रुपये",
        "रुपए",
        "आमदनी",
        "मुनाफा",
        "रोजगार",
        "कैलकुलेटर",
        "अवसर",
    }
)

_GREETING_TOKENS: frozenset[str] = frozenset(
    {
        "hi",
        "hello",
        "hey",
        "hlo",
        "namaste",
        "namaskar",
        "greetings",
        "help",
        "start",
        "menu",
        "options",
        "नमस्ते",
        "नमस्कार",
        "हलो",
        "मदद",
        "सहायता",
    }
)

_FOLLOWUP_CONDITION_TOKENS: frozenset[str] = frozenset(
    {
        "clean",
        "rinsed",
        "empty",
        "dry",
        "dirty",
        "soiled",
        "greasy",
        "oily",
        "used",
        "unused",
        "new",
        "led",
        "cfl",
        "broken",
        "intact",
        "organic",
        "plastic",
        "paper",
        "metal",
        "glass",
        "ewaste",
        "साफ",
        "खाली",
        "गंदा",
        "तेल",
        "इस्तेमाल",
        "उपयोग",
        "नया",
        "एलईडी",
        "सीएफएल",
        "हाँ",
    }
)

_FOLLOWUP_ANAPHORA_TOKENS: frozenset[str] = frozenset(
    {
        "it",
        "this",
        "that",
        "them",
        "those",
        "more",
        "details",
        "steps",
        "step",
        "products",
        "product",
        "process",
        "processes",
        "examples",
        "options",
        "explain",
        "elaborate",
        "iska",
        "iske",
        "iski",
        "baare",
        "aur",
        "batao",
        "bataye",
        "बताओ",
        "बताएं",
        "इसके",
        "इसमें",
        "अधिक",
        "उत्पाद",
        "प्रक्रिया",
        "विस्तार",
    }
)

_SPECIFIC_DOMAIN_CONCEPTS: frozenset[str] = frozenset(
    {"wet_waste", "dry_waste", "hazardous_waste", "ewaste", "compost", "community", "countries", "resources"}
)

_WTB_CATEGORY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("organic_waste", ("wet", "organic", "food", "kitchen", "peel", "compost", "vermicompost", "garden", "manure", "biogas", "geela", "sabzi", "khad", "गीला", "जैविक", "खाद", "कम्पोस्ट")),
    ("plastic_waste", ("plastic", "pet", "hdpe", "bottle", "bottles", "polythene", "bag", "bags", "film", "panni", "botal", "प्लास्टिक", "बोतल")),
    ("paper_cardboard", ("paper", "cardboard", "carton", "cartons", "newspaper", "box", "boxes", "egg", "kagaz", "gatta", "कागज", "गत्ता")),
    ("metal_glass_inert", ("metal", "aluminum", "aluminium", "steel", "tin", "can", "cans", "glass", "jar", "jars", "kaanch", "धातु", "कांच")),
    ("ewaste_repair", ("ewaste", "electronic", "electronics", "phone", "mobile", "laptop", "pcb", "charger", "cable", "battery", "repair", "purane", "ई", "इलेक्ट्रॉनिक", "मोबाइल")),
    ("textile_agricultural", ("textile", "fabric", "cloth", "clothes", "cotton", "agri", "agricultural", "husk", "straw", "coconut", "coir", "कपड़ा", "कृषि")),
    ("oil_hazardous_special", ("cooking", "oil", "used oil", "biodiesel", "soap", "chemical", "rubber", "tyre", "tire", "तेल")),
)


class AssistantValidationError(ValueError):
    """Raised when public chat input or conversation history fails validation."""


def _sanitize_plain_text(raw: Any) -> str:
    text = str(raw or "")
    text = _CONTROL_CHARS_RE.sub("", text).replace("\r\n", "\n").replace("\r", "\n")
    text = _SENSITIVE_KEY_RE.sub("[REDACTED]", text)
    return " ".join(text.split()).strip()


def validate_assistant_message(
    raw_message: Any,
    *,
    max_length: int = DEFAULT_MAX_MESSAGE_LENGTH,
) -> str:
    """Validate and sanitize user chat input cleanly."""
    if not isinstance(raw_message, str):
        raise AssistantValidationError("Please enter a valid text message.")
    cleaned = _sanitize_plain_text(raw_message)
    if not cleaned:
        raise AssistantValidationError("Please enter a message before sending.")
    if len(cleaned) > max_length:
        raise AssistantValidationError(
            f"Message cannot exceed {max_length} characters (received {len(cleaned)})."
        )
    return cleaned


def validate_assistant_history(
    raw_history: Any,
    *,
    max_turns: int = DEFAULT_MAX_HISTORY_TURNS,
    max_message_length: int = DEFAULT_MAX_MESSAGE_LENGTH,
) -> list[dict[str, str]]:
    """Validate optional client chat history locally without external SDK structures."""
    if raw_history is None or max_turns <= 0:
        return []
    if not isinstance(raw_history, list):
        raise AssistantValidationError("Conversation history must be a list of turns.")

    cleaned_turns: list[dict[str, str]] = []
    max_model_len = max(max_message_length, 2500)

    for entry in raw_history[-max_turns:]:
        if not isinstance(entry, Mapping):
            raise AssistantValidationError("Each conversation history entry must be an object.")
        raw_role = str(entry.get("role") or "").strip().lower()
        if raw_role in ("user", "human"):
            role = "user"
            limit = max_message_length
        elif raw_role in ("model", "assistant", "ai"):
            role = "model"
            limit = max_model_len
        else:
            raise AssistantValidationError("History entries only support 'user' and 'model' roles.")

        raw_text = entry.get("text")
        if raw_text is None and "content" in entry:
            raw_text = entry.get("content")
        cleaned_text = _sanitize_plain_text(raw_text)
        if not cleaned_text:
            continue
        cleaned_turns.append({"role": role, "text": cleaned_text[:limit]})
    return cleaned_turns


def _is_hinglish(query: str) -> bool:
    words = set(re.findall(r"[a-z]+", (query or "").lower()))
    return len(words & _HINGLISH_MARKERS) >= 1


def _build_link(url: str, label: str) -> dict[str, str] | None:
    clean_url = str(url or "").strip()
    if not _SAFE_INTERNAL_ROUTE_RE.match(clean_url):
        return None
    clean_label = " ".join(str(label or "").split()).strip()
    if not clean_label:
        return None
    return {"label": clean_label[:80], "url": clean_url}


def _nav_link(key: str, lang: str) -> dict[str, str] | None:
    spec = _VERIFIED_NAV_ROUTES.get(key)
    if not spec:
        return None
    label = spec["label_hi"] if lang == "hi" else spec["label_en"]
    return _build_link(spec["url"], label)


def _dedupe_links(candidates: list[dict[str, str] | None], max_links: int = 4) -> list[dict[str, str]]:
    seen_urls: set[str] = set()
    result: list[dict[str, str]] = []
    for item in candidates:
        if not item:
            continue
        url = item["url"]
        if url in seen_urls:
            continue
        seen_urls.add(url)
        result.append(item)
        if len(result) >= max_links:
            break
    return result


def _strip_chunk_body(entry_item: dict[str, Any], ctx_lines: list[str]) -> str:
    """Recover clean prose body for a retrieved item from formatted context lines."""
    title = str(entry_item.get("title") or "").strip()
    source_label = str(entry_item.get("source_label") or "").strip()
    prefix = f"- [{source_label}] {title}: "
    for line in ctx_lines:
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return ""


def _resolve_effective_query(message: str, history: list[dict[str, str]]) -> str:
    """Combine short clarifying or pronoun follow-up replies with the prior user topic safely."""
    raw_words = re.findall(r"[A-Za-z0-9\u0900-\u097f]+", message.lower())
    word_set = set(raw_words)
    is_condition_reply = len(raw_words) <= 6 and bool(word_set & _FOLLOWUP_CONDITION_TOKENS)

    msg_concepts = _expand_concepts(set(_normalize_tokens(message)))
    is_anaphora_followup = (
        len(raw_words) <= 9
        and bool(word_set & _FOLLOWUP_ANAPHORA_TOKENS)
        and not (msg_concepts & _SPECIFIC_DOMAIN_CONCEPTS)
    )
    if is_condition_reply or is_anaphora_followup:
        for prev in reversed(history):
            if prev.get("role") == "user":
                return f"{prev['text']} {message}"
    return message


def _is_greeting_query(message: str, concepts: set[str], has_business: bool) -> bool:
    if has_business or (concepts - {"education"}):
        return False
    raw_words = set(re.findall(r"[A-Za-z0-9\u0900-\u097f]+", message.lower()))
    if len(raw_words) <= 5 and (raw_words & _GREETING_TOKENS):
        return True
    phrase = " ".join(message.lower().split())
    return any(
        p in phrase
        for p in ("what can you do", "how can you help", "who are you", "आप क्या कर सकते", "कैसे मदद")
    )


def _format_greeting_reply(lang: str, hinglish: bool) -> tuple[str, list[dict[str, str]]]:
    if lang == "hi":
        reply = (
            "नमस्ते! मैं SMSI Smart Waste Assistant हूँ (पूरी तरह निःशुल्क, बिना किसी पेड AI API के)।\n\n"
            "मैं आपकी इन कामों में मदद कर सकता हूँ:\n"
            "• कचरा पहचान व पृथक्करण: Wet Waste, Dry Waste, Hazardous Waste और E-Waste के नियम।\n"
            "• कचरे से व्यवसाय: रीसाइक्लिंग, कम्पोस्टिंग और Waste to Business प्रक्रिया व उत्पाद विचार।\n"
            "• SMSI सुविधाएँ: 11 शिक्षा मॉड्यूल, Waste to Business मार्गदर्शिकाएँ, 15 देशों के नियम, आधिकारिक संसाधन और कम्युनिटी।\n\n"
            "शुरुआत के लिए पूछें: 'रसोई का गीला और सूखा कचरा कैसे अलग करें?' या 'प्लास्टिक कचरे से व्यवसाय कैसे शुरू करें?'"
        )
    elif hinglish:
        reply = (
            "Namaste! I am SMSI Smart Waste Assistant (free verified SMSI guide).\n\n"
            "I can help you with:\n"
            "• Geela vs Sookha Kachra (Wet Waste, Dry Waste, Hazardous Waste, E-Waste) sorting and safe disposal.\n"
            "• Kabaad/Waste se Business ideas (composting, plastic/paper recycling products & steps).\n"
            "• Navigating SMSI tools like Education Hub, Waste to Business, Country Guides, Official Resources, and Community.\n\n"
            "Try asking: 'Geela aur sookha kachra kaise alag kare?' or 'How to earn from plastic waste?'"
        )
    else:
        reply = (
            "Hello! I am the SMSI Smart Waste Assistant.\n\n"
            "I can help you with:\n"
            "• Waste Sorting & Safe Disposal: Wet Waste, Dry Waste, Hazardous Waste, and E-Waste rules.\n"
            "• Recycling & Composting: Step-by-step guidance from SMSI's 11 verified learning modules.\n"
            "• Earning from Waste: Verified Waste-to-Business processes, products, and planning tools.\n"
            "• Platform Tools: Using SMSI's Education Hub, Waste-to-Business Guides, Country Guides, Official Resources, and Community.\n\n"
            "Ask about any item (e.g., blister packs, LED bulbs, kitchen peels) or a recycling business idea to get started!"
        )

    links = _dedupe_links(
        [
            _nav_link("education", lang),
            _nav_link("wtb", lang),
            _nav_link("community", lang),
        ]
    )
    return reply, links


def _format_business_advisor_reply(
    query: str,
    lang: str,
    hinglish: bool,
    ctx: dict[str, Any],
) -> tuple[str, list[dict[str, str]]]:
    tokens = set(_normalize_tokens(query))
    q_lower = query.lower()

    matched_cat_id = ""
    for cat_id, kws in _WTB_CATEGORY_KEYWORDS:
        if any(kw in tokens or (len(kw) > 4 and kw in q_lower) for kw in kws):
            matched_cat_id = cat_id
            break

    # Prefer verified opportunities matching the detected waste category first, then retrieved wtb:* items
    candidate_ids: list[str] = []
    if matched_cat_id:
        for card in search_wtb_opportunities(category=matched_cat_id, lang=lang):
            if card["id"] not in candidate_ids:
                candidate_ids.append(card["id"])
            if len(candidate_ids) >= 2:
                break

    for item in ctx.get("items") or []:
        cid = str(item.get("chunk_id") or "")
        if cid.startswith("wtb:") and cid != "wtb:overview":
            opp_id = cid.split(":", 1)[1]
            if opp_id not in candidate_ids:
                candidate_ids.append(opp_id)

    _wtb_generic_skip = _BUSINESS_INTENT_TOKENS | {
        "recycling",
        "recycle",
        "recyclable",
        "waste",
        "trash",
        "garbage",
        "start",
        "starting",
        "idea",
        "ideas",
        "guide",
        "guides",
        "make",
        "work",
        "want",
        "help",
        "shuru",
        "kaise",
    }
    if not candidate_ids:
        for tok in _normalize_tokens(query):
            if len(tok) >= 4 and tok not in _wtb_generic_skip:
                for card in search_wtb_opportunities(keyword=tok, lang=lang):
                    if card["id"] not in candidate_ids:
                        candidate_ids.append(card["id"])
                    if len(candidate_ids) >= 2:
                        break
            if len(candidate_ids) >= 2:
                break

    details = [
        detail
        for oid in candidate_ids[:2]
        for detail in [get_wtb_opportunity_by_id(oid, lang=lang)]
        if detail is not None
    ]

    link_candidates: list[dict[str, str] | None] = []
    if details:
        link_candidates.append(_build_link(f"/waste-to-business/{details[0]['id']}", f"{details[0]['title']}"))

    if details:
        primary = details[0]
        products = (primary.get("products_services") or {}).get("points") or []
        overview_pts = (primary.get("overview") or {}).get("summary_points") or []
        process_pts = (primary.get("safe_process") or {}).get("points") or []
        restricted_note = bool(primary.get("restricted_education_only"))

        prod_line = "; ".join(products[:3]) if products else primary.get("short_description", "")
        proc_line = "; ".join((process_pts or overview_pts)[:2])
        second_line = f" Also explore: {details[1]['title']}." if len(details) > 1 and lang == "en" else (
            f" अन्य विकल्प: {details[1]['title']}।" if len(details) > 1 else ""
        )

        if lang == "hi":
            safety_msg = (
                " ध्यान दें: यह श्रेणी केवल अधिकृत/लाइसेंस प्राप्त औद्योगिक व पर्यावरण नियमों के अधीन है।"
                if restricted_note
                else ""
            )
            reply = (
                f"कचरे से व्यवसाय सलाह — {primary['category_title']}\n"
                f"उपयुक्त SMSI अवसर: {primary['title']}।{second_line}\n\n"
                f"• संभावित उत्पाद/सेवाएँ: {prod_line}\n"
                f"• प्रक्रिया व सुरक्षा मुख्य बिंदु: {proc_line}{safety_msg}\n"
                "• अगले कदम: आप Waste to Business पृष्ठ पर मौजूद बैच कैलकुलेटर में अपने स्थानीय कच्चे माल व खर्च के आंकड़े डालकर शैक्षिक अनुमान देख सकते हैं।\n\n"
                "महत्वपूर्ण सूचना: SMSI केवल शैक्षिक जानकारी देता है—मुनाफे की कोई गारंटी नहीं है और बाजार भाव स्थान के अनुसार बदलते हैं। शुरू करने से पहले स्थानीय खरीदार, लाइसेंस व नियम अवश्य जांचें।"
            )
        else:
            lead = "Namaste! Here is a verified Waste-to-Business pathway:\n\n" if hinglish else ""
            safety_msg = (
                " Safety/Compliance Note: This pathway is educational and typically requires authorized municipal/pollution permits."
                if restricted_note
                else ""
            )
            reply = (
                f"{lead}Waste-to-Business Advisory — {primary['category_title']}\n"
                f"Relevant SMSI Guide: {primary['title']}.{second_line}\n\n"
                f"• Possible Products & Outputs: {prod_line}\n"
                f"• Core Process & Safety: {proc_line}{safety_msg}\n"
                "• Next Steps: Open SMSI's Waste to Business page to read the full 16-section guide and test your own local numbers in the interactive batch calculator. Check Education Hub and Official Resources for technical standards.\n\n"
                "Disclaimer: Educational guidance only—SMSI never guarantees profits or quotes market prices. Always verify local buyers, costs, and licensing."
            )
    else:
        cats = list_wtb_categories(lang=lang)
        cat_names = ", ".join(c["title"] for c in cats[:5])
        if lang == "hi":
            reply = (
                "कचरे से व्यवसाय (Waste to Business) शुरू करने के लिए पहले कचरा श्रेणी चुनना ज़रूरी है।\n"
                f"• SMSI की प्रमुख श्रेणियाँ: {cat_names}।\n"
                "• प्रत्येक मार्गदर्शिका में आवश्यक सामग्री, संभावित उत्पाद, सुरक्षित प्रक्रिया और शैक्षिक बैच कैलकुलेटर दिया गया है।\n"
                "• अगला प्रश्न: आप किस प्रकार के कचरे (जैसे रसोई/जैविक खाद, प्लास्टिक, कागज़-गत्ता, धातु या ई-कचरा) पर काम करना चाहते हैं?\n\n"
                "सूचना: SMSI कोई मुनाफे की गारंटी या बाजार मूल्य नहीं बताता; यह केवल शैक्षिक मार्गदर्शन है।"
            )
        else:
            reply = (
                "To suggest the right recycling or recovery model, it helps to pick a waste stream first.\n"
                f"• SMSI Waste-to-Business Categories: {cat_names} (covering 20 step-by-step guides + an interactive batch calculator).\n"
                "• Follow-up question: Which waste stream are you exploring—organic/food waste (composting), plastics, paper/cardboard, metal/glass, or authorized e-waste?\n\n"
                "Disclaimer: SMSI provides educational guides only and does not guarantee profits or invent market prices."
            )

    link_candidates.extend(
        [
            _nav_link("wtb", lang),
            _nav_link("education", lang),
            _nav_link("resources", lang),
        ]
    )
    return reply, _dedupe_links(link_candidates)


def _format_local_boundary_reply(lang: str, ctx: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    items = ctx.get("items") or []
    ctx_lines = str(ctx.get("context_text") or "").splitlines()
    extra_tip = _strip_chunk_body(items[0], ctx_lines) if items else ""

    if lang == "hi":
        tip_block = f"\n\nसंबंधित सामान्य जानकारी: {extra_tip[:280]}" if extra_tip else ""
        reply = (
            "स्थानीय समय व केंद्र संबंधी सीमा सूचना:\n"
            "SMSI डेटाबेस में किसी सड़क, कॉलोनी या वार्ड के कचरा गाड़ी आने का समय, लाइव कलेक्शन शेड्यूल, स्थानीय फ़ोन नंबर या नज़दीकी केंद्र का सटीक पता उपलब्ध नहीं है।"
            f"{tip_block}\n\n"
            "अगले कदम:\n"
            "• अपने शहर के नगर निगम पोर्टल या आधिकारिक स्वच्छता हेल्पलाइन से सटीक समय की पुष्टि करें।\n"
            "• देश-स्तरीय सामान्य नियमों के लिए SMSI Country Guides व Resources देख सकते हैं।"
        )
    else:
        tip_block = f"\n\nGeneral SMSI Context: {extra_tip[:280]}" if extra_tip else ""
        reply = (
            "Local Pickup Schedule & Facility Boundary Notice:\n"
            "SMSI does not store street-level municipal garbage truck timings, live collection schedules, local phone helplines, or exact neighborhood recycling center addresses—so I will not guess or invent them."
            f"{tip_block}\n\n"
            "Recommended Next Steps:\n"
            "• Check your city municipal corporation portal or civic app for verified door-to-door timings and drop-off points.\n"
            "• Explore SMSI Country Guides and Official Resources for national agency links."
        )

    links = _dedupe_links(
        [
            _nav_link("countries", lang),
            _nav_link("resources", lang),
        ]
    )
    return reply, links


def _format_ambiguity_reply(lang: str, hinglish: bool, ctx: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    notes = ctx.get("ambiguity_notes") or []
    note_bullets = "\n".join(f"• {n}" for n in notes[:2])
    if lang == "hi":
        reply = (
            "सटीक श्रेणी बताने से पहले एक छोटा स्पष्टीकरण आवश्यक है:\n\n"
            f"{note_bullets}\n\n"
            "कृपया वस्तु की स्थिति (साफ/खाली या उपयोग किया गया/भोजन-युक्त/बल्ब प्रकार) बताएं, या विस्तृत मार्गदर्शन के लिए SMSI Education Hub और Country Guides देखें।"
        )
    else:
        prefix = "Quick check before sorting (condition matters):\n\n" if not hinglish else "Sahi bin batane se pehle ek chhota sawal:\n\n"
        reply = (
            f"{prefix}"
            f"{note_bullets}\n\n"
            "Reply with the item's condition (for example: 'clean and empty' vs 'used/food-soiled' or 'LED vs CFL bulb') and I will confirm the right SMSI category and steps."
        )

    links = _dedupe_links(
        [
            _nav_link("education", lang),
            _nav_link("countries", lang),
        ]
    )
    return reply, links


def _format_platform_or_country_reply(
    lang: str,
    hinglish: bool,
    ctx: dict[str, Any],
    *,
    is_country: bool,
) -> tuple[str, list[dict[str, str]]]:
    items = ctx.get("items") or []
    ctx_lines = str(ctx.get("context_text") or "").splitlines()
    link_candidates: list[dict[str, str] | None] = []
    summaries: list[str] = []

    for item in items[:3]:
        title = str(item.get("title") or "").strip()
        body = _strip_chunk_body(item, ctx_lines)
        url_path = str(item.get("url_path") or "").strip()
        if url_path:
            link_candidates.append(_build_link(url_path, title or url_path))
        if body:
            summaries.append(f"• {title}: {body}")

    joined = "\n".join(summaries)
    if is_country:
        if lang == "hi":
            reply = (
                "SMSI देश-वार कचरा नियम मार्गदर्शिका:\n\n"
                f"{joined}\n\n"
                "महत्वपूर्ण: राष्ट्रीय दिशानिर्देशों के बावजूद प्रत्येक शहर और नगरपालिका में बिन रंग व संग्रह नियम अलग हो सकते हैं। कृपया स्थानीय नगर नियम अवश्य जांचें।"
            )
        else:
            reply = (
                "Verified SMSI Country Waste Management Overview:\n\n"
                f"{joined}\n\n"
                "Important Reminder: National frameworks vary locally—always verify bin colors and accepted items with your city municipality."
            )
        link_candidates.extend([_nav_link("countries", lang), _nav_link("resources", lang)])
    else:
        if lang == "hi":
            reply = (
                "SMSI प्लेटफ़ॉर्म सुविधा मार्गदर्शिका:\n\n"
                f"{joined}\n\n"
                "नीचे दिए गए सत्यापित लिंक से सीधे संबंधित पृष्ठ खोलें।"
            )
        else:
            intro = "Here is how SMSI platform features work:\n\n" if not hinglish else "SMSI website features ki verified jankari:\n\n"
            reply = (
                f"{intro}{joined}\n\n"
                "Use the verified links below to open the corresponding SMSI section directly."
            )
        link_candidates.extend(
            [
                    _nav_link("community", lang),
                _nav_link("education", lang),
                _nav_link("wtb", lang),
                _nav_link("resources", lang),
                _nav_link("countries", lang),
            ]
        )
    return reply, _dedupe_links(link_candidates)


def _format_classification_and_education_reply(
    lang: str,
    hinglish: bool,
    ctx: dict[str, Any],
) -> tuple[str, list[dict[str, str]]]:
    items = ctx.get("items") or []
    ctx_lines = str(ctx.get("context_text") or "").splitlines()

    tax_map = {
        "taxonomy:wet-waste": "Wet Waste",
        "taxonomy:dry-waste": "Dry Waste",
        "taxonomy:hazardous-waste": "Hazardous Waste",
        "taxonomy:e-waste": "E-Waste",
    }
    matched_categories: list[str] = []
    extra_points: list[str] = []
    link_candidates: list[dict[str, str] | None] = []

    for item in items:
        cid = str(item.get("chunk_id") or "")
        url_path = str(item.get("url_path") or "")
        title = str(item.get("title") or "")
        if cid in tax_map and tax_map[cid] not in matched_categories:
            matched_categories.append(tax_map[cid])
        elif len(extra_points) < 2:
            body = _strip_chunk_body(item, ctx_lines)
            if body:
                extra_points.append(f"• {title}: {body}")
        if url_path and url_path != "/":
            link_candidates.append(_build_link(url_path, title or url_path))

    cat_blocks: list[str] = []
    for cat in matched_categories[:2]:
        guidance = WASTE_CLASS_GUIDANCE.get(cat, {})
        if lang == "hi":
            # Pull the Hindi curated body directly from the context item when available
            hi_body = ""
            target_cid = f"taxonomy:{cat.lower().replace(' ', '-')}"
            for item in items:
                if item.get("chunk_id") == target_cid:
                    hi_body = _strip_chunk_body(item, ctx_lines)
                    break
            cat_blocks.append(f"• श्रेणी — {cat}: {hi_body or guidance.get('disposal', '')}")
        else:
            cat_blocks.append(
                f"• Category — {cat}: {guidance.get('description', '')}\n  Safe Disposal: {guidance.get('disposal', '')}"
            )

    if cat_blocks and extra_points:
        body_sections = "\n".join(cat_blocks) + "\n\nAdditional Verified Guidance:\n" + "\n".join(extra_points) if lang != "hi" else "\n".join(cat_blocks) + "\n\nअतिरिक्त सत्यापित जानकारी:\n" + "\n".join(extra_points)
    elif cat_blocks:
        body_sections = "\n".join(cat_blocks)
    else:
        body_sections = "\n".join(extra_points)

    if lang == "hi":
        reply = (
            "सत्यापित SMSI कचरा प्रबंधन मार्गदर्शन:\n\n"
            f"{body_sections}\n\n"
            f"ध्यान दें: {_ASSISTANT_DISCLAIMER_HI} विस्तृत पाठ और सुरक्षित उदाहरणों के लिए आप Education Hub या Country Guides देख सकते हैं।"
        )
    else:
        lead = "SMSI Verified Waste Segregation Guidance:\n\n" if not hinglish else "Namaste! Sahi segregation (Geela / Sookha / Hazardous / E-Waste) ke niyam:\n\n"
        reply = (
            f"{lead}"
            f"{body_sections}\n\n"
            f"Next Steps & Note: {_ASSISTANT_DISCLAIMER_EN} Explore full safety guides in Education Hub or municipal rules in Country Guides."
        )

    link_candidates.extend(
        [
            _nav_link("education", lang),
            _nav_link("countries", lang),
            _nav_link("resources", lang),
        ]
    )
    return reply, _dedupe_links(link_candidates)


def _format_out_of_domain_reply(lang: str) -> tuple[str, list[dict[str, str]]]:
    if lang == "hi":
        reply = (
            "इस विषय से जुड़ी सत्यापित जानकारी SMSI ज्ञान आधार में उपलब्ध नहीं है।\n\n"
            "मैं विशेष रूप से कचरा पृथक्करण (Wet, Dry, Hazardous, E-Waste), रीसाइक्लिंग, कम्पोस्टिंग, "
            "Waste to Business और SMSI प्लेटफ़ॉर्म से जुड़े सवालों के लिए बनाया गया हूँ।\n"
            "आप पूछ सकते हैं: 'रसोई का कचरा कैसे अलग करें?' या 'LED बल्ब कहाँ डालें?'"
        )
    else:
        reply = (
            "I could not find verified SMSI knowledge matching that topic, as I specialize in waste sorting, "
            "recycling, composting, hazardous/e-waste safety, Waste-to-Business education, and SMSI platform features.\n\n"
            "Try asking about separating kitchen waste, empty medicine blister packs, plastics, or Waste-to-Business ideas—or explore SMSI tools using the links below."
        )

    links = _dedupe_links(
        [
            _nav_link("education", lang),
            _nav_link("wtb", lang),
            _nav_link("resources", lang),
        ]
    )
    return reply, links


def generate_smart_assistant_reply(
    *,
    message: Any,
    history: Any = None,
    language_code: str = "en",
    database: Database | None = None,
    max_message_length: int = DEFAULT_MAX_MESSAGE_LENGTH,
    max_history_turns: int = DEFAULT_MAX_HISTORY_TURNS,
    app_config: Any = None,
) -> dict[str, Any]:
    """
    Generate a verified, deterministic, zero-paid-API conversational response.

    Never invokes Gemini or external APIs; safely degrades to static SMSI catalogs
    if the optional MongoDB knowledge overlay is unavailable.
    """
    del app_config  # Explicitly unused: zero external API credentials required
    started = time.perf_counter()

    cleaned_message = validate_assistant_message(message, max_length=max_message_length)
    cleaned_history = validate_assistant_history(
        history,
        max_turns=max_history_turns,
        max_message_length=max_message_length,
    )

    effective_query = _resolve_effective_query(cleaned_message, cleaned_history)
    hinglish = _is_hinglish(cleaned_message) or _is_hinglish(effective_query)
    eff_lang = detect_query_language(effective_query, ui_language=language_code)

    tokens = set(_normalize_tokens(effective_query))
    concepts = _expand_concepts(tokens)
    has_business_intent = (
        "business" in concepts
        or bool(tokens & _BUSINESS_INTENT_TOKENS)
        or "waste to business" in effective_query.lower()
        or "earn from waste" in effective_query.lower()
        or ("₹" in effective_query and bool(concepts or ("waste" in effective_query.lower()) or ("कचर" in effective_query)))
    )

    ctx = retrieve_smsi_context_safe(
        effective_query,
        language_code=eff_lang,
        database=database,
    )
    resp_lang = str(ctx.get("response_language") or eff_lang)
    items = ctx.get("items") or []

    if _is_greeting_query(cleaned_message, concepts, has_business_intent):
        intent = "greeting"
        reply_text, links = _format_greeting_reply(resp_lang, hinglish)
    elif ctx.get("local_limitation_detected"):
        intent = "local_boundary"
        reply_text, links = _format_local_boundary_reply(resp_lang, ctx)
    elif has_business_intent:
        intent = "business_advisor"
        reply_text, links = _format_business_advisor_reply(effective_query, resp_lang, hinglish, ctx)
    elif ctx.get("ambiguity_detected"):
        intent = "clarification"
        reply_text, links = _format_ambiguity_reply(resp_lang, hinglish, ctx)
    elif items:
        top_type = str(items[0].get("source_type") or "")
        if top_type == "smsi_country_guide":
            intent = "country_guide"
            reply_text, links = _format_platform_or_country_reply(resp_lang, hinglish, ctx, is_country=True)
        elif top_type == "smsi_platform":
            intent = "platform_navigation"
            reply_text, links = _format_platform_or_country_reply(resp_lang, hinglish, ctx, is_country=False)
        else:
            intent = "waste_guidance"
            reply_text, links = _format_classification_and_education_reply(resp_lang, hinglish, ctx)
    else:
        intent = "out_of_domain"
        reply_text, links = _format_out_of_domain_reply(resp_lang)

    if len(reply_text) > MAX_REPLY_CHARS:
        reply_text = reply_text[: MAX_REPLY_CHARS - 3].rsplit(" ", 1)[0].strip() + "..."

    latency_ms = round((time.perf_counter() - started) * 1000.0, 2)
    return {
        "reply": reply_text,
        "links": links,
        "model": SMART_ASSISTANT_MODEL_ID,
        "intent": intent,
        "usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "thought_tokens": 0,
            "total_tokens": 0,
            "usage_status": "not_applicable",
        },
        "cost": {
            "estimated_cost_usd": 0.0,
            "cost_status": "zero_tokens",
            "paid_api_used": False,
        },
        "grounding": {
            "status": ctx.get("status"),
            "grounded": bool(ctx.get("grounded")),
            "response_language": resp_lang,
            "ambiguity_detected": bool(ctx.get("ambiguity_detected")),
            "local_limitation_detected": bool(ctx.get("local_limitation_detected")),
            "sources": [
                {
                    "chunk_id": item["chunk_id"],
                    "source_type": item["source_type"],
                    "url_path": item["url_path"],
                }
                for item in items
            ],
        },
        "latency_ms": latency_ms,
    }
