GENERAL_REMEDIES = {
    "common_cold": {
        "symptoms_trigger": ["cold", "runny nose", "sneezing", "blocked nose", "nasal congestion", "sardi", "zukam"],
        "reply": (
            "🤧 *Common Cold Detected*\n\n"
            "This looks like a common cold.\n\n"
            "💊 *Suggested OTC Tablets:*\n"
            "- Cetirizine 10mg (once at night) — for runny nose\n"
            "- Paracetamol 500mg (if fever) — every 6 hours\n\n"
            "🏠 *Home Remedies:*\n"
            "- Steam inhalation twice a day\n"
            "- Warm turmeric milk at night\n"
            "- Stay hydrated — 8+ glasses of water\n\n"
            "⏰ *When to visit PHC:*\n"
            "If symptoms persist beyond 7 days or fever crosses 102°F.\n\n"
            "⚠️ This is general guidance, not a prescription."
        )
    },
    "fever": {
        "symptoms_trigger": ["fever", "temperature", "bukhar", "jwara", "kadal"],
        "reply": (
            "🌡️ *Fever Detected*\n\n"
            "💊 *Suggested OTC Tablets:*\n"
            "- Paracetamol 500mg every 6 hours (max 4 times/day)\n"
            "- Do NOT take more than prescribed\n\n"
            "🏠 *Home Remedies:*\n"
            "- Cold wet cloth on forehead\n"
            "- Complete rest\n"
            "- ORS or coconut water to prevent dehydration\n\n"
            "⏰ *When to visit PHC immediately:*\n"
            "- Fever above 103°F\n"
            "- Fever lasting more than 3 days\n"
            "- Fever with rash, vomiting, or confusion\n\n"
            "⚠️ Fever can be an early sign of Dengue or TB. "
            "If it continues beyond 3 days, reply again for deeper screening."
        )
    },
    "headache": {
        "symptoms_trigger": ["headache", "head pain", "sir dard", "talai vali"],
        "reply": (
            "🤕 *Headache*\n\n"
            "💊 *Suggested OTC Tablets:*\n"
            "- Paracetamol 500mg (mild-moderate pain)\n"
            "- Avoid ibuprofen on empty stomach\n\n"
            "🏠 *Home Remedies:*\n"
            "- Drink water immediately — dehydration is #1 cause\n"
            "- Rest in a dark, quiet room\n"
            "- Cold compress on forehead or back of neck\n\n"
            "⏰ *Visit PHC if:*\n"
            "- Sudden severe headache (worst of your life)\n"
            "- Headache with fever + neck stiffness\n"
            "- Headache with vision changes\n\n"
            "⚠️ Severe headache with fever can be a Dengue warning sign."
        )
    },
    "cough": {
        "symptoms_trigger": ["cough", "khansi", "irumal", "kasa"],
        "reply": (
            "😮💨 *Cough Detected*\n\n"
            "A cough under 2 weeks is usually viral and self-limiting.\n\n"
            "💊 *Suggested OTC:*\n"
            "- Honey + warm water (natural suppressant)\n"
            "- Benadryl cough syrup (dry cough)\n"
            "- Mucinex/Grilinctus (wet cough with phlegm)\n\n"
            "🏠 *Home Remedies:*\n"
            "- Ginger + honey + tulsi tea\n"
            "- Steam inhalation with eucalyptus oil\n"
            "- Avoid cold drinks and ice cream\n\n"
            "⚠️ *Important:*\n"
            "If cough lasts MORE than 2 weeks, reply again — this needs TB screening."
        )
    },
    "stomach_ache": {
        "symptoms_trigger": ["stomach", "stomach pain", "abdomen", "pet dard", "vayiru vali", "acidity", "gas"],
        "reply": (
            "🤢 *Stomach Ache / Acidity*\n\n"
            "💊 *Suggested OTC Tablets:*\n"
            "- Gelusil / Digene (antacid) — for acidity/gas\n"
            "- ORS sachets — if loose motions present\n"
            "- Cyclopam — for stomach cramps\n\n"
            "🏠 *Home Remedies:*\n"
            "- Jeera (cumin) water — boil and drink warm\n"
            "- Avoid spicy, oily food for 24 hours\n"
            "- Small frequent meals instead of large ones\n\n"
            "⏰ *Visit PHC if:*\n"
            "- Pain is severe and constant\n"
            "- Vomiting blood\n"
            "- More than 6 loose motions/day → this needs Diarrhoea screening"
        )
    },
    "body_pain": {
        "symptoms_trigger": ["body pain", "muscle pain", "joint pain", "badan dard", "udambu vali", "weakness", "fatigue"],
        "reply": (
            "💪 *Body Pain / Weakness*\n\n"
            "💊 *Suggested OTC Tablets:*\n"
            "- Paracetamol 500mg for pain\n"
            "- Combiflam (if inflammation) — after food only\n\n"
            "🏠 *Home Remedies:*\n"
            "- Warm compress on painful areas\n"
            "- Complete rest for 24 hours\n"
            "- Increase fluid intake\n\n"
            "⚠️ *Watch out:*\n"
            "Severe body pain + fever + eye pain = possible Dengue.\n"
            "If you have all three, reply 'I have fever with body pain' for Dengue screening."
        )
    },
    "skin_irritation": {
        "symptoms_trigger": ["rash", "itching", "skin", "allergy", "khujli", "alerji", "red spots"],
        "reply": (
            "🩹 *Skin Irritation / Rash*\n\n"
            "💊 *Suggested OTC:*\n"
            "- Cetirizine 10mg (antihistamine for allergy/itching)\n"
            "- Calamine lotion (apply on rash)\n"
            "- Avoid scratching — causes infection\n\n"
            "🏠 *Home Remedies:*\n"
            "- Cool water compress on affected area\n"
            "- Neem paste or aloe vera gel\n\n"
            "⏰ *Visit PHC if:*\n"
            "- Rash spreads rapidly\n"
            "- Rash with high fever → possible Dengue warning sign\n"
            "- Blisters or pus formation"
        )
    }
}

