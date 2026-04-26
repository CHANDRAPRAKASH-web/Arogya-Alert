import logging
from fastapi import FastAPI, Form, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)


app = FastAPI(title="ArogyaAlert", version="1.0.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Lazy imports (avoids crash if Firebase not configured yet) ─────────────
def _get_modules():
    from core.language_detector import detect_language, get_system_language_instruction
    from core.classifier import classify_disease
    from db.firestore_client import hash_number, get_patient, upsert_patient
    return detect_language, get_system_language_instruction, classify_disease, hash_number, get_patient, upsert_patient



@app.get("/")
async def health_check():
    return {"status": "ArogyaAlert is running ✅", "version": "1.0.0"}



@app.post("/webhook")
async def whatsapp_webhook(
    request: Request,
    From: str = Form(...),
    Body: str = Form(default=""),
    NumMedia: Optional[str] = Form(default="0"),
    MediaUrl0: Optional[str] = Form(default=None),
    MediaContentType0: Optional[str] = Form(default=None),
    ProfileName: Optional[str] = Form(default="Unknown"),
):
    user_number = From
    user_message = Body.strip()
    has_media = int(NumMedia or 0) > 0
    is_voice = (
        has_media and
        MediaContentType0 is not None and
        "audio" in MediaContentType0.lower()
    )
    is_text = not has_media and len(user_message) > 0


    logger.info("━" * 60)
    logger.info(f"📩 INCOMING MESSAGE")
    logger.info(f"   From        : {user_number}")
    logger.info(f"   Name        : {ProfileName}")
    logger.info(f"   Body        : {user_message if user_message else '[empty]'}")
    logger.info(f"   Has Media   : {has_media}")
    logger.info(f"   Is Voice    : {is_voice}")
    logger.info(f"   Media URL   : {MediaUrl0 if MediaUrl0 else 'None'}")
    logger.info(f"   Media Type  : {MediaContentType0 if MediaContentType0 else 'None'}")
    logger.info("━" * 60)


    reply_text = ""
    media_url = None

    if is_voice and MediaUrl0:
        logger.info("🎙️  Voice note detected → routing to voice handler")
        result = await handle_voice(user_number, MediaUrl0)
        reply_text = result.get("text", "")
        media_url = result.get("media")
    elif is_text:
        logger.info("💬 Text message detected → routing to text handler")
        reply_text = await handle_text(user_number, user_message)
    else:
        logger.warning("⚠️  Unknown message type received")
        reply_text = (
            "Sorry, I could not understand your message. "
            "Please send a text message or voice note describing your symptoms."
        )


    logger.info(f"📤 REPLY: {reply_text[:100]}...")
    twiml = build_twiml_response(reply_text, media_url)
    return Response(content=twiml.encode("utf-8"), media_type="text/xml; charset=utf-8")



async def handle_text(user_number: str, message: str) -> str:
    try:
        detect_language, get_system_language_instruction, classify_disease, hash_number, get_patient, upsert_patient = _get_modules()
    except Exception as e:
        logger.error(f"[handle_text] Module import failed: {e}")
        return "ArogyaAlert received your message. Service initializing — please try again shortly."

    user_hash = hash_number(user_number)
    
    if message.strip().lower() == "reset":
        from db.firestore_client import delete_patient
        delete_patient(user_hash)
        logger.warning(f"♻️ User {user_hash[:8]}... profile reset via command")
        return "Your profile has been reset. Please say 'Hi' to start over."


    # F1.2: Language detection
    lang_code = await detect_language(message)
    lang_instruction = get_system_language_instruction(lang_code)
    logger.info(f"[handle_text] {user_hash[:8]}... | lang={lang_code} | msg='{message[:50]}'")


    patient = get_patient(user_hash)
    if not patient:
        from db.firestore_client import create_patient
        patient = create_patient(user_hash, language=lang_code)
    else:
        upsert_patient(user_hash, {"language": lang_code})

    # F1.2.5: Onboarding check (Trigger if profile is incomplete)
    is_incomplete = not patient.get("name") or not patient.get("ward_id") or not patient.get("age")
    status = patient.get("status")
    
    if status in ["new", "onboarding"] or is_incomplete:
        from core.onboarding_handler import handle_onboarding
        reg_result = await handle_onboarding(message, lang_code, user_hash)
        if not reg_result.get("is_complete"):
            return reg_result["response"]
        return reg_result["response"]

    # F1.2.6: Post-Assessment Conversational Loop
    if status == "post_assessment":
        if message.strip().lower() in ["ok", "okay", "done"]:
            upsert_patient(user_hash, {"status": "ready", "chat_history": []})
            return "Assessment closed. ✨ I'm here if you have any other health concerns later. Take care!"
        
        # Route to conversational follow-up
        from core.classifier import handle_follow_up
        return await handle_follow_up(message, lang_code, user_hash)

    # F1.3: Disease classifier + Question Engine
    classification = await classify_disease(message, lang_code, user_hash)
    return classification.get("response", "I am having trouble understanding. Please describe your symptoms again.")



async def handle_voice(user_number: str, audio_url: str) -> dict:
    """Transcription + Logic + TTS"""
    from core.voice_handler import transcribe_voice, generate_voice_response
    
    # 1. Transcribe
    transcription = await transcribe_voice(audio_url)
    if not transcription:
        return {"text": "Sorry, I couldn't hear that clearly. Please try again."}
    
    # 2. Process the text using handle_text logic
    # We need to call handle_text or the core logic here
    # For now, let's just use handle_text but it returns a string.
    # We'll need to know the language to generate the right TTS.
    
    # To get the language, we'll run the detection inside handle_text or similar.
    text_reply = await handle_text(user_number, transcription)
    
    # 3. Detect language of the reply to pick the right voice
    # (Simple heuristic: if text has Tamil chars, use Tamil voice)
    lang = "en"
    if any("\u0b80" <= c <= "\u0bff" for c in text_reply): lang = "ta"
    elif any("\u0c80" <= c <= "\u0cff" for c in text_reply): lang = "kn"
    elif any("\u0900" <= c <= "\u097f" for c in text_reply): lang = "hi"
    
    # 4. Generate Voice Response
    voice_url = await generate_voice_response(text_reply, lang)
    
    return {"text": text_reply, "media": voice_url}

# ── FIX 1: No leading newline, single-line XML, strip BOM from message ─────
def build_twiml_response(message: str, media_url: str = None) -> str:
    safe = (
        message
        .lstrip('\ufeff\n\r ')
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    media_tag = f"<Media>{media_url}</Media>" if media_url else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Response>'
        '<Message>'
        f'<Body>{safe}</Body>'
        f'{media_tag}'
        '</Message>'
        '</Response>'
    )



if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)