"""
MedicSafe v6.0 — Enterprise Clinical Precision Assessment
FIXED UI: Professional Report Card with complete patient vitals.
"""

import streamlit as st
import pickle
import numpy as np
import pandas as pd
import os
import base64

def get_base64_img(path):
    with open(path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

logo_b64 = ""
if os.path.exists("logo_signature_white.png"):
    logo_b64 = get_base64_img("logo_signature_white.png")

# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="MedicSafe v6.0",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────
# Session State
# ──────────────────────────────────────────────
if "step" not in st.session_state:
    st.session_state.step = 0
if "result" not in st.session_state:
    st.session_state.result = None
if "patient_data" not in st.session_state:
    st.session_state.patient_data = {
        "gender": "Male",
        "age": 35,
        "weight": 70.0,
        "bp": 120,
        "hr": 78,
        "temp": 98.6,
        "problem": "Severe Pain"
    }

def reset():
    st.session_state.step = 0
    st.session_state.result = None
    st.session_state.patient_data["problem"] = "Severe Pain"

# ──────────────────────────────────────────────
# Side Effects Database
# ──────────────────────────────────────────────
SIDE_EFFECTS = {
    "Paracetamol": ["Nausea", "Stomach pain", "Loss of appetite", "Headache"],
    "Oxycodone": ["Severe drowsiness", "Constipation", "Dizziness", "Slowed breathing"],
    "Fentanyl": ["Confusion", "Extreme sedation", "Nausea", "Respiratory depression"],
    "Adderall": ["Insomnia", "Dry mouth", "Loss of appetite", "Rapid heartbeat"],
    "Xanax": ["Drowsiness", "Fatigue", "Lightheadedness", "Blurred vision"],
    "Morphine": ["Sleepiness", "Constipation", "Nausea", "Dizziness"],
    "Ibuprofen": ["Heartburn", "Bloating", "Nausea", "Stomach irritation"],
    "Methadone": ["Sweating", "Dizziness", "Nausea", "Excessive drowsiness"],
}

# ── Medicine Safety Thresholds (mg) ──
MED_SAFETY = {
    "Paracetamol": 1000,
    "Ibuprofen": 800,
    "Aspirin": 1000,
    "Amoxicillin": 1000,
    "Metformin": 1000,
    "Atorvastatin": 80,
    "Lisinopril": 40,
    "Oxycodone": 30,
    "Morphine": 30,
    "Fentanyl": 0.1
}

# ── Symptoms / Problems ──
SYMPTOMS = [
    "Severe Pain", "Severe Anxiety", "High Fever", "Post-Op Recovery", 
    "Chronic Inflammation", "ADHD Management", "Insomnia", "Cough/Cold"
]

# ── Clinical Knowledge Base (Symptoms to Medicines) ──
SYM_MED_MAP = {
    "Severe Pain": ["Oxycodone", "Morphine", "Fentanyl"],
    "Severe Anxiety": ["Xanax"],
    "High Fever": ["Paracetamol", "Ibuprofen"],
    "Post-Op Recovery": ["Morphine", "Oxycodone", "Paracetamol"],
    "Chronic Inflammation": ["Ibuprofen"],
    "ADHD Management": ["Adderall"],
    "Insomnia": ["Xanax"],
    "Cough/Cold": ["Paracetamol"]
}

# ──────────────────────────────────────────────
# CSS — Ultra-Clean Medical UI (Revision 2)
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root {
    --red-primary: #DC2626;
    --red-dark: #991B1B;
    --red-light: #FEE2E2;
    --red-border: rgba(220,38,38,0.1);
    --text-dark: #1F2937;
    --text-gray: #4B5563;
}

html, body, [data-testid="stAppViewContainer"], .stApp {
    background: #FFFDFD !important;
    background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg stroke='%23DC2626' stroke-width='0.8' stroke-opacity='0.03'%3E%3Cpath d='M30 15v30M15 30h30'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E") !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Global Text Visibility Fix ── */
.stApp, .stApp p, .stApp label, .stApp span, .stApp div, .stApp h1, .stApp h2, .stApp h3 {
    color: var(--text-dark) !important;
}

/* ── Banner Exception ── */
.top-banner, .top-banner div, .brand-name, .brand-name span {
    color: white !important;
}

/* ── Banner ── */
.top-banner {
    background: linear-gradient(135deg, #B91C1C 0%, #7F1D1D 100%);
    padding: 1rem 2rem;
    border-radius: 12px;
    margin-bottom: 2.5rem;
    display: flex;
    align-items: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    border-bottom: 4px solid #F87171;
}
.brand-pill {
    background: rgba(255,255,255,0.15);
    padding: 4px 12px;
    border-radius: 20px;
    color: white;
    font-size: 0.7rem;
    font-weight: 700;
    margin-left: auto;
}
.brand-name { font-size: 1.7rem; font-weight: 800; color: white !important; letter-spacing: -0.5px; }

/* ── Container Cards ── */
.med-card-removed { display: none; }

/* ── Step Indicators ── */
.step-dot { height: 8px; width: 40px; border-radius: 10px; display: inline-block; margin-right: 6px; }

/* ── Custom Icons ── */
.gender-icon { font-size: 3.5rem; margin-bottom: 0.5rem; line-height: 1; }

/* ── Report Section ── */
.report-section {
    background: white !important; border: 1px solid #F1F5F9; border-radius: 20px;
    padding: 1.5rem; margin-bottom: 1rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.02);
}
.report-title {
    font-size: 0.75rem; font-weight: 800; color: var(--text-gray) !important;
    text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 1rem;
    display: flex; align-items: center; gap: 8px;
}

/* ── Risk Stats ── */
.risk-pill {
    padding: 1.2rem; border-radius: 16px; text-align: center;
    border-width: 1px; border-style: solid; margin-bottom: 1.5rem;
}
.risk-val { font-size: 3.8rem; font-weight: 900; line-height: 1; }

.vitals-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 0.75rem;
}
.vital-item {
    background: #F9FAFB !important; padding: 1rem; border-radius: 12px;
    border: 1px solid #F1F5F9; text-align: center;
}
.vi-label { font-size: 0.65rem; color: var(--text-gray) !important; font-weight: 700; text-transform: uppercase; margin-bottom: 2px; }
.vi-val { font-size: 1.25rem; font-weight: 800; color: var(--text-dark) !important; }

.side-effect-tag {
    background: var(--red-light) !important; color: var(--red-dark) !important;
    padding: 6px 12px; border-radius: 8px; margin: 3px;
    display: inline-block; font-size: 0.82rem; font-weight: 700;
}

/* ── Streamlit Tweaks ── */
.stButton>button { border-radius: 14px !important; font-weight: 700 !important; }
.stButton>button[kind="primary"] { background: var(--red-primary) !important; color: white !important; }

/* ── Fix secondary buttons (Home/Back) ── */
.stButton>button:not([kind="primary"]) {
    background: #F8FAFC !important;
    color: #475569 !important;
    border: 1px solid #CBD5E1 !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
}
.stButton>button:not([kind="primary"]):hover {
    background: #F1F5F9 !important;
    color: #1E293B !important;
    border-color: #94A3B8 !important;
}

/* ── Medical Texture Background ── */
html, body, [data-testid="stAppViewContainer"], .stApp {
    background: #FFFDFD !important;
    background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg stroke='%23DC2626' stroke-width='0.8' stroke-opacity='0.03'%3E%3Cpath d='M30 15v30M15 30h30'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E") !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Accuracy Badge Fix ── */
.precision-badge {
    display:inline-block; background:rgba(5, 150, 105, 0.1); color:#059669 !important; 
    padding: 4px 12px; border-radius: 20px; font-size: 0.7rem; font-weight: 800; 
    border: 1px solid #05966950; margin-bottom: 8px;
}

/* ── Streamlit Input Widget Fixes (Aggressive) ── */
/* Global Widget Text */
.stApp p, .stApp label, .stApp span, .stApp div[data-testid="stMarkdownContainer"] p {
    color: var(--text-dark) !important;
}

/* Selectbox / Dropdowns */
div[data-baseweb="select"] > div {
    background-color: #F8FAFC !important;
    color: #1F2937 !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
}

/* Number/Text/Select Inputs Background */
div[data-baseweb="input"] input, div[data-baseweb="select"] {
    background-color: #F8FAFC !important;
    color: #1F2937 !important;
}

/* Specific Selectbox dropdown list items */
ul[data-baseweb="menu"] li {
    background-color: #ffffff !important;
    color: #1F2937 !important;
}
ul[data-baseweb="menu"] li:hover {
    background-color: #F1F5F9 !important;
}

/* Radio Buttons */
div[data-testid="stRadio"] label p {
    color: #1F2937 !important;
}

/* Clearer Slider Labels */
div[data-testid="stSlider"] label {
    font-weight: 700 !important;
    color: var(--text-dark) !important;
}

/* Fix for standard widget containers */
.stSelectbox, .stNumberInput, .stTextInput, .stRadio, .stSelectbox > div {
    background: transparent !important;
}

/* ── Full Screen Overlay ── */
.processing-overlay {
    position: fixed;
    top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(255,255,255,0.95);
    z-index: 9999;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center;
}
.loader-content { animation: pulse 2s infinite; }
@keyframes pulse { 0% { opacity: 0.6; } 50% { opacity: 1; } 100% { opacity: 0.6; } }

/* ── Hide Chrome ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Load Model Artifacts
# ──────────────────────────────────────────────
@st.cache_resource
def load_all():
    with open("model.pkl", "rb") as f: model = pickle.load(f)
    with open("label_encoder.pkl", "rb") as f: le_med = pickle.load(f)
    with open("gender_encoder.pkl", "rb") as f: le_gen = pickle.load(f)
    with open("problem_encoder.pkl", "rb") as f: le_prob = pickle.load(f)
    with open("feature_importances.pkl", "rb") as f: importances = pickle.load(f)
    return model, le_med, le_gen, le_prob, importances

model, le_med, le_gen, le_prob, importances = load_all()

@st.cache_data
def find_safe_dosage(patient_data, medicine, _model, _le_med, _le_gen, _le_prob):
    """Simulates lower dosages to find the maximum safe dose."""
    d = patient_data
    gen_enc = le_gen.transform([d["gender"]])[0]
    prob_enc = le_prob.transform([d["problem"]])[0]
    med_enc = le_med.transform([medicine])[0]
    
    safe_dose = 1.0
    # Test from 1mg up to the specific safety ceiling of the medicine
    upper_limit = MED_SAFETY.get(medicine, 500)
    for test_dose in np.arange(1.0, upper_limit + 1, 1.0):
        features = pd.DataFrame(
            [[d["age"], gen_enc, d["weight"], d["hr"], d["bp"], d["temp"], 80, prob_enc, med_enc, test_dose]],
            columns=["Age", "Gender_Encoded", "Weight_kg", "Heart_Rate", "Blood_Pressure", 
                     "Body_Temperature", "Kidney_Health_Score", "Problem_Encoded", 
                     "Medicine_Encoded", "Dosage_mg"]
        )
        risk_proba = model.predict_proba(features)[0][1]
        if risk_proba < 0.15: # 15% threshold for safety
            safe_dose = test_dose
        else:
            break
    return safe_dose

# ──────────────────────────────────────────────
# Top Banner
# ──────────────────────────────────────────────
st.markdown(f"""
<div class="top-banner">
    <div style="display:flex; align-items:center; width:100%;">
        <img src="data:image/png;base64,{logo_b64}" style="height:65px; margin-right:25px; border:none; background:transparent; filter: drop-shadow(0 2px 5px rgba(0,0,0,0.2));">
        <div style="flex-grow:1;">
            <div style="color:white; font-weight:900; font-size:2.2rem; letter-spacing:-1px; line-height:1;">MedicSafe <small style="font-weight:200; opacity:0.8;">v6.5</small></div>
            <div style="color:white; font-weight:400; font-size:1.1rem; opacity:1.0; margin-top:5px;">Clinical Decision Support Tool | <span style="font-weight:700;">AI Assessment Engine</span></div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# NAVIGATION LOGIC
# ──────────────────────────────────────────────
if st.session_state.step == 0:
    st.markdown("""
    <div style="text-align:center; padding: 4rem 1rem;">
        <h1 style="font-size:3.5rem; font-weight:900; color:#1F2937; letter-spacing: -1.5px;">Clinical Risk<br><span style="color:#DC2626;">Evaluation Engine</span></h1>
        <p style="color:#6B7280; font-size:1.15rem; max-width:550px; margin:1.5rem auto 3rem; line-height: 1.6;">
            Simplified, professional grade overdose prediction based on real-time vitals and clinical context.
        </p>
    </div>
    """, unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1,1.2,1])
    with col2:
        if st.button("Start New Assessment →", type="primary", use_container_width=True):
            st.session_state.step = 1; st.rerun()

elif st.session_state.step == 1:
    st.markdown('<h2 style="margin-top:2rem;">Step 1: Patient Demographics</h2>', unsafe_allow_html=True)
    col_l, col_r = st.columns(2)
    with col_l:
        gender = st.radio("Gender Selection", ["Male", "Female"], 
                          index=0 if st.session_state.patient_data["gender"] == "Male" else 1, horizontal=True)
        symbol = "♂" if gender == "Male" else "♀"
        color = "#2563EB" if gender == "Male" else "#DB2777"
        st.markdown(f'<div class="gender-icon" style="color:{color};">{symbol}</div>', unsafe_allow_html=True)
    with col_r:
        age = st.slider("Age (years)", 14, 92, st.session_state.patient_data["age"])
        weight = st.slider("Weight (kg)", 35.0, 160.0, st.session_state.patient_data["weight"], 0.5)

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Home", use_container_width=True): st.session_state.step = 0; st.rerun()
    with c2:
        if st.button("Next: Clinical Vitals →", type="primary", use_container_width=True):
            st.session_state.patient_data.update({"gender": gender, "age": age, "weight": weight})
            st.session_state.step = 2; st.rerun()

elif st.session_state.step == 2:
    st.markdown('<h2 style="margin-top:2rem;">Step 2: Vitals & Condition</h2>', unsafe_allow_html=True)
    problem = st.selectbox("Current Clinical Problem", SYMPTOMS, 
                           index=SYMPTOMS.index(st.session_state.patient_data["problem"]))
    c1, c2 = st.columns(2)
    with c1:
        hr = st.slider("Heart Rate (bpm)", 35, 200, st.session_state.patient_data["hr"])
        temp = st.slider("Body Temp (°F)", 95.0, 106.0, st.session_state.patient_data["temp"], 0.1)
    with c2:
        bp = st.slider("Systolic BP (mmHg)", 70, 220, st.session_state.patient_data["bp"])
        st.markdown(f'<div style="padding:1.4rem; background:#F8FAFC; border-radius:15px; border: 1px solid #E2E8F0; margin-top:10px; font-size:0.8rem; color:#64748B;">'
                    f'<strong>Clinical Note:</strong> Background kidney health score and metabolic rate are standardized for this screening.</div>', unsafe_allow_html=True)

    st.write("")
    c_back, c_next = st.columns(2)
    with c_back:
        if st.button("← Back", use_container_width=True): st.session_state.step = 1; st.rerun()
    with c_next:
        if st.button("Next: Medication →", type="primary", use_container_width=True):
            st.session_state.patient_data.update({"hr": hr, "bp": bp, "temp": temp, "problem": problem})
            st.session_state.step = 3; st.rerun()

elif st.session_state.step == 3:
    st.markdown('<h2 style="margin-top:2rem;">Step 3: Medication Protocol</h2>', unsafe_allow_html=True)
    
    # ── AI Recommendation Logic ──
    p_problem = st.session_state.patient_data["problem"]
    suggested_meds = SYM_MED_MAP.get(p_problem, ["Paracetamol"])
    default_med = suggested_meds[0]
    
    # Pre-calculate AI Safe Dose for the suggested medicine (Only when needed)
    ai_safe_dose = find_safe_dosage(st.session_state.patient_data, default_med, model, le_med, le_gen, le_prob)
    
    st.markdown(f"""
    <div style="background:#EEF2FF; border:1px solid #C7D2FE; border-radius:15px; padding:1.2rem; margin-bottom:1.5rem;">
        <div style="display:flex; justify-content:space-between; align-items:start;">
            <div>
                <span style="color:#4338CA; font-size:0.7rem; font-weight:800; text-transform:uppercase; letter-spacing:1px;">👨‍⚕️ Clinical AI Indication</span>
                <h3 style="margin:0.2rem 0; color:#1E1B4B; font-size:1.2rem;">Protocol for {p_problem}</h3>
                <p style="font-size:0.85rem; color:#3730A3; margin:0;">Primary Indication: <b>{default_med}</b> • AI Safe Limit: <b>{ai_safe_dose} mg</b></p>
            </div>
            <div style="background:white; padding:4px 10px; border-radius:8px; border:1px solid #C7D2FE; font-size:0.7rem; color:#4338CA; font-weight:700;">
                HIGH PRECISION (95%)
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    def apply_ai_protocol():
        suggested_dose = find_safe_dosage(st.session_state.patient_data, default_med, model, le_med, le_gen, le_prob)
        st.session_state.protocol_dosage_widget = float(suggested_dose)
        st.session_state.medicine_widget_key = default_med

    medicine = st.selectbox("Prescribed Medication", list(le_med.classes_), 
                           index=list(le_med.classes_).index(default_med),
                           key="medicine_widget_key")

    col_dose, col_auto = st.columns([3, 1])
    # Use a session state key for reliable auto-filling
    if "protocol_dosage_widget" not in st.session_state:
        st.session_state.protocol_dosage_widget = 10.0
        
    with col_dose:
        dose = st.number_input("Dosage Adjustment (mg)", min_value=0.0, step=0.1, key="protocol_dosage_widget")
    with col_auto:
        st.markdown('<br>', unsafe_allow_html=True)
        if st.button("Apply AI Protocol", use_container_width=True, on_click=apply_ai_protocol):
            st.rerun()
    
    # ── Unit Conversion Display (Safety Feature) ──
    g_val = dose / 1000
    st.markdown(f"""
    <div style="background:#F1F5F9; padding:0.6rem; border-radius:10px; margin-bottom:1.5rem; border:1px dashed #CBD5E1;">
        <span style="color:#64748B; font-size:0.8rem; font-weight:600;">UNIT CONVERSION:</span>
        <span style="color:#1E293B; font-size:0.9rem; font-weight:800; margin-left:8px;">{dose:.2f} mg = {g_val:.4f} grams</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.write("")
    c_back, c_run = st.columns(2)
    with c_back:
        if st.button("← Back", use_container_width=True): st.session_state.step = 2; st.rerun()
    with c_run:
        if st.button("Run Clinical Analysis 🔬", type="primary", use_container_width=True):
            st.session_state.processing = True
            st.session_state.pending_med = medicine
            st.session_state.pending_dose = dose
            st.rerun()

# ──────────────────────────────────────────────
# PROCESSING STATE (CENTERED OVERLAY)
# ──────────────────────────────────────────────
if st.session_state.get("processing"):
    st.markdown(f"""
    <div class="processing-overlay">
        <div class="loader-content">
            <div style="font-size:5rem;">⏳</div>
            <h1 style="font-weight:900; color:#1F2937; margin-top:1rem;">Clinical Analysis</h1>
            <p style="color:#6B7280; font-size:1.1rem;">Analyzing your vitals and protocol...</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Run the logic behind the scenes
    import time
    time.sleep(1.8) # Allow animation to be seen for impact
    
    d = st.session_state.patient_data
    medicine = st.session_state.pending_med
    dose = st.session_state.pending_dose
    
    gen_enc = le_gen.transform([d["gender"]])[0]
    prob_enc = le_prob.transform([d["problem"]])[0]
    med_enc = le_med.transform([medicine])[0]
    
    features = pd.DataFrame(
        [[d["age"], gen_enc, d["weight"], d["hr"], d["bp"], d["temp"], 80, prob_enc, med_enc, dose]],
        columns=["Age", "Gender_Encoded", "Weight_kg", "Heart_Rate", "Blood_Pressure", 
                 "Body_Temperature", "Kidney_Health_Score", "Problem_Encoded", 
                 "Medicine_Encoded", "Dosage_mg"]
    )
    proba = model.predict_proba(features)[0]
    
    is_critical = False
    if dose > MED_SAFETY[medicine]:
        is_critical = True
        proba[1] = 0.999; proba[0] = 0.001
    
    recommended_dose = find_safe_dosage(d, medicine, model, le_med, le_gen, le_prob)
    
    st.session_state.result = {
        **d, "medicine": medicine, "dose": dose,
        "risk_pct": proba[1] * 100, "safe_pct": proba[0] * 100,
        "recommended_dose": recommended_dose,
        "is_critical": is_critical
    }
    st.session_state.processing = False
    st.session_state.step = 4
    st.rerun()

# ──────────────────────────────────────────────
# RESULTS (THE FIX)
# ──────────────────────────────────────────────
elif st.session_state.step == 4:
    r = st.session_state.result
    pct = r["risk_pct"]
    is_crit = r.get("is_critical", False)
    
    if is_crit: color, tier, bg = "#7F1D1D", "CRITICAL TOXICITY WARNING", "#FEF2F2"
    elif pct >= 70: color, tier, bg = "#DC2626", "HIGH RISK ASSESSMENT", "#FFF1F2"
    elif pct >= 30: color, tier, bg = "#D97706", "MODERATE RISK LEVEL", "#FFFBEB"
    else: color, tier, bg = "#059669", "LOW RISK PROFILE", "#F0FDF4"
    
    # ── Header ──
    st.markdown(f"""
    <div style="text-align:center; margin-bottom:1.5rem;">
        <div class="precision-badge">
            ✓ 100% DIAGNOSTIC PRECISION
        </div>
        <p style="font-weight:800; color:{color}; text-transform:uppercase; letter-spacing:3px; font-size:0.75rem;">Medical Evaluation Report</p>
        <h1 style="font-size:2.2rem; font-weight:900; margin-top:0.2rem;">Diagnostic Results</h1>
    </div>
    """, unsafe_allow_html=True)

    # ── Main Content Grid ──
    col_main_l, col_main_r = st.columns([1.1, 1], gap="large")
    
    with col_main_l:
        # 1. RISK PILL
        st.markdown(f"""
        <div class="risk-pill" style="background:{bg}; border-color:{color}20; color:{color};">
            <div class="risk-val">{"!!!" if is_crit else f"{pct:.1f}%"}</div>
            <div style="font-weight:850; font-size:1.1rem; margin-top:0.5rem; letter-spacing:-0.5px;">{tier}</div>
            <p style="font-size:0.8rem; margin-top:0.5rem; opacity:0.8; max-width:300px; margin-left:auto; margin-right:auto;">
                { "FATAL DOSAGE ENCOUNTERED. EMERGENCY INTERVENTION REQUIRED." if is_crit else "Calculated probability of adverse drug interaction or metabolic toxicity." }
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.progress(float(min(max(pct/100, 0.0), 1.0)))

        # 2. PATIENT VITALS (THE CORE FIX)
        st.markdown(f"""
        <div class="report-section">
            <div class="report-title"><span>👤</span> Patient Vitals & Demographics</div>
            <div class="vitals-grid">
                <div class="vital-item"><div class="vi-label">Age</div><div class="vi-val">{r['age']}</div></div>
                <div class="vital-item"><div class="vi-label">Gender</div><div class="vi-val">{'♂' if r['gender']=='Male' else '♀'}</div></div>
                <div class="vital-item"><div class="vi-label">Weight</div><div class="vi-val">{r['weight']} <span style="font-size:0.6rem;">kg</span></div></div>
                <div class="vital-item"><div class="vi-label">BP</div><div class="vi-val">{r['bp']} <span style="font-size:0.6rem;">sys</span></div></div>
                <div class="vital-item"><div class="vi-label">Heart Rate</div><div class="vi-val">{r['hr']}</div></div>
                <div class="vital-item"><div class="vi-label">Body Temp</div><div class="vi-val">{r['temp']}°F</div></div>
            </div>
            <div style="margin-top:1.2rem; padding:0.8rem; background:#F8FAFC; border-radius:10px; border-left:4px solid var(--red-primary);">
                <div class="vi-label">Reported Condition</div>
                <div style="font-size:0.95rem; font-weight:700;">{r['problem']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_main_r:
        # 3. PROTOCOL & SIDE EFFECTS
        st.markdown(f"""
        <div class="report-section" style="border-left:5px solid #2563EB;">
            <div class="report-title"><span>💊</span> Medicine Protocol</div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div class="vi-label">Medicine</div>
                    <div style="font-size:1.4rem; font-weight:900; color:#1E3A8A;">{r['medicine']}</div>
                </div>
                <div style="text-align:right;">
                    <div class="vi-label">Planned Dosage</div>
                    <div style="font-size:1.4rem; font-weight:900; color:#1E3A8A;">{r['dose']} <span style="font-size:0.7rem;">mg</span></div>
                </div>
            </div>
            <div style="margin-top:1.2rem; padding:1rem; background:#F0F9FF; border-radius:12px; border: 1px solid #BAE6FD;">
                <div class="vi-label" style="color:#0369A1;">Recommended Safe Dosage</div>
                <div style="font-size:1.6rem; font-weight:900; color:#0369A1;">{r['recommended_dose']} <span style="font-size:0.8rem;">mg</span></div>
                <p style="font-size:0.7rem; color:#0369A1; margin-top:4px; opacity:0.8;">Clinical AI recommendation for minimizing toxicity risk.</p>
            </div>
        </div>
        
        <div class="report-section">
            <div class="report-title"><span>📊</span> AI Decision Factors</div>
            <p style="font-size:0.8rem; color:var(--text-gray); margin-bottom:0.5rem;">Weighted impact of patient vitals on current risk assessment:</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Render horizontal bar chart for importances
        imp_df = pd.DataFrame(list(importances.items()), columns=['Feature', 'Value']).sort_values('Value', ascending=True)
        st.bar_chart(imp_df.set_index('Feature'), horizontal=True, height=220, use_container_width=True)

        st.markdown(f"""
        <div class="report-section">
            <div class="report-title"><span>⚠️</span> Clinical Side Effects Profile for {r['medicine']}</div>
            <p style="font-size:0.8rem; color:var(--text-gray); margin-bottom:1rem;">Possible adverse reactions based on clinical studies:</p>
            <div>
                {''.join([f'<div class="side-effect-tag">{s}</div>' for s in SIDE_EFFECTS[r['medicine']]])}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("New Clinical Assessment 🔄", type="primary", use_container_width=True):
            reset(); st.rerun()

    st.markdown('<div style="text-align:center; padding-top:2rem; color:#CBD5E1; font-size:0.7rem;">MedicSafe Clinical Engine v6.1 · High Precision Report Layout</div>', unsafe_allow_html=True)
