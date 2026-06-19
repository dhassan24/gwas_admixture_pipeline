"""
test_ancest.py

Standalone Streamlit prototype: renders a world choropleth map showing
admixture intensity per population/country, using hardcoded example
values. Useful as an alternative visualization to the bar chart in
admix_db.py, or as a starting point for a geographic ancestry view.

Run with:
    streamlit run scripts/test_ancest.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px

# ---- Title ----
st.title("Ancestry Admixture")

# NOTE: This data is hardcoded for prototyping. In a full pipeline this
# would be read from admixture_results.csv (see admix_db.py) joined
# with a Population -> Country lookup table.
data = {
    "Population": [
        "Chukchi", "Karitiana", "Sindhi", "Yoruba",
        "Papuan", "French", "Han",
    ],
    "Country": [
        "Russia", "Brazil", "Pakistan", "Nigeria",
        "Papua New Guinea", "France", "China",
    ],
    "Intensity": [0.0139, 0.0264, 0.3066, 0.3180, 0.0056, 0.2432, 0.0862],
}
df = pd.DataFrame(data)

# ---- Plotly choropleth map ----
fig = px.choropleth(
    df,
    locations="Country",
    locationmode="country names",
    color="Intensity",
    color_continuous_scale="Magma",
    hover_name="Population",
    title="Proportion of Admixture in Sample, Across World Populations",
    scope="world",
    range_color=(0, 1),
)

st.plotly_chart(fig)
