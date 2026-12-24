import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from utils import (load_data, sidebar_filters, kpi_cards, inject_css, hero, AGE_ORDER, EDU_GROUP_ORDER,
                   INCOME_ORDER, BAR_COLOR, ACCENT, DEEP, LEVEL_COLORS, LEVEL_ORDER)

st.set_page_config(page_title="Who knows about stroke?", page_icon="🧠", layout="wide")
inject_css()
hero("1 · Who knows about stroke, and who does not?",
     "Almost everyone has heard of stroke, but far fewer people score <b>high</b> on awareness. "
     "These charts show which groups know more, by income, education and age.")

data = load_data()
df = sidebar_filters(data)
if df.empty:
    st.warning("No respondents match these filters. Widen the filters in the sidebar.")
    st.stop()
kpi_cards(df)

# ---------- automatic key takeaways ----------
pts = []
inc = df.groupby("income", observed=True)["awareness_score"].agg(["mean", "count"])
inc = inc[inc["count"] >= 10]
if len(inc) >= 2:
    pts.append(f"Highest income-group average: <b>{inc['mean'].idxmax()}</b> at <b>{inc['mean'].max():.1f}</b>; "
               f"lowest: <b>{inc['mean'].idxmin()}</b> at <b>{inc['mean'].min():.1f}</b>.")
edu = df.groupby("education_group", observed=True)["awareness_score"].agg(["mean", "count"])
edu = edu[edu["count"] >= 10]
if len(edu) >= 2:
    pts.append(f"By education, <b>{edu['mean'].idxmax()}</b> scores highest ({edu['mean'].max():.1f}) and "
               f"<b>{edu['mean'].idxmin()}</b> lowest ({edu['mean'].min():.1f}).")
hi = (df.awareness_level == "High").mean()
pts.append(f"<b>{hi:.0%}</b> of the selected people reach <b>high</b> awareness; "
           f"<b>{(df.awareness_level == 'Low').mean():.0%}</b> are in the <b>low</b> group.")
st.markdown('<div class="insight"><b>💡 Key takeaways (update with your filters)</b><ul>'
            + "".join(f"<li>{p}</li>" for p in pts) + "</ul></div>", unsafe_allow_html=True)
st.write("")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Income & education", "🔥 Age × education", "📦 Score spread",
                                        "🧭 Find your group", "📚 Evidence"])


def style(fig, h=450):
    fig.update_layout(height=h, margin=dict(t=30, b=10), plot_bgcolor="white", font=dict(size=13),
                      hoverlabel=dict(bgcolor="white"))
    fig.update_yaxes(gridcolor="#e6e6e6")
    return fig


# ---------- Chart 1: bar chart ----------
with tab1:
    st.subheader("Chart 1 · Average awareness score")
    by = st.radio("Group respondents by", ["Household income", "Education"], horizontal=True)
    col, order, title = (("income", INCOME_ORDER, "Household monthly income") if by == "Household income"
                         else ("education_group", EDU_GROUP_ORDER, "Highest education"))
    g = (df.groupby(col, observed=True)["awareness_score"]
           .agg(mean="mean", n="count", sd="std").reindex(order).dropna().reset_index())
    g["se"] = g["sd"].fillna(0) / np.sqrt(g["n"])
    overall = df.awareness_score.mean()
    colors = [ACCENT if m == g["mean"].max() else BAR_COLOR for m in g["mean"]]
    fig = go.Figure(go.Bar(x=g[col].astype(str), y=g["mean"], marker_color=colors,
                           text=g["mean"].round(1), textposition="inside", insidetextanchor="start",
                           textfont=dict(color="white", size=15),
                           error_y=dict(type="data", array=g["se"], color="#444", thickness=1.2),
                           customdata=np.stack([g["n"], g["sd"].fillna(0)], axis=-1),
                           hovertemplate="<b>%{x}</b><br>Mean score: %{y:.2f}<br>n = %{customdata[0]}<br>"
                                         "SD = %{customdata[1]:.2f}<extra></extra>"))
    fig.add_hline(y=overall, line_dash="dash", line_color=DEEP,
                  annotation_text=f"Overall mean {overall:.1f}", annotation_position="top left")
    fig.update_layout(xaxis_title=title, yaxis_title="Mean awareness score (0–30)", yaxis_range=[0, 30])
    st.plotly_chart(style(fig), width="stretch")
    if len(g) >= 2:
        h, l = g.loc[g["mean"].idxmax()], g.loc[g["mean"].idxmin()]
        st.markdown(f"**Reading the chart:** the highest average (orange bar) is **{h[col]}** ({h['mean']:.1f}) and the "
                    f"lowest is **{l[col]}** ({l['mean']:.1f}), a gap of {h['mean'] - l['mean']:.1f} points out of 30. "
                    "Error bars show ± one standard error; the dashed line is the average of everyone selected.")
    st.caption("Only the top income band (above RM 10,000) stands clearly higher, so avoid saying "
               "'more income always means more awareness'.")

