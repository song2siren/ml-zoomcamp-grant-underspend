"""Streamlit web app for the grant underspend web service."""

import os
from datetime import date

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
    "Large business, partner in a collaborative project": dict(
        organisation="Large business", funding="Collaborative R&D",
        sector="Manufacturing, Materials & Mobility", region="South West", lead=False,
        grant=150_000, costs=300_000, start=date(2025, 4, 1), end=date(2027, 3, 31), partners=4),
    "Small firm, feasibility study on its own": dict(
        organisation="Micro or small business", funding="Feasibility Studies",
        sector="Responsive", region="South West", lead=True,
        grant=50_000, costs=70_000, start=date(2025, 4, 1), end=date(2025, 12, 31), partners=1),
    "University, lead of a Knowledge Transfer Partnership": dict(
        organisation="University or academic", funding="Knowledge Transfer Partnership",
        sector="Responsive", region="North West", lead=True,
        grant=90_000, costs=90_000, start=date(2025, 1, 1), end=date(2027, 1, 1), partners=2),
}

st.set_page_config(page_title="Grant underspend predictor", page_icon="📉")
st.title("Will this grant be underspent?")
st.write(
    "Estimates how likely an organisation is to claim **less than 80%** of an Innovate UK grant, "
    "using a model trained on around 36,000 finished grants from 2016 onwards."
)
st.caption(
    "A course project for the DataTalksClub Machine Learning Zoomcamp. It estimates risk from past "
    "patterns and is not a prediction about any real organisation. Please don't enter confidential information."
)

if "form" not in st.session_state:
    st.session_state.form = EXAMPLES[next(iter(EXAMPLES))]

st.subheader("Try an example")
for column, (name, values) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
    if column.button(name, use_container_width=True):
        st.session_state.form = values

f = st.session_state.form
with st.form("grant"):
    st.subheader("Grant details")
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
    submitted = st.form_submit_button("Estimate the risk", type="primary")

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
    average = result["average_probability"]

    st.subheader("Result")
    colours = {"higher than average": "🟠", "about average": "⚪", "lower than average": "🔵"}
    left, right = st.columns(2)
    left.metric("Chance of underspending", f"{probability:.0%}")
    right.metric("Compared with the average", f"{result['times_average']:.1f}×", f"average is {average:.0%}",
                 delta_color="off")
    st.markdown(f"### {colours[result['risk_level']]} Risk is {result['risk_level']}")
    st.progress(min(probability, 1.0))

    share = grant / costs
    notes = []
    if ORGANISATIONS[organisation] == "Large":
        notes.append("Large businesses underspent 30% of the time in the training data, against 8% for micro and small firms.")
    if funding == "Knowledge Transfer Partnership":
        notes.append("Knowledge Transfer Partnerships were underspent 25% of the time.")
    if lead == "Partner" and partners > 1:
        notes.append("Partners underspend more often than lead organisations.")
    if partners == 1:
        notes.append("Organisations working on their own underspend less often.")
    if share >= 0.99:
        notes.append("Grants covering all of the costs are underspent less often.")
    if notes:
        st.markdown("**Patterns in the training data that apply here**")
        for note in notes:
            st.markdown(f"- {note}")

st.divider()
st.caption(
    "Data: [Innovate UK funded projects](https://www.ukri.org/publications/innovate-uk-funded-projects-since-2004/), "
    "UKRI, CC BY-NC-SA 4.0 · Code: [GitHub](https://github.com/song2siren/ml-zoomcamp-grant-underspend)"
)
