"""PRKAG2 risk calculator on Streamlit Community Cloud.

The calculator is index.html: the self-contained page that scripts/PRKAG2_risk_calculator.py writes to
output/calculator/ and copies here (without the claude.ai preview helper). This app hides Streamlit's own
header and margins and shows that page at full width, with the frame sized to the page.
"""
from pathlib import Path

import streamlit as st

PAGE = Path(__file__).resolve().parent / "index.html"

st.set_page_config(page_title="PRKAG2 risk calculator", page_icon=":material/monitor_heart:",
                   layout="wide", initial_sidebar_state="collapsed")

st.html("""
<style>
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], footer { display: none !important; }
[data-testid="stMainBlockContainer"], .block-container { padding: 0 !important; max-width: 100% !important; }
[data-testid="stVerticalBlock"] { gap: 0 !important; }
.stApp, [data-testid="stAppViewContainer"] { background: #ffffff; }
@media (prefers-color-scheme: dark) { .stApp, [data-testid="stAppViewContainer"] { background: #111418; } }
iframe { display: block; border: 0; }
</style>
""")

st.iframe(PAGE, height="content", alt="PRKAG2 risk calculator")
