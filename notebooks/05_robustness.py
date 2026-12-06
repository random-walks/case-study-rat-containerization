# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 05 — Robustness
#
# Six probes around the single-cohort design (all 59 standard community
# districts treated on 2024-11-12; ten park/airport districts as
# never-treated controls):
#
# 1. **Placebo treatment date**: pretend the rule took effect 12 months
#    early (2023-11-12), using only pre-rule data. All four estimators
#    are reported.
# 2. **Log outcome**: TWFE on log(1 + complaints). With a control group
#    near zero, a level DiD and a proportional DiD can disagree sharply.
# 3. **Poisson (PPML)**: count model with unit and month fixed effects,
#    the natural scale for a count outcome.
# 4. **Drop the COVID period**: 2022-01 onward only.
# 5. **Phase-in guard**: truncate before 2025-06-01.
# 6. **Treated-only seasonal before/after**: no control group at all;
#    compares post-rule months with the same calendar months one and two
#    years earlier, to show how much year-over-year change is normal.
#
# All four estimators cluster SEs by district (factor-factory >= 1.1.0).

# %% tags=["jc.step", "name=placebo_did"]
import json
import re
from datetime import date
from pathlib import Path

import jellycell.api as jc
from factor_factory.engines.did import estimate as did_estimate
from nyc311.io import load_service_requests
from nyc311.temporal import build_complaint_panel
from nyc311.temporal._models import TreatmentEvent as Nyc311TE

date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(Path("data/cache").glob("*_rodent_*.csv")):
    if date_re.search(p.name):
        records.extend(load_service_requests(p))
records = [r for r in records if not str(r.community_district or "").startswith("Unspecified")]

events = json.loads(Path("data/rat_mitigation_events_2023.json").read_text())
TREATED = tuple(sorted({e["unit"] for e in events["events"]}))


def _payload(results):
    return {
        r.method: {
            "att": float(r.att), "se": float(r.se), "p_value": float(r.p_value),
            "ci_95": [float(r.ci_95[0]), float(r.ci_95[1])], "n": int(r.n),
        }
        for r in results
    }


placebo_event = Nyc311TE(
    name="placebo_2023_11_12",
    description="Placebo — 12 months before the real rule; effect should be null.",
    treated_units=TREATED,
    treatment_date=date(2023, 11, 12),
    geography="community_district",
)
placebo_records = [r for r in records if r.created_date < date(2024, 11, 1)]
placebo_ds = build_complaint_panel(
    placebo_records, geography="community_district", freq="ME",
    treatment_events=(placebo_event,),
)
placebo_results = did_estimate(
    placebo_ds.to_factor_factory_panel(), methods=("twfe", "cs", "sa", "bjs"),
    outcome="complaint_count", cluster="unit_id",
)
jc.save(_payload(placebo_results), "artifacts/placebo_did.json",
        caption="Placebo DiD: pretend the rule took effect 2023-11-12, pre-rule data only. Null expected.")
for r in placebo_results:
    print(f"  {r.method:<6} att={r.att:+8.3f} se={r.se:6.3f} p={r.p_value:.4g}")

# %% tags=["jc.step", "name=log_outcome_did"]
import json

import jellycell.api as jc
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

panel = pd.read_parquet("artifacts/panel_long.parquet").reset_index()
events = json.loads(open("data/rat_mitigation_events_2023.json").read())
TREATED = sorted({e["unit"] for e in events["events"]})
panel["period"] = pd.to_datetime(panel["period"].astype(str))
panel["treated_unit"] = panel["unit_id"].isin(TREATED).astype(int)
panel["post"] = (panel["period"] >= pd.Timestamp("2024-11-01")).astype(int)
panel["treatment"] = panel["treated_unit"] * panel["post"]
panel["period_idx"] = (panel["period"].dt.year - 2020) * 12 + panel["period"].dt.month - 1
panel["log_complaints"] = np.log1p(panel["complaint_count"])

