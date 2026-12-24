import streamlit as st
from utils import inject_css, hero

st.set_page_config(page_title="Stroke Awareness in Malaysia", page_icon="🧠", layout="wide")
inject_css()
hero("🧠 Stroke Awareness and Knowledge in Malaysia",
     "JIE42403 Scientific Visualization · Group project · An interactive look at who knows the signs of stroke, and who does not.")

c1, c2 = st.columns(2)
with c1:
    st.subheader("📂 About the data")
    st.markdown("""
- **Source:** *Stroke Awareness and Knowledge in Malaysia*, Mendeley Data (2025), DOI 10.17632/x292k4n88v.1
- **Real survey:** 372 literate Malaysian adults, April 2017 – April 2018
- **Dataset size:** 500 respondents (the 372 real responses plus 128 synthetic rows generated from the real answer patterns)
""")
with c2:
    st.subheader("🧮 How the awareness score works")
    st.markdown("""
Each person scores **0 to 30** from 12 parts: defining stroke, risk-factor terms known, symptoms recognised
(wrong symptoms lose points), risk factors known, the right emergency action (call 999), and believing that stroke
is serious, avoidable, treatable and recoverable.

🟢 **High** ≥ 21 · 🔵 **Medium** 15–20 · 🟠 **Low** ≤ 14
""")
st.info("👈 Open **1 Who Knows About Stroke** in the left menu to explore the charts.")
