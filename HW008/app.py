# app.py
"""
Streamlit UI:
  - Carga el clasificador y el modelo de clustering + mapping.
  - Sidebar: controles para features.
  - Paso 1: Predicción (BENIGN/MALICIOUS).
  - Paso 2: Si MALICIOUS → Atribución con K-Means (perfil).
  - Paso 3: Prescripción con GenAI (usa genai_prescriptions.generate_prescription).
  - Tabs: Analysis Summary / Visual Insights / Threat Attribution / Prescriptive Plan
"""

import os
import re
import json
import time
import pandas as pd
import streamlit as st

from pycaret.classification import load_model as load_cls, predict_model as cls_predict
from pycaret.clustering import load_model as load_clu, predict_model as clu_predict

from genai_prescriptions import generate_prescription


st.set_page_config(page_title="GenAI-Powered Phishing SOAR", layout="wide")


# -----------------------------
# Carga de artefactos
# -----------------------------
@st.cache_resource
def load_assets():
    model_path = "models/phishing_url_detector"
    plot_path  = "models/feature_importance.png"
    clu_path   = "models/threat_actor_profiler"
    map_path   = "models/cluster_profile_map.json"

    model = plot = None
    clu_model, clu_map = None, {}

    if os.path.exists(model_path + ".pkl"):
        model = load_cls(model_path)
    if os.path.exists(plot_path):
        plot = plot_path
    if os.path.exists(clu_path + ".pkl"):
        clu_model = load_clu(clu_path)
    if os.path.exists(map_path):
        with open(map_path, "r", encoding="utf-8") as f:
            clu_map = json.load(f)

    return model, plot, clu_model, clu_map


model, feature_plot, clu_model, clu_map = load_assets()

st.title("🛡️ GenAI-Powered SOAR for Phishing URL Analysis")
st.caption("Prediction → Threat Attribution → Prescriptive Response Plan")


# -----------------------------
# Sidebar: Inputs
# -----------------------------
#st.sidebar.header("🏴‍☠️⚓⋆༺𓆩☠︎︎𓆪༻⋆🧭🗡️ \n URL Feature Input")
st.sidebar.header("🕵 URL Feature Input  (╭ರ_•́)")
st.sidebar.write("Describe the characteristics of a suspicious URL below.")

# URL Length -> {-1,0,1}  (Short=-1, Normal=0, Long=1)
url_len = st.sidebar.select_slider(
    "URL Length", options=["Short", "Normal", "Long"], value="Normal"
)
URL_Length = {"Short": -1, "Normal": 0, "Long": 1}[url_len]

# SSLfinal_State -> {-1,0,1} (Invalid/None=-1, Suspicious=0, Valid=1)
ssl_opt = st.sidebar.select_slider(
    "SSL Certificate Status", options=["Invalid/None", "Suspicious", "Valid"], value="Suspicious"
)
SSLfinal_State = {"Invalid/None": -1, "Suspicious": 0, "Valid": 1}[ssl_opt]

# having_Sub_Domain -> {-1,0,1} (None=-1, One=0, Many=1)
subdom = st.sidebar.select_slider(
    "Sub-domain Complexity", options=["None", "One", "Many"], value="One"
)
having_Sub_Domain = {"None": -1, "One": 0, "Many": 1}[subdom]

# Binarios (1=sospechoso, -1=seguro)
Prefix_Suffix            = 1 if st.sidebar.checkbox("URL has a Prefix/Suffix (e.g., '-')", value=False) else -1
having_IP_Address        = 1 if st.sidebar.checkbox("URL uses an IP Address", value=False) else -1
Shortining_Service       = 1 if st.sidebar.checkbox("Is it a shortened URL", value=False) else -1
having_At_Symbol         = 1 if st.sidebar.checkbox("URL contains '@' symbol", value=False) else -1
double_slash_redirecting = 1 if st.sidebar.checkbox("Double-slash redirecting present", value=False) else -1
Abnormal_URL             = 1 if st.sidebar.checkbox("Is it an abnormal URL", value=False) else -1

