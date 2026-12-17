"""
Verified Educational Media Catalog for SMSI Education Hub.

Contains strictly verified, locally hosted open-license photographs
(Wikimedia Commons CC0 / Public domain / CC BY / CC BY-SA) and verified
educational video resources across all 11 published SMSI learning modules.

Steps without a verified instruction-specific photograph intentionally retain
``"pending_verified_media"`` so incomplete slots stay transparently labeled
rather than displaying stretched, decorative, or unverified imagery.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

MEDIA_VERIFIED_DATE = "2026-12-17"


def _verified_photo(
    *,
    local_asset: str,
    alt_text: str,
    caption: str,
    source_url: str,
    author: str,
    license_name: str,
    width: int,
    height: int,
    source_name: str = "Wikimedia Commons",
    verified_date: str = MEDIA_VERIFIED_DATE,
) -> dict[str, Any]:
    """Build a normalized, attribution-complete photograph metadata dictionary."""
    attribution_text = f"{author} via {source_name} ({license_name})"
    return {
        "image_url": local_asset,
        "local_asset": local_asset,
        "alt_text": alt_text,
        "caption": caption,
        "source_url": source_url,
        "source_name": source_name,
        "author": author,
        "license": license_name,
        "attribution_text": attribution_text,
        "verified_date": verified_date,
        "width": width,
        "height": height,
        "media_status": "verified",
    }


def _verified_video(
    *,
    video_id: str,
    title: str,
    source: str,
    duration: str,
    description: str,
    language: str = "en",
    embed_allowed: bool = True,
    verified_date: str = MEDIA_VERIFIED_DATE,
) -> dict[str, Any]:
    """Build a normalized educational video resource entry with safe embed metadata."""
    watch_url = f"https://www.youtube.com/watch?v={video_id}"
    embed_url = f"https://www.youtube-nocookie.com/embed/{video_id}" if embed_allowed else None
    return {
        "video_url": watch_url,
        "embed_url": embed_url,
        "embed_allowed": embed_allowed,
        "title": title,
        "source": source,
        "duration": duration,
        "language": language,
        "description": description,
        "verified_date": verified_date,
        "media_status": "verified",
    }


EDUCATION_MEDIA_CATALOG: dict[str, dict[str, Any]] = {
    "waste-reduction-fundamentals": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/waste-reduction-fundamentals/zero-waste-bulk-refill.jpg",
                alt_text="Zero-waste grocery store aisle with bulk dry-food gravity dispensers for refillable containers.",
                caption="Bulk dry-goods refill aisle allowing shoppers to reuse containers and eliminate single-use packaging before waste is generated.",
                source_url="https://commons.wikimedia.org/wiki/File:Zero_waste_section_in_Gimsel,_de_Groene_Passage_2024-12-03.jpg",
                author="Andy Li",
                license_name="CC0",
                width=960,
                height=723,
            ),
            _verified_photo(
                local_asset="/static/images/education/waste-reduction-fundamentals/reusable-grocery-totes.jpg",
                alt_text="Three woven durable reusable grocery delivery tote bags standing on an entryway step.",
                caption="Durable woven polypropylene reusable grocery totes designed to replace dozens of single-use checkout carrier bags.",
                source_url="https://commons.wikimedia.org/wiki/File:20200528_freshdirect_-_touchless_delivery_shoot_J2A0172_COMP.jpg",
                author="John J. Kelly III",
                license_name="CC BY-SA 4.0",
                width=960,
                height=960,
            ),
        ],
        "tutorial_step_images": {},
        "videos": [
            _verified_video(
                video_id="kc_icBPWoQo",
                title="1. Eliminate Waste and Pollution",
                source="Ellen MacArthur Foundation",
                duration="3 min 15 sec",
                description="Explains the foundational circular economy principle of upstream design to prevent waste and pollution before materials become discards.",
            ),
        ],
    },
    "plastic-waste-management": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/plastic-waste-management/plastic-hero-resin-symbols.jpg",
                alt_text="Close-up of the base of a plastic bottle showing the 04 PE-LD resin recycling mark and packaging symbols.",
                caption="Real-world packaging base showing the molded resin identification mark (04 PE-LD / LDPE) used to identify low-density polyethylene packaging.",
                source_url="https://commons.wikimedia.org/wiki/File:4_PAO_12M_2007-07-12.jpg",
                author="Trounce",
                license_name="CC BY-SA 3.0",
                width=960,
                height=720,
            ),
        ],
        "tutorial_step_images": {
            # Step 1 ("Empty & Rinse Food Containers") remains pending_verified_media until a rinsing photo is sourced.
            2: _verified_photo(
                local_asset="/static/images/education/plastic-waste-management/plastic-step2-hdpe-code.jpg",
                alt_text="Close-up photograph of a #2 HDPE chasing-arrows resin identification code molded into dense plastic.",
                caption="Step 2: Locate the molded triangle resin number (such as #2 HDPE shown here) to verify polymer type against local rules.",
                source_url="https://commons.wikimedia.org/wiki/File:2_(HDPE)_resin_identification_code_and_screw_on_a_playground.jpg",
                author="Iketsi",
                license_name="CC BY-SA 4.0",
                width=960,
                height=719,
            ),
            3: _verified_photo(
                local_asset="/static/images/education/plastic-waste-management/plastic-step3-caps-separation.jpg",
                alt_text="Assorted clean plastic bottle screw caps separated from beverage bottles.",
                caption="Step 3: Separate incompatible bottle caps, rings, or wraps when municipal processors sort caps and bottle bodies separately.",
                source_url="https://commons.wikimedia.org/wiki/File:Bottle_caps_2.jpg",
                author="ProjectManhattan",
                license_name="CC BY-SA 3.0",
                width=960,
                height=540,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/plastic-waste-management/plastic-step4-clean-collection.jpg",
                alt_text="Clearly labeled store collection boxes for clean separated cans, foam food trays, and paper cartons.",
                caption="Step 4: Place rinsed, drained containers into labeled clean drop-off collection kiosks according to local material guidelines.",
                source_url="https://commons.wikimedia.org/wiki/File:Recycling_boxes_of_Aluminum_cans_and_Foam_trays_and_Milk_cartons_in_Japan_2007.jpg",
                author="Gilgongo",
                license_name="CC BY 2.0",
                width=960,
                height=720,
            ),
        },
        "videos": [
            _verified_video(
                video_id="zO3jFKiqmHo",
                title="How Plastic Recycling Actually Works",
                source="Reactions",
                duration="3 min 51 sec",
                description="Explains the polymer chemistry behind resin codes #1-#7, mechanical versus chemical recycling, and why sorting cleanliness limits quality recovery.",
            ),
        ],
    },
    "electronic-waste-safety": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/electronic-waste-safety/ewaste-hero-circuit-boards.jpg",
                alt_text="Shredded printed circuit boards showing copper traces, capacitors, and mounted chips from discarded electronics.",
                caption="Discarded printed circuit boards recovered from waste electronics containing copper, trace precious metals, and hazardous solder fractions.",
                source_url="https://commons.wikimedia.org/wiki/File:Recycled_Electronics_-_Circuit_Boards_(48659415958).jpg",
                author="Tony Webster from Minneapolis, Minnesota, United States",
                license_name="CC BY 2.0",
                width=960,
                height=640,
            ),
            _verified_photo(
                local_asset="/static/images/education/electronic-waste-safety/ewaste-gallery-fractions.jpg",
                alt_text="Mechanically separated non-magnetic and magnetic metallic crystal fractions from processed e-waste.",
                caption="Separated magnetic and non-magnetic metallic components isolated during formal industrial e-waste disassembly.",
                source_url="https://commons.wikimedia.org/wiki/File:Electronic_junk_separation_in_view_of_recycling_5.jpg",
                author="Syced",
                license_name="CC0",
                width=960,
                height=1275,
            ),
        ],
        "tutorial_step_images": {
            1: _verified_photo(
                local_asset="/static/images/education/electronic-waste-safety/ewaste-step1-repair-lab.jpg",
                alt_text="Technician wearing an anti-static wrist strap repairing a smartphone assembly on an ESD bench.",
                caption="Step 1: Prioritize safe diagnostics and component repair on an ESD-safe workspace before retiring repairable devices.",
                source_url="https://commons.wikimedia.org/wiki/File:Repair_Lab_(48115787881).jpg",
                author="Redaktion NdW",
                license_name="CC BY 2.0",
                width=960,
                height=641,
            ),
            2: _verified_photo(
                local_asset="/static/images/education/electronic-waste-safety/ewaste-step2-factory-reset.png",
                alt_text="Smartphone recovery menu highlighting the Wipe data/factory reset option before transfer or recycling.",
                caption="Step 2: Back up data and execute a complete device factory reset so personal credentials never leave your control.",
                source_url="https://commons.wikimedia.org/wiki/File:Samsung_Galaxy_A02s,_in_recovery_mode,_with_Factory_reset_option_selected.png",
                author="Paowee",
                license_name="CC BY-SA 4.0",
                width=960,
                height=956,
            ),
            # Step 3 ("Tape Exposed Battery Terminals") remains pending_verified_media until a verified terminal-taping photograph is sourced.
            4: _verified_photo(
                local_asset="/static/images/education/electronic-waste-safety/ewaste-step4-weee-return.jpg",
                alt_text="Dedicated retail WEEE e-waste return cabinet with separate slots for small electronics, batteries, and fluorescent lamps.",
                caption="Step 4: Deposit end-of-life electronics and lamps at authorized WEEE or producer take-back collection cabinets instead of trash bins.",
                source_url="https://commons.wikimedia.org/wiki/File:E-AVFALL_retur_av_elektriske_produkter_elektronikk_lysp%C3%A6rer_batterier_lysstoffr%C3%B8r_(E-waste_return_of_electrical_products_batteries)_Vi_bryr_oss_om_milj%C3%B8et_Avfallsdunk_(waste_bin)_Spar_(grocery_store)_Tj%C3%B8me_NORWAY_2026-08-15_IMG_994.jpg",
                author="Wolfmann",
                license_name="CC BY-SA 4.0",
                width=960,
                height=1280,
            ),
        },
        "videos": [
            _verified_video(
                video_id="tvL4hQEJD-I",
                title="Season 3, Episode 07- E-Waste Recycling: Moving from Challenges to Solutions",
                source="Karo Sambhav",
                duration="54 min 52 sec",
                description="Examines responsible Extended Producer Responsibility (EPR) take-back channels, formal versus informal dismantling hazards, and material recovery solutions.",
            ),
        ],
    },
    "composting-organic-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/composting-organic-waste/compost-hero-sso-collection.jpg",
                alt_text="Household kitchen food scrap caddy being emptied directly into a green organics and yard debris collection cart.",
                caption="Source-separated kitchen organics and yard trimmings kept free of plastics and glass prior to aerobic composting.",
                source_url="https://commons.wikimedia.org/wiki/File:Food_Scraps_and_Yard_Debris_Collection_in_Portland_2010_by_Tim_Jewett.JPG",
                author="Tim Jewett",
                license_name="CC BY-SA 2.5",
                width=960,
                height=1440,
            ),
        ],
        "tutorial_step_images": {
            1: _verified_photo(
                local_asset="/static/images/education/composting-organic-waste/compost-step1-kitchen-greens.jpg",
                alt_text="Fresh vegetable trimmings, fruit cores, eggshells, and coffee grounds collected inside a countertop compost caddy.",
                caption="Step 1: Collect clean nitrogen-rich kitchen greens such as peels, tea leaves, and coffee grounds in a vented caddy.",
                source_url="https://commons.wikimedia.org/wiki/File:Nothing_will_be_wasted!_Kitchen_scraps_for_compost!.jpg",
                author="Anna.Massini",
                license_name="CC BY-SA 4.0",
                width=960,
                height=1008,
            ),
            2: _verified_photo(
                local_asset="/static/images/education/composting-organic-waste/compost-step2-browns-bins.jpg",
                alt_text="Wire leaf-mold cage filled with brown dry leaves beside wooden multi-bay composting bins.",
                caption="Step 2: Balance wet greens with dry carbon-rich brown materials such as dried leaves and woody prunings to prevent odor.",
                source_url="https://commons.wikimedia.org/wiki/File:Compost_bins_at_Boreham,_Essex,_England.jpg",
                author="Acabashi",
                license_name="CC BY-SA 4.0",
                width=960,
                height=540,
            ),
            3: _verified_photo(
                local_asset="/static/images/education/composting-organic-waste/compost-step3-turning-pile.jpg",
                alt_text="Gardener turning an outdoor wooden pallet compost heap with a garden fork to introduce oxygen.",
                caption="Step 3: Turn and fluff the compost pile periodically so aerobic microbes receive oxygen and decompose scraps evenly.",
                source_url="https://commons.wikimedia.org/wiki/File:Turning_a_compost_pile.jpeg",
                author="User:quadell",
                license_name="CC BY-SA 3.0",
                width=960,
                height=1280,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/composting-organic-waste/compost-step4-sieved-humus.jpg",
                alt_text="Wheelbarrow holding dark, crumbly, sieved mature compost with a garden trowel.",
                caption="Step 4: After curing, screen and harvest dark, crumbly, earthy-smelling compost ready to enrich soil structure.",
                source_url="https://commons.wikimedia.org/wiki/File:Compost_after_sieving,_ready_for_application_(8916542948).jpg",
                author="SuSanA Secretariat",
                license_name="CC BY 2.0",
                width=960,
                height=720,
            ),
        },
        "videos": [
            _verified_video(
                video_id="ZtMsEylZvqw",
                title="Compost Making, balancing green & brown or nitrogen & carbon",
                source="Charles Dowding",
                duration="22 min 38 sec",
                description="Demonstrates balancing carbon-rich browns and nitrogen-rich greens, managing moisture and air flow, and troubleshooting odorless hot composting.",
            ),
        ],
    },
    "hazardous-waste-management": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/hazardous-waste-management/hazmat-hero-epa-hhw.jpg",
                alt_text="Stacked household paint pails, adhesive buckets, and solvent jugs staged cleanly during a US EPA HHW collection.",
                caption="Household paints, coatings, adhesives, and chemical containers staged safely for certified Household Hazardous Waste collection.",
                source_url="https://commons.wikimedia.org/wiki/File:December_3,_2012_%E2%80%93_Household_Hazardous_Waste_separated_for_proper_disposal_(8268772840).jpg",
                author="USEPA Environmental-Protection-Agency",
                license_name="Public domain",
                width=960,
                height=640,
            ),
        ],
        "tutorial_step_images": {
            # Step 1 ("Spot Hazard Warning Labels") remains pending_verified_media until a real labeled chemical bottle photo is sourced.
            2: _verified_photo(
                local_asset="/static/images/education/hazardous-waste-management/hazmat-step2-original-containers.jpg",
                alt_text="Small household hazardous chemical containers, paint cans, and bottles kept sealed with original product labels intact.",
                caption="Step 2: Never decant household chemicals into unmarked food or drink bottles; keep products tightly sealed in original containers.",
                source_url="https://commons.wikimedia.org/wiki/File:Klein_gevaarlijk_afval_A.jpg",
                author="Wouter Hagens",
                license_name="CC BY-SA 3.0",
                width=960,
                height=720,
            ),
            3: _verified_photo(
                local_asset="/static/images/education/hazardous-waste-management/hazmat-step3-sharps-containment.jpg",
                alt_text="Rigid red and yellow puncture-resistant containers with biohazard and fill-line labels for safe sharps containment.",
                caption="Step 3: Isolate dangerous household sharps and leaky containers inside rigid, clearly marked containment vessels before transport.",
                source_url="https://commons.wikimedia.org/wiki/File:Improperly_Discarded_%E2%80%98Sharps%E2%80%99_Can_Be_Dangerous_(6322401410).jpg",
                author="The U.S. Food and Drug Administration",
                license_name="Public domain",
                width=960,
                height=640,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/hazardous-waste-management/hazmat-step4-hhw-facility.jpg",
                alt_text="Trained personnel in PPE sorting delivered chemicals inside a covered municipal Household Hazardous Waste facility.",
                caption="Step 4: Deliver separated hazardous items to certified municipal HHW drop-off facilities staffed by trained handlers.",
                source_url="https://commons.wikimedia.org/wiki/File:North_Seattle_Household_Hazardous_Waste_Collection_Facility_01.jpg",
                author="Joe Mabel",
                license_name="CC BY-SA 3.0",
                width=960,
                height=638,
            ),
        },
        "videos": [
            _verified_video(
                video_id="stoXoUqNnoQ",
                title="EPA Hazardous Waste Types and Identification Process",
                source="TRADESAFE",
                duration="4 min 25 sec",
                description="Reviews how hazardous wastes are classified by ignitability, corrosivity, reactivity, and toxicity characteristics to guide safe isolation.",
            ),
        ],
    },
    "solid-municipal-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/solid-municipal-waste/msw-hero-segregated-bins.jpg",
                alt_text="Four street-side color-coded municipal waste containers separating glass, paper, packaging recyclables, and residual waste.",
                caption="Curbside multi-stream municipal bins illustrating source segregation into glass, paper, packaging, and residual streams.",
                source_url="https://commons.wikimedia.org/wiki/File:Recycling_Containers_and_Waste_Container.jpg",
                author="Daniel Capilla",
                license_name="CC BY-SA 4.0",
                width=960,
                height=720,
            ),
        ],
        "tutorial_step_images": {
            1: _verified_photo(
                local_asset="/static/images/education/solid-municipal-waste/msw-step1-bin-audit.jpg",
                alt_text="Educational sorting display comparing items that belong in compost versus landfill-only residual bins.",
                caption="Step 1: Audit daily discards by sorting compostable fiber and clean recyclables away from mixed residual landfill streams.",
                source_url="https://commons.wikimedia.org/wiki/File:Compost_vs._Landfill.jpg",
                author="Justin Morgan",
                license_name="CC BY-SA 2.0",
                width=960,
                height=720,
            ),
            2: _verified_photo(
                local_asset="/static/images/education/solid-municipal-waste/msw-step2-dry-paper.jpg",
                alt_text="Clean, dry, flat-stacked used newspapers and printed paper prepared for paper recycling.",
                caption="Step 2: Keep dry paper, cardboard, and packaging free from grease and liquids so fiber quality stays high for mills.",
                source_url="https://commons.wikimedia.org/wiki/File:Altpapier.jpg",
                author="original photo: Fix 1998 reworked by Suhadi Sadono",
                license_name="CC BY-SA 3.0",
                width=960,
                height=720,
            ),
            3: _verified_photo(
                local_asset="/static/images/education/solid-municipal-waste/msw-step3-collection-truck.jpg",
                alt_text="Municipal collection vehicle supporting split neighborhood sorting routes.",
                caption="Step 3: Check local municipality or hauler rules because truck compaction and stream groupings vary across cities.",
                source_url="https://commons.wikimedia.org/wiki/File:Recology_Lodal_Garbage_Truck_14425_in_San_Francisco.jpg",
                author="Dllu",
                license_name="CC BY-SA 4.0",
                width=960,
                height=410,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/solid-municipal-waste/msw-step4-hazmat-vehicle.jpg",
                alt_text="Mobile municipal hazardous waste collection truck displaying hazard diamond placards in Weimar, Germany.",
                caption="Step 4: Keep chemicals, paints, and batteries out of household carts and route them to mobile or fixed hazardous collections.",
                source_url="https://commons.wikimedia.org/wiki/File:Hazardous_waste_collection_vehicle,_Weimar,_Germany_Jun_15,_2023_12-30-16_PM.jpeg",
                author="KaiKemmann",
                license_name="CC BY-SA 4.0",
                width=960,
                height=1349,
            ),
        },
        "videos": [
            _verified_video(
                video_id="NYux4-KIY1o",
                title="How Recycling Works: Behind the Scenes at the MRF",
                source="CSWD",
                duration="6 min 29 sec",
                description="Takes viewers inside a Material Recovery Facility (MRF) to show how conveyors, air classifiers, magnets, and optical sorters separate mixed dry recyclables.",
            ),
        ],
    },
    "biomedical-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/biomedical-waste/biomed-hero-sharps-box.jpg",
                alt_text="Yellow rigid biomedical sharps disposal container with red locking lid and visible Do not fill above this line warning.",
                caption="Rigid puncture-resistant clinical sharps disposal container showing a clear maximum fill line to prevent needlestick injuries.",
                source_url="https://commons.wikimedia.org/wiki/File:Container_for_medical_sharp_and_infectious_waste.jpg",
                author="Stefan Bellini",
                license_name="CC0",
                width=960,
                height=1280,
            ),
        ],
        "tutorial_step_images": {
            # Step 1 ("Separate Non-Hazardous Packaging Immediately") remains pending_verified_media until a verified clinical packaging separation photo is sourced.
            2: _verified_photo(
                local_asset="/static/images/education/biomedical-waste/biomed-step2-rigid-sharps.jpg",
                alt_text="Three rigid clinical sharps disposal boxes with secure apertures for dropping used needles without recapping.",
                caption="Step 2: Drop used needles and lancets immediately into puncture-proof rigid sharps containers without bending or recapping.",
                source_url="https://commons.wikimedia.org/wiki/File:Agobox.jpg",
                author="A7N8X",
                license_name="CC BY-SA 3.0",
                width=960,
                height=822,
            ),
            3: _verified_photo(
                local_asset="/static/images/education/biomedical-waste/biomed-step3-coded-medical-bin.jpg",
                alt_text="Hospital infectious biomedical waste receptacle stamped with standardized waste code 18 01 03*.",
                caption="Step 3: Follow color-coded and waste-code-labeled clinical segregation bins so infectious waste stays separate from general trash.",
                source_url="https://commons.wikimedia.org/wiki/File:045_Special_waste_bin_for_biohazardous_or_infectious_medical_waste_in_Poland_-_Odpady_Medyczne_Zaka%C5%BAne.jpg",
                author="Marek Ślusarczyk ( Tupungato ) Photo portfolio",
                license_name="CC BY 3.0",
                width=960,
                height=720,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/biomedical-waste/biomed-step4-cdc-disposal.png",
                alt_text="Gloved healthcare staff placing used examination gloves inside a foot-pedal red biohazard waste receptacle.",
                caption="Step 4: Route infectious gloves and contaminated consumables through lined, foot-operated biohazard containers for licensed treatment.",
                source_url="https://commons.wikimedia.org/wiki/File:Biohazard_disposal_bin.png",
                author="Kimberly Smith and Christine Ford, CDC",
                license_name="Public domain",
                width=960,
                height=718,
            ),
        },
        "videos": [
            _verified_video(
                video_id="khi9QwgfPhU",
                title="WHO’s Science in 5 on COVID -19: Medical waste",
                source="World Health Organization (WHO)",
                duration="5 min 14 sec",
                description="World Health Organization experts explain why medical waste surges harm public health when mismanaged and how safe healthcare waste segregation reduces risk.",
            ),
        ],
    },
    "construction-demolition-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/construction-demolition-waste/cd-hero-sorting-debris.jpg",
                alt_text="Piles of broken concrete, masonry brick, ceramic tiles, and construction rubble on a demolition site.",
                caption="Mixed construction and demolition debris requiring pre-demolition hazard screening and source separation of inert mineral fractions.",
                source_url="https://commons.wikimedia.org/wiki/File:Construction_waste_HK.jpg",
                author="Waydwaid",
                license_name="CC BY 4.0",
                width=960,
                height=720,
            ),
        ],
        "tutorial_step_images": {
            1: _verified_photo(
                local_asset="/static/images/education/construction-demolition-waste/cd-step1-asbestos-warning.jpg",
                alt_text="Warning sign reading Danger Asbestos Wear Assigned Protective Equipment Only posted at a remediation site.",
                caption="Step 1: Screen structures for asbestos, lead paint, and PCB ballasts before demolition so toxic fibers never contaminate clean rubble.",
                source_url="https://commons.wikimedia.org/wiki/File:Asbestos_dump_hazard_sign.jpg",
                author="Hollingsworth John and Karen, U.S. Fish and Wildlife Service",
                license_name="Public domain",
                width=960,
                height=635,
            ),
            # Step 2 ("Soft-Strip Reusable Fixtures") remains pending_verified_media until a verified fixture salvage photo is sourced.
            3: _verified_photo(
                local_asset="/static/images/education/construction-demolition-waste/cd-step3-scrap-metal.jpg",
                alt_text="Sorted scrap steel and metal demolition beams piled for recycling at a metal recovery yard.",
                caption="Step 3: Separate structural scrap steel and non-ferrous metals from mineral concrete, brick, and clean timber.",
                source_url="https://commons.wikimedia.org/wiki/File:Pile_of_metal_at_Northern_Metal_Recycling,_North_Minneapolis_(29432654762).jpg",
                author="Tony Webster from Minneapolis, Minnesota",
                license_name="CC BY-SA 2.0",
                width=960,
                height=646,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/construction-demolition-waste/cd-step4-crushed-aggregate.jpg",
                alt_text="Crusher conveyor stacking a large stockpile of recycled crushed concrete aggregate beside a wheel loader.",
                caption="Step 4: Crushed, screened concrete rubble becomes certified recycled granular aggregate for road sub-bases and structural fill.",
                source_url="https://commons.wikimedia.org/wiki/File:Crushed_Concrete_Granular_Fill.jpg",
                author="ChicagoConcrete , Chicagoland Concrete, Inc., http://www.chicagolandconcrete.com",
                license_name="CC BY-SA 3.0",
                width=960,
                height=768,
            ),
        },
        "videos": [
            _verified_video(
                video_id="qH86sKMFKf8",
                title="Construction Waste Recycling into Aggregates | Demolition Waste Processing Plant",
                source="Factory Flow",
                duration="17 min 12 sec",
                description="Follows crushing, magnetic steel extraction, air classification, and vibrating screening that turn demolition rubble into graded construction aggregates.",
            ),
        ],
    },
    "agricultural-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/agricultural-waste/agri-hero-rice-straw-baling.jpg",
                alt_text="Tractor mechanically baling dry harvested rice straw across a sunlit farm field.",
                caption="Mechanized harvesting and baling of rice straw turning post-harvest biomass into reusable fodder, bedding, or bio-energy feedstock instead of open burning.",
                source_url="https://commons.wikimedia.org/wiki/File:Work_of_rice_straw_baling_in_Minamitaku.jpg",
                author="Pekachu",
                license_name="CC BY-SA 4.0",
                width=960,
                height=720,
            ),
        ],
        "tutorial_step_images": {
            1: _verified_photo(
                local_asset="/static/images/education/agricultural-waste/agri-step1-plastic-mulch.jpg",
                alt_text="Agricultural field covered in linear rows of synthetic plastic mulch film between soil ridges.",
                caption="Step 1: Collect and separate synthetic plastic mulch films and twine away from biodegradable crop residues after harvest.",
                source_url="https://commons.wikimedia.org/wiki/File:Field_under_plastic_mulch_film_-_geograph.org.uk_-_3955031.jpg",
                author="Stephen Middlemiss",
                license_name="CC BY-SA 2.0",
                width=960,
                height=639,
            ),
            2: _verified_photo(
                local_asset="/static/images/education/agricultural-waste/agri-step2-wheat-straw-bales.jpg",
                alt_text="Rectangular bales of harvested wheat straw spread across a golden post-harvest agricultural field.",
                caption="Step 2: Retain crop stubble and baled straw for protective soil mulching, livestock bedding, or carbon-rich co-composting.",
                source_url="https://commons.wikimedia.org/wiki/File:Wheat_straw_bales_in_a_field_north_of_Tipp%27s_End_-_geograph.org.uk_-_7888189.jpg",
                author="Tim Heaton",
                license_name="CC BY-SA 2.0",
                width=960,
                height=641,
            ),
            3: _verified_photo(
                local_asset="/static/images/education/agricultural-waste/agri-step3-biogas-lagoon.jpg",
                alt_text="Covered agricultural anaerobic biogas lagoon capturing methane gas beside dairy barns.",
                caption="Step 3: Capture methane and recover nutrient-rich digestate from wet livestock manure inside sealed anaerobic biogas digesters.",
                source_url="https://commons.wikimedia.org/wiki/File:Anaerobic_Lagoon_at_Cal_Poly.jpg",
                author="kjkolb",
                license_name="CC BY-SA 3.0",
                width=960,
                height=720,
            ),
            # Step 4 ("Triple-Rinse & Isolate Chemical Containers") remains pending_verified_media until a verified empty pesticide container photo is sourced.
        },
        "videos": [
            _verified_video(
                video_id="GTONS8c_3pE",
                title="Achieving a better environment in Asia-Pacific by developing sustainable & circular bioeconomy (vt)",
                source="Food and Agriculture Organization of the United Nations",
                duration="1 min 55 sec",
                description="FAO overview of transforming agricultural by-products and organic residues into circular bioeconomy inputs rather than open-burned pollutants.",
            ),
        ],
    },
    "battery-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/battery-waste/battery-hero-collection-box.jpg",
                alt_text="Mixed cylindrical household dry-cell and alkaline batteries inside a collection container.",
                caption="Spent household AA, C, D, and rechargeable batteries collected separately from general municipal garbage to prevent fires and heavy-metal leaching.",
                source_url="https://commons.wikimedia.org/wiki/File:Used_batteries_inside_recycling_container.jpg",
                author="Waldyrious",
                license_name="CC BY-SA 4.0",
                width=960,
                height=960,
            ),
        ],
        "tutorial_step_images": {
            1: _verified_photo(
                local_asset="/static/images/education/battery-waste/battery-step1-liion-9v.jpg",
                alt_text="Close-up of a 9V rechargeable lithium-ion battery with clearly printed chemistry markings and exposed top metal terminals.",
                caption="Step 1: Inspect printed chemistry markings (such as Li-ion, NiMH, or Alkaline) and check whether metal terminals sit closely together.",
                source_url="https://commons.wikimedia.org/wiki/File:Rowa_Japan_006P_9V_Li-ion_800mAh_USB-C.jpg",
                author="Qurren",
                license_name="CC BY-SA 4.0",
                width=960,
                height=720,
            ),
            # Step 2 ("Tape Exposed Terminals") remains pending_verified_media until a verified terminal-taping photograph is sourced.
            3: _verified_photo(
                local_asset="/static/images/education/battery-waste/battery-step3-safe-storage.jpg",
                alt_text="Wrapped, labeled pallets of used batteries organized inside a dry covered qualified recycling container.",
                caption="Step 3: Store spent batteries dry, cool, insulated, and off the floor away from flammable clutter while awaiting drop-off.",
                source_url="https://commons.wikimedia.org/wiki/File:CFAY_Qualified_Recycling_Program_Generates_$1_1_Million_in_2025_(9595130).jpg",
                author="U.S. Navy photo by James Kimber",
                license_name="Public domain",
                width=960,
                height=640,
            ),
            4: _verified_photo(
                local_asset="/static/images/education/battery-waste/battery-step4-takeback-kiosk.jpg",
                alt_text="Retail battery and cartridge recycling kiosk with divided slots for button cells, rechargeable packs, and dry cells.",
                caption="Step 4: Deliver sorted household batteries to dedicated retail or municipal battery take-back kiosks with chemistry-specific slots.",
                source_url="https://commons.wikimedia.org/wiki/File:Recycle-Box_at_Midori.jpg",
                author="MASA ( talk )（投稿者本人撮影）",
                license_name="CC BY-SA 3.0",
                width=960,
                height=720,
            ),
        },
        "videos": [
            _verified_video(
                video_id="dZSmrtDrfOc",
                title="Lithium-Ion Batteries | Fire Prevention and Disposal | Call2Recycle",
                source="Central York Fire Services",
                duration="5 min 16 sec",
                description="Explains why damaged or crushed lithium-ion batteries cause thermal-runaway truck fires and how insulating terminals and using drop-offs prevents incidents.",
            ),
        ],
    },
    "industrial-waste": {
        "images": [
            _verified_photo(
                local_asset="/static/images/education/industrial-waste/industrial-hero-contained-drums.jpg",
                alt_text="Facility workers wearing PPE inspecting sealed labeled blue hazmat drums strapped onto pallets at an industrial treatment plant.",
                caption="Sealed, placard-labeled industrial waste drums inspected on pallets prior to manifest-tracked transport and licensed treatment.",
                source_url="https://commons.wikimedia.org/wiki/File:Pueblo_Chemical_Agent-Destruction_Pilot_Plant_Polyurethane_Drums_(31732370212).jpg",
                author="PEO ACWA",
                license_name="CC BY 2.0",
                width=960,
                height=636,
            ),
            _verified_photo(
                local_asset="/static/images/education/industrial-waste/industrial-gallery-lagoon.jpg",
                alt_text="Aerial view of an aerated biological wastewater treatment lagoon managing industrial pulp-mill effluent.",
                caption="Aerated biological treatment lagoon breaking down high-strength organic industrial effluent before permitted water discharge.",
                source_url="https://commons.wikimedia.org/wiki/File:Aerated_treatment_lagoon_at_the_AV_Nackawic_pulp_mill.jpg",
                author="Quintin Soloviev",
                license_name="CC BY 4.0",
                width=960,
                height=640,
            ),
            _verified_photo(
                local_asset="/static/images/education/industrial-waste/industrial-gallery-barrels.jpg",
                alt_text="Color-coded steel industrial chemical drums stored in neat rows behind a security fence.",
                caption="Steel industrial containment drums segregated by stream type behind perimeter fencing pending licensed secondary recovery or TSDF transfer.",
                source_url="https://commons.wikimedia.org/wiki/File:Waste_barrels_in_the_Duwamish_industrial_area_(6111564488).jpg",
                author="Robert Ashworth from Bellingham, WA., USA",
                license_name="CC BY 2.0",
                width=960,
                height=720,
            ),
        ],
        "tutorial_step_images": {
            # Industrial Steps 1-4 remain pending_verified_media so only authentic matched photographs appear inside step tutorials.
        },
        "videos": [
            _verified_video(
                video_id="23Almogc-_Y",
                title="Inside the world of industrial symbiosis | The origins of the circular economy",
                source="Ellen MacArthur Foundation",
                duration="22 min 58 sec",
                description="Showcases the Kalundborg Symbiosis network where one factory's steam, water, gypsum, and organic by-products replace virgin raw inputs for neighboring plants.",
            ),
        ],
    },
}


def get_module_media_bundle(slug: str) -> dict[str, Any] | None:
    """Return a deep copy of the verified media catalog entry for ``slug``."""
    entry = EDUCATION_MEDIA_CATALOG.get((slug or "").strip().lower())
    return deepcopy(entry) if entry is not None else None
