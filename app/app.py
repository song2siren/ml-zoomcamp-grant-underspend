"""Streamlit web app for the grant underspend web service."""

import os
from datetime import date

import altair as alt
import pandas as pd
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "https://graceful-frost-5685.fly.dev")

ORGANISATIONS = {
    "Micro or small business": "Micro/Small",
    "Medium business": "Medium",
    "Large business": "Large",
    "University or academic": "Academic",
    "Public sector organisation": "PSO",
    "Research and technology organisation": "RTO",
    "Catapult centre": "Catapult",
}
FUNDING_TYPES = [
    "Collaborative R&D",
    "Feasibility Studies",
    "Knowledge Transfer Partnership",
    "Grant for R&D",
    "Small Business Research Initiative",
    "BEIS-Funded Programmes",
    "Investment Accelerator",
    "Demonstrator",
    "Study",
]
SECTORS = [
    "AI & Data Economy",
    "Ageing Society, Health & Nutrition",
    "Clean Growth & Infrastructure",
    "Global",
    "Manufacturing, Materials & Mobility",
    "Responsive",
    "Strategy",
    "Other",
]
REGIONS = [
    "East Midlands", "East of England", "London", "North East", "North West",
    "Northern Ireland", "Scotland", "South East", "South West", "Wales",
    "West Midlands", "Yorkshire and The Humber",
]
EXAMPLES = {
    "🏭 Large business, partner": dict(
        organisation="Large business", funding="Collaborative R&D",
        sector="Manufacturing, Materials & Mobility", region="South West", lead=False,
        grant=150_000, costs=300_000, start=date(2025, 4, 1), end=date(2027, 3, 31), partners=4),
    "🚀 Small firm, on its own": dict(
        organisation="Micro or small business", funding="Feasibility Studies",
        sector="Responsive", region="South West", lead=True,
        grant=50_000, costs=70_000, start=date(2025, 4, 1), end=date(2025, 12, 31), partners=1),
    "🎓 University, KTP lead": dict(
        organisation="University or academic", funding="Knowledge Transfer Partnership",
        sector="Responsive", region="North West", lead=True,
        grant=90_000, costs=90_000, start=date(2025, 1, 1), end=date(2027, 1, 1), partners=2),
}
# Underspend rates in the training data, for comparison with a prediction
REFERENCE_RATES = {
    "Small firms": 0.08,
    "Average grant": 0.13,
    "KTPs": 0.25,
    "Large businesses": 0.30,
}
LEVEL_STYLE = {
    "higher than average": ("#C2570C", "#FFF3E8", "Higher than average"),
    "about average": ("#5B6B6B", "#F2F4F4", "About average"),
    "lower than average": ("#1D5FA8", "#EAF2FC", "Lower than average"),
}

