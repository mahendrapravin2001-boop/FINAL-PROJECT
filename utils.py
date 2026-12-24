"""Shared helpers: data loading, ordering, filters, styling. Every page imports this."""
import os
import pandas as pd
import streamlit as st

AGE_ORDER = ["18-20", "21-30", "31-40", "41-50", "51-60", "> 61"]
EDU_ORDER = ["Secondary", "Others", "Diploma", "Bachelor degree", "Master degree", "PhD degree"]
EDU_GROUP_ORDER = ["Secondary/Other", "Diploma", "Degree or higher"]
INCOME_ORDER = ["< RM 1000", "RM 1000 - RM 3000", "RM 3000 - RM 5000", "RM 6000 - RM 10000", "> RM 10000"]
LEVEL_ORDER = ["Low", "Medium", "High"]
BAR_COLOR = "#1f7a99"
ACCENT = "#e07a3f"
DEEP = "#12425a"
LEVEL_COLORS = {"Low": "#e0a458", "Medium": "#8fc1d4", "High": "#12425a"}

CSS = """
<style>
.block-container{padding-top:1.4rem;max-width:1200px}
.hero{background:linear-gradient(120deg,#12425a 0%,#1f7a99 60%,#4fb0b5 100%);border-radius:18px;
      padding:26px 32px;color:#fff;margin-bottom:18px;box-shadow:0 6px 18px rgba(18,66,90,.25)}
.hero h1{color:#fff !important;margin:0;font-size:2rem;line-height:1.25;padding:0}
.hero p{margin:8px 0 0;opacity:.93;font-size:1.02rem;color:#fff}
.kpi{background:#fff;border:1px solid #dbe7ee;border-left:6px solid var(--c);border-radius:14px;
     padding:14px 18px;box-shadow:0 2px 8px rgba(18,66,90,.08);min-height:128px}
.kpi .l{color:#5b6b76;font-size:.78rem;text-transform:uppercase;letter-spacing:.05em}
.kpi .v{color:#12425a;font-size:2rem;font-weight:700;line-height:1.2}
.kpi .s{color:#5b6b76;font-size:.8rem}
.insight{background:#eef6fa;border:1px solid #cfe3ee;border-left:6px solid #e07a3f;border-radius:14px;
         padding:14px 22px;color:#12425a;margin:14px 0 6px}
.insight b{color:#12425a}
.insight ul{margin:6px 0 0 0;padding-left:20px}
.stTabs [data-baseweb="tab"]{font-size:1rem;font-weight:600;padding:10px 16px}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


@st.cache_data
def load_data() -> pd.DataFrame:
    path = "cleaned_data.csv" if os.path.exists("cleaned_data.csv") else "data/cleaned_data.csv"
    df = pd.read_csv(path)
    df["age"] = pd.Categorical(df["age"], AGE_ORDER, ordered=True)
    df["education"] = pd.Categorical(df["education"], EDU_ORDER, ordered=True)
    df["education_group"] = pd.Categorical(df["education_group"], EDU_GROUP_ORDER, ordered=True)
    df["income"] = pd.Categorical(df["income"], INCOME_ORDER, ordered=True)
    df["awareness_level"] = pd.Categorical(df["awareness_level"], LEVEL_ORDER, ordered=True)
    return df


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Draw the shared sidebar filters and return the filtered data."""
    st.sidebar.header("🔎 Filters")
    inc = st.sidebar.multiselect("Household income", INCOME_ORDER, default=INCOME_ORDER)
    edu = st.sidebar.multiselect("Education", EDU_GROUP_ORDER, default=EDU_GROUP_ORDER)
    age = st.sidebar.multiselect("Age group", AGE_ORDER, default=AGE_ORDER)
    gen = st.sidebar.multiselect("Gender", sorted(df.gender.unique()), default=sorted(df.gender.unique()))
    out = df[df.income.isin(inc) & df.education_group.isin(edu) & df.age.isin(age) & df.gender.isin(gen)]
    st.sidebar.success(f"{len(out)} of {len(df)} respondents selected")
    st.sidebar.download_button("⬇️ Download selected data (CSV)", out.to_csv(index=False).encode("utf-8"),
                               "stroke_awareness_selected.csv", "text/csv")
    return out


def kpi_cards(df: pd.DataFrame):
    items = [
        ("Respondents", f"{len(df)}", "people in the current selection", "#1f7a99"),
        ("Know what stroke means", f"{(df.knows_meaning == 'Knows meaning').mean():.1%}", "heard of it AND know its meaning", "#4fb0b5"),
        ("High awareness", f"{(df.awareness_level == 'High').mean():.1%}", "score of 21 or more out of 29", "#e07a3f"),
        ("Average score", f"{df.awareness_score.mean():.1f} / 29", "mean awareness score", "#12425a"),
    ]
    cols = st.columns(4)
    for c, (l, v, s, color) in zip(cols, items):
        c.markdown(f'<div class="kpi" style="--c:{color}"><div class="l">{l}</div><div class="v">{v}</div>'
                   f'<div class="s">{s}</div></div>', unsafe_allow_html=True)
