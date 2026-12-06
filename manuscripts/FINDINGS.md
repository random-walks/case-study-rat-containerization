# Findings — case-study-rat-containerization

*December 2026 · v1.1.0*

Auto-generated from `artifacts/reconciled_findings.json`; edits are overwritten on the next run. See `MANUSCRIPT.md` for the narrative.

## Bottom line

Rodent complaints in the 59 treated community districts averaged 40.4 per district per month over 2024-11 to 2026-06, against 56.4 in the same calendar months two years earlier (-28.5%). This is a before/after comparison with no counterfactual. The difference-in-differences design cannot attribute the change to the containerization rule: every standard district was treated on the same date, the only controls are 10 park and airport districts with about 0.14 complaints a month, pre-trends are rejected, the placebo date shows an effect, and the four estimators disagree on magnitude.

## Panel

- Community districts: 69 (59 treated, 10 never treated).
- Period: 2020-01 to 2026-06, monthly (78 periods, 5,382 district-months).
- Rodent complaints in window: 231,241 (1,206 records without a district dropped).
- Treatment date: 2024-11-12 for all treated districts.
- Never treated: BRONX 26, BRONX 27, BRONX 28, BROOKLYN 55, MANHATTAN 64, QUEENS 81, QUEENS 82, QUEENS 83, QUEENS 84, STATEN ISLAND 95.

## Difference-in-differences estimates

| Estimator | ATT | SE | *p* |
| :--- | ---: | ---: | ---: |
| TWFE | -13.01 | 1.45 | &lt; .001 |
| CS | -0.41 | 1.96 | 0.833 |
| SA | -0.41 | 1.96 | 0.833 |
| BJS | -13.01 | 1.46 | &lt; .001 |

Standard errors are clustered by community district for all four estimators (factor-factory 1.1.0); with 10 control clusters they may still be optimistic. TWFE and BJS compare post-period levels with the whole pre-period; CS and SA compare each post-period month with November 2024 alone (the last month coded untreated; December 2024 is the first treated month). With one cohort and near-zero controls, that choice of baseline is what drives the gap between -13.01 and -0.41.

## Robustness

Placebo treatment date 2023-11-12 (one year early, post-period truncated):

| Estimator | ATT | SE | *p* |
| :--- | ---: | ---: | ---: |
| TWFE | +6.01 | 2.57 | 0.019 |
| CS | +13.13 | 2.26 | &lt; .001 |
| SA | +13.13 | 2.26 | &lt; .001 |
| BJS | +6.01 | 2.57 | 0.019 |

Post-COVID sample (2022-01 onward):

| Estimator | ATT | SE | *p* |
| :--- | ---: | ---: | ---: |
| TWFE | -17.83 | 1.93 | &lt; .001 |
| CS | -0.41 | 1.96 | 0.835 |
| SA | -0.41 | 1.96 | 0.835 |
| BJS | -17.83 | 1.93 | &lt; .001 |

Phase-in guard (window ends before 2025-06):

| Estimator | ATT | SE | *p* |
| :--- | ---: | ---: | ---: |
| TWFE | -10.28 | 1.91 | &lt; .001 |
| CS | +2.32 | 1.27 | 0.067 |
| SA | +2.32 | 1.27 | 0.067 |
| BJS | -10.28 | 1.91 | &lt; .001 |

Functional form:

| Specification | Coefficient | Implied change | *p* |
| :--- | ---: | ---: | ---: |
| TWFE on log(1 + complaints) | -0.289 | -25.1% | &lt; .001 |
| Poisson PML, CD and month FE | +0.381 | +46.4% | 0.451 |

## Diagnostics

| Diagnostic | Value |
| :--- | :--- |
| Event-study pre-trend joint *F* | *F*(23, 68) = 10.35, *p* &lt; .001 |
| Breusch-Pagan | *p* &lt; .001 (heteroskedastic) |
| Shapiro-Wilk (sampled residuals) | *p* &lt; .001 (non_normal) |
| TWFE *R*² | 0.791 |
| Pre-period mean, treated vs control | 53.6 vs 0.14 |

---
Author: [Blaise Albis-Burdige](https://blaiseab.com). Stable overrides `generated_at="stable"`, `hostname="showcase-runner"`.
