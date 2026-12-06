# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 14 — DOHMH rat inspections as a second outcome
#
# 311 complaint counts mix rat abundance with residents' willingness to
# report (Legewie & Schaeffer, 2016; Kontokosta & Hong, 2021). The NYC
# Department of Health and Mental Hygiene (DOHMH) rat-inspection data
# (NYC Open Data `p937-wjvj`) record what an inspector found on site.
# The outcome here is the count of inspections that failed for rat
# activity, per community district and month, on the same grid and
# treatment date as the 311 panel.
#
# This is not an independent measure. Initial inspections are partly
# triggered by 311 complaints, and the count of failed inspections
# depends on how many inspections DOHMH carries out. Only rat-positive
# rows are fetched, so there is no denominator to turn counts into a
# failure rate. A fall in complaints can therefore produce a fall in
# failed inspections without any change in rats. The same
# single-cohort, near-zero-control design problems as the 311 panel
# apply.

# %% tags=["jc.step", "name=fetch_dohmh"]
import json
import time
from pathlib import Path

import jellycell.api as jc
import pandas as pd
import requests

# Cache the raw DOHMH fetch so subsequent runs hit disk, not the network.
# ~281k rat-positive rows at 50k/page is ~6 pages / ~35s on cold fetch.
CACHE_DIR = Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
START = "2020-01-01T00:00:00"
END = "2026-07-01T00:00:00"  # match the 311 panel window (2026-06 last month)
CACHE_PATH = CACHE_DIR / f"dohmh_rat_positive_{START[:10]}_{END[:10]}.parquet"

SOCRATA_URL = "https://data.cityofnewyork.us/resource/p937-wjvj.json"
# Rat-positive = both failure-for-rat-activity result values in p937-wjvj
# (verified against `$group=result` on the live endpoint; an earlier
# draft filtered on truncated strings and silently fetched zero rows).
WHERE = (
    f"inspection_date >= '{START}' AND inspection_date < '{END}' "
    "AND result in('Failed for Rat Activity', "
    "'Failed for Rat Activity and Other Reason')"
)
FIELDS = "inspection_date,borough,community_board,result,inspection_type"
PAGE_SIZE = 50000


def fetch_all_pages() -> pd.DataFrame:
    """Paginate the Socrata endpoint with $offset until we stop seeing new rows.

    Socrata allows up to 50k rows per page. We sort by `:id` (a stable
    row identifier; Socrata recommends it for deterministic paging) so
    offsets don't drift across pages.
    """
    all_rows: list[dict] = []
    offset = 0
    t0 = time.time()
    while True:
        r = requests.get(
            SOCRATA_URL,
            params={
                "$select": FIELDS,
                "$where": WHERE,
                "$order": ":id",
                "$limit": str(PAGE_SIZE),
                "$offset": str(offset),
            },
            timeout=120,
        )
        r.raise_for_status()
        page = r.json()
        if not page:
            break
        all_rows.extend(page)
        offset += PAGE_SIZE
        elapsed = time.time() - t0
        print(f"  fetched {len(all_rows):>7,} rows in {elapsed:.1f}s (offset={offset:,})")
        if len(page) < PAGE_SIZE:
            break
    return pd.DataFrame(all_rows)


if CACHE_PATH.exists():
    print(f"[cache hit] {CACHE_PATH}")
    raw = pd.read_parquet(CACHE_PATH)
else:
    print(f"[cache miss] fetching DOHMH rat-positive inspections {START[:10]}..{END[:10]}")
    raw = fetch_all_pages()
    raw.to_parquet(CACHE_PATH)
    print(f"  cached to {CACHE_PATH} ({len(raw):,} rows, {CACHE_PATH.stat().st_size / 1024:.0f} KB)")

raw["inspection_date"] = pd.to_datetime(raw["inspection_date"])
raw = raw.dropna(subset=["borough", "community_board"])

BOROUGH_MAP = {
    "Bronx": "BRONX",
    "Brooklyn": "BROOKLYN",
    "Manhattan": "MANHATTAN",
    "Queens": "QUEENS",
    "Staten Island": "STATEN ISLAND",
}
raw["borough_norm"] = raw["borough"].map(BOROUGH_MAP)
raw = raw.dropna(subset=["borough_norm"])
raw["cb_norm"] = raw["community_board"].astype(str).str.zfill(2)
raw["unit_id"] = raw["borough_norm"] + " " + raw["cb_norm"]
raw["period"] = raw["inspection_date"].dt.to_period("M").dt.to_timestamp()

