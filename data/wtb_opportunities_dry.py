"""
data/wtb_opportunities_dry.py - Waste to Business opportunity entries for
Paper & Cardboard (4), Textile & Clothing (3), Plastic Waste (3), and Glass & Metal (3).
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


WTB_OPPORTUNITIES_DRY: list[dict] = [
    # ------------------------------------------------------------------
    # 8. PAPER & CARDBOARD: Recycled Notebooks
    # ------------------------------------------------------------------
    {
        "id": "recycled-notebooks",
        "category": "paper-cardboard",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-recycled-notebooks.svg",
            "Diagram illustrating single-side used office paper and clean carton covers stitched into bound notebooks.",
            "एक तरफ़ उपयोग किए गए साफ़ कागज़ व गत्ते के कवर की सिलाई से नई नोटबुक बनने का आरेख।",
            "Clean trimmed scrap sheets keep blank writing sides useful before pulping.",
            "साफ़ कटी हुई शीटों का खाली हिस्सा लुगदी बनने से पहले लिखने के काम आ जाता है।",
        ),
        "supporting_images": [
            _img(
                "cat-paper-cardboard.svg",
                "Dry paper & cardboard recovery model showing sorted paper sheets.",
                "सूखे कागज़ और गत्ते के पुनर्चक्रण मॉडल का आरेख।",
                "Store collected paper off concrete floors so dampness never warps covers.",
                "कागज़ को नमी से बचाने के लिए ज़मीन से ऊपर सूखे रैक पर रखें।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["notebook_recycled"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Hand-Bound & Recycled Paper Notebooks",
            "short_description": "Gather clean single-side used office sheets, print-shop paper trims, and stiff carton boards to stitch or bind affordable rough notebooks, sketchpads, and eco-diaries for students.",
            "overview": {
                "summary_points": [
                    "Recovers spotless blank backs of one-side office/college printouts directly without water-heavy chemical de-inking.",
                    "Converts corrugated box liners or old file boards into sturdy upcycled covers.",
                    "Works well for college eco-clubs, self-help tailoring/craft groups, and neighborhood stationery micro-units.",
                ],
                "detailed_explanation": "Schools, coaching institutes, and offices discard clean A4/legal sheets printed on only one side. Screening carefully to protect privacy (shredding confidential documents instead!) and hand-stitching uniform sheet stacks yields practical study pads at minimal material waste.",
            },
            "materials_required": {
                "points": [
                    "One-side used clean non-confidential sheets (zero sensitive personal/bank/medical records!)",
                    "Printing-press clean unprinted trim offcuts or clean 100% recycled mill sheets",
                    "Recovered thick duplex board or thin cardboard for front/back covers",
                    "Strong cotton linen binding thread, water-based PVA white glue, or spiral coils",
                ],
                "detailed_explanation": "Strictly shred confidential documents before recycling—only accept public circulars, blank test sheets, or press paper trims for visible reverse-side notebooks.",
            },
            "products_services": {
                "points": [
                    "Rough practice registers and grid/blank sketchpads for students",
                    "Stitched kraft-covered campus journals and conference notepads",
                    "Co-branded recycled stationery gifts for eco-events and NGOs",
                ],
                "detailed_explanation": "Transparent cover stamps ('100% Reclaimed Single-Side Paper — Privacy Screened') clearly inform buyers about paper origin.",
            },
            "skills_required": {
                "points": [
                    "Accurate paper jogging (aligning edges), awl piercing, and saddle/pamphlet or Japanese stitch binding",
                    "Measuring straight cover folds cleanly using bone folders and metal rules",
                    "Strict confidentiality screening when sorting office paper stacks",
                ],
                "detailed_explanation": "Beginners can master tidy 3-hole or 5-hole pamphlet stitching cleanly within a single afternoon workshop.",
            },
            "tools_equipment": {
                "points": [
                    "Heavy metal straightedge ruler, cutting mat, bone folder, bookbinder awl, blunt needle, and C-clamps",
                    "Guarded rotary/guillotine paper trimmer (adult-supervised ONLY—keep blade locks engaged)",
                    "Optional tabletop manual spiral punch/closer for thicker notebook production",
                ],
                "detailed_explanation": "Guillotine trimmers require adult operation with built-in blade guards—children/students should do safe folding and sewing only.",
            },
            "safe_process": {
                "steps": [
                    "Collect dry paper trims or approved non-confidential one-side office sheets; destroy any sensitive papers immediately in a cross-cut shredder.",
                    "Inspect sheets to remove metal staples, binder clips, and plastic folders.",
                    "Jog 40–60 matching pages evenly, clamp firmly on a wooden jig, and mark even spine holes.",
                    "Cut sturdy recycled board slightly larger than pages under adult safety, fold cover neatly, and bind tightly with waxed cotton thread or spiral coil.",
                    "Trim rough fore-edges cleanly if needed under guarded cutter supervision and pack dry.",
                ],
                "detailed_explanation": "Never pull corroded staples bare-handed—use a proper staple remover and collect metal staples neatly in a steel scrap tin.",
            },
            "business_model": {
                "points": [
                    "Campus stationery stalls, NGO fundraising fairs, and coaching-center bulk rough pads",
                    "Corporate sustainability gift contracts making notepads from the client's own press/print trims",
                ],
                "detailed_explanation": "Closed-loop agreements with commercial offset print shops provide clean unprinted white trims free of privacy concerns.",
            },
            "estimated_investment": {
                "points": [
                    "Low entry investment: clamps, bone folder, needles, cotton thread, PVA glue, and heavy craft mat",
                    "Optional tabletop manual spiral machine or heavy paper cutter adds moderate equipment cost",
                    "Compare wholesale wire coils, local print-shop trim scrap rates, and school demand locally",
                ],
                "detailed_explanation": "Start with hand-stitched slim exercise pads before investing in commercial guillotine or coil punching presses.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Unit cost depends primarily on binding accessories (coils/covers/glue), trimming labor, and cover printing",
                    "Plain rough student books compete strictly on affordability and clean trimming, while stitched eco-journals differentiate on craft design",
                ],
                "profit_assumptions": [
                    "Account for trimmed paper offcuts (which go back to pulping scrap recyclers cleanly)",
                    "Keep storage arid so monsoon humidity never buckles cardboard covers",
                ],
                "detailed_explanation": "Test real book counts per batch and local bookstore margins inside the SMSI calculator below.",
            },
            "potential_customers": {
                "points": [
                    "School & college students seeking economical rough notebooks",
                    "Art & sketching learners preferring blank unruled pads",
                    "Eco-conscious organizations ordering branded event pads",
                ],
                "detailed_explanation": "Highlighting tree and water savings factually alongside student affordability builds strong repeat goodwill.",
            },
            "environmental_benefits": {
                "points": [
                    "Doubles clean paper surface life before wet chemical repulping is ever required",
                    "Saves industrial bleaching chemicals, water, and electricity per notebook",
                    "Zero waste offcuts when edge trims route onward to paper recyclers",
                ],
                "detailed_explanation": "Direct mechanical reuse avoids repulping fiber shortening too, keeping cellulose fibers stronger longer.",
            },
            "faqs": [
                {
                    "q": "Should banks, hospitals, or HR documents be reused for notebooks?",
                    "a": "NEVER. Confidential, financial, medical, or personal documents must never become public notebooks—route them solely through secure shredding and enclosed pulping recyclers.",
                },
                {
                    "q": "Where can clean unprinted sheets be sourced safely?",
                    "a": "Local offset print houses, wedding-card printers, and packaging die-cutters regularly produce clean unprinted trim offcuts.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Enforce strict privacy screening — zero confidential personal or institutional data on exposed pages",
                    "Adult-only operation with finger guards on guillotine cutters, utility knives, and punching levers",
                    "Use low-VOC water-based adhesives in ventilated rooms and keep scrap paper far from sparks/flames",
                    "Check school/institutional vendor rules and MSME Udyam registration if scaling supply contracts",
                ],
                "regulatory_notes": "Follow India's Solid Waste Management Rules keeping paper clean and dry alongside authorized recycling of trimmings.",
                "detailed_explanation": "Wear protective safety glasses when removing rusted staples from old bundles.",
            },
        },
        "hi": {
            "title": "हाथ से सिली और रीसायकल कागज़ की नोटबुक",
            "short_description": "साफ़ एक-तरफ़ा कार्यालय कागज़, प्रिंटिंग प्रेस की बिना छपी कतरन और साफ़ गत्ते को काटकर व सिलकर विद्यार्थियों के लिए सस्ती रफ़ नोटबुक और स्केचपैड तैयार करें।",
            "overview": {
                "summary_points": [
                    "बिना पानी-खपत वाली रासायनिक लुगदी प्रक्रिया के, एक-तरफ़ा साफ़ कागज़ के खाली पृष्ठ का सीधा उपयोग करता है।",
                    "कॉलेज इको-क्लब, छात्र समूह व स्थानीय स्टेशनरी उद्यम के लिए उपयुक्त कम लागत मॉडल।",
                    "गत्ते के पुराने कवर और प्रेस कतरन से टिकाऊ अध्ययन रजिस्टर तैयार होते हैं।",
                ],
                "detailed_explanation": "कार्यालयों व प्रिंटिंग प्रेस से निकलने वाले साफ़ एक-तरफ़ा कागज़ों की गोपनीयता जाँच के बाद सिलाई-बाइंडिंग करने से बेहद कम संसाधनों में उपयोगी कॉपियाँ बनती हैं।",
            },
            "materials_required": {
                "points": [
                    "केवल गैर-गोपनीय साफ़ एक-तरफ़ा उपयोग कागज़ या प्रिंटिंग प्रेस की बिना छपी कतरन",
                    "साफ़ मोटा गत्ता/डुप्लेक्स बोर्ड कवर बनाने हेतु",
                    "मज़बूत सूती बाइंडिंग धागा, पानी-आधारित सफेद गोंद (PVA) या स्पाइरल कॉइल",
                ],
                "detailed_explanation": "व्यक्तिगत, बैंक या मेडिकल जानकारी वाले कागज़ कभी नोटबुक में न लगाएँ—उन्हें हमेशा श्रेडर/लुगदी मिल में भेजें।",
            },
            "products_services": {
                "points": [
                    "छात्रों के लिए सस्ती रफ़ अभ्यास कॉपियाँ और सादे स्केचपैड",
                    "सिलाई वाले क्राफ्ट-कवर जर्नल और सम्मेलन नोटपैड",
                    "इको-कार्यक्रमों हेतु पुनर्नवीनीकृत उपहार स्टेशनरी",
                ],
                "detailed_explanation": "कवर पर स्पष्ट लेबल ('गोपनीयता-सत्यापित रीसायकल कागज़') ग्राहकों का भरोसा बढ़ाता है।",
            },
            "skills_required": {
                "points": [
                    "कागज़ के किनारों को बराबर जमाना, छेद करना और पैम्फलेट/धागा सिलाई",
                    "कवर मोड़ने और समान आकार में कटाई की माप",
                    "संग्रहण के समय गोपनीय कागज़ों की सख़्त छंटाई",
                ],
                "detailed_explanation": "धागा सिलाई की बुनियादी तकनीक एक छोटे कार्यशाला प्रशिक्षण में आसानी से सीखी जा सकती है।",
            },
            "tools_equipment": {
                "points": [
                    "धातु का सीधा स्केल, कटिंग मैट, फोल्डर, सुई व मोटा धागा, क्लैंप (C-clamps)",
                    "गार्ड वाला रोटरी/गिलोटिन पेपर कटर (केवल वयस्क देखरेख में उपयोग करें)",
                    "व्यावसायिक विस्तार होने पर मैनुअल स्पाइरल पंच मशीन",
                ],
                "detailed_explanation": "पेपर कटर ब्लेड बहुत तेज़ होते हैं—इन्हें केवल प्रशिक्षित वयस्क ही चलाएँ और सेफ्टी लॉक लगाकर रखें।",
            },
            "safe_process": {
                "steps": [
                    "केवल गैर-गोपनीय साफ़ कागज़ या प्रेस कतरन लें; कोई भी निजी कागज़ मिले तो तुरंत नष्ट करें।",
                    "पिन रिमूवर से स्टेपल पिन और प्लास्टिक क्लिप सुरक्षित हटाएँ (पिन धातु टिन में रखें)।",
                    "40–60 पृष्ठों को बराबर जमाकर क्लैंप करें और रीढ़ (Spine) पर बराबर निशान लगाएँ।",
                    "वयस्क देखरेख में कवर बोर्ड काटकर मोड़ें और सूती धागे से कसकर सिलें।",
                    "किनारों को साफ़ ट्रिम करें (बची कतरन कागज़ पुनर्चक्रक को दें) और सूखी जगह रखें।",
                ],
                "detailed_explanation": "जंग लगे स्टेपल पिन हाथों से न खींचें; स्टेपल रिमूवर का उपयोग करें।",
            },
            "business_model": {
                "points": [
                    "स्कूल/कॉलेज परिसर स्टॉल, पुस्तक मेलों और कोचिंग केंद्रों पर थोक बिक्री",
                    "प्रिंटिंग प्रेस से बिना छपी कतरन लेकर स्थानीय स्टेशनरी दुकानों पर आपूर्ति",
                ],
                "detailed_explanation": "प्रिंटिंग प्रेस के साथ सीधा समझौता करने से साफ़ कागज़ व गोपनीयता दोनों सुरक्षित रहते हैं।",
            },
            "estimated_investment": {
                "points": [
                    "शुरुआती खर्च: क्लैंप, कटिंग मैट, सुई-धागा, गोंद और कवर बोर्ड",
                    "टेबलटॉप पेपर कटर या स्पाइरल मशीन बाद में मांग बढ़ने पर जोड़ी जा सकती है",
                    "स्थानीय स्टेशनरी थोक विक्रेताओं से गोंद, कॉइल व प्रेस कतरन के ताज़ा दाम अवश्य पूछें",
                ],
                "detailed_explanation": "बिना बाज़ार मांग जाँचे महंगी स्वचालित मशीनरी न खरीदें; पहले सिली हुई कॉपियों से बाज़ार परखें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "लागत मुख्यतः बाइंडिंग सामग्री, कवर छपाई और समय पर निर्भर करती है",
                    "रफ़ कॉपियाँ किफायती कीमत पर चलती हैं जबकि क्राफ्ट जर्नल डिज़ाइन से अलग पहचान बनाते हैं",
                ],
                "profit_assumptions": [
                    "कटाई में बची कतरन और पैकिंग लागत को खर्च में गिनें",
                    "कागज़ों को मानसून की नमी से बचाकर खराब होने से रोकें",
                ],
                "detailed_explanation": "नीचे दिए कैलकुलेटर में अपने शहर के कवर, गोंद और कटाई खर्च से प्रति कॉपी लागत जाँचें।",
            },
            "potential_customers": {
                "points": [
                    "रफ़ कॉपियाँ लेने वाले स्कूल व कॉलेज विद्यार्थी",
                    "स्केचपैड चाहने वाले कला छात्र",
                    "हरित आयोजनों के लिए पैड खरीदने वाली संस्थाएँ",
                ],
                "detailed_explanation": "पर्यावरणीय बचत के साथ उचित मूल्य विद्यार्थियों को आकर्षित करता है।",
            },
            "environmental_benefits": {
                "points": [
                    "रासायनिक धुलाई/पल्पिंग से पहले ही साफ़ कागज़ का जीवन दोगुना करता है",
                    "प्रति कॉपी पानी, बिजली और ब्लीच रसायनों की बचत होती है",
                    "बची कतरन कागज़ रीसाइक्लिंग मिलों में वापस भेजी जा सकती है",
                ],
                "detailed_explanation": "सीधा पुनः उपयोग कागज़ के सेल्यूलोज़ रेशों को टूटने से बचाता है।",
            },
            "faqs": [
                {
                    "q": "क्या बैंक, अस्पताल या निजी कागज़ कॉपियों में इस्तेमाल हो सकते हैं?",
                    "a": "कभी नहीं। संवेदनशील या व्यक्तिगत डेटा वाले कागज़ कभी नोटबुक में न लगाएँ; उन्हें केवल सुरक्षित श्रेडर व पल्प मिल में भेजें।",
                },
                {
                    "q": "बिना छपे साफ़ कागज़ कहाँ से मिल सकते हैं?",
                    "a": "स्थानीय ऑफ़सेट प्रिंटिंग प्रेस, शादी-कार्ड छपाई केंद्र और पैकेजिंग इकाइयों से साफ़ कतरन मिल सकती है।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "कठोर गोपनीयता छंटाई अपनाएँ — कोई व्यक्तिगत या संवेदनशील जानकारी पृष्ठ पर न रहे",
                    "तेज़ पेपर कटर और पंच मशीन केवल प्रशिक्षित वयस्कों की देखरेख में सेफ्टी गार्ड सहित चलाएँ",
                    "कागज़ भंडारण को आग, माचिस और बिजली की चिंगारी से दूर रखें",
                    "संस्थागत बिक्री बढ़ाने पर MSME उद्यम पंजीकरण और स्थानीय व्यापार नियम जाँचें",
                ],
                "regulatory_notes": "ठोस कचरा प्रबंधन नियमों के अंतर्गत सूखे कागज़ को स्वच्छ अलग श्रेणी में रखकर पुनर्चक्रित करें।",
                "detailed_explanation": "कम गंध वाला पानी-आधारित गोंद हवादार कमरे में ही उपयोग करें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 9. PAPER & CARDBOARD: Paper Bags
    # ------------------------------------------------------------------
    {
        "id": "paper-bags-enterprise",
        "category": "paper-cardboard",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-paper-bags.svg",
            "Illustration showing clean folded newspaper and kraft paper sheets formed into cord-handled retail carry bags.",
            "साफ़ अखबार और क्राफ्ट कागज़ की शीटों को मोड़कर डोरी हैंडल वाले मज़बूत कैरी बैग बनाने का आरेख।",
            "Replacing banned single-use thin polythene with reinforced paper carry bags serves local grocers.",
            "प्रतिबंधित पतली पॉलीथीन के स्थान पर मज़बूत कागज़ के थैले स्थानीय दुकानों की सीधी माँग पूरी करते हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-paper-cardboard.svg",
                "Paper & cardboard waste-to-business pathway.",
                "कागज और गत्ता पुनर्चक्रण उद्यम मार्ग।",
                "Water-based starch or PVA adhesive plus bottom card inserts double load stability.",
                "पानी-आधारित गोंद और नीचे गत्ते की पट्टी लगाने से थैले की मजबूती कई गुना बढ़ जाती है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["paper_bag_shg"],
            CURATED_YOUTUBE_VIDEOS["paper_bag_easy"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_pwm"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Folded Newspaper & Reclaimed Kraft Paper Carry Bags",
            "short_description": "Craft flat-bottom grocery pouches and cord-handled boutique shopping bags from clean newspapers, discarded kraft rolls, and box card inserts replacing prohibited single-use plastic carry bags.",
            "overview": {
                "summary_points": [
                    "Serves India's Single-Use Plastic (SUP) ban enforcement by supplying pharmacies, bakeries, fruit vendors, and boutiques.",
                    "Minimal machinery needed—relies on template scoring boards, folded cardboard base reinforcements, and jute/cotton handles.",
                    "Proven micro-enterprise choice for women's Self-Help Groups (SHGs) and home-based artisans.",
                ],
                "detailed_explanation": "Dry clean newspapers (folded double-ply cleanly) suit dry grocery/medical pouches, while reclaimed brown kraft paper sheets with stiff box-card base inserts and cord handles carry heavier apparel or bakery items safely.",
            },
            "materials_required": {
                "points": [
                    "Clean dry newspapers, unsold magazines (uncoated), or press offcut kraft sheets",
                    "Recovered thin cardboard offcuts for top cuff & bottom load reinforcement inserts",
                    "Food-safe starch/cornflour paste or non-toxic PVA glue plus jute/cotton twine handles",
                ],
                "detailed_explanation": "Never sell heavy glossy/plastic-coated laminated sheets as biodegradable paper bags—keep materials plastic-film-free.",
            },
            "products_services": {
                "points": [
                    "Small medical & grocery newspaper envelopes/pouches (500 g – 1 kg dry goods)",
                    "Reinforced gusseted kraft shopping totes with jute handles (1.5 kg – 3 kg dry load)",
                    "Rubber-stamped custom shop logos printed using water-based inks for local retailers",
                ],
                "detailed_explanation": "Testing actual weight hold guarantees shopkeepers trust bags won't tear at checkout counters.",
            },
            "skills_required": {
                "points": [
                    "Consistent scoring, side gusset folding, and flat interlocking base creasing",
                    "Neat non-smudging water-based pasting and clean handle hole eyeleting/reinforcement",
                    "Direct neighborhood retail relationship building across pharmacies and Kirana shops",
                ],
                "detailed_explanation": "Homemade wooden scoring templates accelerate cutting & folding speed drastically without motorized machines.",
            },
            "tools_equipment": {
                "points": [
                    "Acrylic/wood scoring templates, folding bone tool, metal scale, heavy table scissors (adult supervision)",
                    "Hand single-hole puncher, glue brushes, clean drying rack",
                    "Kitchen weight or load test bags to QA sample strength before batch dispatch",
                ],
                "detailed_explanation": "Very low tool barrier; ensure ventilated room drying cleanly away from wet monsoon air.",
            },
            "safe_process": {
                "steps": [
                    "Sort clean dry paper avoiding oily/damp or laminated plastic-filmed sheets.",
                    "Fold wooden jig templates neatly to crease side gussets and fold-over top rims evenly.",
                    "Insert a stiff recovered cardboard strip along the top rim and base flap before gluing cleanly with cornstarch/PVA paste.",
                    "Punch top rim eyelets evenly, thread jute/cotton cord handles, tie secure inner knots, and air-dry stacks flat under light weights.",
                    "Test sample load tolerance honestly and advise shopkeepers on dry-item capacity limits.",
                ],
                "detailed_explanation": "Never recommend paper bags made with old printed ink for direct unwrapped hot/wet street food—use clean dry food liners inside outer pouches when shops handle unpackaged food.",
            },
            "business_model": {
                "points": [
                    "Weekly repeat B2B bundles (packs of 50 / 100 bags) supplied to nearby chemists, bakeries, boutiques, and dry-cleaners",
                    "SHG cooperative production sharing bulk kraft scrap procurement and stamp orders",
                ],
                "detailed_explanation": "Neighborhood delivery by cycle/e-rickshaw eliminates heavy courier fees on low-unit-price bags.",
            },
            "estimated_investment": {
                "points": [
                    "Ultra-low start via hand-folding jigs, scissors, brushes, glue, twine, and simple rubber shop stamps",
                    "Unit cost centers tightly on glue, twine, paper stock weight, and folding time per 100 bags",
                    "Compare current shopkeeper costs locally and confirm what sizes shops actually use weekly",
                ],
                "detailed_explanation": "Measure how many bags one maker folds cleanly per hour in trial batches before quoting bulk turnarounds.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Custom stamped thicker kraft boutique bags carry higher margin potential than plain small newspaper pouches",
                    "Keep handle twine waste and glue spoilage tightly tracked per 100-bag batch",
                ],
                "profit_assumptions": [
                    "Factor folding time/labor hours, bottom card inserts, and local stamp ink clearly",
                    "Match local wholesale stationery market rates honestly rather than assuming premium prices everywhere",
                ],
                "detailed_explanation": "Input your measured material weight, adhesive cost, handle twine, labor time, and confirmed shop offer price in the calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Medical pharmacies & clinics banning thin polybags",
                    "Clothing stores, bookshops, bakeries & gift shops",
                    "Kirana / dry-grocery & organic food outlets",
                ],
                "detailed_explanation": "Pharmacies appreciate clean small fold-top kraft pouches daily.",
            },
            "environmental_benefits": {
                "points": [
                    "Directly substitutes banned single-use plastic bags under India's PWM Rules",
                    "100% recyclable and biodegradable when made without plastic lamination or foil",
                    "Low-energy cold hand crafting avoids emissions entirely",
                ],
                "detailed_explanation": "Encourages circular local shopping culture alongside reusable cloth bags.",
            },
            "faqs": [
                {
                    "q": "Can newspaper bags carry unpacked hot samosas or wet curries?",
                    "a": "No. Printed ink should never touch hot/wet unwrapped food directly (FSSAI warns against food-ink migration). Market newspaper bags strictly for packed items, dry medicines, stationery, or outer wraps.",
                },
                {
                    "q": "Why keep bags free of plastic glossy lamination?",
                    "a": "Plastic-laminated bags cannot compost or pulp easily in standard paper mills—stay purely paper + twine + starch/water adhesive.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Follow FSSAI advisories: strictly zero direct contact between inked recycled newsprint and hot/greasy unwrapped foods",
                    "Maintain sharp scissor safety (adult supervision) and clean non-toxic paste hygiene",
                    "Support PWM Rules eliminating single-use plastic film bags without substituting multi-layer non-recyclable coatings",
                    "Register SHG/micro-units under MSME Udyam or local trade norms if scaling commercial retail contracts",
                ],
                "regulatory_notes": "Aligned strongly with CPCB Plastic Waste Management Rules (SUP Phase-out) and KVIC/SHG micro-livelihoods.",
                "detailed_explanation": "Store finished bag bundles in moisture-sealed cardboard cartons off damp floors.",
            },
        },
        "hi": {
            "title": "पुराने अखबार व क्राफ्ट कागज़ के मज़बूत थैले (Paper Bags)",
            "short_description": "साफ़ अखबार, अनुपयोगी क्राफ्ट शीट और गत्ते की पट्टियों से मेडिकल, बेकरी और किराना दुकानों के लिए प्रतिबंधित सिंगल-यूज़ प्लास्टिक का विकल्प बनने वाले मज़बूत कागज़ के थैले बनाएँ।",
            "overview": {
                "summary_points": [
                    "भारत के सिंगल-यूज़ प्लास्टिक (SUP) प्रतिबंध के बाद मेडिकल, कपड़ा व किराना दुकानों की वास्तविक माँग पूरी करता है।",
                    "महंगी मशीनों के बिना वुडन फोल्डिंग जिग, गोंद और जूट डोरी से घर या SHG समूह में शुरू करने योग्य।",
                    "कम पूंजी और आसान प्रशिक्षण वाला स्थानीय आजीविका विकल्प।",
                ],
                "detailed_explanation": "सूखे व साफ़ अखबार से दवा/किराना पाउच और मोटे क्राफ्ट कागज़ व निचली गत्ता पट्टी से मज़बूत हैंडल शॉपिंग बैग तैयार किए जाते हैं।",
            },
            "materials_required": {
                "points": [
                    "साफ़ सूखे अखबार, बिना प्लास्टिक परत वाले कागज़ या प्रेस से बची क्राफ्ट शीट",
                    "तली और ऊपरी किनारा मज़बूत करने हेतु साफ़ गत्ते की पट्टियाँ",
                    "आरारोट/मक्का पेस्ट या पानी-आधारित गोंद (PVA) तथा जूट/सूती डोरी हैंडल",
                ],
                "detailed_explanation": "चमकदार प्लास्टिक लैमिनेशन वाला कागज़ न उपयोग करें ताकि थैले पूरी तरह रीसायकल-योग्य व जैव-निम्नीकरणीय रहें।",
            },
            "products_services": {
                "points": [
                    "दवा दुकानों व सूखे किराने हेतु छोटे लिफाफे/पाउच",
                    "जूट हैंडल व मज़बूत आधार वाले 1.5–3 किग्रा क्षमता के क्राफ्ट कैरी बैग",
                    "स्थानीय दुकानों के नाम की रबर स्टैम्प मुहर वाले कस्टम थैले",
                ],
                "detailed_explanation": "नमूना भार जाँच (Weight test) करने से दुकानदारों का भरोसा पक्का होता है।",
            },
            "skills_required": {
                "points": [
                    "एकसमान मोड़ (Gusset folding), तली लॉक करना और नाप की सटीकता",
                    "साफ़ गोंद चिपकाना और हैंडल गाँठ मजबूती से बाँधना",
                    "स्थानीय बाज़ार व मेडिकल/कपड़ा दुकानदारों से नियमित ऑर्डर लेना",
                ],
                "detailed_explanation": "लकड़ी या ऐक्रेलिक के साँचे (Templates) से काम की गति तेज़ व एक जैसी हो जाती है।",
            },
            "tools_equipment": {
                "points": [
                    "मोड़ने के साँचे, धातु का स्केल, बड़ी कैंची (वयस्क देखरेख में)",
                    "हैंड होल पंच, गोंद ब्रश और समतल सुखाई रैक",
                    "वजन जाँचने हेतु तौल काँटा या भार बैग",
                ],
                "detailed_explanation": "तालाबंद नमी से दूर हवादार कमरे में बैग सुखाने से मोड़ खुलते नहीं हैं।",
            },
            "safe_process": {
                "steps": [
                    "तेल-दाग या प्लास्टिक परत रहित साफ़ सूखा कागज़ अलग करें।",
                    "साँचे की मदद से किनारे और ऊपरी मोड़ बराबर दबाकर बनाएँ।",
                    "ऊपरी किनारों व निचले जोड़ में गत्ते की पट्टी रखकर गैर-विषैले गोंद से चिपकाएँ।",
                    "ऊपर छेद कर सूती/जूट डोरी लगाएँ और हल्के वजन के नीचे चपटा रखकर सुखाएँ।",
                    "दुकानदार को स्पष्ट भार सीमा बताएँ और पैक सूखा रखें।",
                ],
                "detailed_explanation": "छपाई वाले अखबार का थैला सीधे गर्म या खुले तले हुए भोजन को छूने के लिए कभी न दें।",
            },
            "business_model": {
                "points": [
                    "नज़दीकी मेडिकल, बेकरी, पुस्तक व कपड़ा दुकानों को साप्ताहिक 50/100 थैलों के बंडल सप्लाई",
                    "SHG समूह द्वारा थोक कागज़ खरीद और साझा बिक्री",
                ],
                "detailed_explanation": "साइकिल या ई-रिक्शा से नज़दीकी डिलीवरी करने पर कूरियर खर्च शून्य रहता है।",
            },
            "estimated_investment": {
                "points": [
                    "अति-न्यूनतम निवेश: साँचे, कैंची, गोंद, पंच, डोरी व रबर स्टैम्प",
                    "लागत मुख्यतः कागज़, डोरी और एक थैला मोड़ने में लगने वाले समय पर निर्भर है",
                    "बड़ा ऑर्डर लेने से पहले नज़दीकी दुकानदारों से प्रचलित थोक दरों की पुष्टि ज़रूर करें",
                ],
                "detailed_explanation": "पहले 100 थैलों का ट्रायल बनाकर वास्तविक समय और लागत का आकलन करें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "सादे छोटे अखबार लिफाफों की तुलना में स्टैम्प लगे मज़बूत क्राफ्ट बैग अधिक मूल्य प्रदान करते हैं",
                    "डोरी की बर्बादी व गोंद खर्च को प्रति 100 बैग में गिनें",
                ],
                "profit_assumptions": [
                    "श्रम समय, तली का गत्ता और स्थानीय डिलीवरी खर्च जोड़कर दाम तय करें",
                    "केवल अपने बाज़ार की वास्तविक कीमत पर गणना करें",
                ],
                "detailed_explanation": "कैलकुलेटर में अपने शहर के कागज़ व डोरी खर्च दर्ज कर सही लागत निकालें।",
            },
            "potential_customers": {
                "points": [
                    "मेडिकल स्टोर व क्लिनिक",
                    "गारमेंट, जूते, गिफ्ट व किताबों की दुकानें",
                    "ऑर्गेनिक किराना और बेकरी आउटलेट (केवल पैक्ड सामग्री हेतु)",
                ],
                "detailed_explanation": "मेडिकल स्टोरों को रोज़ाना छोटे कागज़ के लिफाफों की निरंतर ज़रूरत होती है।",
            },
            "environmental_benefits": {
                "points": [
                    "प्रतिबंधित सिंगल-यूज़ पॉलीथीन कैरी बैग का सीधा प्रतिस्थापन",
                    "प्लास्टिक कोटिंग न होने से 100% पुनर्चक्रण-योग्य व जैव-अपघटनीय",
                    "हाथ से बनने के कारण कोई औद्योगिक धुआँ या बिजली अपव्यय नहीं",
                ],
                "detailed_explanation": "स्थानीय स्तर पर पर्यावरण अनुकूल खरीदारी की आदत को बढ़ावा मिलता है।",
            },
            "faqs": [
                {
                    "q": "क्या अखबार के लिफाफे में गरम समोसे या खुला तला भोजन दे सकते हैं?",
                    "a": "बिल्कुल नहीं। FSSAI दिशानिर्देशों के अनुसार अखबार की स्याही खाने में जा सकती है; इनका उपयोग केवल पैक्ड सामान या दवाइयों आदि के लिए ही करें।",
                },
                {
                    "q": "प्लास्टिक लैमिनेशन क्यों न करें?",
                    "a": "प्लास्टिक चढ़े थैले रीसाइक्लिंग मिल में आसानी से लुगदी नहीं बन पाते—सादा कागज़ और जूट डोरी ही पर्यावरण अनुकूल हैं।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "FSSAI चेतावनी: छपाई वाले रीसायकल अखबार को खुले गर्म/तेल भोजन के सीधे संपर्क में कभी न बेचें",
                    "तेज़ कैंची व पंच टूल वयस्क देखरेख में उपयोग करें",
                    "CPCB प्लास्टिक नियम (SUP प्रतिबंध) के अनुरूप बिना प्लास्टिक फिल्म वाले कागज़ ही चुनें",
                    "नियमित बिक्री बढ़ाने पर MSME उद्यम व स्थानीय दुकान लाइसेंस नियम जाँचें",
                ],
                "regulatory_notes": "CPCB सिंगल-यूज़ प्लास्टिक प्रतिबंध और KVIC/SHG आजीविका मिशन से मेल खाने वाला मॉडल।",
                "detailed_explanation": "तैयार थैलों को नमी-मुक्त बंद गत्ते के डिब्बों में संग्रहीत करें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 10. PAPER & CARDBOARD: Handmade Stationery
    # ------------------------------------------------------------------
    {
        "id": "handmade-stationery",
        "category": "paper-cardboard",
        "difficulty": "intermediate",
        "investment": "medium",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-handmade-stationery.svg",
            "Diagram illustrating reclaimed cotton-rag paper pulping into deckle-edged handmade stationery and cards.",
            "कपड़ा/कागज़ की साफ़ लुगदी को जाली फ्रेम पर छानकर हस्तनिर्मित ग्रीटिंग कार्ड व स्टेशनरी बनाने का आरेख।",
            "Manual mold-and-deckle sheet forming turns waste fibers into textured chemical-free craft paper.",
            "मॉल्ड व डेकल फ्रेम से साफ़ रेशे बिना कठोर ब्लीच रसायनों के सुंदर हस्तनिर्मित कागज़ बनाते हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-paper-cardboard.svg",
                "Craft paper value stream in cottage enterprises.",
                "कुटीर उद्योग में हस्तनिर्मित कागज़ श्रृंखला।",
                "KVIC cottage initiatives popularize eco-friendly handmade stationery without chlorine bleaching.",
                "KVIC कुटीर पहल बिना क्लोरीन ब्लीचिंग के पर्यावरण अनुकूल हस्तनिर्मित स्टेशनरी को बढ़ावा देती है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["kvic_handmade_paper"],
        ],
        "references": [
            OFFICIAL_REFS["msme_india"],
            OFFICIAL_REFS["cpcb_swm"],
        ],
        "en": {
            "title": "Handmade Recycled Stationery, Envelopes & Greeting Cards",
            "short_description": "Convert unbleached waste cotton garment scraps and clean waste paper into thick deckle-edged stationery, wedding cards, and gift tags using simple non-toxic water pulping and mesh drying frames.",
            "overview": {
                "summary_points": [
                    "Blends cotton tailoring waste and soaked waste paper mechanically into long-fiber handmade craft paper.",
                    "Avoids harsh chlorine bleaching—relies cleanly on natural ivory tones or botanical flower petals/turmeric accents.",
                    "Strong artisan gifting appeal aligned with KVIC village industry heritage and eco-weddings.",
                ],
                "detailed_explanation": "Traditional handmade paper uses mold-and-deckle screens submerged in water-pulp vats, couch-pressed between cotton cloths, and sun/shade-dried flat cleanly—yielding durable luxury textures from clean scraps.",
            },
            "materials_required": {
                "points": [
                    "Clean unprinted waste paper trims + cotton hosiery/tailor scraps (pre-sorted white or pastel)",
                    "Clean water, cornstarch sizing (to stop fountain/gel ink feathering), and optional dried petal inclusions",
                    "Zero chlorine bleaches or caustic boiling chemicals in home/classroom setups",
                ],
                "detailed_explanation": "Internal sizing (e.g., dilute starch) ensures smooth writing without ink bleeding across handmade cards.",
            },
            "products_services": {
                "points": [
                    "Deckle-edged greeting cards, eco-wedding invitations, and certificate folders",
                    "Custom letterheads, bookmarks, gift tags, and folded stationery sets",
                    "Optional plantable seed-paper tags using heat-free air drying cleanly (native basil/marigold seeds)",
                ],
                "detailed_explanation": "Never iron or hot-press plantable seed-paper cards cleanly, as heat destroys seed germination!",
            },
            "skills_required": {
                "points": [
                    "Consistent water-pulp shredding and uniform vat thickness scooping with wooden mold & deckle",
                    "Couching wet sheets cleanly onto felt cloth without tearing edges",
                    "Flat pressing under boards/screw press + drying without curling",
                ],
                "detailed_explanation": "Hands-on practice at a KVIC Handmade Paper Institute or craft studio builds rapid consistency in sheet thickness.",
            },
            "tools_equipment": {
                "points": [
                    "Wooden mold & stainless-mesh deckle frames (A4 / A3 sizes), water vat tubs",
                    "Household/small guarded blender for soaked scrap pulping ONLY (dedicated—never mix with kitchen food!), felt couch cloths",
                    "Wooden screw press or weighted flattening boards, drying clips, deckle tear ruler",
                ],
                "detailed_explanation": "Keep craft blenders strictly labeled 'Non-Food Use Only' and ensure electrical cords stay protected away from wet vats.",
            },
            "safe_process": {
                "steps": [
                    "Soak torn clean scrap paper in plain water overnight until soft (never soak dirty/ink-heavy hazardous wrappers).",
                    "Blend small soaked handfuls with generous clean water in a dedicated craft blender cleanly away from wet switches.",
                    "Pour dilute pulp into vat tub, dip wooden mold & deckle horizontally, lift evenly, and shake gently to interlock fibers.",
                    "Transfer wet mat smoothly onto damp cotton felt, stack interleaved sheets cleanly, and squeeze water gradually in a screw press.",
                    "Air-dry flat against smooth walls/boards; finish greeting folds with brass/bone creasers and reuse vat water across batches before garden watering cleanly.",
                ],
                "detailed_explanation": "Reuse greyscreen vat water across batches—clean starch/cellulose pulp water causes minimal harm only when screened free of synthetic glitter or plastics.",
            },
            "business_model": {
                "points": [
                    "Wedding invitation & corporate green gifting studios",
                    "Craft fairs, museum gift shops, and boutique stationery retailers",
                    "School workshop craft kits teaching kids water-pulp sheet making safely",
                ],
                "detailed_explanation": "Partnering with freelance calligraphy/print studios unlocks higher value per card.",
            },
            "estimated_investment": {
                "points": [
                    "Low capital if using DIY wood-screen frames + tubs; Medium when adopting a commercial KVIC mini-hollander beater and calender press",
                    "Confirm current prices for screen mesh, blotting felts, printing dies, and envelopes locally",
                ],
                "detailed_explanation": "Begin with small A4/A5 mold frames and hand screw presses to test card sales before buying mini-beater machines.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Handmade cards command artisanal value based on clean texture, flat drying, and cohesive envelope sets",
                    "Wet drying slows batch turnover during monsoon unless covered airflow racks are installed",
                ],
                "profit_assumptions": [
                    "Include blender/beater power, clean cloth felts replacement, sizing starch, and decorative printing costs",
                    "Track damaged/torn wet sheet rework rate honestly (broken wet sheets drop cleanly back in the vat!)",
                ],
                "detailed_explanation": "Use the SMSI calculator below with your local card batch yield and print/envelope quotes.",
            },
            "potential_customers": {
                "points": [
                    "Couples & families seeking eco-friendly wedding invitations",
                    "Independent artists, watercolourists, and eco-gifting stores",
                    "Universities & organizations wanting sustainable appreciation certificates",
                ],
                "detailed_explanation": "Zero synthetic glitter keeps cards genuinely compostable—highlight that feature clearly.",
            },
            "environmental_benefits": {
                "points": [
                    "Upcycles cotton textile scrap & waste paper cleanly without chlorine bleaching effluent",
                    "Zero waste production line because torn edges re-soak directly back into fresh vat pulp",
                    "Saves trees and toxic whitening chemicals used in conventional glossy cards",
                ],
                "detailed_explanation": "Natural water-based pulp cycles showcase circular craft beautifully at schools and community hubs.",
            },
            "faqs": [
                {
                    "q": "Why keep craft blenders separate from kitchen appliances?",
                    "a": "Even clean office scrap contains unknown paper fillers/toner residues; always dedicate and clearly label craft tools away from family food preparation.",
                },
                {
                    "q": "What if a wet sheet rips during transfer?",
                    "a": "No waste! Drop the ripped wet fiber directly back into the water vat, stir gently, and lift a fresh sheet.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Electrical safety first: keep plugs/blenders protected with dry hands and GFCI/ELCB protection away from water vats",
                    "Avoid caustic soda (NaOH) chemical boiling or chlorine bleaching in home/school crafts—stick strictly to clean physical soaking & water pulping",
                    "Supervise blenders and sharp cutting rulers by adults strictly; never add metallic microplastic glitter",
                    "Check KVIC / PMEGP artisan registration and MSME Udyam setup if hiring cluster weavers/papermakers",
                ],
                "regulatory_notes": "KVIC (Ministry of MSME) supports Kumarappa National Handmade Paper Institute standards across India.",
                "detailed_explanation": "Keep studio floors non-slip near draining vats with rubber mats cleanly.",
            },
        },
        "hi": {
            "title": "हस्तनिर्मित पुनर्नवीनीकृत स्टेशनरी, लिफाफे व ग्रीटिंग कार्ड",
            "short_description": "साफ़ सूती कतरन और अनुपयोगी कागज़ को बिना क्लोरीन ब्लीचिंग के पानी-लुगदी व लकड़ी की जाली फ्रेम द्वारा सुंदर डेकल-किनारे वाले ग्रीटिंग कार्ड और स्टेशनरी में बदलें।",
            "overview": {
                "summary_points": [
                    "साफ़ कागज़ व सूती रेशों को पानी में भिगोकर बिना हानिकारक ब्लीच के हस्तनिर्मित कागज़ बनाता है।",
                    "KVIC कुटीर उद्योग परंपरा के अनुरूप विवाह निमंत्रण, प्रमाण-पत्र व कला शीट हेतु लोकप्रिय।",
                    "फटी गीली शीट दोबारा लुगदी में मिलाकर 100% कचरा-मुक्त निर्माण संभव।",
                ],
                "detailed_explanation": "लकड़ी के मॉल्ड व डेकल फ्रेम में पानी की लुगदी उठाकर सूती कपड़ों के बीच दबाकर सुखाने से आकर्षक टेक्सचर वाला कागज़ बनता है।",
            },
            "materials_required": {
                "points": [
                    "बिना छपे साफ़ कागज़ टुकड़े और सूती कपड़े की साफ़ सफेद/हल्की कतरन",
                    "साफ़ पानी, स्याही फैलने से रोकने हेतु थोड़ा मक्का स्टार्च, व सूखे फूलों की पंखुड़ियाँ",
                    "घरेलू/स्कूल इकाई में कोई क्लोरीन ब्लीच या कास्टिक सोडा नहीं",
                ],
                "detailed_explanation": "बिना ग्लिटर (प्लास्टिक चमक) रखे प्राकृतिक पंखुड़ियाँ मिलाने से कार्ड पूरी तरह जैव-निम्नीकरणीय रहते हैं।",
            },
            "products_services": {
                "points": [
                    "डेकल-किनारे वाले ग्रीटिंग कार्ड, इको-विवाह कार्ड व प्रमाणपत्र फोल्डर",
                    "लेटरहेड, बुकमार्क, उपहार टैग व मैचिंग लिफाफे",
                    "कम तापमान में सुखाए गए बीज-युक्त प्लांट करने लायक कागज़ टैग",
                ],
                "detailed_explanation": "बीज-कागज़ बनाते समय गरम प्रेस या आयरन न चलाएँ ताकि बीजों की अंकुरण क्षमता बनी रहे।",
            },
            "skills_required": {
                "points": [
                    "लुगदी को एकसमान घोलना व जाली फ्रेम से समान मोटाई की शीट उठाना",
                    "सूती फेल्ट कपड़े पर शीट सुरक्षित पलटना (Couching)",
                    "स्क्रू प्रेस से पानी निकालना और समतल सुखाना",
                ],
                "detailed_explanation": "KVIC या स्थानीय कला कार्यशाला से अभ्यास करने पर शीट की एकरूपता तुरंत सुधरती है।",
            },
            "tools_equipment": {
                "points": [
                    "लकड़ी व स्टेनलेस जाली वाला मॉल्ड-डेकल फ्रेम (A4/A3), पानी टब",
                    "कागज़ लुगदी के लिए अलग समर्पित मिक्सर/ब्लेंडर (रसोई भोजन वाले बर्तन कभी न मिलाएँ)",
                    "स्क्रू प्रेस या वजनदार पट्टे, मोटा सूती कपड़ा और सुरक्षा रबर मैट",
                ],
                "detailed_explanation": "गीले टबों के पास बिजली के तार व स्विच पूरी तरह सूखे व सुरक्षित स्थान पर रखें।",
            },
            "safe_process": {
                "steps": [
                    "साफ़ कागज़ फाड़कर सादे पानी में रातभर भिगोएँ।",
                    "समर्पित क्राफ्ट ब्लेंडर में पानी के साथ छोटे हिस्से पीसकर टब में पतला घोल बनाएँ।",
                    "मॉल्ड-डेकल को टब में समतल डुबोकर ऊपर उठाएँ और हल्के झटके से रेशे जमाएँ।",
                    "गीली शीट को नम सूती कपड़े पर पलटें, परतें लगाकर स्क्रू प्रेस से अतिरिक्त पानी दबाएँ।",
                    "समतल सतह पर हवा में सुखाएँ और बचे साफ़ घोल का उपयोग अगले बैच में दोबारा करें।",
                ],
                "detailed_explanation": "फर्श फिसलने से बचाने के लिए टब क्षेत्र में पानी निकासी और रबर मैट रखें।",
            },
            "business_model": {
                "points": [
                    "इको-शादी कार्ड एवं कॉरपोरेट ग्रीन गिफ्टिंग स्टूडियो",
                    "शिल्प मेले, पुस्तक व कला स्टेशनरी दुकानों में बिक्री",
                ],
                "detailed_explanation": "स्थानीय डिज़ाइनरों व प्रिंटरों के साथ साझेदारी करने पर उच्च मूल्य मिलता है।",
            },
            "estimated_investment": {
                "points": [
                    "कम लागत में फ्रेम-टब मॉडल, जबकि व्यावसायिक KVIC मिनी बीटर मशीन में मध्यम निवेश लगता है",
                    "जाली, फेल्ट कपड़ा व छपाई शुल्क के वास्तविक दाम स्थानीय आपूर्तिकर्ताओं से जाँचें",
                ],
                "detailed_explanation": "मशीन खरीदने से पहले छोटे कार्ड बैच बनाकर ग्राहक पसंद परखें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "हस्तनिर्मित कार्ड व लिफाफा सेट डिज़ाइन और फिनिशिंग की गुणवत्ता से मूल्य पाते हैं",
                    "मानसून में सुखाने की रैक हवादार रखनी आवश्यक होती है",
                ],
                "profit_assumptions": [
                    "बिजली, फेल्ट कपड़े, गोंद/स्टार्च और लिफाफा छपाई को लागत में शामिल करें",
                ],
                "detailed_explanation": "नीचे दिए कैलकुलेटर में अपने शहर के कागज़-छपाई खर्च डालकर अनुमान निकालें।",
            },
            "potential_customers": {
                "points": [
                    "पर्यावरण अनुकूल शादी कार्ड खोज रहे परिवार",
                    "चित्रकार, शिल्पकार व बुटीक गिफ्ट शॉप्स",
                    "विश्वविद्यालय और हरित संस्थान",
                ],
                "detailed_explanation": "प्लास्टिक ग्लिटर-मुक्त प्राकृतिक कार्ड पर्यावरण के प्रति जागरूक खरीदारों को पसंद आते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "क्लोरीन ब्लीचिंग व भारी लुगदी प्रदूषण के बिना सूती व कागज़ अवशेषों का उपयोग",
                    "फटी शीटें दोबारा पानी टब में उपयोग होकर शून्य अपशिष्ट देती हैं",
                    "पेड़ों की कटाई और रंग-रसायन भार घटता है",
                ],
                "detailed_explanation": "स्कूल कार्यशालाओं में चक्रीय उत्पादन सिखाने का सुरक्षित और सुंदर माध्यम है।",
            },
            "faqs": [
                {
                    "q": "रसोई के मिक्सर में कागज़ की लुगदी क्यों न पीसें?",
                    "a": "कागज़ में टोनर या औद्योगिक फिलर हो सकते हैं—हमेशा अलग समर्पित क्राफ्ट ब्लेंडर ही रखें और रसोई से दूर उपयोग करें।",
                },
                {
                    "q": "शीट पलटते समय फट जाए तो क्या करें?",
                    "a": "कोई बर्बादी नहीं! फटी गीली शीट तुरंत पानी टब में वापस डालकर घोलें और नई शीट उठा लें।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "बिजली व पानी का काम पूरी सावधानी से—सूखे हाथों और ELCB/सुरक्षा स्विच के साथ कार्य करें",
                    "कास्टिक उबाल व क्लोरीन ब्लीच का उपयोग घर पर न करें",
                    "ब्लेंडर व कटर का उपयोग केवल वयस्क निगरानी में करें",
                    "KVIC/MSME उद्यम पंजीकरण तथा स्थानीय कला समूह नियम जाँचें",
                ],
                "regulatory_notes": "KVIC और MSME कुटीर उद्योग हस्तनिर्मित कागज़ प्रशिक्षण कार्यक्रमों के अनुरूप।",
                "detailed_explanation": "तैयार शीटें कीड़ों व नमी से बचाने हेतु समतल सूखे डिब्बों में रखें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 11. PAPER & CARDBOARD: Gift Packaging
    # ------------------------------------------------------------------
    {
        "id": "corrugated-gift-packaging",
        "category": "paper-cardboard",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-gift-packaging.svg",
            "Diagram illustrating reclaimed shipping cartons cut and scored cleanly into customized gift boxes and shredded paper void fill.",
            "साफ़ शिपिंग गत्ते के डिब्बों को दोबारा काट-मोड़कर गिफ्ट बॉक्स और कागज़ कुशनिंग श्रेड बनाने का आरेख।",
            "Dry corrugated cardboard repurposes smoothly into plastic-free cushioning and artisan gift boxes.",
            "सूखा साफ़ गत्ता बिना बबल-रैप या थर्मोकोल के सुंदर गिफ्ट बॉक्स व सुरक्षा पैकिंग बनता है।",
        ),
        "supporting_images": [
            _img(
                "cat-paper-cardboard.svg",
                "Cardboard recovery pathway replacing foam and plastic shipping wrap.",
                "गत्ता पुनर्चक्रण से फोम व बबल-रैप पैकिंग के स्थान पर सुरक्षित विकल्प।",
                "Paper void-fill strips displace polystyrene foam chips and plastic bubble wrap cleanly.",
                "कटे हुए कागज़ की कतरन थर्मोकोल और प्लास्टिक बबल-रैप की जगह लेती है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["notebook_recycled"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["cpcb_pwm"],
        ],
        "en": {
            "title": "Upcycled Gift Packaging Boxes & Plastic-Free Void Fill",
            "short_description": "Repurpose clean reclaimed shipping cartons and dry kraft wrap into sturdy scored gift boxes, bottle sleeves, and shredded honeycomb-free paper cushioning replacing plastic bubble wrap and foam.",
            "overview": {
                "summary_points": [
                    "Converts intact clean appliance/e-commerce shipping cartons into sized folding boxes and shredded protective packing fill.",
                    "Eliminates single-use polystyrene foam chips and plastic bubble wrap for small craft & soap/ceramic sellers.",
                    "Needs minimal machinery—uses box scoring jigs, corner joiners, or a heavy cross-shredder for clean kraft fill.",
                ],
                "detailed_explanation": "Boutique ceramicists, candle makers, organic farmers, and small online stores constantly struggle finding small protective shipping boxes and eco void-fill. Re-scoring clean shipping cartons inside out (clean brown side facing out!) solves packaging waste directly.",
            },
            "materials_required": {
                "points": [
                    "Clean dry single-wall/double-wall E-flute & B-flute corrugated cartons (zero oil/chemical stains!)",
                    "Clean waste kraft wrap or plain recycled paper sheets for crinkle protective shreds",
                    "Paper-backed kraft gum tape (avoid plastic BOPP packing tape cleanly!) and water-based adhesive",
                ],
                "detailed_explanation": "Use water-activated paper packing tape instead of plastic tape so the entire finished package remains 100% paper-recyclable.",
            },
            "products_services": {
                "points": [
                    "Custom sized eco gift boxes (clean inner kraft face reversed outward) with belly bands",
                    "Bagged shredded kraft/cardboard cushioning filler (plastic foam replacement)",
                    "Protective slotted corrugated bottle sleeves replacing foam wrappers",
                ],
                "detailed_explanation": "Turning clean printed cartons inside-out exposes fresh crisp unprinted kraft board ready for clean rubber stamps.",
            },
            "skills_required": {
                "points": [
                    "Box net geometry (scoring clean flaps, fold tolerances accounting for board thickness)",
                    "Clean glue-tab folding and tape-seam reinforcement",
                    "Inspecting donated boxes strictly to discard moisture-weakened or chemical-stained boards",
                ],
                "detailed_explanation": "Pre-made metal or acrylic scoring templates keep hand-scored flaps crisp without cracking carton liners.",
            },
            "tools_equipment": {
                "points": [
                    "Corrugated box scorer wheel, heavy steel T-square, cutting mat, retractable utility knife (adult use ONLY!)",
                    "Paper tape dispenser, brass/plastic bone creaser, clamps",
                    "Optional strip-cut heavy paper shredder for protective void-fill cushions",
                ],
                "detailed_explanation": "Retractable box cutters cause serious slip injuries if dull blades are forced—change dull blades regularly under adult supervision and cut ONLY away from hands on metal rulers.",
            },
            "safe_process": {
                "steps": [
                    "Source dry intact shipping boxes from electronics/book shops cleanly; discard damp, oily, or food-stained boards.",
                    "Remove old plastic tape and staples carefully using tools before flattening cartons.",
                    "Reverse clean kraft surface cleanly using templates, score crease lines cleanly without slicing through outer paper, and trim flaps cleanly over cutting mats.",
                    "Fold and seal joints neatly using paper gummed tape or non-toxic PVA; shred trimmings for cushioning fill.",
                    "Test drop/stack strength honestly with sample glass jars/gifts before fulfilling commercial buyer orders.",
                ],
                "detailed_explanation": "Never shred plastic-coated courier bags or glossy tape pieces alongside paper void-fill.",
            },
            "business_model": {
                "points": [
                    "Local B2B eco-packaging supplier for handmade soap makers, potters, florists, bakeries, and online artisans",
                    "Festive reusable gift-hamper box sets bundled with shredded paper fill and hemp ribbon",
                ],
                "detailed_explanation": "Small D2C craft sellers buy 25–100 box packs locally because commercial factories often demand 1,000+ minimum order quantities.",
            },
            "estimated_investment": {
                "points": [
                    "Low entry with manual metal templates, scoring wheel, cutting mat, kraft gummed tape, and optional shredder",
                    "Cost depends primarily on blade replacements, kraft tape, jute ribbon, and cutting/folding time per box",
                    "Survey local craft sellers and sweet/gift shops on exact box dimensions & current tape rates before stockpiling",
                ],
                "detailed_explanation": "Standardize 3–4 popular box sizes cleanly to maximize cut efficiency and minimize leftover carton trim waste.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Selling low-MOQ (small batch) custom boxes solves an underserved pain point for local micro-brands",
                    "Zero waste—remaining box offcuts shred cleanly into protective filler bags sold separately",
                ],
                "profit_assumptions": [
                    "Include box inspection/tape peeling time, scoring/folding labor, and paper tape cost accurately",
                    "Store boxes bundled flat to minimize room storage rent and prevent warping",
                ],
                "detailed_explanation": "Test real box-assembly time per batch and local shop rates inside the SMSI calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Handmade ceramicists, candle/soap artisans, and eco gift shops",
                    "Online local sellers shifting from plastic bubble wrap to plastic-free parcels",
                    "Festival hamper organizers wanting kraft rustic aesthetics",
                ],
                "detailed_explanation": "Showing zero-plastic packaging stamps boosts brand image for artisan sellers too.",
            },
            "environmental_benefits": {
                "points": [
                    "Extends sturdy box fiber use before shredding cleanly for pulping",
                    "Replaces expanded polystyrene foam & non-recyclable plastic bubble wrap",
                    "Water-activated paper tape keeps downstream recycling clean",
                ],
                "detailed_explanation": "Prevents bulky empty cartons from stuffing neighborhood municipal skips prematurely.",
            },
            "faqs": [
                {
                    "q": "Can boxes that held wet produce or chemicals be upcycled for gifts?",
                    "a": "Never. Use ONLY dry, odor-free, unstained outer shipping cartons cleanly screened from books, apparel, appliances, or retail stock.",
                },
                {
                    "q": "What makes corrugated board tear cleanly instead of bending smoothly?",
                    "a": "Folding without pre-scoring tears the outer kraft liner. Always run a blunt scoring wheel firmly along fold lines before bending.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Enforce strict utility-knife safety: adult operation only, steel straightedge guards, retract blades immediately when unused",
                    "Maintain dry, flame-free storage and follow shredder finger/sleeve lockout precautions",
                    "Never package direct unwrapped foods in recycled shipping cartons—require certified food-grade inner containers",
                    "Check local municipal storage and MSME Udyam norms for packaging craft micro-units",
                ],
                "regulatory_notes": "Aligned cleanly with CPCB Solid Waste & Plastic Waste reduction rules by replacing plastic packaging fill.",
                "detailed_explanation": "Keep gloves handy when pulling sharp carton staples out cleanly.",
            },
        },
        "hi": {
            "title": "अपसाइकल्ड उपहार पैकेजिंग बॉक्स व प्लास्टिक-मुक्त बफ़र फिलिंग",
            "short_description": "साफ़ प्रयुक्त शिपिंग कार्टन व सूखे क्राफ्ट कागज़ को मोड़कर मज़बूत उपहार डिब्बे, बोतल स्लीव और कटी हुई पेपर कुशनिंग बनाएँ जो प्लास्टिक बबल-रैप व फोम की जगह लें।",
            "overview": {
                "summary_points": [
                    "इलेक्ट्रॉनिक्स व ई-कॉमर्स के साफ़ कार्टन को कस्टम आकार के फोल्डिंग बॉक्स व सुरक्षात्मक पेपर भराई में बदलता है।",
                    "छोटे शिल्प व साबुन/मिट्टी बर्तन विक्रेताओं के लिए थर्माकोल चिप्स व बबल-रैप का विकल्प।",
                    "कम मशीनरी की आवश्यकता—स्कोरिंग व्हील, मापन टेम्पलेट और पेपर श्रेडर से शुरुआत संभव।",
                ],
                "detailed_explanation": "छोटे हस्तशिल्प, मोमबत्ती व चीनी-मिट्टी विक्रेताओं को अक्सर कम संख्या में सुरक्षित पैकिंग बॉक्स नहीं मिलते। साफ़ शिपिंग कार्टन को अंदर की सादी भूरे रंग की सतह बाहर रखकर मोड़ने से स्वच्छ बॉक्स तैयार होते हैं।",
            },
            "materials_required": {
                "points": [
                    "साफ़ सूखे E-फ्लूट व B-फ्लूट कोरुगेटेड कार्टन (तेल या रसायन के दाग बिल्कुल नहीं!)",
                    "पेपर फिलिंग के लिए साफ़ बेकार क्राफ्ट पेपर या सादा पुनर्नवीनीकृत कागज़",
                    "कागज़ आधारित क्राफ्ट गम-टेप (प्लास्टिक BOPP टेप से बचें!) और जल-आधारित गोंद",
                ],
                "detailed_explanation": "प्लास्टिक टेप के बजाय पानी से सक्रिय होने वाला पेपर गम-टेप इस्तेमाल करने से पूरा डिब्बा 100% पेपर रीसाइक्लिंग योग्य रहता है।",
            },
            "products_services": {
                "points": [
                    "ब्रांड बैंड के साथ कस्टम आकार के इको उपहार डिब्बे (सादी अंदरूनी क्राफ्ट सतह बाहर)",
                    "बोरों/पैकेट में कटे हुए पेपर कुशनिंग फिलर (प्लास्टिक फोम का विकल्प)",
                    "कांच की बोतलों व जार हेतु सुरक्षात्मक स्लॉटेड गत्ता स्लीव",
                ],
                "detailed_explanation": "छपे कार्टन को उल्टा मोड़कर सादी क्राफ्ट सतह बाहर रखने से रबर-स्टैम्प ब्रांडिंग आसानी से हो जाती है।",
            },
            "skills_required": {
                "points": [
                    "बॉक्स ज्यामिति और गत्ते की मोटाई के अनुसार सटीक स्कोरिंग-क्रीज़ बनाना",
                    "साफ़ गोंद-टैब फोल्डिंग और कोनों की मज़बूती जाँच",
                    "नमी से कमजोर या दाग़ वाले डिब्बों को छांटकर अलग करने का कौशल",
                ],
                "detailed_explanation": "एक्रेलिक या धातु के कटिंग टेम्पलेट से हाथ द्वारा स्कोरिंग रेखाएँ सीधी व बिना फटे मुड़ती हैं।",
            },
            "tools_equipment": {
                "points": [
                    "कोरुगेटेड बॉक्स स्कोरर व्हील, स्टील T-स्क्वेयर, कटिंग मैट व रिट्रैक्टेबल कटर (केवल वयस्क उपयोग!)",
                    "पेपर गम-टेप डिस्पेंसर, बोन क्रीज़र और क्लैम्प",
                    "वैकल्पिक भारी स्ट्रिप-कट पेपर श्रेडर (सुरक्षा कुशन कतरन के लिए)",
                ],
                "detailed_explanation": "कटर चाकू का उपयोग केवल प्रशिक्षित वयस्क स्टील स्केल के साथ हाथ से दूर की दिशा में करें और उपयोग के बाद ब्लेड तुरंत अंदर खींचें।",
            },
            "safe_process": {
                "steps": [
                    "किताबों, कपड़ों या इलेक्ट्रॉनिक्स की दुकानों से केवल सूखे व बेदाग कार्टन एकत्र करें; गीले/तेलीय डिब्बे न लें।",
                    "टूल्स की मदद से पुराने प्लास्टिक टेप व नुकीले पिन/स्टेपल सावधानी से निकालकर डिब्बे समतल करें।",
                    "टेम्पलेट से सादी भूरे कागज़ की तरफ़ उल्टा मोड़ने हेतु स्कोरिंग व्हील चलाएँ और कटिंग मैट पर काटें।",
                    "पेपर गम-टेप या गैर-विषाक्त गोंद से जोड़ बंद करें; बची कतरनों को श्रेडर से कुशन फिलिंग में बदलें।",
                    "व्यावसायिक आपूर्ति से पहले नमूना कांच जार रखकर ड्रॉप व भार क्षमता परखें।",
                ],
                "detailed_explanation": "कागज श्रेडर में कभी प्लास्टिक कोटेड कूरियर लिफाफे या चमकदार टेप के टुकड़े न डालें।",
            },
            "business_model": {
                "points": [
                    "हस्तनिर्मित साबुन, पॉटरी, फूल विक्रेताओं व स्थानीय ऑनलाइन ब्रांड्स को कम-मात्रा (Low-MOQ) इको पैकिंग आपूर्ति",
                    "जूट रिबन व पेपर फिलिंग के साथ त्योहारी उपहार हैंपर बॉक्स सेट",
                ],
                "detailed_explanation": "बड़े कारखाने 1,000+ डिब्बों का न्यूनतम ऑर्डर मांगते हैं, इसलिए स्थानीय सूक्ष्म ब्रांड्स के लिए 25–100 बॉक्स का बैच बड़ी जरूरत पूरी करता है।",
            },
            "estimated_investment": {
                "points": [
                    "धातु टेम्पलेट, स्कोरिंग व्हील, कटिंग मैट व क्राफ्ट गम-टेप के साथ कम लागत से शुरुआत",
                    "मुख्य परिवर्ती खर्च: कटर ब्लेड बदल, पेपर टेप, जूट रिबन और कटाई-फोल्डिंग श्रम",
                    "स्टॉक करने से पहले स्थानीय दुकानों से बॉक्स आकार की मांग व टेप के दाम पूछें",
                ],
                "detailed_explanation": "3–4 लोकप्रिय मानक बॉक्स आकार तय करने से गत्ते की कतरन बर्बादी कम होती है।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "कम संख्या में कस्टम बॉक्स मिलने से छोटे स्थानीय ब्रांड्स की बड़ी पैकेजिंग कठिनाई दूर होती है",
                    "शून्य अपशिष्ट—बची हुई गत्ते की कतरनें श्रेड होकर कुशन फिलिंग के रूप में उपयोग होती हैं",
                ],
                "profit_assumptions": [
                    "पुराने टेप/स्टेपल निकालने, स्कोरिंग करने व मोड़ने के घंटे लागत में शामिल करें",
                    "सीले बिना डिब्बों को समतल बंडल बनाकर रखने से कमरे की जगह बचती है",
                ],
                "detailed_explanation": "नीचे कैलकुलेटर में अपने प्रति बैच श्रम, पेपर टेप व स्थानीय दुकान भाव से परीक्षण करें।",
            },
            "potential_customers": {
                "points": [
                    "मिट्टी बर्तन (सेरामिक), मोमबत्ती व हर्बल साबुन बनाने वाले कारीगर",
                    "बबल-रैप छोड़कर प्लास्टिक-मुक्त पार्सल अपनाने वाले स्थानीय विक्रेता",
                    "देहाती क्राफ्ट लुक चाहने वाले त्योहार हैंपर आयोजक",
                ],
                "detailed_explanation": "बॉक्स पर 'प्लास्टिक-मुक्त पुनर्नवीनीकृत पैकिंग' की मुहर विक्रेताओं की छवि निखारती है।",
            },
            "environmental_benefits": {
                "points": [
                    "लुगदी रीसाइक्लिंग से पहले मज़बूत गत्ते के रेशे का जीवन चक्र बढ़ाता है",
                    "अविघटनशील थर्माकोल फोम व प्लास्टिक बबल-रैप की जगह लेता है",
                    "पानी-आधारित पेपर टेप से आगे पेपर रीसाइक्लिंग शुद्ध बनी रहती है",
                ],
                "detailed_explanation": "अनावश्यक बड़े खाली कार्टन को मोहल्ले के कचरा डिब्बों को समय से पहले भरने से रोकता है।",
            },
            "faqs": [
                {
                    "q": "क्या गीली सब्ज़ियों या रसायनों वाले डिब्बों को उपहार बॉक्स बना सकते हैं?",
                    "a": "कभी नहीं। केवल किताबों, कपड़ों या रिटेल स्टॉक के सूखे, गंध-मुक्त और बेदाग बाहरी कार्टन ही चुनें।",
                },
                {
                    "q": "गत्ता मोड़ने पर फटने के बजाय सफ़ाई से कैसे मुड़े?",
                    "a": "बिना निशान डाले मोड़ने से बाहरी कागज़ फट जाता है। मोड़ने से पहले हमेशा मोड़ रेखा पर स्कोरिंग व्हील मजबूती से चलाएँ।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "यूटिलिटी चाकू की सुरक्षा: केवल वयस्क संचालन, स्टील स्केल गार्ड और तुरंत ब्लेड लॉक अनिवार्य रखें",
                    "सूखा व आग-मुक्त भंडारण रखें तथा श्रेडर पर उंगली व ढीले कपड़ों की सुरक्षा सावधानी बरतें",
                    "बिना पैक किए खुले भोजन को सीधे पुनर्नवीनीकृत कार्टन में न रखें—फ़ूड-ग्रेड आंतरिक पात्र आवश्यक है",
                    "स्थानीय भंडारण व MSME उद्यम शिल्प इकाई मानक जाँचें",
                ],
                "regulatory_notes": "प्लास्टिक पैकिंग फिलर कम करके यह CPCB ठोस व प्लास्टिक अपशिष्ट न्यूनीकरण लक्ष्यों के अनुरूप है।",
                "detailed_explanation": "नुकीले कार्टन स्टेपल निकालते समय हमेशा सुरक्षात्मक दस्ताने पहनें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 12. TEXTILE & CLOTHING: Reusable Fabric Bags
    # ------------------------------------------------------------------
    {
        "id": "reusable-fabric-bags",
        "category": "textile-clothing",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-fabric-bags.svg",
            "Diagram illustrating reclaimed cotton saris and tailor fabric scraps stitched into sturdy reusable shopping tote bags.",
            "साफ़ सूती साड़ियों व दर्जी कतरनों की सिलाई से दोबारा उपयोग होने वाले मज़बूत बाज़ार थैले बनने का चित्र।",
            "French seams and box-stitched handles allow waste fabrics to replace hundreds of disposable plastic bags.",
            "फ्रेंच सिलाई और मज़बूत हैंडल जोड़ से बचे कपड़ों के थैले सैकड़ों प्लास्टिक थैलियों का स्थान लेते हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-textile-clothing.svg",
                "Textile waste upcycling stream showing tailoring cuts converted into bags.",
                "वस्त्र अपशिष्ट अपसाइक्लिंग प्रवाह जिसमें दर्जी कतरन थैलों में बदलती है।",
                "Pre-wash old garments cleanly before cutting and lock-stitching handle stress points.",
                "पुराने कपड़ों की सिलाई से पहले धुलाई और हैंडल जोड़ पर अतिरिक्त सिलाई मज़बूती सुनिश्चित करती है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["cloth_bag_hindi"],
            CURATED_YOUTUBE_VIDEOS["tote_bag_sew"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_pwm"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Reusable Cloth Grocery Totes & Produce Pouches",
            "short_description": "Stitch durable, washable grocery shopping bags and vegetable drawstring pouches from boutique tailoring scraps, deadstock cotton bolts, and clean washed household saris or curtains.",
            "overview": {
                "summary_points": [
                    "Turns sound pre-washed cotton/canvas offcuts into long-lasting washable shopping totes.",
                    "Directly replaces flimsy plastic carry bags in vegetable markets, supermarkets, and conferences.",
                    "Widely accessible home-tailoring and SHG enterprise with modest equipment requirements.",
                ],
                "detailed_explanation": "Tailoring units discard large diagonal and rectangular surplus cloth cuts daily, while households replace fading strong cotton saris and bedsheets. Cutting rectangular panel layouts and double-stitching box-X handle anchors yields bags capable of holding 5–8 kg groceries smoothly for years.",
            },
            "materials_required": {
                "points": [
                    "Clean tailor-shop cotton, linen, duck canvas, or denim offcuts (washed/inspected for strength)",
                    "Clean washed household cotton curtains, saris, or old cotton bedsheets (test pull strength—reject sun-rotted brittle cloth!)",
                    "Strong polyester/cotton sewing thread and optional leftover cotton cord for vegetable pouches",
                ],
                "detailed_explanation": "Always test fabric strength with a gentle hand tug before sewing—fragile sun-brittled cloth tears prematurely and disappoints customers.",
            },
            "products_services": {
                "points": [
                    "Foldable pocket market totes (thin double-stitched cotton) and heavy grocery boxed totes",
                    "Lightweight breathable muslin/cotton drawstring vegetable-fridge pouches",
                    "Conference delegate bags ordered by universities, workshops, and eco-fests",
                ],
                "detailed_explanation": "Pocket-foldable pouches clip onto keyrings or bike hooks, boosting real customer daily reuse.",
            },
            "skills_required": {
                "points": [
                    "Efficient pattern-layout nesting to cut bags cleanly with minimum residual trim scraps",
                    "Operating basic domestic/pedal/electric sewing machines cleanly using French seams & box-X handle stitches",
                    "Basic textile grading (separating cotton vs stretchy knits vs brittle rags cleanly)",
                ],
                "detailed_explanation": "Stretchy jersey knits droop heavily under grocery loads—reinforce or reserve knits for braided rugs while keeping woven cloth for carry bags.",
            },
            "tools_equipment": {
                "points": [
                    "Domestic or single-needle lockstitch sewing machine (well-oiled, finger-guard awareness)",
                    "Tailor fabric shears (adult supervised), chalk, measuring tape, seam ripper, pressing iron",
                    "Clean washing & line-drying area for reclaimed pre-consumer/post-consumer fabrics",
                ],
                "detailed_explanation": "No heavy industrial chemical dye plants needed—focus strictly on sanitary cold/mild soap laundering and precision stitching.",
            },
            "safe_process": {
                "steps": [
                    "Thoroughly wash and sun-dry all donated household fabrics safely to eliminate dust/stains before bringing inside sewing studios.",
                    "Test tensile tear strength gently, iron smooth, and lay nested patterns cleanly to minimize trim waste.",
                    "Stitch inside seams cleanly using enclosed French seams (hiding raw frayed edges!) or neat overlocking.",
                    "Attach double-folded fabric straps reinforced cleanly with Box-X stitching at the top cuff.",
                    "Inspect loose threads cleanly, fold neatly, and add washable care tags ('Cold wash & reuse cleanly').",
                ],
                "detailed_explanation": "Collect tiny cotton snip trims cleanly inside pillow/cushion stuffing bags so almost zero textile thread goes to garbage.",
            },
            "business_model": {
                "points": [
                    "Wholesale reusable bag racks sold near neighborhood vegetable markets, organic grocers, and school events",
                    "Event/conference custom logo totes (screen-printed cleanly with water-based ink locally)",
                    "Shop-counter bag deposit/swap partnerships helping kiranas transition off plastic bags",
                ],
                "detailed_explanation": "Reaching local conference organizers provides predictable bulk orders alongside steady market stalls.",
            },
            "estimated_investment": {
                "points": [
                    "Minimal entry if an artisan already owns a functional foot-pedal/electric home sewing machine",
                    "Ongoing costs focus tightly on thread cones, washing detergent, sewing needles, screen-print tags, and strap webbing/labor",
                    "Confirm local tailor scrap prices, grocer interest, and sewing servicing rates in your locality",
                ],
                "detailed_explanation": "Avoid assuming fancy imported fabrics are needed—neatly stitched colorful sari/cotton-scrap bags draw genuine customer pride cleanly.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Unit output depends heavily on sewing minutes per bag and streamlined cutting stacks",
                    "Event bulk orders reduce marketing travel costs per unit compared to selling single bags at retail",
                ],
                "profit_assumptions": [
                    "Include laundry electricity/water, thread breakage allowance, and machine maintenance/oil alongside cutting labor",
                    "Check realistic neighborhood bag pricing where supermarkets offer bags cleanly",
                ],
                "detailed_explanation": "Enter batch sewing costs, fabric wash/trim expenses, and local bag quotes inside the calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Daily grocery & vegetable buyers wanting washable market totes",
                    "Universities, eco-festivals, libraries, and corporate workshops ordering delegate bags",
                    "Organic food stores replacing plastic carry bags completely",
                ],
                "detailed_explanation": "Clean bright drawstring veggie pouches packaged in 3-bag sets make practical eco-gifts.",
            },
            "environmental_benefits": {
                "points": [
                    "Each durable cloth tote used regularly displaces dozens of disposable plastic bags",
                    "Extends useful garment/scrap cotton life without water-intensive textile pulping",
                    "Diverts tailoring shop scrap piles out of dumps and open street fires",
                ],
                "detailed_explanation": "Keeping cotton scraps away from backyard incineration stops textile dye smoke cleanly.",
            },
            "faqs": [
                {
                    "q": "Can weak sun-faded old saris carry heavy fruits cleanly?",
                    "a": "Brittle sun-weakened silk/cotton tears easily. Use sound sturdy edges/pallu sections paired with strong woven lining or allocate very soft scrap purely for light fruit pouches.",
                },
                {
                    "q": "What can we do with tiny sliver fabric cuts too small to stitch?",
                    "a": "Chop fine clean cotton snips gently into stuffing filler for recycled pin-cushions, meditation bolsters, or draught stoppers!",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Wash and sun-dry all donated used textiles thoroughly before handling cleanly inside workshops",
                    "Use adult supervision around sharp tailoring shears, sewing needles (needle guards), and hot steam irons",
                    "Follow CPCB Plastic Waste Management Rules cleanly by avoiding synthetic plastic-felt bag lookalikes ('non-woven polypropylene')",
                    "Verify SHG/MSME Udyam registration and screen-printing water-based ink safety before scaling commercial lots",
                ],
                "regulatory_notes": "Cleanly supports India's Single-Use Plastic ban while warning buyers against non-woven plastic bags often mistaken for cloth.",
                "detailed_explanation": "Maintain good posture lighting at sewing desks to protect artisan eyesight and backs.",
            },
        },
        "hi": {
            "title": "कपड़े के दोबारा उपयोग होने वाले बाज़ार थैले (Cloth Tote Bags)",
            "short_description": "दर्जी की दुकान की बची साफ़ कतरनों, बचे कपड़ों और धुली पुरानी सूती साड़ियों से रोज़ाना सब्ज़ी व किराना खरीदने हेतु मज़बूत, धोने योग्य कपड़े के थैले सिलें।",
            "overview": {
                "summary_points": [
                    "बची कतरन व पुरानी साफ़ सूती चादरों को टिकाऊ धोने योग्य बाज़ार बैग में बदलता है।",
                    "सब्ज़ी मंडी, किराना दुकानों और कॉलेज सम्मेलनों में पतली पॉलीथीन का सीधा विकल्प बनता है।",
                    "महिला स्वयं सहायता समूह (SHG) और घरेलू दर्जी के लिए कम लागत वाला विश्वसनीय विकल्प।",
                ],
                "detailed_explanation": "सिलाई कारखानों से रोज़ कतरन निकलती है। मज़बूत कपड़ों की दोहरी फ्रेंच सिलाई और बॉक्स-X हैंडल सिलाई से 5–8 किग्रा भार सहने वाले थैले बनते हैं।",
            },
            "materials_required": {
                "points": [
                    "दर्जी दुकान की साफ़ सूती, लिनेन या डेनिम कतरनें",
                    "धोई गई साफ़ सूती चादरें, पर्दे या पुरानी मज़बूत साड़ियाँ (हल्के खिंचाव से मज़बूती जाँचें)",
                    "मज़बूत सिलाई धागा और सब्ज़ी पाउच हेतु सूती डोरी",
                ],
                "detailed_explanation": "धूप में गल चुका कमजोर कपड़ा बैग के लिए न चुनें—मजबूती की जाँच ज़रूर करें।",
            },
            "products_services": {
                "points": [
                    "जेब में मोड़कर रखने योग्य हल्के बाज़ार थैले और चौड़े तले वाले भारी ग्रोसरी बैग",
                    "फ्रिज में सब्ज़ियाँ रखने वाले जालीदार/सूती ड्रॉस्ट्रिंग पाउच",
                    "स्कूल, कॉलेज व सेमिनार के लिए डेलिगेट कॉन्फ्रेंस बैग",
                ],
                "detailed_explanation": "छोटे फोल्ड होने वाले थैले लोग आसानी से साथ ले जा सकते हैं जिससे बार-बार इस्तेमाल बढ़ता है।",
            },
            "skills_required": {
                "points": [
                    "कम से कम छीजन के साथ कपड़ों की कटिंग सेट करना",
                    "सामान्य सिलाई मशीन पर फ्रेंच सिलाई और हैंडल पर बॉक्स-X मज़बूत सिलाई लगाना",
                    "सूती बनाम लचीले कपड़े की पहचान",
                ],
                "detailed_explanation": "मज़बूत बुनाई वाला सूती या कैनवास कपड़ा भारी किराना थैलों के लिए सबसे बेहतर रहता है।",
            },
            "tools_equipment": {
                "points": [
                    "घरेलू या पैडल/इलेक्ट्रिक सिलाई मशीन (नियमित तेल व सुरक्षा ध्यान सहित)",
                    "कपड़ा काटने की कैंची (वयस्क देखरेख में), चाक, इंची टेप, प्रेस आयरन",
                    "कपड़ों की धुलाई और धूप में सुखाने की स्वच्छ व्यवस्था",
                ],
                "detailed_explanation": "रंग-बिरंगे नए रसायन लगाने के बजाय साफ़ धुलाई और स्वच्छ सिलाई पर ध्यान केंद्रित करें।",
            },
            "safe_process": {
                "steps": [
                    "पुराने कपड़ों को पहले साबुन से अच्छी तरह धोकर धूप में सुखा लें।",
                    "कपड़े की मज़बूती परखकर इस्त्री करें और कटाई का नक्शा कम छीजन के साथ बिछाएँ।",
                    "कच्चे धागे न खुलें इसलिए फ्रेंच सिलाई (सीवन अंदर मोड़कर) से जोड़ सिलें।",
                    "दोहरी पट्टी वाले हैंडल को बॉक्स-X टाँके से पक्का करें।",
                    "एक्स्ट्रा धागे साफ़ कर देखभाल पट्टी ('ठंडे पानी में धोएँ और बार-बार उपयोग करें') के साथ तह करें।",
                ],
                "detailed_explanation": "सिले हुए किनारों से निकली बारीक सूती कतरन भी तकिया/गुदड़ी भराई में इस्तेमाल की जा सकती है।",
            },
            "business_model": {
                "points": [
                    "सब्ज़ी मंडियों, ऑर्गेनिक स्टोर और स्थानीय मेलों में थैलों के स्टॉल",
                    "कॉलेज, NGO और कार्यशालाओं के लिए थोक कॉन्फ्रेंस बैग ऑर्डर",
                ],
                "detailed_explanation": "थोक सेमिनार ऑर्डर मिलने से स्थिर बिक्री और निश्चित लागत नियंत्रण प्राप्त होता है।",
            },
            "estimated_investment": {
                "points": [
                    "घर में पहले से सिलाई मशीन होने पर बहुत कम शुरुआती खर्च (धागा, धुलाई, डोरी व कैंची)",
                    "लागत प्रति बैग सिलाई समय, धागा और धुलाई खर्च पर निर्भर है",
                    "अपने बाज़ार के दुकानदारों और स्थानीय सिलाई इकाइयों से कतरन व बिक्री दरें अवश्य जाँचें",
                ],
                "detailed_explanation": "बढ़िया सिलाई वाले रंगीन कतरन पैचवर्क बैग ग्राहकों को बहुत पसंद आते हैं।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "प्रति बैग लागत इस बात पर निर्भर करती है कि एक घंटे में कितने बैग सिले जाते हैं",
                    "थोक इवेंट ऑर्डर में प्रति बैग डिलीवरी खर्च कम आता है",
                ],
                "profit_assumptions": [
                    "कपड़ा धोने का डिटर्जेंट, धागा रीलों व सिलाई श्रम का सही हिसाब रखें",
                ],
                "detailed_explanation": "नीचे दिए कैलकुलेटर में अपने शहर के धागे/कतरन खर्च और स्थानीय बिक्री कीमत से अनुमान निकालें।",
            },
            "potential_customers": {
                "points": [
                    "दैनिक किराना व सब्ज़ी खरीदने वाले परिवार",
                    "कॉलेज, सम्मेलन व इको-आयोजन",
                    "पॉलीथीन-मुक्त बनने वाले ऑर्गेनिक स्टोर",
                ],
                "detailed_explanation": "3–4 सब्ज़ी पाउच के सेट उपहार व घरेलू प्रयोग दोनों में खूब पसंद किए जाते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "एक टिकाऊ कपड़े का थैला सैकड़ों सिंगल-यूज़ प्लास्टिक बैग की खपत रोकता है",
                    "कपड़े के रेशों को जलाने या कूड़े में फेंकने से बचाता है",
                    "नए कपास उगाने में लगने वाले भारी पानी की बचत करता है",
                ],
                "detailed_explanation": "कतरनों को खुले में जलाने से रोकने पर स्थानीय वायु गुणवत्ता सुरक्षित रहती है।",
            },
            "faqs": [
                {
                    "q": "क्या कमजोर धूप-जली साड़ियाँ भारी थैले बन सकती हैं?",
                    "a": "कमजोर कपड़ा भारी फल से फट सकता है। भारी थैलों के लिए केवल मज़बूत सूती या डेनिम हिस्सा ही चुनें।",
                },
                {
                    "q": "बिल्कुल छोटी कतरन के टुकड़ों का क्या करें?",
                    "a": "साफ़ सूती कतरन पिन-कुशन या दरवाज़े के ड्राफ्ट-स्टॉपर भरने के काम आ सकती है।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "पुराने कपड़ों की अनिवार्य धुलाई और धूप-सुखाई के बाद ही सिलाई करें",
                    "तेज़ कैंची, सिलाई मशीन सुई व गरम प्रेस पर वयस्क देखरेख व सावधानी रखें",
                    "गैर-बुना पॉलीप्रोपिलीन (प्लास्टिक फेल्ट बैग) की बजाय केवल असली कपड़े का ही प्रचार करें",
                    "बड़े ऑर्डर के लिए MSME उद्यम / SHG पंजीकरण और जल-आधारित मुद्रण स्याही नियम जाँचें",
                ],
                "regulatory_notes": "भारत के प्लास्टिक कचरा प्रबंधन नियमों (SUP प्रतिबंध) के वास्तविक और धोने योग्य विकल्प का निर्माण।",
                "detailed_explanation": "सिलाई स्थान पर पर्याप्त रोशनी और बैठने की सही व्यवस्था बनाए रखें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 13. TEXTILE & CLOTHING: Upcycled Clothing
    # ------------------------------------------------------------------
    {
        "id": "upcycled-clothing-alterations",
        "category": "textile-clothing",
        "difficulty": "intermediate",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-upcycled-clothing.svg",
            "Diagram illustrating heavy worn denim and sound shirts redesigned safely into workwear aprons and mended apparel.",
            "साफ़ धुले पुराने डेनिम और कपड़ों की मरम्मत व पुनर्रचना से टिकाऊ वर्क-एप्रन व उपयोगी परिधान बनाने का चित्रण।",
            "Garment mending & denim apron redesign convert unwearable knees/collars into sturdy shop workwear.",
            "कपड़ों की मरम्मत व डेनिम एप्रन बनाने से घुटनों या कॉलर पर घिसे कपड़े भी उपयोगी कार्य-वस्त्र बन जाते हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-textile-clothing.svg",
                "Textile repair and creative redesign model preserving fabric longevity.",
                "कपड़ों की आयु बढ़ाने वाला मरम्मत व अपसाइक्लिंग मॉडल।",
                "Visible mending (sashiko/patchwork) turns clothing repair into durable value.",
                "मज़बूत पैच मरम्मत पुराने कपड़ों को टिकाऊ और आकर्षक बना देती है।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["tote_upcycle_apparel"],
        ],
        "references": [
            OFFICIAL_REFS["msme_india"],
            OFFICIAL_REFS["unep_swm"],
        ],
        "en": {
            "title": "Garment Mending, Size Alterations & Denim Utility Aprons",
            "short_description": "Extend wardrobe lifespan via specialized clothing repair, kid-sizing alterations, and turning sturdy pre-washed worn jeans or uniforms cleanly into pocketed garden, carpentry, and cafe work aprons.",
            "overview": {
                "summary_points": [
                    "Addresses fast-fashion discards where good woven yardage around sound jeans legs gets thrown due to torn knees or outdated fit.",
                    "Pairs repeat service revenue (hemming, zipper replacement, resizing) with physical upcycled denim/canvas products.",
                    "Zero complex chemical finishing—relies purely on good tailoring patterns and reinforced pocket stitching.",
                ],
                "detailed_explanation": "Denim and cotton drill uniforms wear out unevenly at knees or cuffs while leaving wide heavy fabric across back panels and upper legs. Converting pre-sanitized tough denim into carpenter, barista, potter, or gardener aprons avoids heavy manufacturing altogether.",
            },
            "materials_required": {
                "points": [
                    "Washed, pre-sanitized post-consumer denim jeans, cotton drill uniforms, or thick linen shirts",
                    "Recovered metal zippers, buttons, and brass D-rings sorted intact from discarded garments",
                    "Heavy-duty #16/#18 denim sewing needles and strong bonded cotton/poly thread",
                ],
                "detailed_explanation": "Harvest functional buttons, waistbands, and pocket panels before trimming—old jean back pockets sew straight onto utility aprons effortlessly!",
            },
            "products_services": {
                "points": [
                    "Heavy utility aprons for bakers, baristas, art teachers, potters, and gardeners",
                    "Express apartment garment repair, visible mending, and school uniform expansion services",
                    "Sturdy denim tool rolls and laptop sleeves lined with soft clean cotton offcuts",
                ],
                "detailed_explanation": "Bundling community 'Repair Pop-up Days' alongside finished denim aprons brings both steady repair traffic and product buyers.",
            },
            "skills_required": {
                "points": [
                    "Pattern adjustment across irregular denim seams without jamming sewing needles on thick lap joints",
                    "Clean zipper replacement, visible decorative patching, and stress-bar tacking",
                    "Hygiene grading so torn/stained unsalvageable pieces route onward cleanly",
                ],
                "detailed_explanation": "Walking needles carefully over thick denim felled seams (using a hump-jumper spacer) prevents snapped needle tips.",
            },
            "tools_equipment": {
                "points": [
                    "Sturdy lockstitch sewing machine rated for medium/heavy canvas & denim (#16/#18 needles)",
                    "Seam ripper, rotary cutter/fabric shears (adult use), pressing ham, measurement tape",
                    "Eye protection (glasses strongly recommended when sewing thick riveted denim seams!)",
                ],
                "detailed_explanation": "Always inspect closely and avoid sewing straight over hidden brass jeans rivets or metal zippers—needle shards can snap sharply.",
            },
            "safe_process": {
                "steps": [
                    "Thoroughly machine-wash and sun-dry donated trousers/uniforms cleanly.",
                    "Strip out metal rivets cleanly using nippers (adult-only safety glasses required!) or trim well outside metal studs; rescue usable buttons/zippers.",
                    "Deconstruct straight leg panels along seams and cut clean apron bibs and straps with templates.",
                    "Sew neat pocket panels, reinforce strap hardware safely using slow handwheel passes over bulky folds.",
                    "Press flat cleanly, check loose ends, and tag accurately ('Made from 100% Upcycled Cotton Denim').",
                ],
                "detailed_explanation": "Keep discarded worn zipper teeth and brass rivets neatly separated inside a metal scrap container for foundry recycling.",
            },
            "business_model": {
                "points": [
                    "Service + retail hybrid studio: local alteration/mending subscriptions paired with crafted aprons",
                    "Small cafe, bakery, ceramic studio, or school art-room apron batch orders",
                ],
                "detailed_explanation": "Recurring neighborhood alterations provide reliable monthly cashflow between batch apron contracts.",
            },
            "estimated_investment": {
                "points": [
                    "Low–Medium depending on sewing machine grade capable of handling denim/canvas seams cleanly",
                    "Key consumables: heavy-duty #16/#18 needles, strong topstitch thread, buckle hardware, washing detergent",
                    "Verify neighborhood alteration pricing and hospitality apron wholesale quotes locally",
                ],
                "detailed_explanation": "Test one batch of 5–10 aprons from collected jeans on your existing machine before investing in specialized heavy-duty motors.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Deconstruction & seam unpicking take noticeable artisan time—measure preparation minutes carefully",
                    "Repaired garment pickup/drop-off convenience inside residential apartments drives repeat loyalty",
                ],
                "profit_assumptions": [
                    "Account for needle breakage, buckle/strap hardware, washing costs, and unpicking hours",
                    "Use uniform scrap recovery (denim straps -> tool loops) to minimize throwaways",
                ],
                "detailed_explanation": "Calculate real labor hours, buckles/thread cost, and custom buyer pricing inside the calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Cafes, bakeries, gardening clubs, potters, and makerspaces",
                    "Neighborhood households & students needing rapid affordable mending",
                    "Gift shoppers appreciating rugged sustainable workwear",
                ],
                "detailed_explanation": "Cafes and art studios appreciate durable washable aprons that keep unique vintage washes cleanly.",
            },
            "environmental_benefits": {
                "points": [
                    "Extends clothing active service life cleanly—making garment repair mainstream",
                    "Saves thousands of liters of embedded cotton/indigo water per upcycled pair of denim",
                    "Rescues metal zippers/hardware alongside fabric fibers cleanly",
                ],
                "detailed_explanation": "Supports circular fashion culture against short single-season garment disposal.",
            },
            "faqs": [
                {
                    "q": "What is the biggest safety hazard when sewing old denim jeans?",
                    "a": "Hitting hidden copper pocket rivets or brass zippers breaks sewing needles at high velocity. Wear safety glasses, strip rivets first cleanly, and stitch clear of metal edges.",
                },
                {
                    "q": "Can heavily oil-greased mechanic overalls be upcycled?",
                    "a": "No. Severely chemical-soaked, paint-solvent, or engine-oil saturated shop clothes should not be mixed into domestic clean studios—route strictly clean consumer items.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Mandate safety glasses during thick denim sewing and adult supervision for seam-ripper/rivet removal",
                    "Pre-wash and sanitize all donated garments before storage and cutting; reject oil/chemical-stained textiles",
                    "Check local municipal shop/tailoring trade rules and MSME Udyam registration if establishing a storefront",
                    "Follow standard textile care & honest origin disclosure ('Pre-owned Upcycled Cotton Denim')",
                ],
                "regulatory_notes": "Purely mechanical repair and clean garment upcycling involve zero toxic dyeing effluents when kept chemical-free.",
                "detailed_explanation": "Install bright task lights and finger guards on powered sewing machines.",
            },
        },
        "hi": {
            "title": "कपड़ों की मरम्मत, अल्टरेशन और डेनिम यूटिलिटी एप्रन",
            "short_description": "साफ़ धुले पुराने डेनिम जींस व मजबूत कपड़ों की मरम्मत, साइज सुधार तथा जेब-युक्त बागवानी, बेकरी व शिल्प एप्रन बनाकर वस्त्र जीवनकाल बढ़ाने का व्यावहारिक उद्यम।",
            "overview": {
                "summary_points": [
                    "घुटनों या किनारों से फटे पुराने मज़बूत जींस/कपड़ों के बचे अच्छे हिस्से को टिकाऊ एप्रन व टूल रोल में बदलता है।",
                    "स्थानीय कपड़ा मरम्मत (रफ़ू/ज़िप सुधार/फिटिंग) सेवा के साथ तैयार उत्पादों की बिक्री का संयोजन।",
                    "बिना रंगाई के शुद्ध यांत्रिक सिलाई आधारित टिकाऊ मॉडल।",
                ],
                "detailed_explanation": "पुरानी डेनिम में पीछे की जेब और ऊपरी हिस्सा बिल्कुल मज़बूत रहता है। साफ़ धुलाई के बाद इन्हें कुम्हार, बेकरी, कैफ़े व माली एप्रन में बदला जा सकता है।",
            },
            "materials_required": {
                "points": [
                    "धुले और साफ़ किए गए पुराने डेनिम जींस, सूती ड्रिल या मोटी शर्ट",
                    "पुराने कपड़ों से बचाए गए ठीक ज़िप, बटन और हुक",
                    "मोटे डेनिम सिलाई के लिए #16/#18 सुइयाँ व मज़बूत धागा",
                ],
                "detailed_explanation": "कटाई से पहले पुराने कपड़ों से अच्छे बटन और जेब पैनल सहेज लें।",
            },
            "products_services": {
                "points": [
                    "बेकरी, कैफ़े, बागवानी और कला कक्षाओं हेतु मज़बूत डेनिम एप्रन",
                    "कॉलोनियों में कपड़ा मरम्मत, ज़िप बदली व स्कूल यूनिफॉर्म सुधार सेवा",
                    "डेनिम टूल रोल और मुलायम सूती अस्तर वाले लैपटॉप पाउच",
                ],
                "detailed_explanation": "मोहल्ले में नियमित 'रिपेयर दिवस' आयोजित करने से लगातार ग्राहक जुड़ते हैं।",
            },
            "skills_required": {
                "points": [
                    "पुरानी सिलाई सावधानी से उधेड़ना व पैटर्न कटाई",
                    "मोटी डेनिम परतों पर मशीन सुई तोड़े बिना सिलाई चलाना",
                    "विजिबल पैचिंग (सुंदर पैच मरम्मत) व ज़िप फिटिंग",
                ],
                "detailed_explanation": "मोटी परतों पर धीमी गति से मशीन चलाना दुर्घटना व सुई टूटने से बचाता है।",
            },
            "tools_equipment": {
                "points": [
                    "मध्यम/भारी सिलाई करने वाली लॉकस्टिच सिलाई मशीन (#16/#18 सुई सहित)",
                    "सीम रिपर, कपड़ा कैंची (वयस्क उपयोग), रबर मैट, इंची टेप",
                    "सुरक्षा चश्मा (मोटी डेनिम सिलाई के समय आँखों की सुरक्षा हेतु अत्यंत उपयोगी!)",
                ],
                "detailed_explanation": "धातु के तांबे वाले रिविट व मोटी ज़िप के ऊपर कभी सुई न चलाएँ।",
            },
            "safe_process": {
                "steps": [
                    "दान किए पुराने कपड़ों को पहले गर्म/सामान्य साबुन पानी से धोकर धूप में सुखाएँ।",
                    "चश्मा पहनकर धातु के रिविट किनारे सुरक्षित काटकर अलग करें; अच्छे बटन सहेजें।",
                    "सिलाई खोलकर पैटर्न के अनुसार एप्रन पैनल और पट्टियाँ काटें।",
                    "जेबें जोड़ें व मोटी परतों पर हाथ से व्हील घुमाकर सुरक्षित सिलाई पूरी करें।",
                    "एक्स्ट्रा धागे काटें और स्पष्ट लेबल ('100% पुनर्नवीनीकृत सूती डेनिम') लगाकर बेचें।",
                ],
                "detailed_explanation": "टूटी धातु की ज़िप व तांबे के रिविट को अलग धातु स्क्रैप डिब्बे में इकट्ठा कर अधिकृत कबाड़ी को दें।",
            },
            "business_model": {
                "points": [
                    "सेवा + उत्पाद मॉडल: मोहल्ले में कपड़ा मरम्मत के साथ एप्रन बिक्री",
                    "स्थानीय कैफ़े, नर्सरी, बेकरी व आर्ट स्टूडियो से बैच ऑर्डर",
                ],
                "detailed_explanation": "नियमित रिपेयर सेवा से हर महीने खर्च निकलता रहता है और एप्रन से अतिरिक्त आय जुड़ती है।",
            },
            "estimated_investment": {
                "points": [
                    "कम से मध्यम निवेश: भारी कपड़ा सिलने योग्य मशीन होने पर बहुत कम खर्च",
                    "मुख्य खर्च: मोटी सुइयाँ, धागा, बकल पट्टी, डिटर्जेंट व उधेड़ने का समय",
                    "अपने इलाके के अल्टरेशन चार्ज व कैफ़े एप्रन की स्थानीय दरें पहले पता करें",
                ],
                "detailed_explanation": "पहले घर की मशीन पर 5 एप्रन बनाकर समय और सुई-खपत का परीक्षण करें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "पुरानी जींस की सिलाई खोलने में लगने वाला समय लागत में अवश्य जोड़ें",
                    "पड़ोस में समय पर मरम्मत सुविधा स्थायी ग्राहक बनाती है",
                ],
                "profit_assumptions": [
                    "धागा, सुई, बकल/हार्डवेयर और धुलाई खर्च को प्रति बैच गिनें",
                ],
                "detailed_explanation": "कैलकुलेटर में अपने वास्तविक समय और सामग्री खर्च डालकर अनुमान देखें।",
            },
            "potential_customers": {
                "points": [
                    "कैफ़े, बेकरी, कुम्हार व बागवानी केंद्र",
                    "मरम्मत व फिटिंग कराने वाले परिवार व विद्यार्थी",
                    "टिकाऊ उपहार पसंद करने वाले खरीदार",
                ],
                "detailed_explanation": "हर पुरानी जींस का रंग अलग होने से हर एप्रन अनोखा बनता है।",
            },
            "environmental_benefits": {
                "points": [
                    "कपड़ों की मरम्मत कर नए फास्ट-फैशन कचरे को रोकता है",
                    "डेनिम निर्माण में खर्च होने वाले हज़ारों लीटर पानी की अप्रत्यक्ष बचत",
                    "कपड़े के साथ धातु बटन व ज़िप का भी पुनः उपयोग संभव होता है",
                ],
                "detailed_explanation": "समुदाय में 'मरम्मत पहले' की टिकाऊ संस्कृति को बढ़ावा मिलता है।",
            },
            "faqs": [
                {
                    "q": "पुरानी जींस सिलते समय सबसे बड़ा सुरक्षा खतरा क्या है?",
                    "a": "जेब के तांबे के रिविट या धातु ज़िप से सुई टकराने पर तेज़ी से टूट सकती है। सुरक्षा चश्मा पहनें और रिविट हिस्सा काटकर अलग करें।",
                },
                {
                    "q": "क्या इंजन ऑयल या पेंट सने पुराने कपड़ों का उपयोग कर सकते हैं?",
                    "a": "नहीं। तेज़ रसायन, पेंट या मशीन ऑयल लगे कपड़ों को घरेलू क्राफ्ट में कभी न मिलाएँ।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "मोटी डेनिम पर सुरक्षा चश्मा व वयस्क देखरेख में ही रिविट कटाई व सिलाई करें",
                    "सभी पुराने वस्त्र धोकर व धूप दिखाकर स्वच्छ करने के बाद ही काम में लें",
                    "दुकान या कार्यशाला बढ़ाने पर स्थानीय व्यापार व MSME उद्यम पंजीकरण जाँचें",
                    "उत्पाद टैग पर ईमानदारी से 'पुनर्नवीनीकृत सूती डेनिम' लिखें",
                ],
                "regulatory_notes": "रसायन व रंगाई से मुक्त होने के कारण कोई अपशिष्ट जल प्रदूषण उत्पन्न नहीं होता।",
                "detailed_explanation": "मशीन में अंगुली सुरक्षा गार्ड व पर्याप्त प्रकाश व्यवस्था ज़रूर रखें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 14. TEXTILE & CLOTHING: Patchwork Cushions
    # ------------------------------------------------------------------
    {
        "id": "patchwork-cushion-home-textiles",
        "category": "textile-clothing",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-patchwork-cushions.svg",
            "Illustration showing assorted tailoring fabric triangles and squares stitched into geometric cushion covers and mats.",
            "रंग-बिरंगी दर्जी कतरनों को ज्यामितीय पैटर्न में जोड़कर कुशन कवर और पायदान बनाने का चित्र।",
            "Traditional patchwork (gudri/quilting) transforms irregular offcuts into colorful home decor.",
            "पारंपरिक पैचवर्क व गुदड़ी सिलाई छोटी-छोटी कतरनों को आकर्षक घरेलू उत्पादों में बदलती है।",
        ),
        "supporting_images": [
            _img(
                "cat-textile-clothing.svg",
                "Zero-scrap home textile sewing craft.",
                "शून्य-छीजन घरेलू वस्त्र शिल्प चक्र।",
                "Smaller cotton edge snips work neatly inside cushion stuffing pads.",
                "बची हुई सबसे छोटी सूती कतरनें भी गद्दे/कुशन की भराई में उपयोग हो जाती हैं।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["cloth_bag_hindi"],
        ],
        "references": [
            OFFICIAL_REFS["msme_india"],
            OFFICIAL_REFS["cpcb_swm"],
        ],
        "en": {
            "title": "Patchwork Cushion Covers, Gudri Quilts & Table Mats",
            "short_description": "Piece leftover boutique cotton, silk-blend trimmings, and clean household linens into geometric patchwork cushion covers, quilted table runners, and woven braided rugs using zero-scrap tailoring.",
            "overview": {
                "summary_points": [
                    "Accommodates smaller fabric cut-pieces (4–6 inch tailor scraps) too narrow for grocery tote bags.",
                    "Draw directly on cherished Indian heritage craft traditions such as quilted gudri/kantha work.",
                    "Ideal cooperative studio model uniting cutting sorters, pattern designers, and hand/machine quilters.",
                ],
                "detailed_explanation": "Even high-craft garment boutiques throw away vibrant handloom, block-print, and brocade scraps too tiny for clothes. Sorting offcuts cleanly by color palette and fabric weight lets quilters sew vibrant one-of-a-kind home linens.",
            },
            "materials_required": {
                "points": [
                    "Boutique cotton, ikat, handloom, or clean upholstery sample offcuts (pre-sorted by shrinkage compatibility)",
                    "Sound plain back-fabric (old clean cotton bedsheets/curtains) + hidden envelope-back overlap or buttons",
                    "Quilting/sewing thread and clean cotton batt/chopped clean cotton shreds for quilted pot-holders/mats",
                ],
                "detailed_explanation": "Keep high-shrinkage raw silks separate from pre-washed cottons—mixing drastically different wash shrinkage puckers cushions after the customer's first laundry.",
            },
            "products_services": {
                "points": [
                    "Envelope-back 16×16 inch patchwork cushion covers (zero zipper breakage hassle!)",
                    "Quilted dining table runners, tea coasters, microwave-free bread wraps & heat-resistant pot holders",
                    "Braided floor doormats & braided coasters using stretchy knit hosiery scraps",
                ],
                "detailed_explanation": "Envelope-closure backs avoid metal zipper procurement cost and remain 100% washable & mendable.",
            },
            "skills_required": {
                "points": [
                    "Color grouping, square rotary-trim cutting, and exact quarter-inch seam allowances",
                    "Simple machine straight stitching or traditional running kantha hand embroidery cleanly",
                    "Matching fabric weights cleanly (keeping delicate silk out of rough floor mats)",
                ],
                "detailed_explanation": "Using simple plastic cutting squares accelerates turning uneven triangle scraps into crisp patchwork grids.",
            },
            "tools_equipment": {
                "points": [
                    "Self-healing cutting mat, transparent quilting square ruler, rotary cutter (with automatic blade safety lock—adult use only!) or scissors",
                    "Sewing machine / hand quilting needles & thimbles, pins kept in magnetic dish (never loose on floors!)",
                    "Steam pressing iron on heat-proof board",
                ],
                "detailed_explanation": "Rotary cutters are razor sharp—engage safety locks immediately after every single cut and require adult handling.",
            },
            "safe_process": {
                "steps": [
                    "Wash/press clean donated swatches and sort strictly by fiber washability and thickness.",
                    "Use transparent quilting templates cleanly with blade locks to trim uniform squares or strips.",
                    "Pin pieces neatly right-sides-together (use magnetic pin tray cleanly!), stitch uniform seams, and press seams flat.",
                    "Back cleanly with an overlapping cotton envelope flap, stitch edge bindings securely, and inspect cleanly for stray pins!",
                    "Include clear cold-wash care label and pack dry cleanly.",
                ],
                "detailed_explanation": "Mandatory final safety check: sweep finished cushions carefully with a magnet or hand check to guarantee ZERO dropped sewing pins remain inside seams!",
            },
            "business_model": {
                "points": [
                    "Artisan craft fairs, interior-decor pop-ups, and sustainable lifestyle online marketplaces",
                    "Collaborative line using scraps directly from partner bridal/handloom boutiques",
                ],
                "detailed_explanation": "Using an 'Envelope-Back Cover' eliminates zipper breakage claims cleanly while keeping unit assembly simple.",
            },
            "estimated_investment": {
                "points": [
                    "Very modest startup if machine exists: quilting acrylic square ruler, cutting mat, rotary/shears, thread, and packaging",
                    "Boutique katran offcuts often come very affordably or free under pickup partnerships",
                    "Verify boutique offcut availability and home-furnishing market rates locally before stocking",
                ],
                "detailed_explanation": "Start with matched sets of 2 or 4 cushion covers using consistent backing cloth for refined store display.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Coordinated sets (cushion covers + matching runner) sell cleanly as artisanal gifting bundles",
                    "Patchwork layout and neat pressing take extra craft hours—price honestly accounting for seam hours",
                ],
                "profit_assumptions": [
                    "Include backing fabric yardage, spool thread, iron power, and craft labor hours cleanly",
                    "Allocate tiny leftover triangle slivers directly into pet cushions or pin-cushions cleanly",
                ],
                "detailed_explanation": "Estimate actual cutting/stitching labor time per cover batch using the SMSI calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Home decorators, homestays, cafes, and eco-resorts",
                    "Housewarming & festive craft buyers wanting authentic handcrafted linens",
                    "Zero-waste boutiques co-selling patchwork goods crafted from their own offcuts",
                ],
                "detailed_explanation": "Homestays and craft cafes love colorful quilted runners and matching throw pillows.",
            },
            "environmental_benefits": {
                "points": [
                    "Utilizes tiny fashion cut-pieces typically burned in municipal piles",
                    "Replaces synthetic foam/polyester cushions with breathable natural cotton quilting",
                    "Celebrates regional slow-craft textile preservation",
                ],
                "detailed_explanation": "Diverts vibrant dyed fabric offcuts before dyes leach out inside landfills.",
            },
            "faqs": [
                {
                    "q": "Why avoid mixing stretchy t-shirt fabric directly with crisp woven cotton squares?",
                    "a": "Stretchy jersey knits pull out of shape when sewn next to stiff woven squares. Keep knits together for braided rugs/mats and keep woven cottons together for flat cushion panels!",
                },
                {
                    "q": "Can cushion covers be sold safely without zippers?",
                    "a": "Yes! A deep 4–5 inch overlapping cotton envelope back holds standard pillow inserts tightly without metal or plastic zippers breaking.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Strict pin/needle inspection: run thorough manual & magnet checks on finished textiles so zero sharp pins ever reach customers or children",
                    "Rotary cutters and hot steam irons strictly adult-supervised with blade locks engaged",
                    "Keep cotton fluff/threads swept cleanly daily to avoid sewing-motor lint jams and overheating",
                    "Verify Artisan / MSME Udyam / Craft fair registrations locally",
                ],
                "regulatory_notes": "Preserving clean traditional hand-craft quilting aligns seamlessly with Ministry of MSME / Textile Artisan empowerment efforts.",
                "detailed_explanation": "Store pre-washed cotton scraps sealed cleanly inside dust-proof tubs.",
            },
        },
        "hi": {
            "title": "पैचवर्क कुशन कवर, गुदड़ी रजाई व टेबल मैट",
            "short_description": "बुटीक की बची हुई सूती, रेशमी कतरन और साफ़ घरेलू कपड़ों को जोड़कर सुंदर पैचवर्क कुशन कवर, गुदड़ी टेबल रनर व बुने हुए पायदान बनाएँ।",
            "overview": {
                "summary_points": [
                    "छोटी दर्ज़ी कतरनों (4–6 इंच के टुकड़े) को भी उपयोग में लाता है जिनसे थैले नहीं बन सकते।",
                    "भारत की पारंपरिक गुदड़ी और कांथा कढ़ाई की शिल्प परंपरा से सीधे प्रेरित।",
                    "कपड़ा छांटने वाले, पैटर्न डिज़ाइनर और सिलाई/कढ़ाई कारीगरों के सहकारी समूहों के लिए आदर्श।",
                ],
                "detailed_explanation": "बुटिकों से निकलने वाली हैंडलूम व ब्लॉक-प्रिंट कतरनें अक्सर व्यर्थ चली जाती हैं। इन्हें रंग व मोटाई के अनुसार जोड़कर आकर्षक, टिकाऊ गृह-सज्जा उत्पाद बनाए जा सकते हैं।",
            },
            "materials_required": {
                "points": [
                    "बुटिक से मिली सूती, इकत, हैंडलूम या साफ़ अपहोल्स्ट्री कतरनें (धोने पर सिकुड़न के अनुसार छंटी हुई)",
                    "मज़बूत पिछला आधार कपड़ा (साफ़ पुरानी सूती चादर/पर्दे) और लिफ़ाफ़ा-फ़्लैप (बिना ज़िप वाले)",
                    "मज़बूत धागा और पॉट-होल्डर/मैट की भराई हेतु साफ़ कटी सूती कतरन",
                ],
                "detailed_explanation": "अधिक सिकुड़ने वाले कच्चे रेशम को धुले सूती कपड़े के साथ न सिलें, वरना धुलाई के बाद कुशन का आकार टेढ़ा हो सकता है।",
            },
            "products_services": {
                "points": [
                    "16×16 इंच के एनवेलप-बैक पैचवर्क कुशन कवर (ज़िप टूटने की झंझट से मुक्त!)",
                    "रजाईदार डाइनिंग टेबल रनर, चाय कोस्टर व ऊष्मा-रोधी पॉट होल्डर",
                    "होज़री टी-शर्ट की लचीली कतरनों से गुथे हुए पायदान व गोल आसन",
                ],
                "detailed_explanation": "ओवरलैपिंग एनवेलप-बैक डिज़ाइन से धातु की ज़िप की लागत बचती है और धुलाई आसान रहती है।",
            },
            "skills_required": {
                "points": [
                    "रंग संयोजन, चौकोर पैटर्न कटाई और एक-चौथाई इंच की सटीक सिलाई",
                    "सिलाई मशीन पर सीधी टाँका या पारंपरिक हाथ की कांथा सिलाई",
                    "कपड़े के भार का सही मेल (नाजुक रेशम को खुरदरे पायदान में न लगाना)",
                ],
                "detailed_explanation": "पारदर्शी क्विल्टिंग स्केल से टेढ़ी-मेढ़ी कतरनों से भी तुरंत सटीक चौकोर टुकड़े कट जाते हैं।",
            },
            "tools_equipment": {
                "points": [
                    "कटिंग मैट, पारदर्शी क्विल्टिंग रूलर, ऑटो-लॉक रोटरी कटर (केवल वयस्क उपयोग!) या दर्ज़ी कैंची",
                    "सिलाई मशीन, हाथ की सुई-अंगुश्ताना और चुंबकीय पिन डिश (ज़मीन पर खुली पिन कभी नहीं!)",
                    "गर्म करने वाली भाप प्रेस व ताप-रोधी आयरन बोर्ड",
                ],
                "detailed_explanation": "रोटरी कटर का ब्लेड बहुत तेज़ होता है—प्रत्येक कट के तुरंत बाद लॉक लगाएँ और केवल वयस्क उपयोग रखें।",
            },
            "safe_process": {
                "steps": [
                    "दान में मिले कपड़ों को धोकर इस्त्री करें और धुलाई गुण व मोटाई के आधार पर छांट लें।",
                    "लॉकिंग रूलर व टेम्पलेट से बराबर चौकोर या पट्टी टुकड़े काटें।",
                    "सीधे हिस्से मिलाकर चुंबकीय ट्रे से पिन लगाएँ, समान टाँके सिलें और जोड़ों को समतल प्रेस करें।",
                    "पीछे 4–5 इंच ओवरलैप सूती लिफ़ाफ़ा फ्लैप सिलें, किनारों की पट्टी मोड़ें और छूटी पिन के लिए गहन जाँच करें!",
                    "ठंडे पानी में धुलाई का निर्देश टैग लगाकर सूखी व साफ़ पैकिंग करें।",
                ],
                "detailed_explanation": "अंतिम अनिवार्य सुरक्षा जाँच: तैयार हर कुशन कवर पर चुंबक या हाथ फेरकर सुनिश्चित करें कि अंदर कोई सुई या पिन न छूटी हो!",
            },
            "business_model": {
                "points": [
                    "हस्तशिल्प मेले, होम-डेकोर प्रदर्शनी और टिकाऊ उत्पाद पोर्टल पर सीधी बिक्री",
                    "सहयोगी बुटिक की ही कतरनों से बने पैचवर्क सेटों की सह-बिक्री साझेदारी",
                ],
                "detailed_explanation": "ज़िप-मुक्त एनवेलप बैक होने से मरम्मत की शिकायतें बहुत कम रहती हैं और कारीगरी में शुद्ध मुनाफा बेहतर टिकता है।",
            },
            "estimated_investment": {
                "points": [
                    "यदि सिलाई मशीन उपलब्ध है तो बहुत कम निवेश: क्विल्टिंग रूलर, कटिंग मैट, रोटरी/कैंची व धागा",
                    "बुटिक कतरनें अक्सर संग्रहण समझौते में निःशुल्क या बेहद कम दर पर मिल जाती हैं",
                    "स्थानीय स्तर पर अस्तर कपड़ा, धागा और गृह-सज्जा दुकानों के भाव पहले जाँचें",
                ],
                "detailed_explanation": "शुरुआत में एक जैसे अस्तर कपड़े के साथ 2 या 4 कुशन कवर के मेल खाते सेट बनाकर आकर्षक प्रदर्शन करें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "कुशन कवर + मेल खाते टेबल रनर का पूरा सेट उपहार के रूप में अधिक पसंद किया जाता है",
                    "पैचवर्क जमाने व प्रेस करने में अतिरिक्त समय लगता है—सिलाई घंटे ईमानदारी से कीमत में जोड़ें",
                ],
                "profit_assumptions": [
                    "बैक कपड़ा, धागा रील, इस्त्री बिजली और कारीगर सिलाई घंटे अवश्य गिनें",
                    "बचे हुए बहुत छोटे तिकोने टुकड़ों को पिन-कुशन या पालतू-गद्दी भराई में लगाएँ",
                ],
                "detailed_explanation": "नीचे दिए गए कैलकुलेटर में प्रति बैच कटाई-सिलाई लागत व स्थानीय दरें जाँचें।",
            },
            "potential_customers": {
                "points": [
                    "होम डेकोरेटर, होमस्टे, कैफ़े और इको-रिसॉर्ट",
                    "गृह-प्रवेश व त्योहारों पर हस्तनिर्मित घरेलू वस्त्र लेने वाले खरीदार",
                    "अपने ही अवशेष से बने उत्पाद रखने वाले बुटिक स्टोर",
                ],
                "detailed_explanation": "होमस्टे और हस्तशिल्प कैफ़े रंगीन गुदड़ी रनर व कुशन नियमित लेते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "आमतौर पर जलने या दबने वाली छोटी फ़ैशन कतरनों का शून्य-अपशिष्ट उपयोग",
                    "सिंथेटिक फ़ोम गद्दियों की जगह सांस लेने योग्य प्राकृतिक सूती क्विल्टिंग",
                    "पारंपरिक भारतीय हस्तशिल्प कौशल का संरक्षण",
                ],
                "detailed_explanation": "रंगीन कतरनों के पुन: उपयोग से लैंडफिल में सिंथेटिक व डाई रिसाव कम होता है।",
            },
            "faqs": [
                {
                    "q": "लचीले टी-शर्ट कपड़े को कड़क सूती चौकोर टुकड़ों के साथ क्यों न सिलें?",
                    "a": "लचीला होज़री कपड़ा खिंचने से सिलाई टेढ़ी पड़ती है। होज़री से गुथे पायदान बनाएँ और बुने सूती कपड़ों से समतल कुशन पैनल।",
                },
                {
                    "q": "क्या बिना ज़िप के कुशन कवर सुरक्षित टिकते हैं?",
                    "a": "हाँ! पीछे 4–5 इंच का गहरा ओवरलैप फ्लैप तकिए को भीतर मज़बूती से थामे रखता है और ज़िप टूटने का डर नहीं रहता।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "कठोर पिन/सुई जांच: हर तैयार उत्पाद को चुंबक व हाथ से जांचें ताकि कोई नुकीली पिन ग्राहकों तक न पहुँचे",
                    "रोटरी कटर लॉक व गर्म इस्त्री का उपयोग केवल वयस्क पर्यवेक्षण में करें",
                    "सिलाई मशीन मोटर में धागों व रुई के रेशों का जमाव रोज़ साफ़ करें",
                    "कारीगर कार्ड, MSME उद्यम और हस्तशिल्प मेला पंजीकरण स्थानीय कार्यालय से जाँचें",
                ],
                "regulatory_notes": "पारंपरिक कटाव-सिलाई शिल्प MSME व वस्त्र मंत्रालय की कारीगर सशक्तिकरण पहलों से सहज मेल खाता है।",
                "detailed_explanation": "धुली हुई कतरनों को धूल-मुक्त बंद डिब्बों में सहेजकर रखें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 15. PLASTIC WASTE: Container Reuse (Safe Non-Food Only)
    # ------------------------------------------------------------------
    {
        "id": "clean-container-reuse",
        "category": "plastic-waste",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-plastic-containers.svg",
            "Diagram illustrating non-toxic clean HDPE buckets repurposed safely into drilled balcony garden planters without heat melting.",
            "गर्म करके पिघलाए बिना साफ़ HDPE बाल्टियों में जल-निकासी छेद बनाकर बालकनी गमले व भंडारण डिब्बे बनाने का सुरक्षित आरेख।",
            "Mechanical cold upcycling ONLY—never burn, melt, or store food inside unknown chemical drums.",
            "केवल ठंडा यांत्रिक पुनः उपयोग—प्लास्टिक को कभी जलाएँ/पिघलाएँ नहीं और रसायन ड्रम में भोजन न रखें।",
        ),
        "supporting_images": [
            _img(
                "cat-plastic-waste.svg",
                "Safe plastic waste rules avoiding toxic heating and open burning.",
                "प्लास्टिक को जलाने व पिघलाने से बचाने के सुरक्षित नियम।",
                "Reserve container reuse strictly for non-edible gardening, tools, or dry hardware storage.",
                "पुरानी बाल्टियों का पुनः उपयोग केवल गैर-खाद्य गमलों या हार्डवेयर भंडारण तक ही सीमित रखें।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["plastic_planter_jute"],
            CURATED_YOUTUBE_VIDEOS["plastic_bucket_planter"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_pwm"],
            OFFICIAL_REFS["cpcb_swm"],
        ],
        "en": {
            "title": "Safe Non-Food Container Reuse & Upcycled Garden Planters",
            "short_description": "Clean and repurpose sound household food-grade HDPE paint-free buckets, sturdy water cans, and rigid tubs strictly for non-food nursery grow planters, workshop organizers, and compost caddies safely.",
            "overview": {
                "summary_points": [
                    "Extends sturdy rigid container utility cleanly BEFORE energy-consuming grinding or recycling.",
                    "Strictly cold/hand-drill mechanical work—ZERO heat bending, open flame smoothing, PVC heating, or plastic melting!",
                    "Excludes chemical/pesticide/paint/acid containers completely to guard human and plant health.",
                ],
                "detailed_explanation": "Thick rigid HDPE (#2) and PP (#5) tubs (from harmless kitchen yogurt tubs, food-grade bulk curd/oil pails, or clean bottled water cans) last for years outdoors once washed clean and equipped cleanly with drainage holes for balcony vegetable gardening.",
            },
            "materials_required": {
                "points": [
                    "ONLY intact containers that originally held clean food/water/mild detergent (strictly NO pesticide, paint, solvent, or automotive oil jugs!)",
                    "Clean water, mild soap, jute/bamboo outer decorative wrap or non-toxic acrylic weather paint if beautifying exteriors",
                    "Zero thermal guns, zero chemical glue fumes, and zero brittle cracked sun-flaking thin bottles",
                ],
                "detailed_explanation": "Single-use thin PET bottles turn brittle quickly in harsh sun (shedding microplastics)—stick strictly to thick sturdy HDPE/PP buckets and rigid tubs for outdoor garden planters.",
            },
            "products_services": {
                "points": [
                    "Self-watering wicking balcony planters & herb containers (pre-drilled cleanly for root aeration)",
                    "Vented indoor kitchen-waste segregation counter caddies cleanly labeled 'Wet / Dry'",
                    "Sturdy garage/hardware screw & tool organizers cut cleanly from rigid HDPE jugs",
                ],
                "detailed_explanation": "Pair drilled planters neatly with an organic potting soil bag from local composters for instant balcony garden kits!",
            },
            "skills_required": {
                "points": [
                    "Identifying safe vs hazardous previous container contents cleanly (reading labels first!)",
                    "Careful low-speed hand drilling/trimming and fine sandpaper edge smoothing",
                    "Cold-water sanitation without damaging rigid walls",
                ],
                "detailed_explanation": "Never rush drilling rigid plastic with excessive bit speed (which melts fumes)—drill cleanly with steady slow pressure in ventilated open shade.",
            },
            "tools_equipment": {
                "points": [
                    "Cordless low-speed drill with clean hole-saw bit, heavy utility snips (adult use ONLY!)",
                    "Deburring tool / fine sandpaper for smoothing any cut rims cleanly, scrub brushes",
                    "Safety goggles, work gloves, dust mask when sanding plastic edges outdoors",
                ],
                "detailed_explanation": "Require eye protection and strictly adult-operated cutting/drilling tools; sweep plastic drill shavings carefully into dry recycler bags (never wash micro-shavings down floor drains!).",
            },
            "safe_process": {
                "steps": [
                    "Strictly verify original container labels: accept ONLY harmless food, water, or mild soap pails; reject EVERY chemical, pesticide, solvent, bleach, or oil container immediately.",
                    "Wash thoroughly with mild biodegradable soap using cold/warm water cleanly.",
                    "Under adult supervision outdoors wearing goggles and masks, drill drainage holes slowly without overheating plastic; catch all plastic drill shavings on a floor cloth!",
                    "Smooth any cut rims with fine sandpaper cleanly (dispose sanding dust with solid dry recyclables—never wash down drains!) and decorate exterior cleanly if desired.",
                    "Label repurposed containers clearly 'Non-Food Utility / Garden Planter Use Only'.",
                ],
                "detailed_explanation": "Never sell single-use reused plastic tubs back for food/drinking water storage—reused plastics absorb flavors/microbes easily across scratches.",
            },
            "business_model": {
                "points": [
                    "Local weekend balcony-garden stalls pairing drilled grow-buckets with screened leaf-mold soil & vegetable saplings",
                    "Neighborhood RWA waste-segregation bin supply (clearly labeled color-coded domestic caddies)",
                ],
                "detailed_explanation": "Value multiplies cleanly when combining container reuse with local organic potting soil & herb seeds.",
            },
            "estimated_investment": {
                "points": [
                    "Very low setup: hand drill, hole-saw bit, wash tubs, sandpaper, scrub brushes, and soil starter kits",
                    "Verify container washing time, drill bit wear, exterior jute/paint materials, and neighborhood planter prices locally",
                ],
                "detailed_explanation": "Test local apartment interest cleanly through a sample balcony kit first.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Finished ready-to-plant garden containers (with soil + drainage) appeal far better than empty bare buckets",
                    "Keep wash water consumption moderate cleanly by rinsing multiple clean buckets efficiently",
                ],
                "profit_assumptions": [
                    "Account cleanly for wash labor, exterior twine/decor, and scrap shaving cleanup",
                    "Keep container hauling local because stacked empty pails take vehicle volume",
                ],
                "detailed_explanation": "Model actual container, hole-saw/decor, potting blend, and delivery costs inside the calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Urban terrace and balcony vegetable growers",
                    "School eco-clubs setting up low-cost kitchen gardens",
                    "Housing societies equipping maids/households cleanly with sturdy labeled dry-wet caddies",
                ],
                "detailed_explanation": "Growers appreciate deep 10–20 L food-grade HDPE pails for tomatoes, brinjal, and chillies.",
            },
            "environmental_benefits": {
                "points": [
                    "Directly extends durable HDPE tub lifespan for extra years",
                    "Replaces buying brand-new virgin plastic nursery pots",
                    "Encourages urban food growing & decentralized wet waste awareness cleanly",
                ],
                "detailed_explanation": "Zero heating keeps energy demand near zero and stops micro-emissions.",
            },
            "faqs": [
                {
                    "q": "Can empty agro-chemical, toilet cleaner, or engine oil cans be turned into vegetable grow pots?",
                    "a": "NEVER. Residual pesticide, heavy metal, or solvent traces cling inside plastic walls and contaminate edible herbs/soil or harm handlers. Reject every hazardous container strictly.",
                },
                {
                    "q": "Why catch plastic drill shavings on a floor sheet?",
                    "a": "Drilling creates plastic curl shavings that become instant microplastics if washed into street drains. Sweep every bit cleanly into a bag for CPCB-registered dry recyclers.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "ZERO melting, burning, heat-gun smoothing, or PVC cutting with heated wires anywhere at home",
                    "Reject ALL hazardous chemical, pesticide, medicine, or automotive-fluid containers strictly",
                    "Wear goggles & N95 masks outdoors under adult supervision when drilling/sanding; catch ALL plastic shavings cleanly",
                    "Label items strictly 'Non-Food Use Only'—never market reused plastic tubs for edible storage",
                ],
                "regulatory_notes": "Follows Indian SWM & PWM safety rules keeping plastics unburned and capturing microplastic drill debris responsibly.",
                "detailed_explanation": "Do not sell sun-damaged cracked brittle pots that shatter or shed flakes onto soil.",
            },
        },
        "hi": {
            "title": "सुरक्षित गैर-खाद्य कंटेनर पुनः उपयोग और बालकनी गमले",
            "short_description": "केवल साफ़ खाद्य-ग्रेड पुरानी HDPE बाल्टियों व मज़बूत डिब्बों को बिना जलाए या पिघलाए सावधानी से छत-बागवानी के गमलों, टूल्स डिब्बों और कचरा-पृथक्करण बिन में बदलें।",
            "overview": {
                "summary_points": [
                    "मज़बूत HDPE/PP बाल्टियों को बिना पिघलाए सीधे उपयोगी गमलों व भंडारण डिब्बों में बदलता है।",
                    "सख़्त नियम: घर पर प्लास्टिक को गर्म करके पिघलाना, काटना या जलाना पूर्णतः वर्जित है।",
                    "केवल पहले से हानिरहित सामग्री वाले साफ़ डिब्बे ही उपयोग करें—रसायन/कीटनाशक डिब्बे कभी नहीं।",
                ],
                "detailed_explanation": "दही, घी या शुद्ध पानी के बड़े साफ़ HDPE (#2) डिब्बे बालकनी में सब्ज़ियाँ उगाने वाले गमलों के रूप में कई वर्षों तक काम आ सकते हैं।",
            },
            "materials_required": {
                "points": [
                    "केवल पहले खाद्य या सादे पानी में उपयोग हुई साफ़ बाल्टियाँ (कीटनाशक, पेंट, तेज़ाब या मोबिल ऑयल डिब्बे कभी नहीं!)",
                    "हल्का साबुन, जूट रस्सी या बाहरी सजावट हेतु गैर-विषैला रंग",
                    "कोई हीट-गन, मोमबत्ती या तार गर्म करके छेद करने की तकनीक नहीं",
                ],
                "detailed_explanation": "पतली धूप-जली पानी की बोतलें धूप में टूटकर माइक्रोप्लास्टिक छोड़ती हैं—केवल मोटे मज़बूत डिब्बे ही चुनें।",
            },
            "products_services": {
                "points": [
                    "जल-निकासी छेद वाले छत व बालकनी सब्ज़ी गमले",
                    "घरों के लिए 'गीला / सूखा कचरा' लेबल वाले स्वच्छ बिन",
                    "हार्डवेयर व टूल्स रखने के मज़बूत कंटेनर",
                ],
                "detailed_explanation": "गमले के साथ स्थानीय कम्पोस्ट खाद व बीज किट देने पर शहरी खरीदारों को तुरंत समाधान मिलता है।",
            },
            "skills_required": {
                "points": [
                    "पुराने लेबल पढ़कर सुरक्षित बनाम खतरनाक डिब्बों की पहचान करना",
                    "हैंड ड्रिल को कम गति से बिना प्लास्टिक गर्म किए चलाना",
                    "कटे हुए किनारों को सैंडपेपर से चिकना करना",
                ],
                "detailed_explanation": "तेज़ गति से ड्रिल चलाने पर प्लास्टिक पिघलकर धुआँ दे सकता है—हमेशा धीमी ड्रिल गति और खुली हवा चुनें।",
            },
            "tools_equipment": {
                "points": [
                    "कम गति वाला हैंड ड्रिल (होल-सॉ बिट सहित) व भारी स्निप्स (केवल वयस्क उपयोग)",
                    "किनारे चिकने करने हेतु बारीक सैंडपेपर व धोने के ब्रश",
                    "सुरक्षा चश्मा, दस्ताने और बाहर कटाई के समय डस्ट मास्क",
                ],
                "detailed_explanation": "ड्रिलिंग से निकलने वाला प्लास्टिक बुरादा हमेशा नीचे चादर बिछाकर समेटें—इसे नाली में कभी न बहाएँ!",
            },
            "safe_process": {
                "steps": [
                    "पुराने कंटेनर का मूल लेबल जाँचें: केवल साफ़ खाद्य/जल बाल्टियाँ रखें; सभी रसायन/तेल डिब्बे तुरंत अलग हटाएँ।",
                    "हल्के साबुन व ठंडे पानी से अच्छी तरह धोकर सुखाएँ।",
                    "बाहर हवादार जगह चश्मा पहनकर वयस्क देखरेख में धीमे ड्रिल से जल-निकासी छेद करें और सारा प्लास्टिक बुरादा चादर पर समेटें।",
                    "किनारों को सैंडपेपर से समतल करें (बुरादा सूखे प्लास्टिक पुनर्चक्रण बैग में डालें) और सजाएँ।",
                    "डिब्बों पर स्पष्ट लिखें: 'केवल पौध गमले व गैर-खाद्य उपयोग हेतु'।",
                ],
                "detailed_explanation": "खरोंच लगे पुराने रीसायकल्ड डिब्बों को दोबारा भोजन या पीने के पानी के भंडारण के लिए कभी न बेचें।",
            },
            "business_model": {
                "points": [
                    "वीकेंड बागवानी स्टॉल जहाँ तैयार गमले के साथ मिट्टी व पौध सेट मिलता हो",
                    "कॉलोनियों में स्रोत-पृथक्करण हेतु गीला/सूखा बिन आपूर्ति",
                ],
                "detailed_explanation": "खाद व पौध के साथ जोड़कर बेचने से खाली बाल्टी की तुलना में अधिक उपयोगिता मिलती है।",
            },
            "estimated_investment": {
                "points": [
                    "बहुत कम लागत: हैंड ड्रिल, सैंडपेपर, ब्रश व लेबल सामग्री",
                    "कीमत स्थानीय धुलाई खर्च, जूट/सजावट और नज़दीकी नर्सरी बाजार पर निर्भर करती है",
                ],
                "detailed_explanation": "बड़े स्तर से पहले अपनी कॉलोनी में 10 तैयार गमला किट से मांग जाँचें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "मिट्टी व जल-निकासी तैयार गमले ग्राहक समय बचाते हैं और बेहतर पसंद किए जाते हैं",
                ],
                "profit_assumptions": [
                    "धुलाई, बिट घिसाव, सजावटी रस्सी और कचरा बुरादा निस्तारण का हिसाब रखें",
                ],
                "detailed_explanation": "नीचे दिए कैलकुलेटर में वास्तविक सामग्री और परिवहन खर्च डालकर गणना देखें।",
            },
            "potential_customers": {
                "points": [
                    "शहरी बालकनी व छत बागवानी करने वाले परिवार",
                    "स्कूल इको-क्लब बगीचे",
                    "आवासीय सोसाइटियाँ (गीला-सूखा बिन सेट)",
                ],
                "detailed_explanation": "गहरे 10–20 लीटर के डिब्बे टमाटर, बैंगन व मिर्च उगाने के लिए बहुत उपयोगी होते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "मज़बूत HDPE डिब्बों की उपयोग अवधि वर्षों बढ़ाती है",
                    "नए प्लास्टिक गमले बनाने की खपत कम होती है",
                    "घर पर सब्ज़ी उगाने व कचरा पृथक्करण को प्रोत्साहन मिलता है",
                ],
                "detailed_explanation": "बिना गर्म किए ठंडे उपयोग से कोई धुआँ या विषाक्त उत्सर्जन नहीं होता।",
            },
            "faqs": [
                {
                    "q": "क्या कीटनाशक या पेंट के डिब्बों में सब्ज़ियाँ उगा सकते हैं?",
                    "a": "बिल्कुल नहीं। ऐसे डिब्बों की दीवारों में विषैले रसायन चिपके रहते हैं जो मिट्टी और सब्ज़ियों को दूषित कर सकते हैं।",
                },
                {
                    "q": "ड्रिलिंग का प्लास्टिक बुरादा क्यों समेटना चाहिए?",
                    "a": "यदि यह बुरादा नाली में बहेगा तो सीधा माइक्रोप्लास्टिक प्रदूषण बनेगा। इसे समेटकर अधिकृत प्लास्टिक रीसाइक्लिंग बैग में ही दें।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "घर पर प्लास्टिक को गर्म सरिये, आग या हीट-गन से कभी न पिघलाएँ या जलाएँ",
                    "रसायन, कीटनाशक, दवा या मोबिल ऑयल डिब्बे पूरी तरह वर्जित रखें",
                    "बाहर चश्मा व मास्क पहनकर वयस्क निगरानी में ड्रिल करें और बुरादा नाली में न जाने दें",
                    "गैर-खाद्य उपयोग की स्पष्ट घोषणा रखें",
                ],
                "regulatory_notes": "भारतीय PWM व SWM सुरक्षा दिशानिर्देशों के अनुरूप बिना जलाए ठंडा यांत्रिक पुनः उपयोग।",
                "detailed_explanation": "धूप से चटक चुके भंगुर प्लास्टिक को काम में न लें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 16. PLASTIC WASTE: Collection and Sorting
    # ------------------------------------------------------------------
    {
        "id": "plastic-collection-sorting",
        "category": "plastic-waste",
        "difficulty": "intermediate",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-plastic-sorting.svg",
            "Diagram illustrating clean dry plastic sorting by resin identification codes PET #1, HDPE #2, and PP #5 cleanly without burning.",
            "प्लास्टिक को बिना जलाए रेज़िन कोड PET #1, HDPE #2 व PP #5 अनुसार अलग-अलग श्रेणी में छांटने का चित्र।",
            "Clean dry polymer grading eliminates food taint and maximizes recycling recovery rates.",
            "साफ़ व सूखी पॉलिमर छंटाई से भोजन संदूषण दूर रहता है और रीसाइक्लिंग मूल्य बढ़ता है।",
        ),
        "supporting_images": [
            _img(
                "cat-plastic-waste.svg",
                "Plastic grading and CPCB-aligned material recovery pathway.",
                "CPCB मानकों के अनुरूप प्लास्टिक छंटाई व रिकवरी मार्ग।",
                "Never burn rejected multi-layer wrappers or non-recyclable plastics cleanly route them onward.",
                "बचे हुए अन-रीसायकल रैपर को कभी जलाएँ नहीं—अधिकृत निस्तारण धारा में ही भेजें।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["plastic_mrf"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_pwm"],
            OFFICIAL_REFS["cpcb_swm"],
        ],
        "en": {
            "title": "Clean Dry-Plastic Collection & Polymer Sorting Hub",
            "short_description": "Operate a clean neighborhood aggregation service collecting rinsed household packaging and sorting plastics precisely by polymer resin code (#1 PET, #2 HDPE, #5 PP) for authorized recycling channels cleanly.",
            "overview": {
                "summary_points": [
                    "Improves clean recovery economics drastically by sorting dry residential plastics cleanly BEFORE mixed compaction.",
                    "Avoids hazardous backyard washing wastewater or DIY grinding/extrusion emissions cleanly.",
                    "Builds reliable clean scrap feeds compatible with India's Material Recovery Facility (MRF) model.",
                ],
                "detailed_explanation": "Mixed contaminated waste plastics lose almost all recyclability because organic smears breed odor and different plastic polymers (#1 PET vs #3 PVC vs #5 PP) cannot melt together cleanly. Clean community drop-off and sorting tables create dignified work and pure feedstock.",
            },
            "materials_required": {
                "points": [
                    "Dry, pre-rinsed household plastics collected from apartments, hostels, and offices",
                    "Categorized grades: #1 PET bottles (clear vs green/brown), #2 HDPE bottles/caps, #5 PP containers, clean #4 LDPE films",
                    "Zero biomedical syringes, chemical drums, or wet food-soaked mixed garbage",
                ],
                "detailed_explanation": "Require contributing apartments to rinse bottles lightly at home first so no dirty soapy effluent needs disposal at sorting hubs.",
            },
            "products_services": {
                "points": [
                    "Color-separated clear PET bottle bales/sacks free of PVC shrink labels and caps",
                    "Grade-sorted HDPE (#2) and PP (#5) rigid dry plastic lots",
                    "Scheduled clean dry-waste collection services for bulk campuses & cafés",
                ],
                "detailed_explanation": "Removing mismatched bottle caps and PVC sleeve wrappers separates distinct resins so recyclers accept clean batches cleanly.",
            },
            "skills_required": {
                "points": [
                    "Accurate polymer code identification (#1 through #7 + snap/stretch/crinkle check where unlabeled)",
                    "Safe sorting table hygiene, sharp edge hazard vigilance, and clean dry sack inventory",
                    "Fair weighing transparency and compliance logging for neighborhood drives",
                ],
                "detailed_explanation": "Visual guides above sorting tables help workers spot trace PVC (#3) sleeves cleanly so PET batches stay uncontaminated.",
            },
            "tools_equipment": {
                "points": [
                    "Raised ergonomic waist-high sorting tables (never sit sorting inside wet ground heaps!)",
                    "Labeled jumbo sacks/bins per polymer grade (#1 PET Clear, #1 Colored, #2 HDPE, #5 PP, Films)",
                    "Platform digital weighing scale, heavy canvas puncture-resistant gloves, aprons, N95 masks, and enclosed dry shed",
                ],
                "detailed_explanation": "Ergonomic waist-height sorting tables paired with thick puncture-resistant gloves cut hidden shard/needle cuts drastically.",
            },
            "safe_process": {
                "steps": [
                    "Educate partner buildings clearly to keep wet food, medical sharps, diapers, and batteries completely separate from dry plastics.",
                    "Receive dry sacks onto covered concrete pads away from rain/runoff.",
                    "Workers wearing thick gloves, boots, and masks empty small loads onto raised sorting tables carefully.",
                    "Separate PET #1 (remove mismatched PP caps & check for non-PET sleeves), HDPE #2, PP #5, and clean dry films; isolate stray aluminum/metal cans separately.",
                    "Store sorted jumbo sacks undercover with fire aisle spacing and hand over to CPCB-authorized recyclers/MRFs.",
                ],
                "detailed_explanation": "Strictly FORBID smoking, welding sparks, or open waste burning of residual dirty film scraps anywhere near plastic storage bays.",
            },
            "business_model": {
                "points": [
                    "Hybrid RWA/institutional clean-collection retainer + resale of pure sorted polymer grades to authorized aggregators/MRFs",
                    "Community drop-off buyback kiosks linking clean resident points cleanly",
                ],
                "detailed_explanation": "Uncontaminated resin-sorted PET/HDPE brings visibly steadier buyer acceptance than dirty mixed scrap.",
            },
            "estimated_investment": {
                "points": [
                    "Low–Medium capital: covered weatherproof dry storage shed, raised sorting tables, jumbo woven sacks, weighing scale, PPE, and tricycle/van transport",
                    "Inspect exact local MRF/registered recycler scrap purchase grades and shed rental rates carefully",
                ],
                "detailed_explanation": "Start with 1 cooperative society contract + covered corner shed before leasing larger commercial warehouses.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Margins depend tightly on purity (low moisture/dirt%), volume density, and distance to authorized buyers",
                    "Unlabelled low-grade dirty film plastics have thin/negative value unless supported by collection fees",
                ],
                "profit_assumptions": [
                    "Include dry sorting labor, reject residue disposal fee to local municipal MRFs, PPE replacement, and pickup fuel",
                    "Never count on speculative high commodity spikes—budget on conservative verified buyer quotes",
                ],
                "detailed_explanation": "Input your local vehicle/shed expenses, labor batch costs, and real sorted-kg buyer quotes into the calculator below.",
            },
            "potential_customers": {
                "points": [
                    "CPCB-registered plastic recyclers & municipal Material Recovery Facilities (MRFs)",
                    "Bulk Waste Generators (housing societies, college hostels, offices) needing compliant dry-waste recovery",
                ],
                "detailed_explanation": "Documented monthly diversion reports (kg recovered per apartment) help housing societies fulfill SWM compliance rules.",
            },
            "environmental_benefits": {
                "points": [
                    "Keeps lightweight PET/films out of urban drains, farmland soil, and waterways",
                    "Stops toxic open garbage-pile fires across empty city plots",
                    "Improves domestic mechanical recycling purity saving virgin petroleum feedstock",
                ],
                "detailed_explanation": "Recognizes and upgrades clean working dignity for informal waste collectors.",
            },
            "faqs": [
                {
                    "q": "Why must stray mixed wrappers and non-recyclables NOT be burned behind the shed?",
                    "a": "Burning plastic film releases cancer-linked dioxins, furans, and acid smoke—creating severe fire risks and violating CPCB environmental bans. Route genuine rejects cleanly via municipal residual channels or authorized EPR cement co-processing.",
                },
                {
                    "q": "Should a collection point shred or melt plastics into pellets?",
                    "a": "Avoid DIY backyard heating/pelletizing altogether—plastic extrusion fumes and wastewater require regulated industrial scrubbers and SPCB consent.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Absolute zero open burning, melting, or washing chemical sludge into public drains",
                    "Enforce mandatory thick puncture-resistant gloves, closed shoes, masks, tetanus protection, and first-aid kits at raised sorting tables",
                    "Install ABC fire extinguishers and strict 'No Smoking / No Open Flame' storage rules",
                    "Verify municipal authorization, CPCB Plastic Waste Management Rules registration if acting as a registered aggregator/PWP, and adult-only labor",
                ],
                "regulatory_notes": "Consult pwm.cpcb.gov.in and your local ULB/Municipal Commissioner for official dry-waste MRF/aggregator alignment.",
                "detailed_explanation": "Check local fire NOC requirements when storing high volumes of baled plastics.",
            },
        },
        "hi": {
            "title": "साफ़ सूखा प्लास्टिक संग्रहण व पॉलिमर ग्रेड छंटाई केंद्र",
            "short_description": "कॉलोनियों व संस्थानों से खंगाला गया सूखा प्लास्टिक एकत्र कर रेज़िन कोड (#1 PET, #2 HDPE, #5 PP) अनुसार अलग ग्रेड बनाएँ और बिना जलाए अधिकृत रीसाइक्लिंग इकाइयों को सौंपें।",
            "overview": {
                "summary_points": [
                    "मिश्रित कचरे में मिलने से पहले ही साफ़ प्लास्टिक को छांटकर पुनर्चक्रण मूल्य व शुद्धता बढ़ाता है।",
                    "घरेलू स्तर पर प्लास्टिक धुलाई गंदगी या पिघलाने के धुएँ के बिना सुरक्षित सूखा संग्रहण मॉडल।",
                    "भारत के मटेरियल रिकवरी सुविधा (MRF) और स्वच्छ भारत ढाँचे के अनुरूप कार्यप्रणाली।",
                ],
                "detailed_explanation": "जब प्लास्टिक खाने के अवशेषों में मिल जाता है या अलग-अलग पॉलिमर आपस में घुलते हैं तो पुनर्चक्रण कठिन हो जाता है। ऊँची मेज़ों पर साफ़ छंटाई सुरक्षित कार्य देती है।",
            },
            "materials_required": {
                "points": [
                    "अपार्टमेंट, हॉस्टल और दफ़्तरों से सूखा व हल्का खंगाला गया घरेलू प्लास्टिक",
                    "स्पष्ट श्रेणी: #1 PET बोतलें, #2 HDPE बोतल/ढक्कन, #5 PP डिब्बे, साफ़ #4 LDPE पन्नी",
                    "कोई जैव-चिकित्सा सुई, रसायन ड्रम या गीला सड़ा कचरा नहीं",
                ],
                "detailed_explanation": "सदस्य घरों से पहले से साफ़-सूखा प्लास्टिक लाने का आग्रह करने से केंद्र पर गंदा पानी नहीं निकलता।",
            },
            "products_services": {
                "points": [
                    "रंग व ढक्कन रहित अलग साफ़ PET बोतल बंडल",
                    "ग्रेड किए गए साफ़ #2 HDPE व #5 PP सामग्री लॉट",
                    "बड़ी सोसाइटियों व परिसरों हेतु नियमित सूखा-कचरा संग्रहण सेवा",
                ],
                "detailed_explanation": "बोतल के अलग ढक्कन व PVC आवरण हटाने से रीसाइक्लर शुद्ध बैच स्वीकार करते हैं।",
            },
            "skills_required": {
                "points": [
                    "रेज़िन पहचान संख्या (#1 से #7) की सटीक समझ",
                    "सफाई मेज़ पर सुरक्षित छंटाई व नुकीले कचरे से बचाव सावधानी",
                    "निष्पक्ष भार रिकॉर्ड और सामुदायिक संवाद",
                ],
                "detailed_explanation": "मेज़ों के पास चित्र सहित कोड चार्ट लगाने से छंटाई की गलतियाँ कम होती हैं।",
            },
            "tools_equipment": {
                "points": [
                    "कमर-ऊँचाई वाली समतल छंटाई मेज़ (गंदे ढेर में बैठकर न छांटें)",
                    "हर पॉलिमर कोड के बड़े बोरे/बिन (#1 PET, #2 HDPE, #5 PP आदि)",
                    "डिजिटल तौल काँटा, मोटे सुरक्षा दस्ताने, जूते, मास्क और छायादार सूखा गोदाम",
                ],
                "detailed_explanation": "ऊँची मेज़ और मोटे दस्ताने छुपी हुई सुइयों या टूटे कांच से होने वाली चोटों से बचाते हैं।",
            },
            "safe_process": {
                "steps": [
                    "सदस्य सोसाइटियों को गीला भोजन, सैनिटरी, दवा व बैटरी को सूखे प्लास्टिक से बिल्कुल अलग रखने का प्रशिक्षण दें।",
                    "सूखे बोरे बारिश से दूर पक्के शेड के भीतर उतारें।",
                    "दस्ताने, जूते व मास्क पहनकर मेज़ पर छोटे बैच फैलाकर छंटाई करें।",
                    "PET, HDPE, PP और साफ़ पन्नी को अलग बोरों में भरें तथा भूले हुए एल्यूमीनियम डिब्बे अलग करें।",
                    "बोरों के बीच अग्नि सुरक्षा रास्ता रखकर सुरक्षित भरें और CPCB-अधिकृत केंद्र/MRF को सौंपें।",
                ],
                "detailed_explanation": "भंडारण स्थान के पास धूम्रपान, वेल्डिंग चिंगारी या बची पन्नी जलाना सख़्त वर्जित रखें।",
            },
            "business_model": {
                "points": [
                    "सोसाइटी संग्रहण सेवा शुल्क + छंटे हुए साफ़ पॉलिमर ग्रेड की अधिकृत बिक्री",
                    "सामुदायिक रीसाइक्लिंग ड्रॉप-ऑफ़ केंद्र संचालन",
                ],
                "detailed_explanation": "साफ़ छंटे हुए PET/HDPE की मांग मिश्रित गंदे प्लास्टिक की तुलना में हमेशा अधिक स्थिर रहती है।",
            },
            "estimated_investment": {
                "points": [
                    "कम से मध्यम पूंजी: किराया/साझा सूखा शेड, छंटाई मेज़, बोरे, काँटा, PPE और ढुलाई वाहन",
                    "अपने इलाके के MRF/अधिकृत पुनर्चक्रक की ताज़ा खरीद दरें व शेड किराया पहले जांचें",
                ],
                "detailed_explanation": "पहले एक बड़ी सोसाइटी से पायलट समझौता कर संचालन अनुभव लें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "आय सूखे माल की शुद्धता, कम नमी और परिवहन दूरी पर निर्भर करती है",
                    "अन-रीसायकल अवशेष निस्तारण और PPE खर्च भी लागत में जोड़े जाने चाहिए",
                ],
                "profit_assumptions": [
                    "छंटाई श्रम, गोदाम किराया, वाहन ईंधन और शेष कचरे का नगर निपटान खर्च गिनें",
                ],
                "detailed_explanation": "कैलकुलेटर में वास्तविक किराया, श्रम व स्थानीय स्क्रैप खरीद दरें भरकर अनुमान निकालें।",
            },
            "potential_customers": {
                "points": [
                    "CPCB-पंजीकृत प्लास्टिक पुनर्चक्रक और नगर MRF",
                    "कचरा नियम अनुपालन चाहने वाली बड़ी कॉलोनियाँ, स्कूल व कार्यालय",
                ],
                "detailed_explanation": "हर महीने कितने किलोग्राम प्लास्टिक बचाया गया इसकी रिपोर्ट देने से संस्थानों का भरोसा बढ़ता है।",
            },
            "environmental_benefits": {
                "points": [
                    "नालों, खेतों व नदियों में प्लास्टिक जमा होने से रोकता है",
                    "खाली प्लॉटों में प्लास्टिक जलाने से निकलने वाले ज़हरीले धुएँ को बंद करता है",
                    "नए कच्चे तेल आधारित प्लास्टिक उत्पादन को कम करता है",
                ],
                "detailed_explanation": "अनौपचारिक संग्रहण कर्मियों को सुरक्षित व सम्मानजनक कार्य वातावरण मिलता है।",
            },
            "faqs": [
                {
                    "q": "क्या बची हुई गंदी पन्नी या रैपर गोदाम के पीछे जला सकते हैं?",
                    "a": "बिल्कुल नहीं। प्लास्टिक जलाने से घातक डायोक्सिन व विषैला धुआँ निकलता है और यह कानूनन दंडनीय है। उन्हें नगर निगम के अधिकृत निपटान में ही भेजें।",
                },
                {
                    "q": "क्या संग्रहण केंद्र पर प्लास्टिक दाना (पेलट) बनाना ठीक है?",
                    "a": "घरेलू/अनियंत्रित दाना गलाने से बचें—उसमें प्रदूषण नियंत्रण उपकरण और SPCB लाइसेंस अनिवार्य होते हैं।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "खुले में प्लास्टिक जलाना, पिघलाना या गंदा पानी नालियों में बहाना पूर्णतः वर्जित",
                    "मेज़ पर अनिवार्य मोटे दस्ताने, बंद जूते, मास्क, टेटनस टीकाकरण व प्राथमिक उपचार बॉक्स रखें",
                    "अग्निशामक यंत्र (ABC) और 'धूम्रपान निषेध' सुरक्षा पालन अनिवार्य",
                    "नगर निकाय अनुमति, pwm.cpcb.gov.in नियम तथा केवल वयस्क कर्मियों के साथ कार्य सुनिश्चित करें",
                ],
                "regulatory_notes": "ULB/नगर निगम और CPCB PWM नियमों के अंतर्गत साफ़ सूखा संग्रहण केंद्र संचालन।",
                "detailed_explanation": "बोरों के ढेर बिजली के तारों से दूर और अग्निशमन मार्ग खुला रखकर लगाएँ।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 17. PLASTIC WASTE: Supplying Authorized Recyclers
    # ------------------------------------------------------------------
    {
        "id": "supplying-authorized-plastic-recyclers",
        "category": "plastic-waste",
        "difficulty": "intermediate",
        "investment": "medium",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-authorized-plastic-supply.svg",
            "Diagram illustrating sorted dry plastic compressed into dense bales and shipped via manifest strictly to CPCB-registered Plastic Waste Processors.",
            "छंटे हुए सूखे प्लास्टिक को बेलर से गट्ठर बनाकर दस्तावेज़ सहित केवल CPCB-पंजीकृत प्रसंस्करण संयंत्रों तक भेजने का चित्र।",
            "Compact baling cuts truck trips dramatically while EPR manifests verify compliant recycling.",
            "गट्ठर (Baling) बनाने से ट्रक फेरे कम होते हैं और EPR दस्तावेज़ वैध रीसाइक्लिंग प्रमाणित करते हैं।",
        ),
        "supporting_images": [
            _img(
                "cat-plastic-waste.svg",
                "Compliant plastic aggregation to licensed recycling plants.",
                "अधिकृत रीसाइक्लिंग संयंत्रों हेतु प्लास्टिक एकत्रीकरण।",
                "Verify every downstream recycler's active CPCB / SPCB registration before contracting.",
                "अनुबंध करने से पहले प्रत्येक खरीदार संयंत्र का सक्रिय CPCB/SPCB पंजीकरण अवश्य सत्यापित करें।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["plastic_mrf"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_pwm"],
            OFFICIAL_REFS["cpcb_main"],
        ],
        "en": {
            "title": "Baling & Supplying Sorted Plastic to CPCB-Authorized Recyclers",
            "short_description": "Compact clean, polymer-sorted household plastic and dry packaging waste into dense bales inside compliant aggregation yards for verified direct delivery to CPCB-registered Plastic Waste Processors (PWPs).",
            "overview": {
                "summary_points": [
                    "Focuses cleanly on logistics scaling: loose plastic bottles take excessive truck volume until compressed mechanically via hydraulic baling.",
                    "Avoids unpermitted thermal washing/melting plants by contracting strictly as a clean dry baling supplier to registered PWPs.",
                    "Positions aggregators cleanly within India's Plastic Packaging EPR ecosystem (`pwm.cpcb.gov.in`).",
                ],
                "detailed_explanation": "Unbaled loose PET bottles fill an entire truck at low weight, making transport costs prohibitive. Mechanical vertical baling inside a dry, compliant hub turns clean sorted lots into stackable high-density bales ready for licensed recyclers or EPR co-processors.",
            },
            "materials_required": {
                "points": [
                    "Pre-sorted clean dry PET #1, HDPE #2, PP #5, and separated clean dry MLP/LDPE streams",
                    "Strapping bands / baling wire cleanly fitted on hydraulic balers",
                    "Strictly dry feed—compressing wet rotting bottles breeds mold inside dense bales!",
                ],
                "detailed_explanation": "Pre-puncturing or uncapping sealed plastic bottles prevents dangerous pressurized cap popping during compression cycles!",
            },
            "products_services": {
                "points": [
                    "High-density sorted PET, HDPE, and PP bales (straps checked cleanly)",
                    "Documented clean MLP / rigid dry bales routed ONLY to registered CPCB PWPs / cement co-processors",
                    "Transparent digital weight/batch manifests supporting producer EPR reporting",
                ],
                "detailed_explanation": "Maintaining honest batch weighing, low moisture, and verified CPCB portal invoices unlocks long-term industrial buyers.",
            },
            "skills_required": {
                "points": [
                    "Operating vertical hydraulic balers cleanly under strict two-hand/gate interlock safety rules",
                    "Navigating CPCB PWM portal verification rules to confirm buyers hold active PWP registrations",
                    "Truck load density planning, pallet stacking, and batch quality moisture inspection",
                ],
                "detailed_explanation": "Never sell aggregated bales blindly to unverified middlemen without confirming downstream environmental registration.",
            },
            "tools_equipment": {
                "points": [
                    "Certified guarded vertical hydraulic baler with automatic door safety interlock (strictly adult trained operators ONLY!)",
                    "Heavy-duty platform weighing scale, pallet trolley/hand truck, strapping tensioner",
                    "Fire-safe dry bay, ABC extinguishers, safety boots (steel-toe!), gloves, ear defenders",
                ],
                "detailed_explanation": "Hydraulic balers exert immense compaction tonnage—safety gate interlocks must NEVER be bypassed or jammed.",
            },
            "safe_process": {
                "steps": [
                    "Check moisture and pull off sealed bottle caps cleanly so bottles vent safely instead of bursting.",
                    "Load single polymer type into the hydraulic baler chamber; verify clear hands and close safety gate completely before pressing.",
                    "Thread PET/metal strapping securely while ram holds bale compression cleanly, open doors slowly standing aside from tension straps.",
                    "Move finished bales safely with pallet jacks onto dry pallets away from direct sun and electrical heaters.",
                    "Ship directly against weighbridge slips and manifest invoices ONLY to verified CPCB-registered processors.",
                ],
                "detailed_explanation": "Always stand clear to the side when tensioning or cutting baling straps under compression.",
            },
            "business_model": {
                "points": [
                    "B2B clean bale supplier under contractual off-take with CPCB-registered Plastic Waste Processors (PWPs)",
                    "Authorized Material Recovery partner for townships and commercial parks",
                ],
                "detailed_explanation": "Registered PWPs pay consistently better freight efficiency for full baled truckloads over loose mixed sacks.",
            },
            "estimated_investment": {
                "points": [
                    "Medium investment: vertical hydraulic baler, 3-phase/single-phase power supply, dry godown, platform scale, and pallet jack",
                    "Verify current domestic baler prices, industrial shed rents, fire compliance fees, and registered recycler rates locally",
                ],
                "detailed_explanation": "Confirm written minimum tonnage agreements with nearby registered PWPs before ordering baling machinery.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Profitability hinges cleanly on truck-load weight optimization, tight sorting quality, and minimal bale contamination penalties",
                    "Polymer prices shift dynamically with global crude/virgin resin cycles—build safety margin cleanly",
                ],
                "profit_assumptions": [
                    "Include strapping coil costs, baler power kWh, loader transport, godown lease, and rejected weight losses",
                ],
                "detailed_explanation": "Plug local electricity, strap, transport, and confirmed PWP purchase rates into the calculator below cleanly.",
            },
            "potential_customers": {
                "points": [
                    "CPCB-registered mechanical PET/HDPE/PP recyclers and fiber mills",
                    "Registered EPR Plastic Waste Processors and permitted industrial co-processing kilns",
                ],
                "detailed_explanation": "Verify every processor's active CPCB registration number openly via pwm.cpcb.gov.in.",
            },
            "environmental_benefits": {
                "points": [
                    "Cuts collection vehicle emissions drastically via dense baled freight consolidation",
                    "Ensures tracked, legal recycling inside regulated plants rather than backyard dumps",
                    "Diverts low-value dry multi-layer packaging cleanly away from rivers and open fires",
                ],
                "detailed_explanation": "Closes the formal bridge between local waste pickers and compliant Indian recycling plants.",
            },
            "faqs": [
                {
                    "q": "Why uncap bottles before hydraulic baling?",
                    "a": "Capped plastic bottles trap air and snap pressurized caps sideways forcefully under press weight, risking eye injuries and springy unstable bales.",
                },
                {
                    "q": "Can anyone buy old scrap plastic, melt it locally into tiles/bricks, and sell it?",
                    "a": "No. Uncontrolled plastic heating emits hazardous fumes and micro-emissions and violates Indian industrial/SPCB consent laws. Supply sorted dry bales strictly to authorized licensed processors instead.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Strict hydraulic machine safety: gate safety interlocks never bypassed, adult-only trained operators, steel-toe boots & safety goggles",
                    "Fire NOC / dry aisle gaps / ABC fire extinguishers mandatory for compressed bale warehouses",
                    "Verify SPCB Consent/authorization, municipal trade license, MSME Udyam, and CPCB PWM portal rules (pwm.cpcb.gov.in)",
                    "Zero unauthorized plastic melting, burning, or dirty washwater discharge",
                ],
                "regulatory_notes": "Official guidelines for Plastic Waste Processors and EPR aggregators are maintained at pwm.cpcb.gov.in.",
                "detailed_explanation": "Never stack tall loose bales high near unguarded pedestrian walkways.",
            },
        },
        "hi": {
            "title": "छंटे प्लास्टिक की बेलिंग और CPCB-अधिकृत पुनर्चक्रकों को आपूर्ति",
            "short_description": "साफ़ अलग किए सूखे प्लास्टिक को बेलर मशीन से गट्ठर बनाकर दस्तावेज़ सहित केवल पंजीकृत CPCB प्लास्टिक अपशिष्ट प्रसंस्करण संयंत्रों (PWP) को भेजने वाला लॉजिस्टिक्स मॉडल।",
            "overview": {
                "summary_points": [
                    "खुली बोतलें ट्रक में अधिक जगह घेरती हैं—हाइड्रोलिक बेलर से गट्ठर बनाकर परिवहन खर्च घटता है।",
                    "बिना लाइसेंस प्लास्टिक गलाने/धोने से बचते हुए केवल अधिकृत CPCB पंजीकृत इकाइयों को साफ़ कच्चा माल सप्लाई।",
                    "भारत की प्लास्टिक पैकेजिंग EPR प्रणाली (pwm.cpcb.gov.in) के अनुरूप पारदर्शी आपूर्ति।",
                ],
                "detailed_explanation": "गट्ठर बनाने वाली सूखी एकत्रीकरण इकाइयाँ छोटे संग्रहण केंद्रों और बड़े लाइसेंस प्राप्त रीसाइक्लिंग संयंत्रों के बीच सुरक्षित कड़ी का काम करती हैं।",
            },
            "materials_required": {
                "points": [
                    "पहले से साफ़ व सूखे PET #1, HDPE #2, PP #5 व सूखी पन्नी के अलग ढेर",
                    "बेलर स्ट्रैपिंग बेल्ट या बाइंडिंग तार",
                    "पूरी तरह सूखा माल—गीली बोतलें दबाने से गट्ठर में फफूंदी लगती है",
                ],
                "detailed_explanation": "दबाने से पहले बोतलों के बंद ढक्कन ढीले करें या हटा दें ताकि दबाव में ढक्कन उछलने का खतरा न रहे।",
            },
            "products_services": {
                "points": [
                    "उच्च घनत्व वाले श्रेणीबद्ध साफ़ PET, HDPE व PP गट्ठर (Bales)",
                    "अधिकृत सह-प्रसंस्करण हेतु साफ़ MLP गट्ठर",
                    "EPR रिकॉर्ड हेतु तौल रसीद व बैच दस्तावेज़",
                ],
                "detailed_explanation": "सही तौल, कम नमी और स्पष्ट रसीदें बड़े रीसाइक्लिंग मिलों के साथ दीर्घकालिक अनुबंध बनाती हैं।",
            },
            "skills_required": {
                "points": [
                    "दो-हाथ सुरक्षा गेट लॉक नियमों के साथ वर्टिकल बेलर संचालन",
                    "pwm.cpcb.gov.in पर खरीदार संयंत्रों के सक्रिय PWP पंजीकरण की जाँच",
                    "ट्रक लोड प्रबंधन, पैलेट स्टैकिंग व नमी निरीक्षण",
                ],
                "detailed_explanation": "अवैध अनधिकृत खरीदारों को माल बेचने से बचें—केवल पंजीकृत इकाइयों से ही करार करें।",
            },
            "tools_equipment": {
                "points": [
                    "गेट इंटरलॉक सुरक्षा वाला वर्टिकल हाइड्रोलिक बेलर (केवल प्रशिक्षित वयस्क उपयोग)",
                    "प्लेटफ़ॉर्म डिजिटल तौल काँटा, पैलेट जैक, स्ट्रैपिंग टूल",
                    "शुष्क गोदाम, ABC अग्निशामक यंत्र, स्टील-टो सुरक्षा जूते व दस्ताने",
                ],
                "detailed_explanation": "बेलर के दरवाज़े के सेफ्टी स्विच से कभी छेड़छाड़ न करें।",
            },
            "safe_process": {
                "steps": [
                    "नमी जाँचें और बोतलों के ढक्कन खोलें ताकि हवा निकल सके।",
                    "केवल एक ही पॉलिमर श्रेणी मशीन कक्ष में भरें, गेट बंद कर दोनों हाथ सुरक्षित रखकर दबाएँ।",
                    "दबाव अवस्था में ही पट्टी कसें और दरवाज़ा खोलते समय सामने न खड़े होकर किनारे रहें।",
                    "गट्ठरों को पैलेट पर धूप और हीटर/तारों से दूर रखें।",
                    "केवल सत्यापित CPCB-पंजीकृत प्रसंस्करण संयंत्रों को ही तौल पर्ची सहित भेजें।",
                ],
                "detailed_explanation": "पट्टियाँ कसते या काटते समय झटके से बचाव हेतु साइड में खड़े रहें।",
            },
            "business_model": {
                "points": [
                    "पंजीकृत प्लास्टिक प्रोसेसर (PWP) के साथ नियमित B2B गट्ठर आपूर्ति करार",
                    "टाउनशिप व वाणिज्यिक परिसरों के लिए अधिकृत MRF भागीदार",
                ],
                "detailed_explanation": "पूरे ट्रक के गट्ठर भेजने से भाड़ा लागत काफी घटती है।",
            },
            "estimated_investment": {
                "points": [
                    "मध्यम पूंजी: हाइड्रोलिक बेलर, बिजली कनेक्शन, सूखा गोदाम, काँटा व पैलेट ट्रॉली",
                    "मशीन व गोदाम किराया खरीदने से पहले नज़दीकी पंजीकृत रीसाइक्लर्स से पक्की माँग व दरें जांचें",
                ],
                "detailed_explanation": "बिना खरीदार अनुबंध पक्का किए बड़ी मशीनरी न खरीदें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "आय ट्रक भार क्षमता, कम अशुद्धि दर और पंजीकृत खरीदार दूरी पर निर्भर करती है",
                    "प्लास्टिक बाजार भाव बदलते रहते हैं—सुरक्षित मार्जिन रखकर चलें",
                ],
                "profit_assumptions": [
                    "पट्टी रोल, बिजली, वाहन लोडिंग, गोदाम किराया व अस्वीकृत माल घटाव शामिल करें",
                ],
                "detailed_explanation": "कैलकुलेटर में अपने क्षेत्र की बिजली, पट्टी और परिवहन लागत डालकर अनुमान देखें।",
            },
            "potential_customers": {
                "points": [
                    "CPCB-पंजीकृत मैकेनिकल PET/HDPE/PP रीसाइक्लिंग मिल",
                    "पंजीकृत EPR प्रोसेसर व अनुमत औद्योगिक इकाइयाँ",
                ],
                "detailed_explanation": "खरीदार इकाई की सक्रिय पंजीकरण स्थिति pwm.cpcb.gov.in पर जाँची जा सकती है।",
            },
            "environmental_benefits": {
                "points": [
                    "ठोस गट्ठर बनाकर ट्रकों के चक्कर व डीज़ल धुआँ काफी घटाता है",
                    "प्लास्टिक को अवैध भट्ठियों की बजाय नियंत्रित लाइसेंस संयंत्रों में पहुँचाता है",
                    "कम मूल्य वाली पन्नियों का भी वैध निस्तारण संभव बनाता है",
                ],
                "detailed_explanation": "स्थानीय कचरा संग्राहकों और औपचारिक रीसाइक्लिंग उद्योग को सुरक्षित रूप से जोड़ता है।",
            },
            "faqs": [
                {
                    "q": "दबाने से पहले बोतलों का ढक्कन क्यों खोलें?",
                    "a": "बंद बोतलें मशीन में दबने पर अंदर की हवा से ढक्कन तेज़ी से छिटक सकता है—ढक्कन खोलकर अलग रखना सुरक्षित रहता है।",
                },
                {
                    "q": "क्या कोई व्यक्ति अनधिकृत भट्ठी में प्लास्टिक गलाकर ईंट/टाइल बेच सकता है?",
                    "a": "नहीं। बिना SPCB अनुमति और प्रदूषण नियंत्रण उपकरण के प्लास्टिक गलाना स्वास्थ्य व कानून दोनों के लिए घातक है। केवल अधिकृत संयंत्रों को सूखे गट्ठर ही दें।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "सख़्त हाइड्रोलिक मशीन सुरक्षा: गेट इंटरलॉक कभी न हटाएँ, केवल प्रशिक्षित वयस्क, स्टील-टो जूते व चश्मा",
                    "गोदाम में फायर NOC मानक, खुले रास्ते व ABC अग्निशामक यंत्र अनिवार्य",
                    "SPCB सहमति, नगर व्यापार लाइसेंस, MSME उद्यम और pwm.cpcb.gov.in पंजीकरण नियम सत्यापित करें",
                    "बिना अनुमति प्लास्टिक गलाना या जलाना पूर्णतः वर्जित",
                ],
                "regulatory_notes": "आधिकारिक EPR व PWP दिशानिर्देश pwm.cpcb.gov.in पर देखें।",
                "detailed_explanation": "ऊँचे गट्ठर स्थिर ढेर में रखें ताकि गिरने का खतरा न रहे।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 18. GLASS & METAL: Container Reuse
    # ------------------------------------------------------------------
    {
        "id": "glass-jar-container-reuse",
        "category": "glass-and-metal",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-glass-reuse.svg",
            "Illustration showing inspected unchipped glass jars sanitized cleanly for dry pantry refills and storage.",
            "बिना दरार वाले कांच के जार की सावधानीपूर्वक जाँच और विसंक्रमण द्वारा पुनः उपयोग का आरेख।",
            "Rigorous chip inspection and hygienic washing restore durable glass jars for bulk refill stores.",
            "कटी-दरार वाली किनारी की जाँच व स्वच्छ धुलाई कांच जार को थोक रिफिल दुकानों के लिए उपयुक्त बनाती है।",
        ),
        "supporting_images": [
            _img(
                "cat-glass-metal.svg",
                "Glass and metal circular pathway separating reusable intact containers cleanly from cullet recycling.",
                "अटूट जार पुनः उपयोग और टूटे कांच कलट रीसाइक्लिंग को अलग रखने वाला चक्रीय आरेख।",
                "Reject any cracked, chipped, or chemical-contaminated jar straight to cullet recycling bins.",
                "किसी भी चिटके या रसायन-युक्त जार को तुरंत कांच रीसाइक्लिंग कलट बिन में भेजें।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["glass_jar_clean_kristina"],
            CURATED_YOUTUBE_VIDEOS["glass_jar_labels_kellogg"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["unep_swm"],
        ],
        "en": {
            "title": "Sanitized Glass Bottle & Jar Reuse for Craft & Refill Stores",
            "short_description": "Collect sound unchipped household jam, honey, and sauce glass jars, inspect rims carefully, wash hygienically, and supply sparkling clean containers to craft makers, bulk zero-waste stores, and home pantries.",
            "overview": {
                "summary_points": [
                    "Preserves complete shape and embodied melt energy—reusing an intact glass jar beats smashing and re-melting it in furnaces!",
                    "Simple cold/warm wash-soak setup needing very low capital, centered strictly on rigorous crack inspection.",
                    "Note carefully: commercial food/pickle manufacturers follow FSSAI food-hygiene rules for packaging—consult buyers first cleanly.",
                ],
                "detailed_explanation": "Glass does not leach flavors or soften easily like plastics. Recovering standard unchipped pantry jars lets eco-stores stock bulk spices, homemade soaps, dry crafts, or candles (when suitable thick tumblers are approved) at lower packaging waste.",
            },
            "materials_required": {
                "points": [
                    "Sound, unchipped clear glass food jars (jam, honey, olive, coffee jars—strictly zero cracked necks or chemical/medicine bottles!)",
                    "Warm soapy water, baking soda/vinegar adhesive-glue soak, clean bottle brushes, and replacement new food-grade metal twist lids (old rusty lids must be scrapped cleanly!)",
                    "Zero cracked, crazed, or heat-shocked fragile glassware",
                ],
                "detailed_explanation": "Rusted or plastisol-worn old pickle lids cannot re-seal hygienically—replace lids neatly or pair clean jars with wooden/cork/new caps for dry storage.",
            },
            "products_services": {
                "points": [
                    "Sparkling clean dry-storage glass jar sets for zero-waste refill grocers and home organizers",
                    "Cleaned, crack-checked wide jars supplied to local beeswax/soy candle crafters or dry bath-salt makers (thick jars ONLY!)",
                    "Zero-waste bottle return-wash-return service for local dairy/nut-butter shops (following local sanitary SOPs)",
                ],
                "detailed_explanation": "Replacing old worn metal lids with uniform fresh caps makes reclaimed glass look pristine on store shelves.",
            },
            "skills_required": {
                "points": [
                    "Visual + tactile edge inspection cleanly against bright light (catching micro-hairline rim chips!)",
                    "Fast soaking/scrubbing of stubborn label glue using warm oil + baking soda or safe citrus solvents cleanly",
                    "Careful cushioned crate packing so washed jars do not collide and crack",
                ],
                "detailed_explanation": "Thermal shock (dumping boiling water straight into cold glass!) cracks intact jars cleanly—always transition water temperatures gradually!",
            },
            "tools_equipment": {
                "points": [
                    "Stainless wash tubs, draining racks, soft bottle brushes, non-scratch nylon scrubbers",
                    "Padded divided cardboard shipping crates, cotton drying cloths",
                    "Cut-resistant gloves when inspecting/discarding damaged glass cleanly into covered cullet bins, closed shoes, safety glasses",
                ],
                "detailed_explanation": "Always keep a hard-sided punctured-proof glass cullet bin nearby with brush & dustpan—never pick broken glass bare-handed!",
            },
            "safe_process": {
                "steps": [
                    "Screen collected jars under bright lamp wearing gloves: immediately route chipped, cracked, or ex-medicine/chemical jars into glass cullet bins.",
                    "Strip worn rusty lids into clean steel metal scrap; soak sound glass in warm soapy bath to loosen labels safely.",
                    "Remove sticky label glue cleanly using baking-soda/oil paste, scrub inside cleanly, rinse thoroughly with filtered water, and sanitize dry upside down on clean racks.",
                    "Inspect dried rims visually one final time cleanly against glare, fit fresh clean caps/lids neatly, and store dust-free inside divided crates.",
                ],
                "detailed_explanation": "Note carefully: if supplying jars to commercial packaged-food businesses, confirm their commercial thermal sterilization & FSSAI packaging standards directly.",
            },
            "business_model": {
                "points": [
                    "Local zero-waste bulk grocery refill partners and craft candle/spice/dry-goods makers",
                    "Direct apartment pantry organization jar bundles (matched clear sizes with clean chalk labels)",
                ],
                "detailed_explanation": "Consistent matched jar sizes (e.g., 300 ml / 500 ml coffee/jam jars) draw stronger buyer demand than odd single jars.",
            },
            "estimated_investment": {
                "points": [
                    "Low capital: deep wash tubs, draining racks, brushes, new wholesale twist lids/corks, gloves, and padded crates",
                    "New replacement metal lug caps and water/soap represent key consumable expenses",
                    "Ask nearby zero-waste grocers and craft sellers what jar shapes and cap sizes they need most",
                ],
                "detailed_explanation": "Standardized matching sizes save storage space cleanly.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Clean label-free matching sets fitted with brand-new caps achieve higher value than sticky mixed jars",
                    "Breakage loss during handling must stay very low via cushioned divider crates",
                ],
                "profit_assumptions": [
                    "Include wholesale new metal cap/cork costs, soak soap, breakage allowance, and padded transport cartons",
                ],
                "detailed_explanation": "Enter your local lid cost, water/washing overhead, breakage reserve, and verified buyer price in the calculator.",
            },
            "potential_customers": {
                "points": [
                    "Zero-waste bulk refill stores and artisan craft studios (dry herbs, salts, crafts)",
                    "Home pantry organizers and local sustainable gifting setups",
                    "Community kitchens/nurseries using glass terrarium or dry propagation jars",
                ],
                "detailed_explanation": "Zero-waste stores appreciate reliable local returnable jar loops avoiding single-use plastic packs.",
            },
            "environmental_benefits": {
                "points": [
                    "Saves huge glass-furnace melting energy (~1,500°C kilns!) through direct reuse first",
                    "Keeps clean glass bottles out of dumps where sharp breakage threatens workers",
                    "Eliminates single-use plastic spice pouches via refillable glass containers",
                ],
                "detailed_explanation": "Direct clean reuse sits above melting in the environmental waste hierarchy.",
            },
            "faqs": [
                {
                    "q": "Can chipped glass jars be sanded smoothly and sold for food/drinks?",
                    "a": "No! Hairline cracks or rim chips trap bacteria and fracture unpredictably under washing or pressure. Any chipped glass belongs solely inside the closed glass cullet bin for industrial furnace remelting.",
                },
                {
                    "q": "Why replace rusty or old screw lids cleanly?",
                    "a": "Old inner rubber rings hold food odors and corrode easily. Fresh replacement caps ensure cleanliness and reliable sealing.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Strict visual/light inspection: reject EVERY micro-cracked, chipped, or chemical/medicine glass bottle cleanly to cullet bins",
                    "Mandatory puncture-resistant gloves, closed shoes, and sweep-pan glass protocol—no boiling thermal shock inside thin glass!",
                    "For commercial food-jar refilling businesses, comply with local FSSAI food-grade sanitation, commercial washing, and new-lid standards cleanly",
                    "Follow safe broken-cullet containment rules preventing injuries to collection crews",
                ],
                "regulatory_notes": "Reuse prioritizes safety and food-grade compliance first; non-food craft buyers require less thermal commercial certification than retail sealed foods.",
                "detailed_explanation": "Use partitioned crates whenever moving clean bottles by vehicle.",
            },
        },
        "hi": {
            "title": "साफ़ कांच की बोतलों और जार का स्वच्छ पुनः उपयोग",
            "short_description": "बिना दरार वाले साफ़ घरेलू कांच के जार एकत्र कर रोशनी में किनारी जाँचें, स्वच्छ धोकर नए ढक्कन लगाएँ और थोक किराना रिफिल व क्राफ्ट दुकानों को पुनः उपयोग हेतु दें।",
            "overview": {
                "summary_points": [
                    "कांच को भट्ठी में गलाने की तुलना में अटूट जार का सीधा पुनः उपयोग सर्वाधिक ऊर्जा बचाता है।",
                    "कम लागत वाला साफ़ धुलाई और सूक्ष्म-दरार जाँच आधारित स्थानीय उद्यम।",
                    "खाद्य पैकिंग के लिए बेचने से पहले नियामक स्वच्छता व नए ढक्कन मानकों का ध्यान आवश्यक।",
                ],
                "detailed_explanation": "कांच प्लास्टिक की तरह गंध नहीं सोखता। सावधानीपूर्वक किनारे जाँचकर और नए ढक्कन लगाकर एक जैसे जार थोक मसालों, सूखे मेवों या क्राफ्ट पैकिंग में आसानी से काम आते हैं।",
            },
            "materials_required": {
                "points": [
                    "केवल बिना चिटके साफ़ खाद्य कांच जार (दवा या रसायन बोतलें व चिटके जार कभी नहीं!)",
                    "गर्म साबुन पानी, स्टीकर गोंद छुड़ाने हेतु बेकिंग सोडा पेस्ट, नए धातु ढक्कन (जंग लगे पुराने ढक्कन हटाएँ)",
                ],
                "detailed_explanation": "पुराने जंग लगे ढक्कनों में दुर्गंध व रिसाव होता है—हमेशा नए साफ ढक्कन या कॉर्क लगाएँ।",
            },
            "products_services": {
                "points": [
                    "ज़ीरो-वेस्ट थोक किराना दुकानों व रसोई के लिए एकसमान साफ़ सूखे जार सेट",
                    "हस्तशिल्प, मोमबत्ती (मोटे कांच ही) और सूखे क्राफ्ट उत्पादकों को आपूर्ति",
                ],
                "detailed_explanation": "एक ही आकार के जार का समूह दुकानों पर व्यवस्थित व आकर्षक दिखता है।",
            },
            "skills_required": {
                "points": [
                    "तेज़ रोशनी में मुँह की बारीक दरारें व चिप पहचानने की जाँच",
                    "बिना खरोंच डाले लेबल व गोंद साफ़ करना",
                    "टूट-फूट से बचाने हेतु खांचों वाले डिब्बों में सुरक्षित पैकिंग",
                ],
                "detailed_explanation": "ठंडे कांच पर अचानक उबलता पानी न डालें—तापमान झटके से कांच चटक सकता है।",
            },
            "tools_equipment": {
                "points": [
                    "स्टेनलेस धुलाई टब, सूखाने की रैक, बॉटल ब्रश, नायलॉन स्क्रबर",
                    "खानचों वाले गद्देदार गत्ते के क्रेट, सूती पोंछने वाले कपड़े",
                    "चोट-रोधी दस्ताने, बंद जूते, सुरक्षा चश्मा और टूटे कांच हेतु ढक्कनदार मजबूत बाल्टी",
                ],
                "detailed_explanation": "टूटे कांच को कभी खाली हाथ से न उठाएँ—हमेशा झाड़ू-पैन और मोटे दस्ताने इस्तेमाल करें।",
            },
            "safe_process": {
                "steps": [
                    "तेज़ रोशनी में दस्ताने पहनकर जाँच करें: हर चिटका हुआ, दरार वाला या दवा/रसायन जार तुरंत कलट बिन में डालें।",
                    "पुराने जंग लगे ढक्कन स्क्रैप में हटाएँ और जार को हल्के गर्म साबुन पानी में भिगोएँ।",
                    "बेकिंग सोडा/हल्के तेल से चिपका गोंद साफ करें, ब्रश से अंदर धोकर साफ़ पानी से खंगालें और उल्टा सुखाएँ।",
                    "रोशनी में किनारे की अंतिम जांच कर नए साफ़ ढक्कन लगाएँ और सुरक्षित क्रेट में रखें।",
                ],
                "detailed_explanation": "यदि जार किसी खाद्य उत्पादक को देने हों तो उनकी व्यावसायिक FSSAI स्टरलाइज़ेशन ज़रूरतों की पुष्टि अवश्य करें।",
            },
            "business_model": {
                "points": [
                    "ज़ीरो-वेस्ट रिफिल स्टोर व शिल्पकारों को एकसमान जार सेट सप्लाई",
                    "घरेलू रसोई सेट के रूप में स्थानीय बाज़ार बिक्री",
                ],
                "detailed_explanation": "नए ढक्कनों के साथ लेबल-मुक्त चमकते जार ग्राहकों को अधिक पसंद आते हैं।",
            },
            "estimated_investment": {
                "points": [
                    "कम पूंजी: धुलाई टब, ब्रश, रैक, थोक नए ढक्कन व पैकिंग क्रेट",
                    "नए ढक्कनों और धुलाई श्रम की लागत प्रमुख घटक हैं",
                    "स्थानीय ढक्कन थोक बाजार व ज़ीरो-वेस्ट स्टोरों से वर्तमान दरें पूछें",
                ],
                "detailed_explanation": "300 मिली व 500 मिली जैसे मानक आकार अधिक सरलता से बिकते हैं।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "चिटकी हुई बोतलों के नुकसान (Breakage) को बहुत कम रखना लाभ के लिए ज़रूरी है",
                ],
                "profit_assumptions": [
                    "नए ढक्कन खरीद, धुलाई सामग्री, टूटन मार्जिन और पैकिंग कार्टन खर्च जोड़ें",
                ],
                "detailed_explanation": "कैलकुलेटर में अपने क्षेत्र की ढक्कन व धुलाई लागत से अनुमान जाँचें।",
            },
            "potential_customers": {
                "points": [
                    "ज़ीरो-वेस्ट किराना दुकानें व मसाला/हस्तशिल्प विक्रेता",
                    "रसोई को प्लास्टिक-मुक्त बनाने वाले परिवार",
                ],
                "detailed_explanation": "पौध टेरारियम बनाने वाली नर्सरियाँ भी साफ़ चौड़े जार लेती हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "कांच पिघलाने वाली ~1,500°C भट्ठियों की भारी ऊर्जा बचाती है",
                    "कूड़े के ढेरों में टूटे कांच से होने वाली चोटों को कम करती है",
                    "सिंगल-यूज़ प्लास्टिक जार व पाउच का स्थान लेती है",
                ],
                "detailed_explanation": "सीधा पुनः उपयोग कांच के लिए सबसे श्रेष्ठ पर्यावरण विकल्प है।",
            },
            "faqs": [
                {
                    "q": "क्या हल्की चिटकी हुई किनारी वाले जार घिसकर बेच सकते हैं?",
                    "a": "नहीं! चिटके हुए कांच में जीवाणु छिप सकते हैं और धोने या इस्तेमाल में टूटने का खतरा रहता है। उन्हें हमेशा कलट रीसाइक्लिंग बिन में डालें।",
                },
                {
                    "q": "पुराने ढक्कन बदलना क्यों ज़रूरी है?",
                    "a": "पुराने ढक्कन के अंदर की रबर में पुरानी गंध व जंग आ जाता है—नए ढक्कन स्वच्छता सुनिश्चित करते हैं।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "हर दरार, चिप और दवा/रसायन जार को सख़्ती से हटाएँ",
                    "मोटे दस्ताने, बंद जूते और अचानक उबलते पानी (Thermal Shock) से बचाव अनिवार्य",
                    "व्यावसायिक खाद्य पैकिंग उपयोग होने पर FSSAI स्वच्छता और नए ढक्कन नियम लागू होते हैं",
                    "टूटे कांच को हमेशा सुरक्षित ढक्कनदार बिन में ही एकत्र करें",
                ],
                "regulatory_notes": "गैर-खाद्य क्राफ्ट आपूर्ति की तुलना में खाद्य-ग्रेड पुनः उपयोग हेतु कड़े स्वच्छता नियम आवश्यक होते हैं।",
                "detailed_explanation": "ढुलाई करते समय बोतलों के बीच गत्ते के विभाजक (Dividers) अवश्य लगाएँ।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 19. GLASS & METAL: Decorative Reuse
    # ------------------------------------------------------------------
    {
        "id": "decorative-glass-bottle-upcycling",
        "category": "glass-and-metal",
        "difficulty": "beginner",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-decorative-glass.svg",
            "Diagram illustrating whole clean glass bottles wrapped safely in jute twine, low-VOC paint, and LED fairy lights without risky cutting.",
            "कांच काटे बिना साबुत बोतलों को जूट रस्सी, सुरक्षित रंग और LED लाइट से सजावटी उत्पादों में बदलने का आरेख।",
            "Whole-bottle crafts avoid dangerous flying glass dust and razor-sharp snapped bottle edges cleanly.",
            "साबुत बोतल कला खतरनाक कांच धूल और तीखे कटे किनारों के जोखिम से पूरी तरह बचाती है।",
        ),
        "supporting_images": [
            _img(
                "cat-glass-metal.svg",
                "Safe decorative upcycling inside glass craft stream.",
                "कांच सजावटी अपसाइक्लिंग प्रवाह।",
                "Never recommend hot-string flame bottle cracking or dry Dremel sanding indoors.",
                "घर में आग-धागे से बोतल तोड़ने या बिना जल/सुरक्षा के कांच घिसने की विधि कभी न अपनाएँ।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["glass_bottle_jute"],
            CURATED_YOUTUBE_VIDEOS["glass_bottle_decoupage"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["msme_india"],
        ],
        "en": {
            "title": "Decorative Bottle Craft (Jute Wrap, Table Lamps & Planters)",
            "short_description": "Transform cleaned colored wine, sauce, and olive glass bottles safely intact using jute rope wrapping, water-based paints, brass-free bottle stoppers, and low-voltage battery fairy lights for eco cafe decor.",
            "overview": {
                "summary_points": [
                    "Focuses strictly on non-cutting whole-bottle crafts avoiding jagged broken edges and lung-damaging silica glass dust.",
                    "Ideal home craft & college eco-booth venture using colorful recovered emerald, amber, and cobalt glass.",
                    "Emphasizes safe low-voltage battery LEDs or solar cork lights rather than risky handmade AC electric drills.",
                ],
                "detailed_explanation": "Many viral internet clips encourage soaking yarn in acetone/nail polish to snap glass bottles over open flames—producing hazardous uneven shards and flash burns. SMSI recommends cleanly working ONLY with intact bottles wrapped in natural textures, botanical paint, and solar LED cork lights.",
            },
            "materials_required": {
                "points": [
                    "Clean intact colored glass bottles (tall slim sauce, olive-oil, kombucha, or soda bottles)",
                    "Natural jute twine, cotton macramé cord, low-VOC water-based matte/chalk paints, PVA glue",
                    "Pre-certified rechargeable USB/solar bottle-cork LED lights (avoid DIY bare 230V mains wiring drills inside bottles!)",
                ],
                "detailed_explanation": "Keeping bottles 100% uncut ensures every craft remains smooth, child-safe on tables, and break-resistant.",
            },
            "products_services": {
                "points": [
                    "Solar-cork table lamps for balconies, patios, and sustainable cafes",
                    "Jute-wrapped vase sets, twine pencil cups (wide jars), and dried-grass centerpiece holders",
                    "Water-root indoor pothos propagation bottles neatly hung cleanly inside macramé cords",
                ],
                "detailed_explanation": "Macramé rope bottle hangers showcase emerald/amber glass sunlight beautifully without touching a glass blade.",
            },
            "skills_required": {
                "points": [
                    "Clean soak label removal + smooth tight spiral rope wrapping without glue globs",
                    "Basic chalk-paint priming and weather-sealing matte finish coats neatly",
                    "Balanced macramé square-knot hanger tying cleanly",
                ],
                "detailed_explanation": "Neat edge transitions where twine ends cleanly around bottle necks separate refined craft work cleanly.",
            },
            "tools_equipment": {
                "points": [
                    "Wash tubs, glue applicator brush, sharp craft scissors (adult supervised)",
                    "Foam paint brushes, cloth aprons, ventilated drying racks",
                    "No Dremel glass rotary grinders, no propane torches, no hot electric glass cutters!",
                ],
                "detailed_explanation": "Eliminating glass-cutting tools keeps startup equipment super simple and avoids silica dust hazards completely.",
            },
            "safe_process": {
                "steps": [
                    "Screen bottles strictly for cracks cleanly before soaking off commercial paper labels.",
                    "Wash thoroughly and let interiors dry 100% cleanly before inserting cork lights or painting.",
                    "For jute-twine decor, wrap snugly from base upward applying water-based white glue thinly in 1-inch bands (low-fume rooms).",
                    "For painted vases, apply water-based matte glass primer cleanly in airy spaces and seal delicately.",
                    "Top cleanly with certified low-voltage solar LED cork stoppers or indoor pothos propagation cuttings; pack cleanly cushioned.",
                ],
                "detailed_explanation": "Never sell uninsulated homemade AC high-voltage lamps drilled through glass—stick safely to ready CE/BIS-certified solar/USB low-voltage LED cork lights.",
            },
            "business_model": {
                "points": [
                    "Craft fairs, sustainable gifting stalls, cafe & homestay table decor orders",
                    "Event floral centerpiece rentals partnering neatly with florists",
                ],
                "detailed_explanation": "Partnering with restaurants/cafes both recovers stylish green/amber bottles cleanly AND supplies table lamps right back to local eateries.",
            },
            "estimated_investment": {
                "points": [
                    "Low entry investment: twine spools, safe low-VOC chalk paints, brushes, certified solar cork LEDs, and cushioned wrapping cartons",
                    "Confirm local craft market pricing and bulk wholesale solar-cork light costs cleanly first",
                ],
                "detailed_explanation": "Calculate real wrapping time per bottle so hourly artisan value stays fair.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Higher margins on paired gift sets (e.g., vase + macramé hanger or solar cork lamp sets) than bare painted singles",
                    "Transport packaging (shredded cardboard cushions!) is essential for mailing fragile glass",
                ],
                "profit_assumptions": [
                    "Include twine/paint, certified LED cork unit cost, craft hours, and cushioned shipping boxes",
                ],
                "detailed_explanation": "Test real material cost and local stall quotes inside the SMSI calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Outdoor garden cafes, eco-resorts & homestays",
                    "Housewarming and Diwali eco-gifting buyers",
                    "Students decorating hostels safely without high-voltage fixtures",
                ],
                "detailed_explanation": "Indoor plant propagation holders appeal strongly to apartment plant lovers.",
            },
            "environmental_benefits": {
                "points": [
                    "Reuses distinct colored glass bottles intact without furnace melting energy",
                    "Uses biodegradable jute twine & low-VOC paints cleanly",
                    "Educates guests visually on creative bottle circularity",
                ],
                "detailed_explanation": "Zero grinding dust or wastewater chemical pollution.",
            },
            "faqs": [
                {
                    "q": "Why doesn't SMSI teach cutting glass bottles at home with burning string or cutters?",
                    "a": "Thermal glass snapping frequently shatters unevenly cleanly sending sharp splinters flying, and sanding glass dry creates hazardous silica dust. Whole-bottle craft keeps makers completely safe!",
                },
                {
                    "q": "Can outdoor rainwater collect inside wrapped planters?",
                    "a": "Avoid placing water-absorbent jute outdoors in heavy rain (it mildews!). Keep jute/chalk crafts strictly for sheltered indoors/balconies cleanly.",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "Strictly NO fire-yarn glass cracking, dry rotary cutting, or uninsulated 230V mains wiring drills in home crafts",
                    "Use adult supervision around hot glue/scissors/glass handling and store broken bottles strictly inside enclosed cullet bins",
                    "Choose low-VOC water-based paints cleanly inside ventilated spaces",
                    "Check local artisan stall / MSME Udyam registrations if selling at fairs or online",
                ],
                "regulatory_notes": "Follow safe electrical consumer principles using ONLY pre-certified low-voltage battery/solar LED inserts.",
                "detailed_explanation": "Cushion boxes well during delivery so chipped pieces never reach buyers.",
            },
        },
        "hi": {
            "title": "कांच बोतलों से सजावटी उत्पाद (जूट रैप, सोलर लैंप व प्लांटर)",
            "short_description": "कांच काटने के जोखिम के बिना साबुत रंगीन बोतलों को स्वच्छ धोकर जूट रस्सी, सुरक्षित जल-आधारित रंगों और कम वोल्टेज सोलर-कॉर्क लाइट से कैफ़े व घर की सजावट में बदलें।",
            "overview": {
                "summary_points": [
                    "कांच काटने से होने वाली चोट और कांच की धूल के खतरों से पूरी तरह बचते हुए साबुत बोतल कला सिखाता है।",
                    "साफ़ रंगीन कांच की बोतलों, जूट रस्सी व सोलर कॉर्क लाइट से सुंदर टेबल लैंप व पौध स्टैंड बनाना।",
                    "कम पूंजी, कॉलेज इको-स्टॉल और हस्तशिल्प मेलों के लिए उपयुक्त।",
                ],
                "detailed_explanation": "इंटरनेट पर आग से बोतल तोड़ने वाले खतरनाक तरीके कांच के नुकीले टुकड़े उड़ा सकते हैं। SMSI बिना बोतल काटे जूट रैप व सुरक्षित सोलर LED कॉर्क तकनीक को प्राथमिकता देता है।",
            },
            "materials_required": {
                "points": [
                    "बिना दरार वाली साबुत रंगीन बोतलें (हरा, भूरा या नीला कांच)",
                    "प्राकृतिक जूट रस्सी, मैक्रैम सूती डोरी, कम-गंध जल-आधारित रंग व गोंद",
                    "प्रमाणित कम-वोल्टेज सोलर/बैटरी बॉटल-कॉर्क LED लाइट (घर में 230V तार न लगाएँ!)",
                ],
                "detailed_explanation": "बोतल साबुत रहने से किनारे हमेशा सुरक्षित व चिकने बने रहते हैं।",
            },
            "products_services": {
                "points": [
                    "बालकनी व कैफ़े टेबल हेतु सोलर-कॉर्क ग्लास लैंप",
                    "जूट से सजे फूलदान और मनी-प्लांट (Pothos) बोतल हैंगर",
                    "पर्यावरण-अनुकूल उत्सव उपहार सेट",
                ],
                "detailed_explanation": "मैक्रैम रस्सी में लटकी हरी बोतलों में मनी-प्लांट घर की सजावट में बहुत पसंद किए जाते हैं।",
            },
            "skills_required": {
                "points": [
                    "स्टीकर साफ़ छुड़ाना व बिना गोंद के धब्बों के कसी हुई रस्सी लपेटना",
                    "मैट रंग पेंटिंग और साफ फिनिशिंग देना",
                    "सरल मैक्रैम गाँठें बाँधना",
                ],
                "detailed_explanation": "किनारों व गर्दन पर जूट रस्सी का साफ़ समापन उत्पाद को प्रीमियम रूप देता है।",
            },
            "tools_equipment": {
                "points": [
                    "धुलाई टब, गोंद ब्रश, क्राफ्ट कैंची (वयस्क देखरेख में)",
                    "पेंट स्पंज व हवादार सुखाई रैक",
                    "कांच कटर, गैस टॉर्च या ड्रिल मशीन की कोई ज़रूरत नहीं!",
                ],
                "detailed_explanation": "कांच काटने के औज़ार न रखने से सिलिका धूल व कटने का जोखिम शून्य हो जाता है।",
            },
            "safe_process": {
                "steps": [
                    "दरार व चिप की जांच के बाद लेबल भिगोकर साफ़ धो लें और अंदर तक पूरा सुखाएँ।",
                    "हवादार कमरे में जल-आधारित सफेद गोंद पतली परत में लगाकर नीचे से ऊपर कसी जूट लपेटें।",
                    "पेंट करने वाली बोतलों पर कम-गंध जल-आधारित प्राइमर लगाएँ और पूरी तरह सूखने दें।",
                    "प्रमाणित सोलर LED कॉर्क लगाएँ या पानी भरकर मनी-प्लांट की टहनी सजाएँ।",
                ],
                "detailed_explanation": "कांच में बिजली के मेन तार कभी न घुसाएँ; केवल सुरक्षित बैटरी/सोलर कॉर्क लाइट इस्तेमाल करें।",
            },
            "business_model": {
                "points": [
                    "कैफ़े, होमस्टे व हस्तशिल्प मेलों में सजावटी लैंप सेट बिक्री",
                    "त्योहार उपहार हैम्पर और प्लांट बॉटल स्टॉल",
                ],
                "detailed_explanation": "स्थानीय रेस्तरां से साफ़ रंगीन बोतलें एकत्र कर उन्हीं को टेबल लैंप सप्लाई किए जा सकते हैं।",
            },
            "estimated_investment": {
                "points": [
                    "कम लागत: जूट रस्सी, जल-आधारित रंग, गोंद और प्रमाणित सोलर कॉर्क LED",
                    "स्थानीय शिल्प बाज़ार दरें और थोक कॉर्क लाइट कीमतें पहले पता करें",
                ],
                "detailed_explanation": "प्रति बोतल लगने वाले हस्तशिल्प समय को मूल्य में ज़रूर जोड़ें।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "एकल बोतल की बजाय जोड़े/सेट व सोलर लैंप बेहतर पसंद किए जाते हैं",
                    "भेजने के लिए कटी गत्ता पैकिंग जरूरी है ताकि कांच न टूटे",
                ],
                "profit_assumptions": [
                    "सोलर कॉर्क लागत, रस्सी, रंग, हस्तशिल्प समय व गद्देदार बॉक्स गिनें",
                ],
                "detailed_explanation": "कैलकुलेटर में अपने शहर के रंग-रस्सी व कॉर्क लाइट खर्च से अनुमान निकालें।",
            },
            "potential_customers": {
                "points": [
                    "बगीचा कैफ़े, इको-रिज़ॉर्ट व होमस्टे",
                    "गृह-प्रवेश व दीपावली उपहार खरीदार",
                    "इंडोर पौधे पसंद करने वाले शहरी परिवार",
                ],
                "detailed_explanation": "सोलर कॉर्क लैंप आंगन व बालकनी में बिना तार के आसानी से चलते हैं।",
            },
            "environmental_benefits": {
                "points": [
                    "रंगीन बोतलों का बिना पिघलाए सुंदर पुनः उपयोग",
                    "प्राकृतिक जूट रस्सी और कम-गंध रंगों का सुरक्षित प्रयोग",
                    "लोगों में कांच के रचनात्मक पुनः उपयोग की प्रेरणा",
                ],
                "detailed_explanation": "कांच धूल या गंदे पानी का कोई प्रदूषण नहीं होता।",
            },
            "faqs": [
                {
                    "q": "आग और धागे से बोतल काटने का तरीका क्यों नहीं बताया गया?",
                    "a": "गर्म-ठंडे से कांच तोड़ने पर अक्सर टेढ़े व नुकीले टुकड़े उड़ते हैं और सूखी घिसाई से हानिकारक कांच धूल बनती है। साबुत बोतल कला बिल्कुल सुरक्षित है।",
                },
                {
                    "q": "क्या जूट लगी बोतल खुले बरसाती बाहर रख सकते हैं?",
                    "a": "लगातार भीगने से जूट में फफूंदी लग सकती है—जूट सजी बोतलों को छत के नीचे या घर के भीतर ही रखें।",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "कांच काटने के लिए आग, गैस टॉर्च, सूखी घिसाई या 230V घरेलू ड्रिल वायरिंग सख़्त वर्जित",
                    "कैंची व कांच के पास वयस्क देखरेख रखें तथा टूटी बोतल सुरक्षित बिन में डालें",
                    "केवल कम-गंध वाले जल-आधारित रंग हवादार कमरे में उपयोग करें",
                    "शिल्प मेले या ऑनलाइन बिक्री हेतु MSME उद्यम पंजीकरण नियम जाँचें",
                ],
                "regulatory_notes": "केवल पहले से प्रमाणित सुरक्षित लो-वोल्टेज सोलर/बैटरी कॉर्क लाइट इस्तेमाल करें।",
                "detailed_explanation": "पैकिंग में कटे गत्ते की कतरन से अच्छी सुरक्षा दें।",
            },
        },
    },
    # ------------------------------------------------------------------
    # 20. GLASS & METAL: Authorized Scrap Recycling Supply
    # ------------------------------------------------------------------
    {
        "id": "authorized-glass-metal-scrap-supply",
        "category": "glass-and-metal",
        "difficulty": "intermediate",
        "investment": "low",
        "restricted_education_only": False,
        "last_verified_date": VERIFIED_DATE,
        "main_image": _img(
            "opp-glass-metal-scrap.svg",
            "Diagram illustrating magnetic iron separation, clean aluminum cans, and color-sorted glass cullet routed cleanly to licensed foundries.",
            "चुंबक द्वारा लोहा अलग करने, साफ़ एल्यूमीनियम कैन और रंग के अनुसार छंटे कांच कलट को अधिकृत मिलों तक पहुँचाने का चित्र।",
            "Strict color sorting and magnetic metal grading raise foundry recovery quality without DIY smelting.",
            "चुंबकीय धातु छंटाई और कांच का रंग वर्गीकरण बिना किसी घरेलू भट्ठी के औद्योगिक रीसाइक्लिंग गुणवत्ता बढ़ाता है।",
        ),
        "supporting_images": [
            _img(
                "cat-glass-metal.svg",
                "Glass cullet and scrap metal recovery pathway.",
                "कांच कलट व धातु स्क्रैप रिकवरी मार्ग।",
                "Never heat or smelt scrap aluminum or lead/batteries DIY—route sorted metals solely to licensed foundries.",
                "स्क्रैप एल्यूमीनियम या अन्य धातुओं को घर पर कभी न गलाएँ—इन्हें केवल लाइसेंस प्राप्त कारखानों को ही भेजें।",
            )
        ],
        "youtube_tutorials": [
            CURATED_YOUTUBE_VIDEOS["aluminum_hydro"],
            CURATED_YOUTUBE_VIDEOS["aluminum_cans"],
            CURATED_YOUTUBE_VIDEOS["glass_cullet"],
        ],
        "references": [
            OFFICIAL_REFS["cpcb_swm"],
            OFFICIAL_REFS["cpcb_main"],
        ],
        "en": {
            "title": "Color-Sorted Glass Cullet & Clean Metal Scrap Supply",
            "short_description": "Aggregate crushed broken glass cleanly sorted by color (clear, amber, green) alongside magnet-separated steel cans, aluminum beverage cans, and household scrap strictly for licensed industrial foundries.",
            "overview": {
                "summary_points": [
                    "Captures broken glass and metal packaging cleanly by upgrading simple unsorted scrap into high-grade foundry feedstocks.",
                    "Educational & aggregation supply ONLY—strictly forbids dangerous backyard aluminum/metal charcoal smelting or lead melting!",
                    "Explains why ceramic coffee mugs, oven Pyrex, window mirror glass, and pressurized spray cans contaminate recycling furnaces cleanly.",
                ],
                "detailed_explanation": "Container-glass recyclers reject truckloads contaminated with heat-resistant Pyrex baking dishes, ceramic stoneware, stones, or mixed metals because ceramic bits create weak spots inside brand-new glass bottles. Similarly, clean magnet separation distinguishes aluminum cans cleanly from tin-coated steel food cans.",
            },
            "materials_required": {
                "points": [
                    "Broken or un-reusable food/drink container glass sorted strictly into Flint (Clear), Amber (Brown), and Emerald Green cullet",
                    "Dry aluminum beverage cans (UBC), foil containers (clean food-free), and steel tin food cans checked cleanly with a hand magnet",
                    "EXCLUDE strictly: CRT TV glass (leaded!), Pyrex, ceramics/porcelain, CFL mercury bulbs, and pressurized aerosol canisters",
                ],
                "detailed_explanation": "Never accept discarded lead-acid batteries or pressurized LPG/refrigerant spray canisters inside general household metal yards!",
            },
            "products_services": {
                "points": [
                    "De-capped, color-sorted clean glass cullet drums for registered glass container mills",
                    "Magnetically clean aluminum-only compressed bags/bales separated from steel food cans",
                    "Compliant glass & metal clean-pickup partnership for hotels, weddings, and municipal MRFs",
                ],
                "detailed_explanation": "Clean hospitality bottle sorting (banquet bars/hotels generate crisp clear/green lots) keeps contamination near zero.",
            },
            "skills_required": {
                "points": [
                    "Using strong neodymium sorting magnets cleanly to distinguish aluminum vs tin-steel food cans immediately",
                    "Color separation and strict contaminant spotting (Pyrex/ceramic/mirror/lightbulb exclusion!)",
                    "Heavy safe lifting, shard safety discipline, and fair calibrated weighbridge tracking",
                ],
                "detailed_explanation": "Training collectors why even a single ceramic tea cup spoils tons of clear cullet transforms buyer acceptance rates cleanly.",
            },
            "tools_equipment": {
                "points": [
                    "Steel lidded storage drums (distinctly labeled Clear / Green / Amber Cullet, Aluminum, Tin-Steel)",
                    "Strong hand magnet on cord, heavy Kevlar/leather puncture-resistant gloves, steel-toe boots, safety glasses",
                    "Calibrated platform scale, manual aluminum can crusher (mounted safely on wall—adult supervised)",
                ],
                "detailed_explanation": "Keep ZERO DIY crucible furnaces, torches, or metal grinders in neighborhood aggregation centers.",
            },
            "safe_process": {
                "steps": [
                    "Receive hotel/household glass and metal waste safely onto swept concrete pads wearing goggles, steel-toe boots, and cut-resistant gloves.",
                    "Inspect strictly to reject hazardous bulbs, pressurized spray cans, ceramics, mirrors, and batteries to special channels.",
                    "Separate intact reusable jars first cleanly (Option 18), then remove plastic/metal caps cleanly and place broken container glass into covered steel color drums (NEVER crush dry loose glass bare-handed outside enclosed drums!).",
                    "Pass all food/drink metal cans over strong sorting magnets: steel/tin sticks -> Steel drum; non-magnetic -> dry-empty Aluminum UBC drum (optionally wall-flattened safely).",
                    "Weigh cleanly and ship directly to licensed SPCB/CPCB-compliant glass mills or registered metal foundries.",
                ],
                "detailed_explanation": "Never crush glass dry in open winds without dust masks and enclosed bins; keep drums lidded tightly until truck tipping.",
            },
            "business_model": {
                "points": [
                    "Hospitality & event banquet clean glass/metal contract recovery + resale to licensed industrial aggregators/foundries",
                    "Color-graded cullet hub serving regional glass-bottle plants cleanly",
                ],
                "detailed_explanation": "Restaurants and catering halls often gladly grant reliable regular glass pickup access in exchange for tidy swept bin service.",
            },
            "estimated_investment": {
                "points": [
                    "Low–Medium capital: thick lidded steel drums, heavy PPE (goggles, gloves, steel-toe boots), hand magnets, weighing scale, and dry concrete yard/cart",
                    "Confirm current local industrial foundry purchase grades, transport truck costs, and cullet color premiums locally",
                ],
                "detailed_explanation": "Aluminum UBC scrap pays strictly by dry clean weight—verify clean local foundry/aggregator requirements first.",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "Clean unmixed aluminum (no iron bolts/water inside cans!) holds drastically cleaner foundry yield than unsorted scrap",
                    "Color-separated glass cullet avoids hefty mixed-cullet price deductions or buyer rejection",
                ],
                "profit_assumptions": [
                    "Glass is very dense/heavy per rupee/kg—transport truck distance dominates profit viability! Source and deliver within regional radius cleanly",
                    "Include durable PPE gloves/boots and drum replacements honestly",
                ],
                "detailed_explanation": "Model actual regional truck distance, drum setup, and verified mill quotes in the calculator below.",
            },
            "potential_customers": {
                "points": [
                    "Licensed glass bottle/container manufacturing mills using furnace cullet",
                    "Authorized secondary aluminum and steel induction foundries",
                    "Banquet venues, hotels, and bulk residential estates needing safe shard pickup",
                ],
                "detailed_explanation": "Check industrial foundry SPCB/environmental licenses openly before establishing regular supply contracts.",
            },
            "environmental_benefits": {
                "points": [
                    "Recycling aluminum cans saves vast industrial electricity compared to bauxite ore refining",
                    "Glass cullet lowers furnace melting temperatures, saving fossil fuel and silica sand mining",
                    "Eliminates razor-sharp roadside glass litter cleanly",
                ],
                "detailed_explanation": "Metals and glass recycle repeatedly in regulated mills without losing base atomic strength.",
            },
            "faqs": [
                {
                    "q": "Can crushed drinking cups, Pyrex lids, or window mirrors mix with jam bottle glass cullet?",
                    "a": "No! Heat-treated Pyrex, ceramic mugs, frosted tempered windshields, and silvered mirrors have different melting temperatures/chemicals and ruin bottle glass batches.",
                },
                {
                    "q": "Can entrepreneurs melt aluminum cans cleanly in charcoal backyard buckets?",
                    "a": "NEVER. Backyard molten metal DIY pits cause devastating burn explosions (especially if 1 drop of moisture hits molten aluminum!) and emit toxic can-coating paint fumes. Supply sorted metal strictly to licensed foundries!",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "STRICTLY zero backyard smelting/torching/melting of scrap metals, lead, or pressurized spray cylinders",
                    "Exclude fluorescent bulbs (mercury!), CRT glass, ceramic/Pyrex, and car/lithium batteries completely from standard scrap drums",
                    "Mandatory heavy puncture/cut-resistant gloves, eye goggles, steel-toe boots, and covered heavy steel drums for broken glass",
                    "Verify municipal scrap-yard zoning, weights/measures scale stamping, SPCB rules, and adult-only staffing cleanly",
                ],
                "regulatory_notes": "Follow CPCB Solid Waste & Hazardous/E-Waste boundary exclusions strictly so dangerous items stay separate.",
                "detailed_explanation": "Keep first-aid sterile wound kits and tetanus coverage active for all scrap collection personnel.",
            },
        },
        "hi": {
            "title": "रंग-छँटा कांच कलेट व स्वच्छ धातु स्क्रैप आपूर्ति",
            "short_description": "रंग के अनुसार (साफ़, भूरा, हरा) छंटे टूटे कांच और चुंबक से अलग किए स्टील डिब्बों व एल्यूमीनियम कैन को केवल लाइसेंस प्राप्त औद्योगिक भट्ठियों तक पहुँचाने की इकाई।",
            "overview": {
                "summary_points": [
                    "सामान्य मिश्रित कबाड़ के बजाय रंग-आधारित स्वच्छ कांच व चुंबक-पृथक्कृत धातु को उच्च-ग्रेड भट्ठी कच्चा माल बनाता है।",
                    "केवल संग्रहण व छंटाई मार्गदर्शन—घर या गली में कोयले की भट्ठी से एल्यूमीनियम/धातु गलाने पर सख़्त रोक!",
                    "समझाता है कि चीनी-मिट्टी कप, पायरेक्स, दर्पण व स्प्रे कैन रीसाइक्लिंग भट्ठी को कैसे खराब करते हैं।",
                ],
                "detailed_explanation": "कांच बोतल कारखाने यदि टूटे कांच में सिरेमिक कप, पत्थर या पायरेक्स कटोरी देखें तो पूरा ट्रक अस्वीकार कर देते हैं। इसी तरह मज़बूत चुंबक एल्यूमीनियम कैन को टिन-स्टील डिब्बों से तुरंत अलग कर देता है।",
            },
            "materials_required": {
                "points": [
                    "खाद्य/पेय की साफ़, भूरी (Amber) व हरी कांच बोतलों के अलग किए कलेट",
                    "सूखे एल्यूमीनियम पेय कैन (UBC), साफ़ एल्यूमीनियम फॉयल और चुंबक से परखे स्टील डिब्बे",
                    "पूर्ण वर्जित: CRT टीवी कांच (सीसायुक्त!), पायरेक्स, सिरेमिक, CFL पारा बल्ब और दबावयुक्त एरोसोल कैन",
                ],
                "detailed_explanation": "सामान्य धातु स्क्रैप क्षेत्र में कभी सीसा-एसिड कार बैटरी या गैस/रेफ्रिजरेंट सिलेंडर स्वीकार न करें!",
            },
            "products_services": {
                "points": [
                    "ढक्कन-मुक्त व रंग-वार साफ़ कांच कलेट ड्रम (पंजीकृत कांच मिलों हेतु)",
                    "स्टील डिब्बों से अलग किए गए साफ़ एल्यूमीनियम पेय कैन के बंडल",
                    "होटल, बैंक्वेट व आवासीय परिसरों के लिए सुरक्षित कांच-धातु उठाव सेवा",
                ],
                "detailed_explanation": "होटलों व विवाह मंडपों से एकल रंग की साफ़ बोतलों का संग्रहण न्यूनतम अशुद्धि के साथ बेहतर गुणवत्ता देता है।",
            },
            "skills_required": {
                "points": [
                    "एल्यूमीनियम व टिन-स्टील डिब्बों की तत्काल पहचान हेतु शक्तिशाली छंटाई चुंबक का उपयोग",
                    "रंग विभाजन व अशुद्धि पहचान (पायरेक्स, सिरेमिक, बल्ब व दर्पण तुरंत अलग करना)",
                    "नुकीले कांच को सुरक्षित उठाने का अनुशासन व कैलिब्रेटेड तराजू तौल",
                ],
                "detailed_explanation": "संग्रहकर्ताओं को यह सिखाना कि एक चीनी-मिट्टी का कप टन भर कांच खराब कर देता है, मिल स्वीकृति दर बहुत बढ़ाता है।",
            },
            "tools_equipment": {
                "points": [
                    "ढक्कन वाले मज़बूत स्टील ड्रम (स्पष्ट लेबल: साफ़/हरा/भूरा कांच, एल्यूमीनियम, स्टील)",
                    "डोरी बंधा तेज़ चुंबक, कट/पंचर रोधी केवलर या चमड़े के दस्ताने, स्टील-टो जूते व सुरक्षा चश्मा",
                    "सत्यापित प्लेटफॉर्म कांटा और दीवार पर लगा मैनुअल कैन क्रशर (केवल वयस्क देखरेख)",
                ],
                "detailed_explanation": "मोहल्ले के संग्रहण केंद्र में कोई भी घरेलू भट्ठी, वेल्डिंग टॉर्च या धातु गलाने की कड़ाही बिल्कुल न रखें।",
            },
            "safe_process": {
                "steps": [
                    "सुरक्षा चश्मा, स्टील-टो जूते व मोटे दस्ताने पहनकर पक्के फर्श पर कांच व धातु प्राप्त करें।",
                    "सख़्त जांच कर ट्यूबलाइट, सिरेमिक, दर्पण, बैटरियाँ व स्प्रे कैन तुरंत विशेष सुरक्षित बिन में अलग करें।",
                    "पहले साबुत पुनः उपयोगी जार अलग रखें; फिर ढक्कन हटाकर टूटे कांच को बंद रंग-वार स्टील ड्रम में रखें (बाहर खुले में सूखा कांच कभी न कूटें!)।",
                    "सभी धातु डिब्बों पर चुंबक घुमाएँ: जो चिपके वह स्टील ड्रम में और अचुंबकीय सूखे कैन एल्यूमीनियम ड्रम में।",
                    "तौलकर सीधे लाइसेंस प्राप्त SPCB/CPCB कांच मिलों या पंजीकृत धातु फाउंड्रियों को भेजें।",
                ],
                "detailed_explanation": "खुली हवा में बिना मास्क व बंद ड्रम के कभी सूखा कांच न तोड़ें ताकि सिलिका/कांच धूल फेफड़ों में न जाए।",
            },
            "business_model": {
                "points": [
                    "होटल/बैंक्वेट स्वच्छ कांच-धातु रिकवरी अनुबंध और पंजीकृत फाउंड्री/मिलों को बिक्री",
                    "क्षेत्रीय कांच कारखानों के लिए विश्वसनीय रंग-छँटा कलेट केंद्र",
                ],
                "detailed_explanation": "नियमित साफ़ कंटेनर उठाव सेवा देने पर होटल व केटरर भरोसेमंद नियमित कांच आपूर्ति देते हैं।",
            },
            "estimated_investment": {
                "points": [
                    "निम्न–मध्यम पूँजी: मोटे स्टील ड्रम, भारी सुरक्षा PPE (जूते, दस्ताने, चश्मा), चुंबक, तराजू व पक्का यार्ड",
                    "अनुमान लगाने से पहले स्थानीय फाउंड्री खरीद ग्रेड, ट्रक भाड़ा व अलग रंग कलेट दरें सीधे पता करें",
                ],
                "detailed_explanation": "एल्यूमीनियम स्क्रैप सूखे व शुद्ध भार पर परखा जाता है—सुनिश्चित करें कि डिब्बों में पानी या लोहे के स्क्रू न हों।",
            },
            "revenue_and_expense": {
                "revenue_points": [
                    "लोहा व नमी रहित शुद्ध एल्यूमीनियम बिना छँटे कबाड़ की तुलना में अधिक स्वच्छ फाउंड्री स्वीकृति पाता है",
                    "रंग-छँटा कांच कलेट मिश्रित कांच पर लगने वाली कटौती या अस्वीकृति से बचाता है",
                ],
                "profit_assumptions": [
                    "कांच वजन में बहुत भारी होता है—इसलिए ट्रक दूरी खर्च लाभप्रदता तय करता है! स्थानीय दायरा चुनें",
                    "मज़बूत सुरक्षा दस्ताने, जूते व ड्रम बदल खर्च ईमानदारी से जोड़ें",
                ],
                "detailed_explanation": "नीचे कैलकुलेटर में अपने क्षेत्र की ट्रक ढुलाई, सुरक्षा गियर व सत्यापित मिल खरीद भाव दर्ज करें।",
            },
            "potential_customers": {
                "points": [
                    "भट्ठी कलेट उपयोग करने वाली लाइसेंस प्राप्त कांच बोतल मिलें",
                    "अधिकृत द्वितीयक एल्यूमीनियम व स्टील इंडक्शन फाउंड्रियाँ",
                    "सुरक्षित कांच निपटान चाहने वाले होटल व बड़े आवासीय परिसर",
                ],
                "detailed_explanation": "आपूर्ति समझौते से पहले मिल व फाउंड्री के पर्यावरणीय SPCB लाइसेंस अवश्य जांचें।",
            },
            "environmental_benefits": {
                "points": [
                    "बॉक्साइट अयस्क से नया एल्यूमीनियम बनाने के मुकाबले भारी औद्योगिक बिजली की बचत",
                    "कांच कलेट मिलाने से भट्ठी का गलनांक घटता है और सिलिका रेत खनन बचता है",
                    "सड़कों व ढेरों में नुकीले कांच से होने वाली खतरनाक चोटों में कमी",
                ],
                "detailed_explanation": "कांच और धातु बिना गुण खोए अधिकृत कारखानों में अनगिनत बार रीसायकल किए जा सकते हैं।",
            },
            "faqs": [
                {
                    "q": "क्या सिरेमिक कप, पायरेक्स ढक्कन या आईना बोतल के कांच में मिल सकता है?",
                    "a": "नहीं! पायरेक्स, चीनी-मिट्टी, कार विंडशील्ड व चांदी परत वाले दर्पण अलग तापमान पर पिघलते हैं और बोतल कांच बैच को खराब कर देते हैं।",
                },
                {
                    "q": "क्या उद्यमी घर के पिछवाड़े कोयले की अंगीठी में एल्यूमीनियम कैन पिघला सकते हैं?",
                    "a": "कभी नहीं। घरेलू पिघली धातु में एक बूंद नमी से जानलेवा विस्फोट हो सकता है व पेंट से जहरीला धुआँ निकलता है। छँटी धातु केवल लाइसेंस प्राप्त फाउंड्री को दें!",
                },
            ],
            "safety_and_regulations": {
                "points": [
                    "घर पर किसी भी धातु गलाने, टॉर्च से काटने, सीसा या स्प्रे सिलेंडर तोड़ने पर सख़्त रोक",
                    "CFL बल्ब (पारा!), CRT कांच, सिरेमिक व बैटरियों को सामान्य स्क्रैप ड्रम से पूरी तरह दूर रखें",
                    "टूटे कांच के लिए अनिवार्य कट-रोधी दस्ताने, सुरक्षा चश्मा, स्टील-टो जूते और बंद स्टील ड्रम",
                    "नगर स्क्रैप-यार्ड ज़ोनिंग, बाट-माप सत्यापित तराजू, SPCB नियम व केवल वयस्क स्टाफ सुनिश्चित करें",
                ],
                "regulatory_notes": "खतरनाक व ई-कचरे को अलग रखने हेतु CPCB ठोस व विशेष अपशिष्ट सीमा नियमों का सख़्त पालन करें।",
                "detailed_explanation": "सभी संग्रहण कर्मियों के लिए कार्यस्थल पर प्राथमिक चिकित्सा किट और टिटनेस सुरक्षा अद्यतन रखें।",
            },
        },
    },
]
