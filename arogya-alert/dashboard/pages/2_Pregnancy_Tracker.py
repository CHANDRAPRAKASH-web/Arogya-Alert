import os
import sys
import streamlit as st

sys.path.insert(0, ".")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from google.cloud import firestore
from config import FIREBASE_PROJECT_ID
from dashboard.translations import TRANSLATIONS, LANG_OPTIONS, WARD_NAMES, PATIENT_NAMES
from db.firestore_client import mark_pregnancy_visited

st.set_page_config(page_title="ArogyaAlert | Pregnancy Tracker", layout="wide", page_icon="🤰")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, .stApp { background-color: #111827; color: #f9fafb; font-family: 'Inter', sans-serif; }
    section[data-testid="stSidebar"] { background-color: #1f2937 !important; }
    .block-container { padding: 1.5rem 2rem; }
    .metric-card { background: #1f2937; border: 1px solid #374151; border-radius: 14px; padding: 22px 24px; }
    .metric-title { color: #9ca3af; font-size: 13px; font-weight: 500; margin-bottom: 6px; }
    .metric-value { font-size: 38px; font-weight: 700; line-height: 1.1; }
    .metric-sub { font-size: 12px; margin-top: 6px; }
    .section-header { color: #6b7280; font-size: 11px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; margin: 24px 0 12px 0; }
    .ward-header { background: #1f2937; border: 1px solid #374151; border-radius: 14px; padding: 16px 20px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }
    .status-visited { background: #065f46; color: #d1fae5; border-radius: 6px; padding: 6px 12px; font-size: 12px; font-weight: 700; text-align: center; }
    .badge-highrisk { background: #fee2e2; color: #991b1b; border-radius: 999px; padding: 3px 10px; font-size: 11px; font-weight: 700; }
    .badge-normal { background: #d1fae5; color: #065f46; border-radius: 999px; padding: 3px 10px; font-size: 11px; font-weight: 700; }
    .week-pill { background: #312e81; color: #a5b4fc; border-radius: 999px; padding: 4px 12px; font-size: 12px; font-weight: 600; }
    .progress-container { background: #374151; border-radius: 999px; height: 8px; width: 140px; display: inline-block; vertical-align: middle; }
    .progress-fill { background: linear-gradient(90deg, #6366f1, #a855f7); height: 8px; border-radius: 999px; }
    .overdue-text { color: #ef4444; font-weight: 600; }
    div[data-testid="stExpander"] { background: #1f2937; border: 1px solid #374151; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# ── Language selector (synced with main dashboard) ─────────────────────
with st.sidebar:
    st.markdown("### 🌐 Language / ಭಾಷೆ / மொழி")
    chosen_label = st.selectbox("Select language", list(LANG_OPTIONS.keys()), label_visibility="collapsed")
    lang = LANG_OPTIONS[chosen_label]

T = TRANSLATIONS[lang]

PREG_LABELS = {
    "en": {
        "title": "🤰 Pregnancy Tracker — Hoskote Block",
        "subtitle": "Antenatal care monitoring across all wards",
        "total_preg": "Total Pregnant Women",
        "high_risk": "High Risk",
        "due_soon": "Due This Month",
        "missed_checkup": "Missed Checkups",
        "wards_section": "WARD-WISE PREGNANCY STATUS",
        "col_name": "MOTHER",
        "col_week": "WEEK",
        "col_progress": "CHECKUPS DONE",
        "col_next": "NEXT CHECKUP",
        "col_status": "STATUS",
        "col_contact": "LAST CONTACT",
        "col_action": "ACTION",
        "status_highrisk": "High Risk",
        "status_normal": "Normal",
        "delivery_imminent": "Delivery imminent",
        "days_ago": "{} days ago",
        "today": "Today",
        "no_data": "No pregnant women registered in this ward.",
        "footer": "8 antenatal checkup protocol — MOHFW Guidelines",
        "visited": "Visited",
        "mark_visited": "Mark Visited",
    },
    "kn": {
        "title": "🤰 ಗರ್ಭಿಣಿ ಟ್ರ್ಯಾಕರ್ — ಹೊಸಕೋಟೆ ಬ್ಲಾಕ್",
        "subtitle": "ಎಲ್ಲಾ ವಾರ್ಡ್‌ಗಳಲ್ಲಿ ಪ್ರಸವಪೂರ್ವ ಆರೈಕೆ ಮೇಲ್ವಿಚಾರಣೆ",
        "total_preg": "ಒಟ್ಟು ಗರ್ಭಿಣಿ ಮಹಿಳೆಯರು",
        "high_risk": "ಅಪಾಯಕಾರಿ",
        "due_soon": "ಈ ತಿಂಗಳು ಹೆರಿಗೆ",
        "missed_checkup": "ತಪ್ಪಿದ ಚೆಕಪ್‌ಗಳು",
        "wards_section": "ವಾರ್ಡ್‌ವಾರು ಗರ್ಭಾವಸ್ಥೆ ಸ್ಥಿತಿ",
        "col_name": "ತಾಯಿ",
        "col_week": "ವಾರ",
        "col_progress": "ಚೆಕಪ್ ಪೂರ್ಣ",
        "col_next": "ಮುಂದಿನ ಚೆಕಪ್",
        "col_status": "ಸ್ಥಿತಿ",
        "col_contact": "ಕೊನೆಯ ಸಂಪರ್ಕ",
        "col_action": "ಕ್ರಮ",
        "status_highrisk": "ಅಪಾಯ",
        "status_normal": "ಸಾಮಾನ್ಯ",
        "delivery_imminent": "ಹೆರಿಗೆ ಸನ್ನಿಹಿತ",
        "days_ago": "{} ದಿನಗಳ ಹಿಂದೆ",
        "today": "ಇಂದು",
        "no_data": "ಈ ವಾರ್ಡ್‌ನಲ್ಲಿ ನೋಂದಾಯಿಸಿದ ಗರ್ಭಿಣಿ ಮಹಿಳೆಯರಿಲ್ಲ.",
        "footer": "8 ಪ್ರಸವಪೂರ್ವ ತಪಾಸಣೆ ಪ್ರೋಟೋಕಾಲ್ — MOHFW ಮಾರ್ಗಸೂಚಿಗಳು",
        "visited": "ಭೇಟಿ ನೀಡಲಾಗಿದೆ",
        "mark_visited": "ಭೇಟಿ ಎಂದು ಗುರುತಿಸಿ",
    },
    "ta": {
        "title": "🤰 கர்ப்பிணி கண்காணிப்பு — ஹொஸ்கோட்டே தொகுதி",
        "subtitle": "அனைத்து வார்டுகளிலும் மகப்பேறுக்கு முந்தைய பராமரிப்பு",
        "total_preg": "மொத்த கர்ப்பிணி பெண்கள்",
        "high_risk": "அதிக ஆபத்து",
        "due_soon": "இந்த மாதம் பிரசவம்",
        "missed_checkup": "தவறிய பரிசோதனைகள்",
        "wards_section": "வார்டு வாரியான நிலை",
        "col_name": "தாய்",
        "col_week": "வாரம்",
        "col_progress": "சோதனைகள் முடிந்தவை",
        "col_next": "அடுத்த பரிசோதனை",
        "col_status": "நிலை",
        "col_contact": "கடைசி தொடர்பு",
        "col_action": "நடவடிக்கை",
        "status_highrisk": "அதிக ஆபத்து",
        "status_normal": "சாதாரண",
        "delivery_imminent": "பிரசவம் நெருங்கியது",
        "days_ago": "{} நாட்களுக்கு முன்பு",
        "today": "இன்று",
        "no_data": "இந்த வார்டில் பதிவுசெய்த கர்ப்பிணி பெண்கள் இல்லை.",
        "footer": "8 மகப்பேறுக்கு முந்தைய பரிசோதனை நெறிமுறை — MOHFW வழிகாட்டுதல்கள்",
        "visited": "சந்திக்கப்பட்டது",
        "mark_visited": "சந்தித்ததாகக் குறி",
    }
}

PT = PREG_LABELS[lang]

@st.cache_resource
def get_db():
    cred = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "./firebase-service-account.json")
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred
    return firestore.Client(project=FIREBASE_PROJECT_ID)

db = get_db()

# ── Fetch data ─────────────────────────────────────────────────────────
all_preg = [doc.to_dict() | {"id": doc.id} for doc in db.collection("pregnant_women").stream()]
ward_ids = ["ward_3", "ward_7", "ward_12"]

# ── Page Header ────────────────────────────────────────────────────────
st.markdown(f"<h2 style='margin-bottom:4px;'>{PT['title']}</h2>", unsafe_allow_html=True)
st.markdown(f"<p style='color:#9ca3af;margin-top:0;'>{PT['subtitle']}</p>", unsafe_allow_html=True)
st.markdown("---")

# ── KPI Cards ──────────────────────────────────────────────────────────
total_preg = len(all_preg)
high_risk_count = sum(1 for p in all_preg if p.get("high_risk"))
due_soon = sum(1 for p in all_preg if p.get("week_of_pregnancy", 0) >= 36)
missed = sum(1 for p in all_preg if p.get("checkups_done", 0) < 4) # Simplified check

c1, c2, c3, c4 = st.columns(4)
kpi_cards = [
    (c1, PT["total_preg"],    str(total_preg),      "#6366f1"),
    (c2, PT["high_risk"],     str(high_risk_count),  "#ef4444"),
    (c3, PT["due_soon"],      str(due_soon),          "#f59e0b"),
    (c4, PT["missed_checkup"], str(missed),           "#10b981"),
]
for col, title, val, color in kpi_cards:
    with col:
        st.markdown(f"""<div class="metric-card">
<div class="metric-title">{title}</div>
<div class="metric-value" style="color:{color};">{val}</div>
</div>""", unsafe_allow_html=True)

st.markdown(f"<div class='section-header'>{PT['wards_section']}</div>", unsafe_allow_html=True)

# ── Ward-wise listing ──────────────────────────────────────────────────
for ward_id in ward_ids:
    ward_preg = [p for p in all_preg if p.get("ward_id") == ward_id]
    if not ward_preg:
        continue

    ward_display = WARD_NAMES.get(ward_id, {}).get(lang, ward_id)
    hr_in_ward = sum(1 for p in ward_preg if p.get("high_risk"))

    with st.expander(f"{ward_display}  |  {len(ward_preg)} {PT['total_preg']}  ·  {hr_in_ward} {PT['high_risk']}"):
        # Headers
        h_cols = st.columns([2, 1.2, 3, 1.5, 1.5, 1.2, 1.5])
        h_cols[0].markdown(f"<div class='section-header'>{PT['col_name']}</div>", unsafe_allow_html=True)
        h_cols[1].markdown(f"<div class='section-header'>{PT['col_week']}</div>", unsafe_allow_html=True)
        h_cols[2].markdown(f"<div class='section-header'>{PT['col_progress']}</div>", unsafe_allow_html=True)
        h_cols[3].markdown(f"<div class='section-header'>{PT['col_next']}</div>", unsafe_allow_html=True)
        h_cols[4].markdown(f"<div class='section-header'>{PT['col_status']}</div>", unsafe_allow_html=True)
        h_cols[5].markdown(f"<div class='section-header'>{PT['col_contact']}</div>", unsafe_allow_html=True)
        h_cols[6].markdown(f"<div class='section-header'>{PT['col_action']}</div>", unsafe_allow_html=True)
        
        for p in sorted(ward_preg, key=lambda x: -x.get("week_of_pregnancy", 0)):
            doc_id = p.get("id")
            eng_name = p.get("name", "?")
            disp_name = PATIENT_NAMES.get(lang, {}).get(eng_name, eng_name)
            week = p.get("week_of_pregnancy", 0)
            done = p.get("checkups_done", 0)
            pct = int((done / 8) * 100)
            next_ck = p.get("next_checkup_date", "—")
            next_lbl = p.get("next_checkup_label", "")
            days = p.get("days_since_contact", 0)
            is_hr = p.get("high_risk", False)
            is_visited = p.get("is_visited", False)

            if next_ck == "Delivery imminent":
                next_ck = PT["delivery_imminent"]

            # Row columns
            r_cols = st.columns([2, 1.2, 3, 1.5, 1.5, 1.2, 1.5])
            
            # Mother Info
            r_cols[0].markdown(f"<div style='padding:10px 0;'><b>{disp_name}</b><br><small style='color:#9ca3af;'>F/{p.get('age','')}</small></div>", unsafe_allow_html=True)
            
            # Week Pill
            r_cols[1].markdown(f"<div style='padding:15px 0;'><span class='week-pill'>Wk {week}</span></div>", unsafe_allow_html=True)
            
            # Progress Bar
            r_cols[2].markdown(f"""<div style='padding:10px 0;'>
<div style="display:flex;align-items:center;gap:10px;">
<div class="progress-container"><div class="progress-fill" style="width:{pct}%;"></div></div>
<span style="font-size:12px;color:#d1d5db;">{done}/8</span>
</div>
<div style="font-size:11px;color:#9ca3af;margin-top:4px;">{next_lbl}</div>
</div>""", unsafe_allow_html=True)
            
            # Next Checkup
            r_cols[3].markdown(f"<div style='padding:15px 0;font-size:12px;'>{next_ck}</div>", unsafe_allow_html=True)
            
            # Status Badge
            risk_reasons = p.get("risk_reasons", [])
            if risk_reasons:
                risk_html = ""
                for r in risk_reasons:
                    title = r.get('title','') if isinstance(r, dict) else r
                    risk_html += f"<div style='color:#fca5a5;font-size:10px;'>⚠ {title}</div>"
                r_cols[4].markdown(f"<div style='padding:10px 0;'><span class='badge-highrisk'>{PT['status_highrisk']}</span>{risk_html}</div>", unsafe_allow_html=True)
            else:
                r_cols[4].markdown(f"<div style='padding:15px 0;'><span class='badge-normal'>{PT['status_normal']}</span></div>", unsafe_allow_html=True)
            
            # Contact
            if days > 10:
                contact_html = f"<span class='overdue-text'>{PT['days_ago'].format(days)}</span>"
            elif days > 0:
                contact_html = PT["days_ago"].format(days)
            else:
                contact_html = PT["today"]
            r_cols[5].markdown(f"<div style='padding:15px 0;font-size:13px;'>{contact_html}</div>", unsafe_allow_html=True)
            
            # Action Button
            with r_cols[6]:
                st.markdown("<div style='padding:12px 0;'>", unsafe_allow_html=True)
                if is_visited:
                    st.markdown(f"<div class='status-visited'>{PT['visited']}</div>", unsafe_allow_html=True)
                else:
                    if st.button(PT["mark_visited"], key=f"preg_visit_{doc_id}"):
                        mark_pregnancy_visited(doc_id, True)
                        st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<hr style='margin:0; border-color:#1f2937;'>", unsafe_allow_html=True)

st.markdown(f"<br><center><p style='color:#4b5563;font-size:12px;'>{PT['footer']}</p></center>", unsafe_allow_html=True)
