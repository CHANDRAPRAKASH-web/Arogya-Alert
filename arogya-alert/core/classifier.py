import logging
import json
import re
from groq import AsyncGroq
from config import GROQ_API_KEY, GROQ_MODEL
from db.firestore_client import upsert_patient
from core.medical_data import GENERAL_REMEDIES, DISEASE_SYMPTOM_MASTER


logger = logging.getLogger(__name__)


groq_client = AsyncGroq(api_key=GROQ_API_KEY)


DISEASES = ["tb", "dengue", "diabetes", "anaemia", "diarrhoea", "general", "pregnancy"]


EMERGENCY_KEYWORDS = [
    "chest pain", "can't breathe", "cannot breathe", "unconscious",
    "not breathing", "heart attack", "stroke", "heavy bleeding",
    "bleeding heavily", "fainted", "seizure", "fits",
    "sans nahi", "behosh", "zyada khoon", "dil ka dora",
    "chhati mein dard",
    "maarbil vali", "mayakkam", "moochuvaanga mudiyala",
]


OUT_OF_SCOPE_RESPONSES = {
    "en": (
        "⚠️ I can only help with: TB, Dengue, Diabetes, Anaemia, or Diarrhoea.\n\n"
        "Your concern seems to be outside my current scope.\n"
        "Please visit your nearest PHC (Primary Health Centre) for proper care.\n\n"
        "🆘 For emergencies, call 108 immediately."
    ),
    "hi": (
        "⚠️ मैं केवल इन बीमारियों में मदद कर सकता हूं: TB, डेंगू, मधुमेह, एनीमिया, दस्त।\n\n"
        "कृपया अपने निकटतम PHC पर जाएं।\n\n"
        "🆘 आपातकाल के लिए 108 पर कॉल करें।"
    ),
    "ta": (
        "⚠️ என்னால் TB, டெங்கு, நீரிழிவு, இரத்தசோகை, வயிற்றுப்போக்கு மட்டுமே உதவ முடியும்.\n\n"
        "உங்கள் அருகிலுள்ள PHC-க்கு செல்லுங்கள்.\n\n"
        "🆘 அவசரநிலைக்கு 108 என்று அழைக்கவும்."
    ),
    "kn": (
        "⚠️ ನಾನು ಕೇವಲ TB, ಡೆಂಗ್ಯೂ, ಮಧುಮೇಹ, ರಕ್ತಹೀನತೆ, ಭೇದಿಗೆ ಮಾತ್ರ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.\n\n"
        "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಹತ್ತಿರದ PHC ಗೆ ಭೇಟಿ ನೀಡಿ.\n\n"
        "🆘 ತುರ್ತು ಪರಿಸ್ಥಿತಿಗೆ 108 ಗೆ ಕರೆ ಮಾಡಿ."
    ),
    "te": (
        "⚠️ నేను కేవలం TB, డెంగ్యూ, మధుమేహం, రక్తహీనత, విరేచనాలకు మాత్రమే సహాయం చేయగలను.\n\n"
        "దయచేసి మీ సమీప PHC కి వెళ్ళండి.\n\n"
        "🆘 అత్యవసర పరిస్థితికి 108 కి కాల్ చేయండి."
    ),
}


EMERGENCY_RESPONSES = {
    "en": "🚨 EMERGENCY DETECTED\n\nCall 108 IMMEDIATELY.\nDo not wait — go to the nearest hospital now.\n\nArogyaAlert cannot handle emergencies.",
    "hi": "🚨 आपातकाल!\n\nतुरंत 108 पर कॉल करें।\nअभी सबसे नजदीकी अस्पताल जाएं।",
    "ta": "🚨 அவசரநிலை!\n\nउடனடியாக 108 என்று அழைக்கவும்.\nமிக அருகிலுள்ள மருத்துவமனைக்கு செல்லுங்கள்.",
    "kn": "🚨 ತುರ್ತು ಪರಿಸ್ಥಿತಿ!\n\nತಕ್ಷಣ 108 ಗೆ ಕರೆ ಮಾಡಿ.\nಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ.",
    "te": "🚨 అత్యవసర పరిస్థితి!\n\nవెంటనే 108 కి కాల్ చేయండి.\nసమీప ఆసుపత్రికి వెళ్ళండి.",
}


