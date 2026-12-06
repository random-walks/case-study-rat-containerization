**Table 1. Descriptive statistics, 2020-01 to 2026-06.**

| Variable | Treated (59) | Never treated (10) | Total |
| --- | --- | --- | --- |
| Community districts | 59 | 10 | 69 |
| Months in window | 78 | 78 | 78 |
| District-months | 4,602 | 780 | 5,382 |
| Pre-period mean complaints per district-month | 53.6 | 0.14 | — |
| Rodent complaints in window | — | — | 231,241 |

**Table 2. Four DiD estimators, treatment date 2024-11-12 (complaints per district per month; SEs clustered by district).**

| Estimator | ATT | SE | p | Baseline |
| --- | --- | --- | --- | --- |
| TWFE | -13.01 | 1.45 | <.001 | whole pre-period |
| CS | -0.41 | 1.96 | 0.833 | period before treatment |
| SA | -0.41 | 1.96 | 0.833 | period before treatment |
| BJS | -13.01 | 1.46 | <.001 | whole pre-period |

**Table 3a. Robustness: ATT by estimator (* p < .05).**

| Check | TWFE | CS | SA | BJS |
| --- | --- | --- | --- | --- |
| Placebo date 2023-11-12 | +6.01* | +13.13* | +13.13* | +6.01* |
| Post-COVID sample (2022-01 on) | -17.83* | -0.41 | -0.41 | -17.83* |
| Window ends before 2025-06 | -10.28* | +2.32 | +2.32 | -10.28* |

**Table 3b. Functional form.**

| Specification | Coefficient | Implied change | p |
| --- | --- | --- | --- |
| TWFE on log(1 + complaints) | -0.289 | -25.1% | <.001 |
| Poisson PML, district and month FE | +0.381 | +46.4% | 0.451 |

**Table 4. Diagnostics.**

| Diagnostic | Value | p |
| --- | --- | --- |
| Event-study pre-trend joint F | F(23, 68) = 10.35 | <.001 |
| Placebo estimators with p < .05 | 4 of 4 | — |
| Breusch-Pagan | heteroskedastic | <.001 |
| TWFE R² | 0.791 | — |
| BH survivors (placebos excluded) | 7 of 15 | q < .05 |