# Inspection type by year: Initial inspections respond partly to 311
# complaints; Compliance inspections follow up earlier failures.
by_type_year = (
    raw.assign(year=raw["inspection_date"].dt.year)
    .groupby(["year", "inspection_type"]).size().unstack(fill_value=0)
)
jc.save(
    {str(y): {k: int(v) for k, v in row.items()} for y, row in by_type_year.iterrows()},
    "artifacts/dohmh_inspection_type_by_year.json",
    caption="Rat-positive DOHMH inspections by inspection type and year.",
)
print(by_type_year)

print(f"after borough normalization: {len(raw):,} rows")
print(f"distinct CDs: {raw['unit_id'].nunique()}")
print(f"period range: {raw['period'].min()} .. {raw['period'].max()}")

# CD × month count of rat-positive inspections
cell_counts = (
    raw.groupby(["unit_id", "period"])
    .size()
    .reset_index(name="rat_positive_inspections")
)
jc.save(
    cell_counts,
    "artifacts/dohmh_cd_month_counts.parquet",
    caption=(
        f"DOHMH rat-positive inspection counts aggregated to "
        f"community-district × month from dataset p937-wjvj, window "
        f"{START[:10]} through {END[:10]}. Rat-positive = result in "
        f"{{'Failed for Rat Activity', 'Failed for Rat Activity and Other Reason'}}. Source rows: "
        f"{len(raw):,}; non-empty CD-month cells: {len(cell_counts):,}."
    ),
)

# %% tags=["jc.step", "name=build_dohmh_panel", "deps=fetch_dohmh"]
import json

import jellycell.api as jc
import pandas as pd
from factor_factory.tidy import Panel, TreatmentEvent
from factor_factory.tidy.panel import PanelMetadata

nyc311_panel = Panel.from_parquet("artifacts/ff_panel.parquet")
units = sorted(nyc311_panel.unit_ids)
periods = sorted(nyc311_panel.periods)
cell_counts = pd.read_parquet("artifacts/dohmh_cd_month_counts.parquet")
cell_counts = cell_counts[cell_counts["unit_id"].isin(units)].copy()

# Same unit grid as the 311 panel; CD-months with no rat-positive
# inspection are zeros.
grid = pd.MultiIndex.from_product([units, periods], names=["unit_id", "period"]).to_frame(index=False)
panel_df = grid.merge(cell_counts, on=["unit_id", "period"], how="left")
panel_df["rat_positive_inspections"] = panel_df["rat_positive_inspections"].fillna(0).astype(int)

(event,) = nyc311_panel.treatment_events
events = (TreatmentEvent(name=event.name, treated_units=tuple(event.treated_units),
                         treatment_date=event.treatment_date, dimension="community_district"),)
panel_df = panel_df.set_index(["unit_id", "period"]).sort_index()
meta = PanelMetadata(outcome_cols=("rat_positive_inspections",), period_kind="timestamp", freq="MS",
                     dimension="community_district", treatment_events=events)
dohmh_panel = Panel(panel_df, meta, validate=False).attach_treatment_columns(events=events)
dohmh_panel.to_parquet("artifacts/dohmh_panel.parquet")

df = panel_df.reset_index()
treated = set(event.treated_units)
t0 = pd.Timestamp(event.treatment_date)
is_t = df["unit_id"].isin(treated)
summary = {
    "n_units": len(units),
    "n_periods": len(periods),
    "n_cells": len(df),
    "total_rat_positive_inspections": int(df["rat_positive_inspections"].sum()),
    "treatment_date": str(event.treatment_date),
    "n_treated_units": len(treated),
    "pre_mean_treated": float(df[is_t & (df["period"] < t0)]["rat_positive_inspections"].mean()),
    "pre_mean_never_treated": float(df[~is_t & (df["period"] < t0)]["rat_positive_inspections"].mean()),
    "outcome_col": "rat_positive_inspections",
}
jc.save(summary, "artifacts/dohmh_panel_summary.json",
        caption="DOHMH panel: rat-positive inspections per community district and month, same grid as the 311 panel.")
print(json.dumps(summary, indent=2))

# %% tags=["jc.step", "name=dohmh_did", "deps=build_dohmh_panel"]
import json

import jellycell.api as jc
import pandas as pd
from factor_factory.engines.did import estimate as did_estimate
from factor_factory.tidy import Panel

