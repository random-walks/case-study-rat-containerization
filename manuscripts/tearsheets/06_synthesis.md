# 06 — Synthesis and findings tearsheet

> **Tearsheet** for [`notebooks/06_synthesis.py`](../../notebooks/06_synthesis.py) · [HTML report](../../site/06_synthesis.html) · last run `2026-12-06T05:33:35+00:00`

Collates the numbers from §03–§05 into `FINDINGS.md` and
`DIAGNOSTICS_CHECKLIST.md`. Every status in the checklist is computed
from the artifacts, so the text cannot drift from the numbers.

Design: one treatment date (2024-11-12, the citywide DSNY commercial
containerization rule) for all 59 standard community districts, with
10 park/airport districts as the only controls. The four estimators
are reported side by side; none is singled out as a headline, because
they disagree by a factor of about 30 and the identifying assumption
fails (see the checklist).

**Reconciled findings payload — input to FINDINGS.md and the checklist.**

| field | value |
| --- | --- |
| `meta.project` | case-study-rat-containerization |
| `meta.generated_at` | stable |
| `meta.hostname` | showcase-runner |
| `meta.author` | Blaise Albis-Burdige |
| `meta.author_url` | https://blaiseab.com |
| `meta.month_year` | December 2026 |
| `meta.version` | 1.1.0 |
| `meta.factor_factory_version` | 1.1.0 |
| `panel.n_units` | `69` |
| `panel.n_periods` | `78` |
| `panel.n_observations` | `5382` |
| `panel.window` | 2020-01 to 2026-06 |
| `panel.treatment_date` | 2024-11-12 |
| `panel.n_treated` | `59` |
| `panel.never_treated_n` | `10` |
| `panel.never_treated_units` | `[10 items]` |
| `panel.total_complaints` | `231241` |
| `panel.n_records_dropped_unspecified` | `1206` |
| `estimators.twfe.att` | `-13.01` |
| `estimators.twfe.se` | `1.454` |
| `estimators.twfe.p_value` | `0` |
| `estimators.cs.att` | `-0.4127` |
| `estimators.cs.se` | `1.961` |
| `estimators.cs.p_value` | `0.8334` |
| `estimators.sa.att` | `-0.4127` |
| `estimators.sa.se` | `1.961` |
| `estimators.sa.p_value` | `0.8334` |
| `estimators.bjs.att` | `-13.01` |
| `estimators.bjs.se` | `1.459` |
| `estimators.bjs.p_value` | `0` |
| `estimator_spread.min_att` | `-13.01` |
| `estimator_spread.max_att` | `-0.4127` |
| `estimator_spread.ratio_max_to_min_abs` | `31.53` |
| `robustness.placebo.twfe.att` | `6.011` |
| `robustness.placebo.twfe.se` | `2.568` |
| `robustness.placebo.twfe.p_value` | `0.01931` |
| `robustness.placebo.cs.att` | `13.13` |
| `robustness.placebo.cs.se` | `2.26` |
| `robustness.placebo.cs.p_value` | `6.321e-09` |
| `robustness.placebo.sa.att` | `13.13` |
| `robustness.placebo.sa.se` | `2.26` |
| `robustness.placebo.sa.p_value` | `6.321e-09` |
| `robustness.placebo.bjs.att` | `6.011` |
| `robustness.placebo.bjs.se` | `2.571` |
| `robustness.placebo.bjs.p_value` | `0.01937` |
| `robustness.post_covid.twfe.att` | `-17.83` |
| `robustness.post_covid.twfe.se` | `1.928` |
| `robustness.post_covid.twfe.p_value` | `0` |
| `robustness.post_covid.cs.att` | `-0.4092` |
| `robustness.post_covid.cs.se` | `1.962` |
| `robustness.post_covid.cs.p_value` | `0.8348` |
| `robustness.post_covid.sa.att` | `-0.4092` |
| `robustness.post_covid.sa.se` | `1.962` |
| `robustness.post_covid.sa.p_value` | `0.8348` |
| `robustness.post_covid.bjs.att` | `-17.83` |
| `robustness.post_covid.bjs.se` | `1.928` |
| `robustness.post_covid.bjs.p_value` | `0` |
| `robustness.phase_in_guard.twfe.att` | `-10.28` |
| `robustness.phase_in_guard.twfe.se` | `1.911` |
| `robustness.phase_in_guard.twfe.p_value` | `7.946e-08` |
| `robustness.phase_in_guard.cs.att` | `2.322` |
| `robustness.phase_in_guard.cs.se` | `1.269` |
| `robustness.phase_in_guard.cs.p_value` | `0.06723` |
| `robustness.phase_in_guard.sa.att` | `2.322` |
| `robustness.phase_in_guard.sa.se` | `1.269` |
| `robustness.phase_in_guard.sa.p_value` | `0.06723` |
| `robustness.phase_in_guard.bjs.att` | `-10.28` |
| `robustness.phase_in_guard.bjs.se` | `1.915` |
| `robustness.phase_in_guard.bjs.p_value` | `7.996e-08` |
| `robustness.log1p_twfe.coef` | `-0.2894` |
| `robustness.log1p_twfe.pct` | `-25.13` |
| `robustness.log1p_twfe.p_value` | `1.825e-17` |
| `robustness.ppml.coef` | `0.3813` |
| `robustness.ppml.pct` | `46.42` |
| `robustness.ppml.p_value` | `0.4505` |
| `seasonal_before_after.post_window` | 2024-11 to 2026-06 |
| `seasonal_before_after.mean_per_cd_month_post` | `40.36` |
| `seasonal_before_after.mean_same_months_two_years_earlier` | `56.41` |
| `seasonal_before_after.mean_same_months_four_years_earlier` | `52.8` |
| `seasonal_before_after.change_post_vs_two_years_earlier_pct` | `-28.5` |
| `seasonal_before_after.change_two_vs_four_years_earlier_pct` | `6.8` |
| `seasonal_before_after.n_months` | `20` |
| `seasonal_before_after.annual_means.2020` | `38.51` |
| `seasonal_before_after.annual_means.2021` | `54.27` |
| `seasonal_before_after.annual_means.2022` | `57.67` |
| `seasonal_before_after.annual_means.2023` | `58.74` |
| `seasonal_before_after.annual_means.2024` | `56.07` |
| `seasonal_before_after.annual_means.2025` | `44.21` |
| `seasonal_before_after.annual_means.2026` | `34.03` |
| `seasonal_before_after.note` | Treated districts only; no counterfactual. Post window 2024-11..2026-06 compa… |
| `diagnostics.pre_trends_F_reject` | reject_flat_pretrends |
| `diagnostics.pre_trends_F_stat` | `10.35` |
| `diagnostics.pre_trends_F_p` | `2.401e-14` |
| `diagnostics.pre_trends_df` | `[23, 68]` |
| `diagnostics.bp_heteroskedastic` | heteroskedastic |
| `diagnostics.bp_p` | `3.016e-291` |
| `diagnostics.shapiro_normal` | non_normal |
| `diagnostics.shapiro_p` | `2.976e-49` |
| `diagnostics.r_squared` | `0.7911` |
| `balance_pretreatment.pre_treated_mean` | `53.63` |
| `balance_pretreatment.pre_control_mean` | `0.136` |
| `balance_pretreatment.cohens_d` | `1.94` |


**FINDINGS.md emitted from reconciled payload.**

| field | value |
| --- | --- |
| `path` | manuscripts/FINDINGS.md |
| `n_lines` | `78` |


**Diagnostics checklist emitted.**

| field | value |
| --- | --- |
| `path` | manuscripts/DIAGNOSTICS_CHECKLIST.md |
| `n_rows` | `9` |
| `n_core_failures` | `4` |


**Next:** `07_spatial.py` — spatial pattern of the before/after change.

---

*Auto-generated by `jellycell export tearsheet notebooks/06_synthesis.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
