"""
db/seed_data.py - Small starter set of sample educational documents for SMSI.

Why this file exists:
Phase 2 Step 2 requires a small, realistic sample dataset to verify that:
1. Level 1 documents ('global_knowledge_modules') store universal science
   applicable in every country.
2. Level 2 documents ('country_waste_guides') store country-specific disposal
   systems, local streams, and municipal variation notices.

We keep this starter set intentionally small for testing and learning.
"""

# ------------------------------------------------------------------------------
# LEVEL 1 SAMPLES: UNIVERSAL ENVIRONMENTAL KNOWLEDGE
# ------------------------------------------------------------------------------
SAMPLE_GLOBAL_MODULES = [
    {
        "slug": "waste-reduction-fundamentals",
        "title": "Waste Reduction Fundamentals: Preventing Waste at the Source",
        "category": "waste-reduction",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "The cleanest and most cost-effective way to manage waste is to avoid "
            "creating unnecessary packaging and disposable items in the first place."
        ),
        "universal_principles": [
            "Source reduction sits at the top of the global waste hierarchy above recycling and disposal.",
            "Every avoided single-use item saves raw materials, manufacturing energy, and transport emissions.",
            "Refillable and concentrated goods dramatically reduce household packaging volume.",
        ],
        "practical_actions": [
            "Carry a reusable water bottle and cloth shopping bag when leaving home.",
            "Choose bulk or minimally packaged groceries where safe and hygienic.",
            "Say no to unsolicited disposable cutlery, straws, and extra paper receipts.",
        ],
        "safety_notes": [
            "Always keep reusable food containers clean and dry to prevent contamination.",
        ],
    },
    {
        "slug": "composting-organic-waste",
        "title": "Composting Basics: Turning Organics into Living Soil",
        "category": "composting",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Food scraps and garden trimmings decompose naturally into nutrient-rich "
            "compost when balanced with oxygen, moisture, and dry carbon materials."
        ),
        "universal_principles": [
            "Organic waste buried without oxygen in dumps or landfills releases methane, a potent greenhouse gas.",
            "Healthy aerobic composting balances nitrogen-rich 'greens' (food scraps) with carbon-rich 'browns' (dry leaves, cardboard).",
            "Keeping meat, dairy, and oils out of basic home bins prevents odors and pests.",
        ],
        "practical_actions": [
            "Separate fruit peels, vegetable trimmings, coffee grounds, and tea leaves in a covered kitchen caddy.",
            "Layer wet kitchen scraps with dry leaves, shredded brown paper, or sawdust.",
            "Turn or aerate the compost pile periodically and keep moisture similar to a wrung-out sponge.",
        ],
        "safety_notes": [
            "Wash hands after turning compost and avoid composting pet feces in home garden piles.",
        ],
    },
    {
        "slug": "electronic-waste-safety",
        "title": "Electronic Waste Awareness: Safe Handling of Batteries and Devices",
        "category": "ewaste-management",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Discarded electronics contain valuable recoverable metals alongside toxic "
            "substances such as lead, mercury, and reactive lithium batteries."
        ),
        "universal_principles": [
            "Electronics and batteries must never be burned in open fires or crushed inside regular waste trucks.",
            "Damaged lithium-ion batteries can overheat and ignite collection vehicles or sorting facilities.",
            "Certified collection centers recover copper, gold, aluminum, and plastics safely.",
        ],
        "practical_actions": [
            "Store old phones, chargers, and batteries in a cool, dry container away from regular trash.",
            "Tape the terminals of used lithium or 9-volt batteries before taking them to an e-waste drop-off.",
            "Back up and factory-reset personal devices before donating, repairing, or recycling them.",
        ],
        "safety_notes": [
            "Never puncture swollen batteries; isolate them in sand or a fire-safe container and take them to hazardous collection.",
        ],
    },
]