CLASSIFIER_PROMPT = """
You are ArogyaAlert — a rural India health triage assistant.


Analyze this patient message and classify it.


PRIORITY RULES:
1. PREGNANCY (pregnancy):
   - Choose if the user mentions being pregnant, having a baby, or any duration of pregnancy (e.g., "I am 3 months pregnant").
2. SPECIFIC DISEASE (tb, dengue, diabetes, anaemia, diarrhoea):
   - Choose if symptoms match ANY primary symptom in the Disease Master.
   - CRITICAL: Any mention of "cough", "cold", or "sickness" lasting MORE THAN 2 WEEKS (14 days) MUST be classified as "tb".
   - IMPORTANT: High fever (103+) + Body pain MUST be classified as "dengue".
   - ANAEMIA: If symptoms include 'tiredness/fatigue' AND ('dizziness' OR 'shortness of breath' OR 'pale skin'), it MUST be classified as "anaemia".
3. GENERAL (general):
   - Choose ONLY if symptoms are mild and don't match the specific disease thresholds (e.g., cough < 2 weeks).
   - Types: common_cold, fever, headache, cough, stomach_ache, body_pain, skin_irritation.
4. OUT OF SCOPE (out_of_scope):
   - For non-health messages or unrelated issues.
5. EMERGENCY (emergency):
   - For life-threatening situations (chest pain, severe bleeding, etc.)


Return ONLY valid JSON:
{{
  "disease": "tb" | "dengue" | "diabetes" | "anaemia" | "diarrhoea" | "general" | "out_of_scope" | "emergency" | "pregnancy",
  "general_type": "common_cold" | "fever" | "headache" | "cough" | "stomach_ache" | "body_pain" | "skin_irritation" | null,
  "pregnancy_months": number | null,
  "pregnancy_weeks": number | null,
  "confidence": 0.0-1.0,
  "language": "en" | "hi" | "ta" | "kn" | "te",
  "reason": "brief reason"
}}


Message: "{message}"


JSON:"""



