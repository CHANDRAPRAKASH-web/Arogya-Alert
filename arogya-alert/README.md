# 🩺 ArogyaAlert
### **AI-Powered Health Surveillance & Triage for Rural India**

> Bridging the last mile between rural patients and healthcare workers through **Google AI** and real-time multilingual intelligence.

[![Built with Google Cloud](https://img.shields.io/badge/Built%20with-Google%20Cloud-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white)](https://cloud.google.com)
[![Gemini AI](https://img.shields.io/badge/Powered%20by-Gemini%20AI-8E75B2?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![Firebase](https://img.shields.io/badge/Database-Firebase-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)](https://firebase.google.com)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)

---

## 🚀 Overview

**ArogyaAlert** is an advanced, multilingual health intervention system built entirely on **Google Cloud** infrastructure. Patients interact with a WhatsApp bot to describe symptoms in their native language — English, Hindi, Tamil, or Kannada. The system uses **Google Gemini** to classify severity, conduct a detailed medical screening, and instantly sync high-risk cases to a centralized dashboard for ASHA workers.

```
Patient describes symptoms via WhatsApp
        ↓
Google Gemini AI classifies severity & runs triage
        ↓
High-risk data synced to Google Firestore
        ↓
ASHA worker notified via real-time dashboard
```

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🌍 **Multilingual NLP** | Real-time language detection and response generation in 4+ Indian languages via Gemini |
| 🧠 **Sticky Context Triage** | Stateful conversation engine maintains diagnosis context across follow-up questions |
| 🤰 **Maternal Health Tracking** | Specialized screening and check-up schedules for pregnant women |
| 📊 **ASHA Dashboard** | Google Looker Studio–style Streamlit interface with ward-level filtering and priority scoring |
| 🎙️ **Voice Integration** | Supports voice notes via Google Cloud Speech-to-Text for low-literacy communities |
| 🚨 **Emergency Detection** | High-severity keywords trigger immediate "Call 108" alerts |

---

## 🛠️ Tech Stack

### ☁️ Google Cloud & AI Core

| Layer | Technology | Purpose |
|---|---|---|
| **AI Engine** | [Google Gemini 1.5 Pro](https://ai.google.dev/gemini-api/docs) | Clinical classification, multilingual NLP, triage logic |
| **Database** | [Google Cloud Firestore](https://firebase.google.com/docs/firestore) | Real-time NoSQL for patient records, chat history & analytics |
| **Auth** | [Google Cloud IAM](https://cloud.google.com/iam) | Secure service-account-based authentication |
| **Speech** | [Google Cloud Speech-to-Text](https://cloud.google.com/speech-to-text) | Voice note transcription for accessible WhatsApp interaction |
| **Translation** | [Google Cloud Translation API](https://cloud.google.com/translate) | Fallback language normalization across regional dialects |
| **Hosting** | [Google Cloud Run](https://cloud.google.com/run) | Serverless container deployment for FastAPI backend |

### 🔧 Application Layer

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | FastAPI | High-performance async Python framework |
| **Messaging** | Twilio | WhatsApp API Gateway |
| **Dashboard** | Streamlit | Interactive ASHA worker analytics interface |

---

## 📁 Project Structure

```text
arogya-alert/
├── main.py                    # FastAPI Webhook entry point (Google Cloud Run)
├── core/                      # Intelligence Layer
│   ├── classifier.py          # Gemini-powered disease classification & follow-up logic
│   ├── question_engine.py     # Stateful triage & symptom screening engine
│   ├── onboarding.py          # Patient registration workflow
│   └── pregnancy.py           # Maternal health specialized handler
├── db/                        # Data Layer
│   └── firestore_client.py    # Google Cloud Firestore CRUD operations
├── dashboard/                 # Visualization Layer
│   ├── App.py                 # ASHA Worker Dashboard (Streamlit)
│   └── translations.py        # Multilingual UI translations
├── firebase-service-account.json  # Google Cloud IAM credentials (gitignored)
└── .env                       # Environment configurations
```

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10+
- A [Google Cloud Project](https://console.cloud.google.com/) with billing enabled
- A [Firebase project](https://console.firebase.google.com/) (Firestore enabled)
- Twilio account with WhatsApp sandbox

---

### 1. Clone the Repository

```bash
git clone <repo-url>
cd arogya-alert
```

### 2. Configure Google Cloud

1. Go to [Google Cloud Console](https://console.cloud.google.com/) → **IAM & Admin** → **Service Accounts**
2. Create a service account with the following roles:
   - `Cloud Datastore User` (Firestore access)
   - `Cloud Speech Client` (Speech-to-Text)
   - `Cloud Translation API User`
3. Download the JSON key and save it as `firebase-service-account.json` in the root directory.

Enable the required APIs:
```bash
gcloud services enable firestore.googleapis.com \
  speech.googleapis.com \
  translate.googleapis.com \
  run.googleapis.com \
  aiplatform.googleapis.com
```

### 3. Get a Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click **Create API Key** → select your Google Cloud project
3. Copy the key for use in `.env`

### 4. Set Up Environment Variables

Create a `.env` file in the root directory:

```ini
# Google Cloud
GOOGLE_APPLICATION_CREDENTIALS=./firebase-service-account.json
FIREBASE_PROJECT_ID=your-gcp-project-id

# Google Gemini AI (via Google AI Studio)
GEMINI_API_KEY=your-gemini-api-key

# Twilio (WhatsApp Gateway)
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token

# App Config
APP_ENV=development
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Services

**Backend (FastAPI on Google Cloud Run locally):**
```bash
uvicorn main:app --reload --port 8000
```

**Dashboard (Streamlit):**
```bash
streamlit run dashboard/App.py
```

---

## ☁️ Deploying to Google Cloud Run

```bash
# Build and push Docker image to Google Artifact Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/arogya-alert

# Deploy to Cloud Run
gcloud run deploy arogya-alert \
  --image gcr.io/YOUR_PROJECT_ID/arogya-alert \
  --platform managed \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your-key,FIREBASE_PROJECT_ID=your-project-id
```

---

## 🧠 How Gemini Powers the Triage

ArogyaAlert uses **Google Gemini 1.5 Pro** as its core clinical reasoning engine:

1. **Language Detection** — Gemini detects the input language (Hindi, Tamil, Kannada, English) and responds in kind.
2. **Symptom Classification** — A structured prompt feeds symptom descriptions to Gemini, which returns a severity score (LOW / MEDIUM / HIGH / CRITICAL) with a confidence rating.
3. **Dynamic Follow-Up** — Based on the classification, Gemini generates contextually appropriate follow-up questions to narrow the diagnosis.
4. **Maternal Screening** — A specialized Gemini prompt chain handles pregnancy-related queries with trimester-aware recommendations.
5. **Actionable Advice** — Responses are grounded in PHC referral protocols, providing culturally and regionally appropriate dietary and medical guidance.

```python
# Example Gemini API call in classifier.py
import google.generativeai as genai

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-1.5-pro")

response = model.generate_content(TRIAGE_PROMPT.format(symptoms=user_input))
```

---

## 🛡️ Clinical Guardrails

- **🚨 Emergency Detection**: Keywords like "chest pain", "unconscious", or "heavy bleeding" trigger immediate escalation with a **"Call 108"** alert.
- **🏥 PHC Referral Logic**: Recommendations follow Primary Health Centre protocols specific to rural India.
- **🔴 ASHA Dashboard Alerts**: Critical cases are highlighted in red with priority scores, ensuring timely follow-up.
- **🔒 Data Privacy**: All patient data is stored exclusively in **Google Cloud Firestore** with IAM-enforced access control. No data leaves the Google Cloud boundary.

---

## 📊 Google Firestore Data Schema

```json
// Collection: patients/{whatsapp_number}
{
  "name": "Meena Devi",
  "age": 28,
  "ward": "Kolar Block 4",
  "language": "kn",
  "is_pregnant": true,
  "last_contact": "2024-07-15T10:30:00Z",
  "triage_history": [
    {
      "timestamp": "2024-07-15T10:30:00Z",
      "symptoms": "fever, headache, nausea",
      "severity": "MEDIUM",
      "confidence": 0.87,
      "advice_given": "Visit PHC within 24 hours"
    }
  ]
}
```

---

## 🌐 Architecture Diagram

```
  WhatsApp User
       │
  Twilio Webhook
       │
  ┌────▼────────────────────────────┐
  │     FastAPI (Google Cloud Run)   │
  │  ┌─────────────────────────┐    │
  │  │   Google Gemini 1.5 Pro  │    │  ← AI Triage & NLP
  │  │   (Classifier + Engine)  │    │
  │  └────────────┬────────────┘    │
  └───────────────┼─────────────────┘
                  │
  ┌───────────────▼─────────────────┐
  │     Google Cloud Firestore       │  ← Patient Records & Analytics
  └───────────────┬─────────────────┘
                  │
  ┌───────────────▼─────────────────┐
  │     Streamlit ASHA Dashboard     │  ← Real-time Ward Monitoring
  └─────────────────────────────────┘
```

---

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request. Ensure all AI prompt changes are tested against the clinical guardrail suite.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

*Developed for Advanced Health Surveillance & Community Triage in Rural India.*  
*Powered by [Google Gemini](https://ai.google.dev) · [Google Cloud](https://cloud.google.com) · [Firebase](https://firebase.google.com)*