fit = smf.ols(
    "log_complaints ~ treatment + C(unit_id) + C(period_idx)",
    data=panel,
).fit(cov_type="cluster", cov_kwds={"groups": panel["unit_id"]})
log_payload = {
    "coef_treatment_log": float(fit.params["treatment"]),
    "se": float(fit.bse["treatment"]),
    "p_value": float(fit.pvalues["treatment"]),
    "ci_95": [float(fit.conf_int().loc["treatment", 0]), float(fit.conf_int().loc["treatment", 1])],
    "pct_change_point_est": float(100 * (np.exp(fit.params["treatment"]) - 1)),
    "interpretation": "exp(coef) - 1 is the approximate proportional change in (1 + complaints).",
}

# PPML: Poisson with unit and month fixed effects, SEs clustered by unit.
# Units with zero complaints in every month carry no information and are
# dropped (their fixed effect is not identified).
pos_units = panel.groupby("unit_id")["complaint_count"].sum()
pp = panel.loc[panel["unit_id"].isin(pos_units[pos_units > 0].index)].copy()
pois = smf.glm(
    "complaint_count ~ treatment + C(unit_id) + C(period_idx)",
    data=pp, family=sm.families.Poisson(),
).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(pp["unit_id"])[0]})
ppml_payload = {
    "coef_treatment": float(pois.params["treatment"]),
    "se": float(pois.bse["treatment"]),
    "p_value": float(pois.pvalues["treatment"]),
    "ci_95": [float(pois.conf_int().loc["treatment", 0]), float(pois.conf_int().loc["treatment", 1])],
    "pct_change_point_est": float(100 * (np.exp(pois.params["treatment"]) - 1)),
    "n_units": int(pp["unit_id"].nunique()),
    "n_control_units": int(pp.loc[pp["treated_unit"] == 0, "unit_id"].nunique()),
}
jc.save({"log1p_twfe": log_payload, "ppml": ppml_payload}, "artifacts/log_outcome_did.json",
        caption="Proportional-scale checks: log(1+Y) TWFE and Poisson (PPML) with unit and month FE, clustered by CD.")
print(json.dumps({"log1p_twfe": log_payload, "ppml": ppml_payload}, indent=2))

# %% tags=["jc.step", "name=post_covid_did"]
import json
import re
from datetime import date
from pathlib import Path

import jellycell.api as jc
from factor_factory.engines.did import estimate as did_estimate
from nyc311.io import load_service_requests
from nyc311.temporal import build_complaint_panel
from nyc311.temporal._models import TreatmentEvent as Nyc311TE

date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(Path("data/cache").glob("*_rodent_*.csv")):
    if date_re.search(p.name):
        records.extend(load_service_requests(p))
records = [r for r in records if not str(r.community_district or "").startswith("Unspecified")]
events = json.loads(Path("data/rat_mitigation_events_2023.json").read_text())
TREATED = tuple(sorted({e["unit"] for e in events["events"]}))
rule = Nyc311TE(
    name="citywide_2024_post_covid",
    description="2024-11-12 citywide rule; 2022-01 onward.",
    treated_units=TREATED, treatment_date=date(2024, 11, 12), geography="community_district",
)
ds_pc = build_complaint_panel(
    [r for r in records if r.created_date >= date(2022, 1, 1)],
    geography="community_district", freq="ME", treatment_events=(rule,),
)
res = did_estimate(
    ds_pc.to_factor_factory_panel(), methods=("twfe", "cs", "sa", "bjs"),
    outcome="complaint_count", cluster="unit_id",
)
payload = {r.method: {
    "att": float(r.att), "se": float(r.se), "p_value": float(r.p_value),
    "ci_95": [float(r.ci_95[0]), float(r.ci_95[1])], "n": int(r.n),
} for r in res}
jc.save(payload, "artifacts/post_covid_did.json",
        caption="Sample restricted to 2022-01 onward (excludes the COVID lockdown period).")
for r in res:
    print(f"  {r.method:<6} att={r.att:+8.3f} se={r.se:6.3f} p={r.p_value:.4g}  N={r.n}")

# %% tags=["jc.step", "name=phase_in_guard_did"]
import json
import re
from datetime import date
from pathlib import Path

import jellycell.api as jc
from factor_factory.engines.did import estimate as did_estimate
from nyc311.io import load_service_requests
from nyc311.temporal import build_complaint_panel
from nyc311.temporal._models import TreatmentEvent as Nyc311TE

