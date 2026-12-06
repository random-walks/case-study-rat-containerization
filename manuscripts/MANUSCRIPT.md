# Did NYC's Trash-Bin Rule Cut Rat Complaints? What the Data Can Show

**By [Blaise Albis-Burdige](https://blaiseab.com)** | data scientist, independent
*December 2026*

---

## Abstract

From 12 November 2024, the New York City Department of Sanitation
(DSNY) required every building with one to nine residential units to
put out trash in lidded containers instead of bags (NYC DSNY, 2024a,
2024b). The rule applied citywide on one date. In the 59 standard
community districts, NYC 311 rodent complaints averaged 40.4 per
district per month from November 2024 to June 2026, against 56.4 in
the same calendar months two years earlier, a fall of 28.5%. Over the
previous two years the same comparison had risen 6.8%. That decline is
real in the complaint data, but this study cannot attribute it to the
rule. Because every standard district was treated at once, the only
untreated comparison units are 10 park and airport districts that
average 0.14 complaints a month. Against them, difference-in-differences
estimates range from −13.0 complaints per district-month (two-way
fixed effects and Borusyak-Jaravel-Spiess) to −0.4 (Callaway-Sant'Anna
and Sun-Abraham, *p* = .83), depending only on which pre-period months
serve as the baseline. Event-study leads are not flat
(*F*(23, 68) = 10.35, *p* < .001), all four estimators find a
significant "effect" at a placebo date a year early, and a Poisson
model points the other way (+46%, *p* = .45). Rat-positive health
inspections show the same pattern: down 24% on the same before/after
comparison, with estimators that disagree. The data are consistent
with the rule having helped, and also with a decline that would have
happened anyway. A credible estimate needs a comparison group that the
citywide rule does not provide, such as building-level compliance
data or an outcome measured in places the rule did not reach.

*Keywords:* NYC 311, rat containerization, difference-in-differences,
parallel trends, placebo test, policy evaluation

## 1. Introduction

New York has tried for decades to reduce its rat population, mostly
through inspection, baiting and clean-up. Since 2023 the city has
added a structural approach: keeping trash in hard-sided containers so
rats cannot reach it. Rats in cities are limited largely by access to
food (Feng & Himsworth, 2014), so the theory is straightforward. Fewer
open bags on the curb should mean less food and, over time, fewer rats.

This paper asks whether the November 2024 residential container rule
reduced 311 rodent complaints in the districts it covered. It began as
a staggered difference-in-differences study with a 2023
"lower-Manhattan pilot" as an early cohort. Checking the treatment
dates against DSNY's own announcements showed that no such pilot rule
existed (§2.2). Every container rule in the period applied citywide.
With the dates corrected, the study has one treatment date and no
credible control group, and the answer to the question is that the
data cannot say.

What the data can say is descriptive: complaints in the treated
districts fell after November 2024, by more than seasonal and
year-to-year variation alone would usually produce. §4 reports that
change and then shows why the causal estimates around it are not
reliable.

## 2. Background

### 2.1 Units

NYC has 59 community districts. The 311 open-data endpoint (dataset
`erm2-nwe9`) tags each complaint with a `community_board` string such
as `"MANHATTAN 07"`. Besides the 59 standard districts, it emits 10
joint-interest areas with district numbers of 20 and above: parks,
airports and similar non-residential land (for example `QUEENS 81`,
`BRONX 26`). Complaints tagged only as "Unspecified" (1,206 records)
are dropped.

### 2.2 Policy timeline

The container rules came in steps, all citywide:

- **Food-related businesses**, from summer 2023, and **chain
  businesses** with five or more locations, from September 2023
  (NYC Mayor's Office, 2023).
- **A residential pilot** on ten blocks and 14 schools in Hamilton
  Heights (Manhattan Community District 9), from September 2023
  (NYC Mayor's Office, 2023).
- **All businesses**, from 1 March 2024 (NYC DSNY, 2024c).
- **Residential buildings with one to nine units**, from
  12 November 2024 (NYC DSNY, 2024a). The adopted rule text also
  covers other entities that receive DSNY collection (NYC DSNY,
  2024b). From June 2026 these buildings must use the official
  NYC Bin (NYC DSNY, 2026).

An earlier version of this study treated Manhattan districts 1 to 9 as
a 2023-07-01 "pilot" cohort. No DSNY rule matches that description.
The Hamilton Heights pilot covers a small part of one district, and the
commercial rules applied everywhere. This version models the
residential rule as the treatment, on 2024-11-12, for all 59 standard
districts. The commercial rules fall in everyone's pre-period and
cannot be separated from other citywide changes.

Other things changed in the same years: the city appointed a citywide
director of rodent mitigation in April 2023, and DSNY moved trash
set-out times later in the evening. These are also citywide and
coincide in time with the rules.

### 2.3 Related work

Difference-in-differences with staggered or single-date adoption is
well studied (Goodman-Bacon, 2021; de Chaisemartin & D'Haultfœuille,
2020; Roth et al., 2023). Callaway and Sant'Anna (2021), Sun and
Abraham (2021) and Borusyak et al. (2024) propose estimators that are
robust to effects that vary across cohorts and over time. All of them
need a comparison group whose untreated path tracks the treated
group's. Rambachan and Roth (2023) show how to bound an estimate when
that assumption is partly violated, and Roth (2022) warns against
relying on pre-trend tests alone.

311 complaints measure reporting as well as conditions. Complaint
rates vary with neighbourhood characteristics and with residents'
propensity to contact the city (Minkoff, 2016; Legewie & Schaeffer,
2016; Kontokosta & Hong, 2021). A change in complaints can reflect a
change in rats, in reporting, or both.

## 3. Data and methods

### 3.1 Data

All 311 complaints with complaint type "Rodent" from January 2020 to
June 2026 were fetched from NYC Open Data with `nyc311` (`bulk_fetch`)
and aggregated with `build_complaint_panel` to community district by
month, with empty cells set to zero: 69 districts × 78 months = 5,382
cells and 231,241 complaints. The treatment file,
[`data/rat_mitigation_events_2023.json`](https://github.com/random-walks/case-study-rat-containerization/blob/main/data/rat_mitigation_events_2023.json),
lists the 59 treated districts, the date, and the DSNY sources.

The secondary outcome is the count of NYC Department of Health and
Mental Hygiene (DOHMH) rat inspections that failed for rat activity
(NYC Open Data `p937-wjvj`), on the same grid.

### 3.2 Descriptive comparison

With no usable control group, the most direct summary is a
before/after comparison in the treated districts that holds calendar
months fixed: the mean over November 2024 to June 2026 against the
same 20 calendar months two years earlier, and that earlier window
against the same months four years earlier as a reference for normal
year-to-year change.

### 3.3 Difference-in-differences

Four estimators are fitted with `factor-factory` 1.1: two-way fixed
effects (TWFE) with district and month effects, Callaway-Sant'Anna
(CS), Sun-Abraham (SA) and Borusyak-Jaravel-Spiess (BJS). All standard
errors are clustered by community district. With a single treatment
date, the four target the same contrast; their differences come from
how they build the counterfactual. TWFE and BJS compare post-period
levels with the whole pre-period, while CS and SA compare each
post-period month with the last untreated month. December 2024 is the
first month coded as treated; November 2024, when the rule applied for
19 of 30 days, is coded untreated in the estimation (it is counted as
"after" in the descriptive comparison of §3.2). An event study with 23
leads and 19 lags, relative to November 2024, tests for pre-trends.

### 3.4 Checks

- **Placebo date.** Treatment moved to 2023-11-12, with data from
  2024-11 onward dropped.
- **Post-COVID sample.** 2022-01 onward.
- **Phase-in guard.** Window ends before 2025-06, ahead of later
  phase-ins.
- **Functional form.** TWFE on log(1 + complaints), and Poisson
  pseudo-maximum likelihood (Santos Silva & Tenreyro, 2006) with
  district and month effects.
- **Sensitivity bounds.** A simplified version of the relative
  magnitudes and linear-trend restrictions of Rambachan and Roth
  (2023), without sampling uncertainty
  ([Appendix C](appendix/APPENDIX_C_honestdid.md)).
- **Multiple testing.** Benjamini and Hochberg (1995) across the 15
  effect tests reported, leaving out placebos.
- **By borough** and **spatial pattern** (Moran's *I* and LISA on the
  per-district change), both descriptive.

## 4. Results

### 4.1 What happened to complaints

Table 1 describes the panel. Treated districts averaged 53.6 rodent
complaints a month before November 2024; the park and airport
districts averaged 0.14.

**Table 1. Panel, January 2020 to June 2026**

| | Treated (59) | Never treated (10) | Total |
| :--- | ---: | ---: | ---: |
| District-months | 4,602 | 780 | 5,382 |
| Pre-period mean complaints per district-month | 53.6 | 0.14 | — |
| Rodent complaints in window | — | — | 231,241 |

Annual means per treated district-month were 38.5 (2020), 54.3
(2021), 57.7 (2022), 58.7 (2023), 56.1 (2024), 44.2 (2025) and 34.0
(January to June 2026). Over November 2024 to June 2026 the mean was
40.4, against 56.4 in the same calendar months two years earlier
(−28.5%). From four years earlier to two years earlier, the same
comparison rose 6.8%. Figure 1 shows the monthly series.

![Figure 1 — Mean monthly rodent complaints per district, treated vs. park/airport districts, levels and log scale. The dotted line marks 12 November 2024.](../artifacts/figures/figure-1-pretrends.png)

The fall is broad. Fitted borough by borough against the same
controls, the TWFE coefficient is between −19% and −27% of each
borough's pre-period mean (Figure 2): Manhattan −15.5 (−23%), Bronx
−10.7 (−25%), Brooklyn −17.7 (−27%), Queens −8.1 (−21%), Staten Island
−7.0 (−19%). Because the controls have almost no complaints, these are
close to each borough's own before/after change.

![Figure 2 — TWFE coefficient by borough with clustered 95% intervals; labels give the coefficient as a share of the borough's pre-period mean. Descriptive.](../artifacts/figures/figure-8-heterogeneity.png)

The change is not strongly clustered in space. Moran's *I* on the
per-district change is 0.073 (permutation *p* = .061, 59 districts).
Ten districts are local clusters at unadjusted *p* < .05, mostly
large declines in north and central Brooklyn; none survives a
Benjamini-Hochberg adjustment.

### 4.2 Difference-in-differences estimates

**Table 2. Four estimators, treatment date 2024-11-12 (complaints per district-month; SEs clustered by district)**

| Estimator | ATT | SE | *p* | Baseline |
| :--- | ---: | ---: | ---: | :--- |
| TWFE | −13.01 | 1.45 | < .001 | whole pre-period |
| CS | −0.41 | 1.96 | .833 | November 2024 only |
| SA | −0.41 | 1.96 | .833 | November 2024 only |
| BJS | −13.01 | 1.46 | < .001 | whole pre-period |

The estimators split into two pairs that differ by a factor of about
30. With one treatment date and controls near zero, each estimate is
essentially the treated districts' post-period mean minus a chosen
pre-period baseline. After November 2024 the month effects are
identified only from the near-empty controls, so they cannot remove
seasonality from the post-period. TWFE and BJS use
the whole pre-period, which includes the low 2020 months. CS and SA use
November 2024 alone, a low-season month in which the rule was already
in force for most of the month: its mean of 40.8 complaints per
district is almost exactly the post-period mean of 40.4. Neither
baseline is defensible, and the data give no way to choose.

### 4.3 Event study

The event-study leads are far from flat (*F*(23, 68) = 10.35,
*p* < .001; Figure 3). They follow the seasonal cycle: averaged by
calendar month, the lead coefficients run from about −11 in December
to about +21 in July and August. Relative to November 2024, the treated
districts' own seasonal pattern is the "pre-trend". The 10 controls are
too sparse to absorb it.

![Figure 3 — Event-study coefficients (TWFE, clustered 95% CI), relative to November 2024. The leads trace the seasonal cycle of rodent complaints.](../artifacts/figures/figure-2-event-study.png)

### 4.4 Checks

**Table 3. ATT by estimator under each check (* *p* < .05)**

| Check | TWFE | CS | SA | BJS |
| :--- | ---: | ---: | ---: | ---: |
| Main estimate | −13.01* | −0.41 | −0.41 | −13.01* |
| Placebo date 2023-11-12 | +6.01* | +13.13* | +13.13* | +6.01* |
| Post-COVID sample (2022-01 on) | −17.83* | −0.41 | −0.41 | −17.83* |
| Window ends before 2025-06 | −10.28* | +2.32 | +2.32 | −10.28* |

The placebo is the decisive check. A year before the rule, all four
estimators find a significant positive "effect", meaning the method
produces large, significant estimates when nothing happened. The other
checks move the TWFE/BJS pair around (−10 to −18) and leave CS/SA near
zero or positive.

Functional form does not settle it either. TWFE on log(1 + complaints)
gives −25.1% (*p* < .001). Poisson pseudo-maximum likelihood with the
same fixed effects gives +46.4% (*p* = .45): on a proportional scale
the near-zero controls rose from a tiny base, and the comparison flips
sign.

After Benjamini-Hochberg adjustment, 7 of 15 effect tests have
*q* < .05: the TWFE and BJS estimates in all three samples, and the
log specification. A small *p*-value here says the estimate is
precise relative to its standard error, not that it is causal.

### 4.5 Sensitivity bounds

Under the relative-magnitudes restriction, the band around the pooled
post-period event-study coefficient (−10.44) reaches zero once
post-period bias may be 40% of the largest pre-period coefficient
(25.98), so the breakdown value is M̄ = 0.40. Extrapolating a straight
line through the pre-period coefficients moves the estimate to −32.54
(breakdown M̄ = 1.62), but that line is fitted through seasonal swings
and is not a credible counterfactual. Neither band includes sampling
error ([Appendix C](appendix/APPENDIX_C_honestdid.md)).

![Figure 4 — Simplified Rambachan-Roth bounds on the pooled post-period coefficient. Left: relative magnitudes. Right: linear-trend extrapolation. No sampling uncertainty.](../artifacts/figures/figure-7-honestdid.png)

### 4.6 DOHMH rat inspections

Rat-positive DOHMH inspections in treated districts averaged 62.4 per
district-month from November 2024 to June 2026, against 82.1 in the
same months two years earlier (−24.1%). The estimators again disagree,
in the opposite pattern from 311: TWFE and BJS give +0.33 (*p* = .87),
CS and SA give −14.67 (SE 5.23, *p* = .005), against a pre-period mean
of 61.4. Rat-positive inspections in treated districts rose from 19.1
per district-month in 2020 to 82.6 in 2022, which lowers the
whole-pre-period baseline that TWFE and BJS use.

This outcome is not independent of 311. Initial inspections are partly
triggered by complaints, and the count of failures depends on how many
inspections are done. Rat-positive Initial inspections fell from
35,359 in 2024 to 25,678 in 2025. Only failed inspections were
fetched, so no failure rate can be computed. Fewer complaints can
produce fewer failed inspections with no change in rats.

![Figure 5 — Left: rat-positive DOHMH inspections per district-month, treated vs. park/airport districts. Right: rat-positive inspections by type and year (2026 is January to June).](../artifacts/figures/figure-10-dohmh-secondary.png)

## 5. Discussion

### 5.1 What can be concluded

Rodent complaints in New York's residential districts fell by roughly
a quarter in the 20 months after the residential container rule took
effect, compared with the same months two years earlier, and the fall
appears in every borough. Rat-positive health inspections fell by a
similar share. Both facts are consistent with the rule working.

They are also consistent with other explanations. The commercial
container rules of 2023 and 2024, later set-out times, a new citywide
rodent office, changes in inspection effort, and changes in residents'
willingness to call 311 all overlap with the decline. None of the
designs available here can separate them. The difference-in-differences
estimates depend on an arbitrary choice of baseline, fail a placebo
test, and change sign with functional form. There is no credible
estimate of the rule's effect in this analysis.

### 5.2 Limitations

1. **No comparison group.** The rule was citywide. The park and
   airport districts are not comparable residential areas.
2. **311 is not a rat count.** Complaints reflect reporting as well as
   rats (Legewie & Schaeffer, 2016; Kontokosta & Hong, 2021).
3. **The secondary outcome is not independent.** DOHMH inspections are
   partly complaint-driven, and no inspection denominator was used.
4. **Concurrent changes.** Other citywide rat and sanitation measures
   overlap in time.
5. **Compliance is unobserved.** The analysis treats every district as
   fully treated on 12 November 2024.
6. **Short post-period.** Twenty months, ending just as the official
   NYC Bin requirement began in June 2026.

### 5.3 What would help

A credible estimate needs variation the citywide rule does not
supply. Options include building-level data on container use or NYC
Bin adoption, linked to complaints or inspections at the same address;
the timing of enforcement or bin delivery if it varied across
neighbourhoods; comparisons with buildings the residential rule does
not cover (ten or more units, before their phase-in); and inspection
failure rates with proactive inspections separated from
complaint-driven ones.

## 6. Conclusion

After November 2024, rodent complaints in New York's 59 standard
community districts fell about 28% compared with the same months two
years earlier. This study cannot attribute that fall to the
residential container rule. Every standard district was treated on the
same day, the only untreated units are parks and airports, and the
difference-in-differences estimates fail the checks that would make
them believable. The decline is worth noting. An estimate of the rule's
effect needs better data.

## References

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery
rate: A practical and powerful approach to multiple testing. *Journal
of the Royal Statistical Society: Series B (Methodological)*, 57(1),
289–300.

Borusyak, K., Jaravel, X., & Spiess, J. (2024). Revisiting event-study
designs: Robust and efficient estimation. *Review of Economic
Studies*, 91(6), 3253–3285.

Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences
with multiple time periods. *Journal of Econometrics*, 225(2),
200–230.

de Chaisemartin, C., & D'Haultfœuille, X. (2020). Two-way fixed effects
estimators with heterogeneous treatment effects. *American Economic
Review*, 110(9), 2964–2996.

Feng, A. Y. T., & Himsworth, C. G. (2014). The secret life of the city
rat: A review of the ecology of urban Norway and black rats. *Urban
Ecosystems*, 17(1), 149–162.

Goodman-Bacon, A. (2021). Difference-in-differences with variation in
treatment timing. *Journal of Econometrics*, 225(2), 254–277.

Kontokosta, C. E., & Hong, B. (2021). Bias in smart city governance:
How socio-spatial disparities in 311 complaint behavior impact the
fairness of data-driven decisions. *Sustainable Cities and Society*,
64, 102503.

Legewie, J., & Schaeffer, M. (2016). Contested boundaries: Explaining
where ethnoracial diversity provokes neighborhood conflict. *American
Journal of Sociology*, 122(1), 125–161.

Minkoff, S. L. (2016). NYC 311: A tract-level analysis of
citizen-government contacting in New York City. *Urban Affairs
Review*, 52(2), 211–246.

New York City Department of Sanitation [NYC DSNY]. (2024a, July 8).
*Mayor Adams, Sanitation Commissioner Tisch: first-ever official NYC
Bin* [Press release 24-101].
https://www.nyc.gov/site/dsny/news/24-101/mayor-adams-sanitation-commissioner-tisch-first-ever-official-nyc-bin-trash-pick-up-

New York City Department of Sanitation [NYC DSNY]. (2024b, September 4).
*Final rule: Use of certain receptacles by entities receiving DSNY
collection service*.
https://www.nyc.gov/assets/dsny/downloads/about/adopted-rules/dsny-final-rule-use-certain-receptacles-entities-dsny-collection-service-090424.pdf

New York City Department of Sanitation [NYC DSNY]. (2024c, February 29).
*Starting Friday, March 1, all New York City businesses must put trash
in lidded bins* [Press release 24-011].
https://www.nyc.gov/site/dsny/news/24-011/starting-friday-march-1-all-new-york-city-businesses-must-put-trash-lidded-bins-

New York City Department of Sanitation [NYC DSNY]. (2026). *Residential
containerization*. Retrieved December 2026, from
https://www.nyc.gov/site/dsny/collection/containerization/residential-containerization.page

New York City Mayor's Office [NYC Mayor's Office]. (2023, October 11).
*Mayor Adams, DSNY Commissioner Tisch open new front in war on rats*
[Press release].
https://www.nyc.gov/mayors-office/news/2023/10/mayor-adams-dsny-commissioner-tisch-open-new-front-war-rats-strategy-containerize

Rambachan, A., & Roth, J. (2023). A more credible approach to parallel
trends. *Review of Economic Studies*, 90(5), 2555–2591.

Roth, J. (2022). Pretest with caution: Event-study estimates after
testing for parallel trends. *American Economic Review: Insights*,
4(3), 305–322.

Roth, J., Sant'Anna, P. H. C., Bilinski, A., & Poe, J. (2023). What's
trending in difference-in-differences? A synthesis of the recent
econometrics literature. *Journal of Econometrics*, 235(2), 2218–2244.

Santos Silva, J. M. C., & Tenreyro, S. (2006). The log of gravity.
*Review of Economics and Statistics*, 88(4), 641–658.

Sun, L., & Abraham, S. (2021). Estimating dynamic treatment effects in
event studies with heterogeneous treatment effects. *Journal of
Econometrics*, 225(2), 175–199.

## Appendices

Supporting documents render at
`/posts/rat-containerization/appendix/<file>`:

- [**Appendix A — Methods**](appendix/APPENDIX_A_methods.md): the four
  estimators, what each compares, and why none is the headline.
- [**Appendix B — Data construction**](appendix/APPENDIX_B_data.md):
  geography, window, treatment dates and their sources, and the
  corrected treatment assignment.
- [**Appendix C — Sensitivity bounds**](appendix/APPENDIX_C_honestdid.md):
  the simplified Rambachan-Roth bounds and their limits.
- [**`FINDINGS.md`**](appendix/FINDINGS.md) — generated summary of the
  numbers.
- [**`DIAGNOSTICS_CHECKLIST.md`**](appendix/DIAGNOSTICS_CHECKLIST.md) —
  generated identification checklist.
- [**`paper_tables.md`**](appendix/paper_tables.md) — generated tables.
- [**`reconciled_findings.json`**](appendix/reconciled_findings.json) —
  every reported number, machine-readable.
- [**`seasonal_before_after.json`**](appendix/seasonal_before_after.json) —
  the treated-only before/after comparison (§4.1).
- [**`placebo_did.json`**](appendix/placebo_did.json) — placebo-date
  estimates (§4.4).
- [**`dohmh_did_results.json`**](appendix/dohmh_did_results.json) —
  the DOHMH outcome (§4.6).
