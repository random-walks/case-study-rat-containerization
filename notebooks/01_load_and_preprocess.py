# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 01 — Load and preprocess
#
# Fetches (or re-reads from cache) NYC 311 **Rodent** complaints for the
# 2020-01-01 → END window (see START/END below), aggregates them into a balanced
# community-district × month panel, and emits a
# `factor_factory.tidy.Panel` ready for staggered DiD estimation.
#
# **Treatment**: DSNY's residential containerization rule (buildings
# with 1-9 units must use lidded bins) took effect citywide on
# 2024-11-12, so all 59 standard community districts are treated on the
# same date. Sources are listed in `data/rat_mitigation_events_2023.json`.
# An earlier version of this study treated MN 01-09 as a 2023-07-01
# "lower-Manhattan pilot"; no such DSNY rule exists, and the 2023-24
# commercial rules were citywide too. The design is therefore a single
# cohort, not a staggered rollout.
#
# **Controls**: the 10 high-number joint-interest districts (parks,
# airports; district number >= 20) are the only never-treated units.
# The five "Unspecified <BOROUGH>" codes are dropped: they collect
# complaints from treated neighbourhoods that failed to geocode, so they
# are not untreated. The control group is small, near-zero in level and
# unlike the treated districts, which is the main weakness of the design.
#
# First-run fetch is ~15 minutes; subsequent runs hit the local CSV
# cache under `data/cache/`. See `data/README.md` for provenance.

# %% tags=["jc.load", "name=rodent_records"]
import json
import re
from datetime import date
from pathlib import Path

import jellycell.api as jc
from nyc311.io import load_service_requests
from nyc311.pipeline import bulk_fetch

CACHE_DIR = Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
START = "2020-01-01"
END = "2026-06-30"  # last complete month at the 2026-07 rebuild

# Fetch on first run; deterministic filenames so subsequent runs skip.
# We pull in two slices so older 2020-2024 cache files can be reused:
# slice 1 = pre-rollout baseline (2020-01 → 2024-12)
# slice 2 = 2024 citywide rollout post-period (2025-01 → END)
print(f"bulk_fetch(Rodent, {START} → 2024-12-31) to {CACHE_DIR}...")
paths_2020 = bulk_fetch(
    complaint_types=("Rodent",),
    start_date="2020-01-01",
    end_date="2024-12-31",
    cache_dir=CACHE_DIR,
)
print(f"  {len(paths_2020)} borough files for 2020-2024 slice")

print(f"bulk_fetch(Rodent, 2025-01-01 → {END}) to {CACHE_DIR}...")
paths_2025 = bulk_fetch(
    complaint_types=("Rodent",),
    start_date="2025-01-01",
    end_date=END,
    cache_dir=CACHE_DIR,
)
print(f"  {len(paths_2025)} borough files for 2025-2026 slice")

# Load all cached Rodent CSVs — both slices, any window.
date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(CACHE_DIR.glob("*_rodent_*.csv")):
    m = date_re.search(p.name)
    if not m:
        continue
    records.extend(load_service_requests(p))
print(f"  {len(records):,} rodent complaint records loaded (all slices)")

summary = {
    "window_start": START,
    "window_end": END,
    "n_records": len(records),
    "n_borough_files": len(paths_2020) + len(paths_2025),
    "slices": ["2020-01-01..2024-12-31", "2025-01-01.." + END],
}
jc.save(
    summary,
    "artifacts/record_summary.json",
    caption=f"Loaded {len(records):,} NYC 311 Rodent records, {START} → {END}",
)

# %% tags=["jc.step", "name=panel", "deps=rodent_records"]
import json
from datetime import date
from pathlib import Path

import jellycell.api as jc
from nyc311.io import load_service_requests
from nyc311.temporal import TreatmentEvent, build_complaint_panel

# Reload records (cell cache independence — #10 workaround).
import re

date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(Path("data/cache").glob("*_rodent_*.csv")):
    if date_re.search(p.name):
        records.extend(load_service_requests(p))

# Drop "Unspecified <BOROUGH>" codes: geocoding failures from treated
# neighbourhoods, not untreated units.
n_before = len(records)
records = [r for r in records if not str(r.community_district or "").startswith("Unspecified")]
n_dropped_unspecified = n_before - len(records)

# Hand-curated treatment event file: one citywide cohort.
events_path = Path("data/rat_mitigation_events_2023.json")
event_spec = json.loads(events_path.read_text())
treated_units = tuple(sorted(ev["unit"] for ev in event_spec["events"]))
ROLLOUT_DATE = date(2024, 11, 12)
assert {ev["event_date"] for ev in event_spec["events"]} == {ROLLOUT_DATE.isoformat()}

