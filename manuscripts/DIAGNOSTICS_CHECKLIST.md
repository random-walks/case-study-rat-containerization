# Diagnostics checklist — case-study-rat-containerization

*December 2026 · v1.1.0. Auto-generated; statuses are computed from the artifacts.*

## Identification assumptions

| # | Check | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Parallel trends (flat event-study leads) | **Violated** | Joint *F* = 10.35, *p* &lt; .001. |
| 2 | No anticipation / no spurious effect at a placebo date | **Violated** | Placebo 2023-11-12: TWFE +6.01 (*p* 0.019), CS +13.13 (*p* &lt; .001), SA +13.13 (*p* &lt; .001), BJS +6.01 (*p* 0.019). |
| 3 | Comparable controls | **Violated** | Pre-period mean 53.6 (treated) vs 0.14 (park/airport controls). |
| 4 | Estimators agree on magnitude (within 20%) | **Fail** | TWFE -13.01, CS -0.41, SA -0.41, BJS -13.01. |
| 5 | Estimators agree on sign | **Pass** | Point estimates only; CS and SA are not distinguishable from zero. |
| 6 | Functional form (log1p TWFE vs Poisson PML) | **Fail** | log1p -25.1% (*p* &lt; .001); PPML +46.4% (*p* 0.451). |
| 7 | Clustered standard errors | **Pass** | All four estimators cluster by district (factor-factory 1.1.0); only 10 control clusters. |
| 8 | Residual heteroskedasticity (Breusch-Pagan) | **Violated** | *p* &lt; .001. |
| 9 | Residual normality (Shapiro-Wilk) | **Violated** | *p* &lt; .001; count data. |

## Robustness probes

| Probe | Status | Estimates |
| :--- | :--- | :--- |
| Post-COVID sample (2022-01 onward) | **Mixed** | TWFE -17.83 (*p* &lt; .001), CS -0.41 (*p* 0.835), SA -0.41 (*p* 0.835), BJS -17.83 (*p* &lt; .001). |
| Phase-in guard (window ends before 2025-06) | **Mixed** | TWFE -10.28 (*p* &lt; .001), CS +2.32 (*p* 0.067), SA +2.32 (*p* 0.067), BJS -10.28 (*p* &lt; .001). |

## Reading

4 of the 4 core identification checks fail. The design does not support a causal estimate of the rule's effect on rodent complaints; the estimates above describe the data, not the policy.
