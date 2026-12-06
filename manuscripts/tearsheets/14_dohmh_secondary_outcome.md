# 14 — DOHMH rat inspections as a second outcome

> **Tearsheet** for [`notebooks/14_dohmh_secondary_outcome.py`](../../notebooks/14_dohmh_secondary_outcome.py) · [HTML report](../../site/14_dohmh_secondary_outcome.html) · last run `2026-12-06T05:32:57+00:00`

311 complaint counts mix rat abundance with residents' willingness to
report (Legewie & Schaeffer, 2016; Kontokosta & Hong, 2021). The NYC
Department of Health and Mental Hygiene (DOHMH) rat-inspection data
(NYC Open Data `p937-wjvj`) record what an inspector found on site.
The outcome here is the count of inspections that failed for rat
activity, per community district and month, on the same grid and
treatment date as the 311 panel.

This is not an independent measure. Initial inspections are partly
triggered by 311 complaints, and the count of failed inspections
depends on how many inspections DOHMH carries out. Only rat-positive
rows are fetched, so there is no denominator to turn counts into a
failure rate. A fall in complaints can therefore produce a fall in
failed inspections without any change in rats. The same
single-cohort, near-zero-control design problems as the 311 panel
apply.

**Rat-positive DOHMH inspections by inspection type and year.**

| field | value |
| --- | --- |
| `2020.Compliance` | `3100` |
| `2020.Initial` | `10432` |
| `2021.Compliance` | `10203` |
| `2021.Initial` | `18577` |
| `2022.Compliance` | `21152` |
| `2022.Initial` | `37382` |
| `2023.Compliance` | `21837` |
| `2023.Initial` | `35540` |
| `2024.Compliance` | `24984` |
| `2024.Initial` | `34288` |
| `2025.Compliance` | `22089` |
| `2025.Initial` | `24891` |
| `2026.Compliance` | `7850` |
| `2026.Initial` | `10446` |


**Dohmh panel.parquet.meta**

| field | value |
| --- | --- |
| `outcome_cols` | `['rat_positive_inspections']` |
| `period_kind` | timestamp |
| `freq` | MS |
| `dimension` | community_district |
| `treatment_events` | `[{'name': 'nyc_containerization_citywide_2024', 'description': '', 'treated_units': ['BRONX 01', 'BRONX 02', 'BRONX 03', 'BRONX 04', 'BRONX 05', 'BRONX 06', 'BRONX 07', 'BRONX 08', 'BRONX 09', 'BRONX 10', 'BRONX 11', 'BRONX 12', 'BROOKLYN 01', 'BROOKLYN 02', 'BROOKLYN 03', 'BROOKLYN 04', 'BROOKLYN 05', 'BROOKLYN 06', 'BROOKLYN 07', 'BROOKLYN 08', 'BROOKLYN 09', 'BROOKLYN 10', 'BROOKLYN 11', 'BROOKLYN 12', 'BROOKLYN 13', 'BROOKLYN 14', 'BROOKLYN 15', 'BROOKLYN 16', 'BROOKLYN 17', 'BROOKLYN 18', 'MANHATTAN 01', 'MANHATTAN 02', 'MANHATTAN 03', 'MANHATTAN 04', 'MANHATTAN 05', 'MANHATTAN 06', 'MANHATTAN 07', 'MANHATTAN 08', 'MANHATTAN 09', 'MANHATTAN 10', 'MANHATTAN 11', 'MANHATTAN 12', 'QUEENS 01', 'QUEENS 02', 'QUEENS 03', 'QUEENS 04', 'QUEENS 05', 'QUEENS 06', 'QUEENS 07', 'QUEENS 08', 'QUEENS 09', 'QUEENS 10', 'QUEENS 11', 'QUEENS 12', 'QUEENS 13', 'QUEENS 14', 'STATEN ISLAND 01', 'STATEN ISLAND 02', 'STATEN ISLAND 03'], 'treatment_date': '2024-11-12', 'period_value': None, 'dimension': 'community_district', 'kind': 'binary', 'intensity': None, 'arm': None, 'metadata': None}]` |
| `weights_col` | `null` |
| `record_count` | `0` |
| `provenance.data_source` | `null` |
| `provenance.license` | `null` |
| `provenance.ethics_note` | `null` |
| `provenance.citation` | `null` |
| `provenance.creator` | `null` |
| `provenance.dataset_version` | `null` |
| `provenance.created_at` | `null` |

