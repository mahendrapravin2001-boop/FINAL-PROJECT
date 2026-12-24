import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from utils import (load_data, sidebar_filters, kpis, AGE_ORDER, EDU_GROUP_ORDER, INCOME_ORDER, BAR_COLOR)

st.set_page_config(page_title="Who knows about stroke?", page_icon="🧠", layout="wide")
st.title("1 · Who knows about stroke, and who does not?")
st.markdown("Almost everyone has heard of stroke, but far fewer people score **high** on awareness. "
            "These charts show *which groups* know more, by income, education and age.")

data = load_data()
df = sidebar_filters(data)
if df.empty:
    st.warning("No respondents match these filters. Widen the filters in the sidebar.")
    st.stop()
kpis(df)
st.divider()

# ---------- Chart 1: bar chart ----------
st.subheader("Chart 1 · Average awareness score by income or education")
by = st.radio("Group respondents by", ["Household income", "Education"], horizontal=True)
col, order, title = (("income", INCOME_ORDER, "Household monthly income") if by == "Household income"
                     else ("education_group", EDU_GROUP_ORDER, "Highest education"))
g = (df.groupby(col, observed=True)["awareness_score"]
       .agg(mean="mean", n="count", sd="std").reindex(order).dropna().reset_index())
g["se"] = g["sd"].fillna(0) / np.sqrt(g["n"])
overall = df.awareness_score.mean()
fig = px.bar(g, x=col, y="mean", text=g["mean"].round(1), custom_data=["n", "sd"])
fig.update_traces(marker_color=BAR_COLOR, textposition="inside", insidetextanchor="start", textfont=dict(color="white", size=14),
                  error_y=dict(type="data", array=g["se"], color="#444", thickness=1.2),
                  hovertemplate="<b>%{x}</b><br>Mean score: %{y:.2f}<br>n = %{customdata[0]}<br>SD = %{customdata[1]:.2f}<extra></extra>")
fig.add_hline(y=overall, line_dash="dash", line_color="#b5532b",
              annotation_text=f"Overall mean {overall:.1f}", annotation_position="top left")
fig.update_layout(xaxis_title=title, yaxis_title="Mean awareness score (0–30)", yaxis_range=[0, 30],
                  height=430, margin=dict(t=30, b=10), plot_bgcolor="white")
fig.update_yaxes(gridcolor="#e6e6e6")
st.plotly_chart(fig, width='stretch')
if len(g) >= 2:
    hi, lo = g.loc[g["mean"].idxmax()], g.loc[g["mean"].idxmin()]
    st.markdown(f"**Reading the chart:** the highest average is **{hi[col]}** ({hi['mean']:.1f}) and the lowest is "
                f"**{lo[col]}** ({lo['mean']:.1f}), a gap of {hi['mean'] - lo['mean']:.1f} points out of 30. "
                "Error bars show ± one standard error; the dashed line is the average of all selected respondents.")
st.caption("In the full data the income pattern is not a smooth climb: only the top band (above RM 10,000) stands clearly higher, "
           "so avoid saying 'more income always means more awareness'.")
st.divider()

# ---------- Chart 2: heatmap ----------
st.subheader("Chart 2 · Heatmap of age group × education")
MIN_N = st.slider("Hide cells with fewer respondents than", 1, 15, 5,
                  help="Very small groups give unreliable averages, so they are left blank.")
metric = st.radio("Colour by", ["Mean awareness score", "% with high awareness"], horizontal=True)
d = df.copy()
d["high"] = (d.awareness_level == "High") * 100
val = "awareness_score" if metric.startswith("Mean") else "high"
piv = d.pivot_table(index="age", columns="education_group", values=val, aggfunc="mean", observed=False)
cnt = d.pivot_table(index="age", columns="education_group", values=val, aggfunc="count", observed=False)
piv = piv.reindex(index=AGE_ORDER, columns=EDU_GROUP_ORDER)
cnt = cnt.reindex(index=AGE_ORDER, columns=EDU_GROUP_ORDER).fillna(0).astype(int)
shown = piv.where(cnt >= MIN_N)
fmt = "{:.1f}" if val == "awareness_score" else "{:.0f}%"
text = [[(fmt.format(shown.iloc[i, j]) + f"<br><span style='font-size:11px'>n={cnt.iloc[i, j]}</span>")
         if pd.notna(shown.iloc[i, j]) else f"<span style='font-size:11px'>n={cnt.iloc[i, j]}<br>too few</span>"
         for j in range(shown.shape[1])] for i in range(shown.shape[0])]
