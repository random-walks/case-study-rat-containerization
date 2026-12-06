# case-study-rat-containerization

An evaluation of NYC's residential trash-container rule (DSNY,
effective 2024-11-12) using NYC 311 rodent complaints and four
difference-in-differences estimators (TWFE, Callaway-Sant'Anna,
Sun-Abraham, Borusyak-Jaravel-Spiess).

**Research question**: did the rule reduce rodent complaints in the
59 community districts it covered?

**Answer**: the data cannot say. Complaints in those districts fell
28.5% from November 2024 to June 2026 compared with the same months
two years earlier. But the rule was citywide, so the only untreated
units are 10 park and airport districts with almost no complaints.
Against them the estimates range from −13.0 (TWFE, BJS) to −0.4
(CS, SA) complaints per district-month depending only on the choice of
baseline; event-study leads reject parallel trends
(*F*(23, 68) = 10.35); all four estimators find a significant effect
at a placebo date a year early; and a Poisson model gives the opposite
sign. Rat-positive DOHMH inspections fell 24% on the same comparison
but are partly complaint-driven. Full discussion:
`manuscripts/MANUSCRIPT.md`.

An earlier version reported a staggered design with a 2023
"lower-Manhattan pilot" cohort. No such rule exists; the treatment
dates, sources and correction are documented in
`data/rat_mitigation_events_2023.json` and
`manuscripts/APPENDIX_B_data.md`.

> Standalone repo since 2026-07 — extracted with full history from
> `blaise-website` `packages/python-showcase/`. The published post at
> <https://blaiseoss.com/posts/rat-containerization> is generated from
> `manuscripts/MANUSCRIPT.md` by the blaise-dev-workspace sync
> (`scripts/sync-case-study.sh rat`); never edit the MDX directly.

## Run

From the repo root (Python 3.12 + [uv](https://docs.astral.sh/uv/)):

```bash
uv sync                    # resolve + install into .venv
for nb in notebooks/[0-9]*.py; do uv run jellycell run "$nb"; done
uv run jellycell render    # → site/index.html
uv run jellycell lint
uv run jellycell view      # live catalogue @ :5180
```

First run fetches the Socrata CSVs into `data/cache/` (gitignored,
~10–15 min on a cold cache; needs network). Subsequent runs hit the
local cache.

## Structure

```
case-study-rat-containerization/
├── jellycell.toml
├── notebooks/
│   ├── 01_load_and_preprocess.py       ← nyc311 bulk_fetch + Panel
│   ├── 02_balance_and_pretrends.py
│   ├── 03_main_effects.py              ← four DiD estimators
│   ├── 04_diagnostics.py               ← event study + residuals
│   ├── 05_robustness.py                ← placebo, samples, log/PPML, seasonal before/after
│   ├── 06_synthesis.py                 ← emits FINDINGS + DIAGNOSTICS_CHECKLIST
│   ├── 07_spatial.py                   ← Moran's I + LISA on the before/after change
│   ├── 08_extended_robustness.py       ← Benjamini-Hochberg
│   ├── 09_paper_figures.py             ← figure index
│   ├── 10_paper_tables.py              ← tables T1-T4
│   ├── 11_honestdid_sensitivity.py     ← simplified Rambachan-Roth bounds
│   ├── 12_heterogeneous_effects.py     ← TWFE by borough
│   └── 14_dohmh_secondary_outcome.py   ← DOHMH rat inspections
├── data/
│   ├── README.md
│   ├── cache/                          ← gitignored; built on first run
│   └── rat_mitigation_events_2023.json ← treatment dates + DSNY sources
├── artifacts/                          ← committed JSON + PNG + parquet
├── manuscripts/
│   ├── MANUSCRIPT.md                   ← hand-authored paper
│   ├── METHODOLOGY.md                  ← hand-authored
│   ├── APPENDIX_A_methods.md           ← hand-authored
│   ├── APPENDIX_B_data.md              ← hand-authored
│   ├── APPENDIX_C_honestdid.md         ← hand-authored
│   ├── AUDIT.md                        ← hand-authored working notes
│   ├── FINDINGS.md                     ← generated
│   ├── DIAGNOSTICS_CHECKLIST.md        ← generated
│   └── tearsheets/                     ← generated per notebook
└── site/                               ← gitignored HTML render
```

Notebook 13 (synthetic control on the withdrawn pilot cohort) was
removed; the numbering is kept so tearsheet paths stay stable.

## Data source

NYC Open Data dataset `erm2-nwe9` (311 Service Requests), complaint
type "Rodent", January 2020 to June 2026: 232,447 records, 231,241
after dropping "Unspecified" districts, aggregated to 69 community
districts × 78 months. Notebook 14 adds DOHMH rat inspections from
dataset `p937-wjvj`. See `data/README.md` for terms.

## Treatment source

`data/rat_mitigation_events_2023.json`: all 59 standard community
districts on 2024-11-12, with links to the DSNY announcements and the
adopted rule. The 10 park and airport districts are never treated.

## Stack

- `nyc311` >= 1.0.4 — fetch, panel builder, factor-factory adapter
- `factor-factory` >= 1.1.0 — DiD engines with clustered SEs
- `jellycell` 1.4 — notebook cache, tearsheets, HTML catalogue
- `statsmodels` — event study, PPML, diagnostics
- `scipy` — tests and multiple-comparison corrections
