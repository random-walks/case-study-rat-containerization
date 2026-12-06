# Audit

Working notes on what this analysis can and cannot support. Companion
to `MANUSCRIPT.md`.

## Current state (December 2026, v1.1.0)

- 13 notebooks run in order (`01` to `12`, then `14`); `jellycell lint`
  is clean.
- Treatment: the DSNY residential container rule, 2024-11-12, all 59
  standard districts. Controls: 10 park and airport districts.
- Conclusion: complaints in treated districts fell 28.5% against the
  same months two years earlier, but no design here supports a causal
  estimate of the rule's effect.

## Problems that remain

- **No comparison group.** The rule is citywide; the controls average
  0.14 complaints a month against 53.6.
- **Baseline dependence.** TWFE/BJS (−13.0) and CS/SA (−0.4) differ
  only in the pre-period months they use as the baseline.
- **Pre-trends.** Event-study leads follow the seasonal cycle
  (*F*(23, 68) = 10.35).
- **Placebo.** All four estimators are significant at a placebo date
  one year early.
- **Functional form.** log(1 + Y) TWFE gives −25%; Poisson PML gives
  +46% (*p* = .45).
- **DOHMH is not independent.** Inspections are partly
  complaint-driven, and no inspection denominator is used.
- **Clusters.** 69 clusters, 10 of them controls.

## Changes in this revision

- Treatment dates checked against DSNY sources. The 2023-07-01
  "MN 01-09 pilot" cohort had no basis and was removed, with the
  staggered design, per-cohort estimates and synthetic control that
  depended on it.
- Moved to factor-factory 1.1.0, which clusters CS, SA and BJS
  standard errors. Earlier BJS standard errors (0.65 to 0.71) treated
  treated cells as independent; the clustered value is 1.46. The
  point estimates did not change.
- Placebo moved to 2023-11-12 for the single-date design; Poisson PML
  and a treated-only seasonal comparison added.
- RDD, the Manhattan-only check, the minimum detectable effect and
  the power curve removed (see `METHODOLOGY.md` §3).
- Moran's *I* fixed: the earlier code combined row-standardised
  weights with the unstandardised weight sum, and its LISA null
  ignored the weights.
- Paper tables and the diagnostics checklist are now generated from
  the artifacts; the earlier Table 1 had stale hard-coded counts
  (9 treated, 65 controls).
- Benjamini-Hochberg family now excludes placebo tests.

## Next steps that could produce a credible estimate

- Building-level container or NYC Bin adoption linked to complaints
  or inspections at the same address.
- Variation in enforcement or bin delivery timing across
  neighbourhoods, if DSNY records it.
- Buildings with ten or more units as a comparison group before their
  own requirements began.
- DOHMH inspection failure rates, separating proactive from
  complaint-driven inspections.