fig2 = go.Figure(go.Heatmap(z=shown.values, x=EDU_GROUP_ORDER, y=AGE_ORDER, text=text, texttemplate="%{text}",
                            colorscale=[[0, "#eef5fa"], [1, "#4f9cc2"]], textfont=dict(size=14, color="#111"), xgap=3, ygap=3, hoverongaps=False,
                            colorbar=dict(title="Mean score" if val == "awareness_score" else "% high"),
                            customdata=cnt.values,
                            hovertemplate="Age %{y} · %{x}<br>Value: %{z:.1f}<br>n = %{customdata}<extra></extra>"))
fig2.update_layout(xaxis_title="Highest education", yaxis_title="Age group", yaxis_autorange="reversed",
                   height=470, margin=dict(t=20, b=10), plot_bgcolor="white")
st.plotly_chart(fig2, width='stretch')
if shown.notna().any().any():
    flat = shown.stack()
    (a_hi, e_hi), (a_lo, e_lo) = flat.idxmax(), flat.idxmin()
    st.markdown(f"**Reading the chart:** darker cells mean higher awareness. Among cells with at least {MIN_N} people, "
                f"the highest is **age {a_hi}, {e_hi}** ({flat.max():{'.1f' if val=='awareness_score' else '.0f'}}) and the lowest is "
                f"**age {a_lo}, {e_lo}** ({flat.min():{'.1f' if val=='awareness_score' else '.0f'}}). Blank cells have too few people to compare.")
st.divider()


# ---------- Chart 3: box plot ----------
st.subheader("Chart 3 · Box plot of awareness scores")
grp = st.radio("Compare scores across", ["Household income", "Education", "Age group"], horizontal=True, key="boxgrp")
bcol, border, blabel = {"Household income": ("income", INCOME_ORDER, "Household monthly income"),
                        "Education": ("education_group", EDU_GROUP_ORDER, "Highest education"),
                        "Age group": ("age", AGE_ORDER, "Age group")}[grp]
show_pts = st.checkbox("Show every respondent as a dot", value=True)
bd = df.copy()
bd[bcol] = bd[bcol].astype(str)
fig3 = px.box(bd, x=bcol, y="awareness_score", category_orders={bcol: border},
              points="all" if show_pts else "outliers", color_discrete_sequence=[BAR_COLOR],
              hover_data={"data_source": True, "gender": True, "awareness_level": True})
fig3.update_traces(marker=dict(size=4, opacity=0.45), jitter=0.4, boxmean=True)
fig3.add_hline(y=21, line_dash="dot", line_color="#b5532b", annotation_text="High awareness (≥ 21)", annotation_position="top left")
fig3.update_layout(xaxis_title=blabel, yaxis_title="Awareness score (0–30)", yaxis_range=[0, 31],
                   height=470, margin=dict(t=20, b=10), plot_bgcolor="white")
fig3.update_yaxes(gridcolor="#e6e6e6")
st.plotly_chart(fig3, width='stretch')
med = bd.groupby(bcol, observed=True)["awareness_score"].median().reindex([o for o in border if o in set(bd[bcol])])
if len(med) >= 2:
    st.markdown(f"**Reading the chart:** the line in each box is the median and the dashed line is the mean. "
                f"The highest median is **{med.idxmax()}** ({med.max():.0f}) and the lowest is **{med.idxmin()}** ({med.min():.0f}). "
                "Wide boxes mean people in that group vary a lot; dots outside the whiskers are unusual scores. "
                "The dotted line marks the cut-off for *high* awareness.")
st.divider()

with st.expander("📚 Supporting evidence from other studies"):
    st.markdown("""
- **Nik Ramli et al. (2024)**, *Malaysian J. Med. Sci.* 31(1): in 343 rural Selangor adults only 36.4% recognised all five stroke symptoms; income had a weak positive link with awareness (rs ≈ 0.11) and education no significant link.
- **Hwong et al. (2021)**, *Global Heart* 16(1):39: stroke incidence among Malaysians aged 35–39 rose about 50% between 2008 and 2016, so awareness among younger adults matters.
- **Ministry of Health Malaysia**, *National Stroke Registry 2017–2024*.
""")
with st.expander("ℹ️ About the data (read before quoting numbers)"):
    st.markdown("372 respondents are from the real Mendeley survey. 128 are **synthetic** rows generated from the real "
                "answer patterns to reach 500. Use the *Data source* filter to see real-only results.")