DISEASE_SYMPTOM_MASTER = {
    "tb": {
        "primary_symptoms": [
            "cough lasting more than 2 weeks",
            "blood in cough or sputum",
            "unexplained weight loss",
            "night sweats",
            "fever especially at night",
            "loss of appetite",
            "chest pain while breathing"
        ],
        "secondary_symptoms": [
            "extreme fatigue",
            "shortness of breath",
            "swollen lymph nodes in neck"
        ],
        "high_risk_flags": [
            "blood in cough",
            "contact with TB patient",
            "cough > 1 month",
            "weight loss > 5kg unexplained"
        ],
        "food_recommendations": {
            "eat": [
                "High protein — eggs, chicken, fish, dal, paneer",
                "Vitamin D — sunlight exposure daily",
                "Green vegetables — spinach, methi",
                "Fruits — banana, papaya, citrus",
                "Nuts and seeds — groundnuts, sesame"
            ],
            "avoid": [
                "Alcohol — completely",
                "Tobacco — worsens lung damage",
                "Raw/uncooked foods during treatment",
                "Excess sugar and processed foods"
            ]
        },
        "lifestyle": [
            "Cover mouth when coughing — use handkerchief",
            "Sleep in ventilated room",
            "Complete full DOTS course if prescribed — never stop midway",
            "Inform family members — they need screening too"
        ],
        "action": "Visit PHC for sputum test and chest X-ray. TB treatment is FREE at all government hospitals."
    },
    "dengue": {
        "primary_symptoms": [
            "sudden high fever 102–104°F",
            "severe headache",
            "pain behind eyes",
            "joint and muscle pain",
            "skin rash (red patches)",
            "nausea and vomiting"
        ],
        "secondary_symptoms": [
            "fatigue",
            "mild bleeding from gums or nose",
            "low platelet count"
        ],
        "high_risk_flags": [
            "bleeding from gums or nose",
            "blood in vomit or stool",
            "severe abdominal pain",
            "persistent vomiting 3+ times/day",
            "rapid breathing",
            "cold clammy skin"
        ],
        "food_recommendations": {
            "eat": [
                "Papaya leaf juice — shown to increase platelet count",
                "Coconut water — replenishes electrolytes",
                "ORS solution — prevents dehydration",
                "Pomegranate juice",
                "Kiwi — high in Vitamin C",
                "Soft easily digestible foods — khichdi, rice"
            ],
            "avoid": [
                "Oily and spicy food",
                "Dark coloured foods (makes it hard to detect bleeding)",
                "Aspirin or Ibuprofen — dangerously thins blood in dengue",
                "Caffeinated drinks"
            ]
        },
        "lifestyle": [
            "Use mosquito repellent and nets — especially 6AM–8AM and 6PM–8PM",
            "Wear full sleeve clothing",
            "Eliminate stagnant water around home (buckets, tyres, coolers)",
            "Complete bed rest mandatory",
            "Monitor platelet count daily if hospitalised"
        ],
        "action": "Visit PHC for NS1 antigen test. If platelets below 1 lakh — hospitalisation needed."
    },
    "diabetes": {
        "primary_symptoms": [
            "excessive thirst — drinking more water than usual",
            "frequent urination especially at night",
            "unexplained fatigue",
            "blurred vision",
            "slow healing wounds or cuts",
            "tingling or numbness in hands/feet"
        ],
        "secondary_symptoms": [
            "sudden weight loss",
            "frequent infections",
            "dry mouth",
            "fruity breath odour"
        ],
        "high_risk_flags": [
            "family history of diabetes",
            "BMI above 25",
            "age above 40",
            "previously diagnosed pre-diabetes",
            "gestational diabetes in past pregnancy"
        ],
        "food_recommendations": {
            "eat": [
                "High fibre — whole grains, oats, brown rice",
                "Green leafy vegetables — karela (bitter gourd) especially",
                "Legumes — rajma, chana, moong dal",
                "Low glycemic fruits — guava, apple, pear",
                "Cinnamon — improves insulin sensitivity",
                "Small frequent meals — every 3 hours"
            ],
            "avoid": [
                "White rice in large quantities",
                "Sugary drinks — cola, juice, chai with sugar",
                "Maida-based foods — bread, biscuits, noodles",
                "Fried foods",
                "Fruit juices — eat whole fruit instead"
            ]
        },
        "lifestyle": [
            "30 minutes walk daily — most effective intervention",
            "Check blood sugar fasting once a month",
            "Never skip meals",
            "Inspect feet daily for cuts or sores",
            "Manage stress — stress raises blood sugar directly"
        ],
        "action": "Visit PHC for fasting blood sugar test. Test is free at government PHC."
    },
    "anaemia": {
        "primary_symptoms": [
            "pale inner eyelids or nails",
            "extreme fatigue even after rest",
            "dizziness when standing up",
            "shortness of breath during mild activity",
            "cold hands and feet",
            "chest pain or palpitations"
        ],
        "secondary_symptoms": [
            "brittle nails",
            "hair loss",
            "headache",
            "difficulty concentrating",
            "craving for ice or mud (pica)"
        ],
        "high_risk_flags": [
            "pregnant women with pallor",
            "children under 5 with pallor",
            "heavy menstrual bleeding",
            "vegetarian diet with no supplements",
            "haemoglobin below 8 g/dL"
        ],
        "food_recommendations": {
            "eat": [
                "Iron-rich foods — spinach, beetroot, pomegranate, dates",
                "Vitamin C with every meal — lemon, amla, orange (helps absorb iron)",
                "Non-veg — liver, red meat, eggs (highest iron source)",
                "Jaggery (gud) — better iron than sugar",
                "Sprouted grains and legumes",
                "Government-distributed iron-folic acid tablets — take daily"
            ],
            "avoid": [
                "Tea or coffee with meals — blocks iron absorption by 60%",
                "Calcium-rich foods immediately with iron-rich foods",
                "Excess milk during iron supplementation"
            ]
        },
        "lifestyle": [
            "Take IFA (Iron Folic Acid) tablets from ASHA worker — free",
            "Pregnant women — mandatory daily IFA",
            "Cook in iron vessel — proven to increase food iron content",
            "Deworm every 6 months — worms cause iron loss"
        ],
        "action": "Visit PHC for haemoglobin test. IFA tablets available FREE at all PHCs and ASHA workers."
    },
    "diarrhoea": {
        "primary_symptoms": [
            "loose watery stools 3+ times/day",
            "stomach cramps",
            "nausea",
            "urgency to use toilet",
            "bloating"
        ],
        "secondary_symptoms": [
            "vomiting",
            "low fever",
            "loss of appetite",
            "weakness"
        ],
        "high_risk_flags": [
            "blood or mucus in stool",
            "more than 6 loose motions/day",
            "unable to keep fluids down",
            "child under 5 with diarrhoea",
            "elderly person with diarrhoea",
            "signs of dehydration — dry mouth, no urination for 6+ hours"
        ],
        "food_recommendations": {
            "eat": [
                "ORS (Oral Rehydration Solution) — most important, every hour",
                "BRAT diet — Banana, Rice, Applesauce, Toast",
                "Coconut water — natural electrolytes",
                "Curd/yogurt — probiotics restore gut bacteria",
                "Boiled potato — easy to digest",
                "Moong dal khichdi — light and nutritious"
            ],
            "avoid": [
                "Dairy (except curd)",
                "Spicy and oily food",
                "Raw vegetables and fruits",
                "Caffeinated drinks",
                "Alcohol"
            ]
        },
        "lifestyle": [
            "ORS every time you pass loose stool — do NOT wait",
            "Wash hands with soap before eating and after toilet",
            "Drink only boiled or filtered water",
            "Do not eat street food during episode",
            "Zinc tablets for children — available at PHC free"
        ],
        "action": "If blood in stool or unable to drink — go to PHC immediately. Dehydration kills faster than the infection."
    }
}
