"""PRKAG2 risk calculator (Streamlit version).

Every number comes from model_parameters.json, which scripts/PRKAG2_risk_calculator.py writes from the registry
data, so this app, the single-file HTML calculator and the manuscript give the same values. Point estimates use
the Cox coefficients and the Breslow baseline cumulative hazard; 95% CIs are the family-bootstrap percentiles
stored in the JSON.

Run locally:  streamlit run app.py
Deploy:       see README.md
"""
import json
import math
from bisect import bisect_left
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
st.set_page_config(page_title="PRKAG2 risk calculator", layout="wide")

COLORS = {"scd": "#D55E00", "pm": "#0072B2", "dtx": "#CC79A7", "any": "#222222"}  # as in Figure 1B of the paper
SHORT = {"scd": "Sudden death", "pm": "Pacemaker", "dtx": "Death or transplant", "any": "Any event"}


@st.cache_data
def load_model():
    return json.loads((HERE / "model_parameters.json").read_text(encoding="utf-8"))


M = load_model()
META, O, EXAM = M["meta"], M["outcomes"], M["exam_scd"]
MIN = META["min_at_risk"]
A0, AMAX = META["ages"][0], META["ages"][-1]


def h_left(t, H, x):
    """Baseline cumulative hazard from events at ages strictly below x."""
    i = bisect_left(t, x)
    return 0.0 if i == 0 else H[i - 1]


def cum(o, male, other, a, x):
    """Risk of a first event at ages a to below x for a carrier free of the event at age a."""
    lp = male * o["beta"][0] + other * o["beta"][1]
    t, H = o["baseline"]["t"], o["baseline"]["H"]
    return 1 - math.exp(-(h_left(t, H, x) - h_left(t, H, a)) * math.exp(lp))


def last_age(o, a):
    x = a
    while x + 1 < len(o["n_at"]) and o["n_at"][x + 1] >= MIN:
        x += 1
    return x


pct = lambda x: f"{x * 100:.1f}%"
ci = lambda lo, hi: f"{lo * 100:.1f}\u2013{hi * 100:.1f}%"

st.title("PRKAG2 risk calculator")
st.write("Risk over the next 5 or 10 years for a carrier of a PRKAG2 missense variant who has not yet had the event, "
         "from a registry of carriers followed from birth.")

col_in, col_out = st.columns([1, 2.4], gap="large")
with col_in:
    age = st.slider("Current age (years)", A0, AMAX, 30, key="age")
    sex = st.radio("Sex", ["Female", "Male"], index=1, horizontal=True, key="sex")
    variant = st.radio("Variant", ["p.R302Q", "Other variant"], index=0, horizontal=True, key="variant")
    horizon = st.radio("Time horizon", ["5 years", "10 years"], index=1, horizontal=True, key="horizon")
    st.caption("Each risk applies to a carrier who has not had that event by the current age: skip the pacemaker "
               "estimate for someone already paced.")

male, other = int(sex == "Male"), int(variant == "Other variant")
h, ai = (5 if horizon.startswith("5") else 10), age - A0
pi = next(i for i, p in enumerate(M["profiles"]) if p["male"] == male and p["other_variant"] == other)
who = f"{'Man' if male else 'Woman'}, {age} {'year' if age == 1 else 'years'}, " + \
      ("PRKAG2 variant other than p.R302Q" if other else "p.R302Q")

summary = [f"PRKAG2 risk calculator v{META['version']} (built {META['built']})",
           f"{who}; risk within {h} years (by age {age + h}):"]
