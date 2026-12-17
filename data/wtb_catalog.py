"""
data/wtb_catalog.py - Categories, verified references, and curated YouTube videos
for SMSI's "Waste to Business" ("Turn Waste Into Opportunity.") knowledge hub.

Important content integrity rules followed across this dataset:
1. Every category and opportunity stores full English ('en') and Hindi ('hi') copy.
2. No invented market sizes, fixed selling prices, income promises, or fake success stories.
3. Images point strictly to SMSI CC BY 4.0 vector illustrations in static/images/waste-to-business/.
4. YouTube tutorials contain only links verified live via YouTube oEmbed on 2026-12-17.
5. All Indian regulatory & safety notes follow CPCB / MoEF&CC guidance cleanly without
   unsupported legal claims or DIY hazardous instructions.
"""

from __future__ import annotations

VERIFIED_DATE = "2026-12-17"

ALLOWED_DIFFICULTIES = ("beginner", "intermediate", "advanced")
ALLOWED_INVESTMENTS = ("low", "medium", "high")

# Verified live official environmental & MSME references (HTTP 200 checked 2026-12-17)
OFFICIAL_REFS = {
    "cpcb_main": {
        "organization": "Central Pollution Control Board (CPCB India)",
        "url": "https://cpcb.gov.in/",
        "title": {
            "en": "Central Pollution Control Board (CPCB) — Waste Management Divisions & Guidelines",
            "hi": "केंद्रीय प्रदूषण नियंत्रण बोर्ड (CPCB) — कचरा प्रबंधन प्रभाग एवं दिशानिर्देश",
        },
    },
    "cpcb_swm": {
        "organization": "Central Pollution Control Board (CPCB India)",
        "url": "https://swm.cpcb.gov.in/",
        "title": {
            "en": "CPCB Solid Waste Management Rules & Portal",
            "hi": "CPCB ठोस कचरा प्रबंधन नियम और पोर्टल",
        },
    },
    "cpcb_pwm": {
        "organization": "Central Pollution Control Board (CPCB India)",
        "url": "https://pwm.cpcb.gov.in/",
        "title": {
            "en": "CPCB Plastic Waste Management (PWM) & EPR Registration Portal",
            "hi": "CPCB प्लास्टिक कचरा प्रबंधन (PWM) एवं EPR पंजीकरण पोर्टल",
        },
    },
    "cpcb_ewaste": {
        "organization": "Central Pollution Control Board (CPCB India)",
        "url": "https://eprewastecpcb.in/",
        "title": {
            "en": "CPCB Centralized E-Waste (Management) Rules & EPR Portal",
            "hi": "CPCB केंद्रीकृत ई-कचरा प्रबंधन नियम और EPR पोर्टल",
        },
    },
    "msme_india": {
        "organization": "Ministry of Micro, Small & Medium Enterprises (Govt. of India)",
        "url": "https://msme.gov.in/",
        "title": {
            "en": "Ministry of MSME — Enterprise Schemes, Khadi/Coir Boards & Artisan Support",
            "hi": "सूक्ष्म, लघु और मध्यम उद्यम मंत्रालय (MSME) — उद्यम एवं कारीगर सहायता योजनाएँ",
        },
    },
    "unep_swm": {
        "organization": "UN Environment Programme (UNEP)",
        "url": "https://www.unep.org/en/solid-waste-management",
        "title": {
            "en": "UNEP — Solid Waste Management & Resource Efficiency Guidance",
            "hi": "संयुक्त राष्ट्र पर्यावरण कार्यक्रम (UNEP) — ठोस कचरा प्रबंधन मार्गदर्शन",
        },
    },
    "basel_conv": {
        "organization": "Basel Convention Secretariat",
        "url": "https://www.basel.int/",
        "title": {
            "en": "Basel Convention — Environmentally Sound Management of Hazardous & E-Waste",
            "hi": "बेसल कन्वेंशन — खतरनाक और ई-कचरे का पर्यावरण अनुकूल प्रबंधन",
        },
    },
}

