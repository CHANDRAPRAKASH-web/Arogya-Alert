import httpx
import sys

# Ensure stdout uses UTF-8 to prevent UnicodeEncodeError on Windows terminals
sys.stdout.reconfigure(encoding='utf-8')

WEBHOOK_URL = "http://localhost:8000/webhook"

def test_text_message():
    payload = {
        "From": "whatsapp:+919876543210",
        "Body": "I have fever and headache for 3 days",
        "NumMedia": "0",
        "ProfileName": "Ravi Kumar",
    }
    response = httpx.post(WEBHOOK_URL, data=payload, timeout=30.0)
    print("Status:", response.status_code)
    print("Response XML:\n", response.text)
    assert response.status_code == 200
    assert "<Message>" in response.text
    print("✅ Text message test PASSED\n")


def test_voice_message():
    payload = {
        "From": "whatsapp:+919876543210",
        "Body": "",
        "NumMedia": "1",
        "MediaUrl0": "https://api.twilio.com/fake-audio-url.ogg",
        "MediaContentType0": "audio/ogg",
        "ProfileName": "Lakshmi",
    }
    response = httpx.post(WEBHOOK_URL, data=payload, timeout=30.0)
    print("Status:", response.status_code)
    print("Response XML:\n", response.text)
    assert response.status_code == 200
    assert "Voice" in response.text
    print("✅ Voice message test PASSED\n")


def test_empty_message():
    payload = {
        "From": "whatsapp:+919876543210",
        "Body": "",
        "NumMedia": "0",
        "ProfileName": "Test User",
    }
    response = httpx.post(WEBHOOK_URL, data=payload, timeout=30.0)
    print("Status:", response.status_code)
    print("Response XML:\n", response.text)
    assert response.status_code == 200
    print("✅ Empty message test PASSED\n")


def test_hindi_message():
    payload = {
        "From": "whatsapp:+919876543211",
        "Body": "मुझे बुखार है",
        "NumMedia": "0",
        "ProfileName": "Ramesh",
    }
    response = httpx.post(WEBHOOK_URL, data=payload, timeout=30.0)
    print("Status:", response.status_code)
    print("Response XML:\n", response.text)
    assert response.status_code == 200
    print("✅ Hindi message test PASSED\n")


def test_emergency():
    payload = {
        "From": "whatsapp:+919876543212",
        "Body": "chest pain and can't breathe",
        "NumMedia": "0",
        "ProfileName": "Emergency User",
    }
    response = httpx.post(WEBHOOK_URL, data=payload, timeout=30.0)
    print("Status:", response.status_code)
    print("Response XML:\n", response.text)
    assert response.status_code == 200
    assert "108" in response.text
    print("✅ Emergency test PASSED\n")


if __name__ == "__main__":
    print("Running ArogyaAlert Webhook Tests...\n")
    print("=" * 50)
    test_text_message()
    test_voice_message()
    test_empty_message()
    test_hindi_message()
    test_emergency()
    print("=" * 50)
    print("🎉 All tests passed!")