# ------------------------------------------------------------------------------
# LEVEL 2 SAMPLES: COUNTRY-SPECIFIC WASTE MANAGEMENT GUIDANCE
# ------------------------------------------------------------------------------
SAMPLE_COUNTRY_GUIDES = [
    {
        "slug": "india-en",
        "country_code": "IN",
        "country_name": "India",
        "region": "South Asia",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "collection_overview": (
            "Under India's Solid Waste Management Rules, households are expected to "
            "segregate waste at source into three primary streams before door-to-door "
            "municipal collection or community drop-off."
        ),
        "sorting_streams": [
            {
                "stream_name": "Wet Waste (Green Bin)",
                "accepts": "Kitchen food scraps, vegetable peels, leftover food, garden leaves, flowers",
                "notes": "Keep free of plastic bags so municipal or local composting works properly.",
            },
            {
                "stream_name": "Dry Waste (Blue Bin)",
                "accepts": "Clean paper, cardboard, plastics, metal cans, glass bottles, clean packaging",
                "notes": "Rinse and dry containers before collection to avoid contaminating paper.",
            },
            {
                "stream_name": "Domestic Hazardous & Sanitary Waste (Red / Marked Bag)",
                "accepts": "Sanitary napkins, diapers, bandages, expired medicines, bulbs, paint tins",
                "notes": "Wrap sanitary waste securely and hand it over separately for safe disposal.",
            },
        ],
        "special_disposal_rules": [
            "E-waste and batteries should go to authorized collection centers or producer take-back points, never mixed with dry waste.",
            "Informal kabadiwala / recyclers often buy clean newspapers, cardboard, metals, and rigid plastics separately.",
        ],
        "categories_covered": ["composting", "recycling", "ewaste-management", "hazardous-waste"],
        "local_variation_disclaimer": (
            "Municipal corporations (such as Bengaluru BBMP, Pune SWaCH, Delhi MCD, or "
            "Mumbai BMC) set specific bin schedules and sub-categories—always check your local ward rules."
        ),
        "official_reference_note": (
            "Consult your city municipal corporation portal or Swachh Bharat Mission urban guidelines."
        ),
    },
    {
        "slug": "germany-en",
        "country_code": "DE",
        "country_name": "Germany",
        "region": "Europe",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "collection_overview": (
            "Germany uses one of the world's most structured household source-separation "
            "systems combining color-coded bins, neighborhood glass banks, and the Pfand "
            "deposit-return scheme for beverage containers."
        ),
        "sorting_streams": [
            {
                "stream_name": "Gelbe Tonne / Gelber Sack (Yellow Bin/Bag)",
                "accepts": "Lightweight sales packaging: plastic tubs, yogurt cups, metal cans, beverage cartons",
                "notes": "Do not put non-packaging plastics like broken toys or toothbrushes here.",
            },
            {
                "stream_name": "Papiertonne (Blue/Green Paper Bin)",
                "accepts": "Cardboard boxes, newspapers, office paper, paper bags",
                "notes": "Greasy pizza boxes or soiled tissues belong in Restmuell instead.",
            },
            {
                "stream_name": "Biotonne (Brown Organic Bin)",
                "accepts": "Fruit and vegetable scraps, coffee grounds, yard trimmings",
                "notes": "Many districts ban conventional plastic bags inside the Biotonne.",
            },
            {
                "stream_name": "Restmuell (Black/Grey Residual Bin)",
                "accepts": "Non-recyclable household waste, hygiene items, vacuum dust, broken ceramics",
                "notes": "Only for materials that cannot enter packaging, paper, glass, or bio streams.",
            },
        ],
        "special_disposal_rules": [
            "Return Pfand-marked plastic bottles, cans, and reusable glass bottles to supermarket reverse-vending machines for deposit refunds.",
            "Sort non-deposit glass jars by color (Weiss, Gruen, Braun) at street Altglas containers during permitted daytime hours.",
        ],
        "categories_covered": ["recycling", "composting", "plastic-management", "waste-reduction"],
        "local_variation_disclaimer": (
            "Bin colors (for example paper bin colors) and accepted Biotonne items vary by city and Landkreis."
        ),
        "official_reference_note": (
            "Verify exact sorting charts with your local municipal waste utility (Abfallwirtschaftsbetrieb / Stadtreinigung)."
        ),
    },
    {
        "slug": "japan-en",
        "country_code": "JP",
        "country_name": "Japan",
        "region": "East Asia",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "collection_overview": (
            "Japanese municipalities enforce strict category-by-category separation "
            "using designated collection days, transparent or city-approved bags, and "
            "detailed local sorting calendars."
        ),
        "sorting_streams": [
            {
                "stream_name": "Moeru Gomi (Burnable Waste)",
                "accepts": "Kitchen food waste, soiled paper, small wood scraps, non-recyclable textiles (varies by city)",
                "notes": "Drain water from kitchen scraps before placing them out on scheduled mornings.",
            },
            {
                "stream_name": "Moenai Gomi (Non-Burnable Waste)",
                "accepts": "Ceramics, broken glass, small metal items, umbrellas (unless sorted separately)",
                "notes": "Wrap sharp glass or blades in thick paper and label them clearly for collector safety.",
            },
            {
                "stream_name": "Shigen Gomi (Recyclable Resources)",
                "accepts": "Rinsed PET bottles (labels/caps often removed), aluminum/steel cans, glass bottles, tied paper bundles",
                "notes": "Supermarkets often collect clean food trays and milk cartons separately.",
            },
        ],
        "special_disposal_rules": [
            "Large items (Sodai Gomi) such as furniture require advance booking and municipal disposal fee stickers.",
            "Home appliances (TVs, refrigerators, washing machines, AC units) follow Japan's Home Appliance Recycling Law.",
        ],
        "categories_covered": ["recycling", "plastic-management", "ewaste-management", "reuse-and-repair"],
        "local_variation_disclaimer": (
            "Sorting rules differ sharply between cities—even Tokyo wards or neighboring towns like Kamikatsu and Yokohama have distinct categories."
        ),
        "official_reference_note": (
            "Always follow the official Gomi Dashikata (waste separation guide) issued by your ward, city, or town hall."
        ),
    },
    {
        "slug": "kenya-en",
        "country_code": "KE",
        "country_name": "Kenya",
        "region": "Africa",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "collection_overview": (
            "Kenya's waste framework combines county collection services, community-based "
            "recycling cooperatives, national bans on single-use carrier bags, and growing "
            "at-source separation rules under the Sustainable Waste Management Act."
        ),
        "sorting_streams": [
            {
                "stream_name": "Organic / Biodegradable Stream",
                "accepts": "Market produce trimmings, household food waste, agricultural and garden organics",
                "notes": "Suitable for community composting, black soldier fly farming, or county organic transfer.",
            },
            {
                "stream_name": "Dry Recyclables",
                "accepts": "Sorted PET bottles, rigid HDPE containers, clean cardboard, scrap metal, glass",
                "notes": "Clean separation supports safe handling by county crews and waste recovery cooperatives.",
            },
            {
                "stream_name": "Residual Waste",
                "accepts": "Unrecoverable contaminated packaging and general non-hazardous waste",
                "notes": "Keep hazardous items, batteries, and medical waste out of household residual bags.",
            },
        ],
        "special_disposal_rules": [
            "Single-use plastic carrier bags are banned nationwide; use woven, cloth, or certified reusable alternatives.",
            "Take discarded electronics and batteries to licensed e-waste collection centers such as county drop-offs or certified recyclers.",
        ],
        "categories_covered": ["plastic-management", "composting", "recycling", "ewaste-management"],
        "local_variation_disclaimer": (
            "Collection schedules, private collector registrations, and Material Recovery Facility (MRF) drop-offs vary across Nairobi, Mombasa, Kisumu, and rural counties."
        ),
        "official_reference_note": (
            "Check NEMA Kenya advisories and your County Government environment department guidelines."
        ),
    },
]
