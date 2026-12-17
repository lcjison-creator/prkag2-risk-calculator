# PRKAG2 risk calculator (Streamlit)

Online calculator for "Age-Dependent Pacing and Sudden Death in PRKAG2 Cardiomyopathy" (Xu Z, Li C, Hu D;
manuscript in preparation). For a carrier of a PRKAG2 missense variant who has not had an outcome by the current
age, it gives the risk of sudden cardiac death, pacemaker implantation, death or heart transplantation, and any device
or hard event within 5 or 10 years, by sex and variant group (p.R302Q vs other).

## Files

- `app.py`: the Streamlit app.
- `model_parameters.json`: Cox coefficients, Breslow baseline cumulative hazards, bootstrap 95% CIs, numbers at risk and
  internal validation. Written by `scripts/PRKAG2_risk_calculator.py` in the project folder, which copies it here each
  time it runs. No patient-level data.
- `requirements.txt`: package versions used to test the app.
- `.streamlit/config.toml`: light theme (the "any event" line is near-black).

## Run locally

    pip install -r requirements.txt
    streamlit run app.py

## Deploy on Streamlit Community Cloud

1. On GitHub, create a new public repository (for example `prkag2-risk-calculator`) and upload the four items in
   this folder, keeping `.streamlit/config.toml` in its subfolder.
2. Go to https://share.streamlit.io, choose "Create app", then "Deploy a public app from GitHub".
3. Repository: the new repository; branch: `main`; main file path: `app.py`. Under "App URL", pick a short
   subdomain (for example `prkag2-risk`), then "Deploy".
4. Put the resulting address (https://<subdomain>.streamlit.app) in the manuscript's Methods in place of [URL].

## Updating

Re-run `scripts/PRKAG2_risk_calculator.py`, then upload the new `model_parameters.json` to the repository; Streamlit
Community Cloud redeploys the app on every push.
