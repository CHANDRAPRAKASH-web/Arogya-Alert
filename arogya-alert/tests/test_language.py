import asyncio
import sys
sys.path.insert(0, ".")

from core.language_detector import detect_language, get_system_language_instruction

TEST_CASES = [
    ("I have fever for 3 days",                           "en", "English"),
    ("मुझे 3 दिनों से बुखार है",                          "hi", "Hindi (Devanagari)"),
    ("mujhe teen din se bukhar hai",                      "hi", "Hindi transliterated"),
    ("எனக்கு 3 நாட்களாக காய்ச்சல் இருக்கிறது",           "ta", "Tamil (script)"),
    ("ನನಗೆ 3 ದಿನಗಳಿಂದ ಜ್ವರ ಬರುತ್ತಿದೆ",                  "kn", "Kannada (script)"),
    ("నాకు 3 రోజులుగా జ్వరంగా ఉంది",                     "te", "Telugu (script)"),
    ("mere pet mein dard hai",                            "hi", "Hindi transliterated (stomach)"),
]

async def run_tests():
    print("=" * 60)
    print("🧪 Language Detection Tests")
    print("=" * 60)
    passed = 0
    failed = 0
    for message, expected, description in TEST_CASES:
        result = await detect_language(message)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        if result == expected:
            passed += 1
        else:
            failed += 1
        print(f"{status} | {description}")
        print(f"       Input    : {message[:50]}")
        print(f"       Expected : {expected} | Got: {result}")
        print()
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed out of {len(TEST_CASES)}")

if __name__ == "__main__":
    asyncio.run(run_tests())
