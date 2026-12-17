# PRKAG2 risk calculator (Streamlit)

Online calculator for "Age-Dependent Pacing and Sudden Death in PRKAG2 Cardiomyopathy" (Xu Z, Li C, Hu D;
manuscript in preparation), live at https://prkag2-risk.streamlit.app. For a carrier of a PRKAG2 missense variant
who has not had an outcome by the current age, it gives the risk of sudden cardiac death, pacemaker implantation,
death or heart transplantation, and any device or hard event within 5 or 10 years, by sex and variant group
(p.R302Q vs other).

## Files

- `index.html`: the calculator, one self-contained page with the model inlined (no external libraries).
- `app.py`: shows `index.html` at full width inside Streamlit, with Streamlit's header and margins hidden.
- `model_parameters.json`: Cox coefficients, Breslow baseline cumulative hazards, bootstrap 95% CIs, numbers at risk
  and internal validation; the same numbers that `index.html` carries. No patient-level data.
- `requirements.txt`: the Streamlit version used to test the app (it needs `st.iframe`, Streamlit 1.68 or later).
- `.streamlit/config.toml`: light theme for Streamlit's own background.

`index.html` and `model_parameters.json` are written by `scripts/PRKAG2_risk_calculator.py` in the project folder,
which copies both into `streamlit_app/` each time it runs.

## Run locally

    pip install -r requirements.txt
    streamlit run app.py

## Updating

Re-run `scripts/PRKAG2_risk_calculator.py`, then replace `index.html` and `model_parameters.json` in this repository;
Streamlit Community Cloud redeploys the app on every push to `main`.
