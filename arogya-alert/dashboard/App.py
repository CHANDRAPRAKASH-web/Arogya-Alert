import os
import sys
import streamlit as st
from google.cloud import firestore

sys.path.insert(0, ".")
from config import FIREBASE_PROJECT_ID
from dashboard.translations import TRANSLATIONS, LANG_OPTIONS, WARD_NAMES, PATIENT_NAMES, DISEASE_NAMES
from db.firestore_client import get_db, mark_patient_visited

st.set_page_config(page_title="ArogyaAlert ASHA Dashboard", layout="wide", page_icon="🩺")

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
    .ward-card { background: #1f2937; border: 1px solid #374151; border-radius: 14px; padding: 22px 24px; margin-bottom: 16px; }
    .ward-card:hover { border-color: #4b5563; }
    .badge { display: inline-block; padding: 3px 12px; border-radius: 999px; font-size: 11px; font-weight: 700; }
    .badge-critical { background: #fee2e2; color: #991b1b; }
    .badge-high { background: #fef3c7; color: #92400e; }
    .badge-moderate { background: #dbeafe; color: #1e40af; }
    .progress-wrap { flex: 1; }
    .progress-label { font-size: 11px; color: #9ca3af; margin-bottom: 4px; }
    .progress-bar-bg { height: 5px; background: #374151; border-radius: 3px; }
    .progress-bar-fill { height: 5px; border-radius: 3px; }
    .ward-meta { margin-top: 14px; font-size: 13px; font-weight: 600; color: #d1d5db; }
    .patient-table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    .patient-table th { padding: 10px 12px; font-size: 11px; color: #6b7280; font-weight: 700; letter-spacing: 0.08em; border-bottom: 1px solid #374151; }
    .patient-table td { padding: 13px 12px; font-size: 13px; border-bottom: 1px solid #1f2937; }
    .dis-badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; }
    .dis-tb { background: #fee2e2; color: #991b1b; }
    .dis-dengue { background: #ffedd5; color: #9a3412; }
    .dis-diabetes { background: #ede9fe; color: #5b21b6; }
    .dis-anaemia { background: #ccfbf1; color: #115e59; }
    .dis-diarrhoea { background: #fce7f3; color: #9d174d; }
    .dis-unknown { background: #374151; color: #9ca3af; }
    .overdue { color: #ef4444; font-weight: 600; }
    .status-visited { background: #dcfce7; color: #166534; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 700; }
    .status-pending { background: #fef3c7; color: #92400e; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 700; }
    
    /* Custom button styling */
    div.stButton > button {
        width: 100%;
        background-color: #374151;
        color: white;
        border: none;
        padding: 4px 8px;
        font-size: 11px;
        border-radius: 6px;
    }
    div.stButton > button:hover {
        background-color: #4b5563;
        border-color: #6b7280;
    }
    div[data-testid="stExpander"] { background: #1f2937; border: 1px solid #374151; border-radius: 12px; }
    div[data-testid="stExpander"] summary { font-size: 13px; color: #d1d5db; }
    .stSelectbox > div > div { background-color: #1f2937 !important; border-color: #374151 !important; color: #f9fafb !important; }
</style>
""", unsafe_allow_html=True)

# ── Language Selector ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🌐 Language / ಭಾಷೆ / மொழி")
    chosen_label = st.selectbox("Select language", list(LANG_OPTIONS.keys()), label_visibility="collapsed")
    lang = LANG_OPTIONS[chosen_label]

T = TRANSLATIONS[lang]

@st.cache_resource
def get_db():
    cred = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "./firebase-service-account.json")
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred
    return firestore.Client(project=FIREBASE_PROJECT_ID)

db = get_db()

@st.cache_data(ttl=3600)
def translate_detail(text, target_lang):
    if not text or text == "—" or target_lang == "en":
        return text
    from groq import Groq
    from config import GROQ_API_KEY, GROQ_MODEL
    client = Groq(api_key=GROQ_API_KEY)
    try:
        t_resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": f"Translate this medical summary to {target_lang}: {text}. Return ONLY the translation."}],
            temperature=0
        )
        return t_resp.choices[0].message.content.strip()
    except:
        return text

# ── Sidebar Filters ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("---")
    st.markdown(f"### {T['filter_title']}")
    
    # Ward Filter
    ward_options = {wid: WARD_NAMES.get(wid, {}).get(lang, wid) for wid in WARD_NAMES.keys()}
    f_wards = st.multiselect(T["filter_ward"], options=list(ward_options.keys()), 
                           default=list(ward_options.keys()), 
                           format_func=lambda x: ward_options[x])
    
    # Risk Level Filter
    risk_options = {"critical": T["stage_critical"], "moderate": T["stage_moderate"], 
                    "early": T["stage_early"], "follow_up": T["stage_follow_up"]}
    f_risks = st.multiselect(T["filter_risk"], options=list(risk_options.keys()), 
                           default=list(risk_options.keys()), 
                           format_func=lambda x: risk_options[x])
    
    # Visit Status Filter
    status_map = {"All": T["status_all"], "Visited": T["status_visited"], "Pending": T["status_pending"]}
    f_status_label = st.radio(T["filter_status"], options=list(status_map.values()), index=0)
    f_status = next(k for k, v in status_map.items() if v == f_status_label)
    
    # Gender Filter
    f_genders = st.multiselect(T["filter_gender"], options=["Male", "Female", "Other"], default=["Male", "Female", "Other"])
    
    # Disease Filter
    core_diseases = ["tb", "dengue", "diabetes", "anaemia", "diarrhoea"]
    d_options = {d: DISEASE_NAMES.get(lang, {}).get(d, d.upper()) for d in core_diseases}
    d_options["general"] = T["disease_common"]
    
    f_diseases = st.multiselect(T["filter_disease"], options=list(d_options.keys()), 
                              default=list(d_options.keys()),
                              format_func=lambda x: d_options[x])

    # Search Filter
    f_search = st.text_input(T["filter_search"], placeholder="Type name...")

    if st.button("🔄 Reset Filters"):
        st.rerun()

# ── Fetch & Filter Data ──────────────────────────────────────────────
all_patients = [doc.to_dict() | {"id": doc.id} for doc in db.collection("patients").stream()]
wards = [doc.to_dict() | {"id": doc.id} for doc in db.collection("ward_summary").stream()]

# Apply Filters to Patients
filtered_patients = []
for p in all_patients:
    # 1. Ward Filter
    if f_wards and p.get("ward_id") not in f_wards: continue
    
    # 2. Risk/Stage Filter
    stage = p.get("disease_stage", "early")
    if f_risks and stage not in f_risks: continue
    
    # 3. Visit Status Filter
    is_visited = p.get("is_visited", False)
    if f_status == "Visited" and not is_visited: continue
    if f_status == "Pending" and is_visited: continue
    
    # 4. Gender Filter
    gender_raw = str(p.get("gender", "")).upper()
    gender_map = {"M": "Male", "F": "Female", "MALE": "Male", "FEMALE": "Female"}
    gender_norm = gender_map.get(gender_raw, "Other")
    if f_genders and gender_norm not in f_genders: continue

    # 5. Disease Filter
    p_dis = str(p.get("disease_suspected", "")).lower()
    # Normalize: any disease not in core 5 is treated as 'general' for this filter
    norm_dis = p_dis if p_dis in core_diseases else "general"
    if f_diseases and norm_dis not in f_diseases: continue
    
    # 6. Search Filter
    if f_search:
        p_name = str(p.get("name", "")).lower()
        if f_search.lower() not in p_name: continue
        
    filtered_patients.append(p)

# Filter Wards to show only those in selection
wards = [w for w in wards if w.get("id") in f_wards]
wards = sorted(wards, key=lambda x: x.get("priority_score", 0), reverse=True)
all_patients = filtered_patients # Update global list for the rest of the app

# ── Header ─────────────────────────────────────────────────────────────
st.markdown(f"<h2 style='margin-bottom:4px;'>{T['title']}</h2>", unsafe_allow_html=True)
st.markdown("---")

# ── KPI Cards (based on filtered data) ─────────────────────────────────
total_patients = len(all_patients)
total_critical = sum(1 for p in all_patients if p.get("disease_stage") == "critical")
total_overdue  = sum(1 for p in all_patients if p.get("days_since_contact", 0) > 7)

c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, T["total_patients"],    str(total_patients), T["week_increase"],  "#10b981"),
    (c2, T["critical_cases"],    str(total_critical), T["needs_visit"],    "#ef4444"),
    (c3, T["overdue_followups"], str(total_overdue),  T["no_contact"],     "#f59e0b"),
    (c4, T["resolved_month"],    "31",                T["referred_phc"],   "#10b981"),
]
for col, title, val, sub, color in cards:
    with col:
        st.markdown(f"""<div class="metric-card">
<div class="metric-title">{title}</div>
<div class="metric-value" style="color:{color};">{val}</div>
<div class="metric-sub" style="color:{color};">{sub}</div>
</div>""", unsafe_allow_html=True)

# ── Ward Cards ─────────────────────────────────────────────────────────
st.markdown(f"<div class='section-header'>{T['wards_priority']}</div>", unsafe_allow_html=True)

colors = {"tb": "#ef4444", "dengue": "#f97316", "diabetes": "#8b5cf6", "anaemia": "#14b8a6", "diarrhoea": "#ec4899"}
stage_map = {"critical": T["stage_critical"], "moderate": T["stage_moderate"],
             "early": T["stage_early"], "follow_up": T["stage_follow_up"]}

for ward in wards:
    score = ward.get("priority_score", 0)
    if score > 75:
        badge_cls, badge_txt, border_col = "badge-critical", T["badge_critical"], "#ef4444"
    elif score > 50:
        badge_cls, badge_txt, border_col = "badge-high", T["badge_high"], "#f59e0b"
    else:
        badge_cls, badge_txt, border_col = "badge-moderate", T["badge_moderate"], "#3b82f6"

    counts = ward.get("disease_counts", {})
    max_count = max(counts.values()) if any(counts.values()) else 1

    bars_html = ""
    for d_key, color in colors.items():
        count = counts.get(d_key, 0)
        pct = min(100, int((count / (max_count * 1.5)) * 100)) if max_count > 0 else 0
        bars_html += f"""<div class="progress-wrap">
<div class="progress-label">{d_key.capitalize()} ({count})</div>
<div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{pct}%;background:{color};"></div></div>
</div>"""

    ward_id = ward.get("id", "")
    ward_name = WARD_NAMES.get(ward_id, {}).get(lang, ward.get("name", "Unknown"))
    ward_html = f"""<div class="ward-card" style="border-left:4px solid {border_col};">
<div style="display:flex;justify-content:space-between;align-items:center;">
<h3 style="margin:0;">{ward_name}</h3>
<span class="badge {badge_cls}">{badge_txt}</span>
</div>
<div style="display:flex;gap:16px;margin-top:14px;">{bars_html}</div>
<div class="ward-meta">{ward.get('total_patients',0)} {T['patients_label']} &middot; {ward.get('critical_count',0)} {T['critical_label']} &middot; {ward.get('overdue_count',0)} {T['overdue_label']}</div>
</div>"""
    st.markdown(ward_html, unsafe_allow_html=True)

    with st.expander(T["view_patients"].format(ward_name)):
        ward_patients = [p for p in all_patients if p.get("ward_id") == ward.get("id")]
        if not ward_patients:
            st.info(T["no_patients"])
            continue

        # Table Headers
        h_cols = st.columns([2, 1.5, 4, 1.5, 1.5])
        h_cols[0].markdown(f"<span class='section-header'>{T['col_patient']}</span>", unsafe_allow_html=True)
        h_cols[1].markdown(f"<span class='section-header'>{T['col_disease']}</span>", unsafe_allow_html=True)
        h_cols[2].markdown(f"<span class='section-header'>{T['col_symptoms']}</span>", unsafe_allow_html=True)
        h_cols[3].markdown(f"<span class='section-header'>{T['col_contact']}</span>", unsafe_allow_html=True)
        h_cols[4].markdown(f"<span class='section-header'>{T['col_action']}</span>", unsafe_allow_html=True)

        for idx, p in enumerate(ward_patients):
            doc_id = p.get("id", str(idx))
            user_hash = p.get("user_hash", doc_id)
            # 1. Try dynamic translations from Firestore
            translations = p.get("name_translations", {})
            raw_name = p.get("name", "?")
            
            if lang in translations:
                disp_name = translations[lang]
            elif lang == "en" and "en" in translations:
                disp_name = translations["en"]
            else:
                # 2. Try static mapping
                disp_name = PATIENT_NAMES.get(lang, {}).get(raw_name, raw_name)
            
            disease = p.get("disease_suspected", "unknown")
            stage_raw = p.get("disease_stage", "")
            # 3. Try dynamic symptom summaries in native language
            detail_translations = p.get("stage_detail_translations", {})
            if lang in detail_translations:
                detail = detail_translations[lang]
            else:
                detail = p.get("stage_detail", "") or detail_translations.get("en", "")
            
            days = p.get("days_since_contact", 0)
            stage_label = stage_map.get(stage_raw, stage_raw.capitalize())

            if days > 7:
                contact_html = f"<span class='overdue'>{T['days_ago'].format(days)}</span>"
            elif days > 0:
                contact_html = T["days_ago"].format(days)
            else:
                contact_html = T["today"]

            is_visited = p.get("is_visited", False)
            
            row_cols = st.columns([2, 1.5, 4, 1.5, 1.5])
            
            # Patient Info
            row_cols[0].markdown(f"<div style='padding:10px 0;'><b>{disp_name}</b><br><small style='color:#9ca3af;'>({p.get('gender','')}/{p.get('age','')})</small></div>", unsafe_allow_html=True)
            
            # Disease Badge
            translated_disease = DISEASE_NAMES.get(lang, {}).get(disease.lower(), disease.upper())
            row_cols[1].markdown(f"<div style='padding:10px 0;'><span class='dis-badge dis-{disease}'>{translated_disease} ?</span></div>", unsafe_allow_html=True)
            
            # Symptoms
            row_cols[2].markdown(f"<div style='padding:10px 0;'><b>{stage_label}</b> — {detail}</div>", unsafe_allow_html=True)
            
            # Last Contact
            row_cols[3].markdown(f"<div style='padding:10px 0;'>{contact_html}</div>", unsafe_allow_html=True)
            
            # Action Button / Status
            with row_cols[4]:
                st.markdown("<div style='padding:8px 0;'>", unsafe_allow_html=True)
                if is_visited:
                    st.markdown(f"<div class='status-visited'>{T['visited']}</div>", unsafe_allow_html=True)
                else:
                    if st.button(T["mark_visited"], key=f"visit_{doc_id}_{idx}"):
                        mark_patient_visited(doc_id, True)
                        st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<hr style='margin:0; border-color:#1f2937;'>", unsafe_allow_html=True)

st.markdown(f"<br><center><p style='color:#4b5563;font-size:12px;'>{T['footer']}</p></center>", unsafe_allow_html=True)
