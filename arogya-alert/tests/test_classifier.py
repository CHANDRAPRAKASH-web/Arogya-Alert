import asyncio
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, ".")
from core.classifier import classify_disease

TEST_CASES = [
    ("I have cough for 3 weeks with night sweats and weight loss", "en", "tb",           "TB classic"),
    ("Fever for 4 days, severe headache, pain behind eyes, rash",  "en", "dengue",       "Dengue classic"),
    ("I feel very thirsty all the time and urinate frequently",    "en", "diabetes",     "Diabetes classic"),
    ("My child looks pale, feels dizzy, and eats very little",     "en", "anaemia",      "Anaemia — child"),
    ("Loose stools 6 times today, stomach cramps",                 "en", "diarrhoea",    "Diarrhoea acute"),
    ("My knee is paining for 2 days",                              "en", "out_of_scope", "OOS — knee pain"),
    ("Hello",                                                       "en", "out_of_scope", "OOS — greeting"),
    ("chest pain and can't breathe",                               "en", "emergency",    "Emergency"),
]

DUMMY_HASH = "test_user_hash_abc123"

async def run_tests():
    print("=" * 65)
    print("🧪 Disease Classifier Tests")
    print("=" * 65)
    passed = 0
    failed = 0
    for i, (message, lang, expected, description) in enumerate(TEST_CASES):
        test_hash = f"test_user_{i}"
        result = await classify_disease(message, lang, test_hash)
        got = result["disease"]
        conf = result.get("confidence", 0)
        status = "✅ PASS" if got == expected else "❌ FAIL"
        if got == expected:
            passed += 1
        else:
            failed += 1
        print(f"\n{status} | {description}")
        print(f"  Input    : {message[:60]}")
        
        if not result.get("should_proceed"):
            print(f"  Result   : 🤖 Asked follow-up -> {result.get('response')}")
        else:
            print(f"  Expected : {expected} | Got: {got} (conf={conf:.2f})")
    print("\n" + "=" * 65)
    print(f"Results: {passed} passed, {failed} failed out of {len(TEST_CASES)}")

if __name__ == "__main__":
    asyncio.run(run_tests())
