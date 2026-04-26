import os
import sys
import random
from datetime import datetime, timedelta
sys.path.insert(0, ".")
from db.firestore_client import get_db
from google.cloud import firestore

def generate():
    db = get_db()
    
    wards = [
        {"id": "ward_3", "village": "Mugabala", "name": "Mugabala Village — Ward 3"},
        {"id": "ward_7", "village": "Nallur Thanda", "name": "Nallur Thanda — Ward 7"},
        {"id": "ward_12", "village": "Gollarahatti", "name": "Gollarahatti — Ward 12"}
    ]
    
    diseases = ["tb", "dengue", "diabetes", "anaemia", "diarrhoea"]
    stages = ["critical", "moderate", "early", "follow_up"]
    genders = ["M", "F"]
    names_m = ["Ravi K.", "Suresh M.", "Muniraj S.", "Ramesh B.", "Kumar T."]
    names_f = ["Lakshmi D.", "Priya N.", "Kavitha R.", "Anitha S.", "Gowri P."]
    
    stage_details = {
        "tb": {
            "critical": ["Persistent cough for 6+ weeks with blood-tinged sputum, severe night sweats and rapid weight loss of 8kg",
                         "Missed 4 consecutive DOT doses, coughing fits every hour, extreme fatigue and breathlessness on exertion",
                         "Sputum smear strongly positive, high-grade fever (104°F) and bilateral chest pain"],
            "moderate": ["Cough persisting for 3 weeks with mild night sweats, lost 3kg in the past month",
                         "On month 2 of TB treatment, occasional cough with yellowish sputum and mild fatigue",
                         "Sputum positive, compliant with DOT, mild chest discomfort and low-grade evening fever"],
            "early": ["Dry cough for 10 days with occasional evening fever of 99°F and mild loss of appetite",
                      "New onset cough with whitish sputum, no weight loss yet, exposed to TB patient at home"],
            "follow_up": ["Completed month 4 of TB treatment, cough resolved, weight improving, sputum now negative",
                          "In follow-up phase, no active symptoms, attending monthly DOT review at PHC"]
        },
        "dengue": {
            "critical": ["High fever (104°F) for 5 days with platelet count at 60,000, severe abdominal pain and gum bleeding",
                         "Dengue shock suspected — extremely low BP, cold extremities, hemorrhagic rash on arms and legs",
                         "Platelet count dropped to 40,000, persistent vomiting, cannot retain fluids, needs hospitalisation"],
            "moderate": ["Fever on day 4 with intense retro-orbital headache, severe body ache and rash on torso",
                         "Classic dengue presentation: breakbone pain in joints and muscles, fever spiking at 103°F since 3 days"],
            "early": ["Sudden high fever since yesterday (day 2) with headache behind the eyes, mild rash appearing on arms",
                      "Fever started 2 days ago after mosquito bite exposure, chills, mild nausea and loss of appetite"],
            "follow_up": ["Fever resolved, currently in recovery phase, weakness and mild fatigue persisting for past 5 days",
                          "Post-dengue follow-up — platelet count recovering to 1.2 lakh, appetite returning, fatigue reducing"]
        },
        "diabetes": {
            "critical": ["Blood sugar at 350 mg/dL, experiencing confusion, excessive thirst, fruity breath odour — possible DKA",
                         "Uncontrolled BS at 280+ for 3 weeks, non-healing wound on left foot showing early signs of gangrene",
                         "Severe hypoglycaemia episode this morning, BS dropped to 48 mg/dL, was unresponsive for 10 minutes"],
            "moderate": ["Blood sugar averaging 200 mg/dL, reports increased urination at night, blurred vision getting worse",
                         "Diagnosed with Stage 2 diabetes, currently on Metformin, experiencing persistent tingling in feet"],
            "early": ["Fasting blood sugar at 128 mg/dL (pre-diabetic range), excessive thirst and frequent urination since 1 month",
                      "Family history of diabetes, current BS at 145 mg/dL, unexplained weight gain and fatigue"],
            "follow_up": ["Well-controlled diabetes with BS at 110 mg/dL, on regular medication, monthly check-up at PHC",
                          "Routine diabetes monitoring — HbA1c improved from 8.5 to 7.2, no new complications reported"]
        },
        "anaemia": {
            "critical": ["Haemoglobin at 6.5 g/dL, extreme pallor, unable to walk without dizziness, requires urgent blood transfusion",
                         "Hb dropped to 7.2 g/dL in 1 week, severe weakness, heart palpitations at rest and swollen ankles",
                         "Child has Hb of 6.8 g/dL, refusing food, extremely pale gums and inner eyelids, frequent fainting spells"],
            "moderate": ["Haemoglobin at 8.5 g/dL, persistent fatigue, pale skin, brittle nails and hair loss reported",
                         "Moderate anaemia (Hb 9.0), shortness of breath on climbing stairs, frequent headaches, poor concentration"],
            "early": ["Haemoglobin at 10.5 g/dL, mild fatigue after activity, slightly pale conjunctiva, low dietary iron intake",
                      "Child appears pale, eats very little, occasionally dizzy — Hb at 10.2, prescribed iron supplements"],
            "follow_up": ["Hb improved from 7.8 to 10.8 g/dL after 3 months of iron therapy, fatigue reducing, diet improving",
                          "Post-treatment follow-up for anaemia, Hb stable at 11.5 g/dL, responding well to iron-rich diet plan"]
        },
        "diarrhoea": {
            "critical": ["Loose stools 10+ times today with blood traces, severe dehydration — sunken eyes, no urine since 8 hours",
                         "Cholera suspected — profuse watery stools described as rice-water, vomiting every 30 minutes, collapsing",
                         "Child dehydrated after 8 episodes of loose stools, not taking ORS, requires IV fluids at PHC immediately"],
            "moderate": ["Loose stools 6 times since morning with stomach cramps, mild dehydration, vomiting twice, taking ORS",
                         "Gastroenteritis with 5 loose stools per day, moderate dehydration, no blood in stools, fever of 100.5°F"],
            "early": ["3 loose stools since yesterday, mild stomach cramps, no vomiting, started home ORS — appears alert",
                      "Loose stools after suspected food poisoning, 2-3 episodes, no blood, mild nausea, managing at home"],
            "follow_up": ["Diarrhoea resolved after 4 days of ORS and zinc treatment, stools normal now, appetite returning",
                          "Follow-up visit — dehydration corrected, stool culture negative, advised on handwashing and safe drinking water"]
        }
    }
    
    for ward in wards:
        print(f"Generating data for {ward['name']}...")
        disease_counts = {d: 0 for d in diseases}
        critical_count = 0
        overdue_count = 0
        
        num_patients = random.randint(10, 20)
        for i in range(num_patients):
            disease = random.choice(diseases)
            stage = random.choice(stages)
            gender = random.choice(genders)
            name = random.choice(names_m) if gender == "M" else random.choice(names_f)
            age = random.randint(18, 70)
            
            days_since = random.randint(0, 15)
            last_contact = datetime.now() - timedelta(days=days_since)
            
            detail = random.choice(stage_details[disease][stage])
            
            disease_counts[disease] += 1
            if stage == "critical":
                critical_count += 1
            if days_since > 7:
                overdue_count += 1
                
            patient_id = f"pat_{ward['id']}_{i}"
            
            db.collection("patients").document(patient_id).set({
                "name": name,
                "age": age,
                "gender": gender,
                "ward_id": ward["id"],
                "village": ward["village"],
                "disease_suspected": disease,
                "disease_stage": stage,
                "stage_detail": detail,
                "last_asha_contact": last_contact,
                "days_since_contact": days_since,
                "status": "classified"
            })
            
        score = (critical_count * 10) + (overdue_count * 3) + (disease_counts["tb"] * 5) + (disease_counts["dengue"] * 4)
        
        db.collection("ward_summary").document(ward["id"]).set({
            "name": ward["name"],
            "disease_counts": disease_counts,
            "critical_count": critical_count,
            "overdue_count": overdue_count,
            "priority_score": score,
            "total_patients": num_patients,
            "last_updated": firestore.SERVER_TIMESTAMP
        })
        print(f"  -> Score: {score}, Critical: {critical_count}")

    print("Synthetic data generated and uploaded to Firestore!")


