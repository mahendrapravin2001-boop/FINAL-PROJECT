"""Shared helpers: data loading, ordering, filters, colours. Every page imports this."""
import pandas as pd
import streamlit as st

AGE_ORDER = ["18-20", "21-30", "31-40", "41-50", "51-60", "> 61"]
EDU_ORDER = ["Secondary", "Others", "Diploma", "Bachelor degree", "Master degree", "PhD degree"]
EDU_GROUP_ORDER = ["Secondary/Other", "Diploma", "Degree or higher"]
INCOME_ORDER = ["< RM 1000", "RM 1000 - RM 3000", "RM 3000 - RM 5000", "RM 6000 - RM 10000", "> RM 10000"]
LEVEL_ORDER = ["Low", "Medium", "High"]
BAR_COLOR = "#2a7f9e"      # single colour-blind-safe blue-teal
LEVEL_COLORS = {"Low": "#d1a24b", "Medium": "#8fb8c9", "High": "#1f5f7a"}


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("data/cleaned_data.csv")
    df["age"] = pd.Categorical(df["age"], AGE_ORDER, ordered=True)
    df["education"] = pd.Categorical(df["education"], EDU_ORDER, ordered=True)
    df["education_group"] = pd.Categorical(df["education_group"], EDU_GROUP_ORDER, ordered=True)
    df["income"] = pd.Categorical(df["income"], INCOME_ORDER, ordered=True)
    df["awareness_level"] = pd.Categorical(df["awareness_level"], LEVEL_ORDER, ordered=True)
    return df


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Draw the shared sidebar filters and return the filtered data."""
    st.sidebar.header("Filters")
    src = st.sidebar.radio("Data source", ["All (500)", "Real survey only (372)", "Synthetic only (128)"],
                           help="372 responses come from the Mendeley survey; 128 are synthetic rows added to reach 500.")
    if src.startswith("Real"):
        df = df[df.data_source == "Real (Mendeley)"]
    elif src.startswith("Synthetic"):
        df = df[df.data_source == "Synthetic"]
    inc = st.sidebar.multiselect("Household income", INCOME_ORDER, default=INCOME_ORDER)
    edu = st.sidebar.multiselect("Education", EDU_GROUP_ORDER, default=EDU_GROUP_ORDER)
    age = st.sidebar.multiselect("Age group", AGE_ORDER, default=AGE_ORDER)
    gen = st.sidebar.multiselect("Gender", sorted(df.gender.unique()), default=sorted(df.gender.unique()))
    out = df[df.income.isin(inc) & df.education_group.isin(edu) & df.age.isin(age) & df.gender.isin(gen)]
    st.sidebar.caption(f"{len(out)} respondents selected")
    return out


def kpis(df: pd.DataFrame):
    c = st.columns(4)
    c[0].metric("Respondents", len(df))
    c[1].metric("Know what stroke means", f"{(df.knows_meaning == 'Knows meaning').mean():.1%}")
    c[2].metric("High awareness (score ≥ 21)", f"{(df.awareness_level == 'High').mean():.1%}")
    c[3].metric("Mean awareness score", f"{df.awareness_score.mean():.1f} / 30")
