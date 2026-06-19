"""
app.py

Minimal Streamlit "hello world" scaffold used while setting up the
dashboard environment. Plots random data — not connected to the GWAS
or admixture pipeline. Kept here for reference; safe to delete once
admix_db.py is working.

Run with:
    streamlit run scripts/app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---- Title ----
st.title("My First Streamlit Dashboard")
st.header("Some random stuff")
st.write("Some random subheader")

# ---- Generate random sample data ----
data = np.random.randn(100) * 50

# ---- Plot ----
# In most non-notebook environments you need to explicitly create the
# figure/axes and pass them to st.pyplot().
fig, ax = plt.subplots()
ax.plot(data)
st.pyplot(fig)

# ---- Raw data table ----
st.subheader("Raw Data")
st.write(pd.DataFrame(data, columns=["Value"]))