CHECKUP_SCHEDULE = [
    {"at_week": 10,  "label": "Visit 1 — Blood group, haemoglobin, weight baseline"},
    {"at_week": 15,  "label": "Visit 2 — Anaemia screening, blood pressure"},
    {"at_week": 19,  "label": "Visit 3 — Anomaly scan reminder"},
    {"at_week": 26,  "label": "Visit 4 — Gestational diabetes screening"},
    {"at_week": 30,  "label": "Visit 5 — Foetal position, iron-folic acid compliance"},
    {"at_week": 34,  "label": "Visit 6 — Blood pressure, oedema check"},
    {"at_week": 36,  "label": "Visit 7 — Birth preparedness, delivery facility identified?"},
    {"at_week": 39,  "label": "Visit 8 — Final check, danger sign review"},
]

def generate_pregnancy_data():
    db = get_db()
    wards = [
        {"id": "ward_3",  "village": "Mugabala"},
        {"id": "ward_7",  "village": "Nallur Thanda"},
        {"id": "ward_12", "village": "Gollarahatti"},
    ]
    names_f = ["Lakshmi D.", "Priya N.", "Kavitha R.", "Anitha S.", "Gowri P.",
               "Meena R.", "Saroja B.", "Padma K.", "Usha T.", "Rani S."]

    for ward in wards:
        # Delete existing pregnancy data for this ward to ensure fresh structured data
        docs = db.collection("pregnant_women").where("ward_id", "==", ward["id"]).stream()
        for doc in docs:
            doc.reference.delete()
            
        print(f"Generating pregnancy data for {ward['id']}...")
        count = random.randint(5, 10)
        for i in range(count):
            week = random.randint(8, 40)
            age  = random.randint(18, 40)
            checkups_done = sum(1 for c in CHECKUP_SCHEDULE if c["at_week"] <= week)
            # determine next checkup
            upcoming = [c for c in CHECKUP_SCHEDULE if c["at_week"] > week]
            if upcoming:
                weeks_to_next = upcoming[0]["at_week"] - week
                next_checkup = (datetime.now() + timedelta(weeks=weeks_to_next)).strftime("%Y-%m-%d")
                next_checkup_label = upcoming[0]["label"]
            else:
                next_checkup = "Delivery imminent"
                next_checkup_label = "Prepare for delivery"

            # Clinical High-Risk Criteria (MOHFW antenatal care protocol)
            risk_reasons = []
            if age < 20:
                risk_reasons.append({
                    "title": "Teenage Pregnancy",
                    "detail": f"Patient is {age} years old — below the safe maternal age threshold.",
                    "implication": "Higher risk of pre-eclampsia, anaemia, and birth complications."
                })
            if age > 35:
                risk_reasons.append({
                    "title": "Elderly Primigravida",
                    "detail": f"Patient is {age} years old — above the recommended maternal age.",
                    "implication": "Increased risk of chromosomal abnormalities and gestational diabetes."
                })
            if week >= 36:
                risk_reasons.append({
                    "title": "Late Trimester Alert",
                    "detail": f"Currently at Week {week} — entering the pre-delivery window.",
                    "implication": "Pre-term delivery risk. Immediate birth preparedness counselling needed."
                })
            if checkups_done < sum(1 for c in [10,15,19,26,30,34] if c <= week) - 1:
                risk_reasons.append({
                    "title": "Missed Checkups",
                    "detail": f"Only {checkups_done} of expected visits completed by Week {week}.",
                    "implication": "Non-adherence may leave complications undetected."
                })
            if random.random() < 0.15:
                risk_reasons.append({
                    "title": "Anaemia Detected",
                    "detail": "Haemoglobin below 9 g/dL recorded at last visit.",
                    "implication": "Dangerous in pregnancy — a major cause of maternal mortality in India."
                })
            if random.random() < 0.10:
                risk_reasons.append({
                    "title": "Gestational Hypertension",
                    "detail": "Elevated blood pressure detected during antenatal screening.",
                    "implication": "Can progress to pre-eclampsia or eclampsia — emergency risk."
                })
            high_risk = len(risk_reasons) > 0
            
            days_since = random.randint(0, 20)
            doc_id = f"preg_{ward['id']}_{i}"
            db.collection("pregnant_women").document(doc_id).set({
                "name": random.choice(names_f),
                "age": age,
                "gender": "F",
                "ward_id": ward["id"],
                "village": ward["village"],
                "week_of_pregnancy": week,
                "checkups_done": checkups_done,
                "total_checkups": 8,
                "next_checkup_date": next_checkup,
                "next_checkup_label": next_checkup_label,
                "high_risk": high_risk,
                "risk_reasons": risk_reasons,
                "days_since_contact": days_since,
                "status": "high_risk" if high_risk else "normal",
            })
        print(f"  -> {count} pregnant women added for {ward['id']}")
    print("Pregnancy data generated!")


if __name__ == "__main__":
    generate()
    generate_pregnancy_data()
