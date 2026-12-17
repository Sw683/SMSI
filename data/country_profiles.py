"""
data/country_profiles.py - Curated bilingual country waste-management profiles.

Design principles:
1. Prioritizes 8 featured countries (IN, DE, JP, US, GB, AU, CA, FR) while cleanly
   representing all 15 nations from GLOBAL_COUNTRIES in compact directory, detail,
   and two-country comparison views.
2. Every factual policy, statistic, and external URL includes attribution and a
   reporting/verification date; unverified national details are transparently marked
   pending instead of fabricated.
3. Explicitly separates national frameworks from local city/municipal/state rules.
4. Both English ('en') and Hindi ('hi') copy are maintained symmetrically.
"""

from __future__ import annotations

from typing import Any

COUNTRY_VERIFIED_DATE = "2026-12-17"

CONTINENT_DEFINITIONS: tuple[dict[str, Any], ...] = (
    {"key": "asia", "en": "Asia", "hi": "एशिया"},
    {"key": "europe", "en": "Europe", "hi": "यूरोप"},
    {"key": "north_america", "en": "North America", "hi": "उत्तरी अमेरिका"},
    {"key": "oceania", "en": "Oceania", "hi": "ओशिनिया"},
    {"key": "south_america", "en": "South America", "hi": "दक्षिण अमेरिका"},
    {"key": "africa", "en": "Africa", "hi": "अफ़्रीका"},
)


def _bi(en_text: str, hi_text: str) -> dict[str, str]:
    """Build a compact English/Hindi translation dictionary."""
    return {"en": en_text, "hi": hi_text}


def _pending_compare(en_note: str, hi_note: str) -> dict[str, str]:
    """Build an honest pending comparison value when national details are not yet verified."""
    return {"en": en_note, "hi": hi_note}


