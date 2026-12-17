"""
data/wtb_opportunities_bio.py - Waste to Business opportunity entries for
Organic Waste (3), Agricultural & Natural Waste (3), and E-Waste & Special-Care (1).
"""

from __future__ import annotations

from data.wtb_catalog import CURATED_YOUTUBE_VIDEOS, OFFICIAL_REFS, VERIFIED_DATE


def _img(filename: str, alt_en: str, alt_hi: str, cap_en: str, cap_hi: str) -> dict:
    return {
        "path": f"/static/images/waste-to-business/{filename}",
        "width": 480,
        "height": 280,
        "license": "CC BY 4.0 (SMSI)",
        "alt": {"en": alt_en, "hi": alt_hi},
        "caption": {"en": cap_en, "hi": cap_hi},
    }


WTB_OPPORTUNITIES_BIO: list[dict] = [
    # ------------------------------------------------------------------
    # 1. ORGANIC WASTE: Composting & Vermicompost
    # ------------------------------------------------------------------
    {
        "id": "vermicompost-composting",
        "category": "organic-waste",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-vermicompost.svg",
            "Illustration of layered organic vermicompost bed turning kitchen and farm organics into cured castings.",
            "रसोई और कृषि जैविक अवशेषों से परतदार बेड द्वारा वर्मीकम्पोस्ट बनने का चित्र।",
            "Layered shading, moisture balance, and Eisenia fetida worms turn clean organics into crumbly humus.",
            "छाया, संतुलित नमी और आइसीनिया फेटिडा केंचुए साफ़ जैविक कचरे को उपजाऊ खाद में बदलते हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-organic-waste.svg",
                "Overview of Organic Waste streams suitable for neighborhood and farm composting.",
                "पड़ोस व खेत स्तर की कम्पोस्टिंग हेतु उपयुक्त जैविक कचरा प्रवाह का दृश्य।",
                "Always pre-cool fresh manure before introducing composting earthworms.",
                "केंचुए डालने से पहले ताज़े गोबर को ठंडा और आंशिक अपघटित करना आवश्यक है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["vermi_discover"],
            CURATED_YOUTUBE_VIDEOS["vermi_hindi"],
            CURATED_YOUTUBE_VIDEOS["vermi_icar_sikkim"],
            CURATED_YOUTUBE_VIDEOS["vermi_bau"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["cpcb_main"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Composting & Vermicompost Production Unit",
            "short_description": "Convert segregated kitchen scraps, dry leaves, and aged manure into nutrient-rich vermicompost for farms, nurseries, and gardens through shaded low-cost earthworm composting beds.",
            "overview": {
                "summary_points": [
                    "Converts source-segregated biodegradable waste into dark, odor-free vermicompost over 60–90 days.",
                    "Well suited for small backyard pits, rural SHG clusters, housing societies, or nursery partnerships.",
                    "Supports India's Solid Waste Management source-segregation mandates by processing wet streams locally.",
                ],
                "detailed_explanation": "Vermicomposting pairs microbial breakdown with red wiggler earthworms (Eisenia fetida) inside shaded, well-drained beds. Unlike mixed dumping—which breeds pests and methane—a properly moistened bed turns vegetable trimmings, dry brown foliage, and cooled dairy dung into high-porosity organic fertilizer valued across nurseries and urban terraces.",
            },
            "materials_required": {
                "points": [
                    "Source-segregated raw fruit and vegetable peelings (no cooked oily/spicy food or meat)",
                    "Dry carbon browns: chopped straw, dried garden leaves, or shredded untreated cardboard",
                    "Pre-decomposed cattle dung cooled for 15–20 days (never fresh hot manure)",
                    "Starter culture of surface-dwelling composting worms (Eisenia fetida)",
                ],
                "detailed_explanation": "Contaminants like plastics, glass shards, dairy grease, or salty pickles spoil compost quality and harm worms. Balancing roughly two parts brown dry matter with green kitchen scraps and aged manure prevents foul odor and accelerates uniform humus conversion.",
            },
            "products_services": {
                "points": [
                    "Sieved 1 kg, 5 kg, and 25 kg vermicompost packs for home gardens and farms",
                    "Vermiwash liquid organic spray collected via sloped drainage channels (with dilution instructions)",
                    "Live starter earthworm culture supplied to nearby schools and housing societies",
                    "On-site wet-waste composting service contracts for apartments and institutions",
                ],
                "detailed_explanation": "Depending on demand, producers can retail neatly stitched woven or kraft bags directly to balcony gardeners or supply loose bulk fertilizer to vegetable farmers and landscape nurseries.",
            },
            "skills_required": {
                "points": [
                    "Moisture testing (squeeze-sponge feel at roughly 40–50% moisture without dripping)",
                    "Temperature and predator inspection (checking ants, birds, and overheating)",
                    "Basic sieving, moisture stabilization before bagging, and weight labeling",
                    "Local outreach to plant nurseries, RWAs, and horticultural buyers",
                ],
                "detailed_explanation": "No heavy industrial certification is needed to begin learning bed care, and local Krishi Vigyan Kendras (KVKs) or agricultural extension centers commonly offer low-cost short training programs.",
            },
            "tools_equipment": {
                "points": [
                    "HDPE vermibeds or brick-lined shaded pits with drainage slope",
                    "Shaded roof cover (thatch, agro-net, or corrugated tin shed against rain/sun)",
                    "Watering rose can or sprinkler pipe, garden fork, hand sieve (2–4 mm mesh), and digital weighing scale",
                    "Breathable jute sacks to cover beds, heavy-duty gloves, and mask during dry sieving",
                ],
                "detailed_explanation": "Adults should supervise sharp sieve frames and masonry construction, and basic hygiene gloves should always be worn while handling manure or compost.",
            },
            "safe_process": {
                "steps": [
                    "Prepare a level, well-drained shaded area elevated slightly above monsoon runoff.",
                    "Lay a 4–6 inch porous base of chopped straw and dry leaves, then layer pre-cooled manure and chopped vegetable scraps.",
                    "Water thoroughly for several days until heat subsides, then gently release Eisenia fetida worms onto the top.",
                    "Cover with damp jute cloth; sprinkle light water as needed while keeping temperature between roughly 15°C and 35°C.",
                    "After 60–90 days when top layer looks like tea granules, withhold watering 3–4 days, heap compost in shade so worms migrate downward, and sieve the cured compost.",
                ],
                "detailed_explanation": "Never trap worms in airtight sealed plastic drums or expose beds to direct midday summer sun. Always keep finished vermicompost stored dry enough to avoid anaerobic souring inside bags.",
            },
            "business_model": {
                "points": [
                    "Direct B2C retail pouches sold via local gardening shops and weekend markets",
                    "B2B bulk supply to landscape contractors, mango/vegetable farms, and nurseries",
                    "Fee-based on-site organic waste management for apartment Bulk Waste Generators",
                ],
                "detailed_explanation": "Combining tip/collection agreements (steady wet feedstock) with retail nursery bags smooths seasonal farm demand.",
            },
            "estimated_investment": {
                "points": [
                    "Key initial cost drivers: shade roof, 1–2 starter vermibeds, worm culture, mesh sieve, scale, and packaging sacks",
                    "Land cost stays minimal if utilizing backyard farm space or municipal/RWA shared composting yards",
                    "Users must obtain current local quotes from nearby agro-stores and KVK nurseries before committing capital",
                ],
                "detailed_explanation": "SMSI avoids publishing fixed rupee or dollar promises because worm culture rates, bamboo shade costs, and freight vary widely by district. Start with 1–2 pilot beds to verify conversion time and buyer demand first.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Revenue comes from bagged compost weight sold, bulk farm deliveries, or organic waste processing retainers",
                    "Track feedstock moisture shrinkage (wet kitchen scrap weighs far more than final cured dry castings)",
                ],
                "profit_assumptions": [
                    "Finished cured compost yield typically ranges roughly 25%–35% of initial wet feedstock weight",
                    "Transportation cost per kg drops sharply when delivering locally rather than long-distance courier",
                ],
                "detailed_explanation": "Use the calculator below with your district's actual bag cost, transport expense, cured yield weight, and realistic wholesale/retail rates.",
            },
            "potential_customers": {
                "points": [
                    "Home terrace gardeners and kitchen-garden clubs",
                    "Commercial plant nurseries and municipal parks",
                    "Vegetable growers, orchards, and organic cooperatives",
                ],
                "detailed_explanation": "Apartment residents often prefer clean, odor-free 2 kg and 5 kg bags, while orchards purchase 25–50 kg sacks prior to sowing seasons.",
            },
            "environmental_benefits": {
                "points": [
                    "Eliminates methane generation caused by anaerobic burying of wet food in landfills",
                    "Recycles plant nutrients locally and boosts water-holding humus in depleted soil",
                    "Reduces municipal collection truck weight and leachate runoff",
                ],
                "detailed_explanation": "Diverting dense wet waste at source preserves clean dry recyclables in adjacent collection streams.",
            },
            "faqs": [
                {
                    "q": "Does healthy vermicompost smell bad?",
                    "a": "No. Properly aerated and balanced compost smells like damp forest soil. Sour odors mean excess water or cooked oily food scraps—add dry leaves and stop watering briefly.",
                },
                {
                    "q": "Why should fresh cow dung not be used immediately?",
                    "a": "Fresh manure generates thermophilic heat and ammonia that can harm or kill earthworms. Cool it in loose shaded heaps with light watering for 15–20 days first.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Follow India's Solid Waste Management Rules (4-stream segregation, vector-free enclosed composting pads)",
                    "Never accept biomedical, sanitary, pet feces, or chemically sprayed industrial waste into compost beds",
                    "Wear gloves, wash hands thoroughly after turning beds, and ensure tetanus vaccination stays current for soil work",
                    "Verify local Panchayat/Municipal clearances, SPCB consent thresholds if scaling commercially, and MSME Udyam registration as needed",
                ],
                "regulatory_notes": "Small home or educational composting plots generally remain straightforward under local municipal waste-reduction policies, whereas large commercial units selling packaged fertilizer should verify state agriculture/fertilizer labeling and local body permissions.",
                "detailed_explanation": "Keep compost pads away from drinking-water wells so heavy monsoon runoff never carries nutrient-rich leachate into groundwater.",
            },
        },
        "hi": {
            "title": "कम्पोस्टिंग और वर्मीकम्पोस्ट उत्पादन इकाई",
            "short_description": "अलग किए गए रसोई अवशेष, सूखे पत्तों और ठंडे गोबर को छायादार कम लागत वाले वर्मीबेड में किसानों, नर्सरियों व बागवानों के लिए उपजाऊ वर्मीकम्पोस्ट में बदलें।",
            "overview": {
                "summary_points": [
                    "स्रोत पर अलग किए गए जैविक कचरे को 60–90 दिनों में गंध-मुक्त, दानेदार वर्मीकम्पोस्ट में बदलता है।",
                    "ग्रामीण स्वयं सहायता समूह (SHG), घर के पिछवाड़े, कृषि खेत या सोसाइटी कम्पोस्टिंग के लिए उपयुक्त।",
                    "भारत के ठोस कचरा प्रबंधन नियमों के अंतर्गत गीले कचरे के स्थानीय निस्तारण में सहायक।",
                ],
                "detailed_explanation": "वर्मीकम्पोस्टिंग में छायादार व जल-निकासी वाले बेड में सूक्ष्मजीवों और आइसीनिया फेटिडा (Red Wiggler) केंचुओं की मदद से सब्ज़ी के छिलकों, सूखे पत्तों और पुराने गोबर को उच्च गुणवत्ता वाली जैविक खाद में बदला जाता है।",
            },
            "materials_required": {
                "points": [
                    "स्रोत पर अलग किए गए कच्चे फल व सब्ज़ी के छिलके (तला-भुना, नमक, तेल या माँसाहार नहीं)",
                    "सूखा कार्बन पदार्थ: कटी पराली, सूखे पत्ते या बिना प्लास्टिक परत वाला सादा गत्ता",
                    "15–20 दिन पुराना ठंडा किया हुआ गोबर (ताज़ा गर्म गोबर कभी उपयोग न करें)",
                    "सक्रिय कम्पोस्टिंग केंचुए (Eisenia fetida)",
                ],
                "detailed_explanation": "प्लास्टिक, कांच, अचार या साबुन-युक्त पदार्थ मिलाने से खाद की गुणवत्ता बिगड़ती है और केंचुए मर सकते हैं। हरे व सूखे पदार्थों का संतुलन दुर्गंध रोकता है।",
            },
            "products_services": {
                "points": [
                    "घर के बगीचों व किसानों के लिए 1 किग्रा, 5 किग्रा और 25 किग्रा पैकेटबंद वर्मीकम्पोस्ट",
                    "बेड से निकला वर्मीवाश तरल जैविक घोल (सही पानी अनुपात के निर्देश सहित)",
                    "नर्सरी व स्कूलों हेतु जीवित केंचुआ कल्चर आपूर्ति",
                    "आवासीय सोसाइटियों या संस्थानों के लिए परिसर-स्तरीय कम्पोस्ट प्रबंधन सेवा",
                ],
                "detailed_explanation": "बागवानी बाज़ार के लिए छोटे पैकेट और किसानों के लिए थोक बोरियों दोनों की अलग मांग होती है।",
            },
            "skills_required": {
                "points": [
                    "नमी की जाँच (मुट्ठी में दबाने पर स्पंज जैसी हल्की नमी, पानी टपकना नहीं चाहिए)",
                    "तापमान, चींटियों व पक्षियों से बचाव की नियमित निगरानी",
                    "छनाई (2–4 मिमी जाली), सुखाकर तौलना व पैकिंग",
                    "नज़दीकी नर्सरियों, किसानों व RWA से संपर्क",
                ],
                "detailed_explanation": "शुरुआती प्रशिक्षण नज़दीकी कृषि विज्ञान केंद्र (KVK) या कृषि विश्वविद्यालयों से कम या निःशुल्क मिल सकता है।",
            },
            "tools_equipment": {
                "points": [
                    "HDPE वर्मीबेड या जल-निकासी ढलान वाली ईंट की छायादार क्यारी",
                    "धूप व वर्षा से बचाव के लिए छप्पर, एग्रो-नेट या टिन शेड",
                    "फव्वारा पाइप/वाटरिंग कैन, पंजा काँटा, 2–4 मिमी छननी, डिजिटल तौल काँटा",
                    "ढकने के लिए जूट के बोरे, कार्य दस्ताने और छनाई हेतु मास्क",
                ],
                "detailed_explanation": "तेज़ धार वाली छननी या निर्माण कार्य के समय वयस्क देखरेख रखें और कार्य के समय दस्ताने अवश्य पहनें।",
            },
            "safe_process": {
                "steps": [
                    "मानसून जलभराव से ऊपर एक समतल और छायादार स्थान चुनें।",
                    "नीचे 4–6 इंच कटी पराली व सूखे पत्तों की परत बिछाकर ऊपर ठंडा गोबर व कटे रसोई अवशेष फैलाएँ।",
                    "गर्मी शांत होने तक कुछ दिन पानी छिड़कें, फिर ऊपर से धीरे केंचुए छोड़ दें।",
                    "नम जूट बोरे से ढकें और तापमान लगभग 15°C–35°C तथा हल्की नमी बनाए रखें।",
                    "60–90 दिन में चायपत्ती जैसी भुरभुरी खाद बनने पर पानी रोकें, छाया में ढेर लगाकर नीचे गए केंचुए अलग करें और छनाई कर पैक करें।",
                ],
                "detailed_explanation": "केंचुओं को बंद प्लास्टिक डिब्बे में हवा-रहित न रखें और सीधी तेज़ धूप से हमेशा बचाएँ।",
            },
            "business_model": {
                "points": [
                    "स्थानीय नर्सरी व गार्डन स्टोर्स पर खुदरा पैकेट बिक्री",
                    "सब्ज़ी किसानों व लैंडस्केप ठेकेदारों को थोक खाद आपूर्ति",
                    "बड़े अपार्टमेंट/संस्थानों के लिए गीले कचरे की ऑन-साइट प्रसंस्करण सेवा",
                ],
                "detailed_explanation": "पहले 1–2 प्रायोगिक बेड से गुणवत्ता और स्थानीय ग्राहक मांग की पुष्टि करना सुरक्षित तरीका है।",
            },
            "estimated_investment": {
                "points": [
                    "मुख्य प्रारंभिक लागत मद: शेड, 1–2 वर्मीबेड, केंचुआ कल्चर, छननी, तौल मशीन और पैकिंग बैग",
                    "ग्रामीण या सामुदायिक भूमि उपलब्ध होने पर किराया लागत कम रहती है",
                    "पूंजी लगाने से पहले अपने जिले के KVK और नज़दीकी विक्रेताओं से वास्तविक दरें अवश्य पता करें",
                ],
                "detailed_explanation": "हर जिले में बांस-शेड, केंचुआ बीज और परिवहन लागत अलग होती है, इसलिए SMSI कोई काल्पनिक लाभ या निश्चित कीमत नहीं देता।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "बिक्री योग्य खाद वजन और स्थानीय थोक/खुदरा दरों पर आय निर्भर करती है",
                    "गीले कचरे के सूखने पर अंतिम वजन प्रारंभिक वजन से काफी कम (लगभग 25%–35%) निकलता है",
                ],
                "profit_assumptions": [
                    "पैकिंग, छनाई श्रम और स्थानीय ढुलाई लागत को हर बैच में शामिल करें",
                    "नज़दीकी ग्राहकों को डिलीवरी से प्रति किलोग्राम परिवहन खर्च घटता है",
                ],
                "detailed_explanation": "नीचे दिए कैलकुलेटर में अपने क्षेत्र की वास्तविक सामग्री, छनाई-पैकिंग खर्च और स्थानीय बिक्री कीमत दर्ज कर अनुमान निकालें।",
            },
            "potential_customers": {
                "points": [
                    "छत व बालकनी बागवानी करने वाले शहरी परिवार",
                    "पौध नर्सरियाँ और नगरपालिका उद्यान ठेकेदार",
                    "जैविक खेती करने वाले स्थानीय किसान और सहकारी समितियाँ",
                ],
                "detailed_explanation": "शहरी खरीदार साफ़ 2–5 किग्रा बैग पसंद करते हैं जबकि किसान बुवाई से पहले 25–50 किग्रा बोरे लेते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "लैंडफिल में गीले कचरे के सड़ने से बनने वाली मीथेन गैस को रोकता है",
                    "कमज़ोर मिट्टी की जल-धारण क्षमता और सूक्ष्मजीव जीवन सुधारता है",
                    "कचरा ट्रकों का भार व गंदे पानी (Leachate) का रिसाव घटाता है",
                ],
                "detailed_explanation": "स्रोत पर ही गीले कचरे का निपटान होने से सूखा कागज़ व प्लास्टिक भी गंदा होने से बचता है।",
            },
            "faqs": [
                {
                    "q": "क्या सही वर्मीकम्पोस्ट से बदबू आती है?",
                    "a": "नहीं। सही हवा व नमी वाली कम्पोस्ट में गीली मिट्टी जैसी सौंधी खुशबू आती है। खट्टी गंध अतिरिक्त पानी या तैलीय खाने के कारण होती है।",
                },
                {
                    "q": "ताज़ा गोबर सीधे क्यों नहीं डालना चाहिए?",
                    "a": "ताज़े गोबर में तीव्र गर्मी और अमोनिया गैस होती है जो केंचुओं को नुकसान पहुँचा सकती है। पहले 15–20 दिन ठंडा करना ज़रूरी है।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "ठोस कचरा प्रबंधन नियम (4-श्रेणी पृथक्करण और स्वच्छ कम्पोस्टिंग पैड) का पालन करें",
                    "जैव-चिकित्सा, सैनिटरी या रासायनिक कचरा कभी कम्पोस्ट बेड में न मिलाएँ",
                    "कार्य के समय दस्ताने व मास्क पहनें तथा पीने के पानी के स्रोतों से दूरी बनाए रखें",
                    "व्यावसायिक बिक्री से पहले स्थानीय पंचायत/नगर निकाय अनुमति, MSME उद्यम पंजीकरण व उर्वरक लेबलिंग नियम जाँचें",
                ],
                "regulatory_notes": "घरेलू और छोटे शैक्षिक प्रयोग स्थानीय नियमों के अनुरूप रहते हैं, जबकि बड़े व्यावसायिक बिक्री केंद्रों को राज्य कृषि/उर्वरक मानकों व स्थानीय अनुमतियों की पुष्टि करनी चाहिए।",
                "detailed_explanation": "बरसात में खाद के बेड का गंदा पानी कुओं या नालियों में न बहे इसके लिए पक्का किनारा और शेड बनाएं।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 2. ORGANIC WASTE: Flower Waste Reuse
    # ------------------------------------------------------------------
    {
        "id": "flower-waste-reuse",
        "category": "organic-waste",
        "difficulty": "intermediate",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-flower-waste.svg",
            "Diagram illustrating sorted temple floral petals shade-dried and pressed into charcoal-free natural incense cones.",
            "मंदिर के फूलों की छंटाई, छाया में सुखाने और चारकोल-मुक्त प्राकृतिक धूपबत्ती बनाने का आरेख।",
            "Rapid collection and mold-free shade drying preserve natural flower aroma without synthetic chemicals.",
            "तेज़ संग्रहण और बिना फफूंदी छाया सुखाई से बिना हानिकारक रसायनों के प्राकृतिक सुगंध बनी रहती है।",
        ),
        "supporting_images": [
            _img(
                "cat-organic-waste.svg",
                "Organic waste hierarchy connecting clean floral collection to safe local enterprise.",
                "फूल कचरे के स्वच्छ संग्रहण से सुरक्षित स्थानीय उद्यम का जुड़ाव दर्शाता चित्र।",
                "Non-petal stalks and organic leftovers go straight to aerobic compost instead of rivers.",
                "डंठल व बचे हुए जैविक हिस्से नदियों में बहाने के बजाय कम्पोस्ट बेड में जाते हैं।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["flower_csir_ssec"],
            CURATED_YOUTUBE_VIDEOS["flower_kisan_tak"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Temple & Event Floral Waste Reuse (Incense & Natural Dyes)",
            "short_description": "Collect clean discarded temple and festival flowers within hours, sort out plastics and moisture-spoilage rapidly, and craft charcoal-free natural incense cones or dried botanical craft items.",
            "overview": {
                "summary_points": [
                    "Diverts fragile temple, wedding, and market flowers away from rivers and wet landfill piles.",
                    "Converts dried marigold, rose, and tulsi petals into charcoal-free dhoop cones, potpourri, or natural dye powder.",
                    "Popular SHG and micro-cluster craft supported technically by institutions like CSIR-CIMAP.",
                ],
                "detailed_explanation": "Wet floral offerings decompose within 24–48 hours if packed in sealed plastic sacks. Fast morning pickup in perforated crates followed by petal-separation and shade drying yields clean raw aromatic powder while composting non-petal stems cleanly.",
            },
            "materials_required": {
                "points": [
                    "Freshly discarded marigold, rose, jasmine, and bilva/tulsi offerings (collected daily)",
                    "Natural food-grade plant binders such as jigat bark powder or guar/gum base (no toxic DEP solvents)",
                    "Clean wood-dust / dried cow-dung fine base and essential fragrance oils in small safe blends",
                ],
                "detailed_explanation": "Workers must carefully strip nylon garland threads, foil wrappers, glass pins, incense ash packets, and plastic bags during sorting before grinding any floral batch.",
            },
            "products_services": {
                "points": [
                    "Charcoal-free floral dhoop cones and dipped bamboo incense sticks (agarbatti)",
                    "Natural dried flower potpourri, Holi natural gulal (non-toxic botanical pigments), and bath/craft botanicals",
                    "Leftover stem & green leaf compost sold alongside floral products",
                ],
                "detailed_explanation": "Packaging recycled paper gift boxes containing herbal story cards appeals strongly to eco-conscious families and festival fairs.",
            },
            "skills_required": {
                "points": [
                    "Same-day collection logistics and hygienic removal of nylon strings and non-biodegradable pins",
                    "Controlled shade drying on breathable mesh racks to stop fungus/black mold",
                    "Consistent dough mixing ratios and uniform air-drying of shaped cones",
                ],
                "detailed_explanation": "Excess heat drying strips floral color and fragrance, while under-drying causes storage mold—careful moisture checking is essential.",
            },
            "tools_equipment": {
                "points": [
                    "Perforated plastic crates for breathable morning flower collection",
                    "Mesh drying racks, clean sorting tables, electric/solar mild dehydrator or shaded drying room",
                    "Clean spice-grade pulverizer (adult-supervised operation with dust mask and ear protection)",
                    "Wooden/brass hand molds for cones, weighing scale, and airtight moisture-proof pouches",
                ],
                "detailed_explanation": "Pulverizers rotate at high speed—require trained adult operation, dust extraction or N95 dust masks, and lockable guards at all times.",
            },
            "safe_process": {
                "steps": [
                    "Collect discarded flowers morning and evening from cooperating temples or mandis in airy crates.",
                    "Hand-sort onto raised tables wearing gloves: remove plastic wrappers, thread, coins, pins, and visibly rotten buds.",
                    "Wash gently if needed and spread in thin layers on breathable mesh trays in shaded airflow until crisp.",
                    "Grind dried petals cleanly in a guarded pulverizer wearing dust masks; compost green stems separately.",
                    "Knead petal powder with natural jigat/cow-dung binder and clean water, mold cones cleanly, shade-dry thoroughly, and pack sealed.",
                ],
                "detailed_explanation": "Never burn mixed flowers containing synthetic foam/thermocol garlands, and never use toxic chemical burn enhancers or unlabelled industrial dyes.",
            },
            "business_model": {
                "points": [
                    "Direct sales back to temple trusts, festival stalls, and community exhibitions",
                    "Online craft marketplaces and zero-waste eco-boutiques",
                    "Corporate or wedding eco-hamper gifting partnerships",
                ],
                "detailed_explanation": "Zero-cost or low-cost collection agreements with local temple committees stabilize raw material supply year-round.",
            },
            "estimated_investment": {
                "points": [
                    "Main setup costs: breathable collection crates, shaded drying trays, guarded small pulverizer, cone molds, and moisture-barrier boxes",
                    "Start manually with low-volume shade-drying racks and hand-rolled cones before buying motorized extrusion machines",
                    "Verify exact local pulverizer, natural binder, and box-printing costs directly from city craft suppliers",
                ],
                "detailed_explanation": "Seasonal peaks around Diwali and festivals fluctuate sharply; keep fixed rent low initially and validate repeat customer repurchase rates first.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Fresh flower weight drops substantially after drying (often 80%+ water evaporation), so track yield using dry petal weight",
                    "Unit cost depends heavily on packaging boxes, natural binder prices, and collection transport distance",
                ],
                "profit_assumptions": [
                    "Track actual dry weight per 10 kg collected flowers before pricing boxes",
                    "Account for unsorted rejection loss (threads/wet decay) during sorting",
                ],
                "detailed_explanation": "Enter your measured dry petal weight, natural binder expense, box printing cost, and realistic local retail rates into the SMSI calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Temple visitors & cultural trusts wanting circular floral reuse",
                    "Households preferring charcoal-free low-smoke incense",
                    "Eco-gifting buyers, yoga studios, and green lifestyle stores",
                ],
                "detailed_explanation": "Clear packaging showing 'Made from recycled temple flowers without synthetic charcoal' builds trust when backed by clean manufacturing.",
            },
            "environmental_benefits": {
                "points": [
                    "Stops floral dumping and synthetic garland pollution in rivers and lakes",
                    "Prevents residual agro-pesticides on discarded flowers from entering aquatic food webs unchecked",
                    "Replaces coal-dust fillers in commercial incense with renewable botanical biomass",
                ],
                "detailed_explanation": "Every kilogram of floral waste dried and diverted cuts wet organic burden from municipal drains.",
            },
            "faqs": [
                {
                    "q": "Why must synthetic foam garlands and plastic be sorted carefully?",
                    "a": "Burning even small traces of synthetic plastic/nylon inside incense cones releases harmful fumes. Strict table sorting removes 100% of synthetic threads and foil.",
                },
                {
                    "q": "What happens to leftover green stems and spoiled flowers?",
                    "a": "Non-moldy green stems and soaked leaf waste go cleanly into an adjacent aerobic compost bed so zero organic waste is dumped.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Require gloves during sorting to guard against hidden thorns, metal pins, and broken glass bangles mixed in temple offerings",
                    "Mandate dust masks and adult-only operation on high-speed grinding/pulverizing equipment",
                    "Avoid synthetic phthalates (DEP), unverified artificial dyes, or skin-irritant chemicals in cones or botanical powders",
                    "Coordinate written pickup consent with temple committees and check municipal/MSME Udyam & packaged-goods labeling norms",
                ],
                "regulatory_notes": "Consult local CSIR-CIMAP training workshops or KVIC cluster programs when formalizing natural incense recipes.",
                "detailed_explanation": "Good indoor ventilation prevents particulate inhalation when grinding dried botanicals or testing natural aroma oils.",
            },
        },
        "hi": {
            "title": "मंदिर व उत्सव पुष्प अपशिष्ट पुन: उपयोग (धूप और प्राकृतिक रंग)",
            "short_description": "मंदिरों और उत्सवों के साफ़ त्यागे गए फूलों को कुछ ही घंटों में एकत्र कर, प्लास्टिक व नमी-क्षति को अलग करें और चारकोल-मुक्त प्राकृतिक धूपबत्ती या सूखे वानस्पतिक उत्पाद बनाएँ।",
            "overview": {
                "summary_points": [
                    "मंदिरों, विवाह और फूल मंडियों के नाजुक फूलों को नदियों व गीले कचरे के ढेर में जाने से बचाता है।",
                    "सूखे गेंदे, गुलाब और तुलसी की पंखुड़ियों को चारकोल-मुक्त धूप कोन, पोटपुरी या प्राकृतिक गुलाल में बदलता है।",
                    "CSIR-CIMAP जैसे संस्थानों के तकनीकी मार्गदर्शन से महिला स्वयं सहायता समूहों (SHG) में लोकप्रिय उद्यम।",
                ],
                "detailed_explanation": "बंद प्लास्टिक बोरी में गीले फूल 24–48 घंटों में सड़ने लगते हैं। जालीदार क्रेट में सुबह तेज़ संग्रहण, पंखुड़ियों की छंटाई और छाया में सुखाने से स्वच्छ सुगंधित चूर्ण प्राप्त होता है, जबकि डंठल कम्पोस्ट में जाते हैं।",
            },
            "materials_required": {
                "points": [
                    "प्रतिदिन एकत्र किए गए ताज़े गेंदा, गुलाब, चमेली और बेल/तुलसी के फूल",
                    "प्राकृतिक वनस्पति बाइंडर जैसे जिगट छाल पाउडर या ग्वार गोंद (हानिकारक DEP रसायन रहित)",
                    "सूक्ष्म लकड़ी का बुरादा / सूखे गोबर का साफ़ आधार और सुरक्षित प्राकृतिक सुगंध तेल",
                ],
                "detailed_explanation": "किसी भी बैच को पीसने से पहले नायलॉन धागे, पन्नी, आलपिन, अगरबत्ती की राख की पुड़िया और प्लास्टिक थैलियाँ छंटाई मेज़ पर पूरी तरह अलग करनी आवश्यक हैं।",
            },
            "products_services": {
                "points": [
                    "चारकोल-मुक्त फूलों के धूप कोन व बांस की अगरबत्ती",
                    "प्राकृतिक सूखे फूलों की पोटपुरी, वनस्पति आधारित हर्बल गुलाल और शिल्प सामग्री",
                    "बचे हुए हरे डंठल व पत्तियों से तैयार बागवानी कम्पोस्ट",
                ],
                "detailed_explanation": "पुनर्नवीनीकृत कागज़ के बक्से में फूलों के पुन: उपयोग की जानकारी जोड़ने से पर्यावरण-सजग परिवारों में अच्छा विश्वास बनता है।",
            },
            "skills_required": {
                "points": [
                    "एक ही दिन में तेज़ संग्रहण और नायलॉन धागे/प्लास्टिक की स्वच्छ छंटाई",
                    "फफूँदी रोकने के लिए जालीदार रैक पर नियंत्रित छाया सुखाई",
                    "संतुलित मिश्रण अनुपात तैयार करना और सांचों से समान आकार के कोन सुखाना",
                ],
                "detailed_explanation": "अत्यधिक गर्मी में सुखाने से सुगंध व रंग उड़ जाते हैं, और कम सुखाने से भंडारण में फफूँद लगती है—नमी जाँच अत्यंत महत्वपूर्ण है।",
            },
            "tools_equipment": {
                "points": [
                    "हवादार संग्रहण के लिए छिद्रित प्लास्टिक क्रेट",
                    "जालीदार सुखाई रैक, छंटाई मेज़, और हल्का सौर/छायादार सुखाई कक्ष",
                    "साफ़ मसाला-ग्रेड पल्वराइज़र (केवल प्रशिक्षित वयस्क संचालन, मास्क व सुरक्षा गार्ड सहित)",
                    "धूप कोन के लिए लकड़ी/पीतल के सांचे, डिजिटल तराजू और नमी-रोधी पैकिंग पाउच",
                ],
                "detailed_explanation": "पल्वराइज़र तेज़ गति से घूमता है—इसलिए प्रशिक्षित वयस्क संचालन, N95 डस्ट मास्क और लॉकिंग सेफ़्टी गार्ड अनिवार्य हैं।",
            },
            "safe_process": {
                "steps": [
                    "सहयोगी मंदिरों या फूल मंडियों से हवादार क्रेट में सुबह-शाम त्यागे गए फूल एकत्र करें।",
                    "दस्ताने पहनकर ऊँची मेज़ पर हाथ से प्लास्टिक रैपर, धागा, सिक्के, पिन और सड़ी कलियाँ अलग करें।",
                    "आवश्यकतानुसार हल्का धोकर जालीदार ट्रे में पतली परत फैलाकर छाया में कुरकुरा होने तक सुखाएँ।",
                    "डस्ट मास्क पहनकर सुरक्षित पल्वराइज़र में सूखी पंखुड़ियाँ पीसें; हरे डंठलों को अलग कम्पोस्ट बेड में डालें।",
                    "पंखुड़ी पाउडर में जिगट/गोबर बाइंडर व साफ़ पानी गूँथें, कोन ढालें, छाया में पूरी तरह सुखाकर सील पैक करें।",
                ],
                "detailed_explanation": "थर्माकोल या कृत्रिम माला युक्त मिश्रित फूल कभी न जलाएँ और न ही संदिग्ध रासायनिक रंग मिलाएँ।",
            },
            "business_model": {
                "points": [
                    "मंदिर ट्रस्ट काउंटर, उत्सव मेले और स्थानीय प्रदर्शनियों में सीधी बिक्री",
                    "ऑनलाइन हस्तशिल्प बाज़ार और ज़ीरो-वेस्ट स्टोर",
                    "विवाह एवं संस्थागत पर्यावरण-अनुकूल उपहार हैंपर साझेदारी",
                ],
                "detailed_explanation": "स्थानीय मंदिर समितियों के साथ नियमित संग्रहण समझौते से साल भर कच्चा माल स्थिर मिलता रहता है।",
            },
            "estimated_investment": {
                "points": [
                    "मुख्य लागत: हवादार क्रेट, छाया रैक, सुरक्षित छोटा पल्वराइज़र, कोन मोल्ड और नमी-रोधी डिब्बे",
                    "मशीनी एक्सट्रूडर खरीदने से पहले हस्त-निर्मित कोन और छाया रैक से छोटा पायलट बैच शुरू करें",
                    "निवेश से पहले अपने शहर के आपूर्तिकर्ताओं से पल्वराइज़र, प्राकृतिक बाइंडर और बॉक्स छपाई के वास्तविक भाव पता करें",
                ],
                "detailed_explanation": "त्योहारों में मांग बढ़ती-घटती रहती है; शुरुआत में कम किराये की जगह से ग्राहक दोहराव परखें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "सुखाने के बाद ताज़े फूलों का वजन काफी कम (अक्सर 80% से अधिक नमी वाष्पित) हो जाता है—इसलिए हिसाब सूखी पंखुड़ी भार से लगाएँ",
                    "इकाई लागत मुख्यतः पैकेजिंग डिब्बे, बाइंडर और संग्रहण परिवहन दूरी पर निर्भर करती है",
                ],
                "profit_assumptions": [
                    "पैकिंग मूल्य तय करने से पहले 10 किलो फूलों से मिली वास्तविक सूखी पंखुड़ी मात्रा मापें",
                    "छंटाई में निकले धागों व सड़े अंश के वजन को अलग हिसाब में रखें",
                ],
                "detailed_explanation": "नीचे दिए गए SMSI कैलकुलेटर में अपने मापे हुए सूखे पाउडर भार, बाइंडर, डिब्बा लागत और स्थानीय मूल्य दर्ज करें।",
            },
            "potential_customers": {
                "points": [
                    "चक्रीय पुष्प उपयोग को समर्थन देने वाले श्रद्धालु व मंदिर ट्रस्ट",
                    "कम धुएँ और चारकोल-मुक्त धूप पसंद करने वाले परिवार",
                    "इको-गिफ्टिंग खरीदार, योग केंद्र व हरित स्टोर",
                ],
                "detailed_explanation": "स्वच्छ निर्माण पर आधारित 'पुनर्नवीनीकृत मंदिर पुष्प निर्मित' लेबल से ग्राहकों में गहरा भरोसा बनता है।",
            },
            "environmental_benefits": {
                "points": [
                    "नदियों व झीलों में फूलों व कृत्रिम मालाओं का विसर्जन प्रदूषण रोकता है",
                    "फूलों पर बचे कीटनाशक अवशेषों को अनियंत्रित रूप से जलीय पारिस्थितिकी में जाने से रोकता है",
                    "व्यावसायिक धूप में कोयला चूर्ण के स्थान पर नवीकरणीय वनस्पति सामग्री का उपयोग",
                ],
                "detailed_explanation": "सूखकर उपयोग में आया प्रत्येक किलोग्राम पुष्प अपशिष्ट नालों का गीला जैविक भार घटाता है।",
            },
            "faqs": [
                {
                    "q": "सिंथेटिक फोम की मालाएँ और प्लास्टिक पूरी तरह निकालना क्यों ज़रूरी है?",
                    "a": "धूप कोन में प्लास्टिक या नायलॉन का सूक्ष्म अंश जलने पर भी हानिकारक धुआँ निकलता है। मेज़ पर सख़्त छंटाई अनिवार्य है।",
                },
                {
                    "q": "बचे हुए हरे डंठल और खराब फूलों का क्या किया जाए?",
                    "a": "उन्हें न फेंककर पास के हवादार कम्पोस्ट बेड में मिला दें ताकि शून्य जैविक अपशिष्ट व्यर्थ हो।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "मंदिर के ढेर में छिपे कांटे, पिन और टूटी चूड़ियों से बचाव के लिए छंटाई में दस्ताने अनिवार्य रखें",
                    "तेज़ ग्राइंडिंग मशीन पर डस्ट मास्क और केवल प्रशिक्षित वयस्क संचालन नियम लागू करें",
                    "DEP जैसे सिंथेटिक सॉल्वेंट या त्वचा-हानीकारक अज्ञात रंगों का उपयोग न करें",
                    "मंदिर समितियों की लिखित सहमति लें तथा नगर निगम, MSME उद्यम और पैकेज्ड लेबलिंग नियमों का पालन करें",
                ],
                "regulatory_notes": "प्राकृतिक धूप निर्माण के मानकों हेतु स्थानीय CSIR-CIMAP कार्यशालाओं या KVIC क्लस्टर प्रशिक्षण से जुड़ें।",
                "detailed_explanation": "सूखे फूल पीसते समय कार्यस्थल पर उचित वेंटिलेशन रखना श्वसन स्वास्थ्य के लिए आवश्यक है।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 3. ORGANIC WASTE: Garden Compost Soil Blends
    # ------------------------------------------------------------------
    {
        "id": "garden-compost-soil-blends",
        "category": "organic-waste",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-garden-compost.svg",
            "Illustration of urban garden leaves and kitchen compost screened into balanced ready potting mix bags.",
            "शहरी बगीचों की सूखी पत्तियों और रसोई खाद को छानकर तैयार पॉटिंग मिक्स बैग बनाने का आरेख।",
            "Blending leaf mold compost with porous dry cocopeat/sand avoids heavy waterlogged pots.",
            "पत्ती खाद को हवादार कोकोपीट व रेत के साथ मिलाने से गमलों में जलजमाव नहीं होता।",
        ),
        "supporting_images": [
            _img(
                "cat-organic-waste.svg",
                "Organic composting lifecycle for residential neighborhoods.",
                "आवासीय क्षेत्रों के लिए जैविक कम्पोस्ट चक्र।",
                "Mature fully cooled compost never burns seedling roots.",
                "पूरी तरह पकी व ठंडी खाद पौधों की जड़ों को नुकसान नहीं पहुँचाती।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["kitchen_compost_hindi"],
            CURATED_YOUTUBE_VIDEOS["vermi_discover"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["cpcb_main"],
        ],
        "en": {
            "title": "Screened Leaf Mold & Urban Garden Potting Mix",
            "short_description": "Process collected urban park leaves, clean kitchen peelings, and coarse mineral sand into screened, ready-to-use potting compost tailored cleanly for balcony containers and home kitchen gardens.",
            "overview": {
                "summary_points": [
                    "Addresses bulky seasonal autumn/spring tree leaf burning in cities by making light leaf-mold potting mixes.",
                    "Requires simpler aerobic bin turning than worm-sensitive beds, making it resilient across urban balconies and schools.",
                    "Blends mature compost, leaf humus, and well-drained porosity additives cleanly for container gardening.",
                ],
                "detailed_explanation": "Swept avenue leaves are frequently set on fire in urban neighborhoods, worsening winter air pollution. Shredding and moistening dry leaves in breathable mesh cages creates loose, spongy leaf mold that urban apartment gardeners value alongside kitchen compost.",
            },
            "materials_required": {
                "points": [
                    "Clean fallen neighborhood leaves (avoiding diseased foliage or roadside plastic sweepings)",
                    "Chopped raw kitchen vegetable waste and used tea leaves / coffee grounds",
                    "Optional lightweight porosity additives such as leached cocopeat or clean river sand/perlite",
                ],
                "detailed_explanation": "Always inspect roadside leaf sweeps carefully so cigarette butts, broken glass, dog waste, and micro-plastics never enter urban garden soil bags.",
            },
            "products_services": {
                "points": [
                    "Ready-to-pot container soil mixes (5 kg and 10 kg bags) for apartment tomatoes, herbs, and flowers",
                    "Pure screened leaf-mold mulch packs for balcony pots",
                    "Starter home composter bins + brown-leaf carbon refill kits",
                ],
                "detailed_explanation": "Apartment residents often lack dry brown carbon leaves to balance wet kitchen waste—selling dry crushed leaf bags as 'compost maker browns' solves two problems at once.",
            },
            "skills_required": {
                "points": [
                    "Shredding dry leaves (or lawnmower leaf-bagging) to speed fungal breakdown",
                    "Aerobic heap aeration turning every 10–14 days and maturity verification (cool, odor-free, crumbly)",
                    "Sieve screening and uniform blending percentages for potted drainage",
                ],
                "detailed_explanation": "Immature hot compost steals nitrogen from potted roots—testing pH/coolness ensures plants flourish smoothly.",
            },
            "tools_equipment": {
                "points": [
                    "Weld-mesh wire cages or ventilated brick/terracotta aerobic bins",
                    "Hand rake, garden shears (adult use), 6 mm rotary/hand screen mesh, mixing tarp",
                    "Gloves, dust mask while screening dry humus, weighing scale, and durable woven/kraft sacks",
                ],
                "detailed_explanation": "Wear eye protection and gloves when chopping woody twigs or lifting wet mixed compost bags.",
            },
            "safe_process": {
                "steps": [
                    "Collect clean dry tree leaves away from heavy traffic plastic litter.",
                    "Wet leaves lightly and layer with fresh chopped green clippings or kitchen scraps inside breathable mesh bins.",
                    "Keep moist like a wrung cloth and aerate by turning piles every 2 weeks.",
                    "Allow 3–5 months for leaves/compost to cure completely cool, dark, and earthy smelling.",
                    "Screen over a 6 mm sieve wearing a dust mask, blend cleanly with clean drainage sand/cocopeat, weigh, and label clearly.",
                ],
                "detailed_explanation": "Never burn damp or dry urban leaves to make ash quickly—open leaf burning violates city pollution bans and wastes organic carbon.",
            },
            "business_model": {
                "points": [
                    "Direct apartment RWA WhatsApp/community pop-up stalls on weekends",
                    "Supplying local terrace-gardening workshops, schools, and neighborhood florists",
                    "Bundling potting bags with seeds or terracotta planters cleanly",
                ],
                "detailed_explanation": "Heavy soil bags make long-distance shipping expensive—focus tightly within a 5–15 km neighborhood delivery radius.",
            },
            "estimated_investment": {
                "points": [
                    "Core expenses: ventilated mesh cages, garden sieve, mixing tarp, weighing scale, and printed bags",
                    "Delivery tricycle/e-cart or local collection agreements influence unit cost strongly",
                    "Compare local hardware screen, cocopeat brick, and packaging pouch prices in your area first",
                ],
                "detailed_explanation": "Start with 2–3 mesh bins in a community park or cooperative corner after obtaining local resident/municipal permission.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Bagging mature compost into ready potting mix often commands higher convenience interest from urban buyers than raw unscreened soil",
                    "Packaging durability (avoiding torn bags on wet balconies) directly determines repeat orders",
                ],
                "profit_assumptions": [
                    "Include sand/cocopeat additive purchase costs inside production calculations cleanly",
                    "Keep delivery distances compact so local transport costs stay modest",
                ],
                "detailed_explanation": "Test real neighborhood pricing and bag weights inside the calculator below without relying on online guesses.",
            },
            "potential_customers": {
                "points": [
                    "Apartment balcony and terrace gardeners",
                    "Schools running student eco-garden beds",
                    "Local plant stalls and residential landscaping crews",
                ],
                "detailed_explanation": "Educating buyers with simple plant-care tags inside bags fosters strong community trust.",
            },
            "environmental_benefits": {
                "points": [
                    "Prevents open burning of urban leaves and particulate PM2.5 smoke",
                    "Replaces unsustainable excavated topsoil mined from agricultural fields",
                    "Keeps lightweight urban green waste local, avoiding garbage truck trips",
                ],
                "detailed_explanation": "Keeping urban nutrients cycling inside city parks and balconies heals depleted urban soils naturally.",
            },
            "faqs": [
                {
                    "q": "Can woody twigs go into balcony potting bags?",
                    "a": "Large unrotted wood sticks tie up soil nitrogen temporarily. Screen them out over a 6 mm sieve and return coarse wood pieces to the bottom of the next compost cage.",
                },
                {
                    "q": "Why keep leaf piles out of open streets before composting?",
                    "a": "Loose leaves mixed with roadside dust and plastic film require tiring hand-sorting and degrade soil cleanliness.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Follow municipal bans against open leaf/garden waste burning everywhere",
                    "Never sell immature, foul-smelling, or roadside dust-contaminated mixes",
                    "Obtain written RWA/park or municipal permission if setting up community mesh cages on shared plots",
                    "Check state/local registration or MSME Udyam requirements if operating as a commercial nursery input supplier",
                ],
                "regulatory_notes": "Solid Waste Management Rules emphasize decentralized processing of garden/horticulture waste near parks and bulk campuses.",
                "detailed_explanation": "Store finished soil off damp concrete inside dry sacks to deter damp pests and preserve shelf hygiene.",
            },
        },
        "hi": {
            "title": "छनी हुई पत्ती खाद (लीफ मोल्ड) व शहरी पॉटिंग मिश्रण",
            "short_description": "शहरी पार्कों की सूखी पत्तियों, साफ़ रसोई छिलकों और मोटी रेत को छानकर बालकनी के गमलों व घरेलू बागवानी के लिए तैयार पॉटिंग कम्पोस्ट मिश्रण बनाएँ।",
            "overview": {
                "summary_points": [
                    "शहरों में पतझड़ के सूखे पत्तों को जलाने की समस्या को हल्की लीफ-मोल्ड मिट्टी में बदलता है।",
                    "केंचुआ बेड की तुलना में सरल जालीदार बिन तकनीक के कारण शहरी स्कूलों और छतों पर आसानी से चलता है।",
                    "पकी हुई खाद, पत्ती ह्यूमस और जल-निकासी सामग्री को गमलों के अनुकूल संतुलन में मिलाता है।",
                ],
                "detailed_explanation": "सड़कों व पार्कों के सूखे पत्ते अक्सर जला दिए जाते हैं, जिससे धुआँ बढ़ता है। जालीदार पिंजरे में गीले किए गए पत्ते और रसोई छिलके कुछ महीनों में भुरभुरी पत्ती-खाद बन जाते हैं।",
            },
            "materials_required": {
                "points": [
                    "साफ़ गिरी हुई पत्तियाँ (रोगग्रस्त पत्तों या सड़क की प्लास्टिक-मिश्रित धूल से मुक्त)",
                    "कटे हुए कच्चे रसोई सब्ज़ी छिलके व प्रयुक्त चायपत्ती/कॉफ़ी अवशेष",
                    "जल-निकासी हेतु धुला हुआ कोकोपीट या साफ़ नदी रेत/पर्लाइट",
                ],
                "detailed_explanation": "सड़क किनारे के पत्तों की जाँच करें ताकि सिगरेट के टुकड़े, कांच और सूक्ष्म प्लास्टिक गमले की मिट्टी में न जाएँ।",
            },
            "products_services": {
                "points": [
                    "बालकनी व छत बागवानी के लिए 5 किग्रा व 10 किग्रा तैयार पॉटिंग मिक्स बैग",
                    "पौधों की नमी बचाने हेतु शुद्ध छनी हुई लीफ-मोल्ड मल्च पैकिंग",
                    "होम कम्पोस्टर बिन के साथ सूखी पत्तियों के 'ब्राउन कार्बन' रिफिल पैक",
                ],
                "detailed_explanation": "अपार्टमेंट निवासियों को गीले कचरे के लिए सूखे भूरे पत्तों की कमी रहती है—कुचले सूखे पत्तों के पैक दोहरी समस्या सुलझाते हैं।",
            },
            "skills_required": {
                "points": [
                    "तेज़ अपघटन के लिए सूखी पत्तियों को कतरना या कुचलना",
                    "हर 10–14 दिन में ढेर पलटकर वायु संचार देना और पकने की परिपक्वता जांचना",
                    "6 मिमी छलनी से छानकर समान पॉटिंग अनुपात तैयार करना",
                ],
                "detailed_explanation": "अधपकी गर्म खाद गमलों की जड़ों का नाइट्रोजन सोख सकती है—पूर्णतः ठंडी व मिट्टी जैसी महक पर ही पैकिंग करें।",
            },
            "tools_equipment": {
                "points": [
                    "वेल्ड-मेश जाली पिंजरे या हवादार ईंट/मिट्टी के कम्पोस्ट बिन",
                    "हस्त रेक, गार्डन कैंची (वयस्क उपयोग), 6 मिमी छलनी व मिक्सिंग तिरपाल",
                    "दस्ताने, छानते समय डस्ट मास्क, तराजू और मज़बूत बोरे/पाउच",
                ],
                "detailed_explanation": "कठोर टहनियाँ काटते समय सुरक्षा चश्मा पहनें और भारी मिट्टी बोरे सावधानी से उठाएँ।",
            },
            "safe_process": {
                "steps": [
                    "यातायात व प्लास्टिक कूड़े से दूर साफ़ वृक्ष-पत्तियाँ एकत्र करें।",
                    "हवादार जाली बिन में पत्तियों को हल्का गीला कर कटी हरी पत्तियों या रसोई छिलकों की परतें बिछाएँ।",
                    "निचोड़े स्पंज जितनी नमी बनाए रखते हुए हर 2 सप्ताह में ढेर को पलटें।",
                    "3–5 महीनों में पत्तियों के गहरे, ठंडे व गंध-रहित होने तक प्रतीक्षा करें।",
                    "मास्क पहनकर 6 मिमी छलनी से छानें, साफ़ रेत/कोकोपीट मिलाएँ, तौलकर स्पष्ट लेबल के साथ पैक करें।",
                ],
                "detailed_explanation": "राख बनाने के लिए कभी पत्तियाँ न जलाएँ—खुले में पत्ते जलाना नगर प्रदूषण नियमों का उल्लंघन है।",
            },
            "business_model": {
                "points": [
                    "अपार्टमेंट कॉलोनियों व साप्ताहिक सप्ताहांत पॉट स्टॉल पर सीधी आपूर्ति",
                    "स्कूली इको-क्लब गार्डन व स्थानीय पुष्प विक्रेताओं को थोक बैग आपूर्ति",
                    "मिट्टी के गमलों या बीजों के साथ पॉटिंग मिश्रण बंडल पैक",
                ],
                "detailed_explanation": "मिट्टी के बोरे भारी होने से दूर परिवहन महंगा पड़ता है—इसलिए 5–15 किमी स्थानीय क्षेत्र पर ध्यान दें।",
            },
            "estimated_investment": {
                "points": [
                    "मुख्य उपकरण: हवादार मेश बिन, गार्डन छलनी, मिक्सिंग शीट, तराजू और छपे पैकेट",
                    "रिक्शा/ई-कार्ट डिलीवरी लागत व स्थानीय संग्रहण समझौते इकाई व्यय तय करते हैं",
                    "पहले अपने स्थानीय हार्डवेयर, कोकोपीट और बैग विक्रेताओं से वर्तमान दाम पता करें",
                ],
                "detailed_explanation": "नगर या सोसाइटी की लिखित अनुमति लेकर 2–3 जाली बिन से सामुदायिक कोने में शुरुआत करें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "कच्ची बिना छनी खाद के मुकाबले तैयार पॉटिंग मिश्रण में शहरी खरीदारों की रुचि अधिक रहती है",
                    "मज़बूत और बिना फटने वाले बैग दोहराव ऑर्डर बढ़ाने में मदद करते हैं",
                ],
                "profit_assumptions": [
                    "रेत या कोकोपीट योजकों का खरीद मूल्य बैच लागत में अवश्य जोड़ें",
                    "डिलीवरी दूरी सीमित रखकर परिवहन खर्च नियंत्रण में रखें",
                ],
                "detailed_explanation": "ऑनलाइन अनुमानों पर निर्भर न रहकर अपने शहर की वास्तविक बैग व डिलीवरी दरें नीचे कैलकुलेटर में जाँचें।",
            },
            "potential_customers": {
                "points": [
                    "अपार्टमेंट बालकनी व छत बागवानी करने वाले परिवार",
                    "किचन-गार्डन बनाने वाले विद्यालय व छात्र इको-क्लब",
                    "स्थानीय पौध नर्सरी व आवासीय बाग़बानी ठेकेदार",
                ],
                "detailed_explanation": "पैकेट के अंदर सरल पौधा-देखभाल पर्चा देने से स्थानीय ग्राहकों का भरोसा बढ़ता है।",
            },
            "environmental_benefits": {
                "points": [
                    "शहरी पत्तियों को जलाने से उत्पन्न पीएम 2.5 धुएँ की रोकथाम",
                    "खेती की उपजाऊ ऊपरी मिट्टी के खनन पर निर्भरता कम करना",
                    "हल्के हरित कचरे को कचरा गाड़ियों में जाने से पहले ही स्थानीय उपयोग में लाना",
                ],
                "detailed_explanation": "पार्क की पत्तियों को शहर की मिट्टी में वापस लौटाना शहरी जैव-विविधता को मजबूत करता है।",
            },
            "faqs": [
                {
                    "q": "क्या मोटी लकड़ी की टहनियाँ पॉटिंग बैग में जानी चाहिए?",
                    "a": "बड़ी अधगली लकड़ियाँ मिट्टी से नाइट्रोजन खींचती हैं। उन्हें 6 मिमी छलनी से अलग कर अगले बिन की तली में डाल दें।",
                },
                {
                    "q": "सड़क किनारे बिखरी पत्तियों से पहले ही बिन संग्रहण क्यों बेहतर है?",
                    "a": "सड़क की धूल और प्लास्टिक थैलियाँ मिल जाने से छंटाई में बहुत श्रम लगता है और मिट्टी की स्वच्छता घटती है।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "खुले में सूखी पत्तियाँ या उद्यान कचरा जलाने के नगरपालिका प्रतिबंधों का पूर्ण पालन करें",
                    "अपरिपक्व, बदबूदार या सड़क के रासायनिक कचरे वाली मिट्टी कभी न बेचें",
                    "साझा पार्क/सोसाइटी भूखंड पर बिन लगाने से पहले लिखित अनुमति लें",
                    "वाणिज्यिक आपूर्ति के लिए राज्य नर्सरी लेबलिंग व MSME उद्यम नियमों की जाँच करें",
                ],
                "regulatory_notes": "ठोस कचरा प्रबंधन नियम पार्कों और बड़े परिसरों के उद्यान कचरे के विकेन्द्रीकृत कम्पोस्टिंग पर ज़ोर देते हैं।",
                "detailed_explanation": "नमी व कीटों से बचाव हेतु तैयार बैग सूखे तख्तों पर रखें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 4. AGRICULTURAL WASTE: Coconut Coir Products
    # ------------------------------------------------------------------
    {
        "id": "coconut-coir-products",
        "category": "agricultural-waste",
        "difficulty": "intermediate",
        "investment": "medium",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-coconut-coir.svg",
            "Diagram illustrating coconut husk pith leaching and composting into horticultural cocopeat blocks and seedling bio-pots.",
            "नारियल जटा व कॉयर पिथ के शोधन व कम्पोस्टिंग से कोकोपीट ब्लॉक व पौध गमले बनने का आरेख।",
            "Raw coir pith requires salt leaching and composting before nursery seedling roots tolerate it.",
            "कच्चे कॉयर पिथ से अतिरिक्त लवण निकालने और कम्पोस्ट करने के बाद ही यह पौधों के लिए सुरक्षित बनता है।",
        ),
        "supporting_images": [
            _img(
                "cat-agricultural-waste.svg",
                "Agricultural biomass value loop showing peat-free cocopeat and zero-burn crop reuse.",
                "पीट-मुक्त कोकोपीट व शून्य-दहन कृषि अवशेष चक्र का चित्रण।",
                "Coir pith and biodegradable coir grow-pots displace disposable nursery polybags.",
                "कॉयर पिथ व जैव-निम्नीकरणीय कॉयर गमले नर्सरी की काली पॉलीथीन का सुरक्षित विकल्प देते हैं।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["coir_pith_compost"],
            CURATED_YOUTUBE_VIDEOS["coir_growing_media"],
            CURATED_YOUTUBE_VIDEOS["coir_livelihood_dd"],
        ],
        "references": [
            OFFICIAL_REFS["msme_india"],
            OFFICIAL_REFS["cpcb_swm"],
        ],
        "en": {
            "title": "Coconut Coir Pith Composting, Grow Media & Bio-Pots",
            "short_description": "Leach, compost, and press discarded coconut husks and raw coir pith into low-salt horticultural cocopeat blocks and biodegradable nursery seedling pots supporting peat-free green agriculture.",
            "overview": {
                "summary_points": [
                    "Converts coconut husk and mill-rejected raw coir pith mounds (which risk fires and groundwater tannins) into horticulture substrate.",
                    "Guided scientifically by India's Coir Board composting protocols (washing excess salts + nitrogen composting).",
                    "Biodegradable pressed coir grow-pots directly displace black disposable plastic nursery sleeves.",
                ],
                "detailed_explanation": "Fresh coir pith contains high electrical conductivity (salts/tannins) and lignin that harm young seedlings if used raw. Proper water washing (low-EC leaching) and Coir Board aerobic composting turns waste pith into clean, lightweight potting substrate and pressed seed cups.",
            },
            "materials_required": {
                "points": [
                    "Tender-coconut drink stall husks or defibring-mill coir pith residue free of straws and polythene",
                    "Clean wash water (with runoff containment) for lowering excess sodium/potassium salts",
                    "Organic composting inoculant / urea-free organic nitrogen source as advised in Coir Board training",
                ],
                "detailed_explanation": "City tender-coconut sellers generate massive daily husk piles; partnering with clean stall clusters turns disposal burdens into steady feedstock.",
            },
            "products_services": {
                "points": [
                    "Washed low-EC loose cocopeat sacks and pressed 1 kg / 5 kg hydration bricks",
                    "Biodegradable coir-fiber seedling cups and hanging basket liners",
                    "Coir pith organic manure sold to fruit orchards and vegetable nurseries",
                ],
                "detailed_explanation": "Composted cocopeat retains moisture remarkably well while keeping container roots aerated without damaging fragile wetlands for peat moss.",
            },
            "skills_required": {
                "points": [
                    "Water leaching and basic hand-meter EC (Electrical Conductivity) & pH checks",
                    "Coir pith aerobic heap composting for roughly 30–60 days",
                    "Operating manual/hydraulic block presses or pot-molding dies safely",
                ],
                "detailed_explanation": "Learning proper EC testing ensures seedlings thrive rather than experiencing salt scorch—giving serious buyers confidence in batch quality.",
            },
            "tools_equipment": {
                "points": [
                    "Water-wash leaching tanks / sloped drying concrete floors with effluent sediment traps",
                    "Rotary drum screen, EC/pH digital handheld meters, shaded drying yard",
                    "Manual or hydraulic brick-compactor / pot press (adult-operated guarded equipment only)",
                ],
                "detailed_explanation": "Husk chopping and hydraulic press work require strict two-hand machine guards, hearing protection, and zero minor/untrained operators.",
            },
            "safe_process": {
                "steps": [
                    "Collect clean discarded coconut shells/husks separately from plastic drinking straws and food wrappers.",
                    "Separate fiber mechanically on guarded equipment or source raw mill coir pith cleanly.",
                    "Leach pith with clean water repeatedly until EC drops within nursery-safe tolerances; capture/treat dark tannin washwater responsibly away from streams.",
                    "Compost moistened pith heaps per Coir Board aerobic method for 30–45 days to break down harsh lignin/phenols.",
                    "Sun-dry cleanly on tarps, sieve fine dust cleanly, press into bricks or bio-pots, and test sample EC before dispatch.",
                ],
                "detailed_explanation": "Never discharge concentrated brown tannin coir washwater directly into agricultural canals or drinking ponds.",
            },
            "business_model": {
                "points": [
                    "B2B direct contracts with vegetable nurseries, hydroponic growers, and forest department tree-planting drives",
                    "E-commerce & retail packs of 500 g / 1 kg expanding home-garden cocopeat bricks",
                    "Local partnership collecting fresh coconut husks cleanly from urban juice vendors",
                ],
                "detailed_explanation": "Nursery seedling suppliers appreciate biodegradable pots that plant straight into the ground without ripping off plastic sleeves.",
            },
            "estimated_investment": {
                "points": [
                    "Varies widely between simple leached coir-composting pads (Low–Medium) and hydraulic defibring/brick lines (Medium–High)",
                    "Key capital items: drying yard concrete floor, leach tank + effluent settle basin, EC meter, and press mold",
                    "Check regional Coir Board / MSME cluster machinery price lists and local electricity tariffs carefully",
                ],
                "detailed_explanation": "Small groups can partner with an existing coir mill for pith supply first rather than buying expensive decorticating machinery immediately.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Low-EC tested and composted cocopeat typically commands higher reliability than raw unwashed salt-heavy pith",
                    "Sun-drying weather dependency means factoring monsoon tarps or covered sheds into working cycles",
                ],
                "profit_assumptions": [
                    "Include water pumping, wash-water settling, sun-drying space, and shrink-wrap costs",
                    "Compare loose bulk local sack supply vs pressed brick compression for freight economics",
                ],
                "detailed_explanation": "Enter your local pith transport cost, water/drying labor, press/bag expenses, and confirmed nursery quotes into the estimator below.",
            },
            "potential_customers": {
                "points": [
                    "Commercial horticulture & vegetable seedling nurseries",
                    "Home urban gardeners, terrace vegetable growers, and floriculturists",
                    "Forestry/reforestation nurseries replacing plastic sapling bags",
                ],
                "detailed_explanation": "Clear low-EC lab/batch tags on sacks win long-term trust with professional polyhouse growers.",
            },
            "environmental_benefits": {
                "points": [
                    "Stops massive spontaneous combustion fires inside neglected husk waste dumps",
                    "Replaces mined wetland sphagnum peat moss with renewable agricultural byproduct",
                    "Eliminates millions of single-use black nursery polybags via plantable coir pots",
                ],
                "detailed_explanation": "Zero-burn coir utilization also reduces dengue mosquito breeding in rain-filled discarded urban coconut shells.",
            },
            "faqs": [
                {
                    "q": "Why do seedlings die in unwashed raw coconut pith?",
                    "a": "Untreated coir pith often carries high sodium/potassium salts and phenolics. Clean leaching plus 30–45 days of Coir Board composting resolves this safely.",
                },
                {
                    "q": "Can city coconut stalls provide enough waste?",
                    "a": "Yes—if kept dry/clean of straws, tender coconut husks provide fiber + pith, though mill pith helps consistency for larger brick orders.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Contain and settle tannin-rich washwater on-site rather than releasing untreated dark runoff into public drains/streams",
                    "Provide full PPE (ear plugs, safety goggles, gloves, N95 dust masks) near noisy/dusty defibring or pressing lines under adult supervision",
                    "Register appropriately under MSME Udyam / Coir Board schemes and verify State Pollution Control Board (SPCB) norms for medium wash units",
                    "Guard drying piles against open smoking or sparks to avoid slow smoldering pith fires",
                ],
                "regulatory_notes": "Coir Board (Ministry of MSME, Govt. of India) provides training and MSME enterprise schemes specifically for coir entrepreneurs.",
                "detailed_explanation": "Keep electrical wiring moisture-sealed around leaching water tanks.",
            },
        },
        "hi": {
            "title": "नारियल कॉयर पिथ कम्पोस्टिंग, ग्रो मीडिया व बायो-गमले",
            "short_description": "त्यागे गए नारियल छिलकों और कच्चे कॉयर पिथ को धोकर, कम्पोस्ट कर और दबाकर कम-नमक वाले बागवानी कोकोपीट ब्लॉक तथा जैव-निम्नीकरणीय नर्सरी गमले तैयार करें।",
            "overview": {
                "summary_points": [
                    "आग व टैनिन रिसाव का जोखिम पैदा करने वाले नारियल मिल के पिथ ढेरों को उपयोगी बागवानी माध्यम में बदलता है।",
                    "भारत के कॉयर बोर्ड (Coir Board) की नमक-धुलाई व नाइट्रोजन कम्पोस्टिंग विधियों पर वैज्ञानिक रूप से आधारित।",
                    "प्रेस किए हुए जैव कॉयर गमले काले प्लास्टिक नर्सरी पॉलीबैग का प्रत्यक्ष विकल्प बनते हैं।",
                ],
                "detailed_explanation": "कच्चे कॉयर पिथ में उच्च लवण (EC) और लिग्निन होता है जो पौधों को नुकसान पहुँचा सकता है। साफ़ पानी से धुलाई (लीचिंग) और 30–45 दिनों की कम्पोस्टिंग से यह सुरक्षित व हल्का पॉटिंग माध्यम बनता है।",
            },
            "materials_required": {
                "points": [
                    "डाभ/नारियल पानी स्टॉल के साफ़ छिलके या फाइबर मिल का बिना प्लास्टिक वाला कॉयर पिथ",
                    "अतिरिक्त लवण धोने के लिए स्वच्छ जल व्यवस्था (रिसाव नियंत्रण टैंक सहित)",
                    "कॉयर बोर्ड प्रशिक्षण के अनुसार सुरक्षित जैव कम्पोस्टिंग कल्चर / यूरिया-मुक्त जैविक स्रोत",
                ],
                "detailed_explanation": "शहरी नारियल स्टॉल समूहों से प्लास्टिक स्ट्रॉ रहित साफ़ छिलके एकत्र करना कच्चे माल की नियमित आपूर्ति दे सकता है।",
            },
            "products_services": {
                "points": [
                    "कम-EC वाले धुले कोकोपीट बोरे और दबाए गए 1 किग्रा / 5 किग्रा ब्रिक ब्लॉक",
                    "जैव-निम्नीकरणीय कॉयर रेशा सीडलिंग कप और हैंगिंग बास्केट लाइनर",
                    "फल उद्यानों व सब्ज़ी नर्सरियों के लिए कॉयर पिथ जैविक खाद",
                ],
                "detailed_explanation": "कम्पोस्ट किया गया कोकोपीट जड़ों को हवा देते हुए नमी रोकता है और प्राकृतिक दलदलों से पीट-मॉस खनन की आवश्यकता घटाता है।",
            },
            "skills_required": {
                "points": [
                    "पानी से लवण धुलाई और हैंड-मीटर द्वारा EC (विद्युत चालकता) व pH जाँच",
                    "30–60 दिनों तक कॉयर पिथ का हवादार ढेर कम्पोस्टिंग प्रबंधन",
                    "सुरक्षित ब्लॉक-कंप्रेसर या कप-मोल्डिंग प्रेस का संचालन",
                ],
                "detailed_explanation": "सही EC माप सुनिश्चित करने से नर्सरी खरीदारों का बैच गुणवत्ता पर भरोसा पक्का होता है।",
            },
            "tools_equipment": {
                "points": [
                    "लीचिंग वॉश टैंक व जल-शोधन अवसादन गड्ढे युक्त ढालदार पक्का फर्श",
                    "रोटरी ड्रम छलनी, डिजिटल EC/pH मीटर, धूप-सुखाई यार्ड",
                    "गार्डेड हाइड्रोलिक/मैनुअल ब्रिक या कप प्रेस मशीन (केवल प्रशिक्षित वयस्क संचालन)",
                ],
                "detailed_explanation": "नारियल छिलका कटाई व प्रेस मशीनों पर सख़्त सेफ़्टी गार्ड, कान सुरक्षा व वयस्क देखरेख अनिवार्य है।",
            },
            "safe_process": {
                "steps": [
                    "जूस विक्रेताओं से प्लास्टिक स्ट्रॉ और कचरा रहित सूखे नारियल छिलके अलग लें।",
                    "सुरक्षित मिल उपकरण से रेशा व पिथ अलग करें या सीधे मिल से साफ़ कच्चा पिथ लें।",
                    "पिथ को स्वच्छ पानी से बार-बार धोएँ जब तक EC नर्सरी स्तर तक न आए; गहरे रंग का धुलाई पानी नालों में न बहाकर सेटलिंग टैंक में शोधित करें।",
                    "कॉयर बोर्ड विधि से पिथ को 30–45 दिन कम्पोस्ट कर अतिरिक्त टैनिन/लिग्निन तोड़ें।",
                    "तिरपाल पर धूप में सुखाकर छानें, ब्लॉक या बायो-गमले दबाएँ और प्रेषण से पहले नमूना EC जाँचें।",
                ],
                "detailed_explanation": "गाढ़ा टैनिन युक्त धुलाई जल कभी सीधे सिंचाई नहरों या तालाबों में न छोड़ें।",
            },
            "business_model": {
                "points": [
                    "सब्ज़ी नर्सरियों, हाइड्रोपोनिक उत्पादकों और वन विभाग पौधारोपण को सीधी B2B आपूर्ति",
                    "घरेलू बागवानों हेतु 500 ग्राम / 1 किग्रा कोकोपीट ब्रिक की स्थानीय व ऑनलाइन बिक्री",
                    "शहरी नारियल स्टॉल समूहों से स्वच्छ छिलका संग्रहण भागीदारी",
                ],
                "detailed_explanation": "नर्सरी उत्पादकों को प्लास्टिक थैली फाड़े बिना सीधे ज़मीन में लगने वाले बायो-गमले बहुत उपयोगी लगते हैं।",
            },
            "estimated_investment": {
                "points": [
                    "सरल लीचिंग-कम्पोस्टिंग यार्ड (निम्न–मध्यम) से लेकर ब्रिक प्रेस लाइन (मध्यम–उच्च) तक पूँजी भिन्न होती है",
                    "प्रमुख मदें: पक्का सुखाई फर्श, धुलाई टैंक, EC मीटर और प्रेस मोल्ड",
                    "मशीन दरें व बिजली शुल्क स्थानीय कॉयर बोर्ड / MSME केंद्र से सीधे सत्यापित करें",
                ],
                "detailed_explanation": "छोटे समूह महंगी छिलका-कटाई मशीन खरीदने के बजाय पहले पास की कॉयर मिल से पिथ लेकर शुरुआत कर सकते हैं।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "कम-EC प्रमाणित व कम्पोस्टेड कोकोपीट कच्चे नमकीन पिथ से अधिक विश्वसनीय मांग रखता है",
                    "धूप पर निर्भरता के कारण मानसून में तिरपाल व शेड की व्यवस्था पहले से सोचें",
                ],
                "profit_assumptions": [
                    "पानी पंप, अवसादन टैंक रखरखाव, धूप-सुखाई श्रम व पैकिंग लागत अवश्य शामिल करें",
                    "दूरी के अनुसार खुले बोरों बनाम दबे हुए ब्लॉक की ढुलाई लागत तुलना करें",
                ],
                "detailed_explanation": "नीचे कैलकुलेटर में अपना स्थानीय परिवहन, धुलाई श्रम और नर्सरी खरीद मूल्य दर्ज कर अनुमान निकालें।",
            },
            "potential_customers": {
                "points": [
                    "वाणिज्यिक बागवानी व सब्ज़ी पौध नर्सरियाँ",
                    "शहरी टेरेस व किचन गार्डन उपयोगकर्ता",
                    "प्लास्टिक बैग मुक्त पौधारोपण करने वाली वन व पंचायत नर्सरियाँ",
                ],
                "detailed_explanation": "पैकेट पर स्पष्ट EC रीडिंग अंकित करने से व्यावसायिक पॉलीहाउस खरीदारों का भरोसा बनता है।",
            },
            "environmental_benefits": {
                "points": [
                    "लावारिस नारियल छिलका ढेरों में लगने वाली सुलगती आग की रोकथाम",
                    "प्राकृतिक दलदलों से निकाले जाने वाले पीट-मॉस का नवीकरणीय विकल्प",
                    "बायो-गमलों से करोड़ों एकल-उपयोग काले पॉलीबैग का विकल्प",
                ],
                "detailed_explanation": "शहरों में नारियल के खोल एकत्र होने से वर्षा जल भराव व मच्छर प्रजनन भी घटता है।",
            },
            "faqs": [
                {
                    "q": "बिना धुले कच्चे नारियल पिथ में पौधे क्यों मुरझाते हैं?",
                    "a": "ताज़े पिथ में सोडियम-पोटैशियम लवण व टैनिन अधिक होते हैं। पानी से लीचिंग और 30–45 दिन कम्पोस्टिंग इसे सुरक्षित बनाती है।",
                },
                {
                    "q": "क्या शहरी नारियल पानी स्टॉल पर्याप्त कच्चा माल दे सकते हैं?",
                    "a": "हाँ, यदि प्लास्टिक स्ट्रॉ अलग रखे जाएँ; यद्यपि बड़े ब्रिक ऑर्डर के लिए कॉयर मिल से पिथ लेना स्थिरता देता है।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "टैनिन युक्त धुलाई जल को नालों/नदियों में सीधे न छोड़कर ऑन-साइट सेटलिंग टैंक में शोधित करें",
                    "मशीन के पास इयर प्लग, चश्मा, दस्ताने और N95 मास्क व वयस्क पर्यवेक्षण अनिवार्य रखें",
                    "MSME उद्यम / कॉयर बोर्ड पंजीकरण तथा धुलाई इकाई हेतु SPCB मानक जाँचें",
                    "सूखे पिथ ढेरों के पास धूम्रपान या चिंगारी से पूर्ण बचाव रखें",
                ],
                "regulatory_notes": "कॉयर बोर्ड (MSME मंत्रालय, भारत सरकार) कॉयर उद्यमियों को प्रशिक्षण व योजना मार्गदर्शन प्रदान करता है।",
                "detailed_explanation": "धुलाई पानी टैंकों के आसपास बिजली के तार पूरी तरह नमी-सुरक्षित रखें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 5. AGRICULTURAL WASTE: Mulching & Bio-Compost
    # ------------------------------------------------------------------
    {
        "id": "mulching-bio-compost",
        "category": "agricultural-waste",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-mulching-compost.svg",
            "Diagram illustrating crop straw turned into protective soil mulch and farm compost instead of open stubble burning.",
            "पराली जलाने के बजाय फसल अवशेषों को भूमि मल्च और जैव-कम्पोस्ट बनाने का चित्रण।",
            "Retaining chopped straw as mulch cools soil temperature and cuts evaporation loss cleanly.",
            "कटी पराली की मल्च मिट्टी को ठंडा रखती है और सिंचाई के पानी की बचत करती है।",
        ),
        "supporting_images": [
            _img(
                "cat-agricultural-waste.svg",
                "Zero-burn agricultural biomass recycling model.",
                "पराली दहन-मुक्त कृषि जैव-पदार्थ पुनर्चक्रण मॉडल।",
                "Zero-burn straw management protects air quality and boosts farm humus.",
                "पराली न जलाने से वायु गुणवत्ता सुधरती है और खेत की उर्वरता बढ़ती है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["vermi_icar_podcast"],
            CURATED_YOUTUBE_VIDEOS["vermi_icar_sikkim"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Zero-Burn Straw Mulching & Farm Bio-Compost Service",
            "short_description": "Turn harvested paddy straw, wheat stubble, and orchard trimmings into moisture-saving soil mulch rolls and aerobic farm bio-compost rather than harmful open field residue burning.",
            "overview": {
                "summary_points": [
                    "Addresses urgent stubble-burning air quality problems via mulching mats, straw-bale collection, and compost windrows.",
                    "Requires minimal chemical inputs—uses mechanical shredding, manure/decomposer moisture, and aerobic turning.",
                    "Ideal for rural FPOs (Farmer Producer Organizations), tractor-attachment co-ops, and mushroom-substrate suppliers.",
                ],
                "detailed_explanation": "Open crop-residue burning destroys vital topsoil microbes and releases severe smoke plumes. Collecting dry straw cleanly lets micro-enterprises supply dairy bedding, biodegradable weed-barrier mulch mats, and farm bio-compost to horticulture growers.",
            },
            "materials_required": {
                "points": [
                    "Dry paddy, wheat, sorghum, or sugarcane dry trash free of plastic twine and agro-chemical jugs",
                    "Optional decomposed cattle manure slurry or microbial bio-decomposer starter (for fast composting)",
                    "Clean water source for windrow moistening during dry post-harvest weeks",
                ],
                "detailed_explanation": "Strictly exclude empty pesticide/herbicide bottles or synthetic mulch film from crop-residue stacks to protect soil ecosystems.",
            },
            "products_services": {
                "points": [
                    "Weed-suppressing orchard & strawberry straw mulch bales / stitched mulch rolls",
                    "Windrow bio-compost humus bags sold back to vegetable belts and polyhouses",
                    "Clean chopped wheat/paddy straw supplied to oyster mushroom farms or eco-packaging packers",
                ],
                "detailed_explanation": "Stitched or compacted straw weed mats give orchards clean weed control without plastic black mulch sheets.",
            },
            "skills_required": {
                "points": [
                    "Operating chaff cutters / straw shredders safely under trained supervision",
                    "Monitoring C:N ratio in compost windrows (straw is carbon-heavy and needs moist manure/nitrogen balance)",
                    "Organizing fast post-harvest pickup windows with farmers before next sowing",
                ],
                "detailed_explanation": "Speed during the 2–3 week window between harvesting and next planting is key to convincing farmers not to burn residue.",
            },
            "tools_equipment": {
                "points": [
                    "Guarded chaff cutter / tractor baler / brush shredder (adult trained operation only)",
                    "Pitchforks, windrow tarpaulins, water hose/pump, moisture thermometer probe",
                    "PPE: safety goggles, sturdy boots, leather gloves, and dust masks",
                ],
                "detailed_explanation": "Chaff cutters pose serious pinch/blade hazards—only guarded machines operated by trained adults cleanly lock-out powered drives during clearing.",
            },
            "safe_process": {
                "steps": [
                    "Coordinate harvest dates with participating farmers; keep plastic baler twine and pesticide containers completely separate.",
                    "Bale dry straw neatly for mulch/mushroom substrate or chop cleanly using a guarded chaff cutter for composting.",
                    "Build layered 3–4 ft windrows mixing chopped straw, moist cow-dung slurry, and recommended bio-decomposer culture.",
                    "Turn windrows every 10–14 days keeping core aerated and damp until dark, friable farm compost matures.",
                    "Keep stored dry straw bales far from cooking fires, cigarettes, and faulty wiring to eliminate fire risks.",
                ],
                "detailed_explanation": "Never burn leftover straw edges; return coarse un-rotted stems to the base of the subsequent windrow cycle.",
            },
            "business_model": {
                "points": [
                    "Custom-hiring baling/chopping service + shared straw-mulch & compost revenue through rural FPOs",
                    "Direct straw mulch supply to fruit orchards (strawberries, tomatoes, mangoes) and highway tree-planting drives",
                    "Clean bulk compost back-supply to local vegetable clusters",
                ],
                "detailed_explanation": "FPO shared equipment ownership drastically reduces entry capital per smallholder farmer.",
            },
            "estimated_investment": {
                "points": [
                    "Low entry if sourcing manually baled straw with hand scythes/manual windrows; Medium if sharing a chaff shredder or tractor baler",
                    "Check state agriculture Custom Hiring Center subsidy norms and local tractor/baler rental rates directly",
                ],
                "detailed_explanation": "Avoid assuming uniform machine rental prices; collect 2–3 local Custom Hiring Center quotes before projecting payback.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Fuel/electricity for shredding and local trailer transport represent major variable costs for bulky straw",
                    "Moisture-free storage under waterproof tarps prevents rotting and keeps mulch marketable year-round",
                ],
                "profit_assumptions": [
                    "Include trailer diesel, twine, and labor per ton/bale inside your batch calculation",
                    "Dense compaction lowers per-unit transport expense significantly",
                ],
                "detailed_explanation": "Use the calculator below with local baler/shredder costs and verified orchard or farm delivery rates.",
            },
            "potential_customers": {
                "points": [
                    "Horticulture orchards, berry farms, and vegetable polyhouses",
                    "Oyster mushroom growers needing clean unburned paddy/wheat straw",
                    "Municipal avenue-tree planting & highway green-belt contractors",
                ],
                "detailed_explanation": "Mushroom farms require strictly un-charred, dry, mold-free clean straw—commanding steady regional demand.",
            },
            "environmental_benefits": {
                "points": [
                    "Directly replaces hazardous open stubble burning and winter particulate smog",
                    "Reduces topsoil erosion and slows irrigation water evaporation",
                    "Rebuilds soil organic carbon depleted by intensive cropping",
                ],
                "detailed_explanation": "Healthy organic topsoil retains more rain naturally and cuts downstream agricultural chemical runoff.",
            },
            "faqs": [
                {
                    "q": "How fast does tough paddy straw break down in compost?",
                    "a": "Because paddy straw has high silica and carbon, chopping it to 2–3 inches and wetting thoroughly with aged manure slurry + agricultural decomposer accelerates breakdown.",
                },
                {
                    "q": "Can pesticide-container plastic be stored near straw bales?",
                    "a": "Never. Keep triple-rinsed agro-chemical containers completely isolated for authorized collection channels only.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Follow state and CPCB directions prohibiting open crop-residue burning strictly",
                    "Use blade guards, shut-off switches, goggles, and adult-only operation on chaff cutters/shredders",
                    "Maintain firebreak gaps around dry straw stacks and keep fire sand/extinguishers nearby",
                    "Verify FPO/MSME/Panchayat compliance and Custom Hiring subsidies through local Agriculture Department offices",
                ],
                "regulatory_notes": "Many Indian states and MoA&FW/CPCB frameworks encourage custom hiring centers for zero-burn residue machines.",
                "detailed_explanation": "Check local Krishi Vigyan Kendra advice on recommended decomposer cultures compatible with your soil type.",
            },
        },
        "hi": {
            "title": "पराली न जलाने वाली मल्चिंग व कृषि बायो-कम्पोस्ट सेवा",
            "short_description": "कटी हुई धान पराली, गेहूँ भूसे और बाग छँटाई को खेत जलाने के बजाय नमी-संरक्षक मल्च बेल और हवादार कृषि बायो-कम्पोस्ट में बदलने की सेवा शुरू करें।",
            "overview": {
                "summary_points": [
                    "पराली जलाने से होने वाले गंभीर वायु प्रदूषण का समाधान मल्च मैट, भूसा बेल और कम्पोस्ट ढेरों से करता है।",
                    "रासायनिक निवेश के बिना यांत्रिक कटाई, गोबर घोल/डीकंपोज़र और हवादार पलटाई पर आधारित।",
                    "ग्रामीण किसान उत्पादक संगठनों (FPO), कस्टम हायरिंग केंद्रों व मशरूम भूसा आपूर्ति हेतु आदर्श।",
                ],
                "detailed_explanation": "खेतों में फसल अवशेष जलाने से मिट्टी के उपयोगी सूक्ष्मजीव नष्ट होते हैं। सूखी पराली को समय पर इकट्ठा करने से बाग़ों की मल्चिंग और मशरूम खाद का सुरक्षित व्यवसाय बनता है।",
            },
            "materials_required": {
                "points": [
                    "प्लास्टिक सुतली व कीटनाशक डिब्बों से मुक्त सूखी धान, गेहूँ या गन्ना पत्ती पराली",
                    "गोबर की पतली स्लरी या स्वीकृत माइक्रोबियल बायो-डीकंपोज़र कल्चर",
                    "कटाई के बाद ढेरों को नम रखने हेतु स्वच्छ सिंचाई जल",
                ],
                "detailed_explanation": "खेत से कभी भी खाली कीटनाशक डिब्बे या काली प्लास्टिक मल्च शीट पराली ढेरों में न मिलाएँ।",
            },
            "products_services": {
                "points": [
                    "फल उद्यानों व स्ट्रॉबेरी खेतों के लिए खरपतवार-रोधी पराली मल्च गांठें व रोल",
                    "पॉलीहाउस व सब्ज़ी खेतों के लिए विंडरो बायो-कम्पोस्ट खाद बैग",
                    "ऑयस्टर मशरूम उत्पादकों को साफ़ कटी हुई बिना जली धान/गेहूँ पराली",
                ],
                "detailed_explanation": "सिले हुए या दबाए गए पराली मल्च मैट प्लास्टिक मल्च शीट के बिना खेत की नमी बचाते हैं।",
            },
            "skills_required": {
                "points": [
                    "सुरक्षा गार्ड सहित चाफ़ कटर / श्रेडर का प्रशिक्षित सुरक्षित संचालन",
                    "विंडरो कम्पोस्ट में कार्बन-नाइट्रोजन संतुलन बनाए रखना (पराली हेतु गोबर घोल आवश्यक)",
                    "अगली बुवाई से पहले किसानों से तेज़ कटाई-संग्रहण समन्वय",
                ],
                "detailed_explanation": "कटाई और अगली बुवाई के बीच 2–3 सप्ताह में तेज़ उठाव किसानों को पराली न जलाने को प्रेरित करता है।",
            },
            "tools_equipment": {
                "points": [
                    "सुरक्षा गार्ड युक्त चाफ़ कटर / ट्रैक्टर बेलर / श्रेडर (केवल प्रशिक्षित वयस्क संचालन)",
                    "पावड़ा-कांटा, विंडरो तिरपाल, पानी पाइप व तापमान/नमी जांच छड़",
                    "सुरक्षा चश्मा, मज़बूत जूते, चमड़े के दस्ताने और डस्ट मास्क",
                ],
                "detailed_explanation": "चाफ़ कटर में ब्लेड सुरक्षा अत्यंत महत्वपूर्ण है—जाम साफ़ करने से पहले मशीन पूरी तरह बंद व लॉक करें।",
            },
            "safe_process": {
                "steps": [
                    "किसानों के साथ कटाई तिथि तय करें; प्लास्टिक सुतली व कीटनाशक बोतलें अलग रखें।",
                    "साफ़ सूखी पराली की मल्च बेल बाँधें या कम्पोस्ट हेतु गार्डेड चाफ़ कटर से काटें।",
                    "3–4 फीट ऊँचे ढेर में कटी पराली, गोबर स्लरी व बायो-डीकंपोज़र की परतें जमाएँ।",
                    "हर 10–14 दिन में ढेर पलटें ताकि हवा व नमी से भुरभुरी खाद तैयार हो।",
                    "सूखी पराली के ढेर रसोई आग, चिंगारी व बिजली तारों से सुरक्षित दूरी पर रखें।",
                ],
                "detailed_explanation": "बचे हुए मोटे डंठलों को कभी न जलाएँ—उन्हें अगले कम्पोस्ट ढेर के आधार में बिछा दें।",
            },
            "business_model": {
                "points": [
                    "FPO के माध्यम से किराये पर बेलिंग/कटाई सेवा + मल्च व कम्पोस्ट की साझा बिक्री",
                    "बाग़ानों (आम, टमाटर, बेरी) और राजमार्ग वृक्षारोपण को सीधी पराली मल्च आपूर्ति",
                    "स्थानीय सब्ज़ी क्लस्टरों को तैयार जैविक खाद की पुनः बिक्री",
                ],
                "detailed_explanation": "समूह या FPO द्वारा साझा मशीनरी खरीदने से प्रत्येक किसान की व्यक्तिगत पूँजी घटती है।",
            },
            "estimated_investment": {
                "points": [
                    "हाथ से बेल व कम्पोस्टिंग में निम्न लागत; ट्रैक्टर बेलर/श्रेडर में मध्यम पूँजी (या कस्टम हायरिंग किराया)",
                    "राज्य कृषि कस्टम हायरिंग सेंटर सब्सिडी व स्थानीय ट्रैक्टर किराया सीधे पता करें",
                ],
                "detailed_explanation": "किराये की एकसमान दर मानने के बजाय अपने जिले के 2–3 कस्टम हायरिंग केंद्रों से भाव प्राप्त करें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "कटाई का ईंधन/बिजली व भारी पराली की ट्रॉली ढुलाई प्रमुख परिवर्ती लागत होती है",
                    "वॉटरप्रूफ तिरपाल में सूखा भंडारण साल भर मल्च बेचने योग्य रखता है",
                ],
                "profit_assumptions": [
                    "प्रति टन/बेल बैच गणना में डीजल, सुतली व मज़दूरी अवश्य जोड़ें",
                    "गठरी दबाकर भरने से परिवहन लागत प्रति किग्रा कम होती है",
                ],
                "detailed_explanation": "नीचे कैलकुलेटर में अपने क्षेत्र की मशीन किराया व डिलीवरी दरें डालकर अनुमान परखें।",
            },
            "potential_customers": {
                "points": [
                    "बाग़वानी फल उद्यान, बेरी फ़ार्म व पॉलीहाउस",
                    "बिना जली साफ़ पराली चाहने वाले ऑयस्टर मशरूम उत्पादक",
                    "सड़क किनारे व नगर वृक्षारोपण करने वाले हरित ठेकेदार",
                ],
                "detailed_explanation": "मशरूम केंद्र फफूँद-मुक्त सूखे भूसे की नियमित मांग बनाए रखते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "खेतों में पराली जलाने और सर्दियों के जहरीले धुएँ का सीधा विकल्प",
                    "मिट्टी का कटाव रोकना और सिंचाई जल वाष्पीकरण कम करना",
                    "सघन खेती से घटे मृदा जैविक कार्बन को वापस लौटाना",
                ],
                "detailed_explanation": "स्वस्थ जैविक मिट्टी वर्षा जल को बेहतर सोखती है और रासायनिक अपवाह घटाती है।",
            },
            "faqs": [
                {
                    "q": "कठोर धान पराली कम्पोस्ट में कितनी जल्दी सड़ती है?",
                    "a": "सिलिका अधिक होने के कारण पराली को 2–3 इंच काटकर गोबर घोल व बायो-डीकंपोज़र से गीला करने पर अपघटन तेज़ होता है।",
                },
                {
                    "q": "क्या कीटनाशक डिब्बों की प्लास्टिक पराली के पास रखी जा सकती है?",
                    "a": "कभी नहीं। कृषि-रसायन डिब्बों को तीन बार धोकर केवल अधिकृत संग्रहण माध्यम में अलग रखें।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "खुले में फसल अवशेष जलाने के राज्य व CPCB प्रतिबंधों का पूर्ण पालन करें",
                    "श्रेडर/चाफ़ कटर पर ब्लेड गार्ड, आपातकालीन स्विच, चश्मा और केवल वयस्क संचालन रखें",
                    "सूखे भूसा ढेरों के चारों ओर अग्नि-अवरोधक पट्टी और रेत/अग्निशामक पास रखें",
                    "स्थानीय कृषि कार्यालय से FPO/कस्टम हायरिंग व पंचायत नियम सत्यापित करें",
                ],
                "regulatory_notes": "भारत के कई राज्यों व कृषि/CPCB ढांचों में ज़ीरो-बर्न मशीनों हेतु कस्टम हायरिंग केंद्र प्रोत्साहित किए जाते हैं।",
                "detailed_explanation": "अपनी मिट्टी के अनुकूल डीकंपोज़र कल्चर के लिए नजदीकी कृषि विज्ञान केंद्र (KVK) से सलाह लें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 6. AGRICULTURAL WASTE: Pressed Agri-Residue Products
    # ------------------------------------------------------------------
    {
        "id": "agri-residue-pressed-boards-briquettes",
        "category": "agricultural-waste",
        "difficulty": "advanced",
        "investment": "medium",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-agri-residue-molded.svg",
            "Diagram illustrating clean dry crop husks compressed mechanically in cluster presses into binder-free briquettes and biodegradable trays.",
            "सूखे कृषि छिलकों को बिना रसायन यांत्रिक दबाव से बायोमास ब्रिकेट व जैव-ट्रे में बदलने का चित्रण।",
            "Industrial-grade cluster presses compact dry crop husks cleanly without open burning or toxic glues.",
            "सामूहिक दबाव मशीनें बिना ज़हरीले गोंद के सूखे छिलकों को उपयोगी ब्रिकेट व ट्रे में ढालती हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-agricultural-waste.svg",
                "Agricultural crop residue circular enterprise stream.",
                "कृषि फसल अवशेष चक्रीय उद्यम प्रवाह।",
                "Requires moisture-controlled storage, cluster equipment, and air-compliance checks.",
                "नमी-नियंत्रित भंडारण, मशीन सुरक्षा और वायु मानकों की जाँच आवश्यक है।",
            )
        ],
        "youtube_tutorials": [],
        "references": [
            OFFICIAL_REFS["cpcb_main"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Cluster-Level Biomass Briquettes & Pressed Agri-Fiber Trays",
            "short_description": "Explore collective rural enterprises compressing clean, dry mustard stalks, rice husk, or areca/sugarcane residue into dense biomass heating briquettes or binder-free biodegradable molded packaging trays.",
            "overview": {
                "summary_points": [
                    "Higher-scale rural cluster option transforming bulky agro-husks into dense industrial boiler briquettes or single-use plastic-free tableware/trays.",
                    "Educational guide only—industrial heated platen presses and high-pressure extruders must NOT be improvised DIY.",
                    "Requires consistent dry feedstock below ~12%–15% moisture and tested local SPCB compliance.",
                ],
                "detailed_explanation": "Mustard stalks, groundnut shells, coffee husks, and clean bagasse pulp have strong energy density and fiber structure when compacted at licensed cluster machines. Replacing imported coal in local brick/textile boilers or replacing foam fruit trays builds rural industrial value—provided emissions and machine safety are engineered cleanly.",
            },
            "materials_required": {
                "points": [
                    "Bone-dry groundnut shells, mustard stalks, sawdust, rice husk (non-siliceous or blended), or clean fallen areca sheaths / bagasse",
                    "Moisture content below roughly 12%–15% before high-pressure briquetting",
                    "Food-safe clean water & steam only (never synthetic urea-formaldehyde toxic glues on tableware!)",
                ],
                "detailed_explanation": "Wet feedstock jams presses and wastes power; covered moisture-proof raw material sheds are vital before starting.",
            },
            "products_services": {
                "points": [
                    "Solid biomass fuel logs/briquettes replacing fossil coal in permitted local industrial boilers",
                    "Plastic-free pressed areca-sheath or bagasse food/fruit packaging trays",
                    "Custom residue toll-pressing services for surrounding farmer cooperatives",
                ],
                "detailed_explanation": "Note that rice-husk briquetting creates high ash unless blended, so check boiler buyer ash tolerances carefully.",
            },
            "skills_required": {
                "points": [
                    "Feedstock moisture monitoring and mechanical press preventive maintenance (die/punch lubrication & wear tracking)",
                    "Commercial safety management (3-phase electrical load, dust control, fire prevention)",
                    "B2B boiler/packaging supply contracting and batch quality inspection",
                ],
                "detailed_explanation": "Entrepreneurs should visit a functioning MSME biomass briquetting cluster or KVIC technology demo before raising machinery finance.",
            },
            "tools_equipment": {
                "points": [
                    "Commercial hammer-mill crusher, rotary/solar dryer (if needed), moisture meter",
                    "Factory-built CE/IS-compliant ram/screw briquetting machine or thermostatted leaf/bagasse tray press (strictly no homemade boilers)",
                    "Spark-free electrical panels, dust-collector bag filter, ear defenders, safety boots, and ABC fire extinguishers",
                ],
                "detailed_explanation": "Strictly adult-only certified industrial machinery operations inside non-residential rural/industrial zones.",
            },
            "safe_process": {
                "steps": [
                    "Source clean dry crop stalks/sheaths and screen out stones, nails, and tramp iron (using magnet traps before crushers!).",
                    "Store undercover; measure moisture to ensure dry feedstock before feeding crusher and press.",
                    "Process mechanically through factory-certified guarded briquetting/tray molding dies using lignin heat or food-safe steam—zero toxic resins.",
                    "Cool hot extruded briquettes safely in ventilated racks away from loose dust before bagging.",
                    "Inspect tableware products visually, pack hygienically in kraft cartons, and maintain machine logs.",
                ],
                "detailed_explanation": "Fine dry agricultural dust in enclosed hammer-mill rooms can pose respiratory and dust-flash hazards—install cyclone/bag dust collectors and ban open flames completely.",
            },
            "business_model": {
                "points": [
                    "Long-term biomass off-take agreements with local dairy boilers, textile dyeing plants, or thermal units permitted under SPCB norms",
                    "B2B wholesale supply of biodegradable agri-trays to bakeries, caterers, and fruit packers",
                ],
                "detailed_explanation": "Because industrial machinery needs steady throughput to cover electricity & die replacement wear, lock down realistic feedstock availability within 20–30 km first.",
            },
            "estimated_investment": {
                "points": [
                    "Medium capital requirements: covered shed, 3-phase power connection, crusher, magnet separator, press, and fire-safety setup",
                    "Die-wear parts, electricity kWh per ton, and loader transport weigh significantly in unit expenses",
                    "Request itemized quotations directly from registered domestic machinery builders and verify MSME/PMEGP cluster eligibility",
                ],
                "detailed_explanation": "Do not rely on promotional brochure payback claims—audit real local power rates, moisture levels, and verified boiler buyer pricing.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Briquette selling rates correlate closely with regional steam/heat alternatives (coal/furnace fuel calorific comparisons)",
                    "Agri-tray sales correlate with packaging buyer acceptance and single-use plastic enforcement locally",
                ],
                "profit_assumptions": [
                    "Account for 3-phase electricity, replacement piston/die sleeves, raw stalk procurement, and loading freight",
                    "Factor monsoon storage losses if dry sheds are undersized",
                ],
                "detailed_explanation": "Model raw stalk cost, machine electricity/other production overhead, packaging, and local factory offer price inside the SMSI calculator.",
            },
            "potential_customers": {
                "points": [
                    "Small dairies, food processors, and industrial boilers shifting away from coal/petcoke",
                    "Catering businesses, bakeries, and organic fruit exporters replacing polystyrene/plastic trays",
                ],
                "detailed_explanation": "Providing ash% and moisture% lab tests helps institutional boiler operators approve trials.",
            },
            "environmental_benefits": {
                "points": [
                    "Prevents open winter field burning of mustard/paddy residue",
                    "Displaces mined fossil coal in permitted local industrial heat boilers",
                    "Replaces persistent foam & thin plastic packaging under PWM single-use bans",
                ],
                "detailed_explanation": "Closed-loop rural valorization turns seasonal post-harvest surpluses into steady clean energy or compostable tableware.",
            },
            "faqs": [
                {
                    "q": "Do biomass briquettes need chemical glue binders?",
                    "a": "Clean dry wood/stalks use natural plant lignin activated cleanly under commercial die pressure and friction heat—toxic synthetic glues must never be added.",
                },
                {
                    "q": "Why are curated YouTube videos currently listed as pending here?",
                    "a": "Because cluster machinery varies widely, SMSI avoids linking promotional unverified factory ads; we will add only neutral institutional training videos once independently verified.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Obtain applicable State Pollution Control Board (SPCB) Consent to Establish/Operate (CTE/CTO), factory safety inspection, and 3-phase fire clearances",
                    "For pressed food-contact trays, ensure hygienic wash lines and check FSSAI food-contact packaging compliance—never use pesticide-tainted crop waste",
                    "Enforce strict adult-only certified staffing, dust masks, lockout-tagout maintenance, and fire suppression near dry biomass stacks",
                    "Check Udyam MSME registration and municipal zoning away from dense residential homes",
                ],
                "regulatory_notes": "Cluster units involve mechanical crushing, high pressure, and industrial electricity—formal regulatory permissions must precede commercial production.",
                "detailed_explanation": "Always install magnetic metal traps before hammer-mills because stray iron bolts striking high-speed blades cause spark fires.",
            },
        },
        "hi": {
            "title": "क्लस्टर-स्तरीय बायोमास ब्रिकेट व प्रेस्ड कृषि-रेशा ट्रे",
            "short_description": "साफ़ सूखी सरसों डंठल, भूसी या सुपारी/गन्ना खोई को औद्योगिक बॉयलर ईंधन ब्रिकेट अथवा गोंद-रहित जैव-निम्नीकरणीय पैकिंग ट्रे में बदलने वाले ग्रामीण क्लस्टर उद्यम समझें।",
            "overview": {
                "summary_points": [
                    "बड़े ग्रामीण क्लस्टर स्तर पर कृषि भूसी को कोयले के विकल्प बॉयलर ब्रिकेट या एकल-उपयोग प्लास्टिक मुक्त ट्रे में बदलता है।",
                    "केवल शैक्षिक परिचय—उच्च-दाब ब्रिकेटिंग प्रेस या हीटेड मोल्डिंग मशीनें कभी घर पर DIY न बनाएँ।",
                    "~12%–15% से कम नमी वाला सूखा कच्चा माल व SPCB अनुमतियाँ अनिवार्य हैं।",
                ],
                "detailed_explanation": "सरसों डंठल, मूंगफली छिलका व सूखी गन्ना खोई प्रमाणित क्लस्टर मशीनों में दबकर उच्च ऊर्जा वाले ठोस ब्रिकेट या फूड-ग्रेड जैव ट्रे बन जाते हैं—बशर्ते धूल नियंत्रण व मशीन सुरक्षा मानकों का पालन हो।",
            },
            "materials_required": {
                "points": [
                    "पूर्णतः सूखे मूंगफली छिलके, सरसों डंठल, लकड़ी बुरादा या साफ़ गिरे सुपारी पत्ते/खोई",
                    "ब्रिकेटिंग से पहले नमी ~12%–15% से कम होनी आवश्यक",
                    "खाद्य-संपर्क ट्रे हेतु केवल स्वच्छ जल व भाप (कभी जहरीले यूरिया-फॉर्मल्डिहाइड गोंद का उपयोग नहीं!)",
                ],
                "detailed_explanation": "गीला कच्चा माल मशीन जाम करता है और बिजली बर्बाद करता है; इसलिए सूखा भंडारण शेड अत्यंत आवश्यक है।",
            },
            "products_services": {
                "points": [
                    "स्वीकृत औद्योगिक बॉयलरों में कोयले की जगह चलने वाले ठोस बायोमास ब्रिकेट",
                    "थर्माकोल व प्लास्टिक ट्रे के विकल्प हेतु प्रेस की गई सुपारी-पत्ता या खोई पैकिंग ट्रे",
                    "आस-पास की किसान सहकारी समितियों के लिए कस्टम ब्रिकेटिंग सेवा",
                ],
                "detailed_explanation": "धान भूसी ब्रिकेट में राख अधिक होती है—अतः बॉयलर खरीदार की राख सीमा पहले जाँचें।",
            },
            "skills_required": {
                "points": [
                    "कच्चे माल की नमी जांच व डाई/पंच रखरखाव",
                    "थ्री-फ़ेज़ विद्युत भार, धूल नियंत्रण और अग्नि सुरक्षा प्रबंधन",
                    "B2B बॉयलर/पैकेजिंग आपूर्ति अनुबंध और बैच गुणवत्ता जांच",
                ],
                "detailed_explanation": "मशीन कर्ज लेने से पहले किसी कार्यरत MSME बायोमास क्लस्टर या KVIC प्रदर्शन इकाई का प्रत्यक्ष अवलोकन करें।",
            },
            "tools_equipment": {
                "points": [
                    "वाणिज्यिक हैमर-मिल क्रशर, सौर/यांत्रिक ड्रायर (आवश्यकतानुसार) व नमी मीटर",
                    "फैक्ट्री-प्रमाणित CE/IS मानक ब्रिकेटिंग मशीन या थर्मोस्टैट लीफ-ट्रे प्रेस (कोई घरेलू बॉयलर नहीं)",
                    "स्पार्क-रहित पैनल, डस्ट कलेक्टर बैग फिल्टर, इयर डिफेंडर, सुरक्षा जूते व ABC अग्निशामक",
                ],
                "detailed_explanation": "आवासीय क्षेत्रों से दूर औद्योगिक क्षेत्र में केवल प्रशिक्षित वयस्क स्टाफ द्वारा प्रमाणित मशीन संचालन।",
            },
            "safe_process": {
                "steps": [
                    "सूखी फसल डंठल एकत्र कर क्रशर से पहले पत्थर, कीलें और लोहे के टुकड़े चुंबकीय जाल से अलग करें।",
                    "ढके हुए शेड में रखकर नमी जांच के बाद ही क्रशर व प्रेस में डालें।",
                    "प्राकृतिक लिग्निन ताप या सुरक्षित भाप द्वारा फैक्ट्री-गार्डेड डाई में दबाएँ—कोई विषाक्त रासायनिक गोंद न मिलाएँ।",
                    "गर्म ब्रिकेट को ढीली धूल से दूर हवादार रैक पर सुरक्षित ठंडा कर बोरों में भरें।",
                    "खाद्य ट्रे की स्वच्छता जाँच कर क्राफ्ट डिब्बों में पैक करें व मशीन लॉग रखें।",
                ],
                "detailed_explanation": "बंद क्रशर कक्ष में बारीक सूखी धूल श्वसन और चिंगारी-आग का जोखिम लाती है—साइक्लोन डस्ट कलेक्टर व पूर्ण अग्नि निषेध लागू रखें।",
            },
            "business_model": {
                "points": [
                    "SPCB नियमों के अनुरूप स्थानीय डेयरी व कपड़ा उद्योग बॉयलरों के साथ दीर्घकालिक ब्रिकेट आपूर्ति अनुबंध",
                    "बेकरी, केटरर्स व फल पैकर्स को जैव-निम्नीकरणीय ट्रे की थोक बिक्री",
                ],
                "detailed_explanation": "मशीन बिजली व डाई खर्च निकालने हेतु 20–30 किमी दायरे में स्थिर कच्चे माल की उपलब्धता पहले पक्की करें।",
            },
            "estimated_investment": {
                "points": [
                    "मध्यम पूँजी: कवर्ड शेड, 3-फ़ेज़ कनेक्शन, क्रशर, मैग्नेट ट्रैप, प्रेस व अग्नि-सुरक्षा प्रणाली",
                    "डाई-पार्ट घिसावट, बिजली खर्च और ढुलाई लागत इकाई व्यय को प्रभावित करती है",
                    "पंजीकृत घरेलू मशीन निर्माताओं से लिखित कोटेशन लें और MSME/PMEGP क्लस्टर पात्रता जाँचें",
                ],
                "detailed_explanation": "प्रचार ब्रोशर के मुनाफा दावों के बजाय स्थानीय बिजली दर व बॉयलर खरीद मूल्य स्वयं जाँचें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "ब्रिकेट मूल्य स्थानीय बॉयलर ईंधन (कोयला आदि) के कैलोरी मान पर निर्भर रहता है",
                    "एग्री-ट्रे मांग एकल-उपयोग प्लास्टिक प्रतिबंध के क्रियान्वयन से जुड़ी होती है",
                ],
                "profit_assumptions": [
                    "थ्री-फ़ेज़ बिजली, घिसी डाई/पिस्टन बदल, कच्चे डंठल व लोडर भाड़े को गणना में जोड़ें",
                    "मानसून में नमी हानि रोकने हेतु पर्याप्त ढके गोदाम का खर्च मानें",
                ],
                "detailed_explanation": "नीचे कैलकुलेटर में वास्तविक डंठल खरीद, मशीन बिजली/अन्य व्यय व कारखाना प्रस्ताव मूल्य दर्ज करें।",
            },
            "potential_customers": {
                "points": [
                    "कोयला कम करने वाले छोटे डेयरी, खाद्य प्रसंस्करण व कपड़ा बॉयलर",
                    "थर्माकोल ट्रे हटाने वाले केटरर, बेकरी व फल पैकर",
                ],
                "detailed_explanation": "राख प्रतिशत व नमी प्रयोगशाला रिपोर्ट देने से औद्योगिक खरीदार आसानी से ट्रायल मंज़ूर करते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "सरसों/धान अवशेषों को सर्दियों में खेतों में जलाने से बचाव",
                    "अनुमत स्थानीय बॉयलरों में खनन कोयले का नवीकरणीय विकल्प",
                    "PWM नियमों के अनुरूप फोम व पतली प्लास्टिक पैकेजिंग की कमी",
                ],
                "detailed_explanation": "कटाई के बाद अतिरिक्त कृषि बायोमास से ग्रामीण स्वच्छ ऊर्जा व कम्पोस्टेबल पैकेजिंग बनती है।",
            },
            "faqs": [
                {
                    "q": "क्या बायोमास ब्रिकेट बनाने में रासायनिक गोंद लगता है?",
                    "a": "नहीं। साफ़ सूखे डंठलों में प्राकृतिक लिग्निन दबाव व घर्षण की गर्मी से बंध जाता है—ज़हरीला सिंथेटिक गोंद कभी न मिलाएँ।",
                },
                {
                    "q": "यहाँ क्यूरेटेड YouTube वीडियो अभी लंबित क्यों दिखाए गए हैं?",
                    "a": "क्लस्टर मशीनें अलग-अलग होने से SMSI प्रचारक फैक्ट्री विज्ञापन नहीं जोड़ता; केवल स्वतंत्र रूप से सत्यापित संस्थागत प्रशिक्षण वीडियो ही जोड़े जाते हैं।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "उत्पादन से पहले SPCB की CTE/CTO अनुमति, फैक्ट्री सुरक्षा व 3-फ़ेज़ अग्नि एनओसी प्राप्त करें",
                    "खाद्य-संपर्क ट्रे हेतु स्वच्छ धुलाई व FSSAI मानक जाँचें—कीटनाशक-युक्त कचरा कभी न लें",
                    "केवल प्रशिक्षित वयस्क स्टाफ, डस्ट मास्क, लॉकआउट-टैगआउट रखरखाव और अग्नि नियंत्रण अनिवार्य रखें",
                    "आवासीय क्षेत्र से दूर औद्योगिक ज़ोन में उद्यम MSME पंजीकरण कराएँ",
                ],
                "regulatory_notes": "क्लस्टर इकाइयों में उच्च दाब व औद्योगिक बिजली शामिल होती है—सभी वैधानिक स्वीकृतियाँ आवश्यक हैं।",
                "detailed_explanation": "हैमर-मिल से पहले हमेशा चुंबकीय लोहा ट्रैप लगाएँ ताकि लोहे की कीलों से चिंगारी व आग न लगे।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 7. E-WASTE & SPECIAL-CARE: Authorized Collection Partner (Education Only)
    # ------------------------------------------------------------------
    {
        "id": "ewaste-authorized-collection-point",
        "category": "ewaste-special-care",
        "difficulty": "intermediate",
        "investment": "medium",
        "restricted_education_only": True,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-ewaste-collection.svg",
            "Compliance diagram showing sealed intact e-waste collected cleanly by authorized drop-off partners for CPCB EPR recyclers without DIY opening.",
            "बिना घरेलू तोड़फोड़ या रसायन के साबुत ई-कचरे को अधिकृत संग्रहण केंद्र से CPCB EPR पुनर्चक्रक तक पहुँचाने का आरेख।",
            "E-Waste collection models operate strictly as authorized aggregation & handover—zero DIY dismantling or chemical work.",
            "ई-कचरा कार्य केवल अधिकृत संग्रहण और सुपुर्दगी तक सीमित है—घर पर तोड़फोड़ या अम्लीय प्रक्रिया पूर्णतः वर्जित है।",
        ),
        "supporting_images": [
            _img(
                "cat-ewaste-special.svg",
                "Special-care safety pathway keeping batteries, bulbs, and electronics out of DIY processing.",
                "बैटरी, बल्ब व इलेक्ट्रॉनिक्स को अनधिकृत व घरेलू प्रसंस्करण से बचाने वाला सुरक्षा मार्ग।",
                "Intact collection protects workers and groundwater from lead, mercury, cadmium, and lithium fires.",
                "साबुत संग्रहण सीसा, पारा, कैडमियम और लिथियम बैटरी आग से श्रमिकों व भूजल की सुरक्षा करता है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["ewaste_karo_sambhav"],
            CURATED_YOUTUBE_VIDEOS["ewaste_epr_portal"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_ewaste"],
            OFFICIAL_REFS["cpcb_main"],
            OFFICIAL_REFS["basel_conv"],
        ],
        "en": {
            "title": "Authorized E-Waste Collection & CPCB EPR Handover Partner (Education Only)",
            "short_description": "Learn how compliant neighborhood collection drives, apartment drop-off desks, and registered aggregators safely store intact e-waste and batteries for licensed CPCB EPR recyclers without unsafe DIY dismantling.",
            "overview": {
                "summary_points": [
                    "Educational and regulatory orientation ONLY—strictly forbids home/backyard dismantling, acid PCB gold leaching, cable burning, or battery opening.",
                    "Explains India's E-Waste (Management) Rules 2022 where recyclers, refurbishers, and producers must operate on the CPCB EPR portal.",
                    "Compliant livelihoods focus on safe intact collection drives, corporate/campus drop-off logistics, and documented handover to licensed recyclers/PROs.",
                ],
                "detailed_explanation": "Informal burning of wires and backyard acid-stripping of circuit boards exposes workers and children to lead, dioxins, mercury, and chemical burns while wasting recoverable metals. Responsible social enterprises act as transparent collection partners—signing formal agreements with CPCB-registered recyclers or Producer Responsibility Organizations (PROs) and providing verified collection drives with data-wipe awareness.",
            },
            "materials_required": {
                "points": [
                    "Discarded intact small electronics: old feature phones, laptops, chargers, routers, keyboards, and household appliances",
                    "Terminal-taped spent batteries stored ONLY in cool fire-safe insulated containers (strictly intact—never crushed or opened)",
                    "Note: Fluorescent lamps/CFLs (mercury hazard), expired medicines, and biomedical sharps are NOT DIY trade items—route ONLY via municipal/biomedical safe drop-off",
                ],
                "detailed_explanation": "Keep swollen or damaged lithium-ion batteries separated cleanly inside sand-bucket or fire-rated mineral drums in cool shade away from other electronics.",
            },
            "products_services": {
                "points": [
                    "Scheduled apartment, school, and office e-waste collection camp organization for authorized PROs",
                    "Non-destructive consumer guidance on factory resets / secure personal data removal before handover",
                    "Clean bulk sorting (laptops vs cables vs printers—intact!) weighed and transferred on manifest receipts to licensed recyclers",
                ],
                "detailed_explanation": "Value comes from clean aggregation logistics, public trust, and verified CPCB EPR traceability—not unauthorized processing.",
            },
            "skills_required": {
                "points": [
                    "Understanding E-Waste (Management) Rules, 2022 & CPCB EPR portal registration compliance rules",
                    "Battery fire safety (terminal taping, avoiding puncturing/stacking loose cells)",
                    "Inventory logging, chain-of-custody manifest paperwork, and community education outreach",
                ],
                "detailed_explanation": "Every person handling storage rooms must know fire-safety response and why broken CRT glass or leaking cells require specialized containment.",
            },
            "tools_equipment": {
                "points": [
                    "Lockable dry waterproof indoor storage cages/bins with clear 'E-Waste Only — Do Not Open' signage",
                    "Electrical insulation tape for battery terminals, non-conductive storage totes, and vermiculite/dry sand bucket for lithium safety",
                    "Platform weighing scale, inventory logbook/manifest system, Class D / ABC fire extinguishers, and heavy insulated gloves",
                ],
                "detailed_explanation": "Notice NO hammers, torches, soldering baths, acid vats, or shredders belong at a collection/awareness point.",
            },
            "safe_process": {
                "steps": [
                    "First verify official CPCB/SPCB state-wise registered e-waste recycler & PRO partner lists and obtain written tie-up/registration before collecting.",
                    "Host awareness camps asking residents to wipe personal data and bring ONLY dry intact devices (never smash screens or bulbs).",
                    "Tape all exposed battery terminals cleanly and store intact lithium devices loosely in cool ventilated metal/non-flammable bins—zero stacking under weight.",
                    "Weigh and log incoming intact batches neatly by category without unscrewing sealed hazardous sub-components.",
                    "Dispatch timely loads via authorized vehicle directly to the CPCB-registered recycler and archive official transfer receipts.",
                ],
                "detailed_explanation": "If a device contains intact batteries, never puncture or overheat it. Keep mercury-bearing lamps cushioned separately in rigid boxes until municipal authorized pickup.",
            },
            "business_model": {
                "points": [
                    "Contracted collection partner / outreach agency working strictly under CPCB-registered EPR recyclers or PROs",
                    "Corporate IT asset disposal coordination where authorized licensed recyclers issue official Destruction/Recycling Certificates",
                    "Community educational campaigns funded via institutional sustainability/EPR awareness drives",
                ],
                "detailed_explanation": "Under India's 2022 E-Waste Rules, trading waste electronics to unregistered scrap dealers is prohibited—compliance documentation IS the core asset.",
            },
            "estimated_investment": {
                "points": [
                    "Costs center on dry lockable storage space, insulated containers, fire safety equipment, digital scale, and CPCB/SPCB compliance filings",
                    "No heavy smelting/dismantling plant cost is incurred when working purely as an authorized aggregation/awareness partner",
                    "Verify official CPCB EPR portal guidance, SPCB authorization fees, and recycler partner pickup terms before committing funds",
                ],
                "detailed_explanation": "Setting up a licensed full dismantling or recycling facility requires substantial industrial investment, pollution control hardware, and strict CPCB/SPCB authorization.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Compensation derives from verified weights collected cleanly under authorized recycler/PRO contracts or campus awareness retainers",
                    "Never rely on illegal informal scrap market rates that bypass environmental safeguards",
                ],
                "profit_assumptions": [
                    "Include dry rent, fire safety kits, transport logistics, and compliance documentation costs",
                    "Low density/mixed drives require critical cluster volume before vehicle pickup breaks even",
                ],
                "detailed_explanation": "Use the estimator below strictly to gauge pickup vehicle costs, storage/packaging overhead, and confirmed authorized partner per-kg payouts.",
            },
            "potential_customers": {
                "points": [
                    "CPCB-registered E-Waste Recyclers & Producer Responsibility Organizations (PROs)",
                    "Colleges, schools, residential RWAs, and small IT offices needing documented green disposal",
                ],
                "detailed_explanation": "Offices and universities actively seek transparent chain-of-custody proof showing waste never went to backyard burning yards.",
            },
            "environmental_benefits": {
                "points": [
                    "Eliminates toxic open cable burning, dioxins, and backyard cyanide/acid river contamination",
                    "Recovers critical copper, aluminum, and precious metals safely inside controlled licensed plants",
                    "Stops landfill fires sparked by crushed lithium batteries",
                ],
                "detailed_explanation": "Proper formal channeling protects informal workers' health while preserving scarce critical minerals.",
            },
            "faqs": [
                {
                    "q": "Can anyone buy old circuit boards at home to extract gold or copper?",
                    "a": "Absolutely NOT. Acid leaching and PCB heating emit lethal dioxins, furans, and heavy metal fumes and violate CPCB E-Waste Rules. Route PCBs intact only to licensed CPCB-registered recyclers.",
                },
                {
                    "q": "What about expired medicines, batteries, or broken tube lights?",
                    "a": "Never open or process them DIY. Expired pharmaceuticals and broken mercury bulbs must go strictly to authorized municipal/pharmacy take-back or specialized hazardous facilities—not to small business crafts.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Mandatory compliance with CPCB E-Waste (Management) Rules, 2022 and amendments — dealing with unregistered entities is strictly prohibited",
                    "Strictly NO DIY dismantling of CRTs, Li-ion batteries, compressors, circuit boards, mercury lamps, or medical/sanitary items",
                    "Adult-only authorized staffing in dry ventilated storage rooms equipped with ABC/Class-D fire readiness and terminal-taping protocol",
                    "Verify official State Pollution Control Board (SPCB) and CPCB EPR portal registration requirements before launching any commercial collection activity",
                ],
                "regulatory_notes": "Official portal guidance and lists of registered recyclers/refurbishers are hosted by CPCB at eprewastecpcb.in and cpcb.gov.in.",
                "detailed_explanation": "This module exists purely for educational orientation and authorized compliance—SMSI never publishes instructions for hazardous DIY extraction or unregistered processing.",
            },
        },
        "hi": {
            "title": "अधिकृत ई-कचरा संग्रहण एवं CPCB EPR भागीदारी (केवल शिक्षा व वैध चैनल)",
            "short_description": "जानें कि किस प्रकार कॉलोनी संग्रहण अभियान, सोसाइटी ड्रॉप-ऑफ़ डेस्क और अधिकृत एग्रीगेटर बिना घरेलू तोड़फोड़ के साबुत ई-कचरे व बैटरियों को लाइसेंस प्राप्त CPCB EPR पुनर्चक्रकों तक सुरक्षित पहुँचाते हैं।",
            "overview": {
                "summary_points": [
                    "केवल शैक्षिक और नियामक मार्गदर्शन—घर पर ई-कचरा तोड़ना, अम्ल से धातु निकालना, तार जलाना या बैटरी खोलना सख़्त वर्जित है।",
                    "भारत के ई-कचरा (प्रबंधन) नियम 2022 के अंतर्गत CPCB EPR पोर्टल पंजीकरण की अनिवार्य भूमिका समझाता है।",
                    "वैध कार्य केवल साबुत संग्रहण अभियान, डेटा वाइप जागरूकता और अधिकृत पुनर्चक्रक तक पारदर्शी सुपुर्दगी तक सीमित है।",
                ],
                "detailed_explanation": "अनधिकृत स्थानों पर तार जलाने या सर्किट बोर्ड पर तेज़ाब डालने से सीसा, पारा और विषैले धुएँ से गंभीर स्वास्थ्य व भूजल क्षति होती है। जिम्मेदार संस्थाएँ केवल साबुत उपकरण एकत्र कर CPCB-पंजीकृत पुनर्चक्रकों या PRO को सौंपती हैं।",
            },
            "materials_required": {
                "points": [
                    "साबुत पुराने मोबाइल फ़ोन, चार्जर, लैपटॉप, कीबोर्ड, राउटर और छोटे घरेलू उपकरण",
                    "टर्मिनल पर टेप लगी साबुत प्रयुक्त बैटरियाँ (ठंडे अग्निरोधी डिब्बे में—कभी काटें या कुचलें नहीं)",
                    "नोट: ट्यूबलाइट/CFL (पारा जोखिम), समाप्त दवाएँ व सैनिटरी कचरा व्यापारिक वस्तु नहीं हैं—केवल नगर अधिकृत निपटान में दें",
                ],
                "detailed_explanation": "फूली हुई या क्षतिग्रस्त लिथियम बैटरी को तुरंत सूखी रेत या अलग अग्निरोधी डिब्बे में ठंडी छाया में अलग रखें।",
            },
            "products_services": {
                "points": [
                    "अधिकृत PRO के लिए अपार्टमेंट, स्कूल व दफ़्तर ई-कचरा संग्रहण शिविर आयोजन",
                    "सुपुर्दगी से पहले सुरक्षित डेटा रीसेट (Data Wipe) हेतु नागरिक मार्गदर्शन",
                    "साबुत श्रेणियों की गिनती, तौल और अधिकृत पुनर्चक्रक को प्रमाणित मैनिफ़ेस्ट सुपुर्दगी",
                ],
                "detailed_explanation": "इस मॉडल का वास्तविक मूल्य पारदर्शी लॉजिस्टिक्स, जन विश्वास और कानूनी प्रमाणन (Recycling Certificate) में है।",
            },
            "skills_required": {
                "points": [
                    "ई-कचरा (प्रबंधन) नियम 2022 और CPCB EPR पोर्टल अनुपालन की समझ",
                    "बैटरी अग्नि सुरक्षा (टर्मिनल टेपिंग, दबाव से बचाव)",
                    "इन्वेंट्री रजिस्टर, भार रिकॉर्ड और सामुदायिक जागरूकता संचार",
                ],
                "detailed_explanation": "भंडारण स्थान सँभालने वाले हर वयस्क को बैटरी आग और टूटी ट्यूबलाइट की सुरक्षा जानकारी होनी चाहिए।",
            },
            "tools_equipment": {
                "points": [
                    "ताला-युक्त सूखे इनडोर संग्रहण बिन ('केवल साबुत ई-कचरा—खोलें नहीं' लेबल सहित)",
                    "बैटरी टर्मिनल हेतु विद्युत रोधी टेप, अग्निरोधी कंटेनर और लिथियम सुरक्षा हेतु सूखी रेत की बाल्टी",
                    "तौल काँटा, इन्वेंट्री रजिस्टर, ABC/वर्ग-D अग्निशामक यंत्र और भारी दस्ताने",
                ],
                "detailed_explanation": "संग्रहण केंद्र पर हथौड़े, गैस टॉर्च, सोल्डरिंग भट्ठी या अम्ल ड्रम कभी नहीं होने चाहिए।",
            },
            "safe_process": {
                "steps": [
                    "सबसे पहले अधिकृत CPCB/SPCB पंजीकृत ई-कचरा पुनर्चक्रकों की सूची जाँचें और लिखित समझौता/अनुमति प्राप्त करें।",
                    "जागरूकता शिविर लगाएँ जहाँ नागरिक व्यक्तिगत डेटा मिटाकर केवल सूखे और साबुत उपकरण जमा करें।",
                    "सभी बैटरियों के खुले टर्मिनलों पर टेप लगाएँ और ठंडे, हवादार धातु/अग्निरोधी डिब्बों में बिना भारी दबाव के रखें।",
                    "किसी भी सील हिस्से को खोले बिना साबुत भार व श्रेणी दर्ज करें।",
                    "समय पर अधिकृत वाहन द्वारा CPCB-पंजीकृत संयंत्र तक भेजें और आधिकारिक रसीद सुरक्षित रखें।",
                ],
                "detailed_explanation": "बैटरी युक्त किसी भी उपकरण को न कुचलें और न ही गर्म करें। बल्बों को गद्देदार डिब्बे में नगर अधिकृत निपटान तक अलग रखें।",
            },
            "business_model": {
                "points": [
                    "CPCB-पंजीकृत EPR पुनर्चक्रक या PRO के साथ अनुबंधित संग्रहण व जागरूकता भागीदार",
                    "संस्थानों व दफ़्तरों हेतु प्रमाणित IT उपकरण निपटान समन्वय",
                    "स्कूलों व आवासीय परिसरों में जागरूकता एवं संग्रहण अभियान",
                ],
                "detailed_explanation": "ई-कचरा नियम 2022 के तहत अपंजीकृत कबाड़ी को ई-कचरा बेचना गैरकानूनी है—कानूनी दस्तावेज़ ही मुख्य विश्वास आधार है।",
            },
            "estimated_investment": {
                "points": [
                    "मुख्य लागत मद: सूखा ताला-युक्त भंडारण कमरा, अग्नि सुरक्षा उपकरण, कंटेनर, तौल काँटा और SPCB/CPCB पंजीकरण प्रक्रिया",
                    "केवल संग्रहण भागीदार बनने पर महंगे औद्योगिक संयंत्र की पूंजी नहीं लगती",
                    "काम शुरू करने से पहले अधिकृत CPCB/SPCB नियम और भागीदार पुनर्चक्रक शर्तें अवश्य सत्यापित करें",
                ],
                "detailed_explanation": "पूर्ण रीसाइक्लिंग प्लांट स्थापित करने के लिए बड़े औद्योगिक निवेश, प्रदूषण नियंत्रण यंत्र और कड़े सरकारी लाइसेंस लगते हैं।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "अधिकृत पुनर्चक्रक/PRO समझौते के अंतर्गत प्रमाणित वजन या जागरूकता सेवा शुल्क से आय होती है",
                    "अवैध अनौपचारिक दरों पर कभी निर्भर न रहें जो पर्यावरण कानून तोड़ती हैं",
                ],
                "profit_assumptions": [
                    "कमरा किराया, अग्नि सुरक्षा, तौल-पैकिंग और अधिकृत वाहन भाड़ा लागत में शामिल करें",
                    "न्यूनतम वाहन भार पूरा होने पर पिकअप किफायती बनता है",
                ],
                "detailed_explanation": "नीचे दिए कैलकुलेटर में अपने शहर के कमरे/वाहन खर्च और अधिकृत भागीदार दरों से अनुमान जाँचें।",
            },
            "potential_customers": {
                "points": [
                    "CPCB-पंजीकृत ई-कचरा पुनर्चक्रक और PRO संस्थाएँ",
                    "कॉलेज, स्कूल, आवासीय कॉलोनियाँ और छोटे कार्यालय जिन्हें प्रमाणित निपटान चाहिए",
                ],
                "detailed_explanation": "संस्थान चाहते हैं कि उनका पुराना इलेक्ट्रॉनिक कचरा अवैध जलावन या अम्ल भट्टियों में न जाए।",
            },
            "environmental_benefits": {
                "points": [
                    "खुले में तार जलाने और नदियों में तेज़ाब बहाने से होने वाला भारी प्रदूषण रुकता है",
                    "लाइसेंस प्राप्त संयंत्रों में तांबा, एल्यूमीनियम व दुर्लभ धातुओं की सुरक्षित पुनर्प्राप्ति होती है",
                    "कचरा गाड़ियों में लिथियम बैटरी से लगने वाली आग का खतरा समाप्त होता है",
                ],
                "detailed_explanation": "औपचारिक संग्रहण श्रमिकों की सेहत और कीमती खनिजों दोनों की रक्षा करता है।",
            },
            "faqs": [
                {
                    "q": "क्या कोई व्यक्ति घर पर सर्किट बोर्ड से सोना या तांबा निकाल सकता है?",
                    "a": "बिल्कुल नहीं। तेज़ाब या आंच से सर्किट बोर्ड जलाना जानलेवा विषैली गैस फैलाता है और CPCB ई-कचरा नियमों का उल्लंघन है। इन्हें हमेशा साबुत केवल पंजीकृत संयंत्रों को दें।",
                },
                {
                    "q": "समाप्त दवाओं, बल्ब या बैटरियों का क्या करें?",
                    "a": "इन्हें घर पर कभी न खोलें या रीसायकल न करें। इन्हें केवल नगर अधिकृत संग्रहण या फार्मेसी टेक-बैक केंद्रों तक सुरक्षित पहुँचाएँ।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "CPCB ई-कचरा (प्रबंधन) नियम 2022 व संशोधनों का कड़ा पालन अनिवार्य — अपंजीकृत संस्थाओं से लेनदेन वर्जित है",
                    "CRT स्क्रीन, लिथियम बैटरी, बल्ब, सर्किट बोर्ड, दवा या सैनिटरी कचरे पर कोई भी घरेलू तोड़फोड़ या रसायन प्रयोग पूर्णतः वर्जित",
                    "केवल प्रशिक्षित वयस्कों द्वारा सूखे हवादार कक्ष में टर्मिनल टेपिंग व अग्नि सुरक्षा उपकरणों सहित संग्रहण",
                    "व्यावसायिक शुरुआत से पहले राज्य प्रदूषण नियंत्रण बोर्ड (SPCB) और eprewastecpcb.in पर अधिकृत नियम जाँचें",
                ],
                "regulatory_notes": "पंजीकृत पुनर्चक्रकों व EPR नियमों की आधिकारिक जानकारी eprewastecpcb.in और cpcb.gov.in पर उपलब्ध है।",
                "detailed_explanation": "यह अनुभाग केवल सुरक्षित शिक्षा और वैध सुपुर्दगी मार्गदर्शन हेतु बनाया गया है।",
            },
        },
    },
]
