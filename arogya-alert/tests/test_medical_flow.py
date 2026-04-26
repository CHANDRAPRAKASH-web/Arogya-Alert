import httpx
import sys

# Ensure stdout uses UTF-8 to prevent UnicodeEncodeError on Windows terminals
sys.stdout.reconfigure(encoding='utf-8')

WEBHOOK_URL = "http://localhost:8000/webhook"

def simulate_chat(phone, message):
    payload = {
        "From": phone,
        "Body": message,
        "NumMedia": "0",
        "ProfileName": "Test User",
    }
    response = httpx.post(WEBHOOK_URL, data=payload, timeout=30.0)
    print(f"USER: {message}")
    print(f"BOT : {response.text}")
    print("-" * 50)
    return response.text

if __name__ == "__main__":
    print("Testing Medical Flow (General vs Specific Disease)\n")
    
    # 1. Test General Illness (Instant Remedy)
    print("Case 1: General Illness (Cold)")
    simulate_chat("whatsapp:+911111111111", "I have a bad cold and runny nose")
    
    # 2. Test Specific Disease Screening (TB)
    print("\nCase 2: TB Screening (Follow-up Questions)")
    # Question 1
    simulate_chat("whatsapp:+912222222222", "I have been coughing for 3 weeks")
    # Question 2
    simulate_chat("whatsapp:+912222222222", "Yes, I also have night sweats")
    # Question 3
    simulate_chat("whatsapp:+912222222222", "No blood in cough")
    # Question 4
    simulate_chat("whatsapp:+912222222222", "I lost 4kg weight recently")
    # Question 5 (Final Classification)
    simulate_chat("whatsapp:+912222222222", "I feel very tired all the time")
    
    print("\nTests Complete!")