# Verified live YouTube tutorials (resolved & verified via YouTube oEmbed 200 OK on 2026-12-17)
CURATED_YOUTUBE_VIDEOS = {
    "vermi_discover": {
        "url": "https://www.youtube.com/watch?v=wpi6_knayVk",
        "title": "How to make Vermicompost At Home",
        "channel": "Discover Agriculture",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Covers home/small-bed organic bedding setup, moisture checks, introducing composting earthworms, and harvesting dark finished compost.",
            "hi": "घर या छोटे बेड में जैविक परत बनाने, नमी जाँचने, केंचुए डालने और तैयार वर्मीकम्पोस्ट निकालने की प्रक्रिया समझाता है।",
        },
    },
    "vermi_hindi": {
        "url": "https://www.youtube.com/watch?v=sp9w32rS-FE",
        "title": "घर बैठे फ्री में वर्मीकम्पोस्ट कैसे बनाएं | How To Make Vermicompost At Home | Vermicompost In Hindi",
        "channel": "SANDHU AGROFARM",
        "language": "Hindi",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Hindi demonstration showing low-cost cow-dung cooling, shade protection, watering frequency, and harvesting worms cleanly.",
            "hi": "गोबर को ठंडा करने, छाया व्यवस्था, नियमित पानी छिड़काव और वर्मीकम्पोस्ट तैयार करने का सरल हिंदी प्रशिक्षण।",
        },
    },
    "vermi_icar_sikkim": {
        "url": "https://www.youtube.com/watch?v=U-dhHeP_p4o",
        "title": "Vermi-compost training #ICARNEH#Govt of Sikkim",
        "channel": "ICAR Research Complex for NEH Region Sikkim Centre",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Institutional ICAR field demonstration on layering dry farm residue with cured dung and covering beds with breathable jute cloth.",
            "hi": "ICAR विशेषज्ञों द्वारा सूखे कृषि अवशेष, पुराने गोबर की परतों और जूट से ढकने का क्षेत्र प्रशिक्षण।",
        },
    },
    "vermi_bau": {
        "url": "https://www.youtube.com/watch?v=f77roCXuqg4",
        "title": "कैसे बनाएं संवर्धित वर्मीकम्पोस्ट || How to Make Enriched Vermicompost",
        "channel": "Bihar Agricultural University Sabour",
        "language": "Hindi",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "University guidance in Hindi on scientific compost nutrient balance, contamination checks, and clean storage practices.",
            "hi": "कृषि विश्वविद्यालय द्वारा वैज्ञानिक पोषण संतुलन, अशुद्धि जाँच और स्वच्छ भंडारण पर हिंदी मार्गदर्शन।",
        },
    },
    "vermi_icar_podcast": {
        "url": "https://www.youtube.com/watch?v=ICB9iEmWGZM",
        "title": "EP - 21 || Podcast on \"Vermicompost\" || ICAR RC NEH Umiam",
        "channel": "ICAR RC NEH_Podcast",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "ICAR soil researchers explain composting pit site selection, avoiding fresh hot manure, and soil health benefits.",
            "hi": "ICAR मृदा वैज्ञानिकों द्वारा कम्पोस्ट स्थान चयन, ताजे गोबर से बचाव और मृदा लाभों की व्याख्या।",
        },
    },
    "kitchen_compost_hindi": {
        "url": "https://www.youtube.com/watch?v=iC9jm_HQyC8",
        "title": "How to make Vermi Compost at home | रसोई के कचरे से वर्मी खाद बनाने की कंप्लीट जानकारी",
        "channel": "PRAKRITI's Garden",
        "language": "Hindi",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Hindi walkthrough on turning clean kitchen vegetable trimmings and dry brown leaves into screened container compost for urban gardens.",
            "hi": "रसोई के सब्ज़ी छिलकों और सूखे पत्तों से गमलों व बगीचों हेतु स्वच्छ वर्मी खाद बनाने की हिंदी जानकारी।",
        },
    },
    "flower_csir_ssec": {
        "url": "https://www.youtube.com/watch?v=BJuNTcjczbI",
        "title": "Turning Temple Floral Waste into Fragrance | Mrs. Thanuja Balasudaram, SSEC | Sustainable Innovation",
        "channel": "Sumeet Elko",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Explains collecting, sorting, shade-drying flower petals without mold, and rolling natural herbal incense products safely.",
            "hi": "पूजा-अर्चना के फूलों की छंटाई, फफूंदी से बचाकर छाया में सुखाने और प्राकृतिक धूप-अगरबत्ती बनाने की प्रक्रिया।",
        },
    },
    "flower_kisan_tak": {
        "url": "https://www.youtube.com/watch?v=AOQvy6ndlXg",
        "title": "Agarbatti Making: मंदिर में चढ़ाए गए फूलों से बनाई जा रही है अगरबत्ती, जानें पूरा प्रोसेस| Kisan Tak",
        "channel": "Kisan Tak",
        "language": "Hindi",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Hindi field report illustrating how flower sorting, dehydration, gentle pulverizing, and clean molding build local livelihood groups.",
            "hi": "मंदिरों के फूलों को सुखाने, पीसने और प्राकृतिक अगरबत्ती बनाने से जुड़े स्थानीय आजीविका मॉडल की हिंदी रिपोर्ट।",
        },
    },
    "notebook_recycled": {
        "url": "https://www.youtube.com/watch?v=P1AOMGY7-C8",
        "title": "Make NOTEBOOKS with RECYCLED packaging PAPER! 📓 Easy binding and full tutorial!",
        "channel": "Carlo Pavan",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Demonstrates trimming clean scrap sheets and packaging cardboard covers and hand-stitching durable recycled notebooks safely.",
            "hi": "साफ़ अनुपयोगी कागज़ और गत्ते के कवर काटकर हाथ से टिकाऊ पुनर्नवीनीकृत नोटबुक सिलाई करने का ट्यूटोरियल।",
        },
    },
    "paper_bag_shg": {
        "url": "https://www.youtube.com/watch?v=jaR1QFNbdV0",
        "title": "Paper bags making process : Showcased by an SHG woman in India",
        "channel": "Kakati Media",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Real Indian Self-Help Group demonstration showing creasing, folding, cardboard base strengthening, and string handle fitting.",
            "hi": "भारतीय स्वयं सहायता समूह (SHG) द्वारा कागज़ मोड़ने, तल मजबूत करने और डोरी हैंडल लगाने का प्रदर्शन।",
        },
    },
    "paper_bag_easy": {
        "url": "https://www.youtube.com/watch?v=N9AlWqb5qdQ",
        "title": "How to Make a Paper Bag – Paper Bag Making Tutorial 'Very Easy'",
        "channel": "CreationLover",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Clear step-by-step measurement and gusset folding sequence using thick kraft or clean recycled paper sheets.",
            "hi": "मोटे क्राफ्ट या साफ पुनर्नवीनीकृत कागज़ से नाप लेकर गसेट मोड़ और हैंडल वाले बैग बनाने की चरणबद्ध विधि।",
        },
    },
    "kvic_handmade_paper": {
        "url": "https://www.youtube.com/watch?v=PF_G41QQv_A",
        "title": "Monpa Handmade Paper | Khadi and village industries commission (KVIC) | Veranda IAS",
        "channel": "Veranda IAS TAMIL & ENGLISH",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Educational overview of KVIC-supported traditional pulping, screening, and air-drying craft into thick handmade sheets.",
            "hi": "KVIC द्वारा समर्थित पारंपरिक लुगदी, जाली छनाई और प्राकृतिक सुखाई से हस्तनिर्मित कागज़ बनाने का परिचय।",
        },
    },
    "cloth_bag_hindi": {
        "url": "https://www.youtube.com/watch?v=yCd33AxY-vI",
        "title": "How to make cloth bag at home/easy tutorial/diy bag in Hindi step by step from old cloths/best from",
        "channel": "colourful threads",
        "language": "Hindi",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Hindi sewing demonstration cutting clean unused/old household fabrics cleanly into stitched shopping totes.",
            "hi": "पुराने या बचे हुए साफ़ कपड़ों की कटाई और सिलाई से मज़बूत बाज़ार थैले बनाने का आसान हिंदी ट्यूटोरियल।",
        },
    },
    "tote_bag_sew": {
        "url": "https://www.youtube.com/watch?v=mE7h4pg02vY",
        "title": "STEP BY STEP!! DIY TOTE BAG SEWING TUTORIAL | DIY Cloth Bag Cutting and Stitching | DIY Bag Making",
        "channel": "My Passion Crafts",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Shows boxed corners, clean seam allowances, and strap reinforcement to increase carry-bag durability.",
            "hi": "मजबूत सिलाई पट्टी और हैंडल जोड़कर लंबे समय तक चलने वाले कपड़े के टोट बैग बनाने की विधि।",
        },
    },
    "tote_upcycle_apparel": {
        "url": "https://www.youtube.com/watch?v=_5AeOAbTz_0",
        "title": "DIY TOTE BAG - Step By Step Easy Sewing Tutorial | Clothes Bag Cutting and Stitching | Shopping bag",
        "channel": "My Passion Crafts",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Clean cutting layout and flat-seam stitching methods reusable across repaired denim pockets, aprons, and utility carryalls.",
            "hi": "सपाट सिलाई और स्वच्छ कटिंग तकनीक जिससे पुराने डेनिम व कपड़ों से एप्रन व उपयोगी थैले बनाए जा सकते हैं।",
        },
    },
    "plastic_mrf": {
        "url": "https://www.youtube.com/watch?v=NYux4-KIY1o",
        "title": "How Recycling Works: Behind the Scenes at the MRF",
        "channel": "CSWD",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Inside look at how dry mixed recyclables are graded by polymer stream and baled strictly for mechanical recyclers.",
            "hi": "मटेरियल रिकवरी सुविधा (MRF) में सूखे कचरे की छंटाई और अधिकृत पुनर्चक्रण हेतु बंडल बनाने की प्रक्रिया।",
        },
    },
    "aluminum_hydro": {
        "url": "https://www.youtube.com/watch?v=chIFt2A9MRI",
        "title": "How Is Aluminium Recycled?",
        "channel": "Hydro",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Industrial tour explaining why clean sorted metal scrap saves primary energy only inside proper industrial foundries.",
            "hi": "साफ़ अलग किया गया एल्यूमीनियम स्क्रैप केवल प्रमाणित औद्योगिक भट्टियों में ही ऊर्जा बचाते हुए रीसायकल क्यों होता है।",
        },
    },
    "aluminum_cans": {
        "url": "https://www.youtube.com/watch?v=PR5mykiFzN4",
        "title": "Can Aluminum Cans Be Recycled? - (The Truth might surprise you)",
        "channel": "JerryRigEverything",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Visualizes alloy contamination rules and why beverage cans must stay free of dirt and mixed ferrous scrap.",
            "hi": "धातु मिश्रण संदूषण से बचने और पेय डिब्बों को स्वच्छ अलग रखकर रीसायकलर्स तक पहुँचाने के नियम।",
        },
    },
    "glass_cullet": {
        "url": "https://www.youtube.com/watch?v=18oxQkP4qQ0",
        "title": "How do we recycle glass?",
        "channel": "Strategic Materials",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Explains color sorting (clear, amber, green), removing ceramic/lid contaminants, and industrial cullet processing.",
            "hi": "कांच को रंग (सफेद, हरा, भूरा) के आधार पर अलग करने, ढक्कन हटाने और औद्योगिक कलट प्रोसेसिंग की जानकारी।",
        },
    },
    "coir_pith_compost": {
        "url": "https://www.youtube.com/watch?v=iogmJr0hGfU",
        "title": "Lesson for composting of coir pith",
        "channel": "TheCoirboard",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Official Coir Board India training on curing raw coconut coir pith to lower salts and prepare horticultural compost.",
            "hi": "नारियल जटा (कॉयर पिथ) से अतिरिक्त लवण घटाकर पौधों के लिए सुरक्षित कम्पोस्ट बनाने का आधिकारिक कॉयर बोर्ड प्रशिक्षण।",
        },
    },
    "coir_growing_media": {
        "url": "https://www.youtube.com/watch?v=ywO1JeJW7NM",
        "title": "Coir Pith:- properties as growing Media",
        "channel": "TheCoirboard",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Explains water retention, porosity, EC/pH preparation, and nursery applications of processed coir pith blocks.",
            "hi": "प्रसंस्कृत कॉयर पिथ की जल-धारण क्षमता, छिद्रता और नर्सरी उपयोग के वैज्ञानिक गुणों की व्याख्या।",
        },
    },
    "coir_livelihood_dd": {
        "url": "https://www.youtube.com/watch?v=jpP3rUl9Ook",
        "title": "Know about the Coir as Livelihood source at IITF-2021",
        "channel": "Doordarshan National",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Doordarshan National showcase of value-added coconut coir products, mats, ropes, and rural MSME livelihoods.",
            "hi": "दूरदर्शन द्वारा नारियल जटा से चटाई, रस्सी, गमले और ग्रामीण MSME आजीविका उत्पादों का प्रदर्शनी विवरण।",
        },
    },
    "ewaste_karo_sambhav": {
        "url": "https://www.youtube.com/watch?v=tvL4hQEJD-I",
        "title": "Season 3, Episode 07-  E-Waste Recycling: Moving from Challenges to Solutions",
        "channel": "Karo Sambhav",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Explains formal e-waste collection under India's EPR model and why dismantling must occur only in licensed facilities.",
            "hi": "भारत के EPR मॉडल के अंतर्गत अधिकृत ई-कचरा संग्रहण और केवल लाइसेंस प्राप्त संयंत्रों में रीसाइक्लिंग क्यों आवश्यक है।",
        },
    },
    "ewaste_epr_portal": {
        "url": "https://www.youtube.com/watch?v=iSdwLjYFYJk",
        "title": "How to Get EPR E-Waste Registration Process | CPCB EPR Portal | EPR Certificate India 2025",
        "channel": "Global Solution",
        "language": "Hindi / English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Walks through official CPCB E-Waste EPR portal registration principles and compliance documentation for authorized entities.",
            "hi": "CPCB ई-कचरा EPR पोर्टल पर अधिकृत संग्रहण/पुनर्चक्रण संस्थाओं के पंजीकरण एवं नियमों की चरणबद्ध जानकारी।",
        },
    },
    "plastic_planter_jute": {
        "url": "https://www.youtube.com/watch?v=PsvQIr5MKkk",
        "title": "Turn recycled plastic buckets into jute baskets and plant pots with these tips",
        "channel": "DiY BiGBooM",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Demonstrates cold cleaning sturdy discarded plastic buckets and wrapping/finishing them into reusable planters without heat bending.",
            "hi": "पुरानी प्लास्टिक बाल्टियों को बिना गर्म किए साफ़ करके जूट रस्सी व पौध गमलों में बदलने की सुरक्षित विधि।",
        },
    },
    "plastic_bucket_planter": {
        "url": "https://www.youtube.com/watch?v=-mCPcjGG22A",
        "title": "How to Make a Chic Flower Planter from a Plastic Bucket | Make Yourself",
        "channel": "Make Yourself ",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Shows surface preparation, drainage hole drilling safely without heat fumes, and decorative finishing on rigid HDPE buckets.",
            "hi": "कठोर प्लास्टिक बाल्टी में सुरक्षित जल-निकासी छेद, सतह तैयारी व टिकाऊ सजावटी गमला निर्माण दर्शाता है।",
        },
    },
    "glass_jar_clean_kristina": {
        "url": "https://www.youtube.com/watch?v=XfWV3rgla7U",
        "title": "How to Clean Labels from Glass Jars to Reuse in the Kitchen ♻️",
        "channel": "Plant Powered with Kristina",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Explains removing adhesive residue safely from household glass jars with warm water and baking soda for zero-waste refill use.",
            "hi": "गर्म पानी व बेकिंग सोडा से घरेलू कांच के जार के लेबल व गोंद हटाकर पुनः उपयोग हेतु तैयार करने की सुरक्षित विधि।",
        },
    },
    "glass_jar_labels_kellogg": {
        "url": "https://www.youtube.com/watch?v=dIUTLxuJWBI",
        "title": "The Fastest and Easiest Way to Remove Labels From Jars",
        "channel": "Kathryn Kellogg",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Shows gentle adhesive softening and hygienic scrubbing steps for prepping sound glass jars cleanly.",
            "hi": "साबुत कांच के जार से चिपचिपा गोंद छुड़ाकर स्वच्छ भंडारण के लिए तैयार करने के सरल चरण।",
        },
    },
    "glass_bottle_jute": {
        "url": "https://www.youtube.com/watch?v=7jFWRoTLTu0",
        "title": "diy jute knotted bottle / glass bottle decoration ideas easy and simple/ best out of waste/ recycle",
        "channel": "World Of Art And Craft",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Safe intact-bottle craft covering clean jute rope wrapping and surface knotting without cutting or heating glass.",
            "hi": "कांच की बोतल को बिना काटे या जलाए जूट रस्सी व गाँठ कला से सुरक्षित सजावटी उत्पाद बनाने की विधि।",
        },
    },
    "glass_bottle_decoupage": {
        "url": "https://www.youtube.com/watch?v=geEkuipnZAk",
        "title": "Decoupage Bottle Art Tutorial For Beginners| Bottle Art| Bottle Craft Ideas By Jyoshita Ghate|",
        "channel": "Jyoshita Ghate",
        "language": "English",
        "verified_date": VERIFIED_DATE,
        "summary": {
            "en": "Step-by-step cold decoupage and water-based acrylic priming for turning whole clean glass bottles into table decor.",
            "hi": "पूरी कांच बोतल पर जल-आधारित रंग व डिकूपाज कला द्वारा सुरक्षित टेबल सजावट बनाने का प्रारंभिक ट्यूटोरियल।",
        },
    },
}


