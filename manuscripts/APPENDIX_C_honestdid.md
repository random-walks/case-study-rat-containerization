# Appendix C — Sensitivity bounds

The event-study leads reject parallel trends (*F*(23, 68) = 10.35,
*p* < .001). Rambachan and Roth (2023) bound a difference-in-differences
estimate when post-treatment deviations from parallel trends are
restricted relative to pre-treatment deviations. This appendix
describes the simplified version computed in
`notebooks/11_honestdid_sensitivity.py` and why it does not rescue the
design. It is not the `HonestDiD` package.

## C.1 Inputs

From the TWFE event study (notebook 04), relative to November 2024
(event time −1):

- 23 pre-period coefficients $\hat\delta_k$, $k = -24, \dots, -2$;
  the largest in absolute value is $D_\text{pre} = 25.98$;
- 19 post-period coefficients, whose mean is
  $\hat\tau = -10.44$.

## C.2 Relative magnitudes, RM($\bar M$)

Assume the post-period bias is at most $\bar M \cdot D_\text{pre}$.
The identified set for the pooled effect is

$$
\left[\hat\tau - \bar M D_\text{pre},\; \hat\tau + \bar M D_\text{pre}\right].
$$

It reaches zero at $\bar M = |\hat\tau| / D_\text{pre} = 0.40$. If
post-period bias can be as large as 40% of the largest pre-period
deviation, the data are consistent with no effect. Rambachan and Roth
suggest $\bar M = 1$ as a natural benchmark; the set at $\bar M = 1$
is $[-36.4, 15.5]$.

## C.3 Linear trend, LT($\bar M$)

Fit an OLS line to the pre-period coefficients (slope 0.68 per month,
$R^2 = 0.17$), extrapolate it over the 19 post-period months, subtract
the mean extrapolated bias (22.10), and allow
$\bar M \cdot \max|\hat e_\text{pre}|$ on top, where
$\max|\hat e_\text{pre}| = 20.08$ is the largest pre-period residual.
The adjusted estimate is −32.54 and the set reaches zero at
$\bar M = 1.62$.

This result should not be read as evidence of a larger effect. The
line explains 17% of the variation in the pre-period coefficients,
which follow the seasonal cycle (averaged by calendar month, from
about −11 in December to about +21 in July and August). Extrapolating
an upward line through seasonal swings produces a large "trend
correction" that has no clear meaning.

## C.4 Limits of this implementation

1. **No sampling uncertainty.** The bands are identified sets under
   each restriction, not confidence intervals. The Rambachan-Roth
   construction combines both; this one does not.
2. **Pooled, not per-period.** Bounds apply to the mean post-period
   coefficient, not to each event-time coefficient.
3. **Simplified restrictions.** RM uses the single largest pre-period
   coefficient rather than the largest consecutive change, and LT is a
   simpler relative of the smoothness restriction.
4. **The underlying problem is the controls.** With 10 near-empty
   control districts, the event-study coefficients mostly describe the
   treated districts' own seasonal path. Bounding deviations from
   parallel trends assumes the comparison is meaningful to begin with.

## Reference

Rambachan, A., & Roth, J. (2023). A more credible approach to parallel
trends. *Review of Economic Studies*, 90(5), 2555–2591.
