import streamlit as st
import numpy as np
import scipy.integrate as integrate
import sympy as sp
import plotly.graph_objects as go
import json
import re
import traceback
from google import genai

st.set_page_config(
    page_title="EthioPhysics OS | Autonomous STEM Infrastructure",
    page_icon="🇪🇹",
    layout="centered"
)

st.title("🇪🇹 EthioPhysics OS")
st.caption("Self-Healing Computational Physics, Deep Problem Investigation & National STEM Infrastructure")

# --- API KEY CONFIGURATION ---
api_key = ""
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = st.sidebar.text_input("🔑 Paste Gemini API Key (AIzaSy...):", type="password")

# --- SELF-HEALING AUTONOMOUS SYNTHESIS ENGINE ---
def generate_and_verify_physics(client, query, level, lang, max_retries=3):
    base_prompt = f"""
    You are an autonomous computational physicist, master educator, and engineering systems architect building national STEM infrastructure for Ethiopia.
    Target Education Level: {level}
    Language: {lang}
    User Topic / Problem: "{query}"

    Analyze the user's request deeply. Automatically choose the BEST visualization dimension:
    - Use clear, intuitive 2D plots/animations (go.Scatter) for Elementary/Middle School or inherently 1D/2D concepts.
    - Use interactive 3D visualizations (go.Scatter3d, go.Surface, go.Cone) for 3D fields, orbits, wavefunctions, chaos, or spatial engineering systems.

    Return ONLY valid JSON with these exact keys (no markdown fences, no extra text):
    {{
      "title": "Clear title of the physical system",
      "dimension_mode": "2D Interactive Model or 3D Spatial Model",
      "first_principles_investigation": "Deep, structured investigation: 1) Core physical phenomenon & why it happens, 2) Key assumptions & boundary conditions, 3) Step-by-step derivation from fundamental laws",
      "common_misconceptions": "The exact conceptual trap where students or engineers make mistakes on this topic, and how to avoid it",
      "real_world_infrastructure": "Concrete connection to real engineering & Ethiopian national development (e.g., GERD hydropower, solar microgrids, telecom, agriculture, aerospace, or medicine)",
      "latex_equations": "Governing equation(s) in clean LaTeX",
      "socratic_challenge": "A sharp predictive question challenging the learner to predict the outcome before moving sliders",
      "parameters": {{
        "p1": {{"label": "Parameter 1 name with units", "min": 0.1, "max": 10.0, "default": 2.0}},
        "p2": {{"label": "Parameter 2 name with units", "min": 0.1, "max": 10.0, "default": 1.0}}
      }},
      "simulation_code": "Valid, self-contained Python code defining `def run_sim(params):` using `np`, `integrate`, `sp`, and `go` (plotly.graph_objects). It must read parameters via `params['p1']`, etc., solve the physics accurately, and return a Plotly Figure `fig`. Do NOT call `fig.show()`. Always include clear axis titles with units."
    }}
    """

    error_feedback = ""
    for attempt in range(1, max_retries + 1):
        full_prompt = base_prompt + error_feedback
        res = client.models.generate_content(model="gemini-2.5-flash", contents=full_prompt)
        clean_json = re.sub(r"```json|```", "", res.text).strip()
        
        try:
            data = json.loads(clean_json)
            # --- SANDBOX VERIFICATION TEST WITH DEFAULT PARAMETERS ---
            test_params = {k: float(v["default"]) for k, v in data["parameters"].items()}
            exec_env = {"np": np, "integrate": integrate, "sp": sp, "go": go}
            exec(data["simulation_code"], exec_env)
            test_fig = exec_env["run_sim"](test_params)
            if test_fig is None:
                raise ValueError("run_sim(params) returned None instead of a Plotly Figure.")
            data["healing_attempts"] = attempt
            return data
        except Exception as e:
            tb = traceback.format_exc()
            error_feedback = f"""
            \n\nCRITICAL SELF-HEALING INSTRUCTION (Attempt {attempt} failed):
            Your previous JSON or Python simulation_code failed verification with this error:
            {str(e)}
            Traceback:
            {tb}
            Fix the mathematical or Python syntax bug completely and return ONLY valid, working JSON.
            """
    raise RuntimeError("Self-healing engine could not converge after maximum retries. Try rephrasing the physical system.")

# --- USER INTERFACE ---
col1, col2 = st.columns(2)
with col1:
    level = st.selectbox(
        "🎓 Education & Research Tier:",
        [
            "Elementary School (Grades 1-6)",
            "Middle & High School (Grades 7-12)",
            "University Freshman & Undergraduate",
            "Graduate Research & Engineering"
        ]
    )
with col2:
    lang = st.selectbox("🌍 Language:", ["English", "Amharic (አማርኛ) + English"])

query = st.text_area(
    "🔬 Enter ANY Physics Concept, Exam Problem, or Engineering System:",
    value="How water pressure and turbine blade velocity generate electricity in a hydroelectric dam like GERD"
)

if st.button("🧠 Deeply Investigate & Synthesize Lab", use_container_width=True):
    if not api_key:
        st.error("⚠️ Please configure GEMINI_API_KEY in Streamlit Secrets (or sidebar).")
    else:
        with st.spinner("🔬 Investigating from first principles & running self-healing verification sandbox..."):
            try:
                client = genai.Client(api_key=api_key)
                verified_data = generate_and_verify_physics(client, query, level, lang)
                st.session_state["verified_lab"] = verified_data
            except Exception as e:
                st.error(f"System Notice: {e}")

# --- DISPLAY VERIFIED INTERACTIVE LAB & DEEP INVESTIGATION ---
if "verified_lab" in st.session_state:
    lab = st.session_state["verified_lab"]
    st.divider()
    
    st.subheader(f"📐 {lab['title']}")
    st.caption(f"Mode: **{lab['dimension_mode']}** | Self-Healing Verification: **Passed (Attempt {lab.get('healing_attempts', 1)})**")
    
    # Mathematical Formulation
    st.latex(lab["latex_equations"])
    
    # Socratic Thinking Prompt
    st.info(f"🤔 **Predict Before Testing (Physicist Mindset):** {lab['socratic_challenge']}")
    
    # Auto-Generated Live Sliders
    st.markdown("### 🎛️ Interactive Physical Parameters")
    live_params = {}
    for key, meta in lab["parameters"].items():
        live_params[key] = st.slider(
            label=meta["label"],
            min_value=float(meta["min"]),
            max_value=float(meta["max"]),
            value=float(meta["default"])
        )
        
    # Render Verified Simulation
    try:
        exec_env = {"np": np, "integrate": integrate, "sp": sp, "go": go}
        exec(lab["simulation_code"], exec_env)
        fig = exec_env["run_sim"](live_params)
        fig.update_layout(height=520, margin=dict(l=10, r=10, b=10, t=40))
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Parameter boundary reached: {e}. Adjust slider within physical limits.")

    # Deep Multi-Tab Investigation
    tab1, tab2, tab3 = st.tabs([
        "🧠 First-Principles Investigation",
        "⚠️ Misconception & Exam Trap",
        "🇪🇹 Real-World & National Infrastructure"
    ])
    with tab1:
        st.write(lab["first_principles_investigation"])
    with tab2:
        st.write(lab["common_misconceptions"])
    with tab3:
        st.write(lab["real_world_infrastructure"])

st.divider()
st.caption("© EthioPhysics OS | Built in Addis Ababa, Ethiopia 🇪🇹 | Autonomous Self-Healing STEM Infrastructure")