async def classify_disease(message: str, lang_code: str, user_hash: str) -> dict:
    # Step 1: Emergency check
    if _is_emergency(message):
        logger.warning(f"[classifier] EMERGENCY for {user_hash[:8]}...")
        _save_classification(user_hash, "emergency", 1.0)
        return {
            "disease": "emergency",
            "confidence": 1.0,
            "response": EMERGENCY_RESPONSES.get(lang_code, EMERGENCY_RESPONSES["en"]),
            "should_proceed": False,
        }


    # Step 2: First-level classification using Groq
    try:
        prompt = CLASSIFIER_PROMPT.format(message=message)
        response = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=200,
        )
        raw = response.choices[0].message.content.strip()
        classification = _parse_classification(raw)

        disease = classification.get("disease", "out_of_scope")
        confidence = classification.get("confidence", 0.5)

        # Check if we were already in a screening
        from db.firestore_client import get_patient
        patient = get_patient(user_hash)
        prev_disease = patient.get("disease_suspected")
        status = patient.get("status")


        # PRIORITY: If we are already screening for a specific disease, let the Question Engine handle it
        # unless the classifier is EXTREMELY confident (>0.9) that this is a completely different topic.
        if status == "classifying" and prev_disease in DISEASES and prev_disease != "general":
            if disease == prev_disease or disease == "out_of_scope" or (disease == "general" and confidence < 0.9):
                logger.info(f"[classifier] {user_hash[:8]}... continuing screening for {prev_disease}")
                from core.question_engine import process_triage
                return await process_triage(message, lang_code, user_hash, prev_disease)


        if disease == "emergency":
            _save_classification(user_hash, "emergency", 1.0)
            return {
                "disease": "emergency",
                "confidence": 1.0,
                "response": EMERGENCY_RESPONSES.get(lang_code, EMERGENCY_RESPONSES["en"]),
                "should_proceed": False,
            }


        if disease == "out_of_scope":
            _save_classification(user_hash, "out_of_scope", confidence)
            return {
                "disease": "out_of_scope",
                "confidence": confidence,
                "response": OUT_OF_SCOPE_RESPONSES.get(lang_code, OUT_OF_SCOPE_RESPONSES["en"]),
                "should_proceed": False,
            }


        if disease == "general":
            gen_type = classification.get("general_type")
            remedy = GENERAL_REMEDIES.get(gen_type, GENERAL_REMEDIES["fever"])
            _save_classification(user_hash, f"general_{gen_type}", confidence)

            # Check if patient is pregnant
            from db.firestore_client import get_patient
            patient = get_patient(user_hash)
            is_pregnant = patient.get("is_pregnant", False)

            remedy_prompt = f"""
            Translate and format this medical advice for a patient.
            Language: {lang_code}
            Patient Status: {'PREGNANT' if is_pregnant else 'Normal'}

            Original Advice:
            {remedy['reply']}

            Rules for Pregnancy:
            1. If Patient Status is PREGNANT, add a section at the top: 🤰 *Note for Pregnancy:*
            2. State that even mild {gen_type} during pregnancy should be reported to your ASHA worker or PHC immediately.
            3. Emphasize not taking any medication (even OTC) without consulting a doctor first.

            Final Section: 
            Add a section titled **✨ What to do next?** at the very end. 
            - Include a reassuring message (e.g., "Take some rest and you will feel better soon.").
            - Ask a follow-up question (e.g., "Do you want me to alert the ASHA worker to check on you?", "How are you feeling otherwise?").
            - IMPORTANT: Always add a final line: "✅ *Send 'OK' when you are done with this assessment.*"

            Keep the structure, emojis, and bolding.
            """
            remedy_response = await groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": remedy_prompt}],
                temperature=0.3,
            )
            final_remedy = remedy_response.choices[0].message.content.strip()
            final_remedy = final_remedy.lstrip('\ufeff\n\r ')
            
            # Summarize symptoms for dashboard in all 3 languages
            summary_prompt = f"Summarize these symptoms into 3-5 words in English, Kannada, and Tamil: {message}. Return ONLY a JSON object like: {{\"en\": \"...\", \"kn\": \"...\", \"ta\": \"...\"}}"
            sum_resp = await groq_client.chat.completions.create(model=GROQ_MODEL, messages=[{"role": "user", "content": summary_prompt}], temperature=0)
            import json
            try:
                content = sum_resp.choices[0].message.content.strip()
                if "```json" in content: content = content.split("```json")[1].split("```")[0].strip()
                dash_translations = json.loads(content)
            except:
                dash_translations = {"en": message[:20]}

            upsert_patient(user_hash, {
                "disease_suspected": gen_type,
                "disease_stage": "moderate",
                "stage_detail_translations": dash_translations,
                "status": "post_assessment",
                "chat_history": [{"role": "user", "content": message}, {"role": "assistant", "content": final_remedy}]
            })
            from db.firestore_client import update_ward_stats
            update_ward_stats(patient.get("ward_id"), gen_type, False)

            return {
                "disease": "general",
                "confidence": confidence,
                "response": final_remedy,
                "should_proceed": False,
            }


        if disease == "pregnancy":
            from core.pregnancy_handler import handle_pregnancy
            return await handle_pregnancy(message, lang_code, user_hash, classification)

        # Step 3: Specific disease — Start/Continue follow-up Q&A
        from core.question_engine import process_triage
        result = await process_triage(message, lang_code, user_hash, disease)

        return result


    except Exception as e:
        logger.error(f"[classifier] Classification error: {e}")
        return {
            "disease": "unknown",
            "confidence": 0.0,
            "response": _get_retry_message(lang_code),
            "should_proceed": False,
        }