dohmh_panel = Panel.from_parquet("artifacts/dohmh_panel.parquet")
METHODS = ("twfe", "cs", "sa", "bjs")
results = did_estimate(dohmh_panel, methods=METHODS, outcome="rat_positive_inspections", cluster="unit_id")
did_d = {
    r.method: {"att": float(r.att), "se": float(r.se), "p_value": float(r.p_value),
               "ci_95_low": float(r.ci_95[0]), "ci_95_high": float(r.ci_95[1]), "n": int(r.n)}
    for r in results
}
summ = json.load(open("artifacts/dohmh_panel_summary.json"))
for m in METHODS:
    did_d[m]["pct_of_pre_mean_treated"] = 100 * did_d[m]["att"] / summ["pre_mean_treated"]

# Treated-only seasonal before/after, as for 311 in notebook 05.
df = dohmh_panel.df.reset_index()
df["period"] = pd.to_datetime(df["period"])
treated = set(dohmh_panel.treatment_events[0].treated_units)
mt = df[df["unit_id"].isin(treated)].groupby("period")["rat_positive_inspections"].mean()
post = mt[mt.index >= "2024-11-01"]
before2 = mt[(mt.index >= post.index.min() - pd.DateOffset(months=24)) & (mt.index <= post.index.max() - pd.DateOffset(months=24))]
seasonal = {
    "post_window": f"{post.index.min():%Y-%m} to {post.index.max():%Y-%m}",
    "mean_post": float(post.mean()),
    "mean_same_months_two_years_earlier": float(before2.mean()),
    "change_pct": float(100 * (post.mean() / before2.mean() - 1)),
    "annual_means_treated": {str(y): round(float(v), 2) for y, v in mt.groupby(mt.index.year).mean().items()},
}
payload = {
    "did_results_dohmh": did_d,
    "seasonal_before_after_treated": seasonal,
    "note": ("SEs clustered by district (factor-factory >= 1.1). Counts of rat-positive "
             "inspections depend on inspection volume and partly on 311 complaints; "
             "not an independent check."),
}
jc.save(payload, "artifacts/dohmh_did_results.json",
        caption="DOHMH rat-positive inspections: four DiD estimators and a treated-only before/after comparison.")
print(json.dumps(payload, indent=2))

# %% tags=["jc.figure", "name=fig10_dohmh", "deps=dohmh_did"]
import json
from pathlib import Path

import jellycell.api as jc
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from factor_factory.tidy import Panel

payload = json.loads(open("artifacts/dohmh_did_results.json").read())
types = json.loads(open("artifacts/dohmh_inspection_type_by_year.json").read())
dohmh_panel = Panel.from_parquet("artifacts/dohmh_panel.parquet")
treated = set(dohmh_panel.treatment_events[0].treated_units)
df = dohmh_panel.df.reset_index()
df["group"] = np.where(df["unit_id"].isin(treated), "treated", "never_treated")
pivot = df.groupby(["period", "group"])["rat_positive_inspections"].mean().unstack()

fig, (ax_path, ax_type) = plt.subplots(1, 2, figsize=(12, 4.2))
ax_path.plot(pivot.index, pivot["treated"], color="#0039A6", lw=2, label="Treated CDs (59)")
ax_path.plot(pivot.index, pivot["never_treated"], color="#FF6319", lw=2, label="Park/airport CDs (10)")
ax_path.axvline(pd.Timestamp("2024-11-12"), color="#666", linestyle=":", lw=1)
ax_path.set_ylabel("Rat-positive inspections per CD-month")
ax_path.set_title("Monthly mean, rat-positive DOHMH inspections")
ax_path.legend(loc="upper left", fontsize=9)
ax_path.grid(True, alpha=0.25)

years = sorted(types)
ini = [types[y].get("Initial", 0) for y in years]
comp = [types[y].get("Compliance", 0) for y in years]
ax_type.bar(years, ini, color="#0039A6", label="Initial")
ax_type.bar(years, comp, bottom=ini, color="#9fb3d9", label="Compliance")
ax_type.set_title("Rat-positive inspections by type and year (2026: Jan-Jun)")
ax_type.legend(fontsize=9)
ax_type.grid(True, alpha=0.25, axis="y")

fig.suptitle("Figure 10. DOHMH rat-positive inspections", fontsize=11)
fig.tight_layout()
Path("artifacts/figures").mkdir(parents=True, exist_ok=True)
fig.savefig("artifacts/figures/figure-10-dohmh-secondary.png", dpi=150, bbox_inches="tight")
plt.close(fig)
jc.save({"path": "artifacts/figures/figure-10-dohmh-secondary.png"}, "artifacts/fig10_dohmh_meta.json",
        caption=("Figure 10. Left: monthly mean rat-positive DOHMH inspections, treated vs park/airport "
                 "districts. Right: rat-positive inspections by type and year."))