**DOHMH panel: rat-positive inspections per community district and month, same grid as the 311 panel.**

| field | value |
| --- | --- |
| `n_units` | `69` |
| `n_periods` | `78` |
| `n_cells` | `5382` |
| `total_rat_positive_inspections` | `282771` |
| `treatment_date` | 2024-11-12 |
| `n_treated_units` | `59` |
| `pre_mean_treated` | `61.37` |
| `pre_mean_never_treated` | `0.09831` |
| `outcome_col` | rat_positive_inspections |


**DOHMH rat-positive inspections: four DiD estimators and a treated-only before/after comparison.**

| field | value |
| --- | --- |
| `did_results_dohmh.twfe.att` | `0.3343` |
| `did_results_dohmh.twfe.se` | `1.991` |
| `did_results_dohmh.twfe.p_value` | `0.8666` |
| `did_results_dohmh.twfe.ci_95_low` | `-3.568` |
| `did_results_dohmh.twfe.ci_95_high` | `4.237` |
| `did_results_dohmh.twfe.n` | `5382` |
| `did_results_dohmh.twfe.pct_of_pre_mean_treated` | `0.5448` |
| `did_results_dohmh.cs.att` | `-14.67` |
| `did_results_dohmh.cs.se` | `5.232` |
| `did_results_dohmh.cs.p_value` | `0.00506` |
| `did_results_dohmh.cs.ci_95_low` | `-24.92` |
| `did_results_dohmh.cs.ci_95_high` | `-4.412` |
| `did_results_dohmh.cs.n` | `5382` |
| `did_results_dohmh.cs.pct_of_pre_mean_treated` | `-23.9` |
| `did_results_dohmh.sa.att` | `-14.67` |
| `did_results_dohmh.sa.se` | `5.232` |
| `did_results_dohmh.sa.p_value` | `0.00506` |
| `did_results_dohmh.sa.ci_95_low` | `-24.92` |
| `did_results_dohmh.sa.ci_95_high` | `-4.412` |
| `did_results_dohmh.sa.n` | `5382` |
| `did_results_dohmh.sa.pct_of_pre_mean_treated` | `-23.9` |
| `did_results_dohmh.bjs.att` | `0.3343` |
| `did_results_dohmh.bjs.se` | `1.997` |
| `did_results_dohmh.bjs.p_value` | `0.8671` |
| `did_results_dohmh.bjs.ci_95_low` | `-3.58` |
| `did_results_dohmh.bjs.ci_95_high` | `4.249` |
| `did_results_dohmh.bjs.n` | `5382` |
| `did_results_dohmh.bjs.pct_of_pre_mean_treated` | `0.5448` |
| `seasonal_before_after_treated.post_window` | 2024-11 to 2026-06 |
| `seasonal_before_after_treated.mean_post` | `62.36` |
| `seasonal_before_after_treated.mean_same_months_two_years_earlier` | `82.11` |
| `seasonal_before_after_treated.change_pct` | `-24.06` |
| `seasonal_before_after_treated.annual_means_treated.2020` | `19.1` |
| `seasonal_before_after_treated.annual_means_treated.2021` | `40.63` |
| `seasonal_before_after_treated.annual_means_treated.2022` | `82.64` |
| `seasonal_before_after_treated.annual_means_treated.2023` | `81.03` |
| `seasonal_before_after_treated.annual_means_treated.2024` | `83.71` |
| `seasonal_before_after_treated.annual_means_treated.2025` | `66.35` |
| `seasonal_before_after_treated.annual_means_treated.2026` | `51.68` |
| `note` | SEs clustered by district (factor-factory >= 1.1). Counts of rat-positive ins… |


![fig10_dohmh](../../artifacts/figures/figure-10-dohmh-secondary.png)

**Figure 10. Left: monthly mean rat-positive DOHMH inspections, treated vs park/airport districts. Right: rat-positive inspections by type and year.**

| field | value |
| --- | --- |
| `path` | artifacts/figures/figure-10-dohmh-secondary.png |


---

*Auto-generated by `jellycell export tearsheet notebooks/14_dohmh_secondary_outcome.py`. Regenerating overwrites this file — for hand-authored writeups put a `.md` at the root of `manuscripts/` instead of under `tearsheets/`.*
