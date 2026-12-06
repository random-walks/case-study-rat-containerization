# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 12 — Before/after change by borough
#
# With one treatment date there is no cohort split to make. This
# notebook fits the same TWFE specification separately for each
# borough's treated districts against the shared 10 park/airport
# controls, and reports each estimate as a share of that borough's
# pre-period mean. Because the controls have almost no complaints, each
# borough estimate is close to that borough's own before/after change
# net of month effects. The estimates inherit every problem of the
# pooled design (§06 checklist) and should be read as descriptive.

# %% tags=["jc.step", "name=by_borough_twfe"]
import json
from pathlib import Path

import jellycell.api as jc
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

panel = pd.read_parquet("artifacts/panel_long.parquet").reset_index()
panel["borough"] = panel["unit_id"].str.rsplit(" ", n=1).str[0]
events = json.loads(Path("data/rat_mitigation_events_2023.json").read_text())
unit_to_date = {ev["unit"]: pd.Timestamp(ev["event_date"]) for ev in events["events"]}
panel["period"] = pd.to_datetime(panel["period"].astype(str))
panel["treatment_date"] = panel["unit_id"].map(unit_to_date)
panel["post"] = (panel["period"] >= panel["treatment_date"]).fillna(False).astype(int)
panel["treatment"] = panel["treatment_date"].notna().astype(int) * panel["post"]
panel["period_idx"] = (panel["period"].dt.year - 2020) * 12 + panel["period"].dt.month - 1
is_treated = panel["treatment_date"].notna()


def fit_borough(b: str) -> dict:
    sub = panel[(is_treated & (panel["borough"] == b)) | ~is_treated].copy()
    model = smf.ols("complaint_count ~ treatment + C(unit_id) + C(period_idx)", data=sub).fit(
        cov_type="cluster", cov_kwds={"groups": sub["unit_id"]}
    )
    coef, se, p = (float(model.params["treatment"]), float(model.bse["treatment"]),
                   float(model.pvalues["treatment"]))
    pre_mean = float(sub[sub["treatment_date"].notna() & (sub["post"] == 0)]["complaint_count"].mean())
    return {
        "borough": b.title(),
        "n_treated_units": int(sub.loc[sub["treatment_date"].notna(), "unit_id"].nunique()),
        "n_control_units": int(sub.loc[sub["treatment_date"].isna(), "unit_id"].nunique()),
        "n_observations": int(model.nobs),
        "att": coef, "se": se, "p_value": p,
        "ci_95_low": coef - 1.96 * se, "ci_95_high": coef + 1.96 * se,
        "pre_mean_treated": pre_mean,
        "att_pct_of_pre_mean": 100 * coef / pre_mean,
    }


by_borough = {}
for b in ["MANHATTAN", "BRONX", "BROOKLYN", "QUEENS", "STATEN ISLAND"]:
    r = fit_borough(b)
    by_borough[r["borough"]] = r
    print(f"{r['borough']:>14}: {r['att']:+6.2f} (SE {r['se']:.2f}) = {r['att_pct_of_pre_mean']:+.1f}% of pre-mean {r['pre_mean_treated']:.1f}")

jc.save(
    {"by_borough": by_borough,
     "note": "TWFE with SEs clustered by district; controls are the 10 park/airport districts. Descriptive."},
    "artifacts/heterogeneous_effects_by_borough.json",
    caption="TWFE by borough against the shared park/airport controls (descriptive).",
)

# %% tags=["jc.figure", "name=fig8_heterogeneity", "deps=by_borough_twfe"]
import json
from pathlib import Path

import jellycell.api as jc
import matplotlib.pyplot as plt

d = json.loads(open("artifacts/heterogeneous_effects_by_borough.json").read())["by_borough"]
names = list(d)
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, b in enumerate(names):
    r = d[b]
    ax.errorbar(i, r["att"], yerr=1.96 * r["se"], fmt="s", capsize=6, color="#333", markersize=7)
    ax.annotate(f"{r['att_pct_of_pre_mean']:+.0f}%", (i, r["ci_95_high"]), textcoords="offset points",
                xytext=(0, 6), ha="center", fontsize=9)
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, rotation=15)
ax.axhline(0, color="#999", linestyle=":", linewidth=1)
ax.set_ylabel("TWFE coefficient (complaints per district-month)")
ax.set_title("Figure 8. TWFE by borough, clustered 95% CI (label: % of pre-period mean)")
ax.grid(True, alpha=0.25, axis="y")
fig.tight_layout()
Path("artifacts/figures").mkdir(parents=True, exist_ok=True)
fig.savefig("artifacts/figures/figure-8-heterogeneity.png", dpi=150, bbox_inches="tight")
plt.close(fig)
jc.save(
    {"path": "artifacts/figures/figure-8-heterogeneity.png"},
    "artifacts/fig8_heterogeneity_meta.json",
    caption="Figure 8. TWFE coefficient by borough against the park/airport controls (descriptive).",
)

# %% [markdown]
# **Next:** `14_dohmh_secondary_outcome.py` — DOHMH rat inspections.