async def handle_follow_up(message: str, lang_code: str, user_hash: str) -> str:
    """
    Continues the conversation within the context of a completed assessment.
    """
    from db.firestore_client import get_patient, upsert_patient
    patient = get_patient(user_hash)
    chat_history = patient.get("chat_history", [])
    disease = patient.get("disease_suspected", "health issues")
    
    chat_history.append({"role": "user", "content": message})
    
    prompt = f"""
    You are ArogyaAlert, a friendly health assistant. 
    The user has just been assessed for: {disease.upper()}.
    
    You have already provided recommendations. Now the user is asking follow-up questions or sharing more thoughts.
    
    TASK:
    1. Reply to the user in {lang_code}.
    2. Stay within the context of the previous diagnosis ({disease}).
    3. Be warm, reassuring, and helpful.
    4. If they mention new symptoms, relate them to the diagnosis if possible, or advise them to mention them in their PHC visit.
    5. IMPORTANT: At the end of your message, always remind them: "✅ *Send 'OK' if you want to end this assessment.*"
    """
    
    try:
        response = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": prompt},
                *chat_history[-10:] # Context
            ],
            temperature=0.3,
        )
        reply = response.choices[0].message.content.strip()
        reply = reply.lstrip('\ufeff\n\r ')
        
        chat_history.append({"role": "assistant", "content": reply})
        upsert_patient(user_hash, {"chat_history": chat_history})
        
        return reply
    except Exception as e:
        logger.error(f"[follow_up] Error: {e}")
        return "I'm here to help. Could you please repeat that? (Send 'OK' to finish this session)"





def _is_emergency(message: str) -> bool:
    msg_lower = message.lower()
    return any(kw in msg_lower for kw in EMERGENCY_KEYWORDS)



def _parse_classification(raw: str) -> dict:
    clean = re.sub(r"```json\s*|\s*```", "", raw).strip()
    clean = re.sub(r"```\s*|\s*```", "", clean).strip()


    try:
        result = json.loads(clean)
        allowed = DISEASES + ["out_of_scope"]
        if result.get("disease") not in allowed:
            result["disease"] = "out_of_scope"
        return result
    except json.JSONDecodeError:
        logger.warning(f"[classifier] JSON parse failed on: '{raw}'")
        raw_lower = raw.lower()
        for d in DISEASES:
            if d in raw_lower:
                return {"disease": d, "confidence": 0.5, "reason": "Extracted from malformed JSON"}
        return {"disease": "out_of_scope", "confidence": 0.5, "reason": "JSON parse failed"}



# FIX 3: Removed current_question: 0 to prevent wiping Q&A progress
def _save_classification(user_hash: str, disease: str, confidence: float):
    try:
        status = "classifying"
        if disease in ["out_of_scope", "emergency"]:
            status = disease
        elif disease.startswith("general"):
            status = "resolved"

        upsert_patient(user_hash, {
            "disease_suspected": disease,
            "classification_confidence": round(confidence, 3),
            "status": status,
        })
    except Exception as e:
        logger.error(f"[classifier] Firestore save failed: {e}")



def _get_retry_message(lang_code: str) -> str:
    messages = {
        "en": (
            "Sorry, I had trouble understanding your symptoms.\n"
            "Please describe your symptoms in more detail.\n"
            "Example: 'I have fever and cough for 5 days'\n\n"
            "🆘 For emergencies, call 108."
        ),
        "hi": (
            "माफ करें, मैं आपके लक्षण समझ नहीं पाया।\n"
            "कृपया विस्तार से बताएं।\n"
            "उदाहरण: 'मुझे 5 दिनों से बुखार और खांसी है'\n\n"
            "🆘 आपातकाल के लिए 108 पर कॉल करें।"
        ),
        "ta": "மன்னிக்கவும். உதாரணம்: '5 நாட்களாக காய்ச்சல்'\n\n🆘 108",
        "kn": "ಕ್ಷಮಿಸಿ. ವಿವರವಾಗಿ ವಿವರಿಸಿ.\n\n🆘 108",
        "te": "క్షమించండి. వివరంగా చెప్పండి.\n\n🆘 108",
    }
    return messages.get(lang_code, messages["en"])