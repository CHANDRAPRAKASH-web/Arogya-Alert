import logging
import re
from db.firestore_client import get_patient, upsert_patient

logger = logging.getLogger(__name__)

ONBOARDING_MESSAGES = {
    "en": {
        "ask_name": "Welcome to ArogyaAlert! I will help you with your health query today. First, may I know your **full name**?",
        "ask_ward": "Thank you, {name}. Which **Ward Number** do you live in? (e.g., 3, 7, or 12)",
        "ask_age": "Got it. How **old** are you?",
        "ask_gender": "And your **gender**? (Male/Female/Other)",
        "completed": "Thank you! Registration complete. ✨ We're happy to help you. Now, please describe what health issue or symptoms you are experiencing so we can guide you further. How can I help you today?"
    },
    "hi": {
        "ask_name": "ArogyaAlert में आपका स्वागत है! मैं आज आपकी स्वास्थ्य संबंधी पूछताछ में मदद करूँगा। सबसे पहले, क्या मैं आपका **पूरा नाम** जान सकता हूँ?",
        "ask_ward": "धन्यवाद, {name}। आप किस **वार्ड नंबर** में रहते हैं? (जैसे 3, 7, या 12)",
        "ask_age": "ठीक है। आपकी **उम्र** क्या है?",
        "ask_gender": "और आपका **लिंग**? (पुरुष/महिला/अन्य)",
        "completed": "धन्यवाद! पंजीकरण पूरा हुआ। ✨ हमें आपकी मदद करने में खुशी होगी। अब, कृपया बताएं कि आप किन स्वास्थ्य समस्याओं या लक्षणों का सामना कर रहे हैं। मैं आपकी कैसे मदद कर सकता हूँ?"
    },
    "ta": {
        "ask_name": "ஆரோக்கியா அலர்ட்டிற்கு உங்களை வரவேற்கிறோம்! உங்கள் உடல்நலம் சார்ந்த கேள்விகளுக்கு இன்று நான் உதவுகிறேன். முதலில், உங்கள் **முழுப் பெயரை** நான் தெரிந்து கொள்ளலாமா?",
        "ask_ward": "நன்றி, {name}. நீங்கள் எந்த **வார்டு எண்ணில்** வசிக்கிறீர்கள்? (உதாரணமாக 3, 7 அல்லது 12)",
        "ask_age": "சரி. உங்கள் **வயது** என்ன?",
        "ask_gender": "உங்கள் **பாலினம்**? (ஆண்/பெண்/இதர)",
        "completed": "நன்றி! பதிவு முடிந்தது. ✨ உங்களுக்கு உதவுவதில் நாங்கள் மகிழ்ச்சியடைகிறோம். இப்போது, உங்களுக்கு என்ன உடல்நலப் பிரச்சினை அல்லது அறிகுறிகள் உள்ளன என்பதை விவரிக்கவும். இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்?"
    },
    "kn": {
        "ask_name": "ಆರೋಗ್ಯ ಅಲರ್ಟ್‌ಗೆ ಸ್ವಾಗತ! ಇಂದು ನಿಮ್ಮ ಆರೋಗ್ಯ ವಿಚಾರಣೆಗೆ ನಾನು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ಮೊದಲನೆಯದಾಗಿ, ನಿಮ್ಮ **ಪೂರ್ಣ ಹೆಸರು** ತಿಳಿಯಬಹುದೇ?",
        "ask_ward": "ಧನ್ಯವಾದಗಳು, {name}. ನೀವು ಯಾವ **ವಾರ್ಡ್ ಸಂಖ್ಯೆಯಲ್ಲಿ** ವಾಸಿಸುತ್ತೀರಿ? (ಉದಾಹರಣೆಗೆ 3, 7 ಅಥವಾ 12)",
        "ask_age": "ಸರಿ. ನಿಮ್ಮ **ವಯಸ್ಸು** ಎಷ್ಟು?",
        "ask_gender": "ಮತ್ತು ನಿಮ್ಮ **ಲಿಂಗ**? (ಪುರುಷ/ಮಹಿಳೆ/ಇತರ)",
        "completed": "ಧನ್ಯವಾದಗಳು! ನೋಂದಣಿ ಪೂರ್ಣಗೊಂಡಿದೆ. ✨ ನಿಮಗೆ ಸಹಾಯ ಮಾಡಲು ನಮಗೆ ಸಂತೋಷವಾಗಿದೆ. ಈಗ, ದಯವಿಟ್ಟು ನೀವು ಯಾವ ಆರೋಗ್ಯ ಸಮಸ್ಯೆ ಅಥವಾ ಲಕ್ಷಣಗಳನ್ನು ಎದುರಿಸುತ್ತಿದ್ದೀರಿ ಎಂದು ವಿವರಿಸಿ. ಇಂದು ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?"
    }
}

