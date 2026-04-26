import os
import aiohttp
import logging
import edge_tts
import cloudinary
import cloudinary.uploader
from groq import AsyncGroq
from config import (
    GROQ_API_KEY, WHISPER_MODEL, 
    CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET,
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN
)

logger = logging.getLogger(__name__)

# Configure Cloudinary
cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET
)

groq_client = AsyncGroq(api_key=GROQ_API_KEY)

# Map our internal language codes to Edge-TTS voice names
VOICE_MAP = {
    "en": "en-IN-NeerjaNeural",
    "ta": "ta-IN-PallaviNeural",
    "kn": "kn-IN-SapnaNeural",
    "hi": "hi-IN-SwaraNeural"
}

async def transcribe_voice(audio_url: str) -> str:
    """Downloads audio from Twilio (with auth) and transcribes it using Groq Whisper."""
    try:
        temp_filename = "temp_voice.ogg"
        
        # 1. Download the file with Twilio Basic Auth
        auth = aiohttp.BasicAuth(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        async with aiohttp.ClientSession(auth=auth) as session:
            async with session.get(audio_url) as resp:
                if resp.status == 200:
                    with open(temp_filename, "wb") as f:
                        f.write(await resp.read())
                else:
                    logger.error(f"[voice] Failed to download audio: {resp.status} (Check Twilio credentials)")
                    return ""

        # 2. Transcribe using Groq
        with open(temp_filename, "rb") as file:
            translation = await groq_client.audio.transcriptions.create(
                file=(temp_filename, file.read()),
                model=WHISPER_MODEL,
                response_format="text"
            )
        
        # Cleanup
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
            
        logger.info(f"[voice] Transcribed: {translation}")
        return translation
    except Exception as e:
        logger.error(f"[voice] Transcription error: {e}")
        return ""

async def generate_voice_response(text: str, lang_code: str) -> str:
    """Converts text to speech and returns a Cloudinary URL."""
    try:
        voice = VOICE_MAP.get(lang_code, VOICE_MAP["en"])
        output_file = f"response_{lang_code}.mp3"
        
        # 1. Generate TTS
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
        
        # 2. Upload to Cloudinary
        upload_result = cloudinary.uploader.upload(
            output_file, 
            resource_type="video", # Cloudinary treats mp3 as video
            folder="arogya_voice"
        )
        
        # Cleanup
        if os.path.exists(output_file):
            os.remove(output_file)
            
        return upload_result.get("secure_url")
    except Exception as e:
        logger.error(f"[voice] TTS/Upload error: {e}")
        return ""
