"""
db/visual_modules_data.py - Expanded 21-section content for SMSI's 4 core modules.

Modules covered:
1. Plastic Waste (plastic-waste-management)
2. E-Waste (electronic-waste-safety)
3. Organic Waste (composting-organic-waste)
4. Hazardous Waste (hazardous-waste-management)

Media & citation rules:
- Original local SVG infographics carry real local URLs and SMSI CC BY 4.0 license.
- Real photo & video slots stay marked 'pending_verified_media' with None URLs.
- Every statistic includes its organization/source, publication year, and a verified URL.
"""

VISUAL_MODULE_ORDER = (
    "plastic-waste-management",
    "electronic-waste-safety",
    "composting-organic-waste",
    "hazardous-waste-management",
)

VISUAL_MODULES = {
    "plastic-waste-management": {
        "slug": "plastic-waste-management",
        "title": "Plastic Waste Management: Polymers, Microplastics & Safe Handling",
        "category": "plastic-management",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Understand resin identification codes 1–7, separate rigid packaging from "
            "thin films, prevent microplastic runoff, and never burn plastics."
        ),
        "topic_introduction": (
            "Plastics are lightweight synthetic polymers engineered to resist moisture, "
            "impact, and biological decay. Those same properties allow discarded packaging, "
            "synthetic fibers, and single-use items to persist in soils, rivers, and oceans "
            "for decades while fragmenting into microplastics. Effective plastic stewardship "
            "begins with eliminating unnecessary single-use items, keeping accepted rigid "
            "plastics clean and dry, and consulting local municipal rules—because resin "
            "numbers (1–7) describe chemical structure rather than universal recyclability."
        ),
        "learning_objectives": [
            "Distinguish common plastic resin codes (#1 PET, #2 HDPE, #3 PVC, #4 LDPE, #5 PP, #6 PS, #7 Other).",
            "Explain why flexible films and food-soiled plastics contaminate mechanical recycling streams.",
            "Apply the 5R hierarchy (Reduce, Reuse, Repair, Recycle, Safe Disposal) before discarding packaging.",
            "Identify health risks of open plastic burning and microplastic fragmentation.",
        ],
        "definition_and_classification": (
            "Plastic waste includes discarded thermoplastic polymers (such as #1 PET beverage "
            "bottles, #2 HDPE milk/detergent jugs, #4 LDPE flexible films, #5 PP food tubs, "
            "and #6 PS foam) plus thermosets and multi-layer laminates (#7). Mechanical "
            "recycling generally targets clean, mono-material rigid plastics (#1, #2, and "
            "increasingly #5 where local sorting infrastructure exists), whereas multi-layer "
            "foil-lined snack pouches are difficult to separate."
        ),
        "sources_and_causes": [
            "Single-use food and beverage packaging (bottles, sachets, films, cutlery, foam trays).",
            "E-commerce shipping wraps, bubble cushions, and tape.",
            "Synthetic textile fibers (polyester, nylon) shed during laundering.",
            "Agricultural mulch films, fishing gear, and single-use retail bags.",
        ],
        "environmental_impacts": [
            "Fragments under sunlight and wave action into microplastics (<5 mm) ingested by aquatic and soil organisms.",
            "Blocks urban storm drains, worsening seasonal street flooding.",
            "Open burning releases persistent organic pollutants (dioxins and furans) and black carbon.",
        ],
        "human_health_considerations": [
            "Burning plastics (especially PVC #3) emits toxic chlorine compounds, dioxins, and fine particulate smoke harmful to respiratory health.",
            "Chemical additives (such as certain phthalates or flame retardants) can leach when non-food plastics are heated or exposed to sunlight.",
            "Microplastics have been detected in drinking water, seafood, and airborne household dust, prompting precautionary exposure reduction.",
        ],
        "waste_lifecycle": [
            "1. Fossil feedstock extraction and polymer resin pellet production.",
            "2. Molding into rigid containers, flexible pouches, or synthetic fibers.",
            "3. Consumer use (often minutes to days for single-use packaging).",
            "4. Collection and sorting (manual picking, optical scanners, density tanks) or leakage into open dumps.",
            "5. Reprocessing into recycled pellets (rPET/rHDPE), energy recovery, or long-term landfill containment.",
        ],
        "prevention_methods": [
            "Carry durable refillable bottles, thermal cups, and cloth or woven shopping bags.",
            "Buy dry staples in bulk or larger family sizes to reduce packaging-to-product ratios.",
            "Choose glass, stainless steel, or unlined paper alternatives where hygienic and reusable.",
        ],
        "universal_principles": [
            "Resin identification codes (1 through 7) describe polymer chemistry, not whether your local facility accepts the item.",
            "Food residue, grease, and trapped liquids contaminate entire batches of otherwise recyclable paper and rigid plastics.",
            "Open burning of plastic releases hazardous dioxins, furans, and particulate smoke harmful to lungs and soil.",
            "Thin plastic films and sachets jam mechanical sorting rollers designed for rigid bottles and jugs.",
        ],
        "practical_actions": [
            "Replace single-use bags, water bottles, and disposable cutlery with washable alternatives.",
            "Empty, lightly rinse, and dry rigid containers before sorting according to local municipal rules.",
            "Keep soft plastic films separate for dedicated store drop-offs or certified multi-layer recovery programs where available.",
        ],
        "safety_notes": [
            "Never burn plastic waste in backyard pits, stoves, or open dumps—burning releases toxic fumes.",
            "Do not reuse chemical or pesticide plastic containers for drinking water or food storage.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Close-up photograph showing plastic resin codes 1 through 7 molded into household containers.",
                "caption": "Resin Identification Codes (1–7) identify polymer type; always pair this with local municipal acceptance lists.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Empty & Rinse Food Containers",
                "instruction": "Scrape out leftover food and rinse bottles lightly with leftover dishwater so residues do not spoil dry recyclables.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo demonstrating rinsing and draining a used plastic bottle.",
                    "caption": "Step 1: Drain liquids completely before storing rigid containers.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Read the Resin Code & Material Type",
                "instruction": "Check the stamped number inside the triangle (#1 PET, #2 HDPE, #5 PP) and distinguish rigid bottles from thin films or foam.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo pointing to a resin code stamped on the bottom of a PET bottle.",
                    "caption": "Step 2: Identify #1 PET, #2 HDPE, #5 PP versus soft films.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Separate Caps, Labels & Films as Locally Advised",
                "instruction": "Follow your city's exact rule: some cities want caps kept on crushed bottles, while thin wraps and sachets must stay out of rigid bins.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo separating clean rigid containers from flexible plastic wrappers.",
                    "caption": "Step 3: Keep soft plastic films out of rigid container bins unless locally accepted.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Route to Clean Collection or Deposit Return",
                "instruction": "Place accepted plastics in your dry recycling stream, deposit machine, or certified drop-off point; keep unrecyclable films in residual containment.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo placing sorted clean plastic bottles into a collection bin.",
                    "caption": "Step 4: Deliver clean, dry sorted plastics to verified collection points.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/plastic-waste-lifecycle.svg",
                "alt_text": "Four-stage plastic waste management diagram showing Reduce & Refuse, Empty & Identify 1-7, Match Local Rules, and Safe Recovery without open burning.",
                "caption": "SMSI Visual Guide: Four-Stage Global Plastic Waste Flow (CC BY 4.0).",
                "source_url": "/static/images/diagrams/plastic-waste-lifecycle.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "How Plastic Sorting Works & Why Resin Codes Differ Worldwide",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Refuse unnecessary single-use bags, straws, bottled water, and over-packaged snacks whenever safe tap or refill options exist.",
            "reuse": "Reuse sturdy food-grade glass or thick stainless containers instead of repeatedly buying thin disposable tubs.",
            "repair": "Patch torn reusable woven totes, storage crates, or household buckets rather than discarding them over minor cracks.",
            "recycle": "Recycle only clean, dry polymers explicitly accepted by your local municipality or bottle-deposit system to prevent wish-cycling.",
            "disposal": "Contain non-recyclable multi-layer snack wrappers and contaminated plastics in local residual collection—never litter or open-burn.",
        },
        "case_studies": [
            {
                "title": "Extended Producer Responsibility & Plastic Packaging Portal",
                "location": "India (CPCB National Framework)",
                "summary": "Central Pollution Control Board tracks plastic packaging producers, importers, and brand owners under centralized EPR registration and recycling obligations.",
                "outcome": "Standardized digital tracking of plastic waste processing and single-use plastic bans across states.",
                "reference_url": "https://pwm.cpcb.gov.in/",
            },
            {
                "title": "Basel Convention Plastic Waste Amendments",
                "location": "Global (180+ Parties)",
                "summary": "Adopted internationally to control cross-border exports of mixed, contaminated, and hard-to-recycle plastic waste.",
                "outcome": "Requires prior informed consent before exporting hazardous or mixed plastic scrap across borders.",
                "reference_url": "https://www.basel.int/",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Global municipal solid waste (including packaging plastics) reached an estimated 2.1 billion tonnes in 2023 and is projected to grow to 3.8 billion tonnes by 2050 without urgent prevention.",
                "source_name": "UNEP & ISWA — Global Waste Management Outlook 2024",
                "year": 2024,
                "source_url": "https://wedocs.unep.org/handle/20.500.11822/44939",
            },
            {
                "stat": "Plastic waste is specifically regulated in transboundary trade under the Basel Convention Plastic Waste Amendments to halt dumping of contaminated mixed plastics.",
                "source_name": "Secretariat of the Basel Convention (UNEP)",
                "year": 2024,
                "source_url": "https://www.basel.int/",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Every item stamped with the chasing-arrows triangle and a number 1–7 goes in any recycling bin.",
                "reality": "The number is a resin identification code (polymer type), not a guarantee that your city has machinery or buyers to recycle that shape.",
            },
            {
                "myth": "Putting dirty food-stained takeout boxes in recycling is fine because factories wash everything.",
                "reality": "Food oil and liquids soak into neighboring paper and cardboard, causing entire truckloads to be rejected as contamination.",
            },
        ],
        "faqs": [
            {
                "question": "Should I leave bottle caps on or take them off before recycling?",
                "answer": "Always check your local municipality: many modern plants want caps screwed back onto empty bottles so small caps do not fall through sorting screens, while some regions collect caps separately.",
            },
            {
                "question": "Are 'biodegradable' or 'oxo-degradable' plastic bags safe for home compost?",
                "answer": "Usually no. Many require industrial high-temperature composting facilities, and oxo-degradable plastics simply break into microplastics rather than decomposing cleanly.",
            },
        ],
        "glossary": [
            {
                "term": "Resin Identification Code (RIC)",
                "definition": "A 1–7 numeric code molded onto plastic items indicating the polymer family (such as #1 PET or #2 HDPE).",
            },
            {
                "term": "Wish-cycling",
                "definition": "Placing unaccepted or dirty items into a recycling bin hoping they can be recycled, which often contaminates good recyclables.",
            },
            {
                "term": "Microplastics",
                "definition": "Plastic particles smaller than 5 millimeters created either intentionally or when larger plastic litter fragments.",
            },
        ],
        "official_references": [
            {
                "title": "Solid Waste & Plastic Guidance",
                "organization": "United Nations Environment Programme (UNEP)",
                "url": "https://www.unep.org/en/solid-waste-management",
            },
            {
                "title": "Plastic Waste Management (PWM) Portal",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://pwm.cpcb.gov.in/",
            },
            {
                "title": "Recycling Basics & Contamination Guidance",
                "organization": "U.S. Environmental Protection Agency (US EPA)",
                "url": "https://www.epa.gov/recycle",
            },
        ],
        "quiz": [
            {
                "question": "What does the chasing-arrows triangle with a number (1–7) on a plastic container guarantee?",
                "options": [
                    "It identifies the resin polymer type, NOT automatic curbside recyclability everywhere.",
                    "It guarantees every city in the world accepts it in household recycling.",
                    "It means the plastic dissolves into compost within 30 days.",
                ],
                "correct_index": 0,
                "explanation": "Resin codes identify the type of plastic polymer; local facilities determine which numbers and shapes are actually collected.",
            },
            {
                "question": "Why should soft plastic films and snack wrappers stay out of rigid household recycling bins unless locally approved?",
                "options": [
                    "They wrap around mechanical sorting rollers and jam recycling plant machinery.",
                    "They make glass bottles melt faster.",
                    "They turn automatically into compost.",
                ],
                "correct_index": 0,
                "explanation": "Flexible films tangle around spinning screens at material recovery facilities, causing shutdowns and contamination.",
            },
            {
                "question": "Which action at the top of the waste hierarchy prevents the most plastic pollution?",
                "options": [
                    "Burning leftover plastic in an open yard.",
                    "Reducing single-use plastic demand with refillable bottles and bags.",
                    "Throwing wet food containers into paper bins.",
                ],
                "correct_index": 1,
                "explanation": "Source reduction stops single-use packaging from ever entering the waste stream.",
            },
        ],
    },
    "electronic-waste-safety": {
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
        "topic_introduction": (
            "Electronic waste (e-waste) is one of the fastest-growing waste streams on "
            "Earth, spanning smartphones, laptops, chargers, household appliances, solar "
            "inverters, lamps, and rechargeable batteries. Every device locks together scarce "
            "recoverable metals—such as copper, gold, cobalt, and aluminum—alongside toxic heavy "
            "metals and fire-prone lithium-ion cells. Keeping electronics out of regular "
            "garbage stops collection-truck fires, eliminates informal acid burning, and "
            "feeds safe urban mining."
        ),
        "learning_objectives": [
            "Explain why e-waste contains both high-value recoverable metals and hazardous toxins.",
            "Prepare personal electronics safely before repair, donation, or recycling (data wipe + battery insulation).",
            "Identify fire hazards of damaged lithium-ion cells inside household trash or compactors.",
            "Locate authorized take-back or Extended Producer Responsibility (EPR) channels.",
        ],
        "definition_and_classification": (
            "E-waste (Waste Electrical and Electronic Equipment / WEEE) covers any discarded "
            "product with a plug or battery: temperature-exchange appliances (fridges/ACs), "
            "screens and monitors, lamps, large equipment, small appliances, and small IT/telecom "
            "devices."
        ),
        "sources_and_causes": [
            "Short hardware upgrade cycles and non-replaceable glued batteries.",
            "Broken chargers, cables, small kitchen electronics, and burned-out LED/CFL lamps.",
            "Lack of accessible spare parts or affordable certified repair centers.",
        ],
        "environmental_impacts": [
            "Informal burning of circuit boards releases dioxins, brominated flame retardants, and heavy metals into air and soil.",
            "Acid-bath gold extraction contaminates nearby waterways and agricultural land.",
            "Throwing electronics away wastes scarce critical minerals requiring destructive primary mining.",
        ],
        "human_health_considerations": [
            "Lead, mercury, and cadmium exposure harms brain development, kidneys, and nervous systems—especially in informal dismantling workers and children.",
            "Swollen or crushed lithium-ion batteries can undergo thermal runaway, causing toxic smoke and flash fires.",
        ],
        "waste_lifecycle": [
            "1. Critical mineral mining, refining, and semiconductor fabrication.",
            "2. Consumer use, maintenance, and software lifecycle.",
            "3. Reuse, refurbishment, or parts harvesting.",
            "4. Authorized dismantling: safe battery/lamp removal, mechanical shredding, and hydrometallurgical metal recovery.",
        ],
        "prevention_methods": [
            "Choose repairable, modular electronics with replaceable batteries and long software updates.",
            "Use surge protectors and gentle charging habits to extend device and battery lifespan.",
            "Donate working older computers or phones to community schools after wiping data.",
        ],
        "universal_principles": [
            "Electronics and batteries must never be burned in open fires or crushed inside regular waste trucks.",
            "Damaged lithium-ion batteries can overheat and ignite collection vehicles or sorting facilities.",
            "Certified collection centers recover copper, gold, aluminum, and plastics safely.",
            "Repairing and extending device life dramatically reduces mining and manufacturing footprints.",
        ],
        "practical_actions": [
            "Store old phones, chargers, and batteries in a cool, dry container away from regular trash.",
            "Tape the terminals of used lithium or 9-volt batteries before taking them to an e-waste drop-off.",
            "Back up and factory-reset personal devices before donating, repairing, or recycling them.",
        ],
        "safety_notes": [
            "Never puncture, crush, or incinerate swollen lithium batteries; isolate them in sand or a non-flammable container and deliver to hazardous/e-waste intake.",
            "Keep broken CRT glass, older mercury switches, and fluorescent lamps sealed away from living areas.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Sorted used electronics including cables, circuit boards, and taped batteries ready for authorized drop-off.",
                "caption": "Keep old phones, chargers, and taped batteries isolated from household trash.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Evaluate Repair, Upgrade, or Reuse First",
                "instruction": "Check whether replacing a worn battery, cable, or storage drive restores the device for continued use or safe donation.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo showing a repair technician replacing a modular laptop component.",
                    "caption": "Step 1: Repair or refurbish functional electronics whenever safe.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Back Up & Wipe Personal Data",
                "instruction": "Transfer important photos and accounts, sign out of cloud locks, and run a full factory reset while removing SIM and SD cards.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo showing a smartphone factory reset screen before recycling.",
                    "caption": "Step 2: Protect your privacy by wiping personal data and removing SIM cards.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Tape Exposed Battery Terminals",
                "instruction": "Cover exposed metal contacts on loose batteries (especially 9V and lithium coin/pack cells) with clear or electrical tape so they cannot short-circuit.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo applying non-conductive tape over battery metal terminals.",
                    "caption": "Step 3: Insulate loose battery contacts to prevent thermal short-circuits.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Use Authorized E-Waste & Producer Take-Back Points",
                "instruction": "Deliver devices and cords to certified municipal e-waste depots, electronics retailer drop boxes, or manufacturer take-back programs.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo placing old electronics into an authorized e-waste collection kiosk.",
                    "caption": "Step 4: Hand over devices only to licensed recyclers or producer take-back bins.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/ewaste-recovery-flow.svg",
                "alt_text": "Four-stage e-waste recovery diagram covering Repair & Reuse, Prepare Safely with taped terminals, Certified Drop-Off, and Safe Urban Mining recovery.",
                "caption": "SMSI Visual Guide: Safe E-Waste Preparation and Recovery Flow (CC BY 4.0).",
                "source_url": "/static/images/diagrams/ewaste-recovery-flow.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Why Battery Safety & Certified E-Waste Recycling Matter Globally",
                "source": "Pending verified open-license educational video source",
                "duration": "4–5 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Avoid impulse electronics upgrades; choose modular, durable hardware with long software security support.",
            "reuse": "Pass working older laptops, tablets, or cables to schools, libraries, or community refurbishment initiatives after wiping data.",
            "repair": "Use local repair shops, community Repair Cafes, or manufacturer spare parts for screens, ports, and batteries.",
            "recycle": "Route dead electronics to certified e-waste recyclers capable of safely extracting copper, precious metals, and plastics.",
            "disposal": "Never dispose of e-waste or loose batteries in regular trash, curbside recycling bins, or open fires.",
        },
        "case_studies": [
            {
                "title": "National E-Waste EPR & Authorized Recyclers Framework",
                "location": "India (CPCB E-Waste Rules)",
                "summary": "Electronics producers must meet annual e-waste collection and recycling targets exclusively through registered dismantlers and recyclers.",
                "outcome": "Expands formal take-back channels while phasing out unsafe informal acid stripping.",
                "reference_url": "https://cpcb.gov.in/e-waste-rules",
            },
            {
                "title": "Home Appliance Recycling Law",
                "location": "Japan (Ministry of the Environment)",
                "summary": "Consumers, retailers, and manufacturers share defined responsibilities to return TVs, air conditioners, refrigerators, and washing machines for controlled dismantling.",
                "outcome": "High material recovery rates and safe refrigerant capture.",
                "reference_url": "https://www.env.go.jp/en/recycle/",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "The world generated a record 62 million tonnes of e-waste in 2022 (up 82% since 2010), with only 22.3% formally collected and recycled in an environmentally sound manner.",
                "source_name": "UNITAR & ITU — The Global E-waste Monitor 2024",
                "year": 2024,
                "source_url": "https://ewastemonitor.info/",
            },
            {
                "stat": "Global e-waste generation is projected to rise to 82 million tonnes by 2030, outpacing formal recycling growth by roughly five to one.",
                "source_name": "UNITAR & ITU — The Global E-waste Monitor 2024",
                "year": 2024,
                "source_url": "https://ewastemonitor.info/",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Small broken cables, earphones, or USB sticks are too tiny to matter in household garbage.",
                "reality": "Small electronics collectively form massive e-waste tonnage and often hide coin batteries or lead solder that should be recovered at e-waste kiosks.",
            },
            {
                "myth": "Deleting files manually empties a phone before recycling.",
                "reality": "Sign out of cloud locks and run an encrypted factory reset, and physically remove SIM and microSD cards.",
            },
        ],
        "faqs": [
            {
                "question": "Can I put old electronics in my blue dry-recycling bin?",
                "answer": "No. Standard household recycling plants are built for paper, glass, cans, and rigid bottles—electronics jam machinery and lithium batteries spark fires.",
            },
            {
                "question": "What if a local recycling truck won't accept my broken TV?",
                "answer": "Check electronics retailers, manufacturer mail-back programs, or municipal e-waste drop-off events in your city.",
            },
        ],
        "glossary": [
            {
                "term": "Urban Mining",
                "definition": "Recovering valuable metals such as copper, gold, aluminum, and cobalt from discarded electronics rather than digging new mines.",
            },
            {
                "term": "Extended Producer Responsibility (EPR)",
                "definition": "Environmental policy requiring manufacturers to finance and organize safe end-of-life collection and recycling of their products.",
            },
            {
                "term": "Thermal Runaway",
                "definition": "A rapid, self-heating chemical reaction inside a damaged or short-circuited lithium battery that can cause fire or explosion.",
            },
        ],
        "official_references": [
            {
                "title": "The Global E-waste Monitor 2024",
                "organization": "UNITAR & ITU",
                "url": "https://ewastemonitor.info/",
            },
            {
                "title": "E-Waste Management Rules & Guidelines",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://cpcb.gov.in/e-waste-rules",
            },
            {
                "title": "Basel Convention Technical Guidelines on E-Waste",
                "organization": "Secretariat of the Basel Convention",
                "url": "https://www.basel.int/",
            },
        ],
        "quiz": [
            {
                "question": "Why should you tape the metal terminals of used lithium or 9-volt batteries before drop-off?",
                "options": [
                    "To prevent touching terminals from short-circuiting and starting a fire.",
                    "To make the battery recharge itself.",
                    "So it dissolves faster in landfill soil.",
                ],
                "correct_index": 0,
                "explanation": "Loose batteries touching each other or metal objects can short-circuit and ignite collection bins or trucks.",
            },
            {
                "question": "What should you do right before donating or recycling an old phone or laptop?",
                "options": [
                    "Smash the screen with a hammer.",
                    "Back up your files, remove SIM/SD cards, and perform a factory reset.",
                    "Throw it inside the paper recycling bin.",
                ],
                "correct_index": 1,
                "explanation": "Backing up and wiping personal data protects privacy while leaving the device intact for safe refurbishment or recovery.",
            },
            {
                "question": "What should you NEVER do with a swollen lithium-ion battery?",
                "options": [
                    "Puncture or squeeze it to flatten it.",
                    "Isolate it in a cool, non-flammable container.",
                    "Take it to a certified hazardous or battery drop-off point.",
                ],
                "correct_index": 0,
                "explanation": "Puncturing a swollen lithium cell exposes reactive materials to air and moisture, risking immediate thermal runaway and fire.",
            },
        ],
    },
    "composting-organic-waste": {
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
        "topic_introduction": (
            "Organic waste—kitchen trimmings, fruit peels, coffee grounds, yard leaves, "
            "and spoiled produce—often makes up the largest single share of household waste "
            "worldwide. When buried wet and airless beneath garbage dumps, microbes break "
            "it down anaerobically and release methane, a powerful greenhouse gas. Aerobic "
            "composting flips that problem into a resource: combining nitrogen-rich greens, "
            "carbon-rich browns, oxygen, and balanced moisture returns nutrients directly "
            "back to living soil."
        ),
        "learning_objectives": [
            "Explain why organic waste in airless landfills creates methane emissions.",
            "Balance nitrogen-rich 'greens' and carbon-rich 'browns' in home or community composting.",
            "Troubleshoot common issues such as sour odors, excess wetness, or fruit flies.",
            "Distinguish home compostable scraps from items requiring municipal biogas or anaerobic digesters.",
        ],
        "definition_and_classification": (
            "Biodegradable organic waste includes household food preparation scraps, plate "
            "leftovers, tea/coffee grounds, garden leaves, and grass clippings. Home aerobic "
            "composting and vermicomposting handle plant-based scraps cleanly, while industrial "
            "in-vessel composters and anaerobic biogas digesters can safely process broader "
            "food-service streams."
        ),
        "sources_and_causes": [
            "Household food spoilage from over-buying and poor cold/dry storage.",
            "Unavoidable kitchen trimmings (peels, shells, stems, coffee grounds).",
            "Seasonal yard trimmings, fallen leaves, and urban market produce waste.",
        ],
        "environmental_impacts": [
            "Landfilled organics generate methane, driving rapid near-term climate warming.",
            "Wet food waste leaks nutrient-heavy leachate that pollutes groundwater around unlined dumps.",
            "Mixed wet organics soak dry paper and cardboard, making otherwise recyclable materials unusable.",
        ],
        "human_health_considerations": [
            "Uncovered rotting food waste attracts flies, rodents, and vector-borne diseases.",
            "Properly aerated, covered compost bins heat gently and decompose cleanly without foul odors.",
            "Always wash hands after handling compost and keep pet waste out of food-garden compost.",
        ],
        "waste_lifecycle": [
            "1. Food harvest, transport, retail, and household kitchen preparation.",
            "2. Source separation of clean organic scraps (plastic stickers and bags removed).",
            "3. Aerobic microbial decomposition (mesophilic and thermophilic stages) or anaerobic biogas digestion.",
            "4. Curing into stable, earthy humus applied to parks, pots, and farms.",
        ],
        "prevention_methods": [
            "Plan weekly meals and check existing fridge items before shopping.",
            "Use 'first-in, first-out' shelf rotation and freeze surplus bread or herbs.",
            "Keep kitchen trimmings cleanly separated from plastics from the very start.",
        ],
        "universal_principles": [
            "Organic waste buried without oxygen in dumps or landfills releases methane, a potent greenhouse gas.",
            "Healthy aerobic composting balances nitrogen-rich 'greens' (food scraps) with carbon-rich 'browns' (dry leaves, cardboard).",
            "Keeping meat, dairy, and oils out of basic home bins prevents odors and pests.",
            "Draining excess liquid and burying fresh scraps under dry browns stops fruit flies.",
        ],
        "practical_actions": [
            "Separate fruit peels, vegetable trimmings, coffee grounds, and tea leaves in a covered kitchen caddy.",
            "Layer wet kitchen scraps with dry leaves, shredded brown paper, or sawdust.",
            "Turn or aerate the compost pile periodically and keep moisture similar to a wrung-out sponge.",
        ],
        "safety_notes": [
            "Wash hands after turning compost and avoid composting pet feces or diseased weeds in home garden piles.",
            "Keep plastic produce stickers, metal twist-ties, and coated paper out of organic bins.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Two bowls comparing nitrogen-rich green kitchen scraps and carbon-rich dry brown leaves for composting.",
                "caption": "Balancing wet greens with dry carbon browns keeps compost odor-free and rich in oxygen.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Collect Clean Kitchen Greens",
                "instruction": "Place fruit peels, vegetable trimmings, coffee grounds, and crushed eggshells into a breathable kitchen caddy—removing plastic produce stickers.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo collecting vegetable scraps into a small kitchen compost caddy.",
                    "caption": "Step 1: Collect clean plant scraps while keeping plastic stickers out.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Add Two to Three Parts Dry Browns",
                "instruction": "Cover every batch of wet scraps with dry autumn leaves, shredded uncoated cardboard, coco-peat, or dry straw to absorb moisture and add airflow.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo layering dry fallen leaves and shredded cardboard over kitchen scraps.",
                    "caption": "Step 2: Cover food scraps with dry browns to eliminate odors and flies.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Aerate & Check Sponge Moisture",
                "instruction": "Mix or turn the pile every 1–2 weeks so aerobic microbes get oxygen; sprinkle water if bone dry or add dry browns if soggy.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo aerating a compost bin with a small garden fork.",
                    "caption": "Step 3: Turn regularly so oxygen prevents anaerobic methane odors.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Harvest Dark, Earthy Finished Compost",
                "instruction": "Once scraps break down into crumbly, earthy-smelling dark humus (typically 8–16 weeks), screen out twigs and mix into pots or garden beds.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo showing dark crumbly finished compost ready for garden soil.",
                    "caption": "Step 4: Harvest rich dark humus for indoor plants, gardens, or community trees.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/organic-composting-cycle.svg",
                "alt_text": "Organic waste composting diagram showing Greens (Nitrogen) plus Browns (Carbon) plus Air and Moisture producing Living Soil instead of landfill methane.",
                "caption": "SMSI Visual Guide: Aerobic Composting Cycle vs. Landfill Methane (CC BY 4.0).",
                "source_url": "/static/images/diagrams/organic-composting-cycle.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Home & Community Composting: Balancing Greens, Browns & Airflow",
                "source": "Pending verified open-license educational video source",
                "duration": "4–6 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Plan meals, store produce properly, and serve realistic portions to prevent edible food waste before scraps ever occur.",
            "reuse": "Use vegetable peelings and stems for homemade soup stock or share surplus fresh produce via community fridges.",
            "repair": "Revive wilted greens in cold water and maintain compost bins or tumbling drums so seals and vents stay functional.",
            "recycle": "Compost plant scraps at home, in balcony vermicompost bins, or through municipal organic collection.",
            "disposal": "Route meat, bones, or oils according to local municipal rules (industrial biodigesters often accept them; basic home bins should exclude them).",
        },
        "case_studies": [
            {
                "title": "National Blue/Food-Waste Valorization & Zero Waste Strategy",
                "location": "Singapore (NEA)",
                "summary": "Singapore promotes on-site food waste digesters at markets and commercial buildings alongside household food waste prevention.",
                "outcome": "Converts segregated food waste into electricity, biogas, and soil enhancers.",
                "reference_url": "https://www.nea.gov.sg/service-and-information/waste-management",
            },
            {
                "title": "Household Wet-Waste Source Segregation",
                "location": "India (SWM Rules / Municipal Cities)",
                "summary": "Cities such as Indore and Pune pair daily wet-waste door collection with decentralized aerobic composting and bio-CNG plants.",
                "outcome": "Keeps recyclable dry streams clean while generating fuel and urban compost.",
                "reference_url": "https://swm.cpcb.gov.in/",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "The world generated 1.05 billion tonnes of food waste in 2022 (60% from households, 28% from food services, and 12% from retail).",
                "source_name": "UNEP — Food Waste Index Report 2024",
                "year": 2024,
                "source_url": "https://www.unep.org/resources/publication/food-waste-index-report-2024",
            },
            {
                "stat": "Food loss and waste generate an estimated 8% to 10% of global greenhouse gas emissions.",
                "source_name": "UNEP — Food Waste Index Report 2024",
                "year": 2024,
                "source_url": "https://www.unep.org/resources/publication/food-waste-index-report-2024",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Composting always smells terrible and attracts rats.",
                "reality": "Only wet, airless piles with meat or oils smell sour. Covering plant scraps with dry browns keeps compost smelling like damp forest soil.",
            },
            {
                "myth": "Throwing food scraps in plastic bags inside organic bins is harmless.",
                "reality": "Conventional plastic bags do not compost; they shred into microplastic litter inside finished compost.",
            },
        ],
        "faqs": [
            {
                "question": "Can I compost in an apartment without a backyard?",
                "answer": "Yes—balcony terracotta pot composters, bokashi fermentation buckets, or compact worm bins (vermicompost) work well when kept covered and balanced with dry browns.",
            },
            {
                "question": "Can citrus peels and onions go into compost?",
                "answer": "In small amounts inside standard aerobic piles, yes; avoid overloading small earthworm bins with heavy citrus or spicy scraps.",
            },
        ],
        "glossary": [
            {
                "term": "Aerobic Composting",
                "definition": "Biological decomposition driven by oxygen-breathing microbes, producing carbon dioxide, heat, water, and stable humus without foul methane.",
            },
            {
                "term": "Carbon-to-Nitrogen Ratio (Greens vs. Browns)",
                "definition": "The balance between moist nitrogen-rich kitchen scraps ('greens') and dry carbon-rich leaves/cardboard ('browns').",
            },
            {
                "term": "Vermicomposting",
                "definition": "Composting using surface-dwelling composting worms (such as Eisenia fetida) to transform plant scraps into nutrient-rich worm castings.",
            },
        ],
        "official_references": [
            {
                "title": "Food Waste Index Report 2024",
                "organization": "United Nations Environment Programme (UNEP)",
                "url": "https://www.unep.org/resources/publication/food-waste-index-report-2024",
            },
            {
                "title": "Composting & Recycling Guidance",
                "organization": "U.S. Environmental Protection Agency (US EPA)",
                "url": "https://www.epa.gov/recycle",
            },
            {
                "title": "Solid Waste Management (SWM) Portal",
                "organization": "Central Pollution Control Board (CPCB India)",
                "url": "https://swm.cpcb.gov.in/",
            },
        ],
        "quiz": [
            {
                "question": "Why does organic food waste generate methane when buried inside conventional landfills?",
                "options": [
                    "It decomposes anaerobically (without oxygen) under compressed garbage.",
                    "Sunlight converts fruit peels directly into plastic.",
                    "Compost worms create methane when given oxygen.",
                ],
                "correct_index": 0,
                "explanation": "Without oxygen, anaerobic microbes produce methane gas; keeping compost aerated stops methane generation.",
            },
            {
                "question": "What fixes a compost bin that smells sour or attracts fruit flies?",
                "options": [
                    "Add more meat scraps and seal all air holes.",
                    "Mix in dry carbon 'browns' (leaves/shredded cardboard) and aerate the pile.",
                    "Pour household bleach inside the compost.",
                ],
                "correct_index": 1,
                "explanation": "Excess moisture and lack of oxygen cause sour odors; dry carbon browns restore airflow and absorb extra liquid.",
            },
            {
                "question": "Which item belongs in the 'Greens' (nitrogen) group rather than 'Browns'?",
                "options": [
                    "Fresh vegetable peels and coffee grounds.",
                    "Dry autumn leaves.",
                    "Shredded plain brown cardboard.",
                ],
                "correct_index": 0,
                "explanation": "Moist kitchen plant scraps and coffee grounds supply nitrogen, while dry leaves and cardboard provide carbon.",
            },
        ],
    },
    "hazardous-waste-management": {
        "slug": "hazardous-waste-management",
        "title": "Hazardous Waste Awareness: Safe Storage, Labeling & Certified Drop-Off",
        "category": "hazardous-waste",
        "language": "en",
        "translation_status": "human_reviewed",
        "status": "published",
        "summary": (
            "Recognize household hazardous products—paints, solvents, pesticides, "
            "mercury bulbs, and medical sharps—and isolate them safely for licensed disposal."
        ),
        "topic_introduction": (
            "Household hazardous waste (HHW) covers everyday products that are toxic, "
            "corrosive, flammable, reactive, or infectious when handled improperly. "
            "Examples include solvent-based paints, automotive oils, drain cleaners, "
            "pesticides, mercury thermometers and compact fluorescent bulbs (CFLs), expired "
            "medicines, and home medical sharps. Even small amounts poured down sinks, "
            "storm drains, or regular trash can poison groundwater, injure sanitation "
            "workers, or cause violent chemical reactions."
        ),
        "learning_objectives": [
            "Recognize the four core hazardous waste traits: ignitable, corrosive, reactive, and toxic.",
            "Store leftover hazardous items safely in original labeled containers inside leak-proof trays.",
            "Understand why incompatible chemicals (such as bleach and ammonia) must never be mixed.",
            "Locate certified municipal hazardous waste, pharmacy return, or licensed take-back facilities.",
        ],
        "definition_and_classification": (
            "Hazardous waste poses substantial or potential threats to public health or the "
            "environment due to ignitability (solvents, fuels), corrosivity (strong acids/alkalis), "
            "reactivity (aerosols, oxidizers, lithium cells), or toxicity (heavy metals, pesticides)."
        ),
        "sources_and_causes": [
            "Home renovations leaving leftover solvent paints, thinners, adhesives, and varnishes.",
            "Garage and garden maintenance (used motor oil, antifreeze, herbicides, pesticides).",
            "Household cleaning chemicals, mercury CFL lamps, and expired medicines/sharps.",
        ],
        "environmental_impacts": [
            "Drains and storm sewers discharge persistent toxins straight into rivers, wetlands, and aquifers.",
            "Leaking barrels or bottles in unlined landfills contaminate soil and drinking wells for decades.",
            "Kills beneficial bacteria inside municipal wastewater treatment plants.",
        ],
        "human_health_considerations": [
            "Mixing incompatible chemicals releases acute toxic gases (for example chlorine/chloramine fumes).",
            "Pressurized cans or flammable solvents can explode inside garbage collection compactors.",
            "Loose needles or broken mercury glass injure sanitation workers and household members.",
        ],
        "waste_lifecycle": [
            "1. Chemical manufacturing and hazard pictogram labeling.",
            "2. Household purchase and careful use following label directions.",
            "3. Safe sealed temporary storage in original container.",
            "4. Delivery to licensed Household Hazardous Waste (HHW) depot, pharmacy, or domestic-hazardous collection stream.",
            "5. Controlled chemical neutralization, mercury recovery, or licensed high-temperature treatment.",
        ],
        "prevention_methods": [
            "Choose non-toxic cleaning alternatives where safe and buy exact small quantities of paint or solvents.",
            "Read hazard labels before buying so you know local disposal rules beforehand.",
            "Share leftover sealed water-based paint with community projects if permitted.",
        ],
        "universal_principles": [
            "Never pour paints, solvents, motor oil, or pesticides down household sinks, toilets, or street storm drains.",
            "Never mix leftover chemicals together—for example, mixing bleach and ammonia creates lethal gases.",
            "Keep hazardous items in their original labeled containers so licensed handlers know exact chemical contents.",
            "Medical sharps (needles, lancets) must go into rigid, puncture-proof containers to protect collection crews.",
        ],
        "practical_actions": [
            "Buy only the amount of paint, cleaner, or garden chemical needed for the job.",
            "Store leftover hazardous products upright inside a leak-proof secondary tray away from children, pets, and heat.",
            "Return expired medicines to pharmacy take-back kiosks where supported locally, rather than flushing them.",
        ],
        "safety_notes": [
            "If a mercury thermometer or CFL bulb breaks indoors, ventilate the room, avoid vacuuming mercury droplets, and follow official cleanup guidance.",
            "Do not place pressurized aerosol cans, propane cylinders, or reactive chemicals in regular trash compactors.",
        ],
        "images": [
            {
                "image_url": None,
                "alt_text": "Labeled household hazardous items stored upright inside a leak-proof tray awaiting certified drop-off.",
                "caption": "Keep hazardous containers sealed, upright, and clearly labeled until municipal collection day.",
                "source_url": None,
                "license": "Verified open-license photography pending attribution",
                "media_status": "pending_verified_media",
            }
        ],
        "tutorial_steps": [
            {
                "step_number": 1,
                "title": "Spot Hazard Warning Labels",
                "instruction": "Check containers for words like Danger, Poison, Flammable, Corrosive, or chemical hazard pictograms before discarding.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo showing hazard warning symbols on household chemical packaging.",
                    "caption": "Step 1: Read labels before ever putting chemical items in household bins.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 2,
                "title": "Keep Original Labels & Tight Seals",
                "instruction": "Leave products in their original bottles—never decant chemicals into unlabeled drink bottles or mix different liquids together.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo verifying an intact original chemical container lid and label.",
                    "caption": "Step 2: Preserve original packaging and labels so facility staff know what is inside.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 3,
                "title": "Contain Leaks & Isolate Sharps Safely",
                "instruction": "Place liquid containers upright inside a sturdy plastic tub or cardboard box lined with absorbent material; seal needles in a rigid puncture-resistant sharps container.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo placing sealed containers inside a secondary leak-containment tray.",
                    "caption": "Step 3: Use secondary leak trays and rigid sharps containers to protect handlers.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
            {
                "step_number": 4,
                "title": "Deliver to Certified Hazardous Collection Facilities",
                "instruction": "Check your municipality's hazardous drop-off center, pharmacy medicine take-back, or hardware-store bulb/paint collection program.",
                "image": {
                    "image_url": None,
                    "alt_text": "Tutorial photo showing safe hand-off at a municipal hazardous waste collection facility.",
                    "caption": "Step 4: Transport sealed items upright in your vehicle trunk to a licensed depot.",
                    "source_url": None,
                    "license": "Verified open-license photography pending attribution",
                    "media_status": "pending_verified_media",
                },
            },
        ],
        "diagrams": [
            {
                "image_url": "/static/images/diagrams/hazardous-waste-containment.svg",
                "alt_text": "Four-stage hazardous waste safety diagram showing Identify Hazards, Keep Original Seal without mixing, Safe Storage in cool upright trays, and Licensed Depot drop-off.",
                "caption": "SMSI Visual Guide: Four-Stage Hazardous Waste Containment Flow (CC BY 4.0).",
                "source_url": "/static/images/diagrams/hazardous-waste-containment.svg",
                "license": "CC BY 4.0 — SMSI Original Educational Infographic",
                "media_status": "verified",
            }
        ],
        "videos": [
            {
                "video_url": None,
                "title": "Household Hazardous Waste: Safe Storage & Why Drain Disposal Harms Water",
                "source": "Pending verified open-license educational video source",
                "duration": "4–5 min (planned)",
                "media_status": "pending_verified_media",
            }
        ],
        "waste_hierarchy_guidance": {
            "reduce": "Choose non-toxic cleaners (like simple soap, vinegar, or baking soda where appropriate) and purchase exact small paint sizes.",
            "reuse": "Donate unopened, usable leftover latex paint or hardware supplies to local community theater, school, or repair groups if permitted.",
            "repair": "Maintain appliances, batteries, and heating equipment regularly to prevent chemical leaks and premature replacement.",
            "recycle": "Only specialized certified facilities can safely recover used motor oil, mercury lamps, and lead-acid batteries—never mix them into home recycling.",
            "disposal": "Use official municipal hazardous waste collection events, domestic-hazardous municipal streams, or pharmacy medicine take-back bins.",
        },
        "case_studies": [
            {
                "title": "Basel Convention Hazardous Waste Control System",
                "location": "Global Treaty (UNEP)",
                "summary": "Establishes strict Prior Informed Consent procedures so hazardous wastes cannot be dumped across international borders without technical capacity to treat them safely.",
                "outcome": "Protects developing regions from unauthorized toxic waste shipments.",
                "reference_url": "https://www.basel.int/",
            },
            {
                "title": "RCRA Cradle-to-Grave Hazardous Waste Framework",
                "location": "United States (US EPA)",
                "summary": "Tracks hazardous waste from generation through transport, treatment, storage, and disposal while guiding communities on Household Hazardous Waste (HHW) collection.",
                "outcome": "Prevents groundwater contamination from unlined chemical dumping.",
                "reference_url": "https://www.epa.gov/hw",
            },
        ],
        "facts_and_statistics": [
            {
                "stat": "Without improved waste and hazardous control infrastructure, global annual hidden costs from waste pollution, health impacts, and climate change are projected to rise from $361 billion (2020) to $640.3 billion by 2050.",
                "source_name": "UNEP & ISWA — Global Waste Management Outlook 2024",
                "year": 2024,
                "source_url": "https://wedocs.unep.org/handle/20.500.11822/44939",
            },
            {
                "stat": "Under US EPA RCRA rules, hazardous waste is regulated across four characteristics: ignitability, corrosivity, reactivity, and toxicity.",
                "source_name": "U.S. Environmental Protection Agency (US EPA)",
                "year": 2024,
                "source_url": "https://www.epa.gov/hw",
            },
        ],
        "common_misconceptions": [
            {
                "myth": "Flushing expired medicines or pouring solvents down the sink dilutes them harmlessly.",
                "reality": "Sewage treatment plants are not built to filter pharmaceutical compounds or strong solvents, which pass into rivers and aquatic life.",
            },
            {
                "myth": "Vacuuming up a broken fluorescent light bulb cleans mercury safely.",
                "reality": "Vacuuming heats and spreads mercury vapor throughout the room; ventilate and wipe carefully with damp paper towels/sticky tape into a sealed jar.",
            },
        ],
        "faqs": [
            {
                "question": "Are empty paint cans hazardous waste?",
                "answer": "Rules differ by country and paint type (water-based latex vs oil/solvent paint). Check your local municipal hazardous depot rules before discarding.",
            },
            {
                "question": "Why should I never pour used motor oil onto weeds or dirt roads?",
                "answer": "Used motor oil carries heavy metals and carcinogenic hydrocarbons that seep straight into groundwater aquifers.",
            },
        ],
        "glossary": [
            {
                "term": "Household Hazardous Waste (HHW)",
                "definition": "Leftover household products containing corrosive, toxic, ignitable, or reactive ingredients requiring special handling.",
            },
            {
                "term": "Cradle-to-Grave Management",
                "definition": "Tracking hazardous waste continuously from its creation until final certified treatment or containment.",
            },
            {
                "term": "Secondary Containment",
                "definition": "A leak-proof tray or outer bin placed under chemical containers so spills cannot reach floors or drains.",
            },
        ],
        "official_references": [
            {
                "title": "Hazardous Waste & RCRA Program",
                "organization": "U.S. Environmental Protection Agency (US EPA)",
                "url": "https://www.epa.gov/hw",
            },
            {
                "title": "Basel Convention Official Portal",
                "organization": "Secretariat of the Basel Convention (UNEP)",
                "url": "https://www.basel.int/",
            },
            {
                "title": "Waste & Recycling Guidance",
                "organization": "UK Government (GOV.UK)",
                "url": "https://www.gov.uk/environment/waste-and-recycling",
            },
        ],
        "quiz": [
            {
                "question": "Why must you NEVER mix leftover household cleaning chemicals together in one jug for disposal?",
                "options": [
                    "Mixing incompatible chemicals (such as bleach and ammonia) can release dangerous toxic gases or heat.",
                    "It turns the chemicals into safe drinking water.",
                    "It improves standard compost soil quality.",
                ],
                "correct_index": 0,
                "explanation": "Chemical incompatibilities can generate toxic chlorine or chloramine gases, heat, or pressure explosions inside closed jugs.",
            },
            {
                "question": "How should medical needles or lancets (sharps) be prepared before disposal?",
                "options": [
                    "Dropped loose inside a thin plastic grocery bag.",
                    "Placed inside a rigid, puncture-resistant, clearly sealed container per local health/municipal rules.",
                    "Flushed down the toilet.",
                ],
                "correct_index": 1,
                "explanation": "Rigid puncture-proof containment protects waste workers, family members, and sanitation crews from accidental needle-stick injuries.",
            },
            {
                "question": "What is the safest rule for leftover solvent paint or pesticides?",
                "options": [
                    "Pour them slowly down a street storm drain during rain.",
                    "Keep them in original labeled containers and take them to a certified hazardous waste facility.",
                    "Burn them in a backyard barrel.",
                ],
                "correct_index": 1,
                "explanation": "Storm drains carry pollutants straight to rivers and groundwater; certified depots neutralize or recover toxins safely.",
            },
        ],
    },
}
