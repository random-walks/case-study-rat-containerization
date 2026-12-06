# Appendix A — Methods

This appendix explains the four difference-in-differences estimators
used in the paper, what each one compares in this panel, and why none
of them is reported as the headline.

## A.1 The design

All 59 standard community districts are treated on one date
(12 November 2024; December 2024 is the first month coded as treated).
The only never-treated units are 10 park and airport districts with a
pre-period mean of 0.14 complaints a month, against 53.6 in the treated
districts. In a design like this, every estimator compares the treated
districts' post-period path with a counterfactual built from (a) the
treated districts' own pre-period and (b) the controls' change over
time. Because the controls barely move in absolute terms, (a) does
almost all the work.

## A.2 The four estimators

All four are fitted with `factor-factory` 1.1, with standard errors
clustered by community district.

1. **Two-way fixed effects (TWFE).** OLS of complaints on a treatment
   indicator with district and month fixed effects. With one treatment
   date, TWFE is not subject to the negative-weighting problems of
   staggered designs (Goodman-Bacon, 2021). It compares post-period
   levels with the whole pre-period, January 2020 to November 2024.
2. **Borusyak-Jaravel-Spiess (BJS).** Fits district and month effects
   on untreated cells only, imputes the untreated outcome for treated
   cells, and averages the gaps (Borusyak et al., 2024). With one date
   it gives the same point estimate as TWFE (−13.01); its standard
   error uses the paper's Theorem 3 conservative cluster-robust
   variance.
3. **Callaway-Sant'Anna (CS).** Estimates group-time effects ATT(g, t)
   against never-treated and not-yet-treated units and averages them
   (Callaway & Sant'Anna, 2021). Each post-period month is compared
   with the last untreated month, November 2024.
4. **Sun-Abraham (SA).** An interaction-weighted event study (Sun &
   Abraham, 2021). With one cohort its average post-period effect
   equals CS (−0.41).

## A.3 Why the estimates differ

The two pairs differ only in the baseline. November 2024 averaged 40.8
complaints per treated district, close to the post-period mean of
40.4, so CS and SA find almost nothing. The whole pre-period averaged
53.6, so TWFE and BJS find about −13. After November 2024 the month
effects are identified only from the near-empty controls, so neither
approach removes seasonality from the post-period.

In a design with a credible control group, the estimators would agree
up to noise, and disagreement would point to effects that vary over
time. Here the disagreement shows that the answer depends on an
arbitrary modelling choice.

## A.4 Why there is no headline estimate

An earlier version of this study reported BJS as the headline because
it was the most precise. Precision is not the issue. The placebo test
(treatment moved to November 2023) gives significant positive
estimates for all four estimators, the event-study leads trace the
seasonal cycle, and a Poisson model with the same fixed effects gives
the opposite sign. No estimator survives those checks, so the paper
reports all four and draws no causal conclusion from any of them.

## A.5 Inference

Clustering by district allows arbitrary correlation over time within
a district. With 69 clusters, of which only 10 are controls, clustered
standard errors can still be too small (the controls contribute little
independent information). Benjamini-Hochberg adjustment is applied
across the 15 effect tests reported, leaving out the placebo tests,
which are tests we want to fail to reject. A small adjusted *p*-value
says an estimate is precise, not that it is causal.

## References

Borusyak, K., Jaravel, X., & Spiess, J. (2024). Revisiting event-study
designs: Robust and efficient estimation. *Review of Economic
Studies*, 91(6), 3253–3285.

Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences
with multiple time periods. *Journal of Econometrics*, 225(2),
200–230.

Goodman-Bacon, A. (2021). Difference-in-differences with variation in
treatment timing. *Journal of Econometrics*, 225(2), 254–277.

Sun, L., & Abraham, S. (2021). Estimating dynamic treatment effects in
event studies with heterogeneous treatment effects. *Journal of
Econometrics*, 225(2), 175–199.