st.set_page_config(page_title="Grant underspend predictor", page_icon="📉", layout="centered")
st.markdown(
    """
    <style>
    .block-container {padding-top: 4rem; max-width: 820px;}
    .hero {background: linear-gradient(135deg, #0F6E6E 0%, #13908A 100%); color: white;
           padding: 1.6rem 1.8rem; border-radius: 14px; margin-bottom: 1.2rem;}
    .hero h1 {color: white; font-size: 2.1rem; margin: 0 0 .4rem 0; padding: 0;}
    .hero p {color: #E3F4F2; margin: 0; font-size: 1.05rem;}
    .result-card {border-radius: 14px; padding: 1.4rem 1.6rem; border-left: 8px solid;}
    .result-card .big {font-size: 3.2rem; font-weight: 700; line-height: 1;}
    .result-card .label {font-size: .95rem; text-transform: uppercase; letter-spacing: .06em; opacity: .8;}
    .result-card .level {font-size: 1.35rem; font-weight: 600; margin-top: .5rem;}
    div[data-testid="stFormSubmitButton"] button {background: #0F6E6E; border-color: #0F6E6E; color: white;}
    div[data-testid="stFormSubmitButton"] button:hover {background: #13908A; border-color: #13908A; color: white;}
    .note {background: #F2F6F6; border-radius: 10px; padding: .7rem 1rem; margin-bottom: .5rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>Will this grant be underspent?</h1>
      <p>Estimates how likely an organisation is to claim <b>less than 80%</b> of its Innovate UK grant,
      from a model trained on around 36,000 finished grants since 2016.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(
    "A course project for the DataTalksClub Machine Learning Zoomcamp. It estimates risk from past "
    "patterns and is not a prediction about any real organisation. Please don't enter confidential information."
)

if "form" not in st.session_state:
    st.session_state.form = EXAMPLES[next(iter(EXAMPLES))]

st.markdown("##### Start from an example")
for column, (name, values) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
    if column.button(name, width="stretch"):
        st.session_state.form = values

f = st.session_state.form
with st.form("grant", border=True):
    st.markdown("##### Grant details")
    left, right = st.columns(2)
    organisation = left.selectbox("Type of organisation", list(ORGANISATIONS),
                                  index=list(ORGANISATIONS).index(f["organisation"]))
    funding = right.selectbox("Type of funding", FUNDING_TYPES, index=FUNDING_TYPES.index(f["funding"]))
    sector = left.selectbox("Innovate UK sector", SECTORS, index=SECTORS.index(f["sector"]))
    region = right.selectbox("Region", REGIONS, index=REGIONS.index(f["region"]))
    grant = left.number_input("Grant offered (£)", min_value=1_000, step=5_000, value=f["grant"])
    costs = right.number_input("Organisation's total project costs (£)", min_value=1_000, step=5_000,
                               value=f["costs"])
    start = left.date_input("Project start", value=f["start"], format="DD/MM/YYYY")
    end = right.date_input("Project end", value=f["end"], format="DD/MM/YYYY")
    partners = left.number_input("Organisations in the project", min_value=1, max_value=100,
                                 value=f["partners"])
    lead = right.radio("Role in the project", ["Lead organisation", "Partner"],
                       index=0 if f["lead"] else 1, horizontal=True)
    submitted = st.form_submit_button("Estimate the risk", type="primary", width="stretch")

if submitted:
    if end <= start:
        st.error("The project end date must be after the start date.")
        st.stop()
    if grant > costs:
        st.warning("The grant is larger than the total costs, which is unusual. The estimate may be less reliable.")

    grant_request = {
        "enterprise_size": ORGANISATIONS[organisation],
        "product_type": funding,
        "sector": sector,
        "region": region,
        "is_lead": "Yes" if lead == "Lead organisation" else "No",
        "award_offered": grant,
        "total_costs": costs,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "partners": partners,
    }
    try:
        with st.spinner("Asking the model (the first request can take a few seconds)..."):
            response = requests.post(f"{API_URL}/predict", json=grant_request, timeout=60)
            response.raise_for_status()
    except requests.RequestException as error:
        st.error(f"Couldn't reach the prediction service: {error}")
        st.stop()

    result = response.json()
    probability = result["underspend_probability"]
    colour, background, level = LEVEL_STYLE[result["risk_level"]]

    st.markdown("### Result")
    card, chart = st.columns([1, 1.4], gap="large")
    card.markdown(
        f"""
        <div class="result-card" style="background:{background}; border-color:{colour}; color:{colour};">
          <div class="label">Chance of underspending</div>
          <div class="big">{probability:.0%}</div>
          <div class="level">{level}</div>
          <div style="color:#1C2B2B; margin-top:.4rem;">{result['times_average']:.1f}× the average of
          {result['average_probability']:.0%}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    rates = pd.DataFrame(
        [{"group": "This grant", "rate": probability, "kind": "This grant"}]
        + [{"group": name, "rate": rate, "kind": "Training data"} for name, rate in REFERENCE_RATES.items()]
    ).sort_values("rate")
    bars = (
        alt.Chart(rates)
        .mark_bar(cornerRadiusEnd=4, height=22)
        .encode(
            x=alt.X("rate:Q", title="Share underspent", axis=alt.Axis(format="%"),
                    scale=alt.Scale(domain=[0, max(0.4, probability + 0.05)])),
            y=alt.Y("group:N", sort=None, title=None, axis=alt.Axis(labelLimit=200, labelFontSize=12)),
            color=alt.Color("kind:N", legend=None,
                            scale=alt.Scale(domain=["This grant", "Training data"], range=[colour, "#B9C7C7"])),
            tooltip=[alt.Tooltip("group:N", title=""), alt.Tooltip("rate:Q", title="Underspent", format=".0%")],
        )
    )
    labels = bars.mark_text(align="left", dx=4, color="#1C2B2B").encode(
        text=alt.Text("rate:Q", format=".0%"), color=alt.value("#1C2B2B"))
    chart.markdown("**How it compares**")
    chart.altair_chart((bars + labels).properties(height=190), width="stretch")

    notes = []
    if ORGANISATIONS[organisation] == "Large":
        notes.append("🏭 Large businesses underspent 30% of the time, against 8% for micro and small firms.")
    if funding == "Knowledge Transfer Partnership":
        notes.append("🤝 Knowledge Transfer Partnerships were underspent 25% of the time.")
    if lead == "Partner" and partners > 1:
        notes.append("👥 Partners underspend more often than lead organisations.")
    if partners == 1:
        notes.append("🧍 Organisations working on their own underspend less often.")
    if grant / costs >= 0.99:
        notes.append("💷 Grants covering all of the costs are underspent less often.")
    if notes:
        st.markdown("**Patterns in the training data that apply here**")
        for note in notes:
            st.markdown(f'<div class="note">{note}</div>', unsafe_allow_html=True)

with st.expander("How does this work?"):
    st.markdown(
        "A random forest model was trained on Innovate UK's published data on funded projects. It learns from "
        "grants that have finished, where both the grant offered and the amount claimed are known. On grants it "
        "hadn't seen, it ranks an underspent grant above one that wasn't about 74% of the time (AUC 0.739). "
        "It estimates risk and can't know the reasons a particular grant might be underspent."
    )

st.caption(
    "Data: [Innovate UK funded projects](https://www.ukri.org/publications/innovate-uk-funded-projects-since-2004/), "
    "UKRI, CC BY-NC-SA 4.0 · Code: [GitHub](https://github.com/song2siren/ml-zoomcamp-grant-underspend)"
)