async def translate_name_to_all(name: str):
    """Translates a name into English, Kannada, and Tamil for dashboard consistency."""
    from groq import Groq
    from config import GROQ_API_KEY, GROQ_MODEL
    client = Groq(api_key=GROQ_API_KEY)
    try:
        resp = await client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": f"Transliterate the name '{name}' into English (Latin script), Kannada, and Tamil. Return ONLY a JSON object like: {{\"en\": \"...\", \"kn\": \"...\", \"ta\": \"...\"}}"}],
            temperature=0
        )
        import json
        content = resp.choices[0].message.content.strip()
        if "```json" in content: content = content.split("```json")[1].split("```")[0].strip()
        return json.loads(content)
    except:
        return {}

WARD_MAP = {
    "3": "ward_3",
    "7": "ward_7",
    "12": "ward_12"
}

async def handle_onboarding(message: str, lang_code: str, user_hash: str) -> dict:
    """
    Manages the user registration flow before medical triage.
    """
    patient = get_patient(user_hash)
    step = patient.get("onboarding_step", "ask_name")
    
    # Fallback to English if language not supported in onboarding yet
    T = ONBOARDING_MESSAGES.get(lang_code, ONBOARDING_MESSAGES["en"])
    
    if step == "ask_name":
        if patient.get("status") != "onboarding":
            upsert_patient(user_hash, {
                "status": "onboarding", 
                "onboarding_step": "ask_name",
                "disease_suspected": None,
                "current_question": 0
            })
            return {"response": T["ask_name"], "is_complete": False}
        else:
            name = message.strip()
            # Dynamic translation for the dashboard
            translations = await translate_name_to_all(name)
            upsert_patient(user_hash, {
                "name": name, 
                "name_translations": translations,
                "onboarding_step": "ask_ward"
            })
            return {"response": T["ask_ward"].format(name=name), "is_complete": False}
            
    elif step == "ask_ward":
        ward_num = re.search(r"\d+", message)
        if ward_num:
            num = ward_num.group()
            ward_id = WARD_MAP.get(num)
            if ward_id:
                upsert_patient(user_hash, {"ward_id": ward_id, "onboarding_step": "ask_age"})
                return {"response": T["ask_age"], "is_complete": False}
        
        return {"response": "Please provide a valid Ward Number (3, 7, or 12).", "is_complete": False}
        
    elif step == "ask_age":
        age_match = re.search(r"\d+", message)
        if age_match:
            age = int(age_match.group())
            upsert_patient(user_hash, {"age": age, "onboarding_step": "ask_gender"})
            return {"response": T["ask_gender"], "is_complete": False}
        return {"response": "Please tell me your age in numbers.", "is_complete": False}
        
    elif step == "ask_gender":
        msg_lower = message.lower()
        gender = "Other"
        if "male" in msg_lower or "purush" in msg_lower or "aan" in msg_lower:
            gender = "M"
        elif "female" in msg_lower or "mahila" in msg_lower or "pen" in msg_lower:
            gender = "F"
            
        upsert_patient(user_hash, {
            "gender": gender, 
            "onboarding_step": "completed", 
            "status": "ready"
        })
        return {"response": T["completed"], "is_complete": True}
        
    return {"response": "Something went wrong in registration. Please try again.", "is_complete": False}