with col_out:
    st.subheader(f"Risk within {h} years (by age {age + h})")
    st.caption(who)
    rows_of_cards = [st.columns(2), st.columns(2)]  # two rows, so the cards of a row line up
    for k, o in enumerate(O):
        with rows_of_cards[k // 2][k % 2].container(border=True):
            n = o["n_end"][str(h)][ai]
            if n >= MIN:
                r = cum(o, male, other, age, age + h)
                lo, hi = o["lo"][str(h)][pi][ai], o["hi"][str(h)][pi][ai]
                st.metric(o["label"], pct(r))
                st.caption(f"95% CI {ci(lo, hi)} \u00b7 {n} carriers followed to age {age + h}")
                summary.append(f"{o['label']}: {pct(r)} (95% CI {ci(lo, hi)})")
            else:
                st.metric(o["label"], "Not estimated")
                st.caption(f"Only {n} carriers were followed to age {age + h}; at least {MIN} are needed.")
                summary.append(f"{o['label']}: not estimated (too few carriers followed)")
            if o["key"] == "scd":
                en = EXAM["n_min"][str(h)][ai]
                if en >= MIN:
                    er = EXAM["risk"][str(h)][ai]
                    elo, ehi = EXAM["lo"][str(h)][ai], EXAM["hi"][str(h)][ai]
                    st.caption(f"Carriers followed from their first ECG or echocardiogram ({EXAM['events']} sudden deaths, "
                               f"sex and variant not considered): **{pct(er)}** (95% CI {ci(elo, ehi)})")
                    summary.append(f"Sudden death, carriers followed from first evaluation: {pct(er)} (95% CI {ci(elo, ehi)})")
                else:
                    st.caption("Too few carriers had been examined at this age for the estimate from first evaluation.")
    summary.append("Registry-based estimates, internally validated only; not a substitute for clinical evaluation.")
    with st.expander("Copy summary"):
        st.code("\n".join(summary), language=None)

# ---------------------------------------------------------------- cumulative risk by age
st.subheader("Cumulative risk by age")
end = min(last_age(o, age) for o in O)
if end <= age:
    st.info("Too few carriers were followed beyond this age to draw the curves.")
else:
    st.caption(f"{who}. Each line gives the probability of a first event between age {age} and the age on the horizontal "
               f"axis; lines stop at age {end}, the last age at which at least {MIN} carriers were followed for every outcome.")
    rows = [dict(age=x, risk=cum(o, male, other, age, x), outcome=o["label"], short=SHORT[o["key"]])
            for o in O for x in range(age, end + 1)]
    df = pd.DataFrame(rows)
    color = alt.Color("outcome:N", title=None, legend=alt.Legend(orient="top", labelLimit=320),
                      scale=alt.Scale(domain=[o["label"] for o in O], range=[COLORS[o["key"]] for o in O]))
    x = alt.X("age:Q", title="Age (years)", scale=alt.Scale(domain=[age, end], nice=False), axis=alt.Axis(tickMinStep=1))
    y = alt.Y("risk:Q", title=f"Cumulative risk from age {age}", axis=alt.Axis(format=".0%"))
    lines = alt.Chart(df).mark_line(interpolate="step-after", strokeWidth=2).encode(x=x, y=y, color=color)
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["age"], empty=False)
    shorts = [SHORT[o["key"]] for o in O]
    crosshair = (alt.Chart(df).transform_pivot("short", value="risk", groupby=["age"])
                 .mark_rule(color="#888888", strokeWidth=1)
                 .encode(x=x, opacity=alt.condition(hover, alt.value(0.7), alt.value(0)),
                         tooltip=[alt.Tooltip("age:Q", title="By age")] +
                                 [alt.Tooltip(f"{s}:Q", title=s, format=".1%") for s in shorts])
                 .add_params(hover))
    layers = [lines, crosshair]
    if age + h <= end:
        ref = pd.DataFrame({"age": [age + h], "label": [f"Age {age + h} ({h} years)"]})
        layers.append(alt.Chart(ref).mark_rule(strokeDash=[6, 4], color="#666666", strokeWidth=1.5).encode(x="age:Q"))
        layers.append(alt.Chart(ref).mark_text(align="left", dx=6, dy=8, color="#555555", fontSize=12)
                      .encode(x="age:Q", y=alt.value(0), text="label:N"))
    st.altair_chart(alt.layer(*layers).properties(height=380), width="stretch")
    with st.expander("Table view"):
        wide = df[df.age > age].pivot(index="age", columns="outcome", values="risk")[[o["label"] for o in O]]
        st.dataframe(wide.map(pct).rename_axis("By age"), width="stretch")

# ---------------------------------------------------------------- methods and cautions
st.divider()
left, right = st.columns(2, gap="large")
with left:
    st.subheader("How the estimates were made")
    st.write(f"The registry holds {META['carriers_total']} carriers of a PRKAG2 missense variant from {META['families']} "
             f"families; the {META['carriers_with_age']} with a known age were followed from birth. For each outcome, a Cox "
             "model with age as the time scale includes sex and variant group (p.R302Q or another variant), with robust "
             "variance clustered on family. The calculator gives the probability that a carrier who has not had the outcome "
             "by the current age will have it before the end of the chosen period. Confidence intervals come from "
             f"{META['bootstrap']:,} bootstrap samples of families, and an estimate is withheld when fewer than {MIN} "
             "carriers remained under follow-up at the end of the period.")
with right:
    st.subheader("Read with care")
    st.markdown(
        "- Relatives known only from family history, many of whom had died suddenly, are part of the registry and may "
        "inflate the sudden death estimates. The second estimate under the sudden death card comes only from carriers "
        f"followed from their first ECG or echocardiogram ({EXAM['carriers']} carriers, {EXAM['events']} sudden deaths), "
        "so it does not depend on those relatives; it ignores sex and variant and is less precise.\n"
        "- Syncope, wall thickness, ejection fraction, and conduction disease are not inputs. After the first evaluation "
        "there were too few events to estimate their effects, and prior syncope had been recorded in all carriers who "
        "later died suddenly.\n"
        "- Death or transplantation before an event is not taken into account, as in the cumulative incidence estimates "
        "of the source study.\n"
        "- The calculator is meant for counseling and research. It does not replace clinical evaluation and should not "
        "decide on its own whether to implant an ICD or start any treatment.")

st.subheader("Models and internal validation")
perf = pd.DataFrame([{
    "Outcome": o["label"], "Events": o["events"],
    "HR, men vs women (95% CI)": f"{o['hr']['male'][0]:.2f} ({o['hr']['male'][1]:.2f}\u2013{o['hr']['male'][2]:.2f})",
    "HR, other variant vs p.R302Q (95% CI)": f"{o['hr']['other_variant'][0]:.2f} ({o['hr']['other_variant'][1]:.2f}\u2013"
                                             f"{o['hr']['other_variant'][2]:.2f})",
    "C statistic, 10-year risk": f"{o['validation']['c_corrected']:.2f}",
    "Calibration slope": f"{o['validation']['slope_mean']:.2f}"} for o in O])
st.dataframe(perf, hide_index=True, width="stretch")
st.caption(f"The C statistic measures how well predicted 10-year risk ranks carriers by their events, pooled over landmark "
           f"ages {META['landmarks'][0]} to {META['landmarks'][-1]} years and corrected for optimism by bootstrap; the "
           "calibration slope is the bootstrap estimate of how far the sex and variant effects shrink in new data (1 means "
           "no shrinkage). The model has not been tested in an independent cohort.")
st.caption(f"Version {META['version']}, built {META['built']}. Source study: Xu Z, Li C, Hu D. Age-dependent pacing and "
           "sudden death in PRKAG2 cardiomyopathy (manuscript in preparation).")