COUNTRY_PROFILES: tuple[dict[str, Any], ...] = (
    {
        "code": "IN",
        "slug": "india",
        "flag_emoji": "🇮🇳",
        "continent_key": "asia",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("India", "भारत"),
        "region": _bi("South Asia", "दक्षिण एशिया"),
        "highlight": _bi(
            "National wet/dry/sanitary separation rules implemented across city municipalities and EPR portals.",
            "शहरी नगर निकायों और EPR पोर्टल द्वारा लागू राष्ट्रीय गीला, सूखा और सैनिटरी कचरा पृथक्करण प्रणाली।",
        ),
        "overview": {
            "summary": _bi(
                "India manages municipal waste through a two-tier model: federal rules from MoEFCC and CPCB set stream standards and Extended Producer Responsibility (EPR), while state boards and Urban Local Bodies run door-to-door pickup.",
                "भारत में कचरा प्रबंधन दो-स्तरीय ढाँचे से चलता है: MoEFCC और CPCB राष्ट्रीय नियम व EPR तय करते हैं, जबकि राज्य बोर्ड और नगर निकाय घर-घर संग्रहण चलाते हैं।",
            ),
            "national_vs_local": _bi(
                "National rules define wet, dry, sanitary, e-waste, and battery streams; daily collection times and bin colors differ across municipal corporations like BBMP, MCD, SWaCH, and BMC.",
                "राष्ट्रीय नियम गीले, सूखे, सैनिटरी, ई-कचरा और बैटरी प्रवाह तय करते हैं; दैनिक संग्रह समय और डिब्बों का विवरण प्रत्येक नगर निगम (BBMP, MCD, BMC आदि) के अनुसार बदलता है।",
            ),
            "details": _bi(
                "Alongside municipal crews, informal kabadiwala networks and cooperative aggregators recover clean paper, metals, glass, and rigid plastics before landfill transfer under Swachh Bharat Mission frameworks.",
                "नगर निगम सेवाओं के साथ, स्वच्छ भारत मिशन के अंतर्गत कबाड़ीवाला नेटवर्क और सहकारी केंद्र लैंडफिल में जाने से पहले स्वच्छ कागज, धातु, कांच और कठोर प्लास्टिक की पुनः प्राप्ति करते हैं।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Separate organic wet kitchen scraps from clean dry recyclables at source.",
                    "रसोई के गीले जैविक कचरे को स्वच्छ सूखे पुनर्चक्रणीय कचरे से स्रोत पर ही अलग रखें।",
                ),
                _bi(
                    "Wrap domestic sanitary waste securely and hand over separately from wet/dry fractions.",
                    "घरेलू सैनिटरी कचरे को सुरक्षित लपेटकर गीले और सूखे कचरे से अलग सौंपें।",
                ),
                _bi(
                    "Keep batteries, expired medicines, bulbs, and e-waste out of municipal wet or dry carts.",
                    "बैटरी, अवधि-पार दवाएँ, बल्ब और ई-कचरा नगर निगम की सामान्य गाड़ी में न डालें।",
                ),
            ],
            "details": _bi(
                "Clean, dry newspapers, cardboard, metal cans, and rinsed rigid containers should stay free of food grease so informal recyclers or Material Recovery Facilities (MRFs) can recover material value.",
                "साफ व सूखे अखबार, गत्ता, धातु के डिब्बे और धुले प्लास्टिक बर्तन भोजन के दागों से मुक्त होने पर ही MRF और स्थानीय रीसायकलर द्वारा सफलतापूर्वक पुनर्चक्रित हो पाते हैं।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Door-to-door ward carts route wet waste to aerobic composting or bio-methanation and dry waste to Material Recovery Facilities.",
                    "वार्ड स्तर की गाड़ियाँ गीले कचरे को कम्पोस्टिंग/बायो-मीथेन और सूखे कचरे को MRF केंद्रों तक भेजती हैं।",
                ),
                _bi(
                    "Producers, importers, and brand owners register digitally on CPCB EPR portals for plastics, e-waste, and batteries.",
                    "निर्माता और ब्रांड मालिक प्लास्टिक, ई-कचरा व बैटरी के लिए CPCB EPR पोर्टल पर डिजिटल रूप से पंजीकरण करते हैं।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "Digital EPR tracking active; unified national household recycling % pending standardized state-by-state annual compilation.",
                    "डिजिटल EPR ट्रैकिंग सक्रिय; एकीकृत राष्ट्रीय घरेलू रीसाइक्लिंग % हेतु राज्यवार वार्षिक संकलन प्रगति पर है।",
                ),
                "source": "Central Pollution Control Board (CPCB)",
                "reporting_date": "2026-12-17",
                "url": "https://swm.cpcb.gov.in/",
            },
            "details": _bi(
                "CPCB operates centralized online portals covering Solid Waste Management (swm.cpcb.gov.in), Plastic Waste EPR (pwm.cpcb.gov.in), E-Waste Rules, and Battery EPR tracking nationwide.",
                "CPCB देशभर में ठोस कचरा (swm.cpcb.gov.in), प्लास्टिक EPR (pwm.cpcb.gov.in), ई-कचरा और बैटरी प्रबंधन के लिए केंद्रीकृत ऑनलाइन पोर्टल संचालित करता है।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Solid Waste Management Rules (2016 Framework & 2026 Revision)", "ठोस कचरा प्रबंधन नियम (2016 ढाँचा व 2026 संशोधन)"),
                    "year": "2016 / 2026",
                    "scope": _bi("National (MoEFCC)", "राष्ट्रीय (MoEFCC)"),
                    "summary": _bi(
                        "Mandates source segregation (wet, dry, sanitary, special care) and Bulk Waste Generator on-site processing.",
                        "स्रोत पर पृथक्करण और बड़े कचरा उत्पादकों के लिए स्थल पर प्रसंस्करण अनिवार्य करता है।",
                    ),
                    "url": "https://swm.cpcb.gov.in/",
                },
                {
                    "title": _bi("Plastic Waste Management Amendment Rules & EPR", "प्लास्टिक अपशिष्ट प्रबंधन संशोधन नियम और EPR"),
                    "year": "2022",
                    "scope": _bi("National (CPCB)", "राष्ट्रीय (CPCB)"),
                    "summary": _bi(
                        "Phases out selected single-use plastics and assigns binding recycling/reuse EPR targets to packaging producers.",
                        "चयनित एकल-उपयोग प्लास्टिक पर रोक लगाता है और उत्पादकों के लिए बाध्यकारी EPR लक्ष्य निर्धारित करता है।",
                    ),
                    "url": "https://pwm.cpcb.gov.in/",
                },
                {
                    "title": _bi("E-Waste & Battery Waste Management Rules", "ई-कचरा एवं बैटरी अपशिष्ट प्रबंधन नियम"),
                    "year": "2022",
                    "scope": _bi("National (CPCB)", "राष्ट्रीय (CPCB)"),
                    "summary": _bi(
                        "Channels electronics and all battery chemistries through CPCB-registered dismantlers and producers via EPR certificates.",
                        "EPR प्रमाणपत्रों के माध्यम से ई-कचरे व सभी बैटरियों को अधिकृत पुनर्चक्रणकर्ताओं तक भेजना सुनिश्चित करता है।",
                    ),
                    "url": "https://cpcb.gov.in/e-waste-rules",
                },
            ],
            "details": _bi(
                "While MoEFCC/CPCB notifications apply across India, individual city municipal bylaws specify penalties, user fees, and collection schedules.",
                "जबकि MoEFCC/CPCB नियम पूरे देश में लागू हैं, शुल्क, जुर्माना और संग्रह समय स्थानीय नगर निगम उप-नियमों से तय होते हैं।",
            ),
        },
        "business_links": [
            {
                "id": "vermicompost-composting",
                "reason": _bi(
                    "High urban organic waste volumes make small compost/vermicompost units a strong local fit when sourced from segregated kitchens.",
                    "शहरी गीले कचरे की अधिकता के कारण अलग किए गए रसोई कचरे से वर्मीकम्पोस्ट इकाई अत्यंत उपयुक्त है।",
                ),
            },
            {
                "id": "plastic-collection-sorting",
                "reason": _bi(
                    "Supports B2B dry-polymer sorting aligned with CPCB Plastic EPR traceability.",
                    "CPCB प्लास्टिक EPR के अनुरूप सूखे पॉलीमर संग्रहण व छंटाई केंद्रों से जुड़ने योग्य।",
                ),
            },
            {
                "id": "ewaste-authorized-collection-point",
                "reason": _bi(
                    "Educational guide on partnering safely with CPCB-authorized EPR recyclers (no informal smelting).",
                    "CPCB-अधिकृत EPR रीसायकलर के साथ सुरक्षित ई-कचरा संग्रहण साझेदारी पर शैक्षिक मार्गदर्शन।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "CPCB India",
                    "title": _bi("Central Pollution Control Board Main Portal", "केंद्रीय प्रदूषण नियंत्रण बोर्ड (CPCB) मुख्य पोर्टल"),
                    "url": "https://cpcb.gov.in/",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "CPCB SWM",
                    "title": _bi("CPCB Solid Waste Management Portal", "CPCB ठोस कचरा प्रबंधन पोर्टल"),
                    "url": "https://swm.cpcb.gov.in/",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "MoEFCC",
                    "title": _bi("Ministry of Environment, Forest and Climate Change", "पर्यावरण, वन और जलवायु परिवर्तन मंत्रालय"),
                    "url": "https://moef.gov.in/",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [
                {
                    "title": "Season 3, Episode 07- E-Waste Recycling: Moving from Challenges to Solutions",
                    "channel": "Karo Sambhav",
                    "url": "https://www.youtube.com/watch?v=tvL4hQEJD-I",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                    "note": _bi("Covers India's formal EPR collection ecosystem and safe dismantling transition.", "भारत के औपचारिक EPR ई-कचरा संग्रहण और सुरक्षित निस्तारण की व्याख्या।"),
                }
            ],
        },
        "compare": {
            "waste_segregation": _bi(
                "Wet, dry, sanitary & domestic hazardous separation mandated nationally; ward carts vary by city.",
                "राष्ट्रीय स्तर पर गीला, सूखा, सैनिटरी व घरेलू खतरनाक कचरा पृथक्करण अनिवार्य; वार्ड नियम शहर अनुसार।",
            ),
            "recycling_systems": _bi(
                "Municipal MRFs combined with informal kabadiwala networks and digital CPCB EPR registries.",
                "नगर निगम MRF, स्थानीय कबाड़ीवाला नेटवर्क और डिजिटल CPCB EPR पंजीकरण का संयोजन।",
            ),
            "ewaste_management": _bi(
                "E-Waste Rules (2022) require CPCB EPR registration and handover only to authorized recyclers.",
                "ई-कचरा नियम (2022) के अंतर्गत CPCB EPR पंजीकरण और केवल अधिकृत रीसायकलर को सौंपना आवश्यक।",
            ),
            "organic_waste_management": _bi(
                "Wet organic waste prioritized for aerobic composting, vermicomposting, and urban bio-CNG.",
                "गीले जैविक कचरे के लिए एरोबिक कम्पोस्टिंग, वर्मीकम्पोस्टिंग और बायो-CNG को प्राथमिकता।",
            ),
            "major_policies": _bi(
                "SWM Rules (2016 / 2026 revision), PWM EPR Rules (2022), E-Waste & Battery Rules (2022).",
                "SWM नियम (2016 / 2026 संशोधन), PWM EPR नियम (2022), ई-कचरा और बैटरी नियम (2022)।",
            ),
        },
    },
    {
        "code": "DE",
        "slug": "germany",
        "flag_emoji": "🇩🇪",
        "continent_key": "europe",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("Germany", "जर्मनी"),
        "region": _bi("Europe", "यूरोप"),
        "highlight": _bi(
            "Multi-bin source separation, Pfand container deposits, and statutory EPR packaging recovery.",
            "रंग-कोडित बहु-बिन पृथक्करण, Pfand बोतल जमा प्रणाली और कानूनी पैकेजिंग पुनर्प्राप्ति।",
        ),
        "overview": {
            "summary": _bi(
                "Germany operates a mature circular-economy framework built on the Circular Economy Act (KrWG), dual-system packaging EPR, neighborhood color-sorted glass banks, and mandatory landfilling restrictions on untreated municipal waste.",
                "जर्मनी का कचरा प्रबंधन सर्कुलर इकॉनमी अधिनियम (KrWG), पैकेजिंग EPR प्रणाली, रंग-आधारित कांच संग्रह और अनुपचारित लैंडफिलिंग पर प्रतिबंध पर आधारित है।",
            ),
            "national_vs_local": _bi(
                "Federal statutes (KrWG, VerpackG, ElektroG, BattG) mandate national quotas and producer take-back; individual districts (Landkreise) determine exact paper-bin colors and Biotonne schedules.",
                "संघीय कानून (KrWG, VerpackG, ElektroG, BattG) राष्ट्रीय नियम तय करते हैं, जबकि स्थानीय जिले कागज़ बिन का रंग और संग्रहण दिवस तय करते हैं।",
            ),
            "details": _bi(
                "Untreated municipal solid waste landfilling ended nationwide in 2005, routing residuals through material recovery or regulated thermal recovery facilities.",
                "जर्मनी में 2005 से अनुपचारित नगरपालिका कचरे की सीधी लैंडफिलिंग बंद है, जिससे सामग्री व ऊर्जा पुनर्प्राप्ति सुनिश्चित होती है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Gelbe Tonne / Gelber Sack collects lightweight sales packaging (plastics, metals, drink cartons) — never non-packaging plastics.",
                    "Gelbe Tonne / Gelber Sack में केवल हल्की पैकेजिंग (प्लास्टिक, धातु, कार्टन) डाली जाती है, खिलौने या टूथब्रश नहीं।",
                ),
                _bi(
                    "Separate Papiertonne (clean paper/card), Biotonne (kitchen & garden organics), and color-sorted Altglas (white/green/brown glass).",
                    "स्वच्छ कागज (Papiertonne), जैविक कचरा (Biotonne) और रंग के अनुसार कांच (Altglas) अलग-अलग संग्रहण में जाते हैं।",
                ),
                _bi(
                    "Return Pfand deposit bottles and cans to retail reverse-vending machines; keep electronics and batteries for retail or Wertstoffhof take-back.",
                    "Pfand वाली बोतलें व डिब्बे सुपरमार्केट मशीन में लौटाएँ; ई-कचरा व बैटरियाँ रिटेल या Wertstoffhof केंद्रों पर दें।",
                ),
            ],
            "details": _bi(
                "Greasy food containers and hygiene waste belong in Restmuell (residual bin) to protect high-grade paper and organic compost batches.",
                "तेल से सने डिब्बे व स्वच्छता अपशिष्ट Restmuell में डाले जाते हैं ताकि कागज और जैविक कम्पोस्ट की गुणवत्ता बनी रहे।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Automated optical sorting plants separate lightweight Dual System packaging into polymer and metal bales.",
                    "स्वचालित ऑप्टिकल छंटाई संयंत्र पैकेजिंग कचरे को अलग-अलग पॉलीमर और धातु श्रेणियों में अलग करते हैं।",
                ),
                _bi(
                    "Biotonne organics go to industrial anaerobic digestion (biogas) and agricultural compost.",
                    "Biotonne से एकत्र जैविक कचरे का उपयोग बायोगैस उत्पादन और उच्च-गुणवत्ता कम्पोस्ट बनाने में होता है।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "69.4% overall packaging recycling (97.1% total packaging recovery incl. energy); EU-reported e-waste collection ~44.3% vs 65% target.",
                    "पैकेजिंग रीसाइक्लिंग 69.4% (कुल पुनर्प्राप्ति 97.1%); ई-कचरा संग्रहण ~44.3% (65% EU लक्ष्य की तुलना में)।",
                ),
                "source": "German Environment Agency (Umweltbundesamt / UBA) & ZSVR",
                "reporting_date": "2026-12-17",
                "url": "https://www.umweltbundesamt.de/en/topics/waste-resources",
            },
            "details": _bi(
                "Municipal Wertstoffhoefe accept bulky waste, garden prunings, scrap metal, appliances, and paints; supermarkets above size thresholds also accept small electronics.",
                "नगरपालिका Wertstoffhof केंद्र भारी कचरा, धातु, उपकरण और पेंट स्वीकार करते हैं, तथा बड़े सुपरमार्केट छोटे ई-उपकरण वापस लेते हैं।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Kreislaufwirtschaftsgesetz (KrWG — Circular Economy Act)", "KrWG — जर्मन सर्कुलर इकॉनमी अधिनियम"),
                    "year": "2012 / Amended",
                    "scope": _bi("Federal (Germany)", "संघीय (जर्मनी)"),
                    "summary": _bi(
                        "Establishes the five-step waste hierarchy and EU municipal recycling benchmarks (55% by 2025, 65% by 2035).",
                        "पाँच-स्तरीय कचरा पदानुक्रम और EU नगरपालिका रीसाइक्लिंग लक्ष्य स्थापित करता है।",
                    ),
                    "url": "https://www.umweltbundesamt.de/en/topics/waste-resources",
                },
                {
                    "title": _bi("VerpackG (Packaging Act) & Central Packaging Register", "VerpackG पैकेजिंग अधिनियम"),
                    "year": "2019 / Amended",
                    "scope": _bi("Federal (Germany / ZSVR)", "संघीय (जर्मनी)"),
                    "summary": _bi(
                        "Mandates producer registration in LUCID, Dual System participation, and expanded Pfand beverage deposits.",
                        "उत्पादकों के लिए LUCID पंजीकरण, ड्यूल सिस्टम भागीदारी और Pfand जमा प्रणाली अनिवार्य करता है।",
                    ),
                    "url": "https://www.umweltbundesamt.de/en/topics/waste-resources",
                },
                {
                    "title": _bi("ElektroG (WEEE Act) & EU Batteries Regulation (EU) 2023/1542", "ElektroG एवं EU बैटरी विनियम 2023/1542"),
                    "year": "2023",
                    "scope": _bi("EU / Federal Germany", "EU / संघीय जर्मनी"),
                    "summary": _bi(
                        "Expands retail take-back duties for e-waste and tightens European collection and metal recovery rules for batteries.",
                        "खुदरा दुकानों की ई-कचरा वापसी जिम्मेदारी बढ़ाता है और बैटरी धातु पुनर्प्राप्ति मानक सख्त करता है।",
                    ),
                    "url": "https://eur-lex.europa.eu/eli/reg/2023/1542/oj",
                },
            ],
            "details": _bi(
                "Separate biowaste collection (BioAbfV) is legally required nationwide alongside EU circular reporting monitored by Eurostat and UBA.",
                "राष्ट्रीय जैविक कचरा पृथक्करण (BioAbfV) कानूनन आवश्यक है, जिसकी निगरानी UBA और यूरोस्टैट द्वारा की जाती है।",
            ),
        },
        "business_links": [
            {
                "id": "authorized-glass-metal-scrap-supply",
                "reason": _bi(
                    "Illustrates clean color-sorted glass cullet and ferrous/non-ferrous scrap quality standards valued by European recyclers.",
                    "यूरोपीय रीसायकलरों द्वारा अपेक्षित रंग-आधारित स्वच्छ कांच और धातु छंटाई मानकों को दर्शाता है।",
                ),
            },
            {
                "id": "corrugated-gift-packaging",
                "reason": _bi(
                    "Demonstrates plastic-free paper void-fill & fiber reuse supporting packaging waste prevention.",
                    "प्लास्टिक-मुक्त पैकेजिंग और गत्ते के पुनः उपयोग को प्रोत्साहित करता है।",
                ),
            },
            {
                "id": "garden-compost-soil-blends",
                "reason": _bi(
                    "Explains clean carbon/nitrogen aerobic composting standards matching municipal Biotonne best practices.",
                    "नगरपालिका जैविक खाद उत्पादन मानकों के अनुरूप स्वच्छ कम्पोस्टिंग विधि समझाता है।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "Umweltbundesamt (UBA)",
                    "title": _bi("German Environment Agency — Waste & Resources", "जर्मन पर्यावरण एजेंसी — अपशिष्ट व संसाधन"),
                    "url": "https://www.umweltbundesamt.de/en/topics/waste-resources",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "European Environment Agency",
                    "title": _bi("EEA Waste & Recycling Topic Hub", "यूरोपीय पर्यावरण एजेंसी — अपशिष्ट विश्लेषण"),
                    "url": "https://www.eea.europa.eu/en/topics/in-depth/waste-and-recycling",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "Eurostat",
                    "title": _bi("EU Municipal Waste Statistics", "EU नगरपालिका अपशिष्ट आँकड़े"),
                    "url": "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Municipal_waste_statistics",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [
                {
                    "title": "Inside the world of industrial symbiosis | The origins of the circular economy",
                    "channel": "Ellen MacArthur Foundation",
                    "url": "https://www.youtube.com/watch?v=23Almogc-_Y",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                    "note": _bi("European circular resource-exchange context (country-specific German video pending verification).", "यूरोपीय चक्रीय संसाधन विनिमय उदाहरण (जर्मनी-विशिष्ट वीडियो सत्यापन लंबित)।"),
                }
            ],
        },
        "compare": {
            "waste_segregation": _bi(
                "Strict multi-bin color system (Yellow packaging, Blue paper, Brown Bio, Black residual + color glass banks).",
                "रंग-आधारित बहु-बिन प्रणाली (पीला पैकेजिंग, नीला कागज, भूरा जैविक, काला अवशिष्ट व कांच बैंक)।",
            ),
            "recycling_systems": _bi(
                "Producer-financed Dual Systems, municipal Wertstoffhoefe, and supermarket Pfand reverse vending.",
                "उत्पादक-वित्तपोषित ड्यूल सिस्टम, Wertstoffhof केंद्र और सुपरमार्केट Pfand वापसी मशीनें।",
            ),
            "ewaste_management": _bi(
                "ElektroG shared municipality/retail take-back; ~44.3% documented collection vs 65% EU target.",
                "ElektroG के तहत नगर निकाय व खुदरा वापसी; ~44.3% दर्ज संग्रहण (65% लक्ष्य के विरुद्ध)।",
            ),
            "organic_waste_management": _bi(
                "Nationwide mandatory Biotonne feeding anaerobic biogas digestion and agricultural compost.",
                "देशव्यापी अनिवार्य Biotonne द्वारा बायोगैस संयंत्र और कृषि कम्पोस्ट उत्पादन।",
            ),
            "major_policies": _bi(
                "KrWG (Circular Economy Act), VerpackG, ElektroG, BattG, EU Batteries Reg 2023/1542.",
                "KrWG, VerpackG, ElektroG, BattG और EU बैटरी विनियम 2023/1542।",
            ),
        },
    },
    {
        "code": "JP",
        "slug": "japan",
        "flag_emoji": "🇯🇵",
        "continent_key": "asia",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("Japan", "जापान"),
        "region": _bi("East Asia", "पूर्वी एशिया"),
        "highlight": _bi(
            "Highly detailed city sorting schedules, Home Appliance Recycling Law, and 3R material circulation.",
            "विस्तृत शहरी कचरा छंटाई अनुसूची, होम अप्लायंस रीसाइक्लिंग कानून और 3R संसाधन चक्र।",
        ),
        "overview": {
            "summary": _bi(
                "Japan enforces a Sound Material-Cycle Society model pairing national product-stewardship laws with disciplined neighborhood sorting calendars published by municipal city and ward halls.",
                "जापान 'साउंड मटेरियल-साइकिल सोसायटी' ढाँचे का पालन करता है, जहाँ राष्ट्रीय उत्पादक कानून और नगरपालिका की स्पष्ट छंटाई समय-सारणी एक साथ कार्य करते हैं।",
            ),
            "national_vs_local": _bi(
                "National laws cover PET/containers, plastics lifecycle (2022), and major appliances; cities and wards set exact category counts (often 4 to 20+), bag colors, and collection days.",
                "राष्ट्रीय कानून प्लास्टिक चक्र व बड़े उपकरणों पर लागू होते हैं; शहर व वार्ड सटीक श्रेणी संख्या, पारदर्शी बैग नियम और संग्रहण दिन तय करते हैं।",
            ),
            "details": _bi(
                "Residents follow local Gomi Dashikata guides closely so high-purity PET bottles, aluminum/steel cans, and cartons circulate back into manufacturing cleanly.",
                "निवासी स्थानीय 'गोमी दाशिकाता' निर्देशिका का पालन करते हैं ताकि PET बोतलें, डिब्बे और कार्टन स्वच्छ रूप से पुनः विनिर्माण में उपयोग हो सकें।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Drain water from kitchen scraps before placing in Moeru Gomi (burnable waste) on designated mornings.",
                    "गीले रसोई कचरे का पानी अच्छी तरह छानकर निर्धारित सुबह 'मोएरू गोमी' (दहनशील कचरा) में दें।",
                ),
                _bi(
                    "Rinse PET bottles, remove caps and plastic labels if required locally, and keep cans separate under Shigen Gomi (recyclables).",
                    "PET बोतलें धोएँ, स्थानीय नियमानुसार ढक्कन व लेबल हटाएँ, और 'शिगेन गोमी' में अलग रखें।",
                ),
                _bi(
                    "Wrap ceramics and sharp glass in thick paper with warning text; book municipal fee stickers for oversized Sodai Gomi.",
                    "कांच व सिरेमिक को मोटे कागज़ में लपेटकर चेतावनी लिखें; बड़े फर्नीचर (Sodai Gomi) के लिए शुल्क टिकट बुक करें।",
                ),
            ],
            "details": _bi(
                "Supermarkets frequently maintain collection boxes at entrances for cleaned foam food trays and rinsed milk cartons.",
                "जापान में कई सुपरमार्केट प्रवेश द्वार पर धुले हुए फोम ट्रे और दूध के कार्टन जमा करने के डिब्बे रखते हैं।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Containers and Packaging Recycling framework separates rinsed glass, PET bottles, paper cartons, and clean plastic trays.",
                    "कंटेनर व पैकेजिंग प्रणाली के अंतर्गत धुला कांच, PET बोतलें, कार्टन और प्लास्टिक ट्रे अलग से एकत्रित होते हैं।",
                ),
                _bi(
                    "Home Appliance Recycling Law requires consumers/retailers/manufacturers to coordinate recycling of TVs, fridges, washers, and AC units.",
                    "होम अप्लायंस रीसाइक्लिंग कानून टीवी, फ्रिज, वाशिंग मशीन और एसी के अधिकृत पुनर्चक्रण को अनिवार्य बनाता है।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "Official MoEJ 3R policy frameworks documented; verified single current-year national headline % pending direct MoEJ statistical table verification.",
                    "आधिकारिक MoEJ 3R नीतियाँ सत्यापित; नवीनतम एकल राष्ट्रीय रीसाइक्लिंग प्रतिशत की प्रत्यक्ष तालिका जाँच लंबित।",
                ),
                "source": "Ministry of the Environment, Japan (MoEJ)",
                "reporting_date": "2026-12-17",
                "url": "https://www.env.go.jp/en/recycle/",
            },
            "details": _bi(
                "Because Japan has limited landfill land area, clean sorting combined with high-efficiency waste-to-energy incineration reduces final landfill volume sharply.",
                "सीमित भूमि उपलब्धता के कारण स्वच्छ छंटाई और उन्नत ऊर्जा-पुनर्प्राप्ति प्रसंस्करण द्वारा अंतिम लैंडफिल भार को न्यूनतम रखा जाता है।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Basic Act for Establishing a Sound Material-Cycle Society", "साउंड मटेरियल-साइकिल सोसायटी मूल अधिनियम"),
                    "year": "2000",
                    "scope": _bi("National (MoEJ)", "राष्ट्रीय (MoEJ)"),
                    "summary": _bi(
                        "Umbrella Japanese law embedding 3R resource prioritization (Reduce, Reuse, Recycle) across national ministries.",
                        "राष्ट्रीय स्तर पर 3R (न्यूनीकरण, पुनः उपयोग, पुनर्चक्रण) को कानूनी प्राथमिकता देने वाला मुख्य ढाँचा।",
                    ),
                    "url": "https://www.env.go.jp/en/recycle/",
                },
                {
                    "title": _bi("Plastic Resource Circulation Act", "प्लास्टिक संसाधन संचरण अधिनियम"),
                    "year": "2022",
                    "scope": _bi("National (MoEJ / METI)", "राष्ट्रीय (MoEJ / METI)"),
                    "summary": _bi(
                        "Enacted April 2022 to guide eco-design, curb single-use plastics, and unify municipal/corporate plastic recovery.",
                        "अप्रैल 2022 में लागू होकर पर्यावरण-अनुकूल डिज़ाइन, एकल-उपयोग प्लास्टिक कमी व संग्रहण को बढ़ावा देता है।",
                    ),
                    "url": "https://www.env.go.jp/en/recycle/",
                },
                {
                    "title": _bi("Home Appliance Recycling Law", "घरेलू उपकरण पुनर्चक्रण कानून"),
                    "year": "2001",
                    "scope": _bi("National (Japan)", "राष्ट्रीय (जापान)"),
                    "summary": _bi(
                        "Mandates take-back and specified material recovery for TVs, refrigerators, air conditioners, and washing machines.",
                        "टीवी, फ्रिज, एयर कंडीशनर और वाशिंग मशीन की वापसी व धातु पुनर्प्राप्ति अनिवार्य करता है।",
                    ),
                    "url": "https://www.env.go.jp/en/recycle/",
                },
            ],
            "details": _bi(
                "Municipal category counts range significantly — for example Tokyo wards group broadly while specialty towns like Kamikatsu sort over 40 subcategories.",
                "स्थानीय छंटाई श्रेणियाँ शहरों में भिन्न हैं — टोक्यो के वार्ड कम श्रेणियाँ रखते हैं जबकि कामिकात्सु जैसे कस्बे 40+ उप-श्रेणियाँ करते हैं।",
            ),
        },
        "business_links": [
            {
                "id": "clean-container-reuse",
                "reason": _bi(
                    "Connects clean container rinsing and material sorting discipline with safe non-food reuse models.",
                    "स्वच्छ धुलाई और सुरक्षित गैर-खाद्य कंटेनर पुनः उपयोग मॉडल से जोड़ता है।",
                ),
            },
            {
                "id": "paper-bags-enterprise",
                "reason": _bi(
                    "Low-waste paper carrier alternatives aligned with plastic packaging reduction.",
                    "प्लास्टिक बैग विकल्प के रूप में कागज़ कैरी बैग उद्यम मॉडल प्रस्तुत करता है।",
                ),
            },
            {
                "id": "upcycled-clothing-alterations",
                "reason": _bi(
                    "Reflects lifetime-extension repair culture alongside Japan's Mottainai resource-conservation ethos.",
                    "मोट्टाइनाई (संसाधन संरक्षण) संस्कृति के अनुरूप मरम्मत और अपसाइक्लिंग मॉडल।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "Ministry of the Environment, Japan",
                    "title": _bi("MoEJ Sound Material-Cycle Society & Recycling Policy", "MoEJ 3R और रीसाइक्लिंग नीति पोर्टल"),
                    "url": "https://www.env.go.jp/en/recycle/",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "UNEP GWMO",
                    "title": _bi("Global Waste Management Outlook (Asia-Pacific Context)", "वैश्विक कचरा प्रबंधन आउटलुक (UNEP)"),
                    "url": "https://wedocs.unep.org/handle/20.500.11822/44939",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [
                {
                    "title": "Achieving a better environment in Asia-Pacific by developing sustainable & circular bioeconomy (vt)",
                    "channel": "Food and Agriculture Organization of the United Nations",
                    "url": "https://www.youtube.com/watch?v=GTONS8c_3pE",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                    "note": _bi("Asia-Pacific circular bioeconomy overview (Japan-specific municipal video pending verification).", "एशिया-प्रशांत चक्रीय जैव-अर्थव्यवस्था संदर्भ (जापान-विशिष्ट वीडियो सत्यापन लंबित)।"),
                }
            ],
        },
        "compare": {
            "waste_segregation": _bi(
                "Strict municipal schedules for Burnable, Non-Burnable, and Recyclable streams using transparent/approved bags.",
                "निर्धारित दिनों पर दहनशील, अदहनशील और पुनर्चक्रणीय श्रेणियों में सख्त छंटाई (पारदर्शी/स्वीकृत बैग)।",
            ),
            "recycling_systems": _bi(
                "High-purity municipal resource collection plus supermarket trays/cartons take-back boxes.",
                "उच्च-शुद्धता नगरपालिका संग्रहण और सुपरमार्केट द्वारा ट्रे व कार्टन वापसी बॉक्स।",
            ),
            "ewaste_management": _bi(
                "Home Appliance Recycling Law (TV, AC, fridge, washer) via retailers/manufacturers with consumer recycling fee.",
                "होम अप्लायंस कानून के तहत खुदरा विक्रेताओं/निर्माताओं द्वारा शुल्क आधारित अनिवार्य पुनर्चक्रण।",
            ),
            "organic_waste_management": _bi(
                "Food scraps mostly drained for municipal burnable recovery, alongside local rural composting pilots.",
                "अधिकांश शहरों में नमी निकालकर दहनशील श्रेणी में, तथा कई कस्बों में स्थानीय कम्पोस्टिंग पहल।",
            ),
            "major_policies": _bi(
                "Basic Act (2000), Home Appliance Recycling Law (2001), Plastic Resource Circulation Act (2022).",
                "बेसिक एक्ट (2000), होम अप्लायंस कानून (2001), प्लास्टिक संसाधन संचरण अधिनियम (2022)।",
            ),
        },
    },
    {
        "code": "US",
        "slug": "united-states",
        "flag_emoji": "🇺🇸",
        "continent_key": "north_america",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("United States", "संयुक्त राज्य अमेरिका"),
        "region": _bi("North America", "उत्तरी अमेरिका"),
        "highlight": _bi(
            "Federal RCRA/Universal Waste rules paired with decentralized state & municipal curbside programs.",
            "संघीय RCRA/यूनिवर्सल अपशिष्ट नियमों के साथ राज्य और शहर आधारित कर्बसाइड रीसाइक्लिंग प्रणाली।",
        ),
        "overview": {
            "summary": _bi(
                "Waste regulation in the United States divides responsibility between US EPA federal standards under RCRA for hazardous/universal wastes and thousands of municipal/county programs governing household recycling and organics.",
                "संयुक्त राज्य अमेरिका में संघीय EPA (RCRA) खतरनाक व यूनिवर्सल कचरे के नियम बनाती है, जबकि हजारों नगर पालिकाएँ व काउंटी घरेलू रीसाइक्लिंग और कचरा संग्रहण चलाती हैं।",
            ),
            "national_vs_local": _bi(
                "Accepted plastics (#1–#7), glass rules, single-stream vs dual-stream sorting, and bottle deposits vary significantly across US states and even neighboring cities.",
                "स्वीकृत प्लास्टिक, कांच नियम, सिंगल-स्ट्रीम छंटाई और बोतल जमा प्रणाली विभिन्न राज्यों और शहरों के बीच काफी अलग होती हैं।",
            ),
            "details": _bi(
                "Under the National Recycling Strategy, EPA coordinates federal infrastructure investment, standardized measurement, and circular critical-mineral recovery.",
                "नेशनल रीसाइक्लिंग स्ट्रेटेजी के तहत EPA पुनर्चक्रण बुनियादी ढाँचे, मानकीकृत डेटा और महत्वपूर्ण खनिज पुनर्प्राप्ति को बढ़ावा देती है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Empty, clean, and dry recyclables; never bag mixed recyclables inside plastic trash bags unless local guidelines specify.",
                    "रीसाइक्लिंग बर्तन खाली, स्वच्छ व सूखे रखें और जब तक स्थानीय निर्देश न हों, उन्हें प्लास्टिक कचरा बैग में बंद न करें।",
                ),
                _bi(
                    "Keep flexible plastic films/grocery bags out of single-stream carts (return clean film only to participating retail drop-offs).",
                    "पतली प्लास्टिक थैलियाँ व फिल्म सिंगल-स्ट्रीम बिन में न डालें — ये MRF मशीनों में फँसती हैं।",
                ),
                _bi(
                    "Never throw lithium-ion batteries in household trash or recycling carts due to MRF and truck fire risks.",
                    "लिथियम-आयन बैटरियाँ कभी सामान्य कचरे या रीसाइक्लिंग बिन में न डालें क्योंकि इनसे ट्रक में आग लग सकती है।",
                ),
            ],
            "details": _bi(
                "Because US curbside programs differ regionally, 'wish-cycling' non-accepted tanglers like hoses, cords, and textiles damages sorting equipment.",
                "अमेरिकी शहरों में नियम अलग होने से तार, कपड़े और होज़ जैसी गलत वस्तुएँ (wish-cycling) छंटाई संयंत्रों को नुकसान पहुँचाती हैं।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Single-stream curbside carts transport mixed paper, metal cans, glass, and rigid plastics to Material Recovery Facilities (MRFs).",
                    "सिंगल-स्ट्रीम गाड़ियाँ मिश्रित कागज, धातु, कांच और कठोर प्लास्टिक को MRF संयंत्रों तक ले जाती हैं।",
                ),
                _bi(
                    "State bottle bills (deposit return) and regional municipal composting/curbside green bins operate in participating states and cities.",
                    "कई राज्यों में बोतल जमा कानून (Bottle Bills) और कई शहरों में हरित जैविक कचरा संग्रहण सक्रिय है।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "US EPA National Recycling Strategy & RCRA Universal Waste (40 CFR Part 273) active; see EPA MSW publications for official national reporting tables.",
                    "US EPA नेशनल रीसाइक्लिंग स्ट्रेटेजी और 40 CFR भाग 273 सक्रिय; आधिकारिक राष्ट्रीय आँकड़ों के लिए EPA रिपोर्ट देखें।",
                ),
                "source": "U.S. Environmental Protection Agency (US EPA)",
                "reporting_date": "2026-12-17",
                "url": "https://www.epa.gov/circulareconomy",
            },
            "details": _bi(
                "EPA continues advancing dedicated Universal Waste rules for lithium batteries alongside federal Sustainable Materials Management (SMM) programs.",
                "EPA लिथियम बैटरियों के लिए विशेष यूनिवर्सल अपशिष्ट नियमों और सस्टेनेबल मटेरियल्स मैनेजमेंट (SMM) कार्यक्रमों पर काम कर रही है।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Resource Conservation and Recovery Act (RCRA) & Universal Waste Rule", "RCRA और यूनिवर्सल अपशिष्ट नियम (40 CFR 273)"),
                    "year": "1976 / Updated",
                    "scope": _bi("Federal (US EPA)", "संघीय (US EPA)"),
                    "summary": _bi(
                        "Governs hazardous waste cradle-to-grave and streamlines recycling transport for batteries, bulbs, and hazardous electronics.",
                        "खतरनाक कचरे के सुरक्षित प्रबंधन और बैटरियों व बल्बों के आसान पुनर्चक्रण संग्रहण को नियंत्रित करता है।",
                    ),
                    "url": "https://www.epa.gov/hw",
                },
                {
                    "title": _bi("US EPA National Recycling Strategy & SMM", "US EPA राष्ट्रीय रीसाइक्लिंग रणनीति"),
                    "year": "2021 / Ongoing",
                    "scope": _bi("Federal (US EPA)", "संघीय (US EPA)"),
                    "summary": _bi(
                        "Roadmap targeting cleaner recycling markets, reduced contamination, and domestic e-waste/critical mineral recovery.",
                        "रीसाइक्लिंग बाजारों को मजबूत करने, संदूषण घटाने और ई-कचरे से महत्वपूर्ण खनिज निकालने पर केंद्रित।",
                    ),
                    "url": "https://www.epa.gov/circulareconomy",
                },
            ],
            "details": _bi(
                "Extended Producer Responsibility (EPR) for packaging, electronics, and organics bans are enacted at individual state level (e.g., Maine, Oregon, California, Colorado, Washington).",
                "पैकेजिंग EPR और जैविक अपशिष्ट कानून राज्य-दर-राज्य लागू किए जाते हैं; इसलिए स्थानीय राज्य व शहर दिशानिर्देश जांचें।",
            ),
        },
        "business_links": [
            {
                "id": "garden-compost-soil-blends",
                "reason": _bi(
                    "Yard trimmings and municipal leaf-mold blends reflect common US urban & suburban soil-amendment enterprises.",
                    "शहरी पत्तियों और उद्यान कम्पोस्ट मिश्रण छोटे सामुदायिक मृदा-उत्पादन मॉडल के अनुकूल हैं।",
                ),
            },
            {
                "id": "plastic-collection-sorting",
                "reason": _bi(
                    "Highlights why clean single-resin separation increases buyer value over contaminated mixed bales.",
                    "संदूषित मिश्रित प्लास्टिक के बजाय स्वच्छ पॉलीमर छंटाई का महत्व दर्शाता है।",
                ),
            },
            {
                "id": "authorized-glass-metal-scrap-supply",
                "reason": _bi(
                    "Addresses color-clean cullet and scrap metal separation critical for domestic MRF off-take.",
                    "घरेलू और औद्योगिक धातु व कांच पुनर्प्राप्ति मानकों से संबंधित।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "US EPA",
                    "title": _bi("US EPA Recycling & Composting Basics", "US EPA रीसाइक्लिंग और कम्पोस्टिंग मार्गदर्शन"),
                    "url": "https://www.epa.gov/recycle",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "US EPA Circular Economy",
                    "title": _bi("US EPA National Strategy & Circular Economy", "US EPA राष्ट्रीय चक्रीय अर्थव्यवस्था रणनीति"),
                    "url": "https://www.epa.gov/circulareconomy",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "US EPA Hazardous",
                    "title": _bi("US EPA Hazardous Waste & RCRA Hub", "US EPA खतरनाक कचरा एवं RCRA पोर्टल"),
                    "url": "https://www.epa.gov/hw",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [
                {
                    "title": "How Recycling Works: Behind the Scenes at the MRF",
                    "channel": "CSWD",
                    "url": "https://www.youtube.com/watch?v=NYux4-KIY1o",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                    "note": _bi("Tour inside a US Material Recovery Facility explaining mechanical & optical sorting.", "अमेरिकी MRF संयंत्र के भीतर यांत्रिक व ऑप्टिकल छंटाई का वास्तविक दृश्य।"),
                }
            ],
        },
        "compare": {
            "waste_segregation": _bi(
                "Mostly single-stream dry cart + trash cart, with wide city/state differences in food waste & glass.",
                "अधिकतर सिंगल-स्ट्रीम सूखा बिन व सामान्य कचरा बिन; खाद्य अपशिष्ट व कांच नियम शहर अनुसार भिन्न।",
            ),
            "recycling_systems": _bi(
                "Large automated MRFs alongside state bottle-deposit programs in ~10 states.",
                "बड़े स्वचालित MRF संयंत्र और लगभग 10 राज्यों में बोतल-जमा वापसी प्रणाली।",
            ),
            "ewaste_management": _bi(
                "Federal RCRA Universal Waste framework plus state e-waste laws and HHW/retail battery drop-offs.",
                "संघीय RCRA यूनिवर्सल अपशिष्ट नियम, राज्य ई-कचरा कानून और खुदरा बैटरी संग्रह बिंदु।",
            ),
            "organic_waste_management": _bi(
                "Managed by cities/states (e.g., compulsory organic sorting in CA/WA/selected cities; backyard elsewhere).",
                "राज्य व शहर स्तर पर संचालित (कुछ राज्यों में अनिवार्य संग्रहण, अन्य स्थानों पर स्थानीय पहल)।",
            ),
            "major_policies": _bi(
                "RCRA (40 CFR 273 Universal Waste), National Recycling Strategy, and state-level EPR & organics acts.",
                "RCRA (यूनिवर्सल अपशिष्ट), राष्ट्रीय रीसाइक्लिंग रणनीति तथा राज्यवार EPR कानून।",
            ),
        },
    },
    {
        "code": "GB",
        "slug": "united-kingdom",
        "flag_emoji": "🇬🇧",
        "continent_key": "europe",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("United Kingdom", "यूनाइटेड किंगडम"),
        "region": _bi("Europe", "यूरोप"),
        "highlight": _bi(
            "Environment Act 2021 Simpler Recycling standardizing dry, food, and council Household Waste Centres.",
            "Environment Act 2021 के अंतर्गत Simpler Recycling सुधार और स्थानीय परिषद रीसाइक्लिंग केंद्र।",
        ),
        "overview": {
            "summary": _bi(
                "The United Kingdom manages household and commercial waste via local authorities operating kerbside collection and Household Waste Recycling Centres (HWRCs), alongside national DEFRA and devolved reforms.",
                "यूनाइटेड किंगडम में स्थानीय परिषदें (councils) कर्बसाइड संग्रहण और घरेलू रीसाइक्लिंग केंद्र चलाती हैं, जिन्हें DEFRA और क्षेत्रीय प्रशासन नियंत्रित करते हैं।",
            ),
            "national_vs_local": _bi(
                "Simpler Recycling regulations apply specifically to England (reducing 'postcode lottery'), whereas Scotland, Wales, and Northern Ireland set devolved recycling schedules.",
                "Simpler Recycling सुधार मुख्यतः इंग्लैंड में लागू हैं, जबकि स्कॉटलैंड, वेल्स और उत्तरी आयरलैंड के अपने विकेंद्रीकृत नियम हैं।",
            ),
            "details": _bi(
                "Simpler Recycling mandates the same core materials (paper/card, plastic/metal/glass, food waste, and garden/residual) using a maximum default of four containers.",
                "Simpler Recycling के तहत अधिकतम चार डिब्बों की मानक सीमा में कागज/कार्ड, प्लास्टिक/धातु/कांच और खाद्य अपशिष्ट का समान संग्रह तय किया गया है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Separate paper and cardboard from plastic, metal, and glass according to your local council's container system.",
                    "अपनी स्थानीय परिषद के नियमानुसार कागज व गत्ते को प्लास्टिक, धातु और कांच से अलग रखें।",
                ),
                _bi(
                    "Use caddy bins for food scraps and take WEEE electricals, lightbulbs, and batteries to retail take-back or HWRCs (excluded from standard recycling bins).",
                    "खाद्य कचरे के लिए कैडी का उपयोग करें और ई-कचरा/बैटरी/बल्ब को परिषद HWRC या रिटेल संग्रह केंद्रों पर जमा करें।",
                ),
                _bi(
                    "Check local council lists for plastic films/wrappers ahead of England's March 2027 household film rollout.",
                    "इंग्लैंड में मार्च 2027 तक प्लास्टिक फिल्म संग्रहण विस्तार से पहले वर्तमान स्थानीय परिषद सूची अवश्य जाँचें।",
                ),
            ],
            "details": _bi(
                "Under Simpler Recycling, workplaces with >=10 FTE employees in England started mandatory food + dry separation on 31 March 2025; micro-firms (<10 FTE) follow on 31 March 2027.",
                "इंग्लैंड में >=10 कर्मचारियों वाले कार्यस्थलों पर 31 मार्च 2025 से यह नियम लागू हो चुका है, तथा छोटे व्यवसाय 31 मार्च 2027 से शामिल होंगे।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Local authority kerbside sorting routes clean paper/card, rigid plastics, glass, and metals alongside weekly food waste collections in England (mandatory by 31 March 2026).",
                    "स्थानीय परिषदें सूखे रीसायकल के साथ साप्ताहिक खाद्य अपशिष्ट संग्रह (इंग्लैंड में 31 मार्च 2026 तक अनिवार्य) संचालित करती हैं।",
                ),
                _bi(
                    "UK Packaging EPR shifts municipal household packaging management costs onto large obligated producers.",
                    "UK पैकेजिंग EPR प्रणाली घरेलू पैकेजिंग कचरे की लागत बड़े उत्पादकों पर स्थानांतरित करती है।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "Simpler Recycling statutory rollout milestones: March 2025 (large workplaces), March 2026 (households), March 2027 (micro-firms & film); check GOV.UK annual UK waste stats for devolved rates.",
                    "Simpler Recycling चरण: मार्च 2025 (कार्यस्थल), मार्च 2026 (परिवार), मार्च 2027 (लघु व्यवसाय व फिल्म); वार्षिक दरों हेतु GOV.UK देखें।",
                ),
                "source": "UK Government (GOV.UK / DEFRA)",
                "reporting_date": "2026-12-17",
                "url": "https://www.gov.uk/guidance/simpler-recycling-workplace-recycling-in-england",
            },
            "details": _bi(
                "HWRCs (civic amenity sites) accept bulky wood, green waste, rubble, scrap metals, motor oil, paints, and WEEE items from local residents.",
                "स्थानीय नागरिकों के लिए HWRC केंद्र भारी लकड़ी, मलबा, पेंट, धातु और बिजली के उपकरण स्वीकार करते हैं।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Environment Act 2021 & Simpler Recycling (England)", "पर्यावरण अधिनियम 2021 एवं Simpler Recycling (इंग्लैंड)"),
                    "year": "2021 / 2025–2027",
                    "scope": _bi("England (DEFRA)", "इंग्लैंड (DEFRA)"),
                    "summary": _bi(
                        "Standardizes dry recyclables, weekly food waste, and flexible film collections across businesses and local councils.",
                        "व्यवसायों और स्थानीय परिषदों में एकसमान सूखी रीसाइक्लिंग व साप्ताहिक खाद्य अपशिष्ट संग्रह अनिवार्य करता है।",
                    ),
                    "url": "https://www.gov.uk/guidance/simpler-recycling-workplace-recycling-in-england",
                },
                {
                    "title": _bi("Waste Electrical and Electronic Equipment (WEEE) Regulations", "WEEE ई-कचरा विनियम"),
                    "year": "2013 / Amended",
                    "scope": _bi("UK-Wide (DEFRA)", "संपूर्ण UK (DEFRA)"),
                    "summary": _bi(
                        "Requires producer compliance schemes and retailer/HWRC collection networks for electrical equipment.",
                        "इलेक्ट्रॉनिक उपकरणों के लिए उत्पादक अनुपालन और खुदरा/केंद्र वापसी व्यवस्था लागू करता है।",
                    ),
                    "url": "https://www.gov.uk/environment/waste-and-recycling",
                },
            ],
            "details": _bi(
                "Wales enforces separate workplace and household sorting rules with distinct Welsh Government targets; Scotland manages Circular Economy Scotland frameworks.",
                "वेल्स और स्कॉटलैंड में अपने-अपने विकेंद्रीकृत रीसाइक्लिंग नियम और समय-सारणी लागू हैं।",
            ),
        },
        "business_links": [
            {
                "id": "upcycled-clothing-alterations",
                "reason": _bi(
                    "Connects household textile repair and mending with waste-prevention enterprise opportunities.",
                    "कपड़ों की मरम्मत और अपसाइक्लिंग द्वारा कचरा न्यूनीकरण उद्यम को बढ़ावा देता है।",
                ),
            },
            {
                "id": "glass-jar-container-reuse",
                "reason": _bi(
                    "Fits zero-waste refill shops reusing sanitized bottles and jars locally.",
                    "स्थानीय रिफिल स्टोर्स के लिए कांच जार व बोतलों के सुरक्षित पुनः उपयोग पर केंद्रित।",
                ),
            },
            {
                "id": "recycled-notebooks",
                "reason": _bi(
                    "Demonstrates small-scale paper-stream conversion aligned with dry fiber recovery.",
                    "स्वच्छ कागज़ संग्रहण से हस्तनिर्मित नोटबुक निर्माण की प्रक्रिया समझाता है।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "GOV.UK",
                    "title": _bi("GOV.UK Waste & Recycling Regulations Portal", "GOV.UK कचरा एवं रीसाइक्लिंग पोर्टल"),
                    "url": "https://www.gov.uk/environment/waste-and-recycling",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "GOV.UK DEFRA",
                    "title": _bi("Simpler Recycling Guidance (England)", "Simpler Recycling दिशानिर्देश (इंग्लैंड)"),
                    "url": "https://www.gov.uk/guidance/simpler-recycling-workplace-recycling-in-england",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi(
                "Council-operated sorting moving to max 4 standardized containers in England (dry, paper/card, food, residual).",
                "परिषद आधारित संग्रहण; इंग्लैंड में अधिकतम 4 मानकीकृत कंटेनरों (सूखा, कागज, खाद्य, अवशिष्ट) की ओर संक्रमण।",
            ),
            "recycling_systems": _bi(
                "Local authority kerbside trucks + civic Household Waste Recycling Centres (HWRCs) + Packaging EPR.",
                "स्थानीय परिषद कर्बसाइड वाहन + HWRC नागरिक केंद्र + पैकेजिंग EPR।",
            ),
            "ewaste_management": _bi(
                "WEEE Regulations (excluded from Simpler Recycling bins); handled via HWRCs & retail take-back.",
                "WEEE विनियम (सामान्य रीसाइक्लिंग बिन से बाहर); HWRC व रिटेल वापसी केंद्रों द्वारा निस्तारण।",
            ),
            "organic_waste_management": _bi(
                "Weekly household food-waste collections (mandatory England March 2026) and seasonal garden waste.",
                "साप्ताहिक घरेलू खाद्य कचरा संग्रहण (इंग्लैंड में मार्च 2026 से अनिवार्य) व उद्यान कचरा।",
            ),
            "major_policies": _bi(
                "Environment Act 2021, Simpler Recycling (2025–2027), WEEE Regulations 2013, UK Packaging EPR.",
                "Environment Act 2021, Simpler Recycling (2025–2027), WEEE 2013 व UK पैकेजिंग EPR।",
            ),
        },
    },
    {
        "code": "AU",
        "slug": "australia",
        "flag_emoji": "🇦🇺",
        "continent_key": "oceania",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("Australia", "ऑस्ट्रेलिया"),
        "region": _bi("Oceania", "ओशिनिया"),
        "highlight": _bi(
            "2030 National Waste Policy targets, expanding three-bin FOGO organics, and NTCRS e-waste drop-offs.",
            "2030 राष्ट्रीय कचरा नीति लक्ष्य, तीन-बिन FOGO जैविक प्रणाली और NTCRS ई-कचरा संग्रहण।",
        ),
        "overview": {
            "summary": _bi(
                "Australia integrates federal product stewardship (Recycling and Waste Reduction Act 2020) and national 2030 recovery targets with state EPAs and municipal council three-bin FOGO kerbside collection.",
                "ऑस्ट्रेलिया संघीय उत्पाद जिम्मेदारी और 2030 राष्ट्रीय पुनर्प्राप्ति लक्ष्यों को राज्य EPAs तथा नगर परिषद की तीन-बिन FOGO प्रणाली के साथ जोड़ता है।",
            ),
            "national_vs_local": _bi(
                "Federal government bans unprocessed plastic/paper/glass/tyre waste exports and runs the TV/Computer scheme; states manage Container Deposit Schemes and councils set bin lid rules.",
                "संघीय सरकार कच्चे कचरा निर्यात पर रोक और NTCRS चलाती है; राज्य बोतल जमा योजनाएँ और स्थानीय परिषदें बिन नियम तय करती हैं।",
            ),
            "details": _bi(
                "Because council contamination rules vary widely, Planet Ark and DCCEEW support postcode-level lookup tools across Australian territories.",
                "स्थानीय परिषदों के नियमों में अंतर के कारण पोस्टकोड-आधारित रीसाइक्लिंग मार्गदर्शिका का उपयोग प्रोत्साहित किया जाता है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Use council three-bin streams cleanly: yellow-lid for dry recyclables, green-lid FOGO for food/garden organics (where provided), and red-lid landfill residual.",
                    "तीन-बिन प्रणाली का पालन करें: पीला ढक्कन सूखे रीसायकल, हरा ढक्कन FOGO जैविक (जहाँ उपलब्ध हो) और लाल ढक्कन सामान्य कचरे हेतु।",
                ),
                _bi(
                    "Return eligible beverage cans/bottles to state Container Deposit Scheme (CDS) return points and keep soft plastic bags out of yellow bins.",
                    "पात्र पेय डिब्बे/बोतलें राज्य कंटेनर जमा केंद्र पर लौटाएँ और पतले प्लास्टिक बैग पीले बिन में न डालें।",
                ),
                _bi(
                    "Drop televisions, computers, printers, and loose batteries at free NTCRS or community battery drop-off locations — never curbside bins.",
                    "टीवी, कंप्यूटर, प्रिंटर और बैटरियाँ नि:शुल्क NTCRS या बैटरी संग्रह केंद्रों पर दें — घरेलू बिन में नहीं।",
                ),
            ],
            "details": _bi(
                "Removing batteries before kerbside collection is essential to prevent lithium thermal-runaway fires inside compaction trucks and MRFs.",
                "संग्रहण ट्रक और MRF में आग से बचाव के लिए लिथियम बैटरियों को घरेलू डिब्बों से अलग रखना अत्यंत आवश्यक है।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "NTCRS co-regulatory arrangements fund free public drop-offs for electronics recycling nationwide.",
                    "NTCRS सह-नियामक व्यवस्था देशभर में उपभोक्ताओं को नि:शुल्क ई-कचरा पुनर्चक्रण की सुविधा प्रदान करती है।",
                ),
                _bi(
                    "Expanding municipal FOGO infrastructure diverts household food scraps from landfill into compost.",
                    "विस्तारित FOGO ढाँचा घरेलू खाद्य कचरे को लैंडफिल के बजाय व्यावसायिक खाद बनाने की ओर मोड़ता है।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "National Waste Policy Action Plan 2030 targets: 80% average resource recovery, -10% waste per person, and 50% cut in organic waste to landfill.",
                    "2030 राष्ट्रीय लक्ष्य: 80% औसत संसाधन पुनर्प्राप्ति, प्रति व्यक्ति कचरे में 10% कमी और लैंडफिल जैविक कचरे में 50% कटौती।",
                ),
                "source": "Australian Government (DCCEEW) & Australian Bureau of Statistics (ABS)",
                "reporting_date": "2026-12-17",
                "url": "https://www.abs.gov.au/statistics/environment/environmental-accounts/waste-account-australia-experimental-estimates/latest-release",
            },
            "details": _bi(
                "Export restrictions on unsorted waste plastic, glass, tyres, and mixed paper encourage domestic reprocessing capacity.",
                "अनुपचारित प्लास्टिक, कांच, टायर और कागज के निर्यात प्रतिबंध घरेलू पुनर्चक्रण क्षमता बढ़ाने को बढ़ावा देते हैं।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("National Waste Policy & 2030 Action Plan", "राष्ट्रीय कचरा नीति एवं 2030 कार्ययोजना"),
                    "year": "2018 / Ongoing",
                    "scope": _bi("Federal / States (DCCEEW)", "संघीय व राज्य (DCCEEW)"),
                    "summary": _bi(
                        "Sets national 2030 circular-economy targets including 80% resource recovery, halving landfilled organics, and waste-export bans.",
                        "2030 तक 80% संसाधन पुनर्प्राप्ति, जैविक लैंडफिल कटौती और कचरा निर्यात प्रतिबंध निर्धारित करता है।",
                    ),
                    "url": "https://www.dcceew.gov.au/environment/protection/waste-recycling",
                },
                {
                    "title": _bi("Recycling and Waste Reduction Act 2020 (inc. NTCRS)", "पुनर्चक्रण एवं कचरा न्यूनीकरण अधिनियम 2020"),
                    "year": "2020",
                    "scope": _bi("Federal (Australia)", "संघीय (ऑस्ट्रेलिया)"),
                    "summary": _bi(
                        "Regulates product stewardship schemes including industry-funded TV and computer recycling (NTCRS) and waste export licensing.",
                        "उद्योग-वित्तपोषित टीवी/कंप्यूटर रीसाइक्लिंग (NTCRS) और कचरा निर्यात लाइसेंसिंग को विनियमित करता है।",
                    ),
                    "url": "https://www.dcceew.gov.au/environment/protection/waste-recycling",
                },
            ],
            "details": _bi(
                "Every Australian state/territory runs distinct Container Deposit refund schemes (e.g., 10-cent refunds) and differing single-use plastic bans.",
                "प्रत्येक ऑस्ट्रेलियाई राज्य में कंटेनर जमा योजनाएँ और एकल-उपयोग प्लास्टिक प्रतिबंध नियम अलग हो सकते हैं।",
            ),
        },
        "business_links": [
            {
                "id": "mulching-bio-compost",
                "reason": _bi(
                    "Aligns directly with Australia's FOGO organics diversion and soil-health compost priorities.",
                    "ऑस्ट्रेलिया की FOGO जैविक कचरा डाइवर्जन और मृदा-स्वास्थ्य कम्पोस्ट प्राथमिकताओं के अनुरूप।",
                ),
            },
            {
                "id": "glass-jar-container-reuse",
                "reason": _bi(
                    "Reflects local refill and glass reuse opportunities alongside CDS collection.",
                    "CDS संग्रहण के साथ स्थानीय रिफिल और कांच कंटेनर पुनः उपयोग पर आधारित।",
                ),
            },
            {
                "id": "reusable-fabric-bags",
                "reason": _bi(
                    "Supports household textile upcycling replacing single-use plastic shopping bags.",
                    "एकल-उपयोग प्लास्टिक बैग के विकल्प के रूप में पुनः प्रयोज्य कपड़े के थैलों का निर्माण।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "Australian Bureau of Statistics (ABS)",
                    "title": _bi("Waste Account Australia — Official National Estimates", "ऑस्ट्रेलिया राष्ट्रीय अपशिष्ट लेखा सांख्यिकी"),
                    "url": "https://www.abs.gov.au/statistics/environment/environmental-accounts/waste-account-australia-experimental-estimates/latest-release",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "Planet Ark / Council Lookup",
                    "title": _bi("Recycling Near You (Australian Council Drop-Off Lookup)", "ऑस्ट्रेलिया स्थानीय परिषद रीसाइक्लिंग खोज"),
                    "url": "https://recyclingnearyou.com.au/",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "DCCEEW",
                    "title": _bi("Australian Government Waste & Recycling Policy Portal (note: site may block automated fetches)", "ऑस्ट्रेलियाई सरकार DCCEEW अपशिष्ट नीति पोर्टल"),
                    "url": "https://www.dcceew.gov.au/environment/protection/waste-recycling",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi(
                "Municipal three-bin system (Yellow recycling, Green FOGO/garden organics, Red residual landfill).",
                "नगर परिषद तीन-बिन प्रणाली (पीला रीसाइक्लिंग, हरा FOGO/उद्यान, लाल सामान्य कचरा)।",
            ),
            "recycling_systems": _bi(
                "Council MRFs, state 10-cent Container Deposit Schemes, and domestic reprocessing boosted by export bans.",
                "परिषद MRF, राज्य कंटेनर जमा योजनाएँ और निर्यात प्रतिबंध से समर्थित घरेलू प्रसंस्करण।",
            ),
            "ewaste_management": _bi(
                "Recycling and Waste Reduction Act (NTCRS) provides free drop-offs for TVs, computers & peripherals.",
                "NTCRS के अंतर्गत टीवी, कंप्यूटर और सहायक उपकरणों हेतु नि:शुल्क ड्रॉप-ऑफ सुविधा।",
            ),
            "organic_waste_management": _bi(
                "National target to halve landfilled organics by 2030 via expanding council FOGO kerbside bins.",
                "2030 तक लैंडफिल जैविक कचरे को आधा करने के लक्ष्य के साथ FOGO कर्बसाइड बिन का विस्तार।",
            ),
            "major_policies": _bi(
                "National Waste Policy Action Plan (2030 targets), Recycling & Waste Reduction Act 2020, export bans.",
                "राष्ट्रीय कचरा नीति (2030 लक्ष्य), रीसाइक्लिंग अधिनियम 2020 और कचरा निर्यात प्रतिबंध।",
            ),
        },
    },
    {
        "code": "CA",
        "slug": "canada",
        "flag_emoji": "🇨🇦",
        "continent_key": "north_america",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("Canada", "कनाडा"),
        "region": _bi("North America", "उत्तरी अमेरिका"),
        "highlight": _bi(
            "Zero Plastic Waste Agenda, CEPA single-use bans, and provincial EPR Blue Box & Green Bin systems.",
            "शून्य प्लास्टिक अपशिष्ट कार्ययोजना, CEPA एकल-उपयोग प्रतिबंध और प्रांतीय ब्लू-बॉक्स व ग्रीन-बिन प्रणालियाँ।",
        ),
        "overview": {
            "summary": _bi(
                "Canada shares waste stewardship between federal ECCC / CCME national plastic and transboundary hazard controls and provinces/territories delivering municipal Blue Box recycling, Green Bin organics, and EPR.",
                "कनाडा में संघीय ECCC और CCME प्लास्टिक व सीमा-पार खतरनाक अपशिष्ट नियंत्रण सँभालते हैं, जबकि प्रांत व नगर निकाय ब्लू-बॉक्स रीसाइक्लिंग, ग्रीन-बिन जैविक कचरा व EPR चलाते हैं।",
            ),
            "national_vs_local": _bi(
                "Federal SUPPR bans selected single-use plastics nationwide; provincial governments (such as Ontario, British Columbia, and Quebec) run distinct producer-funded recycling & e-waste depots.",
                "संघीय SUPPR पूरे देश में चयनित एकल-उपयोग प्लास्टिक पर रोक लगाता है; प्रांत अपने अलग-अलग EPR व ई-कचरा डिपो संचालित करते हैं।",
            ),
            "details": _bi(
                "Federal initiatives under CEPA also establish national plastic reporting registries and stricter rules on 'compostable' and recycling labeling claims.",
                "CEPA के अंतर्गत संघीय पहल प्लास्टिक रिपोर्टिंग रजिस्ट्री और 'कम्पोस्टेबल' लेबल दावों पर सख्त नियम तैयार कर रही है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Sort clean paper, cardboard, cans, and rigid containers into Blue Box / blue-cart streams per local municipal charts.",
                    "स्थानीय चार्ट के अनुसार स्वच्छ कागज, गत्ता, डिब्बे और कठोर प्लास्टिक बर्तन ब्लू-बॉक्स में रखें।",
                ),
                _bi(
                    "Use Green Bin organics carts where municipal curbside organics operate, following local rules on certified liner bags.",
                    "जहाँ उपलब्ध हो वहाँ खाद्य कचरे के लिए ग्रीन-बिन का उपयोग करें और बैग लाइनर संबंधी स्थानीय नियम मानें।",
                ),
                _bi(
                    "Keep electronics and household batteries out of Blue Box bins; return to provincial EPR depots or Call2Recycle take-back sites.",
                    "इलेक्ट्रॉनिक कचरा और बैटरियाँ ब्लू-बॉक्स में न डालें; प्रांतीय EPR या Call2Recycle केंद्रों पर जमा करें।",
                ),
            ],
            "details": _bi(
                "Always check municipal sorting lookup apps because accepted glass, black plastic, and flexible pouch rules vary across Canadian cities.",
                "कांच, काले प्लास्टिक और पाउच संबंधी नियम कनाडाई शहरों के बीच अलग होने के कारण स्थानीय नगरपालिका सूची जाँचें।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Provincial Extended Producer Responsibility transitions Blue Box financing and processing from municipal taxpayers directly onto producers.",
                    "प्रांतीय EPR मॉडल ब्लू-बॉक्स रीसाइक्लिंग की वित्तीय व संचालन जिम्मेदारी नगर निकायों से उत्पादकों पर स्थानांतरित करते हैं।",
                ),
                _bi(
                    "Federal CEPA & Basel amendments track import/export of hazardous and non-hazardous e-waste to prevent dumping abroad.",
                    "संघीय CEPA और बेसल संशोधन सुनिश्चित करते हैं कि ई-कचरे का सुरक्षित एवं वैध प्रसंस्करण ही हो।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "Federal-provincial CCME Strategy on Zero Plastic Waste & CEPA Single-use Plastics Prohibition Regulations active; provincial EPR coverage expanding.",
                    "CCME शून्य प्लास्टिक अपशिष्ट रणनीति व CEPA एकल-उपयोग प्लास्टिक विनियम सक्रिय; प्रांतीय EPR का विस्तार जारी।",
                ),
                "source": "Environment and Climate Change Canada (ECCC) & CCME",
                "reporting_date": "2026-12-17",
                "url": "https://ccme.ca/en/current-priorities/waste",
            },
            "details": _bi(
                "Innovative Solutions Canada and Shared Services Canada programs also support domestic e-waste metal/plastic recovery and device refurbishment.",
                "संघीय कार्यक्रम घरेलू ई-कचरे से धातु व प्लास्टिक पुनर्प्राप्ति तथा उपकरण नवीनीकरण को भी प्रोत्साहित करते हैं।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Single-use Plastics Prohibition Regulations (SUPPR, under CEPA 1999)", "एकल-उपयोग प्लास्टिक निषेध विनियम (SUPPR / CEPA)"),
                    "year": "2022 / Ongoing",
                    "scope": _bi("Federal (ECCC)", "संघीय (ECCC)"),
                    "summary": _bi(
                        "Prohibits manufacture, import, and sale of problematic single-use checkout bags, cutlery, foodservice ware, stir sticks, ring carriers, and straws (with accessibility exemptions).",
                        "कैरी बैग, कटलरी, फूड-सर्विस वेयर, स्टिक, रिंग कैरियर व स्ट्रॉ के निर्माण व बिक्री पर प्रतिबंध (चिकित्सा/सुलभता छूट सहित)।",
                    ),
                    "url": "https://ccme.ca/en/current-priorities/waste",
                },
                {
                    "title": _bi("Canada-wide Strategy on Zero Plastic Waste & Provincial EPR", "कनाडा-व्यापी शून्य प्लास्टिक अपशिष्ट रणनीति व प्रांतीय EPR"),
                    "year": "2018 / Ongoing",
                    "scope": _bi("Federal-Provincial (CCME)", "संघीय-प्रांतीय (CCME)"),
                    "summary": _bi(
                        "Aligns provinces and territories on circular plastic design, EPR standards, and packaging collection targets.",
                        "चक्रीय प्लास्टिक डिज़ाइन, EPR मानकों और पैकेजिंग संग्रह लक्ष्यों पर प्रांतों में समन्वय करता है।",
                    ),
                    "url": "https://ccme.ca/en/current-priorities/waste",
                },
            ],
            "details": _bi(
                "Check provincial stewardship agencies (e.g., Recycle BC, Circular Materials Ontario, Éco Entreprises Québec) for local accepted materials.",
                "अपने प्रांत की आधिकारिक प्रबंधन संस्था के माध्यम से स्वीकृत वस्तुओं की अद्यतन सूची देखें।",
            ),
        },
        "business_links": [
            {
                "id": "mulching-bio-compost",
                "reason": _bi(
                    "Connects farm & yard organics recovery with peat-free compost soil services.",
                    "जैविक और कृषि अवशेष कम्पोस्टिंग सेवा मॉडल से संबंधित।",
                ),
            },
            {
                "id": "handmade-stationery",
                "reason": _bi(
                    "Small-scale clean paper/fiber upcycling supporting Blue Box prevention goals.",
                    "स्वच्छ कागज़ अपसाइक्लिंग आधारित लघु उद्यम मॉडल।",
                ),
            },
            {
                "id": "reusable-fabric-bags",
                "reason": _bi(
                    "Supports durable textile tote alternatives following federal single-use bag bans.",
                    "सिंगल-यूज़ बैग प्रतिबंध के अनुरूप टिकाऊ कपड़े के थैलों के विकल्प प्रस्तुत करता है।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "CCME Canada",
                    "title": _bi("Canadian Council of Ministers of the Environment — Waste & EPR", "कनाडाई पर्यावरण मंत्रियों की परिषद (CCME) — अपशिष्ट व EPR"),
                    "url": "https://ccme.ca/en/current-priorities/waste",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "ECCC (Canada.ca)",
                    "title": _bi("Pollution & Waste Management Portal (note: federal site may block automated fetches)", "कनाडा प्रदूषण एवं अपशिष्ट प्रबंधन पोर्टल"),
                    "url": "https://www.canada.ca/en/services/environment/pollution-waste-management.html",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [
                {
                    "title": "Lithium-Ion Batteries | Fire Prevention and Disposal | Call2Recycle",
                    "channel": "Central York Fire Services",
                    "url": "https://www.youtube.com/watch?v=dZSmrtDrfOc",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                    "note": _bi("Canadian fire service & Call2Recycle safety guide for isolating and returning lithium batteries.", "कनाडाई अग्निशमन सेवा व Call2Recycle द्वारा लिथियम बैटरी सुरक्षा व वापसी मार्गदर्शन।"),
                }
            ],
        },
        "compare": {
            "waste_segregation": _bi(
                "Municipal Blue Box (dry recyclables), Green Bin (organics where available), and residual waste.",
                "नगरपालिका ब्लू-बॉक्स (सूखा कचरा), ग्रीन-बिन (जहाँ उपलब्ध हो जैविक कचरा) और अवशिष्ट कचरा।",
            ),
            "recycling_systems": _bi(
                "Provinces transitioning municipal Blue Box systems to full Extended Producer Responsibility (EPR).",
                "प्रांतों द्वारा नगरपालिका ब्लू-बॉक्स प्रणाली का पूर्ण EPR में रूपांतरण।",
            ),
            "ewaste_management": _bi(
                "Federal CEPA/Basel transboundary rules plus provincial EPR electronics & Call2Recycle battery depots.",
                "संघीय CEPA/बेसल नियम तथा प्रांतीय EPR ई-कचरा और Call2Recycle बैटरी केंद्र।",
            ),
            "organic_waste_management": _bi(
                "Municipal Green Bin programs across many Canadian cities alongside provincial organics diversion.",
                "प्रमुख कनाडाई शहरों में ग्रीन-बिन जैविक संग्रहण और प्रांतीय खाद पहल।",
            ),
            "major_policies": _bi(
                "CEPA Single-use Plastics Prohibition (SUPPR 2022), CCME Zero Plastic Waste Strategy, provincial EPR.",
                "CEPA एकल-उपयोग प्लास्टिक निषेध (2022), CCME शून्य प्लास्टिक रणनीति और प्रांतीय EPR।",
            ),
        },
    },
    {
        "code": "FR",
        "slug": "france",
        "flag_emoji": "🇫🇷",
        "continent_key": "europe",
        "featured": True,
        "profile_status": "verified",
        "name": _bi("France", "फ़्रांस"),
        "region": _bi("Europe", "यूरोप"),
        "highlight": _bi(
            "AGEC Anti-Waste Law, Triman sorting marks, 2024 mandatory bio-waste sorting, and repairability scores.",
            "AGEC सर्कुलर इकॉनमी कानून, Triman चिह्न, 2024 से अनिवार्य जैविक पृथक्करण और मरम्मत सूचकांक।",
        ),
        "overview": {
            "summary": _bi(
                "France anchors circular transition under the landmark 2020 Anti-Waste Law for a Circular Economy (Loi AGEC), supervised nationally with ADEME and delivered locally by inter-municipal waste authorities.",
                "फ़्रांस का अपशिष्ट ढाँचा 2020 के ऐतिहासिक AGEC कानून और ADEME के मार्गदर्शन पर आधारित है, जिसे स्थानीय नगर निकाय लागू करते हैं।",
            ),
            "national_vs_local": _bi(
                "National law enforces Triman sorting signage, Repairability/Durability Indices, and the Jan 2024 bio-waste separation mandate; municipalities choose yellow-bin details and home vs shared composting setups.",
                "राष्ट्रीय कानून Triman चिह्न, मरम्मत सूचकांक और जन 2024 जैविक नियम लागू करता है; स्थानीय निकाय पीले बिन और सामुदायिक कम्पोस्टर विकल्प देते हैं।",
            ),
            "details": _bi(
                "France targets a progressive exit from single-use plastic packaging by 2040 while expanding Producer Responsibility (REP) sectors beyond packaging and electronics.",
                "फ़्रांस 2040 तक एकल-उपयोग प्लास्टिक पैकेजिंग से चरणबद्ध बाहर निकलने और REP क्षेत्रों के विस्तार का लक्ष्य रखता है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi(
                    "Follow Triman / Info-Tri product labels to place all simplified packaging into yellow Tri sélectif bins/sacks.",
                    "उत्पाद पर लगे Triman / Info-Tri निर्देश के अनुसार पैकेजिंग को पीले 'Tri sélectif' बिन में डालें।",
                ),
                _bi(
                    "Separate food & garden bio-waste using municipal home composters, building shared compost bins, or bio-waste drop points (mandatory nationwide since 1 Jan 2024).",
                    "1 जनवरी 2024 से अनिवार्य नियम के अनुसार खाद्य/जैविक कचरा घरेलू, साझा कम्पोस्टर या जैविक संग्रह केंद्र में अलग करें।",
                ),
                _bi(
                    "Deliver textiles, small electronics, batteries, and hazardous household goods to retail boxes or municipal déchèteries.",
                    "कपड़े, छोटे इलेक्ट्रॉनिक्स, बैटरियाँ और घरेलू रसायन रिटेल बॉक्स या नगरपालिका déchèterie केंद्रों पर जमा करें।",
                ),
            ],
            "details": _bi(
                "ADEME's official sorting assistant 'Que faire de mes déchets' lets residents look up exact disposal channels for hundreds of everyday household objects.",
                "ADEME की आधिकारिक सेवा 'Que faire de mes déchets' दैनिक वस्तुओं के सही निपटान चैनल खोजने में सहायता करती है।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi(
                    "Unified yellow-bin packaging sorting simplifies household rules across municipalities for plastic wraps, cartons, cans, and bottles.",
                    "एकीकृत पीले बिन के विस्तार से परिवारों के लिए लगभग सभी पैकेजिंग की छंटाई सरल बनाई गई है।",
                ),
                _bi(
                    "Mandatory Repairability Index (evolving toward a Durability Index) helps consumers favor repairable electronics before disposal.",
                    "अनिवार्य मरम्मत सूचकांक उपभोक्ताओं को खरीदने से पहले आसानी से मरम्मत होने वाले उपकरण चुनने में मदद करता है।",
                ),
            ],
            "metric": {
                "value": _bi(
                    "Jan 2024 national bio-waste sorting mandate active; EU/French municipal recycling rates published annually via Eurostat and ADEME.",
                    "जनवरी 2024 से राष्ट्रीय जैविक अपशिष्ट पृथक्करण लागू; वार्षिक दरें Eurostat व ADEME द्वारा प्रकाशित की जाती हैं।",
                ),
                "source": "ADEME France & European Environment Agency / Eurostat",
                "reporting_date": "2026-12-17",
                "url": "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Municipal_waste_statistics",
            },
            "details": _bi(
                "Retailers selling electronics and producers of packaging, textiles, furniture, and toys fund recycling channels via French REP schemes.",
                "पैकेजिंग, वस्त्र, फर्नीचर और इलेक्ट्रॉनिक्स उत्पादक फ़्रेंच REP योजनाओं के माध्यम से संग्रहण व रीसाइक्लिंग को वित्तपोषित करते हैं।",
            ),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Loi AGEC (Anti-Waste Law for a Circular Economy)", "Loi AGEC — अपशिष्ट-रोधी एवं चक्रीय अर्थव्यवस्था कानून"),
                    "year": "2020 / 2024",
                    "scope": _bi("National (France)", "राष्ट्रीय (फ़्रांस)"),
                    "summary": _bi(
                        "Enacted Feb 2020; introduced Triman sorting marks, 2040 single-use plastic phase-out target, repairability scoring, and Jan 2024 mandatory bio-waste sorting.",
                        "Triman चिह्न, 2040 प्लास्टिक उन्मूलन लक्ष्य, मरम्मत सूचकांक और जन 2024 से अनिवार्य जैविक कचरा पृथक्करण लागू किया।",
                    ),
                    "url": "https://quefairedemesdechets.ademe.fr/",
                },
                {
                    "title": _bi("EU Batteries Regulation & WEEE Circular Framework", "EU बैटरी विनियम और चक्रीय ढाँचा"),
                    "year": "2023",
                    "scope": _bi("EU / France", "EU / फ़्रांस"),
                    "summary": _bi(
                        "Aligns national collection, producer eco-contributions, and critical raw material recovery with binding EU law.",
                        "बैटरी संग्रह, उत्पादक योगदान और महत्वपूर्ण धातु पुनर्प्राप्ति को बाध्यकारी EU कानूनों से जोड़ता है।",
                    ),
                    "url": "https://eur-lex.europa.eu/eli/reg/2023/1542/oj",
                },
            ],
            "details": _bi(
                "Local collectivités choose whether to provide individual composters, shared courtyard composters, or street bio-waste drop bins to fulfill the 2024 bio-waste rule.",
                "2024 के जैविक कचरा नियम को पूरा करने के लिए स्थानीय निकाय घरेलू, साझा या सड़क-किनारे कम्पोस्ट सुविधा चुनते हैं।",
            ),
        },
        "business_links": [
            {
                "id": "upcycled-clothing-alterations",
                "reason": _bi(
                    "Connects repairability & garment longevity principles under AGEC to repair/upcycling livelihoods.",
                    "AGEC कानून के मरम्मत और वस्त्र-जीवन विस्तार सिद्धांतों से जुड़े उद्यम विकल्प।",
                ),
            },
            {
                "id": "patchwork-cushion-home-textiles",
                "reason": _bi(
                    "Practical fabric reuse reducing textile landfill discard.",
                    "फैब्रिक अवशेषों को उपयोगी घरेलू उत्पादों में बदलने वाला मॉडल।",
                ),
            },
            {
                "id": "garden-compost-soil-blends",
                "reason": _bi(
                    "Supports safe local bio-waste composting consistent with France's 2024 bio-waste separation rule.",
                    "फ़्रांस के 2024 जैविक कचरा नियम के अनुरूप स्वच्छ स्थानीय कम्पोस्टिंग मार्गदर्शन।",
                ),
            },
        ],
        "learn_more": {
            "official_links": [
                {
                    "org": "ADEME France",
                    "title": _bi("Que faire de mes déchets (Official French Sorting Portal)", "ADEME आधिकारिक फ़्रांसीसी कचरा छंटाई मार्गदर्शिका"),
                    "url": "https://quefairedemesdechets.ademe.fr/",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "European Environment Agency",
                    "title": _bi("EEA Waste and Recycling Analysis Hub", "यूरोपीय पर्यावरण एजेंसी — अपशिष्ट विश्लेषण"),
                    "url": "https://www.eea.europa.eu/en/topics/in-depth/waste-and-recycling",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
                {
                    "org": "Eurostat",
                    "title": _bi("Eurostat Municipal Waste Statistics", "Eurostat यूरोपीय नगरपालिका अपशिष्ट आँकड़े"),
                    "url": "https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Municipal_waste_statistics",
                    "verified_date": COUNTRY_VERIFIED_DATE,
                },
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi(
                "Tri sélectif yellow packaging bin, glass igloos, Triman labels, and mandatory bio-waste sorting.",
                "Tri sélectif पीला पैकेजिंग बिन, कांच इग्लू, Triman लेबल और अनिवार्य जैविक पृथक्करण।",
            ),
            "recycling_systems": _bi(
                "National multi-sector REP producer schemes supervised with ADEME + municipal déchèteries.",
                "ADEME द्वारा पर्यवेक्षित बहु-क्षेत्रीय REP उत्पादक प्रणाली और नगरपालिका déchèteries केंद्र।",
            ),
            "ewaste_management": _bi(
                "Mandatory Repairability Index at sale plus EU/French REP take-back at retailers & déchèteries.",
                "बिक्री के समय अनिवार्य मरम्मत सूचकांक और खुदरा/नगरपालिका केंद्रों पर ई-कचरा वापसी।",
            ),
            "organic_waste_management": _bi(
                "Mandatory source separation for all households & firms since January 1, 2024 under Loi AGEC.",
                "Loi AGEC के अंतर्गत 1 जनवरी 2024 से सभी परिवारों व व्यवसायों हेतु अनिवार्य जैविक पृथक्करण।",
            ),
            "major_policies": _bi(
                "Loi AGEC (2020), Jan 2024 bio-waste rule, Triman signage, Repairability/Durability Index.",
                "Loi AGEC (2020), जन 2024 जैविक नियम, Triman चिह्न और मरम्मत/टिकाऊपन सूचकांक।",
            ),
        },
    },
    # Additional Global Catalog Countries (Partial / Baseline Verified + Honest Pending Notices)
    {
        "code": "KE",
        "slug": "kenya",
        "flag_emoji": "🇰🇪",
        "continent_key": "africa",
        "featured": False,
        "profile_status": "verified",
        "name": _bi("Kenya", "केन्या"),
        "region": _bi("Africa", "अफ़्रीका"),
        "highlight": _bi(
            "Sustainable Waste Management Act at-source sorting, community cooperatives, and carrier-bag ban.",
            "सस्टेनेबल वेस्ट मैनेजमेंट एक्ट के तहत स्रोत पृथक्करण, सामुदायिक सहकारिता और प्लास्टिक थैली प्रतिबंध।",
        ),
        "overview": {
            "summary": _bi(
                "Kenya combines national regulation through NEMA Kenya under the Sustainable Waste Management Act with county-level collection and active community recovery cooperatives.",
                "केन्या में NEMA के राष्ट्रीय नियम, सस्टेनेबल वेस्ट मैनेजमेंट एक्ट और काउंटी संग्रहण प्रणाली सामुदायिक सहकारी समितियों के साथ मिलकर कार्य करते हैं।",
            ),
            "national_vs_local": _bi(
                "National laws enforce carrier-bag bans and EPR obligations, while counties such as Nairobi, Mombasa, and Kisumu run local schedules and Material Recovery Facilities.",
                "राष्ट्रीय कानून प्लास्टिक थैली प्रतिबंध और EPR लागू करते हैं; नैरोबी, मोम्बासा व किसुमू जैसी काउंटियाँ स्थानीय संग्रहण चलाती हैं।",
            ),
            "details": _bi(
                "Kenya enforces one of the strictest national single-use plastic carrier bag bans worldwide while promoting organic composting and black soldier fly recovery.",
                "केन्या एकल-उपयोग प्लास्टिक कैरी बैग पर सख्त प्रतिबंध के साथ जैविक कम्पोस्टिंग को भी प्रोत्साहित करता है।",
            ),
        },
        "waste_rules": {
            "bullets": [
                _bi("Separate biodegradable organic scraps cleanly from dry plastics, paper, metal, and glass.", "जैविक कचरे को सूखे प्लास्टिक, कागज, धातु और कांच से अलग रखें।"),
                _bi("Use reusable woven or cloth bags; single-use plastic carrier bags are banned nationwide.", "कपड़े या बुने हुए पुनः प्रयोज्य थैले उपयोग करें; एकल-उपयोग प्लास्टिक बैग देशभर में प्रतिबंधित हैं।"),
                _bi("Keep e-waste and batteries out of residual county bags; use licensed recyclers.", "ई-कचरा और बैटरियाँ सामान्य कचरे में न डालें; अधिकृत रीसायकलर का उपयोग करें।"),
            ],
            "details": _bi(
                "County environment departments determine exact private collector registration and MRF drop-off locations.",
                "सटीक संग्रहण अनुसूची और MRF केंद्र स्थानीय काउंटी पर्यावरण विभाग द्वारा निर्धारित होते हैं।",
            ),
        },
        "recycling_system": {
            "bullets": [
                _bi("County trucks, youth/community cooperatives, and private MRFs recover sorted PET, HDPE, metal, and organic streams.", "काउंटी वाहन, सामुदायिक सहकारिताएँ और निजी MRF केंद्र PET, HDPE, धातु व जैविक कचरे की पुनर्प्राप्ति करते हैं।"),
            ],
            "metric": {
                "value": _bi(
                    "Verified national multi-county recycling % figure pending consolidated NEMA Kenya publication.",
                    "एकीकृत राष्ट्रीय पुनर्चक्रण प्रतिशत हेतु आधिकारिक NEMA प्रकाशन समीक्षाधीन।",
                ),
                "source": "NEMA Kenya",
                "reporting_date": COUNTRY_VERIFIED_DATE,
                "url": "https://nema.go.ke/",
            },
            "details": _bi("Community-based collection groups remain vital bridges between households and licensed processors.", "सामुदायिक समूह परिवारों और अधिकृत पुनर्चक्रणकर्ताओं के बीच मुख्य सेतु का काम करते हैं।"),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Sustainable Waste Management Act & Single-Use Carrier Bag Ban", "सस्टेनेबल वेस्ट मैनेजमेंट एक्ट एवं प्लास्टिक बैग प्रतिबंध"),
                    "year": "2017 / 2022",
                    "scope": _bi("National (NEMA Kenya)", "राष्ट्रीय (NEMA केन्या)"),
                    "summary": _bi("Promotes source separation, county MRFs, EPR frameworks, and prohibits plastic carrier bags.", "स्रोत पृथक्करण, काउंटी MRF और प्लास्टिक कैरी बैग प्रतिबंध को लागू करता है।"),
                    "url": "https://nema.go.ke/",
                }
            ],
            "details": _bi("Verify county-specific collection ordinances via your County Government environment office.", "काउंटी विशेष नियमों के लिए स्थानीय काउंटी पर्यावरण कार्यालय से पुष्टि करें।"),
        },
        "business_links": [
            {"id": "vermicompost-composting", "reason": _bi("Market food-waste composting and urban soil reuse opportunities.", "बाजार व रसोई के जैविक कचरे से खाद उत्पादन मॉडल।")},
            {"id": "reusable-fabric-bags", "reason": _bi("Reusable cloth bags supporting plastic-bag ban alternatives.", "प्लास्टिक बैग प्रतिबंध के अनुरूप कपड़े के थैलों का निर्माण।")},
        ],
        "learn_more": {
            "official_links": [
                {"org": "NEMA Kenya", "title": _bi("National Environment Management Authority Kenya", "राष्ट्रीय पर्यावरण प्रबंधन प्राधिकरण (NEMA केन्या)"), "url": "https://nema.go.ke/", "verified_date": COUNTRY_VERIFIED_DATE},
                {"org": "UNEP", "title": _bi("UNEP Solid Waste Management Hub (HQ Nairobi)", "UNEP ठोस कचरा प्रबंधन केंद्र"), "url": "https://www.unep.org/en/solid-waste-management", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi("Source separation into organics, dry recyclables, and residual under Sustainable Waste Management Act.", "जैविक, सूखे रीसायकल व अवशिष्ट में स्रोत पृथक्करण।"),
            "recycling_systems": _bi("County collection paired with cooperative recovery hubs and MRFs.", "काउंटी संग्रहण के साथ सहकारी पुनर्प्राप्ति केंद्र व MRF।"),
            "ewaste_management": _bi("Directed to NEMA-licensed e-waste collectors and county drop-offs.", "NEMA-लाइसेंस प्राप्त ई-कचरा संग्राहकों द्वारा निस्तारण।"),
            "organic_waste_management": _bi("Urban composting and black soldier fly conversion across community programs.", "सामुदायिक कम्पोस्टिंग और जैविक खाद रूपांतरण पहल।"),
            "major_policies": _bi("Sustainable Waste Management Act (2022) & single-use plastic carrier-bag ban.", "सस्टेनेबल वेस्ट मैनेजमेंट एक्ट व प्लास्टिक कैरी-बैग प्रतिबंध।"),
        },
    },
    {
        "code": "SG",
        "slug": "singapore",
        "flag_emoji": "🇸🇬",
        "continent_key": "asia",
        "featured": False,
        "profile_status": "verified",
        "name": _bi("Singapore", "सिंगापुर"),
        "region": _bi("Southeast Asia", "दक्षिण-पूर्व एशिया"),
        "highlight": _bi(
            "National blue recycling bins, mandatory e-waste producer scheme, and Zero Waste Masterplan.",
            "राष्ट्रीय नीला रीसाइक्लिंग बिन, अनिवार्य ई-कचरा EPR योजना और ज़ीरो वेस्ट मास्टरप्लान।",
        ),
        "overview": {
            "summary": _bi(
                "Singapore manages municipal waste nationally through the National Environment Agency (NEA) combining estate-level blue recycling bins, regulated e-waste EPR, and waste-to-energy incineration.",
                "सिंगापुर में राष्ट्रीय पर्यावरण एजेंसी (NEA) आवासीय नीले रीसाइक्लिंग बिन, विनियमित ई-कचरा EPR और ऊर्जा-पुनर्प्राप्ति द्वारा कचरा प्रबंधन करती है।",
            ),
            "national_vs_local": _bi("NEA standardizes national blue-bin & e-waste collection guidelines city-statewide across housing estates.", "NEA पूरे नगर-राज्य में एकसमान नीले बिन और ई-कचरा नियम लागू करती है।"),
            "details": _bi("Keeping liquid and food residue out of blue Bloobin containers is prioritized so dry paper and plastic are not spoiled.", "नीले बिन में तरल व भोजन संदूषण से बचाना स्वच्छ पुनर्चक्रण हेतु मुख्य नियम है।"),
        },
        "waste_rules": {
            "bullets": [
                _bi("Place clean, dry paper, plastic, glass, and metal recyclables in blue recycling bins — rinse food containers first.", "साफ व सूखे कागज, प्लास्टिक, कांच व धातु नीले बिन में डालें; कंटेनरों को पहले खंगालें।"),
                _bi("Deposit regulated batteries, bulbs, and ICT electronics in official e-waste bins located in malls and community centres.", "बैटरी, बल्ब व इलेक्ट्रॉनिक उपकरण मॉल व सामुदायिक केंद्रों के ई-कचरा बिन में डालें।"),
            ],
            "details": _bi("Bulky non-recyclable waste requires estate town council removal arrangements.", "भारी कचरे के लिए आवासीय नगर परिषद से हटाने की व्यवस्था की जाती है।"),
        },
        "recycling_system": {
            "bullets": [
                _bi("Single national commingled blue bin stream processed cleanly through automated material recovery facilities.", "एकल राष्ट्रीय नीला बिन प्रवाह स्वचालित छंटाई केंद्रों में अलग किया जाता है।"),
            ],
            "metric": {
                "value": _bi("Official annual waste & recycling statistics published on NEA portal (see verified link).", "वार्षिक अपशिष्ट व पुनर्चक्रण आँकड़े NEA पोर्टल पर प्रकाशित (सत्यापित लिंक देखें)।"),
                "source": "National Environment Agency (NEA Singapore)",
                "reporting_date": COUNTRY_VERIFIED_DATE,
                "url": "https://www.nea.gov.sg/service-and-information/waste-management",
            },
            "details": _bi("Resource Sustainability Act mandates EPR collection of regulated consumer electronics and packaging reporting.", "रिसोर्स सस्टेनेबिलिटी एक्ट ई-कचरा EPR व पैकेजिंग रिपोर्टिंग लागू करता है।"),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("Resource Sustainability Act & Zero Waste Masterplan", "रिसोर्स सस्टेनेबिलिटी एक्ट व ज़ीरो वेस्ट मास्टरप्लान"),
                    "year": "2019 / Ongoing",
                    "scope": _bi("National (NEA Singapore)", "राष्ट्रीय (NEA सिंगापुर)"),
                    "summary": _bi("Enacts e-waste Extended Producer Responsibility, mandatory packaging data reporting, and food waste valorization.", "ई-कचरा EPR, पैकेजिंग रिपोर्टिंग और खाद्य अपशिष्ट रूपांतरण लागू करता है।"),
                    "url": "https://www.nea.gov.sg/service-and-information/waste-management",
                }
            ],
            "details": _bi("Consult NEA RecycleRight advisories before depositing questionable household items in blue bins.", "संदिग्ध वस्तु डालने से पहले NEA RecycleRight सलाह अवश्य जांचें।"),
        },
        "business_links": [
            {"id": "plastic-collection-sorting", "reason": _bi("Illustrates contamination-free dry polymer recovery.", "संदूषण-मुक्त सूखे प्लास्टिक संग्रहण का उदाहरण।")},
        ],
        "learn_more": {
            "official_links": [
                {"org": "NEA Singapore", "title": _bi("NEA Waste Management & Recycling Portal", "NEA सिंगापुर अपशिष्ट प्रबंधन पोर्टल"), "url": "https://www.nea.gov.sg/service-and-information/waste-management", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi("National blue bin for clean dry recyclables alongside general refuse chutes/bins.", "स्वच्छ सूखे रीसायकल हेतु राष्ट्रीय नीला बिन व सामान्य कचरा प्रणाली।"),
            "recycling_systems": _bi("NEA-overseen MRF processing + regulated e-waste EPR collection bins.", "NEA पर्यवेक्षित MRF प्रसंस्करण व विनियमित ई-कचरा संग्रहण बिन।"),
            "ewaste_management": _bi("Mandatory nationwide EPR covering batteries, lamps, ICT, and appliances.", "बैटरी, बल्ब, ICT और उपकरणों हेतु अनिवार्य राष्ट्रीय EPR।"),
            "organic_waste_management": _bi("Industrial food-waste valorization mandated for large commercial food premises.", "बड़े वाणिज्यिक खाद्य परिसरों हेतु खाद्य कचरा प्रसंस्करण नियम।"),
            "major_policies": _bi("Resource Sustainability Act (2019), Zero Waste Masterplan.", "रिसोर्स सस्टेनेबिलिटी एक्ट (2019), ज़ीरो वेस्ट मास्टरप्लान।"),
        },
    },
    {
        "code": "BR",
        "slug": "brazil",
        "flag_emoji": "🇧🇷",
        "continent_key": "south_america",
        "featured": False,
        "profile_status": "partial",
        "name": _bi("Brazil", "ब्राज़ील"),
        "region": _bi("South America", "दक्षिण अमेरिका"),
        "highlight": _bi(
            "Coleta seletiva programs, recycling cooperatives (catadores), and national solid waste policy.",
            "Coleta seletiva, सहकारी पुनर्चक्रण केंद्र और राष्ट्रीय ठोस अपशिष्ट नीति।",
        ),
        "overview": {
            "summary": _bi(
                "Brazil organizes municipal recovery around urban coleta seletiva and recycling cooperatives recognized under national Ministry of Environment (MMA) policy frameworks. Detailed stream-by-stream rules remain pending full verification in SMSI.",
                "ब्राज़ील पर्यावरण मंत्रालय (MMA) के राष्ट्रीय ढाँचे के अंतर्गत शहरी coleta seletiva और सहकारी रीसाइक्लिंग नेटवर्क पर कार्य करता है। विस्तृत नियम SMSI में सत्यापन हेतु लंबित हैं।",
            ),
            "national_vs_local": _bi("Municipalities administer coleta seletiva drop-off points and cooperative partnerships.", "स्थानीय नगरपालिकाएँ संग्रहण केंद्र और सहकारी साझेदारियाँ चलाती हैं।"),
            "details": _bi("Consult Brazil's Ministry of the Environment and Climate Change portal for official national publications.", "आधिकारिक राष्ट्रीय विवरण के लिए ब्राज़ील पर्यावरण मंत्रालय पोर्टल देखें।"),
        },
        "waste_rules": {
            "bullets": [_bi("Separate clean dry recyclables from organic wet household waste where local coleta seletiva operates.", "जहाँ स्थानीय coleta seletiva सक्रिय है वहाँ सूखे रीसायकल को गीले कचरे से अलग रखें।")],
            "details": _bi("Detailed city-specific sorting guides are marked pending verified source compilation in SMSI.", "शहर-विशिष्ट विस्तृत छंटाई मार्गदर्शिकाएँ SMSI में सत्यापन हेतु लंबित हैं।"),
        },
        "recycling_system": {
            "bullets": [_bi("Urban recycling cooperatives and voluntary drop-off points (PEVs) sort cans, glass, cardboard, and plastics.", "शहरी रीसाइक्लिंग सहकारिताएँ व स्वैच्छिक बिंदु डिब्बे, कांच, गत्ता और प्लास्टिक अलग करते हैं।")],
            "metric": None,
            "details": _bi("Verified national Brazil recycling statistic is pending primary government dataset verification.", "सत्यापित राष्ट्रीय रीसाइक्लिंग आँकड़ा आधिकारिक पोर्टल जाँच हेतु लंबित है।"),
        },
        "policies": {
            "items": [
                {
                    "title": _bi("National Environment Portal (MMA Brazil)", "राष्ट्रीय पर्यावरण पोर्टल (MMA ब्राज़ील)"),
                    "year": "Verified Link",
                    "scope": _bi("National (MMA Brazil)", "राष्ट्रीय (MMA ब्राज़ील)"),
                    "summary": _bi("Official federal Ministry of the Environment and Climate Change portal.", "संघीय पर्यावरण और जलवायु परिवर्तन मंत्रालय पोर्टल।"),
                    "url": "https://www.gov.br/mma/pt-br",
                }
            ],
            "details": _bi("Full statutory breakdown is scheduled for upcoming Country Guide expansion.", "विस्तृत कानूनी विश्लेषण आगामी देश-मार्गदर्शिका विस्तार में जोड़ा जाएगा।"),
        },
        "business_links": [
            {"id": "plastic-collection-sorting", "reason": _bi("Relevant to cooperative clean plastic aggregation models.", "सहकारी स्वच्छ प्लास्टिक संग्रहण मॉडल के लिए उपयोगी।")},
        ],
        "learn_more": {
            "official_links": [
                {"org": "MMA Brazil", "title": _bi("Ministry of the Environment and Climate Change Brazil", "ब्राज़ील पर्यावरण और जलवायु परिवर्तन मंत्रालय"), "url": "https://www.gov.br/mma/pt-br", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi("Dry vs wet household sorting via municipal coleta seletiva where implemented (local coverage varies).", "जहाँ लागू हो वहाँ coleta seletiva द्वारा सूखा/गीला पृथक्करण।"),
            "recycling_systems": _bi("Municipal programs combined with waste-picker cooperatives (catadores).", "नगरपालिका कार्यक्रम व रीसाइक्लिंग सहकारी समितियाँ।"),
            "ewaste_management": _pending_compare("Detailed national e-waste framework pending verification in SMSI.", "विस्तृत राष्ट्रीय ई-कचरा विवरण SMSI में सत्यापन हेतु लंबित।"),
            "organic_waste_management": _pending_compare("Detailed municipal organics data pending verification in SMSI.", "विस्तृत जैविक कचरा विवरण SMSI में सत्यापन हेतु लंबित।"),
            "major_policies": _bi("National solid waste framework overseen by MMA Brazil (full breakdown pending).", "MMA ब्राज़ील द्वारा पर्यवेक्षित राष्ट्रीय ढाँचा (विस्तृत विवरण लंबित)।"),
        },
    },
    {
        "code": "NG",
        "slug": "nigeria",
        "flag_emoji": "🇳🇬",
        "continent_key": "africa",
        "featured": False,
        "profile_status": "partial",
        "name": _bi("Nigeria", "नाइजीरिया"),
        "region": _bi("Africa", "अफ़्रीका"),
        "highlight": _bi(
            "Community plastic buy-back hubs and informal-to-formal recovery networks (full profile pending verification).",
            "सामुदायिक प्लास्टिक बाय-बैक केंद्र और संगठित पुनर्प्राप्ति नेटवर्क (विस्तृत सत्यापन लंबित)।",
        ),
        "overview": {
            "summary": _bi("Nigeria has active community plastic recovery hubs and state waste agencies; detailed national regulations are pending verified official-source review in SMSI.", "नाइजीरिया में सामुदायिक प्लास्टिक पुनर्प्राप्ति केंद्र सक्रिय हैं; विस्तृत राष्ट्रीय नियम SMSI समीक्षा हेतु लंबित हैं।"),
            "national_vs_local": _bi("State waste authorities oversee local collection schedules across states and major urban centres.", "राज्य अपशिष्ट एजेंसियाँ स्थानीय संग्रहण समय-सारणी तय करती हैं।"),
            "details": _bi("SMSI never fabricates unverified country policies; consult UNEP & Basel global resources below meanwhile.", "SMSI असत्यापित नीतियाँ नहीं बनाता; तब तक नीचे दिए गए UNEP व बेसल वैश्विक संसाधन देखें।"),
        },
        "waste_rules": {
            "bullets": [_bi("Verified national rule summary not yet published; follow local state sanitation rules and universal segregation hygiene.", "सत्यापित राष्ट्रीय नियम सारांश अभी प्रकाशित नहीं; स्थानीय राज्य नियमों व स्वच्छ पृथक्करण का पालन करें।")],
            "details": _bi("Keep batteries and medical sharps separate from municipal household waste.", "बैटरी व नुकीले कचरे को सामान्य घरेलू कचरे से अलग रखें।"),
        },
        "recycling_system": {
            "bullets": [_bi("Community buy-back hubs and informal collectors recover PET, HDPE, and scrap metals.", "सामुदायिक केंद्र PET, HDPE और धातु कचरे की पुनर्प्राप्ति करते हैं।")],
            "metric": None,
            "details": _bi("Verified official Nigeria national recycling statistic is not yet available in SMSI.", "सत्यापित राष्ट्रीय पुनर्चक्रण आँकड़ा अभी उपलब्ध नहीं है।"),
        },
        "policies": {"items": [], "details": _bi("Official verified national statute links for Nigeria are pending verification.", "नाइजीरिया हेतु आधिकारिक सरकारी लिंक सत्यापन लंबित है।")},
        "business_links": [{"id": "plastic-collection-sorting", "reason": _bi("Matches clean polymer buy-back & sorting hubs.", "स्वच्छ प्लास्टिक संग्रहण व छंटाई केंद्रों से संबंधित।")}],
        "learn_more": {
            "official_links": [
                {"org": "UNEP", "title": _bi("UNEP Solid Waste Management Overview", "UNEP ठोस कचरा प्रबंधन अवलोकन"), "url": "https://www.unep.org/en/solid-waste-management", "verified_date": COUNTRY_VERIFIED_DATE},
                {"org": "Basel Convention", "title": _bi("Basel Convention Hazardous & E-Waste Portal", "बेसल कन्वेंशन खतरनाक व ई-कचरा पोर्टल"), "url": "https://www.basel.int/", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _pending_compare("Pending official verification; community PET sorting centers active.", "आधिकारिक सत्यापन लंबित; सामुदायिक PET छंटाई केंद्र सक्रिय।"),
            "recycling_systems": _bi("Community buy-back hubs and informal-to-formal material networks.", "सामुदायिक बाय-बैक केंद्र और सामग्री पुनर्प्राप्ति नेटवर्क।"),
            "ewaste_management": _pending_compare("Detailed national e-waste framework pending verification in SMSI.", "विस्तृत राष्ट्रीय ई-कचरा विवरण SMSI में सत्यापन हेतु लंबित।"),
            "organic_waste_management": _pending_compare("Detailed national organics framework pending verification in SMSI.", "विस्तृत जैविक कचरा विवरण SMSI में सत्यापन हेतु लंबित।"),
            "major_policies": _pending_compare("Pending official government source verification.", "आधिकारिक सरकारी स्रोत सत्यापन लंबित।"),
        },
    },
    {
        "code": "ZA",
        "slug": "south-africa",
        "flag_emoji": "🇿🇦",
        "continent_key": "africa",
        "featured": False,
        "profile_status": "partial",
        "name": _bi("South Africa", "दक्षिण अफ़्रीका"),
        "region": _bi("Africa", "अफ़्रीका"),
        "highlight": _bi(
            "Separation-at-source pilots, producer responsibility frameworks, and municipal drop-offs (partial profile).",
            "स्रोत-पृथक्करण पायलट, उत्पादक जिम्मेदारी और नगरपालिका संग्रह केंद्र (आंशिक विवरण)।",
        ),
        "overview": {
            "summary": _bi("South Africa runs separation-at-source pilots and e-waste recovery networks across municipalities; direct government portal TLS verification and detailed policy entries are pending.", "दक्षिण अफ़्रीका में स्रोत-पृथक्करण पायलट और ई-कचरा नेटवर्क सक्रिय हैं; प्रत्यक्ष सरकारी पोर्टल व नियम विवरण सत्यापन लंबित है।"),
            "national_vs_local": _bi("Municipalities coordinate local drop-offs alongside producer responsibility organizations.", "नगर पालिकाएँ उत्पादक संगठनों के साथ स्थानीय केंद्र चलाती हैं।"),
            "details": _bi("Pending country-specific verification; global scientific recycling guidelines apply cleanly.", "देश-विशिष्ट सत्यापन लंबित है; तब तक वैश्विक वैज्ञानिक दिशानिर्देश लागू होते हैं।"),
        },
        "waste_rules": {
            "bullets": [_bi("Keep clean dry recyclables separate from organic/wet waste and deliver electronics to certified drop-offs.", "स्वच्छ सूखे रीसायकल को गीले कचरे से अलग रखें और ई-कचरा प्रमाणित केंद्रों पर दें।")],
            "details": _bi("Verify city-specific separation schedules locally.", "शहर-विशिष्ट अनुसूची की स्थानीय स्तर पर पुष्टि करें।"),
        },
        "recycling_system": {
            "bullets": [_bi("Municipal separation-at-source pilots paired with formal PRO associations.", "नगरपालिका स्रोत-पृथक्करण पायलट और PRO संघ।")],
            "metric": None,
            "details": _bi("Verified national recycling statistic pending confirmation.", "सत्यापित राष्ट्रीय पुनर्चक्रण आँकड़ा सत्यापन हेतु लंबित।"),
        },
        "policies": {"items": [], "details": _bi("Official South African statute URLs pending direct TLS-clean verification.", "आधिकारिक सरकारी पोर्टल URLs का सुरक्षित TLS सत्यापन लंबित है।")},
        "business_links": [{"id": "authorized-glass-metal-scrap-supply", "reason": _bi("Covers clean cullet and metal recovery standards.", "स्वच्छ कांच और धातु पुनर्प्राप्ति मानक।")}],
        "learn_more": {
            "official_links": [
                {"org": "UNEP", "title": _bi("UNEP Solid Waste Management Overview", "UNEP ठोस कचरा प्रबंधन अवलोकन"), "url": "https://www.unep.org/en/solid-waste-management", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi("Municipal separation-at-source pilots (coverage varies locally).", "नगरपालिका स्रोत-पृथक्करण पायलट (स्थानीय भिन्नता सहित)।"),
            "recycling_systems": _pending_compare("Producer responsibility associations & buy-back centres (full detail pending).", "PRO संघ व बाय-बैक केंद्र (विस्तृत विवरण लंबित)।"),
            "ewaste_management": _pending_compare("Pending official verification in SMSI.", "SMSI में आधिकारिक सत्यापन लंबित।"),
            "organic_waste_management": _pending_compare("Pending official verification in SMSI.", "SMSI में आधिकारिक सत्यापन लंबित।"),
            "major_policies": _pending_compare("Pending official government URL & statute verification.", "आधिकारिक सरकारी URL व नियम सत्यापन लंबित।"),
        },
    },
    {
        "code": "ID",
        "slug": "indonesia",
        "flag_emoji": "🇮🇩",
        "continent_key": "asia",
        "featured": False,
        "profile_status": "partial",
        "name": _bi("Indonesia", "इंडोनेशिया"),
        "region": _bi("Southeast Asia", "दक्षिण-पूर्व एशिया"),
        "highlight": _bi(
            "Community waste banks (Bank Sampah) and neighborhood organic composting (partial profile).",
            "सामुदायिक कचरा बैंक (Bank Sampah) और स्थानीय जैविक प्रसंस्करण (आंशिक विवरण)।",
        ),
        "overview": {
            "summary": _bi("Indonesia features neighborhood Bank Sampah (community waste banks) alongside municipal waste services; full national statute verification is pending in SMSI.", "इंडोनेशिया में नगरपालिका सेवाओं के साथ सामुदायिक कचरा बैंक (Bank Sampah) कार्य करते हैं; विस्तृत राष्ट्रीय नियम सत्यापन लंबित है।"),
            "national_vs_local": _bi("City regencies and neighborhood waste banks set local sorting rewards and schedules.", "शहर और सामुदायिक कचरा बैंक स्थानीय छंटाई व्यवस्था चलाते हैं।"),
            "details": _bi("Pending verified official portal confirmation due to ministerial host timeout.", "मंत्रालय पोर्टल टाइमआउट के कारण प्रत्यक्ष सरकारी लिंक सत्यापन लंबित है।"),
        },
        "waste_rules": {
            "bullets": [_bi("Sort clean dry plastics, cans, and paper for community Bank Sampah drop-off where available.", "जहाँ उपलब्ध हो, स्वच्छ सूखे प्लास्टिक, डिब्बे व कागज Bank Sampah के लिए अलग रखें।")],
            "details": _bi("Follow local ward composting and collection notices.", "स्थानीय वार्ड कम्पोस्टिंग और संग्रहण निर्देशों का पालन करें।"),
        },
        "recycling_system": {
            "bullets": [_bi("Community Bank Sampah networks exchange sorted dry recyclables for household credit.", "Bank Sampah नेटवर्क छंटे हुए सूखे कचरे के बदले सामुदायिक क्रेडिट देते हैं।")],
            "metric": None,
            "details": _bi("Verified national recycling statistic pending confirmation.", "सत्यापित राष्ट्रीय पुनर्चक्रण आँकड़ा लंबित है।"),
        },
        "policies": {"items": [], "details": _bi("Official national policy URLs pending verified connection.", "आधिकारिक राष्ट्रीय नीति लिंक सत्यापन लंबित है।")},
        "business_links": [{"id": "coconut-coir-products", "reason": _bi("Relevant to tropical coconut & agri-organic valorization.", "नारियल जटा व कृषि-जैविक उत्पाद उपयोग के अनुकूल।")}],
        "learn_more": {
            "official_links": [
                {"org": "UNEP", "title": _bi("UNEP Solid Waste Management Overview", "UNEP ठोस कचरा प्रबंधन अवलोकन"), "url": "https://www.unep.org/en/solid-waste-management", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _bi("Community Bank Sampah clean dry sorting where active (varies by municipality).", "सक्रिय क्षेत्रों में Bank Sampah द्वारा स्वच्छ सूखी छंटाई।"),
            "recycling_systems": _bi("Community waste banks paired with local aggregators (official national metrics pending).", "सामुदायिक कचरा बैंक व स्थानीय संग्राहक (राष्ट्रीय आँकड़े लंबित)।"),
            "ewaste_management": _pending_compare("Pending official verification in SMSI.", "SMSI में आधिकारिक सत्यापन लंबित।"),
            "organic_waste_management": _pending_compare("Community composting & BSF initiatives; official data pending.", "सामुदायिक कम्पोस्टिंग पहल; आधिकारिक डेटा लंबित।"),
            "major_policies": _pending_compare("Pending official portal & statute verification.", "आधिकारिक पोर्टल व नियम सत्यापन लंबित।"),
        },
    },
    {
        "code": "VN",
        "slug": "vietnam",
        "flag_emoji": "🇻🇳",
        "continent_key": "asia",
        "featured": False,
        "profile_status": "partial",
        "name": _bi("Vietnam", "वियतनाम"),
        "region": _bi("Southeast Asia", "दक्षिण-पूर्व एशिया"),
        "highlight": _bi(
            "Emerging household separation standards and plastic recovery initiatives (partial profile).",
            "उभरते घरेलू पृथक्करण मानक और सामुदायिक प्लास्टिक पुनर्प्राप्ति पहल (आंशिक विवरण)।",
        ),
        "overview": {
            "summary": _bi("Vietnam is phasing in municipal waste sorting frameworks and plastic recovery programs; primary national portal and statute texts are pending verification in SMSI.", "वियतनाम नगरपालिका कचरा छंटाई और प्लास्टिक पुनर्प्राप्ति कार्यक्रम लागू कर रहा है; प्राथमिक सरकारी पोर्टल सत्यापन लंबित है।"),
            "national_vs_local": _bi("Provincial and municipal authorities manage urban pickup timetables and drop-off points.", "प्रांतीय व नगर निकाय स्थानीय संग्रहण अनुसूची चलाते हैं।"),
            "details": _bi("Consult UNEP & Basel Convention international resources until direct Vietnam government links are verified.", "जब तक प्रत्यक्ष वियतनाम सरकारी लिंक सत्यापित न हों, UNEP व बेसल संसाधन देखें।"),
        },
        "waste_rules": {
            "bullets": [_bi("Keep clean recyclables dry and isolate hazardous batteries and chemicals from organic/residual waste.", "पुनर्चक्रणीय सामग्री सूखी रखें और बैटरी/रसायन जैविक व सामान्य कचरे से अलग रखें।")],
            "details": _bi("Follow city-specific municipal ward schedules.", "स्थानीय शहर व वार्ड की संग्रहण अनुसूची का पालन करें।"),
        },
        "recycling_system": {
            "bullets": [_bi("Growing plastic recovery partnerships alongside municipal collection systems.", "नगरपालिका संग्रहण के साथ प्लास्टिक पुनर्प्राप्ति साझेदारियाँ विकसित हो रही हैं।")],
            "metric": None,
            "details": _bi("Verified national recycling statistic pending confirmation.", "सत्यापित राष्ट्रीय पुनर्चक्रण आँकड़ा लंबित है।"),
        },
        "policies": {"items": [], "details": _bi("Official national policy citations pending direct source verification.", "आधिकारिक राष्ट्रीय नीति उद्धरण प्रत्यक्ष सत्यापन हेतु लंबित हैं।")},
        "business_links": [{"id": "vermicompost-composting", "reason": _bi("Clean organic separation & compost soil value.", "स्वच्छ जैविक पृथक्करण व खाद उत्पादन मॉडल।")}],
        "learn_more": {
            "official_links": [
                {"org": "UNEP", "title": _bi("UNEP Solid Waste Management Overview", "UNEP ठोस कचरा प्रबंधन अवलोकन"), "url": "https://www.unep.org/en/solid-waste-management", "verified_date": COUNTRY_VERIFIED_DATE},
            ],
            "videos": [],
        },
        "compare": {
            "waste_segregation": _pending_compare("Transitioning municipal separation rules; detailed verification pending.", "नगरपालिका पृथक्करण नियमों का विस्तार; विस्तृत सत्यापन लंबित।"),
            "recycling_systems": _pending_compare("Developing urban recovery & EPR systems; full metrics pending.", "शहरी पुनर्प्राप्ति व EPR विकासशील; पूर्ण आँकड़े लंबित।"),
            "ewaste_management": _pending_compare("Pending official verification in SMSI.", "SMSI में आधिकारिक सत्यापन लंबित।"),
            "organic_waste_management": _pending_compare("Pending official verification in SMSI.", "SMSI में आधिकारिक सत्यापन लंबित।"),
            "major_policies": _pending_compare("Pending official government URL & statute verification.", "आधिकारिक सरकारी URL व नियम सत्यापन लंबित।"),
        },
    },
)
