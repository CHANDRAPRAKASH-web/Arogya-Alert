import logging
from groq import AsyncGroq
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)

groq_client = AsyncGroq(api_key=GROQ_API_KEY)

SUPPORTED_LANGUAGES = {
    "hindi":   "hi",
    "tamil":   "ta",
    "kannada": "kn",
    "telugu":  "te",
    "english": "en",
}

DEFAULT_LANGUAGE = "en"

DETECTION_PROMPT = """
You are a language detection system for a rural India health app.

Analyze the following message and identify the primary language.
The user may write in Hindi, Tamil, Kannada, Telugu, or English.
They may also use transliterated text (e.g., "mujhe bukhar hai") or Urdu script (Arabic characters)—treat these as "hindi".

Return ONLY one of these exact values — nothing else:
hindi | tamil | kannada | telugu | english

Message: "{message}"

Language:"""


async def detect_language(message: str) -> str:
    script_lang = _detect_by_script(message)
    if script_lang:
        logger.info(f"[lang_detect] Script detection → {script_lang}")
        return script_lang

    try:
        prompt = DETECTION_PROMPT.format(message=message[:200])
        response = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=20,
        )
        raw = response.choices[0].message.content.strip().lower()

        for lang_name, lang_code in SUPPORTED_LANGUAGES.items():
            if lang_name in raw:
                logger.info(f"[lang_detect] Groq → {lang_code} ({lang_name})")
                return lang_code

        logger.warning(f"[lang_detect] Unknown: '{raw}' → defaulting to 'en'")
        return DEFAULT_LANGUAGE

    except Exception as e:
        logger.error(f"[lang_detect] Groq failed: {e} → defaulting to 'en'")
        return DEFAULT_LANGUAGE


def _detect_by_script(message: str) -> str | None:
    hindi_chars   = sum(1 for c in message if '\u0900' <= c <= '\u097F')
    arabic_chars  = sum(1 for c in message if '\u0600' <= c <= '\u06FF') # Urdu/Arabic
    tamil_chars   = sum(1 for c in message if '\u0B80' <= c <= '\u0BFF')
    kannada_chars = sum(1 for c in message if '\u0C80' <= c <= '\u0CFF')
    telugu_chars  = sum(1 for c in message if '\u0C00' <= c <= '\u0C7F')

    total = len(message.strip())
    if total == 0:
        return DEFAULT_LANGUAGE

    threshold = max(1, total * 0.10)

    if (hindi_chars + arabic_chars) >= threshold:
        return "hi"
    if tamil_chars >= threshold:
        return "ta"
    if kannada_chars >= threshold:
        return "kn"
    if telugu_chars >= threshold:
        return "te"

    return None


def get_system_language_instruction(lang_code: str) -> str:
    instructions = {
        "hi": "IMPORTANT: Respond ONLY in Hindi (Devanagari script). Do not use English.",
        "ta": "IMPORTANT: Respond ONLY in Tamil script. Do not use English.",
        "kn": "IMPORTANT: Respond ONLY in Kannada script. Do not use English.",
        "te": "IMPORTANT: Respond ONLY in Telugu script. Do not use English.",
        "en": "Respond in clear, simple English. Avoid medical jargon.",
    }
    return instructions.get(lang_code, instructions["en"])
