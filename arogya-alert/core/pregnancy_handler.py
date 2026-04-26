import logging
from db.firestore_client import upsert_patient
from config import GROQ_MODEL, GROQ_API_KEY
from groq import AsyncGroq

logger = logging.getLogger(__name__)
groq_client = AsyncGroq(api_key=GROQ_API_KEY)

PREGNANCY_SCHEDULE = [
    {"weeks": (8, 12), "title": "First visit", "details": "Blood group, haemoglobin, weight baseline"},
    {"weeks": (14, 16), "title": "Second visit", "details": "Anaemia screening, blood pressure"},
    {"weeks": (18, 20), "title": "Third visit", "details": "Anomaly scan reminder"},
    {"weeks": (24, 28), "title": "Fourth visit", "details": "Gestational diabetes screening"},
    {"weeks": (28, 32), "title": "Fifth visit", "details": "Foetal position, iron-folic acid compliance check"},
    {"weeks": (34, 34), "title": "Sixth visit", "details": "Blood pressure, oedema check"},
    {"weeks": (36, 36), "title": "Seventh visit", "details": "Birth preparedness — delivery facility identification"},
    {"weeks": (38, 40), "title": "Final check", "details": "Danger sign review, final birth prep"},
]

async def handle_pregnancy(message: str, lang_code: str, user_hash: str, classification: dict) -> dict:
    """
    Handles pregnancy detection and generates a checkup schedule.
    """
    months = classification.get("pregnancy_months")
    weeks = classification.get("pregnancy_weeks")
    
    # Calculate current week
    current_week = 0
    if weeks:
        current_week = weeks
    elif months:
        current_week = int(months * 4.3)
    
    if current_week == 0:
        # If no duration found, ask for it
        return {
            "disease": "pregnancy",
            "confidence": 1.0,
            "response": _get_duration_prompt(lang_code),
            "should_proceed": False
        }

    # Generate schedule
    upcoming = []
    for item in PREGNANCY_SCHEDULE:
        if item["weeks"][1] >= current_week:
            upcoming.append(item)
    
    # Format response using LLM for localization
    schedule_str = "\n".join([f"- Week {i['weeks'][0]}-{i['weeks'][1]}: {i['title']} ({i['details']})" for i in upcoming])
    
    prompt = f"""
    You are a maternal health assistant. The user is {current_week} weeks pregnant.
    
    Provide a concise checkup schedule in {lang_code}.
    
    Schedule:
    {schedule_str}
    
    Format:
    🤰 *Pregnancy Care Schedule* (~{current_week} weeks)
    
    [Supportive one-liner]
    
    [Schedule List]
    
    ⚠️ *Danger Signs:* Bleeding, severe headache, or vision changes — visit PHC immediately!

    ✨ *What to do next?*
    - We will notify your ASHA worker about your status.
    - Do you have any questions about these checkups or your diet?
    - How are you feeling today?
    - ✅ *Send 'OK' when you are done with this assessment.*
    """
    
    try:
        response = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        final_msg = response.choices[0].message.content.strip()
        final_msg = final_msg.lstrip('\ufeff\n\r ')

        # Store in Firestore
        upsert_patient(user_hash, {
            "is_pregnant": True,
            "pregnancy_week": current_week,
            "status": "post_assessment",
            "chat_history": [{"role": "user", "content": message}, {"role": "assistant", "content": final_msg}]
        })

        return {
            "disease": "pregnancy",
            "confidence": 1.0,
            "response": final_msg,
            "should_proceed": False
        }
    except Exception as e:
        logger.error(f"[pregnancy] Error: {e}")
        return {"disease": "pregnancy", "confidence": 1.0, "response": "Congratulations! Please visit your nearest PHC for your regular pregnancy checkups.", "should_proceed": False}

def _get_duration_prompt(lang_code: str) -> str:
    prompts = {
        "en": "Congratulations! How many months or weeks pregnant are you? I can help you with your checkup schedule.",
        "hi": "बधाई हो! आप कितने महीने या हफ्ते की गर्भवती हैं? मैं आपकी जांच अनुसूची में मदद कर सकता हूं।",
        "ta": "வாழ்த்துக்கள்! நீங்கள் எத்தனை மாத அல்லது வார கர்ப்பிணி? உங்கள் பரிசோதனை அட்டவணையில் நான் உதவ முடியும்.",
        "kn": "ಅಭಿನಂದನೆಗಳು! ನೀವು ಎಷ್ಟು ತಿಂಗಳು ಅಥವಾ ವಾರಗಳ ಗರ್ಭಿಣಿ? ನಿಮ್ಮ ತಪಾಸಣೆಯ ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.",
        "te": "అభినందనలు! మీరు ఎన్ని నెలలు లేదా వారాల గర్భిణి? మీ తనిఖీ షెడ్యూల్‌లో నేను సహాయం చేయగలను.",
    }
    return prompts.get(lang_code, prompts["en"])