# ---------- Chart 2: heatmap ----------
with tab2:
    st.subheader("Chart 2 · Heatmap of age group × education")
    a, b = st.columns([1, 1])
    MIN_N = a.slider("Hide cells with fewer respondents than", 1, 15, 5,
                     help="Very small groups give unreliable averages, so they are left blank.")
    metric = b.radio("Colour by", ["Mean awareness score", "% with high awareness"], horizontal=True)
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
                                colorscale=[[0, "#eef5fa"], [1, "#4f9cc2"]], textfont=dict(size=14, color="#111"),
                                xgap=3, ygap=3, hoverongaps=False, customdata=cnt.values,
                                colorbar=dict(title="Mean score" if val == "awareness_score" else "% high"),
                                hovertemplate="Age %{y} · %{x}<br>Value: %{z:.1f}<br>n = %{customdata}<extra></extra>"))
    fig2.update_layout(xaxis_title="Highest education", yaxis_title="Age group", yaxis_autorange="reversed")
    st.plotly_chart(style(fig2, 480), width="stretch")
    if shown.notna().any().any():
        flat = shown.stack()
        (a_hi, e_hi), (a_lo, e_lo) = flat.idxmax(), flat.idxmin()
        f = ".1f" if val == "awareness_score" else ".0f"
        st.markdown(f"**Reading the chart:** darker cells mean higher awareness. Among cells with at least {MIN_N} people, "
                    f"the highest is **age {a_hi}, {e_hi}** ({flat.max():{f}}) and the lowest is "
                    f"**age {a_lo}, {e_lo}** ({flat.min():{f}}). Cells marked *too few* have too few people to compare.")

# ---------- Chart 3: box plot ----------
with tab3:
    st.subheader("Chart 3 · How spread out are the scores?")
    a, b = st.columns([2, 1])
    grp = a.radio("Compare scores across", ["Household income", "Education", "Age group"], horizontal=True, key="boxgrp")
    show_pts = b.checkbox("Show every respondent as a dot", value=True)
    bcol, border, blabel = {"Household income": ("income", INCOME_ORDER, "Household monthly income"),
                            "Education": ("education_group", EDU_GROUP_ORDER, "Highest education"),
                            "Age group": ("age", AGE_ORDER, "Age group")}[grp]
    bd = df.copy()
    bd[bcol] = bd[bcol].astype(str)
    cnt3 = bd[bcol].value_counts()
    small = [o for o in border if o in cnt3.index and cnt3[o] < 5]
    keep = [o for o in border if o in cnt3.index and cnt3[o] >= 5]
    bd = bd[bd[bcol].isin(keep)]
    lab = {o: f"{o}<br>(n={cnt3[o]})" for o in keep}
    bd["grp"] = bd[bcol].map(lab)
    fig3 = px.box(bd, x="grp", y="awareness_score", category_orders={"grp": [lab[o] for o in keep]},
                  points="all" if show_pts else "outliers", color_discrete_sequence=[BAR_COLOR],
                  hover_data={"gender": True, "awareness_level": True})
    fig3.update_traces(marker=dict(size=4, opacity=0.45), jitter=0.4, boxmean=True)
    fig3.add_hline(y=21, line_dash="dot", line_color=ACCENT, annotation_text="High awareness<br>(≥ 21)",
                   annotation_position="right")
    fig3.update_layout(xaxis_title=blabel, yaxis_title="Awareness score (0–30)", yaxis_range=[0, 31])
    st.plotly_chart(style(fig3).update_layout(margin=dict(t=30, b=10, r=110)), width="stretch")
    if small:
        st.caption(f"Not shown: {', '.join(small)} (fewer than 5 respondents, too few for a reliable box).")
    med = bd.groupby(bcol, observed=True)["awareness_score"].median().reindex(keep)
    if len(med) >= 2:
        st.markdown(f"**Reading the chart:** the solid line in each box is the median and the dashed line is the mean. "
                    f"The highest median is **{med.idxmax()}** ({med.max():.0f}) and the lowest is **{med.idxmin()}** "
                    f"({med.min():.0f}). Wide boxes mean people in that group vary a lot; dots beyond the whiskers are "
                    "unusual scores. The orange dotted line marks the cut-off for *high* awareness.")

