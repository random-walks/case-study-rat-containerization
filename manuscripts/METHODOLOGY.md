# Methodology

Pipeline and identification notes for `MANUSCRIPT.md`. Numbers come
from `artifacts/`; see the generated `FINDINGS.md` for the current
values.

## 1. Data pipeline

### 1.1 Sources

- NYC 311 complaints with complaint type "Rodent" (NYC Open Data
  `erm2-nwe9`), January 2020 to June 2026, fetched by
  `nyc311.pipeline.bulk_fetch` as two windows per borough.
- DOHMH rat inspections that failed for rat activity (`p937-wjvj`),
  fetched by notebook 14.

### 1.2 Panel

`nyc311.build_complaint_panel` aggregates complaints to community
district × month (69 districts × 78 months = 5,382 cells; empty cells
are zero) and converts to a `factor_factory.tidy.Panel`. Records
tagged only "Unspecified" are dropped.

### 1.3 Treatment

One `TreatmentEvent`: the 59 standard community districts on
2024-11-12 (the DSNY residential container rule). December 2024 is the
first month coded as treated. The 10 park and airport districts are
never treated. Sources are listed in
`data/rat_mitigation_events_2023.json` and Appendix B.

## 2. Estimation

### 2.1 Difference-in-differences

`factor_factory.engines.did.estimate` with `methods=("twfe", "cs",
"sa", "bjs")` and `cluster="unit_id"`. From factor-factory 1.1.0 all
four estimators cluster by district (earlier releases clustered only
TWFE). TWFE and BJS compare post-period levels with the whole
pre-period; CS and SA compare each post-period month with November
2024. See Appendix A.

### 2.2 Event study

TWFE with 23 lead and 19 lag indicators (reference: event time −1,
November 2024), SEs clustered by district, and a joint *F*-test on the
leads (notebook 04).

### 2.3 Checks

Notebook 05: placebo date 2023-11-12 (post-rule data dropped);
post-COVID sample (2022 onward); window ending before 2025-06;
TWFE on log(1 + complaints); Poisson pseudo-maximum likelihood with
district and month effects (statsmodels GLM, SEs clustered by
district); and a treated-only comparison of November 2024 to June 2026
with the same calendar months two and four years earlier.

Notebook 11: simplified Rambachan-Roth bounds (Appendix C).
Notebook 12: TWFE by borough. Notebook 07: Moran's *I* and LISA on the
per-district before/after change (59 districts, inverse-distance
weights within 10 km, 9,999 permutations, Benjamini-Hochberg across
the local tests). Notebook 08: Benjamini-Hochberg across the 15
effect tests, placebos excluded.

## 3. What was removed and why

- **Two-cohort staggered design, per-cohort estimates, synthetic
  control.** Built on a 2023 "pilot" cohort that did not exist
  (Appendix B).
- **Cross-sectional RDD** on pre-period complaint rates. There is no
  policy-assigned running variable, so it identified nothing.
- **Manhattan-only check.** With one citywide date it has no
  untreated Manhattan districts beyond the park areas.
- **Minimum detectable effect and power curve.** Power is not
  informative when the identifying assumption fails.

## 4. Conventions

*p*-values are two-sided; confidence intervals are 95% normal-theory.
Effects are in complaints per district per month. Generated files
(`FINDINGS.md`, `DIAGNOSTICS_CHECKLIST.md`, tearsheets, `artifacts/`)
regenerate byte-identically from the notebooks under the stable
overrides in notebook 06.
