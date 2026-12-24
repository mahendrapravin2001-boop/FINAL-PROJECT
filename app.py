import streamlit as st
from utils import inject_css, hero

st.set_page_config(page_title="Stroke Awareness in Malaysia", page_icon="🧠", layout="wide")
inject_css()
hero("🧠 Stroke Awareness and Knowledge in Malaysia",
     "JIE42403 Scientific Visualization · Group project · An interactive look at who knows the signs of stroke, and who does not.")

st.markdown("**Problem:** stroke is a leading cause of death and disability, and recognising symptoms early saves lives. "
            "This app uses survey data to show **which groups of Malaysians know more, and which know less**, so education campaigns "
            "can be aimed at the right people.")
st.info("👈 Open **1 Who Knows About Stroke** in the left menu to explore the charts.")

t1, t2, t3, t4 = st.tabs(["📂 Data & method", "🛡️ Ethics", "🧹 Cleaning", "🧮 Awareness score"])
with t1:
    st.markdown("""
- **Source:** *Stroke Awareness and Knowledge in Malaysia*, Mendeley Data (2025), DOI 10.17632/x292k4n88v.1
- **Target respondents:** literate Malaysian residents aged 18 and above
- **Original survey:** multistage random sampling, April 2017 – April 2018. Collected with a Google Form shared through hospitals, social media, a university blood donation campaign and the National Stroke Registry, with extra sampling in the East Coast and East Malaysia
- **Original sample:** 372 respondents, 41 survey items (demographics, knowledge, symptoms, risk factors, health habits)
- **Sample used here:** **500 respondents** = 372 real + 128 synthetic rows. The synthetic rows were generated from the real answer patterns to reach the minimum sample size required by the course
""")
with t2:
    st.markdown("""
- The original dataset is published with its **consent form and questionnaire** on Mendeley Data; respondents agreed to a consent statement before taking part
- The data contains **no names or contact details**, only grouped answers (age band, income band, state)
- Synthetic respondents are **not real people**. They are used for visualization practice only, and findings about real Malaysians rest mainly on the 372 real responses
- Ethics approval details belong to the original authors; see the article linked from the Mendeley page
""")
with t3:
    st.markdown("""
| Step | What was done |
|---|---|
| Duplicates | None found |
| Empty or constant columns | 7 removed (consent item, nationality, stroke history, free-text fields) |
| Missing answers | Family history blanks set to "No"; "prefer not to disclose" set to missing |
| Outlier | One impossible height (89 cm) set to missing; one extreme score flagged and kept |
| Categorising | Income into 3 bands, education into 3 groups, ordered age/education/income |
| New variables | BMI and BMI class, awareness score (0–29), awareness level (Low / Medium / High) |
""")
with t4:
    st.markdown("""
Each person scores **0 to 29** from 12 parts: defining stroke, risk-factor terms known, symptoms recognised
(wrong symptoms lose points), risk factors known, the right emergency action (call 999), and believing that stroke
is serious, avoidable, treatable and recoverable.

🟠 **Low** ≤ 14 · 🔵 **Medium** 15–20 · 🟢 **High** ≥ 21 (about 72% of the maximum)
""")