# ---------- Interactive: find your group ----------
with tab4:
    st.subheader("🧭 Find your group")
    st.markdown("Pick a profile and see how people like you score compared with everyone (uses all respondents).")
    a, b, c = st.columns(3)
    p_age = a.selectbox("Age group", AGE_ORDER, index=1)
    p_edu = b.selectbox("Education", EDU_GROUP_ORDER, index=2)
    p_inc = c.selectbox("Household income", INCOME_ORDER, index=2)
    allm = data.awareness_score.mean()
    rows = []
    for lab, mask in [(f"Age {p_age}", data.age == p_age), (p_edu, data.education_group == p_edu),
                      (p_inc, data.income == p_inc)]:
        sub = data[mask]
        rows.append((lab, sub.awareness_score.mean(), (sub.awareness_level == "High").mean() * 100, len(sub)))
    cols = st.columns(3)
    for col_, (lab, m, hp, n) in zip(cols, rows):
        col_.metric(lab, f"{m:.1f} / 30", f"{m - allm:+.1f} vs everyone", help=f"{hp:.0f}% reach high awareness · n = {n}")
        col_.caption(f"{hp:.0f}% high awareness · n = {n}")
    prof = pd.DataFrame({"Group": [r[0] for r in rows] + ["Everyone"], "Mean": [r[1] for r in rows] + [allm]})
    fig4 = px.bar(prof, x="Mean", y="Group", orientation="h", text=prof["Mean"].round(1),
                  color="Group", color_discrete_sequence=[BAR_COLOR] * 3 + [ACCENT])
    fig4.update_layout(showlegend=False, xaxis_range=[0, 30], xaxis_title="Mean awareness score (0–30)", yaxis_title="")
    fig4.update_traces(textposition="inside", textfont=dict(color="white", size=14))
    st.plotly_chart(style(fig4, 300), width="stretch")
    st.caption("Each card compares one characteristic at a time, so small groups do not distort the result.")

# ---------- Evidence ----------
with tab5:
    st.subheader("📚 Supporting evidence from other studies")
    st.markdown("""
- **Nik Ramli et al. (2024)**, *Malaysian J. Med. Sci.* 31(1): in 343 rural Selangor adults only 36.4% recognised all five stroke symptoms; income had a weak positive link with awareness (rs ≈ 0.11) and education no significant link.
- **Hwong et al. (2021)**, *Global Heart* 16(1):39: stroke incidence among Malaysians aged 35–39 rose about 50% between 2008 and 2016, so awareness among younger adults matters.
- **Ministry of Health Malaysia**, *National Stroke Registry 2017–2024*.
""")
    st.markdown("**Correlation in this dataset (Spearman, all 500 respondents):** income and score rs = 0.16, education and score rs = 0.12, "
                "age and score rs = 0.15 (all p < 0.01). These are small positive links, similar in size to the weak income link "
                "(rs ≈ 0.11) in Nik Ramli et al. (2024).")
    st.info("ℹ️ 372 respondents are from the real Mendeley survey. 128 are **synthetic** rows generated from the real "
            "answer patterns to reach 500.")
