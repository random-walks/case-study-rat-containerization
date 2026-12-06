# 11 — Sensitivity bounds in the style of Rambachan and Roth (2023)

> **Tearsheet** for [`notebooks/11_honestdid_sensitivity.py`](../../notebooks/11_honestdid_sensitivity.py) · [HTML report](../../site/11_honestdid_sensitivity.html) · last run `2026-12-06T10:19:46+00:00`

The event-study pre-trend test rejects (§04). Rambachan and Roth
(2023) bound the post-period effect when post-treatment deviations
from parallel trends are limited relative to pre-period deviations.
This notebook is a simplified version, not the `HonestDiD` package:

1. **Relative magnitudes, RM(M̄)**: the post-period deviation is at
   most M̄ times the largest pre-period event-study coefficient. The
   band is the pooled post-period coefficient plus or minus that.
2. **Linear trend, LT(M̄)**: fit a line to the pre-period
   coefficients, extrapolate it, subtract the extrapolated bias, and
   allow M̄ times the largest pre-period residual on top.

Both bands ignore sampling uncertainty, so they are identified sets
under each restriction, not confidence intervals. The breakdown value
is the M̄ at which the band first reaches zero, computed exactly.

A caveat specific to this panel: the 10 controls have almost no
complaints, so the event-study coefficients are close to the treated
districts' own month-by-month deviations from November 2024 (event time −1;
December 2024 is the first month coded as treated). The
pre-period "trend" is largely the seasonal cycle of rodent complaints,
and a straight line through it is not a credible counterfactual.

**Simplified Rambachan-Roth-style bounds: exact RM breakdown M̄ = 0.40; LT breakdown M̄ = 1.62.**

| field | value |
| --- | --- |
| `inputs.n_pre_coefs` | `23` |
| `inputs.n_post_coefs` | `19` |
| `inputs.pre_coef_max_abs` | `25.98` |
| `inputs.pre_coef_mean` | `7.249` |
| `inputs.post_coef_mean` | `-10.44` |
| `relative_magnitudes_sweep` | `[{'Mbar': 0.0, 'D_pre': 25.98140301318282, 'tau_hat': -10.437419466745864, 'lower': -10.437419466745864, 'upper': -10.437419466745864, 'half_width': 0.0, 'includes_zero': False}, {'Mbar': 0.5, 'D_pre': 25.98140301318282, 'tau_hat': -10.437419466745864, 'lower': -23.428120973337272, 'upper': 2.5532820398455467, 'half_width': 12.99070150659141, 'includes_zero': True}, {'Mbar': 1.0, 'D_pre': 25.98140301318282, 'tau_hat': -10.437419466745864, 'lower': -36.418822479928686, 'upper': 15.543983546436957, 'half_width': 25.98140301318282, 'includes_zero': True}, {'Mbar': 1.5, 'D_pre': 25.98140301318282, 'tau_hat': -10.437419466745864, 'lower': -49.4095239865201, 'upper': 28.53468505302837, 'half_width': 38.972104519774234, 'includes_zero': True}, {'Mbar': 2.0, 'D_pre': 25.98140301318282, 'tau_hat': -10.437419466745864, 'lower': -62.400225493111506, 'upper': 41.525386559619776, 'half_width': 51.96280602636564, 'includes_zero': True}]` |
| `linear_trend_sweep` | `[{'Mbar': 0.0, 'pre_trend_slope_per_month': 0.6752629463388548, 'pre_trend_intercept': 16.027102081984335, 'max_abs_pre_residual': 20.083245126281305, 'bias_linear_extrapolation': 22.10446859903403, 'tau_hat_uncorrected': -10.437419466745864, 'tau_adj_linear': -32.541888065779894, 'lower': -32.541888065779894, 'upper': -32.541888065779894, 'half_width': 0.0, 'includes_zero': False}, {'Mbar': 0.5, 'pre_trend_slope_per_month': 0.6752629463388548, 'pre_trend_intercept': 16.027102081984335, 'max_abs_pre_residual': 20.083245126281305, 'bias_linear_extrapolation': 22.10446859903403, 'tau_hat_uncorrected': -10.437419466745864, 'tau_adj_linear': -32.541888065779894, 'lower': -42.58351062892055, 'upper': -22.50026550263924, 'half_width': 10.041622563140653, 'includes_zero': False}, {'Mbar': 1.0, 'pre_trend_slope_per_month': 0.6752629463388548, 'pre_trend_intercept': 16.027102081984335, 'max_abs_pre_residual': 20.083245126281305, 'bias_linear_extrapolation': 22.10446859903403, 'tau_hat_uncorrected': -10.437419466745864, 'tau_adj_linear': -32.541888065779894, 'lower': -52.6251331920612, 'upper': -12.458642939498588, 'half_width': 20.083245126281305, 'includes_zero': False}, {'Mbar': 1.5, 'pre_trend_slope_per_month': 0.6752629463388548, 'pre_trend_intercept': 16.027102081984335, 'max_abs_pre_residual': 20.083245126281305, 'bias_linear_extrapolation': 22.10446859903403, 'tau_hat_uncorrected': -10.437419466745864, 'tau_adj_linear': -32.541888065779894, 'lower': -62.66675575520185, 'upper': -2.417020376357936, 'half_width': 30.124867689421958, 'includes_zero': False}, {'Mbar': 2.0, 'pre_trend_slope_per_month': 0.6752629463388548, 'pre_trend_intercept': 16.027102081984335, 'max_abs_pre_residual': 20.083245126281305, 'bias_linear_extrapolation': 22.10446859903403, 'tau_hat_uncorrected': -10.437419466745864, 'tau_adj_linear': -32.541888065779894, 'lower': -72.70837831834251, 'upper': 7.624602186782717, 'half_width': 40.16649025256261, 'includes_zero': True}]` |
| `breakdown_Mbar_RM` | `0.5` |
| `breakdown_Mbar_LT` | `2` |
| `breakdown_exact_RM` | `0.4017` |
| `breakdown_exact_LT` | `1.62` |
| `interpretation` | RM: the band around the pooled post-period coefficient (-10.44) reaches zero … |


![fig7_honestdid](../../artifacts/figures/figure-7-honestdid.png)

**Figure 7. Simplified Rambachan-Roth bounds on the pooled post-period coefficient. Left: relative magnitudes RM(M̄). Right: linear-trend extrapolation LT(M̄). Bands exclude sampling uncertainty.**

| field | value |
| --- | --- |
| `path` | artifacts/figures/figure-7-honestdid.png |


**Next:** `12_heterogeneous_effects.py` — TWFE estimate by borough.

---

*Auto-generated by `jellycell export tearsheet notebooks/11_honestdid_sensitivity.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
