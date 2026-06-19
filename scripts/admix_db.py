"""
admix_db.py

Streamlit dashboard for visualizing fastNGSadmix ancestry/admixture
proportions as an interactive bar chart.

Run with:
    streamlit run scripts/admix_db.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px

# ---- Page title ----
st.title("My Admixture Streamlit Dashboard")

# ---- Load data ----
# Update this path if your CSV lives somewhere else.
DATA_PATH = "admixture_results.csv"
df = pd.read_csv(DATA_PATH)

# ---- Reshape from wide to long format so Plotly can plot each population as a bar ----
df_melted = df.melt(var_name="Population", value_name="Proportion")

# ---- Build interactive bar chart ----
fig = px.bar(
    df_melted,
    x="Population",
    y="Proportion",
    color="Population",
    title="Admixture Proportions Across World Populations",
    range_y=(0, 1),
)

st.plotly_chart(fig)

# ---- Raw data table ----
st.subheader("Raw Data")
st.write(df)