# Tri-valuados adicionales {-1,0,1} (Suspicious/Neutral/Good)
anchor_map = {"Suspicious": -1, "Neutral": 0, "Good": 1}
url_anchor = st.sidebar.select_slider("URL of Anchor", options=list(anchor_map.keys()), value="Neutral")
links_tags = st.sidebar.select_slider("Links in tags", options=list(anchor_map.keys()), value="Neutral")
sfh_opt    = st.sidebar.select_slider("SFH", options=list(anchor_map.keys()), value="Neutral")

URL_of_Anchor = anchor_map[url_anchor]
Links_in_tags = anchor_map[links_tags]
SFH           = anchor_map[sfh_opt]

# Proveedor GenAI
genai_provider = st.sidebar.selectbox("Select GenAI Provider", ["OpenAI", "Gemini", "Grok"], index=0)

analyze = st.sidebar.button("🔎 Analyze & Initiate Response", type="primary")


# -----------------------------
# Si no hay modelo, avisar y detener
# -----------------------------
if model is None:
    st.error("Classifier model not found: `models/phishing_url_detector.pkl`")
    st.stop()


# -----------------------------
# Construir vector de entrada
# -----------------------------
input_dict = {
    "having_IP_Address":        having_IP_Address,
    "URL_Length":               URL_Length,
    "Shortining_Service":       Shortining_Service,
    "having_At_Symbol":         having_At_Symbol,
    "double_slash_redirecting": double_slash_redirecting,
    "Prefix_Suffix":            Prefix_Suffix,
    "having_Sub_Domain":        having_Sub_Domain,
    "SSLfinal_State":           SSLfinal_State,
    "URL_of_Anchor":            URL_of_Anchor,
    "Links_in_tags":            Links_in_tags,
    "SFH":                      SFH,
    "Abnormal_URL":             Abnormal_URL,
}
input_df = pd.DataFrame([input_dict])


# -----------------------------
# Ejecutar flujo al presionar botón
# -----------------------------
is_malicious = None          # para que exista siempre
malicious_score = None
profile_text = None
cluster_id = None
prescription = None

if analyze:
    with st.status("Executing SOAR playbook...", expanded=True) as status:
        # Step 1: Predictive Analysis
        st.write("▶️ **Step 1: Predictive Analysis** - Running features through classification model.")
        time.sleep(0.3)
        pred = cls_predict(model, data=input_df)
        label = int(pred["prediction_label"].iloc[0])   # 1=malicious, 0=benign
        score = float(pred["prediction_score"].iloc[0]) # prob de la clase predicha

        # Convertimos a "confianza de malicioso"
        malicious_score = score if label == 1 else (1.0 - score)
        is_malicious = (label == 1)

        # Step 2: Verdict Interpretation
        verdict = "MALICIOUS" if is_malicious else "BENIGN"
        st.write(f"▶️ **Step 2: Verdict Interpretation** - Model predicts **{verdict}**.")
        time.sleep(0.3)

        # Step 3: Threat Attribution (si aplica)
        if is_malicious:
            if clu_model is not None and isinstance(clu_map, dict) and len(clu_map) > 0:
                try:
                    clu_pred = clu_predict(clu_model, data=input_df)
                    raw = str(clu_pred.get("Cluster", clu_pred.get("Label")).iloc[0])  # e.g., "Cluster 0" o 0
                    m = re.search(r"(\d+)", raw)
                    cluster_id = m.group(1) if m else str(raw)
                    profile_text = clu_map.get(cluster_id, "UNKNOWN")
                    st.write(f"▶️ **Step 3: Threat Attribution** - Cluster {cluster_id} → **{profile_text}**.")
                except Exception as e:
                    st.info(f"Threat attribution skipped: {e}")
            else:
                st.info("Threat attribution unavailable (model or mapping not found).")

        # Step 4: Prescriptive Analytics (si aplica)
        if is_malicious:
            st.write(f"▶️ **Step 4: Prescriptive Analytics** - Engaging **{genai_provider}** for action plan.")
            try:
                details = {k: v for k, v in input_dict.items()}
                if profile_text:
                    details["threat_profile"] = profile_text
                prescription = generate_prescription(genai_provider, details)
                status.update(label="✅ SOAR Playbook Executed Successfully!", state="complete", expanded=False)
            except Exception as e:
                st.error(f"Failed to generate prescription: {e}")
                status.update(label="🚨 Error during GenAI prescription!", state="error")
        else:
            status.update(label="✅ Analysis Complete. No threat found.", state="complete", expanded=False)