rollout_event = TreatmentEvent(
    name="nyc_containerization_citywide_2024",
    description="Citywide residential 1-9-unit containerization rule, effective 2024-11-12.",
    treated_units=treated_units,
    treatment_date=ROLLOUT_DATE,
    geography="community_district",
)

panel_ds = build_complaint_panel(
    records,
    geography="community_district",
    freq="ME",
    treatment_events=(rollout_event,),
)

# Persist as parquet so downstream notebooks can skip the build.
df = panel_ds.to_dataframe()
Path("artifacts").mkdir(exist_ok=True)
df.to_parquet("artifacts/panel_long.parquet")

never_treated_units = sorted(set(panel_ds.unit_ids) - set(treated_units))

summary = {
    "geography": "community_district",
    "frequency": "ME",
    "n_units": len(panel_ds.unit_ids),
    "n_periods": len(panel_ds.periods),
    "n_observations": len(df),
    "total_complaints": int(df["complaint_count"].sum()),
    "n_records_dropped_unspecified": int(n_dropped_unspecified),
    "treated": {
        "treatment_date": ROLLOUT_DATE.isoformat(),
        "n_units": len(treated_units),
        "units": list(treated_units),
    },
    "never_treated": {
        "n_units": len(never_treated_units),
        "units": never_treated_units,
    },
    "window_start": (
        df.index.get_level_values("period").min().isoformat()
        if hasattr(df.index.get_level_values("period").min(), "isoformat")
        else str(df.index.get_level_values("period").min())
    ),
    "window_end": (
        df.index.get_level_values("period").max().isoformat()
        if hasattr(df.index.get_level_values("period").max(), "isoformat")
        else str(df.index.get_level_values("period").max())
    ),
}
jc.save(
    summary,
    "artifacts/panel_summary.json",
    caption=(
        f"Balanced panel: {summary['n_units']} districts × "
        f"{summary['n_periods']} months; {len(treated_units)} treated on "
        f"{ROLLOUT_DATE.isoformat()}, {len(never_treated_units)} never-treated controls."
    ),
)
print(summary)

# %% tags=["jc.step", "name=ff_panel", "deps=panel"]
import json
from datetime import date
from pathlib import Path

import jellycell.api as jc
from nyc311.io import load_service_requests
from nyc311.temporal import TreatmentEvent, build_complaint_panel

import re

date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(Path("data/cache").glob("*_rodent_*.csv")):
    if date_re.search(p.name):
        records.extend(load_service_requests(p))

records = [r for r in records if not str(r.community_district or "").startswith("Unspecified")]

event_spec = json.loads(Path("data/rat_mitigation_events_2023.json").read_text())
treated_units = tuple(sorted(ev["unit"] for ev in event_spec["events"]))
rollout_event = TreatmentEvent(
    name="nyc_containerization_citywide_2024",
    description="Citywide residential 1-9-unit containerization rule, effective 2024-11-12.",
    treated_units=treated_units,
    treatment_date=date(2024, 11, 12),
    geography="community_district",
)
panel_ds = build_complaint_panel(
    records,
    geography="community_district",
    freq="ME",
    treatment_events=(rollout_event,),
)

# Convert nyc311 PanelDataset → factor_factory.tidy.Panel for engine use.
ff_panel = panel_ds.to_factor_factory_panel()
ff_panel.to_parquet("artifacts/ff_panel.parquet")
print("factor_factory Panel:")
print(f"  dimension     = {ff_panel.dimension}")
print(f"  geography     = {ff_panel.geography}")
print(f"  freq          = {ff_panel.freq}")
print(f"  n_units       = {len(ff_panel.unit_ids)}")
print(f"  n_periods     = {len(ff_panel.periods)}")
print(f"  outcome_col   = {ff_panel.outcome_col}")
print(f"  n_events      = {len(ff_panel.treatment_events)}")
for ev in ff_panel.treatment_events:
    print(f"    · {ev.name} @ {ev.treatment_date} ({len(ev.treated_units)} units)")

jc.save(
    {
        "dimension": ff_panel.dimension,
        "geography": ff_panel.geography,
        "freq": str(ff_panel.freq),
        "n_units": len(ff_panel.unit_ids),
        "n_periods": len(ff_panel.periods),
        "outcome_col": ff_panel.outcome_col,
        "treatment_events": [
            {
                "name": e.name,
                "date": e.treatment_date.isoformat() if e.treatment_date else None,
                "n_treated": len(e.treated_units),
            }
            for e in ff_panel.treatment_events
        ],
    },
    "artifacts/ff_panel_summary.json",
    caption="factor_factory.tidy.Panel, single citywide cohort — input to the DiD in notebook 03",
)

# %% [markdown]
# **Next:** `02_balance_and_pretrends.py` — covariate balance + the
# parallel-trends visual.
