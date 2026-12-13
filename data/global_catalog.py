"""
data/global_catalog.py - Reference metadata for SMSI's global architecture.

Why this file exists:
Phase 1 establishes the global data structures before we connect MongoDB in
Phase 2. Keeping universal pillars, global regions, and starter country
metadata here avoids hardcoding them inside HTML templates.
"""

# ------------------------------------------------------------------------------
# 1. TWO-LEVEL GLOBAL EDUCATIONAL FRAMEWORK
# ------------------------------------------------------------------------------
# SMSI separates universal environmental principles from local municipal rules
# because bin colours, collection schedules, and recycling laws differ widely
# across countries and cities.
EDUCATION_LEVELS = [
    {
        "level": 1,
        "id": "global-knowledge",
        "title": "Level 1: Global Waste Management Knowledge",
        "summary": (
            "Universal environmental science and practical habits that apply "
            "everywhere on Earth — from reducing single-use packaging to "
            "handling hazardous materials safely."
        ),
    },
    {
        "level": 2,
        "id": "country-guidance",
        "title": "Level 2: Country-Specific Waste Management Guidance",
        "summary": (
            "Local collection systems, regional sorting rules, and official "
            "municipal disposal guidance. Segregation rules are never assumed "
            "to be identical across countries."
        ),
    },
]

# ------------------------------------------------------------------------------
# 2. EIGHT UNIVERSAL ENVIRONMENTAL EDUCATION PILLARS
# ------------------------------------------------------------------------------
# Every global article, country guide, and community solution maps to one of
# these core waste-management categories.
WASTE_PILLARS = [
    {
        "slug": "waste-reduction",
        "title": "Waste Reduction",
        "icon": "01",
        "description": "Preventing waste before it is created through mindful purchasing and packaging choices.",
    },
    {
        "slug": "reuse-and-repair",
        "title": "Reuse and Repair",
        "icon": "02",
        "description": "Extending product lifespans via repair cafes, refurbishing, and shared community tools.",
    },
    {
        "slug": "recycling",
        "title": "Recycling",
        "icon": "03",
        "description": "Understanding material recovery, clean sorting, and avoiding wish-cycling contamination.",
    },
    {
        "slug": "composting",
        "title": "Composting",
        "icon": "04",
        "description": "Turning food scraps and garden organics into healthy soil while cutting methane emissions.",
    },
    {
        "slug": "plastic-management",
        "title": "Plastic Management",
        "icon": "05",
        "description": "Identifying resin codes, reducing microplastics, and managing hard-to-recycle films.",
    },
    {
        "slug": "ewaste-management",
        "title": "Electronic Waste Management",
        "icon": "06",
        "description": "Safely collecting batteries, phones, and appliances to recover metals and stop toxic leaks.",
    },
    {
        "slug": "hazardous-waste",
        "title": "Hazardous Waste Awareness",
        "icon": "07",
        "description": "Handling paints, chemicals, medical sharps, and fluorescent bulbs via certified drop-offs.",
    },
    {
        "slug": "sustainable-consumption",
        "title": "Sustainable Consumption",
        "icon": "08",
        "description": "Choosing durable, repairable, low-impact goods and supporting circular local economies.",
    },
]

# ------------------------------------------------------------------------------
# 3. GLOBAL COUNTRIES & REGIONS CATALOG
# ------------------------------------------------------------------------------
# Launch focus includes India alongside key international communities across
# North America, Europe, Asia-Pacific, Latin America, and Africa.
# Users from EVERY country worldwide can participate without restriction.
GLOBAL_COUNTRIES = [
    {"code": "IN", "name": "India", "region": "South Asia", "note": "Initial content focus; multi-city municipal segregation systems."},
    {"code": "US", "name": "United States", "region": "North America", "note": "Municipality-dependent single-stream and drop-off recycling."},
    {"code": "GB", "name": "United Kingdom", "region": "Europe", "note": "Local council kerbside sorting, food waste, and household recycling centres."},
    {"code": "DE", "name": "Germany", "region": "Europe", "note": "Color-coded bin system (Gelber Sack, Papier, Bio, Restmuell) and Pfand deposits."},
    {"code": "JP", "name": "Japan", "region": "East Asia", "note": "Strict municipal sorting categories (burnable, non-burnable, PET, cans)."},
    {"code": "AU", "name": "Australia", "region": "Oceania", "note": "Council three-bin FOGO, recycling, and general waste systems."},
    {"code": "CA", "name": "Canada", "region": "North America", "note": "Provincial blue-box recycling, green-bin organics, and e-waste depots."},
    {"code": "FR", "name": "France", "region": "Europe", "note": "Tri selectif yellow-bin packaging, compost obligations, and repairability index."},
    {"code": "BR", "name": "Brazil", "region": "South America", "note": "Coleta seletiva, cooperative recycling hubs, and urban waste programs."},
    {"code": "KE", "name": "Kenya", "region": "Africa", "note": "Community waste recovery, single-use plastic bans, and urban composting."},
    {"code": "NG", "name": "Nigeria", "region": "Africa", "note": "Community plastic buy-back hubs and informal-to-formal recycling networks."},
    {"code": "ZA", "name": "South Africa", "region": "Africa", "note": "Separation-at-source pilots, e-waste associations, and municipal drop-offs."},
    {"code": "SG", "name": "Singapore", "region": "Southeast Asia", "note": "National blue recycling bin guidance and e-waste producer responsibility."},
    {"code": "ID", "name": "Indonesia", "region": "Southeast Asia", "note": "Community waste banks (Bank Sampah) and organic waste processing."},
    {"code": "VN", "name": "Vietnam", "region": "Southeast Asia", "note": "Emerging source separation rules and community plastic recovery initiatives."},
]

# ------------------------------------------------------------------------------
# 4. COMMUNITY & DISCOVERY ARCHITECTURE PREVIEW METADATA
# ------------------------------------------------------------------------------
# Lists the planned filters and privacy-first rules built into SMSI from Day 1.
DISCOVERY_FILTERS = [
    "Worldwide",
    "Country",
    "Region",
    "City",
    "Waste Category",
    "Language",
    "Newest Posts",
    "Featured Solutions",
]