# -----------------------------
# Tabs de salida
# -----------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 **Analysis Summary**",
    "📈 **Visual Insights**",
    "🕵️ **Threat Attribution**",
    "📜 **Prescriptive Plan**",
])

with tab1:
    st.subheader("Verdict and Key Findings")
    if is_malicious is None:
        st.info("Run an analysis from the left sidebar to see results.")
    else:
        color = "red" if is_malicious else "green"
        verdict_text = "Malicious Phishing URL" if is_malicious else "Benign URL"
        st.markdown(
            f"<div style='background-color: {('#4d0000' if is_malicious else '#003300')}; "
            f"padding: 12px; border-radius: 8px; color: white;'>"
            f"<b>Prediction:</b> {verdict_text}</div>",
            unsafe_allow_html=True,
        )
        if malicious_score is not None:
            st.markdown("**Malicious Confidence Score**")
            st.markdown(f"### {malicious_score*100:.2f}%")
            st.caption("This score represents the model's confidence in its prediction.")

with tab2:
    st.subheader("Visual Insights")
    # Bar chart simple con el vector de entrada (magnitud de riesgo aproximada)
    contrib = pd.DataFrame({
        "feature": list(input_dict.keys()),
        "value": list(input_dict.values())
    })
    contrib["abs"] = contrib["value"].abs()
    st.bar_chart(contrib.sort_values("abs", ascending=False)[["feature", "value"]].set_index("feature"))
    if feature_plot and os.path.exists(feature_plot):
        st.image(feature_plot, caption="Global Feature Importance (from training)", use_container_width=True)

with tab3:
    st.subheader("Threat Attribution")
    if is_malicious is None:
        st.info("Run an analysis first.")
    elif not is_malicious:
        st.info("Benign URL — attribution not applicable.")
    else:
        if profile_text:
            st.warning(f"Actor probable: **{profile_text}** (Cluster {cluster_id})")
            st.caption({
                "STATE_SPONSORED": "Alta sofisticación/persistencia; objetivos estratégicos.",
                "ORGANIZED_CYBERCRIME": "Motivación financiera; alto volumen y táctica ruidosa.",
                "HACKTIVIST": "Motivación ideológica; tácticas oportunistas/temáticas.",
            }.get(profile_text, ""))
        else:
            st.info("Attribution not available.")

with tab4:
    st.subheader("Prescriptive Plan")
    if is_malicious and prescription:
        # Mostrar JSON bruto
        st.json(prescription)
        # Render amigable si vienen estos campos:
        summary = prescription.get("summary")
        actions = prescription.get("recommended_actions")
        draft   = prescription.get("communication_draft")
        if summary:
            st.markdown("**Summary**")
            st.write(summary)
        if actions:
            st.markdown("**Recommended Actions**")
            for a in actions:
                st.write(f"- {a}")
        if draft:
            st.markdown("**Communication Draft**")
            st.write(draft)
    elif is_malicious:
        st.info("No prescriptive plan available (provider error or missing API key).")
    else:
        st.info("Benign URL — no response plan needed.")
