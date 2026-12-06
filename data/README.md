# Data

## Cache (gitignored)

`data/cache/` holds per-borough NYC 311 Rodent-complaint CSVs fetched via
`nyc311.pipeline.bulk_fetch`. On first run, notebook `01_load_and_preprocess.py`
triggers the fetch (Jan 2020 – Jun 2026, five boroughs, ~10–15 min over the
network). The fetch runs as two windows per borough —
`2020-01-01`→`2024-12-31` and `2025-01-01`→`2026-06-30` — so the older
2020–2024 slices are reused across rebuilds. Each `.csv` ships with a
`.meta.json` sidecar recording row count, SHA-256 checksum, fetch timestamp,
and the filter parameters used.

`data/cache/` also holds the DOHMH rat-inspection cache
`dohmh_rat_positive_<start>_<end>.parquet` (e.g.
`dohmh_rat_positive_2020-01-01_2026-07-01.parquet`), fetched once by notebook
`14_dohmh_secondary_outcome.py` and re-read from disk thereafter. These parquet
files carry no `.meta.json` sidecar — their provenance lives in the notebook's
fetch step.

Subsequent runs short-circuit: the CSVs and parquet already on disk are re-read
and no network calls are made.

## Hand-curated

- `rat_mitigation_events_2023.json` — the treatment specification: one
  citywide cohort (`citywide_2024`), all 59 standard community
  districts on 2024-11-12, with a `sources` list linking the DSNY
  announcements and the adopted rule. Event fields: `unit` (community
  district), `event_date` (ISO-8601), `kind`, `cohort`, `description`.
  The filename keeps its original year for path stability.

## Sources

### 311 Rodent complaints (primary outcome)

NYC Open Data Socrata dataset `erm2-nwe9` (311 Service Requests from
2010 to Present), filtered to `complaint_type = "Rodent"`.

### DOHMH rat inspections (secondary outcome, §4.6)

NYC Open Data Socrata dataset `p937-wjvj` (DOHMH Rodent Inspection
results), filtered to the rat-positive outcomes
`result in ("Failed for Rat Activity", "Failed for Rat Activity and Other
Reason")`. Fetched by notebook `14_dohmh_secondary_outcome.py`. Initial
inspections are partly triggered by 311 complaints, so this outcome is
not independent of the primary one.

## Data terms

NYC 311 and DOHMH data are published by the City of New York on NYC
Open Data under its [Terms of Use](https://www.nyc.gov/home/terms-of-use.page).