WTB_CATEGORIES: tuple[dict, ...] = (
    {
        "id": "organic-waste",
        "order": 1,
        "restricted_education_only": False,
        "image": {
            "path": "/static/images/waste-to-business/cat-organic-waste.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Diagram showing layered organic compost beds converting kitchen and flower scraps into cured humus soil.",
                "hi": "रसोई और फूलों के जैविक कचरे से परतदार कम्पोस्ट बेड द्वारा उपजाऊ खाद बनने का आरेख।",
            },
            "caption": {
                "en": "Organic bio-conversion keeps wet waste out of methane-emitting landfills.",
                "hi": "जैविक रूपांतरण गीले कचरे को लैंडफिल मीथेन उत्सर्जन से बचाता है।",
            },
        },
        "en": {
            "title": "Organic Waste",
            "intro": "Kitchen trimmings, garden prunings, cattle dung, and temple flowers represent the largest biodegradable share of municipal waste and can become valuable soil and natural aroma products cleanly.",
            "examples": ["Vegetable & fruit trimmings", "Garden leaves & lawn clippings", "Clean temple & event flower petals", "Aged dairy/farmyard manure"],
            "opportunities_overview": ["Aerobic & vermicomposting beds", "Natural floral incense cones & botanical dyes", "Screened urban potting compost blends"],
            "products_services": ["Granular vermicompost bags", "Charcoal-free floral agarbatti & dhoop cones", "Nursery soil conditioners & balcony potting mix"],
            "environmental_benefits": ["Reduces landfill methane gas", "Restores topsoil moisture and microbial life", "Diverts floral waste away from rivers and drains"],
        },
        "hi": {
            "title": "जैविक कचरा (Organic Waste)",
            "intro": "रसोई के छिलके, बगीचे की पत्तियाँ, गोबर और मंदिरों के फूल नगरपालिका कचरे का सबसे बड़ा जैव-अपघटनीय हिस्सा हैं, जिन्हें स्वच्छ रूप से खाद व प्राकृतिक उत्पादों में बदला जा सकता है।",
            "examples": ["सब्ज़ी और फल के छिलके", "सूखी पत्तियाँ व बगीचे की कटाई", "मंदिर व समारोहों के ताजे फूल", "ठंडा व पुराना गोबर"],
            "opportunities_overview": ["कम्पोस्टिंग और वर्मीकम्पोस्ट उत्पादन", "फूलों से प्राकृतिक धूपबत्ती व रंग", "शहरी गमलों के लिए छनी हुई खाद"],
            "products_services": ["पैकेटबंद वर्मीकम्पोस्ट", "रसायन-मुक्त फूल धूप/अगरबत्ती", "नर्सरी व बालकनी पॉटिंग मिक्स"],
            "environmental_benefits": ["लैंडफिल मीथेन गैस में भारी कमी", "मिट्टी की नमी और उर्वरता में सुधार", "नदियों व नालों में फूलों का कचरा जाने से रोकथाम"],
        },
    },
    {
        "id": "paper-cardboard",
        "order": 2,
        "restricted_education_only": False,
        "image": {
            "path": "/static/images/waste-to-business/cat-paper-cardboard.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Diagram showing sorted dry paper sheets converted into stitched recycled notebooks and folded carry bags.",
                "hi": "सूखे व साफ़ कागज़ की छंटाई से रीसायकल नोटबुक और कागज़ के थैले बनने का चित्रण।",
            },
            "caption": {
                "en": "Clean dry paper and offcut cardboard hold immediate craft and binding utility.",
                "hi": "साफ़ सूखे कागज़ और गत्ते की कतरनों से तुरंत उपयोगी स्टेशनरी व थैले बन सकते हैं।",
            },
        },
        "en": {
            "title": "Paper and Cardboard",
            "intro": "Single-side printed office sheets, old newspapers, brown kraft rolls, and corrugated cartons remain intact longer when kept dry, supporting low-investment stationery and plastic-alternative bag micro-units.",
            "examples": ["One-side printed office & school paper", "Clean newspapers & kraft wrapping", "Clean corrugated delivery cartons", "Press & print-shop offcuts"],
            "opportunities_overview": ["Hand-bound recycled notebooks", "Folded carry bags for local shops", "KVIC-style handmade craft paper & envelopes", "Cut corrugated gift packaging & shredded fill"],
            "products_services": ["Spiral/stitched rough notebooks", "Reinforced retail & pharmacy paper bags", "Textured greeting cards, wedding folders & gift boxes"],
            "environmental_benefits": ["Replaces thin single-use plastic carry bags", "Reduces virgin wood-pulp demand", "Conserves water & energy versus virgin pulping"],
        },
        "hi": {
            "title": "कागज और गत्ता (Paper & Cardboard)",
            "intro": "एक तरफ़ छपे कार्यालय पत्र, पुराने अखबार, क्राफ्ट पेपर और साफ़ गत्ते के डिब्बे सूखे रखे जाने पर कम लागत वाली नोटबुक, थैले और पैकेजिंग इकाइयों के लिए उपयोगी होते हैं।",
            "examples": ["एक तरफ़ उपयोग किए गए स्कूल/दफ़्तर कागज़", "साफ़ अखबार व ब्राउन क्राफ्ट पेपर", "साफ़ नालीदार गत्ते (Cartons)", "प्रिंटिंग प्रेस की कतरनें"],
            "opportunities_overview": ["रीसायकल नोटबुक बाइंडिंग", "दुकानों हेतु कागज़ के थैले", "हस्तनिर्मित स्टेशनरी व लिफाफे", "गत्ते के उपहार बॉक्स व कुशनिंग कतरन"],
            "products_services": ["सिले हुए रफ़ नोटबुक व पैड", "दवा व किराना दुकानों के कागज़ बैग", "ग्रीटिंग कार्ड व इको-गिफ्ट पैकेजिंग"],
            "environmental_benefits": ["पतले सिंगल-यूज़ प्लास्टिक बैग का सुरक्षित विकल्प", "ताज़े पेड़ों की कटाई और लुगदी पर दबाव कम होना", "नए कागज़ की तुलना में जल व ऊर्जा की बचत"],
        },
    },
    {
        "id": "textile-clothing",
        "order": 3,
        "restricted_education_only": False,
        "image": {
            "path": "/static/images/waste-to-business/cat-textile-clothing.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Diagram showing geometric fabric scraps stitched into a reusable market tote bag.",
                "hi": "कपड़ों की बची कतरनों की सिलाई से दोबारा उपयोग होने वाला बाज़ार थैला बनने का आरेख।",
            },
            "caption": {
                "en": "Tailoring offcuts and sound used garments extend textile fiber lifespan.",
                "hi": "सिलाई की बची कतरनें और साफ़ पुराने कपड़े वस्त्र रेशों की आयु कई वर्ष बढ़ाते हैं।",
            },
        },
        "en": {
            "title": "Textile and Clothing Waste",
            "intro": "Boutique tailoring scraps, deadstock bolts, and clean washed household cottons or denim offer direct tailoring micro-enterprise value—extending fiber life before downcycling or incineration.",
            "examples": ["Pre-consumer tailoring cut-pieces (katran)", "Washed old cotton saris, bedsheets & kurtas", "Sturdy worn-out denim jeans", "Unsold clean sample swatches"],
            "opportunities_overview": ["Reusable stitched grocery totes & vegetable pouches", "Clothing repair, resizing & workwear aprons", "Geometric patchwork cushion covers, rugs & gudris"],
            "products_services": ["Washable grocery & book tote bags", "Denim kitchen/workshop aprons & mending service", "Patchwork cushion covers, table runners & pot holders"],
            "environmental_benefits": ["Reduces synthetic microfiber & dye pollution from fast turnover", "Replaces disposable carry bags with durable washable cloth", "Lowers embedded water & agricultural land footprint per garment"],
        },
        "hi": {
            "title": "वस्त्र और कपड़ा कचरा (Textile & Clothing)",
            "intro": "दर्जी की दुकानों की कतरनें (कतरन), बचे हुए थान और साफ़ धुले हुए सूती या डेनिम कपड़े सीधे सिलाई सूक्ष्म-उद्यम के काम आते हैं और कपड़ों का जीवनकाल बढ़ाते हैं।",
            "examples": ["सिलाई की दुकानों की बची साफ़ कतरन", "धुली हुई पुरानी सूती साड़ियाँ व चादरें", "मज़बूत पुरानी डेनिम जींस", "बिना बिके साफ़ कपड़ों के सैंपल"],
            "opportunities_overview": ["धोए जा सकने वाले कपड़े के थैले", "कपड़ों की मरम्मत, अल्टरेशन व एप्रन", "पैचवर्क कुशन कवर, गुदड़ी और मेज़पोश"],
            "products_services": ["सब्ज़ी व किराना के कपड़े के थैले", "डेनिम किचन/वर्कशॉप एप्रन व मरम्मत सेवा", "पैचवर्क कुशन कवर, पायदान व थालपोश"],
            "environmental_benefits": ["लैंडफिल और खुले में कपड़े जलाने के धुएँ में कमी", "सिंगल-यूज़ पॉलीथीन के स्थान पर टिकाऊ थैले", "नए कपास व सिंथेटिक वस्त्र उत्पादन का जल-भार घटता है"],
        },
    },
    {
        "id": "plastic-waste",
        "order": 4,
        "restricted_education_only": False,
        "image": {
            "path": "/static/images/waste-to-business/cat-plastic-waste.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Diagram showing safe plastic grading by resin code 1, 2, 5 to authorized CPCB recyclers while warning never to burn or melt plastic.",
                "hi": "प्लास्टिक को बिना जलाए या पिघलाए कोड 1, 2, 5 अनुसार छांटकर अधिकृत CPCB पुनर्चक्रक तक भेजने का सुरक्षा आरेख।",
            },
            "caption": {
                "en": "Safe dry grading & authorized supply only—never burn or melt plastic at home.",
                "hi": "केवल सुरक्षित सूखी छंटाई और अधिकृत आपूर्ति — घर पर प्लास्टिक कभी न जलाएँ या पिघलाएँ।",
            },
        },
        "en": {
            "title": "Plastic Waste",
            "intro": "Dry, rinsed packaging like PET bottles and HDPE jugs retains value only when kept clean and polymer-sorted. SMSI promotes mechanical sorting and authorized supply—never burning or melting plastics at home.",
            "examples": ["PET (#1) clear beverage bottles", "HDPE (#2) detergent jugs & drums", "Clean PP (#5) food tubs & crates", "Dry multi-layer packaging for authorized co-processing"],
            "opportunities_overview": ["Safe non-food utility reuse of sturdy containers", "Clean community collection & polymer grading hubs", "Baled dry feedstock supply to CPCB-registered processors"],
            "products_services": ["Drilled nursery planters & tool storage caddies (non-food only)", "Graded clean PET/HDPE scrap lots for recyclers", "Municipal/Bulk Waste Generator dry-stream aggregation service"],
            "environmental_benefits": ["Stops toxic dioxins from backyard open burning", "Prevents microplastics entering waterways and soil", "Improves purity so CPCB-registered mechanical recyclers displace virgin resin"],
        },
        "hi": {
            "title": "प्लास्टिक कचरा (Plastic Waste)",
            "intro": "साफ़ और सूखी बोतलें व डिब्बे (PET/HDPE/PP) पॉलिमर के अनुसार अलग रखने पर उपयोगी रहते हैं। घर पर प्लास्टिक जलाना या पिघलाना सख़्त वर्जित है—केवल सुरक्षित छंटाई व अधिकृत आपूर्ति अपनाएँ।",
            "examples": ["PET (#1) साफ़ पानी/पेय बोतलें", "HDPE (#2) डिटर्जेंट बोतलें व मजबूत डिब्बे", "PP (#5) साफ़ कंटेनर व क्रेट", "अधिकृत सह-प्रसंस्करण हेतु सूखी पैकेजिंग"],
            "opportunities_overview": ["केवल गैर-खाद्य गमलों/भंडारण हेतु डिब्बों का पुनः उपयोग", "सामुदायिक सूखा प्लास्टिक संग्रहण व ग्रेडिंग", "CPCB-पंजीकृत पुनर्चक्रकों को बंडल आपूर्ति"],
            "products_services": ["पौधों के गमले व टूल्स आयोजक (गैर-खाद्य उपयोग)", "ग्रेड किए गए साफ़ PET/HDPE बंडल", "सोसाइटी व दुकानों के लिए स्वच्छ सूखा-कचरा संग्रहण सेवा"],
            "environmental_benefits": ["खुले में प्लास्टिक जलाने से निकलने वाली ज़हरीली गैसों पर रोक", "नालों व नदियों में माइक्रोप्लास्टिक प्रदूषण की रोकथाम", "शुद्ध रीसायकल्ड प्लास्टिक से नए कच्चे तेल की खपत कम होना"],
        },
    },
    {
        "id": "glass-and-metal",
        "order": 5,
        "restricted_education_only": False,
        "image": {
            "path": "/static/images/waste-to-business/cat-glass-metal.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Diagram showing cleaned glass jars and sorted aluminum or steel scrap routed safely to craft reuse or authorized mills.",
                "hi": "साफ़ कांच की बोतलों और छंटे हुए एल्यूमीनियम/लोहे के स्क्रैप के सुरक्षित पुनः उपयोग और अधिकृत मिलों तक जाने का चित्र।",
            },
            "caption": {
                "en": "Glass and metals stay endlessly recyclable when kept clean and crack/rust-screened.",
                "hi": "कांच और धातु साफ़ तथा सुरक्षित श्रेणीबद्ध रखने पर बार-बार रीसायकल किए जा सकते हैं।",
            },
        },
        "en": {
            "title": "Glass and Metal",
            "intro": "Unbroken glass bottles/jars and household aluminum, steel, or brass scrap maintain high circular longevity when inspected safely, kept contaminant-free, and routed to either hygienic reuse or authorized smelters.",
            "examples": ["Sound wide-mouth jam/pickle glass jars", "Whole non-chipped glass beverage bottles", "Clean aluminum cans & kitchen aluminum scrap", "Steel tin cans & ferrous hardware offcuts"],
            "opportunities_overview": ["Inspected glass container washing & pantry reuse", "Non-cutting decorative bottle wrap & solar bottle lamps", "Color-sorted glass cullet & magnetic-separated metal supply"],
            "products_services": ["Sanitized bulk-store spice/pickle jars", "Jute-wrapped bottle vases & event table lamps", "Sorted aluminum/ferrous/glass lots for authorized foundries"],
            "environmental_benefits": ["Substantially lowers furnace energy versus mining bauxite & silica", "Prevents sharp glass hazards in municipal dumps", "Retains near-infinite material recoverability"],
        },
        "hi": {
            "title": "कांच और धातु (Glass & Metal)",
            "intro": "बिना टूटी कांच की बोतलें/जार और घरेलू एल्यूमीनियम, स्टील या पीतल का स्क्रैप सुरक्षित निरीक्षण, स्वच्छ छंटाई और अधिकृत मिलों या हस्तशिल्प के माध्यम से उच्च चक्रीय मूल्य रखता है।",
            "examples": ["अटूट चौड़े मुँह के कांच के जार", "बिना दरार वाली कांच की बोतलें", "साफ़ एल्यूमीनियम पेय कैन व बर्तन स्क्रैप", "स्टील टिन कैन व लौह कतरन"],
            "opportunities_overview": ["निरीक्षित व विसंक्रमित कांच जार का पुनः उपयोग", "कांच काटे बिना जूट/रंग से सजावटी उत्पाद", "रंग-छंटा कांच व चुंबक-पृथक्कृत धातु की अधिकृत आपूर्ति"],
            "products_services": ["थोक किराना व अचार पैकिंग हेतु साफ़ जार", "जूट व रस्सी से सजे लैंप और फूलदान", "अधिकृत भट्ठियों के लिए श्रेणीबद्ध स्क्रैप सामग्री"],
            "environmental_benefits": ["नए बॉक्साइट व सिलिका खनन की तुलना में भारी ऊर्जा बचत", "कूड़े के ढेर में नुकीले कांच से होने वाली चोटों से बचाव", "कांच व धातु का बार-बार उपयोग संभव"],
        },
    },
    {
        "id": "agricultural-waste",
        "order": 6,
        "restricted_education_only": False,
        "image": {
            "path": "/static/images/waste-to-business/cat-agricultural-waste.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Diagram illustrating coconut husk and crop straw processed via leaching and compression into cocopeat blocks and bio-pots.",
                "hi": "नारियल के छिलके और फसल अवशेष से कॉयर पिथ ब्लॉक व बायो-गमले बनने की प्रक्रिया का आरेख।",
            },
            "caption": {
                "en": "Turning coconut husks and harvest straw into soil value replaces open stubble burning.",
                "hi": "नारियल जटा व पराली को उपयोगी उत्पादों में बदलना पराली जलाने का स्वच्छ विकल्प है।",
            },
        },
        "en": {
            "title": "Agricultural and Natural Waste",
            "intro": "Crop stalks, dry leaves, coconut husks, and clean agro-residue (kept completely free of pesticide containers) help farmers curb open field burning while supplying high-demand horticulture and biodegradable goods.",
            "examples": ["Coconut husks & raw coir pith", "Paddy/wheat straw & maize stover", "Sugarcane bagasse fiber (dry clean)", "Orchard pruning chips & groundnut shells"],
            "opportunities_overview": ["Coir Board-style cocopeat composting & biodegradable pots", "Zero-burn orchard mulching & enriched farm compost", "Cluster-level pressed biomass briquettes & molded trays"],
            "products_services": ["Low-EC leached cocopeat garden blocks", "Biodegradable nursery seedling pots & weed mulch", "Clean mechanically pressed agri-fiber fuel briquettes"],
            "environmental_benefits": ["Eliminates toxic winter smog from stubble burning", "Conserves up to ~30% irrigation moisture under field mulching", "Provides peat-free substrate protecting natural wetlands"],
        },
        "hi": {
            "title": "कृषि और प्राकृतिक कचरा (Agricultural Waste)",
            "intro": "फसल के डंठल, पराली, सूखे पत्ते और नारियल के छिलके (कीटनाशक डिब्बों से बिल्कुल अलग) खेतों में पराली जलाने की समस्या रोकते हुए बागवानी व जैव-निम्नीकरणीय उत्पादों का आधार बनते हैं।",
            "examples": ["नारियल के छिलके और कच्चा कॉयर पिथ", "धान/गेहूँ की पराली व मक्का डंठल", "साफ़ सूखी गन्ना खोई (Bagasse)", "बागों की छँटाई व मूंगफली के छिलके"],
            "opportunities_overview": ["कॉयर पिथ कम्पोस्टिंग और जैव-गमले", "पराली जलाए बिना मल्चिंग व खेत खाद", "सामूहिक स्तर पर बायोमास ब्रिकेट व ट्रे निर्माण"],
            "products_services": ["नर्सरी व छत बागवानी हेतु कॉयर पिथ ब्लॉक", "जैव-निम्नीकरणीय पौध गमले व मल्च रोल", "बिना रसायन दबाए गए कृषि-रेशा ईंधन ब्रिकेट"],
            "environmental_benefits": ["पराली जलाने से होने वाले गंभीर वायु प्रदूषण में कमी", "मल्चिंग से खेत की नमी सुरक्षित रहना व सिंचाई की बचत", "प्राकृतिक दलदलों को नुकसान पहुँचाए बिना पीट-मुक्त खाद माध्यम"],
        },
    },
    {
        "id": "ewaste-special-care",
        "order": 7,
        "restricted_education_only": True,
        "image": {
            "path": "/static/images/waste-to-business/cat-ewaste-special.svg",
            "width": 480,
            "height": 280,
            "license": "CC BY 4.0 (SMSI)",
            "alt": {
                "en": "Safety diagram showing intact discarded electronics routed strictly through CPCB-authorized collection channels with zero DIY opening or acid heat processing.",
                "hi": "पुराने इलेक्ट्रॉनिक्स को घर पर बिना खोले या जलाए केवल CPCB-अधिकृत संग्रहण केंद्र तक पहुँचाने का सुरक्षा आरेख।",
            },
            "caption": {
                "en": "Education & authorized collection guidance only — strictly zero DIY dismantling, battery cutting, or acid leaching.",
                "hi": "केवल शिक्षा और अधिकृत संग्रहण मार्गदर्शन — घर पर ई-कचरा या बैटरी खोलना या रासायनिक प्रक्रिया सख़्त वर्जित है।",
            },
        },
        "en": {
            "title": "E-Waste & Special-Care Waste (Education & Authorized Channels)",
            "intro": "Discarded phones, circuit boards, spent batteries, fluorescent bulbs, and expired medicines contain heavy metals and fire hazards. SMSI covers ONLY legal aggregation, awareness, and authorized CPCB EPR handover—never DIY processing.",
            "examples": ["Obsolete phones, chargers & laptops (intact)", "Discarded household appliances & cables", "Spent lithium/alkaline batteries (terminals taped)", "Expired pharmaceuticals & broken CFLs (non-commercial safe drop-off only)"],
            "opportunities_overview": ["Authorized E-Waste collection partner / drop-off desk under PROs", "Refurbishment/repair awareness (software reset & non-destructive repair)", "Institutional campus/RWA awareness drives & safe EPR handover logistics"],
            "products_services": ["Traceable pickup & handover coordination to CPCB-authorized recyclers", "Data-wipe & functional device life-extension referral", "Compliance awareness workshops for apartments & colleges"],
            "environmental_benefits": ["Prevents lead, mercury, and cadmium leaching into groundwater", "Stops lithium-ion thermal runaway fires in garbage trucks", "Enables safe industrial recovery of copper, gold, and cobalt in licensed plants"],
        },
        "hi": {
            "title": "ई-कचरा व विशेष देखभाल कचरा (केवल अधिकृत चैनल शिक्षा)",
            "intro": "पुराने फ़ोन, सर्किट बोर्ड, प्रयुक्त बैटरियाँ, ट्यूबलाइट और समाप्त दवाओं में भारी धातुएँ व आग का जोखिम होता है। SMSI केवल वैध संग्रहण, जागरूकता और अधिकृत CPCB EPR सुपुर्दगी सिखाता है—कोई DIY प्रसंस्करण नहीं।",
            "examples": ["पुराने साबुत मोबाइल, चार्जर व लैपटॉप", "खराब घरेलू उपकरण व केबल", "टेप किए टर्मिनल वाली प्रयुक्त बैटरियाँ", "समाप्त दवाएँ व बल्ब (केवल सुरक्षित नगर निपटान हेतु)"],
            "opportunities_overview": ["अधिकृत ई-कचरा संग्रहण केंद्र / PRO संग्रहण भागीदारी", "बिना हानिकारक तोड़फोड़ के डेटा वाइप व मरम्मत जागरूकता", "कॉलोनी, स्कूल व दफ़्तरों में सुरक्षित EPR संग्रहण अभियान"],
            "products_services": ["CPCB-पंजीकृत पुनर्चक्रक तक सुरक्षित लॉजिस्टिक्स व प्रमाणित सुपुर्दगी", "उपयोगी उपकरण जीवन-विस्तार मार्गदर्शन", "समुदाय व संस्थाओं हेतु ई-कचरा सुरक्षा कार्यशालाएँ"],
            "environmental_benefits": ["सीसा, पारा और कैडमियम को भूजल में मिलने से रोकना", "कचरा गाड़ियों में लिथियम बैटरी से लगने वाली आग से सुरक्षा", "लाइसेंस प्राप्त संयंत्रों में तांबा व दुर्लभ धातुओं की सुरक्षित पुनर्प्राप्ति"],
        },
    },
)
