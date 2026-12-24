import streamlit as st

st.set_page_config(page_title="Stroke Awareness in Malaysia", page_icon="🧠", layout="wide")
st.title("🧠 Stroke Awareness and Knowledge in Malaysia")
st.caption("JIE42403 Scientific Visualization · Group project")

st.markdown("""
This app explores a survey of Malaysian adults about what they know on stroke: symptoms, risk factors and what to do in an emergency.
Use the **pages in the left menu**. Each page answers one question, and every page has its own filters.
""")

c1, c2 = st.columns(2)
with c1:
    st.subheader("About the data")
    st.markdown("""
- **Source:** *Stroke Awareness and Knowledge in Malaysia*, Mendeley Data (2025), DOI 10.17632/x292k4n88v.1
- **Real survey:** 372 literate Malaysian adults, collected April 2017 – April 2018
- **Synthetic rows:** 128 generated respondents, added to reach 500. They are labelled and can be filtered out.
""")
with c2:
    st.subheader("Awareness score")
    st.markdown("""
Each person gets a score from **0 to 30**, built from 12 parts: defining stroke, risk-factor terms known,
symptoms recognised (wrong symptoms lose points), risk factors known, the right emergency action (call 999),
and beliefs that stroke is serious, avoidable, treatable and recoverable.

**High** ≥ 21 · **Medium** 15–20 · **Low** ≤ 14
""")
st.info("Start with page **1 · Who knows about stroke?** in the sidebar.")