# DSNY extended containerization to larger buildings over 2025-26 and
# required the official NYC Bin for 1-9-unit buildings from June 2026.
# Truncate before 2025-06-01 so those later steps cannot drive the
# estimate.
date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(Path("data/cache").glob("*_rodent_*.csv")):
    if date_re.search(p.name):
        records.extend(load_service_requests(p))
records = [r for r in records if not str(r.community_district or "").startswith("Unspecified")]
events = json.loads(Path("data/rat_mitigation_events_2023.json").read_text())
TREATED = tuple(sorted({e["unit"] for e in events["events"]}))
rule = Nyc311TE(
    name="citywide_2024_phase_in_guard",
    description="2024-11-12 citywide rule; panel truncated before 2025-06-01.",
    treated_units=TREATED, treatment_date=date(2024, 11, 12), geography="community_district",
)
ds_guard = build_complaint_panel(
    [r for r in records if r.created_date < date(2025, 6, 1)],
    geography="community_district", freq="ME", treatment_events=(rule,),
)
res = did_estimate(
    ds_guard.to_factor_factory_panel(), methods=("twfe", "cs", "sa", "bjs"),
    outcome="complaint_count", cluster="unit_id",
)
payload = {r.method: {
    "att": float(r.att), "se": float(r.se), "p_value": float(r.p_value),
    "ci_95": [float(r.ci_95[0]), float(r.ci_95[1])], "n": int(r.n),
} for r in res}
jc.save(payload, "artifacts/phase_in_guard_did.json",
        caption="Phase-in guard: panel truncated before 2025-06-01.")
for r in res:
    print(f"  {r.method:<6} att={r.att:+8.3f} se={r.se:6.3f} p={r.p_value:.4g}  N={r.n}")

# %% tags=["jc.step", "name=seasonal_before_after"]
import json

import jellycell.api as jc
import pandas as pd

# Treated districts only, no control group. Mean complaints per treated
# CD per month in the post-rule window (2024-11 to 2026-06) against the
# same calendar months one year and two years earlier. The change from
# two years to one year earlier, before any residential rule, shows how
# much these numbers move without the rule.
panel = pd.read_parquet("artifacts/panel_long.parquet").reset_index()
events = json.loads(open("data/rat_mitigation_events_2023.json").read())
TREATED = sorted({e["unit"] for e in events["events"]})
panel["period"] = pd.to_datetime(panel["period"].astype(str))
t = panel.loc[panel["unit_id"].isin(TREATED)]
monthly = t.groupby("period")["complaint_count"].mean()


def window(start, end):
    s = monthly.loc[(monthly.index >= pd.Timestamp(start)) & (monthly.index <= pd.Timestamp(end))]
    return float(s.mean()), int(len(s))


post, n_post = window("2024-11-01", "2026-06-30")
yr24, _ = window("2022-11-01", "2024-06-30")  # same 20 calendar months, 24 months earlier
yr48, _ = window("2020-11-01", "2022-06-30")  # and 48 months earlier
out = {
    "post_window": "2024-11 to 2026-06",
    "mean_per_cd_month_post": round(post, 2),
    "mean_same_months_two_years_earlier": round(yr24, 2),
    "mean_same_months_four_years_earlier": round(yr48, 2),
    "change_post_vs_two_years_earlier_pct": round(100 * (post / yr24 - 1), 1),
    "change_two_vs_four_years_earlier_pct": round(100 * (yr24 / yr48 - 1), 1),
    "n_months": n_post,
    "annual_means": {
        str(k): round(float(v), 2)
        for k, v in t.groupby(t["period"].dt.year)["complaint_count"].mean().items()
    },
    "note": (
        "Treated districts only; no counterfactual. Post window 2024-11..2026-06 compared with the same "
        "20 calendar months 24 months earlier (2022-11..2024-06) and 48 months earlier (2020-11..2022-06)."
    ),
}
jc.save(out, "artifacts/seasonal_before_after.json",
        caption="Treated-only descriptive: post-rule months vs the same calendar months 2 and 4 years earlier.")
print(json.dumps(out, indent=2))

# %% [markdown]
# **Next:** `06_synthesis.py` — reconcile the above, emit the findings
# tearsheet, write the diagnostic checklist.
