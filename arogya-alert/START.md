# ArogyaAlert — How to Run

## Step 1 — Start FastAPI server
```bash
cd arogya-alert
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Step 2 — Start ngrok (separate terminal)
Place ngrok.exe in the arogya-alert folder, then:
```bash
# Windows
ngrok.exe http 8000

# Or if ngrok is in PATH
ngrok http 8000
```
Copy the https:// URL shown.

## Step 3 — Configure Twilio
1. Go to console.twilio.com
2. Messaging → Try it out → Send a WhatsApp message
3. Sandbox Settings → paste your ngrok URL + /webhook
   Example: https://abc123.ngrok-free.app/webhook
4. Method: HTTP POST → Save

## Step 4 — Join Twilio Sandbox on WhatsApp
Send your sandbox join code to +1 415 523 8886 on WhatsApp
Example: "join silver-tiger"

## Step 5 — Test
Open browser: http://localhost:8000 → should show JSON health check

Run tests (while server is running):
```bash
python tests/simulate_twilio.py
```

## Step 6 — Test Language Detection
```bash
python tests/test_language.py
```

## Step 7 — Test Classifier
```bash
python tests/test_classifier.py
```

## Common Fixes
- ngrok URL expired → restart ngrok → update Twilio sandbox URL
- 422 error → check Twilio is sending HTTP POST not GET
- Firestore 403 → Firebase console → Firestore → Rules → set test mode
