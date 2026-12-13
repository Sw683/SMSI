"""
db/additional_modules_data.py - Comprehensive 21-section modules for 6 additional topics.

Modules covered:
1. Solid Municipal Waste (solid-municipal-waste)
2. Biomedical Waste (biomedical-waste)
3. Construction and Demolition Waste (construction-demolition-waste)
4. Agricultural Waste (agricultural-waste)
5. Battery Waste (battery-waste)
6. Industrial Waste (industrial-waste)
"""

ADDITIONAL_MODULE_ORDER = (
    "solid-municipal-waste",
    "biomedical-waste",
    "construction-demolition-waste",
    "agricultural-waste",
    "battery-waste",
    "industrial-waste",
)

ADDITIONAL_MODULES = {
    "solid-municipal-waste": {
        "slug": "solid-municipal-waste",
        "title": "Solid Municipal Waste: Source Segregation & Urban Recovery Systems",
        "category": "solid-municipal-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Learn how household and commercial municipal solid waste streams are "
            "segregated at source to boost recycling, cut methane, and eliminate open dumps."
        ),
        "topic_introduction": (
            "Municipal Solid Waste (MSW) encompasses everyday discards from homes, offices, "
            "schools, markets, and street sweeping—ranging from food scraps and yard waste "
            "to paper, cardboard, plastics, glass, metals, textiles, and small household "
            "items. Cities around the world lose billions in recoverable materials when "
            "everything is tossed into one mixed bin, turning reusable resources into "
            "contaminated landfill or open-dump burdens."
        ),
        "learning_objectives": [
            "Define municipal solid waste and identify its primary household and commercial components.",
            "Explain why at-source separation protects paper and plastics from food-waste contamination.",
            "Compare open dumping with sanitary landfills, composting, and Material Recovery Facilities (MRFs).",
            "Apply local municipal collection rules without assuming bin colors are identical across countries.",
        ],
        "definition_and_classification": (
            "MSW is typically grouped into three universal operational fractions before "
            "local bin rules split them further: biodegradable organics (food & garden waste), "
            "clean dry recyclables (paper, cardboard, rigid plastics, metals, glass), and "
            "residual/domestic hazardous waste requiring separate containment."
        ),
        "sources_and_causes": [
            "Daily household kitchen preparation, product packaging, and worn consumer goods.",
            "Retail markets, restaurants, offices, and institutional campuses.",
            "Rapid urbanization and rising single-use convenience packaging.",
        ],
        "environmental_impacts": [
            "Open dumping and open waste burning pollute air with fine particulates and greenhouse gases.",
            "Unlined dumps leak toxic leachate into rivers and groundwater during rains.",
            "Mixed wet-dry waste ruins recoverable paper fibers and increases virgin resource extraction.",
        ],
        "human_health_considerations": [
            "Unmanaged urban garbage piles harbor disease-carrying flies, mosquitoes, and rodents.",
            "Smoke from open municipal dump fires causes acute and chronic respiratory illness.",
            "Broken glass or hidden hazardous waste in mixed bags injures sanitation collectors.",
        ],
        "waste_lifecycle": [
            "1. Generation at households, shops, and institutions.",
            "2. At-source segregation into local municipal streams (wet, dry, residual, hazardous).",
            "3. Scheduled curbside collection or neighborhood drop-off.",
            "4. Processing via composting/biogas plants, Material Recovery Facilities (MRFs), or sanitary landfilling.",
        ],
        "prevention_methods": [
            "Choose refillable, repairable, and minimally packaged everyday goods.",
            "Meal-plan to cut food waste—the single heaviest component of MSW globally.",
            "Donate usable clothing, books, and furniture rather than tossing them in trash.",
        ],
        "universal_principles": [
            "Keep wet organic scraps separate from clean dry paper, cardboard, and packaging.",
            "Never burn municipal trash in streets or yards.",
            "Check local city rules—bin colors and accepted items vary widely across countries.",
        ],
        "practical_actions": [
            "Set up at least separate containers at home for food scraps, dry recyclables, and residual/hazardous waste.",
            "Rinse food jars and flatten cardboard boxes before collection day.",
            "Keep batteries, e-waste, and medicines completely out of municipal garbage bags.",
        ],
        "safety_notes": [
            "Wrap broken glass or sharp metal lids securely in thick cardboard and label them clearly to protect waste collectors.",
            "Do not place hot ashes, flammable liquids, or lithium batteries in curbside bins.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Cleanly segregated household waste bins separating wet organics, clean dry recyclables, and residual items.",
                "caption": "At-source segregation keeps clean paper and plastics usable for local recycling.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Audit Your Household Bins",
                "instruction": "Look at what you throw out over three days—typically food scraps, packaging, paper, and residual items—and set up matching labeled bins.",
                "image": {
                    "image_url": None,
                    "alt_text": "Household waste audit sorting clean dry items from kitchen organics.",
                    "caption": "Step 1: Set up clearly labeled kitchen separation containers.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Keep Dry Recyclables Clean & Dry",
                "instruction": "Empty liquids and scrape food off jars, cans, and tubs so moisture never spoils cardboard or paper.",
                "image": {
                    "image_url": None,
                    "alt_text": "Drained empty jars and flattened cardboard stacked neatly.",
                    "caption": "Step 2: Empty and dry containers before placing them in dry collection.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Confirm Your City's Collection Rules",
                "instruction": "Consult your local municipality's official waste chart before collection day because bin colors and accepted plastics differ worldwide.",
                "image": {
                    "image_url": None,
                    "alt_text": "Checking local municipal waste sorting chart.",
                    "caption": "Step 3: Match streams to your local municipality or council guidelines.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Isolate Special & Hazardous Streams",
                "instruction": "Keep batteries, electronics, broken CFLs, and expired medicines aside for dedicated take-back kiosks.",
                "image": {
                    "image_url": None,
                    "alt_text": "Dedicated small box holding batteries and electronics separately from MSW.",
                    "caption": "Step 4: Never mix batteries or hazardous items into municipal waste.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/solid-municipal-waste-flow.svg",
                "alt_text": "Four-stage solid municipal waste flow: Prevent Waste, Segregate Cleanly, Recover Resources, and Sanitary Residual.",
                "caption": "SMSI Visual Guide: Solid Municipal Waste Segregation & Recovery (CC BY 4.0).",
                "source_url": "/static/images/diagrams/solid-municipal-waste-flow.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "How Municipal Material Recovery Facilities (MRFs) Sort Everyday Waste",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Cut unnecessary packaging and food spoilage—the fastest way to lower municipal waste tonnage.",
            "reuse": "Repair or donate durable clothing, furniture, books, and tools through community swaps.",
            "repair": "Mend torn textiles, furniture joints, and household tools instead of sending them to residual bins.",
            "recycle": "Deliver clean paper, metal cans, glass, and locally accepted rigid plastics to dry recycling streams.",
            "disposal": "Use sanitary municipal collection for unavoidable non-hazardous residuals; eliminate open burning.",
        },
        "case_studies": [
            {
                "title": "Global Municipal Waste Outlook & Prevention Economics",
                "location": "Global (UNEP & ISWA)",
                "summary": "Analyzes how waste prevention and basic collection/sorting save cities hundreds of billions in health, pollution, and climate costs by 2050.",
                "outcome": "Demonstrates circular MSW systems outperform business-as-usual dumping economically and environmentally.",
                "reference_url": "https://wedocs.unep.org/handle/20.500.11822/44939",
            },
            {
                "title": "European Municipal Recycling & Circularity Tracking",
                "location": "European Union (EEA)",
                "summary": "Tracks member-state progress on separate collection of bio-waste, paper, glass, and metals under EU municipal recycling targets.",
                "outcome": "High source separation drives steady landfill diversion across participating municipalities.",
                "reference_url": "https://www.eea.europa.eu/en/topics/in-depth/waste-and-recycling",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Global municipal solid waste generation was estimated at 2.1 billion tonnes in 2023 and is projected to climb 56% to 3.8 billion tonnes by 2050 without sweeping preventive action.",
                "source_name": "UNEP & ISWA — Global Waste Management Outlook 2024",
                "year": 2024,
                "source_url": "https://wedocs.unep.org/handle/20.500.11822/44939",
            },
            {
                "stat": "In the World Bank's global snapshot, municipal solid waste reached roughly 2.01 billion tonnes annually, with organic waste representing the largest fraction in low- and middle-income cities.",
                "source_name": "World Bank — What a Waste 2.0",
                "year": 2018,
                "source_url": "https://www.worldbank.org/en/publication/what-a-waste",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Municipal workers just mix separated bins back together in the truck anyway.",
                "reality": "Many modern trucks have split compartments or run separate wet/dry days; when residents contaminate bins heavily, facilities are forced to reject loads.",
            },
            {
                "myth": "Sanitary landfills and open dumps are the same thing.",
                "reality": "Open dumps have no liners or leachate protection, whereas engineered sanitary landfills seal waste, capture runoff, and often flare or capture methane.",
            },
        ],
        "faqs": [
            {
                "question": "Why are bin colors different between countries like India, Germany, and Japan?",
                "answer": "Each country and city designs bin colors around its own processing infrastructure—always check your local municipal guide rather than assuming universal colors.",
            },
            {
                "question": "What is a Material Recovery Facility (MRF)?",
                "answer": "A sorting plant that uses conveyor belts, screens, magnets, eddy currents, and optical scanners to separate clean dry recyclables into market-ready bales.",
            },
        ],
        "glossary": [
            {
                "term": "Municipal Solid Waste (MSW)",
                "definition": "Everyday non-industrial solid waste collected from households, commercial shops, offices, and institutions.",
            },
            {
                "term": "Leachate",
                "definition": "Liquid that drains through buried waste, picking up dissolved pollutants and organic acids.",
            },
            {
                "term": "Source Segregation",
                "definition": "Sorting waste at the point where it is generated (home or workplace) before collection.",
            },
        ],
        "official_references": [
            {
                "title": "Global Waste Management Outlook 2024",
                "organization": "UNEP & ISWA",
                "url": "https://wedocs.unep.org/handle/20.500.11822/44939",
            },
            {
                "title": "Solid Waste Management (SWM) Portal",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://swm.cpcb.gov.in/",
            },
            {
                "title": "Waste and Recycling Topics",
                "organization": "European Environment Agency (EEA)",
                "url": "https://www.eea.europa.eu/en/topics/in-depth/waste-and-recycling",
            },
        ],
        "quiz": [
            {
                "question": "Why is separating wet food waste from dry paper/cardboard essential at home?",
                "options": [
                    "Moisture and food grease spoil paper fibers and cause entire recycling batches to be rejected.",
                    "Mixing wet and dry waste helps paper turn into metal.",
                    "It makes garbage trucks heavier so they burn less fuel.",
                ],
                "correct_index": 0,
                "explanation": "Clean, dry separation preserves fiber and plastic quality so Material Recovery Facilities can recover them.",
            },
            {
                "question": "Are household waste bin colors identical in every country?",
                "options": [
                    "Yes, green and blue mean the exact same items in every city worldwide.",
                    "No—bin colors and accepted rules vary significantly by country and local municipality.",
                    "Only Japan uses sorting rules.",
                ],
                "correct_index": 1,
                "explanation": "Sorting categories depend on local infrastructure; always follow official municipal or national guidance.",
            },
            {
                "question": "According to UNEP's 2024 Global Waste Management Outlook, where is global MSW headed by 2050 without urgent action?",
                "options": [
                    "Growing from ~2.1 billion tonnes to roughly 3.8 billion tonnes.",
                    "Dropping automatically to zero.",
                    "Staying below 500 million tonnes.",
                ],
                "correct_index": 0,
                "explanation": "UNEP & ISWA (2024) project global MSW could surge 56% to 3.8 billion tonnes by 2050 unless prevention and circularity scale rapidly.",
            },
        ],
    },
    "biomedical-waste": {
        "slug": "biomedical-waste",
        "title": "Biomedical & Healthcare Waste: Safe Segregation & Infection Control",
        "category": "biomedical-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Understand WHO healthcare waste streams (85% general vs. 15% hazardous), "
            "rigid sharps containment, and why mixing clinical waste with trash endangers communities."
        ),
        "topic_introduction": (
            "Biomedical or healthcare waste arises from hospitals, clinics, diagnostic labs, "
            "vaccination drives, veterinary practices, and home medical care. According to the "
            "World Health Organization (WHO), roughly 85% of total healthcare activity waste is "
            "general non-hazardous waste, while the remaining ~15% is hazardous material that "
            "may be infectious, sharp, toxic, pharmaceutical, or radioactive. Strict separation "
            "right at the point of generation shrinks hazardous volumes and protects patients, "
            "nurses, sanitation workers, and water supplies."
        ),
        "learning_objectives": [
            "Distinguish general healthcare waste (~85%) from the hazardous ~15% biomedical fraction.",
            "Recognize the major biomedical categories: infectious, pathological, sharps, chemical, pharmaceutical, cytotoxic, and radioactive.",
            "Understand why puncture-proof sharps containers and non-incineration alternatives (like autoclaving) protect health.",
            "Apply safe home-care disposal steps for insulin needles, lancets, and expired medicines.",
        ],
        "definition_and_classification": (
            "WHO classifies hazardous healthcare waste into seven distinct sub-streams: "
            "infectious waste (blood/body-fluid dressings, lab cultures), pathological waste "
            "(tissues), sharps (needles, scalpels, blades), chemical waste (disinfectants, "
            "mercury thermometers), pharmaceutical waste (expired vaccines/drugs), cytotoxic "
            "chemotherapy waste, and radioactive diagnostic/therapeutic waste."
        ),
        "sources_and_causes": [
            "Hospitals, surgical wards, dental clinics, blood banks, and pathology labs.",
            "Vaccination campaigns and community health outposts.",
            "Home healthcare (insulin pens, lancets, home dialysis, wound dressings).",
        ],
        "environmental_impacts": [
            "Low-temperature or open burning of chlorinated medical plastics emits dioxins and furans.",
            "Untreated liquid chemicals and pharmaceuticals contaminate rivers and harm aquatic organisms.",
            "Dumping untreated infectious waste creates pathogen runoff near human settlements.",
        ],
        "human_health_considerations": [
            "Improperly discarded needles and syringes risk needle-stick transmission of Hepatitis B, Hepatitis C, and HIV to healthcare staff and waste pickers.",
            "Scavenging or illegal resale of unmutilated syringes spreads severe bloodborne infections.",
            "Toxic smoke from uncontrolled medical waste incineration harms surrounding neighborhoods.",
        ],
        "waste_lifecycle": [
            "1. Generation at bedside, lab bench, or home-care setting.",
            "2. Immediate point-of-generation segregation into color-coded bags and rigid sharps boxes (following national rules).",
            "3. Secure on-site storage and barcoded/manifested transport.",
            "4. Certified treatment (steam autoclaving, microwaving, chemical disinfection, or high-temperature controlled incineration with flue-gas cleaning).",
        ],
        "prevention_methods": [
            "Strict point-of-generation sorting so non-infectious paper/cardboard never enters red/yellow biohazard bags.",
            "Safe purchasing and stock rotation to reduce expired pharmaceuticals.",
            "Phasing out mercury thermometers and blood-pressure cuffs in favor of digital equivalents.",
        ],
        "universal_principles": [
            "Never mix used needles, lancets, or blood-soaked dressings into general household trash.",
            "Never recap, bend, or break used hypodermic needles by hand.",
            "Follow exact national biomedical color codes (such as India's CPCB rules or local health agency rules).",
        ],
        "practical_actions": [
            "For home diabetics or injectable users, store used needles in a rigid, puncture-resistant sealed container approved locally.",
            "Return expired or unused medicines to pharmacy take-back kiosks rather than flushing them.",
            "Verify that clinics and labs work with licensed Common Bio-Medical Waste Treatment Facilities (CBWTFs).",
        ],
        "safety_notes": [
            "Never handle loose medical sharps with bare hands or compress bags containing clinical waste.",
            "Do not open-burn used bandages, syringes, or PVC IV tubing.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Rigid puncture-proof sharps disposal container kept securely closed next to labeled clinic sorting bins.",
                "caption": "Rigid puncture-resistant boxes isolate needles and blades at the point of use.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Separate Non-Hazardous Packaging Immediately",
                "instruction": "Keep clean outer cardboard boxes, clean paper, and uninfected wrappers in general waste so hazardous treatment capacity is not wasted.",
                "image": {
                    "image_url": None,
                    "alt_text": "Clean cardboard medicine packaging separated from clinical waste.",
                    "caption": "Step 1: Keep clean uncontaminated packaging in general streams.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Drop Sharps Directly Into Rigid Containers",
                "instruction": "Place used needles, lancets, and blades straight into a puncture-resistant box without recapping or bending by hand.",
                "image": {
                    "image_url": None,
                    "alt_text": "Dropping a used lancet directly into a rigid sharps container.",
                    "caption": "Step 2: Seal sharps in rigid boxes at three-quarters full—never overfill.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Follow Local Healthcare Segregation Codes",
                "instruction": "Use your country's official healthcare color bags (for example India's Yellow/Red/White/Blue system under CPCB Bio-Medical Waste Rules).",
                "image": {
                    "image_url": None,
                    "alt_text": "Color-coded healthcare waste containers arranged cleanly.",
                    "caption": "Step 3: Color coding depends on national health and pollution regulations.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Route to Certified Treatment or Pharmacy Take-Back",
                "instruction": "Clinics hand off via licensed treatment facilities; home users use pharmacy drug take-back or municipal home-sharps programs.",
                "image": {
                    "image_url": None,
                    "alt_text": "Authorized biomedical waste transport and pharmacy return drop box.",
                    "caption": "Step 4: Ensure autoclaving, controlled treatment, or safe pharmacy return.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/biomedical-waste-safety.svg",
                "alt_text": "Biomedical waste segregation diagram splitting 85% general waste from infectious/sharps, pharmaceutical/chemical, and certified treatment.",
                "caption": "SMSI Visual Guide: Biomedical Waste Segregation & Treatment (CC BY 4.0).",
                "source_url": "/static/images/diagrams/biomedical-waste-safety.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Healthcare Waste Segregation: Protecting Staff, Waste Handlers & Communities",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Avoid unnecessary injections and single-use kits where oral/reusable alternatives are clinically safe; rotate pharmacy stock.",
            "reuse": "Sterilize durable surgical stainless steel instruments cleanly in medical autoclaves rather than relying solely on single-use tools.",
            "repair": "Service medical devices, centrifuges, and diagnostic equipment rather than discarding whole units.",
            "recycle": "Recycle only strictly uncontaminated outer packaging or properly disinfected/autoclaved approved plastic streams where national rules allow.",
            "disposal": "Treat infectious waste via steam autoclaving or compliant licensed facilities; never dump or open-burn.",
        },
        "case_studies": [
            {
                "title": "Bio-Medical Waste Management Rules & Barcode Tracking",
                "location": "India (CPCB)",
                "summary": "Mandates four distinct color-coded streams (Yellow, Red, White translucent puncture-proof sharps, Blue glassware) plus barcode tracking to Common Treatment Facilities.",
                "outcome": "Improves accountability from hospital generation through certified treatment.",
                "reference_url": "https://cpcb.gov.in/bio-medical-waste-rules",
            },
            {
                "title": "WHO Safe Management of Wastes from Health-Care Activities",
                "location": "Global (WHO)",
                "summary": "Guides low- and middle-income clinics to install steam autoclaves and replace mercury thermometers and unsafe drum burners.",
                "outcome": "Cuts needle-stick risks and eliminates dioxin smoke around rural clinics.",
                "reference_url": "https://www.who.int/news-room/fact-sheets/detail/health-care-waste",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Of the total waste generated by health-care activities, about 85% is general, non-hazardous waste and approximately 15% is hazardous material that may be infectious, chemical, or radioactive.",
                "source_name": "World Health Organization (WHO) — Health-Care Waste Fact Sheet",
                "year": 2024,
                "source_url": "https://www.who.int/news-room/fact-sheets/detail/health-care-waste",
            },
            {
                "stat": "Open burning and low-temperature incineration of healthcare waste generate toxic dioxins, furans, and particulate air pollutants.",
                "source_name": "World Health Organization (WHO) — Health-Care Waste Fact Sheet",
                "year": 2024,
                "source_url": "https://www.who.int/news-room/fact-sheets/detail/health-care-waste",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Every item inside a hospital room is infectious biohazard waste.",
                "reality": "Roughly 85% of hospital waste (uncontaminated packaging, administrative paper, clean kitchen waste) is non-hazardous when segregated cleanly at the point of use.",
            },
            {
                "myth": "Burning medical waste in an open drum sterilizes it safely.",
                "reality": "Open or low-temperature burning fails to sterilize all pathogens and creates dangerous toxic dioxin smoke.",
            },
        ],
        "faqs": [
            {
                "question": "How should I dispose of home insulin needles or blood-sugar lancets?",
                "answer": "Place them immediately into an approved rigid sharps container (or heavy-duty puncture-proof bottle if advised locally) and check your local pharmacy, clinic, or municipal household-sharps drop-off program.",
            },
            {
                "question": "Why does WHO favor autoclaves over small basic incinerators?",
                "answer": "Steam autoclaving sterilizes infectious waste using heat and pressure without releasing toxic dioxin emissions from burning chlorinated plastics.",
            },
        ],
        "glossary": [
            {
                "term": "Sharps Waste",
                "definition": "Needles, syringes, scalpels, lancets, infusion sets, and broken glass capable of causing punctures or cuts.",
            },
            {
                "term": "Autoclaving",
                "definition": "High-pressure saturated steam sterilization used to render infectious waste safe prior to shredding or disposal.",
            },
            {
                "term": "Cytotoxic Waste",
                "definition": "Hazardous waste containing substances with cell-killing or genotoxic properties (such as leftover chemotherapy drugs).",
            },
        ],
        "official_references": [
            {
                "title": "Health-Care Waste Fact Sheet",
                "organization": "World Health Organization (WHO)",
                "url": "https://www.who.int/news-room/fact-sheets/detail/health-care-waste",
            },
            {
                "title": "Bio-Medical Waste Management Rules",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://cpcb.gov.in/bio-medical-waste-rules",
            },
        ],
        "quiz": [
            {
                "question": "Approximately what share of total waste generated by healthcare activities is hazardous (infectious, chemical, or radioactive) according to WHO?",
                "options": ["About 15%", "About 95%", "0%"],
                "correct_index": 0,
                "explanation": "WHO reports roughly 85% is general non-hazardous waste and around 15% is hazardous.",
            },
            {
                "question": "Why should clean cardboard packaging never be tossed into infectious biohazard bags?",
                "options": [
                    "Mixing clean waste with infectious waste turns non-hazardous material into costly, regulated biohazard waste.",
                    "Cardboard puts out hospital autoclaves.",
                    "Cardboard dissolves needles.",
                ],
                "correct_index": 0,
                "explanation": "Point-of-generation separation keeps hazardous waste volumes small and manageable.",
            },
            {
                "question": "What is the critical safety rule for used hypodermic needles?",
                "options": [
                    "Drop them directly into a rigid, puncture-proof container without bending or recapping by hand.",
                    "Wrap them loosely in tissue paper inside kitchen garbage.",
                    "Burn them in a backyard fire.",
                ],
                "correct_index": 0,
                "explanation": "Direct rigid containment prevents accidental needle-stick injuries and bloodborne pathogen transmission.",
            },
        ],
    },
    "construction-demolition-waste": {
        "slug": "construction-demolition-waste",
        "title": "Construction & Demolition (C&D) Waste: Deconstruction & Aggregate Reuse",
        "category": "construction-demolition-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Recover concrete, brick, steel, asphalt, and clean timber while safely "
            "abating hazardous asbestos and lead paint before demolition."
        ),
        "topic_introduction": (
            "Construction and Demolition (C&D) waste is generated when buildings, roads, "
            "bridges, and utilities are constructed, renovated, or demolished. Globally, C&D "
            "debris accounts for a massive weight share of solid waste—often outweighing "
            "ordinary household trash—yet consists largely of heavy mineral materials "
            "(concrete, masonry, asphalt) and valuable metals (rebar, copper wiring) that "
            "can replace newly quarried stone and virgin ore when separated cleanly."
        ),
        "learning_objectives": [
            "Identify major C&D debris materials: concrete, brick, asphalt, steel, wood, and drywall.",
            "Explain why pre-demolition hazardous audits (asbestos, lead paint, PCBs) must precede crushing.",
            "Distinguish selective deconstruction from destructive wrecking-ball demolition.",
            "Understand how recycled concrete aggregate (RCA) lowers quarrying and illegal dumping.",
        ],
        "definition_and_classification": (
            "C&D debris consists of inert mineral rubble (concrete, bricks, tiles, excavated "
            "soil), recyclable metals and clean untreated timber, reusable architectural "
            "fixtures (doors, windows, plumbing), and regulated hazardous demolition materials "
            "(asbestos insulation/roofing, lead-based paint, mercury thermostats, PCB light ballasts)."
        ),
        "sources_and_causes": [
            "Full building demolitions (accounting for the vast majority of C&D tonnage).",
            "Highway, bridge, and pavement resurfacing projects.",
            "Home remodeling, drywall offcuts, packaging pallets, and concrete over-orders.",
        ],
        "environmental_impacts": [
            "Illegal dumping of rubble blocks wetlands, riverbanks, and drainage channels.",
            "Quarrying fresh sand, gravel, and limestone scars landscapes and consumes heavy energy.",
            "Landfilling gypsum drywall under wet anaerobic conditions can release hydrogen sulfide gas.",
        ],
        "human_health_considerations": [
            "Uncontrolled demolition of older buildings releases airborne asbestos fibers and lead dust causing severe lung and neurological disease.",
            "Silica dust from concrete crushing requires water suppression and respirators for workers.",
        ],
        "waste_lifecycle": [
            "1. Pre-renovation / pre-demolition hazardous materials survey and licensed abatement.",
            "2. Selective soft-stripping of reusable doors, windows, lighting, and copper wiring.",
            "3. On-site or regional sorting of clean concrete/brick, metals, clean timber, and gypsum.",
            "4. Crushing concrete into road base / non-structural fill and smelting scrap metals.",
        ],
        "prevention_methods": [
            "Adapt and retrofit existing buildings instead of demolishing structurally sound structures.",
            "Design modular buildings with bolted joints rather than permanent adhesives so components disassemble cleanly.",
            "Order accurate material quantities and donate surplus unused tiles/lumber.",
        ],
        "universal_principles": [
            "Always screen for asbestos, lead paint, and PCB lighting before tearing down older buildings.",
            "Deconstruction preserves intact value (timber beams, fixtures, doors) far better than bulldozing.",
            "Never dump construction rubble into rivers, drains, or open roadside plots.",
        ],
        "practical_actions": [
            "For home renovations, keep clean untreated wood, scrap metal, and broken concrete separate from mixed trash.",
            "Donate intact cabinetry, doors, tiles, and lighting to architectural salvage hubs.",
            "Hire licensed contractors who document lawful C&D recycling or disposal.",
        ],
        "safety_notes": [
            "Never sand, drill, or crush suspected asbestos cement sheets or insulation without certified testing and abatement.",
            "Use dust suppression, eye protection, and particulate masks around concrete cutting.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Segregated construction site skips separating clean concrete rubble, scrap rebar metal, and untreated wood.",
                "caption": "On-site skip separation turns heavy rubble into reusable aggregate and smeltable steel.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Conduct a Hazardous Materials Survey First",
                "instruction": "Before remodeling or demolishing older structures, test for asbestos, lead paint, mercury switches, and PCB ballasts using licensed inspectors.",
                "image": {
                    "image_url": None,
                    "alt_text": "Building safety inspector checking pre-renovation materials.",
                    "caption": "Step 1: Abate asbestos and hazardous fixtures before structural work begins.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Soft-Strip Reusable Fixtures",
                "instruction": "Carefully remove intact doors, cabinets, sinks, hardware, and lighting fixtures for reuse or architectural salvage donation.",
                "image": {
                    "image_url": None,
                    "alt_text": "Salvaged wooden doors and fixtures stacked cleanly for reuse.",
                    "caption": "Step 2: Salvage intact building components before demolition.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Separate Inert Masonry, Steel & Clean Wood",
                "instruction": "Keep concrete/brick rubble free of plastic, drywall, and trash so crushers can process clean aggregate; separate steel rebar for smelting.",
                "image": {
                    "image_url": None,
                    "alt_text": "Clean concrete chunks separated from steel rebar and wood.",
                    "caption": "Step 3: Clean stream separation enables aggregate crushing and metal recycling.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Reuse Crushed Aggregate & Verify Hauler Records",
                "instruction": "Supply crushed concrete for road sub-bases or paving blocks and confirm all remaining debris goes to authorized C&D facilities.",
                "image": {
                    "image_url": None,
                    "alt_text": "Recycled concrete aggregate ready for road sub-base construction.",
                    "caption": "Step 4: Recycled aggregate replaces freshly quarried rock.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/construction-demolition-recovery.svg",
                "alt_text": "C&D waste flow diagram showing Hazard Audit, Deconstruct, Process Streams, and Circular Reuse.",
                "caption": "SMSI Visual Guide: Construction & Demolition Circular Recovery (CC BY 4.0).",
                "source_url": "/static/images/diagrams/construction-demolition-recovery.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Selective Deconstruction vs. Demolition: Turning Rubble Into New Roads",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Preserve and renovate existing buildings rather than tearing them down; order modular prefabricated dimensions to minimize offcuts.",
            "reuse": "Salvage intact bricks, timber beams, doors, windows, and plumbing fixtures for architectural reuse.",
            "repair": "Refinish wooden flooring, masonry facades, and metal frames in place instead of replacing them.",
            "recycle": "Crush clean concrete and asphalt into aggregate sub-base; smelt steel rebar, copper pipes, and aluminum window frames.",
            "disposal": "Deliver hazardous asbestos/lead debris and contaminated mixed waste exclusively to licensed disposal facilities.",
        },
        "case_studies": [
            {
                "title": "US Sustainable Management of C&D Materials Benchmarks",
                "location": "United States (US EPA)",
                "summary": "Tracks national C&D generation across buildings, roads, and bridges—showing demolition generates over 90% of C&D debris while aggregate/asphalt markets absorb ~76%.",
                "outcome": "Provides empirical data supporting deconstruction and recycled concrete aggregate standards.",
                "reference_url": "https://www.epa.gov/smm/sustainable-management-construction-and-demolition-materials",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "The United States generated an estimated 600 million tons of C&D debris in 2018—more than twice the generation of municipal solid waste—with demolition accounting for over 90% of the total.",
                "source_name": "US EPA — Advancing Sustainable Materials Management: 2018 Fact Sheet",
                "year": 2020,
                "source_url": "https://www.epa.gov/smm/sustainable-management-construction-and-demolition-materials",
            },
            {
                "stat": "Roughly 455 million tons (~76%) of US C&D debris in 2018 went to next-use markets (such as aggregate and asphalt products), while ~145 million tons (24%) were landfilled.",
                "source_name": "US EPA — Advancing Sustainable Materials Management: 2018 Fact Sheet",
                "year": 2020,
                "source_url": "https://www.epa.gov/smm/sustainable-management-construction-and-demolition-materials",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Broken concrete and bricks are useless rock that can only be dumped in pits.",
                "reality": "Clean crushed concrete and masonry make high-performing road sub-base, drainage aggregate, and non-structural precast blocks.",
            },
            {
                "myth": "Only painted wood is risky; crushing old building plaster is always harmless.",
                "reality": "Older buildings built before strict bans may contain asbestos in wallboard, ceiling tiles, pipe insulation, or roofing sheets—always inspect first.",
            },
        ],
        "faqs": [
            {
                "question": "What is the difference between demolition and deconstruction?",
                "answer": "Demolition knocks down a structure quickly into mixed rubble, while deconstruction systematically disassembles buildings so doors, beams, bricks, and metals stay intact for high-value reuse.",
            },
            {
                "question": "Can painted or chemically treated wood go into garden compost?",
                "answer": "No! Treated or painted timber can contain arsenic, copper, chromium, or lead pigments—only clean, untreated wood is safe for mulching or composting.",
            },
        ],
        "glossary": [
            {
                "term": "Deconstruction",
                "definition": "Careful piece-by-piece dismantling of a building to maximize reuse and recycling of materials.",
            },
            {
                "term": "Recycled Concrete Aggregate (RCA)",
                "definition": "Crushed, screened concrete rubble reused in road bases, backfill, and new concrete mixes.",
            },
        ],
        "official_references": [
            {
                "title": "Sustainable Management of Construction and Demolition Materials",
                "organization": "U.S. Environmental Protection Agency (US EPA)",
                "url": "https://www.epa.gov/smm/sustainable-management-construction-and-demolition-materials",
            },
            {
                "title": "Waste and Recycling Hub",
                "organization": "European Environment Agency (EEA)",
                "url": "https://www.eea.europa.eu/en/topics/in-depth/waste-and-recycling",
            },
        ],
        "quiz": [
            {
                "question": "What must happen BEFORE tearing down or remodeling an older building?",
                "options": [
                    "Survey and safely abate hazardous materials such as asbestos, lead paint, and PCB ballasts.",
                    "Crush all walls first and sort dust afterwards.",
                    "Dump wet gypsum drywall into riverbeds.",
                ],
                "correct_index": 0,
                "explanation": "Pre-demolition hazard abatement prevents toxic asbestos fibers and lead dust from spreading into air and recycled rubble.",
            },
            {
                "question": "In the US EPA 2018 benchmark report, what percentage of C&D debris came from demolition rather than new construction?",
                "options": ["Under 10%", "Over 90%", "Exactly 50%"],
                "correct_index": 1,
                "explanation": "Demolition projects generated over 90% of C&D debris, showing why building preservation and deconstruction matter.",
            },
            {
                "question": "Why should painted or chemically treated lumber never go into clean garden mulch?",
                "options": [
                    "Wood preservatives and older paints can leach arsenic, copper, or lead into soil.",
                    "Painted wood grows too quickly.",
                    "It attracts concrete aggregate.",
                ],
                "correct_index": 0,
                "explanation": "Only clean, untreated wood is suitable for mulching or composting.",
            },
        ],
    },
    "agricultural-waste": {
        "slug": "agricultural-waste",
        "title": "Agricultural Waste: Soil Carbon, Biogas & Pesticide Container Safety",
        "category": "agricultural-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Transform crop residues and farm organics into soil cover or biogas instead "
            "of open stubble burning, while isolating agricultural plastic films and chemical jugs."
        ),
        "topic_introduction": (
            "Agricultural waste encompasses crop residues (straw, husks, stalks, orchard "
            "prunings), livestock manure, spoiled post-harvest produce, and non-organic "
            "farm inputs such as plastic mulch films, drip tubing, and empty pesticide "
            "containers. Worldwide, agricultural waste volumes far exceed municipal household "
            "trash. When straw is burned in open fields, severe smog and black carbon spread "
            "across entire regions; when managed wisely, farm biomass restores soil fertility "
            "and generates clean biogas energy."
        ),
        "learning_objectives": [
            "Explain why open-field crop residue burning harms air quality and strips soil organic matter.",
            "Compare in-situ mulching, farm co-composting, and anaerobic biogas digestion.",
            "Separate clean organic residues from agricultural plastic mulch and pesticide containers.",
            "Follow safe triple-rinsing and puncture rules (never reusing chemical jugs for water/food).",
        ],
        "definition_and_classification": (
            "Agricultural waste falls into two sharply different groups: (1) biodegradable "
            "biomass (crop straw, husks, manure, food-processing hulls) and (2) synthetic or "
            "hazardous agro-inputs (plastic greenhouse/mulch films, veterinary sharps, and "
            "empty pesticide/fertilizer containers)."
        ),
        "sources_and_causes": [
            "Tight harvest windows pushing farmers toward rapid field clearing by burning.",
            "Concentrated livestock manures causing nutrient runoff when stored unlined.",
            "Post-harvest spoilage due to insufficient cold storage or transport delays.",
            "Single-season plastic mulch sheets and chemical packaging.",
        ],
        "environmental_impacts": [
            "Open stubble burning emits PM2.5 particulate smoke, carbon monoxide, black carbon, and destroys soil microbes.",
            "Unmanaged manure runoff triggers nitrogen/phosphorus algal blooms and kills river fish.",
            "Shredded agricultural mulch plastics persist permanently inside topsoil.",
        ],
        "human_health_considerations": [
            "Seasonal crop-burning smoke causes severe asthma attacks, heart stress, and poor visibility across rural and urban regions.",
            "Reusing empty pesticide jugs for drinking water, milk, or grain causes acute and fatal poisonings.",
        ],
        "waste_lifecycle": [
            "1. Crop harvest and livestock production.",
            "2. Retention of balanced residue on soil for erosion protection + collection of surplus straw/manure.",
            "3. Processing via mechanical mulching/Happy Seeder planting, co-composting, or anaerobic biogas digesters.",
            "4. Triple-rinsing (back into spray tank) and certified return of empty chemical containers.",
        ],
        "prevention_methods": [
            "Use direct-seeding machinery (such as zero-till seeders) that sows the next crop right through retained straw mulch.",
            "Improve on-farm cold storage, drying, and transport links to cut post-harvest loss.",
            "Adopt precision integrated pest management (IPM) to cut chemical inputs and plastic jug waste.",
        ],
        "universal_principles": [
            "Never burn crop residues in open fields when mulching, composting, or bio-energy pathways exist.",
            "Never reuse empty pesticide or herbicide containers for household water or food.",
            "Keep clean plant biomass strictly separated from farm plastics and agro-chemicals.",
        ],
        "practical_actions": [
            "Shred and incorporate surplus crop straw as moisture-holding surface mulch or mix with manure for farm compost.",
            "Feed suitable livestock manures and wet organic residues into sealed biogas digesters where feasible.",
            "Retrieve plastic mulch sheets before tilling so plastics are not plowed into soil.",
        ],
        "safety_notes": [
            "Always wear protective gloves and goggles when triple-rinsing empty pesticide containers, pouring rinse water directly into the spray tank (never into streams).",
            "Puncture empty triple-rinsed agro-chemical jugs so they can never be reused for drinking water.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Crop straw incorporated as protective soil mulch alongside a clean agricultural field.",
                "caption": "Retaining straw mulch protects topsoil from erosion and avoids toxic smoke.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Separate Clean Biomass From Farm Plastics",
                "instruction": "Remove drip-irrigation lines, twine, and mulch films before collecting or chopping crop stalks.",
                "image": {
                    "image_url": None,
                    "alt_text": "Clearing plastic twine and film away from crop residues.",
                    "caption": "Step 1: Keep farm plastics out of soil mulch and compost.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Retain Protective Soil Mulch or Co-Compost",
                "instruction": "Leave sufficient residue to protect soil moisture and carbon, or stack excess carbon-rich straw with nitrogen-rich manure for rapid farm composting.",
                "image": {
                    "image_url": None,
                    "alt_text": "Farm compost windrow layering dry straw with livestock manure.",
                    "caption": "Step 2: Co-composting straw and manure builds nutrient-rich organic fertilizer.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Use Anaerobic Digesters for Wet Manure",
                "instruction": "Feed slurries and wet farm organics into enclosed biogas digesters to capture clean methane fuel and produce pathogen-reduced digestate fertilizer.",
                "image": {
                    "image_url": None,
                    "alt_text": "Enclosed agricultural anaerobic biogas digester.",
                    "caption": "Step 3: Biogas digesters capture clean energy while preventing runoff.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Triple-Rinse & Isolate Chemical Containers",
                "instruction": "Immediately after spraying, rinse empty pesticide jugs three times into the sprayer tank, puncture them to block reuse, and return via local agro-container collection.",
                "image": {
                    "image_url": None,
                    "alt_text": "Triple-rinsed and punctured empty pesticide container awaiting certified return.",
                    "caption": "Step 4: Never reuse chemical jugs—return through licensed collection.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/agricultural-waste-cycle.svg",
                "alt_text": "Agricultural waste flow showing Crop Residues, Soil & Compost, Biogas & Bio-Value, and Safe Agro-Chemical container handling.",
                "caption": "SMSI Visual Guide: Agricultural Waste Valorization & Safety (CC BY 4.0).",
                "source_url": "/static/images/diagrams/agricultural-waste-cycle.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Turning Crop Residues & Manure into Soil Health and Clean Biogas",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Cut post-harvest spoilage with proper drying/storage and adopt precision farming to limit excess fertilizer and packaging.",
            "reuse": "Use surplus clean crop stalks as livestock bedding, mushroom substrate, or protective orchard mulch.",
            "repair": "Maintain irrigation drip pipes, storage silos, and farm tarps to extend multi-season use.",
            "recycle": "Convert surplus farm biomass via aerobic co-composting or anaerobic biogas digestion; recycle clean HDPE drip lines where facilities exist.",
            "disposal": "Deliver triple-rinsed, punctured pesticide containers and veterinary sharps strictly to certified hazardous or agricultural take-back depots.",
        },
        "case_studies": [
            {
                "title": "AgSTAR Livestock Manure & Agricultural Biogas Recovery",
                "location": "United States (US EPA)",
                "summary": "Supports farms installing anaerobic digesters that capture methane from livestock manure and organic crop/food waste.",
                "outcome": "Cuts greenhouse gas emissions and water pollution while producing renewable electricity/heat and organic bedding.",
                "reference_url": "https://www.epa.gov/agstar",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Global agricultural waste generation is estimated at more than 4.5 times the volume of municipal solid waste worldwide, largely organic and closely tied to farming regions.",
                "source_name": "World Bank — What a Waste 2.0",
                "year": 2018,
                "source_url": "https://www.worldbank.org/en/publication/what-a-waste",
            },
            {
                "stat": "Global food loss and waste account for 8% to 10% of total global greenhouse gas emissions, driving unnecessary pressure across agricultural land and water.",
                "source_name": "UNEP — Food Waste Index Report 2024",
                "year": 2024,
                "source_url": "https://www.unep.org/resources/publication/food-waste-index-report-2024",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Burning crop stubble adds quick beneficial ash fertilizer to soil.",
                "reality": "Open burning actually kills beneficial topsoil microbes, burns away organic carbon and nitrogen, and creates severe regional air pollution.",
            },
            {
                "myth": "Washing an empty pesticide bottle with soap makes it safe to hold drinking water.",
                "reality": "Plastic absorbs lipophilic pesticides that continue leaching; pesticide containers must NEVER hold food or water.",
            },
        ],
        "faqs": [
            {
                "question": "Should all crop residue always be removed from fields for biofuels?",
                "answer": "No—soil scientists recommend leaving enough crop residue on the field to maintain soil organic carbon and prevent wind/water erosion, harvesting only true surplus.",
            },
            {
                "question": "What is biogas digestate?",
                "answer": "The nutrient-rich liquid and fiber remaining after anaerobic digestion, which can be safely applied back to fields as fertilizer after proper handling.",
            },
        ],
        "glossary": [
            {
                "term": "Anaerobic Digestion",
                "definition": "Sealed oxygen-free microbial breakdown of manure and crop waste producing methane-rich biogas and nutrient digestate.",
            },
            {
                "term": "In-Situ Mulching",
                "definition": "Leaving chopped crop residues directly on the soil surface to hold moisture, suppress weeds, and build organic matter.",
            },
        ],
        "official_references": [
            {
                "title": "What a Waste 2.0: Global Waste Snapshot",
                "organization": "World Bank",
                "url": "https://www.worldbank.org/en/publication/what-a-waste",
            },
            {
                "title": "AgSTAR Biogas Recovery Program",
                "organization": "U.S. Environmental Protection Agency (US EPA)",
                "url": "https://www.epa.gov/agstar",
            },
        ],
        "quiz": [
            {
                "question": "Why is open-field crop residue burning harmful compared to mulching or composting?",
                "options": [
                    "It destroys soil carbon/microbes and generates toxic PM2.5 smoke and black carbon.",
                    "It cools down global climate automatically.",
                    "It turns plastic mulch into organic fertilizer.",
                ],
                "correct_index": 0,
                "explanation": "Retaining or composting straw enriches living soil, whereas burning destroys organic matter and causes severe smog.",
            },
            {
                "question": "What should NEVER happen to an empty pesticide container?",
                "options": [
                    "Triple-rinsing it back into the spray tank immediately after use.",
                    "Reusing it to store household drinking water, milk, or cooking oil.",
                    "Returning it through an authorized agricultural container drop-off.",
                ],
                "correct_index": 1,
                "explanation": "Plastic pesticide containers retain toxic chemical residues and must never be reused for food or water.",
            },
            {
                "question": "How does anaerobic biogas digestion help farms manage wet manure and food residues?",
                "options": [
                    "It traps methane cleanly for cooking/electricity while cutting odor and waterway runoff.",
                    "It dumps raw manure straight into rivers.",
                    "It converts soil into concrete.",
                ],
                "correct_index": 0,
                "explanation": "Biogas digesters turn methane emissions into clean fuel and produce valuable organic digestate.",
            },
        ],
    },
    "battery-waste": {
        "slug": "battery-waste",
        "title": "Battery Waste Management: Chemistry, Fire Prevention & Metal Recovery",
        "category": "battery-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Distinguish lithium-ion, lead-acid, button-cell, and alkaline batteries, "
            "prevent thermal runaway fires by insulating terminals, and support closed-loop recovery."
        ),
        "topic_introduction": (
            "Batteries power everything from hearing aids, watches, and smartphones to power "
            "tools, solar inverters, and electric vehicles. Because batteries pack concentrated "
            "chemical energy alongside heavy metals (lead, cadmium, mercury in older cells) "
            "and reactive electrolytes (lithium salts), tossing them into household garbage "
            "or curbside recycling risks violent garbage-truck fires and soil/water pollution. "
            "Safe collection unlocks closed-loop recovery of lithium, cobalt, nickel, copper, and lead."
        ),
        "learning_objectives": [
            "Identify major household and vehicle battery chemistries (Li-ion, Lead-Acid, NiMH, Alkaline, Coin Cells).",
            "Explain why taping battery terminals prevents short-circuit sparks during storage and transport.",
            "Recognize warning signs of failing lithium-ion packs (swelling, heat, hissing, odor).",
            "Understand modern EPR targets driving lithium, cobalt, nickel, and lead recovery.",
        ],
        "definition_and_classification": (
            "Waste batteries are classified globally by chemistry and use: portable dry cells "
            "(alkaline, zinc-carbon, NiMH, button cells, lithium primary/ion packs), light "
            "transport batteries (e-bikes/e-scooters), automotive/SLI lead-acid batteries, and "
            "industrial/EV traction battery packs."
        ),
        "sources_and_causes": [
            "Worn consumer electronics, toys, remotes, vapes, power banks, and cordless tools.",
            "Lead-acid backup inverters and vehicle starter batteries.",
            "Growth of electric mobility and non-removable embedded batteries in disposable gadgets.",
        ],
        "environmental_impacts": [
            "Informal lead-acid battery breaking contaminates entire neighborhoods with neurotoxic lead dust.",
            "Landfill compaction crushes lithium batteries, igniting stubborn multi-day landfill fires.",
            "Unrecovered cobalt, nickel, and lithium forces carbon-heavy primary mineral extraction.",
        ],
        "human_health_considerations": [
            "Lead exposure causes irreversible cognitive harm in children and kidney/cardiovascular harm in adults.",
            "Swallowed lithium coin batteries cause fatal internal chemical burns in young children within hours—keep out of reach.",
            "Lithium battery fires emit toxic hydrogen fluoride gas and intense thermal jets.",
        ],
        "waste_lifecycle": [
            "1. Critical mineral refining and cell assembly.",
            "2. Consumer use (single-use primary or multi-cycle rechargeable).",
            "3. Safe removal, terminal taping, and cool dry storage.",
            "4. Collection via retail kiosks, producer EPR take-back, or municipal depots.",
            "5. Controlled mechanical shredding ('black mass') and pyrometallurgical/hydrometallurgical metal refining.",
        ],
        "prevention_methods": [
            "Use rechargeable NiMH cells instead of disposable alkaline batteries for high-drain remotes, toys, and flashlights.",
            "Avoid single-use disposable electronic items (like disposable vapes/greeting cards) that trap lithium cells inside plastic trash.",
            "Buy devices whose batteries can be safely replaced when worn.",
        ],
        "universal_principles": [
            "NEVER throw lithium-ion, rechargeable, button-cell, or vehicle batteries into regular trash or household recycling bins.",
            "Tape exposed battery contacts with non-conductive tape before dropping them off.",
            "Keep coin/button batteries locked out of reach of children and pets.",
        ],
        "practical_actions": [
            "Keep a clearly labeled, non-metal collection jar/box in a cool dry spot for spent household batteries.",
            "Tape the terminals of lithium, 9V, and button cells cleanly before taking them to a battery drop-off bin.",
            "Return old car/UPS lead-acid batteries directly to authorized battery dealers for closed-loop exchange.",
        ],
        "safety_notes": [
            "Never puncture, crush, or throw a swollen/bulging lithium battery in trash; store outside away from combustibles in sand or kitty litter and contact local hazmat services.",
            "Never pour water on a large lithium fire if advised against by local fire guidance—evacuate and call emergency services.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Used 9V and lithium batteries with insulating tape placed across their metal terminals.",
                "caption": "Insulating battery contacts prevents short-circuit sparks inside collection boxes.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Identify the Battery Type",
                "instruction": "Read the label on the battery (Lithium-ion / Li-ion, NiMH, Lead-Acid / Pb, Alkaline, Coin Cell) and handle swollen packs separately.",
                "image": {
                    "image_url": None,
                    "alt_text": "Reading battery chemistry markings on a rechargeable pack and coin cell.",
                    "caption": "Step 1: Check chemistry labels so high-risk cells are properly insulated.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Tape Exposed Terminals",
                "instruction": "Stick clear packing tape or electrical tape across metal contacts on 9V, button, and lithium batteries (do not wrap tightly around vents on damaged cells).",
                "image": {
                    "image_url": None,
                    "alt_text": "Placing non-conductive tape over 9V battery terminals.",
                    "caption": "Step 2: Prevent metal-to-metal contact between stored batteries.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Store in a Non-Metal, Cool Container",
                "instruction": "Place taped spent batteries inside a rigid plastic or cardboard container away from heat, sun, moisture, and young children.",
                "image": {
                    "image_url": None,
                    "alt_text": "Plastic battery collection jar stored safely on a high shelf.",
                    "caption": "Step 3: Keep spent batteries cool, dry, and away from kids.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Deliver to Authorized Take-Back Channels",
                "instruction": "Use retail battery collection boxes, municipal hazardous waste depots, or authorized vehicle-battery dealers.",
                "image": {
                    "image_url": None,
                    "alt_text": "Depositing taped household batteries at a retail battery recycling drop box.",
                    "caption": "Step 4: Route batteries exclusively to certified collection points.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/battery-waste-safety.svg",
                "alt_text": "Four-stage battery waste safety diagram covering Chemistry Check, Fire Prevention with taped terminals, Take-Back Drop, and Black Mass mineral recovery.",
                "caption": "SMSI Visual Guide: Battery Waste Safety & Metal Recovery (CC BY 4.0).",
                "source_url": "/static/images/diagrams/battery-waste-safety.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Preventing Battery Fires in Recycling Trucks & Recovering Lithium Safely",
                "source": "Pending verified open-license educational video source",
                "duration": "4–5 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Avoid disposable battery gadgets and switch to long-life rechargeable batteries where suitable.",
            "reuse": "Consider certified second-life stationary energy storage applications for retired EV battery packs.",
            "repair": "Have certified technicians replace worn battery modules in tools, laptops, and e-bikes instead of tossing whole products.",
            "recycle": "Deliver all spent portable, tool, and vehicle batteries to licensed recyclers recovering lithium, cobalt, nickel, copper, and lead.",
            "disposal": "Never place batteries in general municipal waste, blue recycling bins, or incinerators.",
        },
        "case_studies": [
            {
                "title": "EU Batteries Regulation (EU) 2023/1542",
                "location": "European Union (EUR-Lex)",
                "summary": "Enacts mandatory portable battery collection targets (63% by 2027, 73% by 2030), user-replaceable portable appliance batteries by 2027, and minimum lithium recovery (50% by 2027, 80% by 2031).",
                "outcome": "Drives circular recovery of lithium, cobalt, nickel, copper, and lead across Europe.",
                "reference_url": "https://eur-lex.europa.eu/eli/reg/2023/1542/oj",
            },
            {
                "title": "Battery Waste Management Rules, 2022",
                "location": "India (CPCB)",
                "summary": "Replaces older rules to establish Extended Producer Responsibility (EPR) across portable, automotive, industrial, and EV batteries while banning landfilling and incineration.",
                "outcome": "Requires producers to collect and refurbish/recycle spent batteries through registered facilities.",
                "reference_url": "https://cpcb.gov.in/battery-waste-management-rules-2022",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Under Regulation (EU) 2023/1542, EU member states must achieve a 63% portable waste battery collection rate by 2027 and 73% by 2030, alongside 50% lithium recovery by end-2027.",
                "source_name": "European Union — Regulation (EU) 2023/1542",
                "year": 2023,
                "source_url": "https://eur-lex.europa.eu/eli/reg/2023/1542/oj",
            },
            {
                "stat": "Regulation (EU) 2023/1542 requires at least 90% recovery of cobalt, copper, nickel, and lead from collected waste batteries by December 31, 2027.",
                "source_name": "European Union — Regulation (EU) 2023/1542",
                "year": 2023,
                "source_url": "https://eur-lex.europa.eu/eli/reg/2023/1542/oj",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "A 'dead' battery has zero energy left and cannot start a fire.",
                "reality": "Used batteries still carry residual voltage; when contacts touch metal coins, keys, or other batteries in a bag, they can heat rapidly and ignite.",
            },
            {
                "myth": "Single-use alkaline batteries can go in standard metal-can recycling.",
                "reality": "Household recycling plants reject batteries—keep all batteries out of curbside metal/plastic recycling.",
            },
        ],
        "faqs": [
            {
                "question": "Why are button/coin batteries a special danger in homes?",
                "answer": "Small coin cells look like candy to toddlers and can cause severe internal electrical burns if swallowed; store spare and spent coin cells in child-safe containers.",
            },
            {
                "question": "Can I tape both positive and negative ends of an AA battery?",
                "answer": "Taping terminals on 9V, lithium, button, and rechargeable packs is the top priority; placing tape over both ends of cylindrical cells or separating them in individual sleeves is also safe.",
            },
        ],
        "glossary": [
            {
                "term": "Black Mass",
                "definition": "The dark mineral powder recovered after safely shredding spent lithium-ion batteries, rich in lithium, cobalt, nickel, and graphite.",
            },
            {
                "term": "SLI Battery",
                "definition": "Starting, Lighting, and Ignition lead-acid battery commonly used in motor vehicles.",
            },
        ],
        "official_references": [
            {
                "title": "EU Batteries Regulation (EU) 2023/1542",
                "organization": "European Union (EUR-Lex)",
                "url": "https://eur-lex.europa.eu/eli/reg/2023/1542/oj",
            },
            {
                "title": "Battery Waste Management Rules, 2022",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://cpcb.gov.in/battery-waste-management-rules-2022",
            },
        ],
        "quiz": [
            {
                "question": "What is the #1 reason NOT to toss a spent lithium-ion battery into a regular curbside recycling truck?",
                "options": [
                    "Compaction or short-circuiting can trigger thermal runaway and start dangerous truck/plant fires.",
                    "It dissolves paper into glue.",
                    "It makes aluminum cans lighter.",
                ],
                "correct_index": 0,
                "explanation": "Crushed or short-circuited lithium batteries cause severe fires in collection trucks and recycling facilities.",
            },
            {
                "question": "What portable battery collection target did the EU Batteries Regulation (2023/1542) set for end-2027?",
                "options": ["15%", "63%", "100%"],
                "correct_index": 1,
                "explanation": "EU Regulation 2023/1542 mandates 63% portable battery collection by December 31, 2027 (rising to 73% by 2030).",
            },
            {
                "question": "Which simple step stops loose batteries from short-circuiting inside a collection box?",
                "options": [
                    "Soaking them in salt water.",
                    "Covering exposed metal terminals with non-conductive tape.",
                    "Piling metal paperclips on top.",
                ],
                "correct_index": 1,
                "explanation": "Insulating terminals prevents conductive bridges that trigger sparks and heat.",
            },
        ],
    },
    "industrial-waste": {
        "slug": "industrial-waste",
        "title": "Industrial Waste: Cleaner Production, Symbiosis & Manifested Compliance",
        "category": "industrial-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Understand how manufacturing, mining, chemical, and processing facilities "
            "cut waste through cleaner production, industrial symbiosis, and licensed hazardous tracking."
        ),
        "topic_introduction": (
            "Industrial waste spans every non-household solid, liquid, sludge, or gaseous "
            "byproduct generated by manufacturing, metallurgy, textiles, chemicals, power "
            "generation, mining, and food processing. Globally, industrial waste tonnage "
            "dwarfs municipal household trash. While clean scrap metals, wood pallets, and "
            "fly ash can become valuable secondary inputs through industrial symbiosis, "
            "chemical sludges, heavy-metal effluents, and spent solvents demand strict "
            "cradle-to-grave manifests and licensed Treatment, Storage, and Disposal Facilities (TSDFs)."
        ),
        "learning_objectives": [
            "Explain why industrial waste volumes exceed municipal solid waste globally.",
            "Distinguish non-hazardous industrial scrap from regulated hazardous industrial sludges and solvents.",
            "Understand cleaner production and industrial symbiosis (one factory's byproduct feeding another).",
            "Recognize international controls under the Basel Convention and national manifest laws.",
        ],
        "definition_and_classification": (
            "Industrial waste divides broadly into non-hazardous industrial scrap (clean metal "
            "turnings, corrugated cardboard, wooden pallets, food-processing pomace, coal fly ash, "
            "slag) and hazardous industrial waste (electroplating sludges, spent organic solvents, "
            "acid/alkali baths, petrochemical tars, persistent organic pollutants)."
        ),
        "sources_and_causes": [
            "Inefficient raw material yields, cutting trimmings, and single-pass chemical baths.",
            "Textile dyeing, leather tanning, electroplating, and pharmaceutical synthesis.",
            "Power-station ash, smelting slags, and industrial packaging.",
        ],
        "environmental_impacts": [
            "Untreated effluent discharges turn rivers anoxic and poison aquatic ecosystems with heavy metals and dyes.",
            "Unlined industrial sludge lagoons contaminate deep groundwater plumes.",
            "Illegal transboundary exports shift toxic cleanup burdens onto vulnerable communities.",
        ],
        "human_health_considerations": [
            "Worker and community exposure to hexavalent chromium, arsenic, benzene, or solvent vapors causes severe chronic toxicity and cancer risks.",
            "Volatile chemical drum spills endanger nearby neighborhoods through toxic fumes or explosions.",
        ],
        "waste_lifecycle": [
            "1. Process engineering and toxic-chemical substitution (Cleaner Production).",
            "2. In-plant separation of clean dry scrap, reusable process water, and hazardous sludges.",
            "3. Byproduct exchange via Industrial Symbiosis or on-site solvent distillation.",
            "4. Manifested transport of remaining hazardous streams to licensed Effluent Treatment Plants (ETPs) and TSDFs.",
        ],
        "prevention_methods": [
            "Adopt green chemistry to replace toxic chlorinated solvents and heavy-metal pigments.",
            "Install closed-loop rinse water recycling and precision CNC/laser nesting to cut scrap.",
            "Standardize returnable industrial drums and intermediate bulk containers (IBCs).",
        ],
        "universal_principles": [
            "Preventing waste inside the factory process is cleaner and cheaper than end-of-pipe cleanup.",
            "Never mix hazardous chemical sludges with non-hazardous factory scrap or stormwater drains.",
            "Maintain unbroken cradle-to-grave manifests and respect Basel Convention export rules.",
        ],
        "practical_actions": [
            "Factories can conduct periodic material-balance audits to identify hidden solvent, water, and trim losses.",
            "Community members can monitor public environmental compliance portals and report illegal midnight dumping to pollution control agencies.",
            "Support zero-liquid-discharge (ZLD) and certified cleaner-production standards.",
        ],
        "safety_notes": [
            "Never enter industrial storage tanks, unventilated chemical rooms, or unidentified drum sites without trained hazmat equipment.",
            "Keep Safety Data Sheets (SDS) accessible at every storage and handling point.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Industrial cleaner production facility storing labeled returnable material drums over sealed containment.",
                "caption": "Sealed secondary containment and clear labeling prevent factory leaks into storm drains.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Perform a Material-Flow & Hazard Audit",
                "instruction": "Map every raw material entering a workshop or factory and identify where trimmings, spent baths, or packaging leave as waste.",
                "image": {
                    "image_url": None,
                    "alt_text": "Engineers reviewing an industrial material-balance process map.",
                    "caption": "Step 1: Measure losses before trying to treat waste.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Substitute Toxic Inputs & Isolate Streams",
                "instruction": "Replace high-toxicity solvents where feasible and physically separate clean scrap metals/cardboard from chemical sludges.",
                "image": {
                    "image_url": None,
                    "alt_text": "Separated industrial scrap metal bin and sealed labeled chemical drum.",
                    "caption": "Step 2: Segregation keeps clean scrap recyclable and sludges contained.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Pursue Industrial Symbiosis & Recovery",
                "instruction": "Partner with nearby industries so clean byproducts (such as wood pallets, clean gypsum, slag, or waste heat) become raw inputs elsewhere.",
                "image": {
                    "image_url": None,
                    "alt_text": "Industrial eco-park exchanging secondary raw materials cleanly.",
                    "caption": "Step 3: Turn compatible byproducts into verified industrial inputs.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Manifest & Treat Residuals at Licensed TSDFs",
                "instruction": "Log every hazardous shipment on official cradle-to-grave manifests and use licensed treatment, effluent neutralization, and secured landfills.",
                "image": {
                    "image_url": None,
                    "alt_text": "Licensed hazardous waste transport manifest inspection.",
                    "caption": "Step 4: Maintain full chain-of-custody records to prevent illegal dumping.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/industrial-waste-flow.svg",
                "alt_text": "Industrial waste management diagram covering Cleaner Design, Stream Tracking, Symbiosis Loop, and Licensed TSDF treatment.",
                "caption": "SMSI Visual Guide: Industrial Cleaner Production & Symbiosis (CC BY 4.0).",
                "source_url": "/static/images/diagrams/industrial-waste-flow.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Cleaner Production & Industrial Symbiosis in Circular Manufacturing",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Redesign processes using green chemistry, closed-loop water baths, and precision cutting to stop waste generation upfront.",
            "reuse": "Use returnable pallets, totes, and chemical IBCs; exchange clean byproducts through regional industrial symbiosis networks.",
            "repair": "Recondition industrial motors, valves, molds, and reusable shipping containers instead of scrapping them.",
            "recycle": "Distill spent solvents on-site and smelt clean metal turnings, slag, and mill scrap cleanly.",
            "disposal": "Treat non-recoverable hazardous sludges and residues solely at licensed TSDFs under full regulatory manifests.",
        },
        "case_studies": [
            {
                "title": "RCRA Industrial & Hazardous Waste Tracking",
                "location": "United States (US EPA)",
                "summary": "Enforces nationwide manifest tracking from industrial generator to licensed treatment facility while promoting waste minimization.",
                "outcome": "Prevents midnight dumping and funds legacy site remediation.",
                "reference_url": "https://www.epa.gov/rcra",
            },
            {
                "title": "Circular Economy & Industrial Resource Guidance",
                "location": "Germany (Umweltbundesamt / UBA)",
                "summary": "Combines high-efficiency industrial material sorting, closed-loop chemical recovery, and producer obligations.",
                "outcome": "Reduces virgin raw-material dependency across heavy manufacturing.",
                "reference_url": "https://www.umweltbundesamt.de/en/topics/waste-resources",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Global industrial waste generation is estimated to be almost 18 times greater than municipal solid waste, scaling sharply alongside national income and manufacturing intensity.",
                "source_name": "World Bank — What a Waste 2.0",
                "year": 2018,
                "source_url": "https://www.worldbank.org/en/publication/what-a-waste",
            },
            {
                "stat": "The Basel Convention governs transboundary movements of hazardous and industrial wastes across 180+ parties to stop unauthorized hazardous exports.",
                "source_name": "Secretariat of the Basel Convention (UNEP)",
                "year": 2024,
                "source_url": "https://www.basel.int/",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Household trash is bigger by weight than industrial waste.",
                "reality": "World Bank data estimates global industrial waste volume is nearly 18 times larger than municipal solid waste.",
            },
            {
                "myth": "Diluting factory chemical effluent with clean cooling water makes it environmentally safe.",
                "reality": "Dilution does not destroy heavy metals or persistent toxins—pollutants still accumulate in river sediments and food webs.",
            },
        ],
        "faqs": [
            {
                "question": "What is Industrial Symbiosis?",
                "answer": "A collaborative network where historically separate factories exchange clean byproducts, recovered water, or waste heat so one facility's residual becomes another's raw material.",
            },
            {
                "question": "Why are hazardous waste manifests mandatory in most industrial laws?",
                "answer": "Manifests create a legally signed paper/digital trail proving hazardous chemicals reached a licensed treatment facility rather than being illegally dumped.",
            },
        ],
        "glossary": [
            {
                "term": "Cleaner Production",
                "definition": "Continuous preventive improvement of industrial processes and products to reduce raw-material use, toxicity, and waste upfront.",
            },
            {
                "term": "TSDF (Treatment, Storage, and Disposal Facility)",
                "definition": "A government-permitted facility engineered to neutralize, stabilize, treat, or securely contain hazardous industrial waste.",
            },
        ],
        "official_references": [
            {
                "title": "Resource Conservation and Recovery Act (RCRA)",
                "organization": "U.S. Environmental Protection Agency (US EPA)",
                "url": "https://www.epa.gov/rcra",
            },
            {
                "title": "CPCB Environmental & Industrial Waste Portal",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://cpcb.gov.in/",
            },
            {
                "title": "Basel Convention Official Portal",
                "organization": "Secretariat of the Basel Convention",
                "url": "https://www.basel.int/",
            },
        ],
        "quiz": [
            {
                "question": "How does global industrial waste volume compare to municipal solid waste according to World Bank What a Waste 2.0?",
                "options": [
                    "Industrial waste is almost 18 times greater than municipal solid waste.",
                    "Industrial waste is half the size of municipal solid waste.",
                    "They are identical.",
                ],
                "correct_index": 0,
                "explanation": "World Bank estimates industrial waste generation is nearly 18 times larger than municipal household waste.",
            },
            {
                "question": "What does 'Industrial Symbiosis' mean?",
                "options": [
                    "Partnering factories so one facility's clean byproduct or waste heat feeds another's process.",
                    "Shipping mixed hazardous drums to unlined dumps abroad.",
                    "Mixing storm water with electroplating sludge.",
                ],
                "correct_index": 0,
                "explanation": "Industrial symbiosis closes material and energy loops across co-located industries.",
            },
            {
                "question": "Why is diluting toxic factory effluent with clean water before releasing it into a river unacceptable?",
                "options": [
                    "Total toxic heavy-metal and chemical load still enters the river and bioaccumulates.",
                    "Water freezes factory pipes.",
                    "It converts metals into plastic.",
                ],
                "correct_index": 0,
                "explanation": "Pollution must be prevented or removed at an Effluent Treatment Plant rather than hidden through dilution.",
            },
        ],
    },
}
