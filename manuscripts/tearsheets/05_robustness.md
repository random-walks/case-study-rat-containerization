# 05 — Robustness

> **Tearsheet** for [`notebooks/05_robustness.py`](../../notebooks/05_robustness.py) · [HTML report](../../site/05_robustness.html) · last run `2026-12-06T05:31:52+00:00`

Six probes around the single-cohort design (all 59 standard community
districts treated on 2024-11-12; ten park/airport districts as
never-treated controls):

1. **Placebo treatment date**: pretend the rule took effect 12 months
   early (2023-11-12), using only pre-rule data. All four estimators
   are reported.
2. **Log outcome**: TWFE on log(1 + complaints). With a control group
   near zero, a level DiD and a proportional DiD can disagree sharply.
3. **Poisson (PPML)**: count model with unit and month fixed effects,
   the natural scale for a count outcome.
4. **Drop the COVID period**: 2022-01 onward only.
5. **Phase-in guard**: truncate before 2025-06-01.
6. **Treated-only seasonal before/after**: no control group at all;
   compares post-rule months with the same calendar months one and two
   years earlier, to show how much year-over-year change is normal.

All four estimators cluster SEs by district (factor-factory >= 1.1.0).

**Placebo DiD: pretend the rule took effect 2023-11-12, pre-rule data only. Null expected.**

| field | value |
| --- | --- |
| `twfe.att` | `6.011` |
| `twfe.se` | `2.568` |
| `twfe.p_value` | `0.01931` |
| `twfe.ci_95` | `[0.975901329283567, 11.04638500320834]` |
| `twfe.n` | `4002` |
| `cs.att` | `13.13` |
| `cs.se` | `2.26` |
| `cs.p_value` | `6.321e-09` |
| `cs.ci_95` | `[8.696162222593134, 17.55468523503399]` |
| `cs.n` | `4002` |
| `sa.att` | `13.13` |
| `sa.se` | `2.26` |
| `sa.p_value` | `6.321e-09` |
| `sa.ci_95` | `[8.69616222259313, 17.55468523503399]` |
| `sa.n` | `4002` |
| `bjs.att` | `6.011` |
| `bjs.se` | `2.571` |
| `bjs.p_value` | `0.01937` |
| `bjs.ci_95` | `[0.9726857853393929, 11.049600547152934]` |
| `bjs.n` | `4002` |


**Proportional-scale checks: log(1+Y) TWFE and Poisson (PPML) with unit and month FE, clustered by CD.**

| field | value |
| --- | --- |
| `log1p_twfe.coef_treatment_log` | `-0.2894` |
| `log1p_twfe.se` | `0.03403` |
| `log1p_twfe.p_value` | `1.825e-17` |
| `log1p_twfe.ci_95` | `[-0.35612968455426, -0.22272484221121036]` |
| `log1p_twfe.pct_change_point_est` | `-25.13` |
| `log1p_twfe.interpretation` | exp(coef) - 1 is the approximate proportional change in (1 + complaints). |
| `ppml.coef_treatment` | `0.3813` |
| `ppml.se` | `0.5054` |
| `ppml.p_value` | `0.4505` |
| `ppml.ci_95` | `[-0.6092374944096494, 1.3718955251248124]` |
| `ppml.pct_change_point_est` | `46.42` |
| `ppml.n_units` | `69` |
| `ppml.n_control_units` | `10` |


**Sample restricted to 2022-01 onward (excludes the COVID lockdown period).**

| field | value |
| --- | --- |
| `twfe.att` | `-17.83` |
| `twfe.se` | `1.928` |
| `twfe.p_value` | `0` |
| `twfe.ci_95` | `[-21.60766467528104, -14.047886632366474]` |
| `twfe.n` | `3672` |
| `cs.att` | `-0.4092` |
| `cs.se` | `1.962` |
| `cs.p_value` | `0.8348` |
| `cs.ci_95` | `[-4.254509371079726, 3.4361923921918294]` |
| `cs.n` | `3672` |
| `sa.att` | `-0.4092` |
| `sa.se` | `1.962` |
| `sa.p_value` | `0.8348` |
| `sa.ci_95` | `[-4.254509371079726, 3.4361923921918285]` |
| `sa.n` | `3672` |
| `bjs.att` | `-17.83` |
| `bjs.se` | `1.928` |
| `bjs.p_value` | `0` |
| `bjs.ci_95` | `[-21.607088839011087, -14.048462468637052]` |
| `bjs.n` | `3672` |


**Phase-in guard: panel truncated before 2025-06-01.**

| field | value |
| --- | --- |
| `twfe.att` | `-10.28` |
| `twfe.se` | `1.911` |
| `twfe.p_value` | `7.946e-08` |
| `twfe.ci_95` | `[-14.022868884474535, -6.529893731631995]` |
| `twfe.n` | `4485` |
| `cs.att` | `2.322` |
| `cs.se` | `1.269` |
| `cs.p_value` | `0.06723` |
| `cs.ci_95` | `[-0.16466589957212596, 4.808168724430882]` |
| `cs.n` | `4485` |
| `sa.att` | `2.322` |
| `sa.se` | `1.269` |
| `sa.p_value` | `0.06723` |
| `sa.ci_95` | `[-0.16466589957212507, 4.808168724430882]` |
| `sa.n` | `4485` |
| `bjs.att` | `-10.28` |
| `bjs.se` | `1.915` |
| `bjs.p_value` | `7.996e-08` |
| `bjs.ci_95` | `[-14.029042750822917, -6.5237198652822554]` |
| `bjs.n` | `4485` |


**Treated-only descriptive: post-rule months vs the same calendar months 2 and 4 years earlier.**

| field | value |
| --- | --- |
| `post_window` | 2024-11 to 2026-06 |
| `mean_per_cd_month_post` | `40.36` |
| `mean_same_months_two_years_earlier` | `56.41` |
| `mean_same_months_four_years_earlier` | `52.8` |
| `change_post_vs_two_years_earlier_pct` | `-28.5` |
| `change_two_vs_four_years_earlier_pct` | `6.8` |
| `n_months` | `20` |
| `annual_means.2020` | `38.51` |
| `annual_means.2021` | `54.27` |
| `annual_means.2022` | `57.67` |
| `annual_means.2023` | `58.74` |
| `annual_means.2024` | `56.07` |
| `annual_means.2025` | `44.21` |
| `annual_means.2026` | `34.03` |
| `note` | Treated districts only; no counterfactual. Post window 2024-11..2026-06 compa… |


**Next:** `06_synthesis.py` — reconcile the above, emit the findings
tearsheet, write the diagnostic checklist.

---

*Auto-generated by `jellycell export tearsheet notebooks/05_robustness.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
