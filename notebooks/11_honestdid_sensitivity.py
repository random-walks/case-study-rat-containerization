# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 11 — Sensitivity bounds in the style of Rambachan and Roth (2023)
#
# The event-study pre-trend test rejects (§04). Rambachan and Roth
# (2023) bound the post-period effect when post-treatment deviations
# from parallel trends are limited relative to pre-period deviations.
# This notebook is a simplified version, not the `HonestDiD` package:
#
# 1. **Relative magnitudes, RM(M̄)**: the post-period deviation is at
#    most M̄ times the largest pre-period event-study coefficient. The
#    band is the pooled post-period coefficient plus or minus that.
# 2. **Linear trend, LT(M̄)**: fit a line to the pre-period
#    coefficients, extrapolate it, subtract the extrapolated bias, and
#    allow M̄ times the largest pre-period residual on top.
#
# Both bands ignore sampling uncertainty, so they are identified sets
# under each restriction, not confidence intervals. The breakdown value
# is the M̄ at which the band first reaches zero, computed exactly.
#
# A caveat specific to this panel: the 10 controls have almost no
# complaints, so the event-study coefficients are close to the treated
# districts' own month-by-month deviations from November 2024 (event time −1;
# December 2024 is the first month coded as treated). The
# pre-period "trend" is largely the seasonal cycle of rodent complaints,
# and a straight line through it is not a credible counterfactual.

# %% tags=["jc.step", "name=honestdid_bounds"]
import json
from pathlib import Path

import jellycell.api as jc
import numpy as np
import pandas as pd

# Event-study coefficients: lead (pre-period) and lag (post-period).
es = pd.read_csv("artifacts/event_study.csv")

# Partition into pre-period (event_time < 0, excluding t=-1 reference)
# and post-period (event_time >= 0).
pre = es[(es["event_time"] < 0) & (es["event_time"] != -1)].sort_values("event_time")
post = es[es["event_time"] >= 0].sort_values("event_time")

pre_coefs = pre["coef"].to_numpy()
post_coefs = post["coef"].to_numpy()


def rm_bound(pre_coefs: np.ndarray, post_coefs: np.ndarray, Mbar: float) -> dict:
    r"""Relative-magnitudes bound on the pooled post-period ATT.

    Under RM($\bar M$), the identified set for the pooled ATT is
    $\tau \in [\hat\tau - \bar M \cdot D_\text{pre}, \hat\tau + \bar M \cdot D_\text{pre}]$
    where $D_\text{pre} = \max_{t<0} |\hat\delta_t|$ is the maximum
    absolute pre-period deviation from zero. The center of the band
    is the observed pooled post-period coefficient (the uncorrected
    ATT estimate).

    Returns the bound's center, half-width, and whether the bound
    includes zero — the latter telling the reader under what $\bar M$
    the finding "breaks" (direction-of-effect becomes ambiguous).
    """
    tau_hat = post_coefs.mean()
    D_pre = np.max(np.abs(pre_coefs))
    half_width = Mbar * D_pre
    lo, hi = tau_hat - half_width, tau_hat + half_width
    return {
        "Mbar": Mbar,
        "D_pre": float(D_pre),
        "tau_hat": float(tau_hat),
        "lower": float(lo),
        "upper": float(hi),
        "half_width": float(half_width),
        "includes_zero": bool(lo <= 0 <= hi),
    }


def linear_trend_bound(pre_coefs: np.ndarray, post_coefs: np.ndarray, Mbar: float, pre_times: np.ndarray) -> dict:
    """Linear-trend-extrapolated bound on the pooled post-period ATT.

    Fits an OLS line to the pre-period event-study coefficients,
    extrapolates it into the post-period, and reports the
    trend-adjusted ATT (uncorrected ATT minus the mean linear-
    extrapolated bias). Under the restriction that the counterfactual
    post-period deviation from the fitted linear pre-trend is bounded
    by $\\bar M \\cdot \\max_{t<0} |\\hat e_t|$ — where $\\hat e_t$
    is the OLS residual at pre-period point $t$ — the identified set
    for the pooled ATT is the trend-adjusted estimate plus/minus
    $\\bar M \\cdot \\max|\\hat e|$.

    This is a simpler cousin of Rambachan-Roth's SD family that keeps
    the bound width a constant (instead of quadratic in horizon), so
    the breakdown analysis remains interpretable for long post-
    periods. For small $\\bar M$, the bound captures the scenario
    "the pre-trend is doing roughly what the pre-period suggests;
    bounded random noise on top."
    """
    tau_hat = post_coefs.mean()
    n_post = len(post_coefs)

    slope, intercept = np.polyfit(pre_times, pre_coefs, 1)
    fitted_pre = slope * pre_times + intercept
    residuals_pre = pre_coefs - fitted_pre
    max_abs_resid = float(np.max(np.abs(residuals_pre))) if len(residuals_pre) else 0.0

    post_times = np.arange(0, n_post)
    extrapolated = slope * post_times + intercept
    bias_linear = extrapolated.mean()

    center = tau_hat - bias_linear
    half_width = Mbar * max_abs_resid
    lo, hi = center - half_width, center + half_width
    return {
        "Mbar": Mbar,
        "pre_trend_slope_per_month": float(slope),
        "pre_trend_intercept": float(intercept),
        "max_abs_pre_residual": max_abs_resid,
        "bias_linear_extrapolation": float(bias_linear),
        "tau_hat_uncorrected": float(tau_hat),
        "tau_adj_linear": float(center),
        "lower": float(lo),
        "upper": float(hi),
        "half_width": float(half_width),
        "includes_zero": bool(lo <= 0 <= hi),
    }


# Sweep over reasonable restriction values.
pre_times = np.array(sorted(pre["event_time"].tolist()))
rm_results = [rm_bound(pre_coefs, post_coefs, Mbar) for Mbar in (0.0, 0.5, 1.0, 1.5, 2.0)]
lt_results = [
    linear_trend_bound(pre_coefs, post_coefs, Mbar, pre_times)
    for Mbar in (0.0, 0.5, 1.0, 1.5, 2.0)
]

# Smallest $\bar M$ at which the identified set includes zero — this
# is the "breakdown point" of each restriction family.
breakdown_rm = next(
    (r["Mbar"] for r in rm_results if r["includes_zero"]),
    float("inf"),
)
breakdown_lt = next(
    (r["Mbar"] for r in lt_results if r["includes_zero"]),
    float("inf"),
)

# Exact breakdown values (smallest M̄ at which the band reaches zero).
D_pre = float(np.max(np.abs(pre_coefs)))
tau_hat = float(post_coefs.mean())
lt0 = lt_results[0]
exact_rm = abs(tau_hat) / D_pre if D_pre > 0 else None
exact_lt = abs(lt0["tau_adj_linear"]) / lt0["max_abs_pre_residual"] if lt0["max_abs_pre_residual"] > 0 else None

payload = {
    "inputs": {
        "n_pre_coefs": int(len(pre_coefs)),
        "n_post_coefs": int(len(post_coefs)),
        "pre_coef_max_abs": float(np.max(np.abs(pre_coefs))),
        "pre_coef_mean": float(np.mean(pre_coefs)),
        "post_coef_mean": float(np.mean(post_coefs)),
    },
    "relative_magnitudes_sweep": rm_results,
    "linear_trend_sweep": lt_results,
    "breakdown_Mbar_RM": float(breakdown_rm) if breakdown_rm != float("inf") else None,
    "breakdown_Mbar_LT": float(breakdown_lt) if breakdown_lt != float("inf") else None,
    "breakdown_exact_RM": exact_rm,
    "breakdown_exact_LT": exact_lt,
    "interpretation_old_unused": (
        f"Under relative-magnitudes restriction RM(Mbar): the pooled "
        f"post-period ATT remains negative (the identified set excludes "
        f"zero) up to Mbar = {breakdown_rm if breakdown_rm != float('inf') else '∞'}. "
        f"Under linear-trend extrapolation LT(Mbar), the pre-trend is "
        f"OLS-fitted and extrapolated into the post-period; the "
        f"trend-adjusted ATT remains negative up to Mbar = "
        f"{breakdown_lt if breakdown_lt != float('inf') else '∞'} × "
        f"(observed pre-period max |residual|). Both restriction "
        f"families are interpretable as the manuscript's robustness "
        f"answer to the parallel-trends rejection in §4.3."
    ),
}
payload.pop("interpretation_old_unused")
payload["interpretation"] = (
    f"RM: the band around the pooled post-period coefficient ({tau_hat:.2f}) reaches zero at "
    f"M̄ = {exact_rm:.2f}, i.e. once post-period bias may be {exact_rm:.0%} of the largest "
    f"pre-period coefficient ({D_pre:.2f}). LT: subtracting the extrapolated pre-period line "
    f"moves the estimate to {lt0['tau_adj_linear']:.2f}, with breakdown at M̄ = {exact_lt:.2f}. "
    "The LT result depends on extrapolating a line through pre-period coefficients that are "
    "mostly seasonal swings; it is not evidence of a larger effect. No sampling uncertainty "
    "is included in either band."
)
jc.save(
    payload,
    "artifacts/honestdid_sensitivity.json",
    caption=(
        f"Simplified Rambachan-Roth-style bounds: exact RM breakdown M̄ = "
        f"{exact_rm:.2f}; LT breakdown M̄ = {exact_lt:.2f}."
    ),
)
print(json.dumps(payload, indent=2, default=str))

# %% tags=["jc.figure", "name=fig7_honestdid", "deps=honestdid_bounds"]
import json
from pathlib import Path

import jellycell.api as jc
import matplotlib.pyplot as plt
import numpy as np

payload = json.loads(open("artifacts/honestdid_sensitivity.json").read())
rm_sweep = payload["relative_magnitudes_sweep"]
lt_sweep = payload["linear_trend_sweep"]

fig, (ax_rm, ax_sd) = plt.subplots(1, 2, figsize=(11, 4), sharey=True)

# Relative-magnitudes panel.
mbars = [r["Mbar"] for r in rm_sweep]
centers_rm = [r["tau_hat"] for r in rm_sweep]
lowers_rm = [r["lower"] for r in rm_sweep]
uppers_rm = [r["upper"] for r in rm_sweep]
ax_rm.errorbar(
    mbars,
    centers_rm,
    yerr=[np.array(centers_rm) - np.array(lowers_rm), np.array(uppers_rm) - np.array(centers_rm)],
    fmt="o",
    markersize=6,
    capsize=5,
    color="#0039A6",
)
ax_rm.axhline(0, color="#999", linestyle=":", linewidth=1)
ax_rm.set_xlabel("Relative-magnitude restriction  M̄")
ax_rm.set_ylabel("ATT identified set")
ax_rm.set_title("RM(M̄): post-dev ≤ M̄ × max(pre-dev)")
ax_rm.grid(True, alpha=0.25)

# Linear-trend-extrapolation panel.
ms = [r["Mbar"] for r in lt_sweep]
centers_lt = [r["tau_adj_linear"] for r in lt_sweep]
lowers_lt = [r["lower"] for r in lt_sweep]
uppers_lt = [r["upper"] for r in lt_sweep]
ax_sd.errorbar(
    ms,
    centers_lt,
    yerr=[np.array(centers_lt) - np.array(lowers_lt), np.array(uppers_lt) - np.array(centers_lt)],
    fmt="s",
    markersize=6,
    capsize=5,
    color="#FF6319",
)
ax_sd.axhline(0, color="#999", linestyle=":", linewidth=1)
ax_sd.set_xlabel("Restriction  M̄")
ax_sd.set_title("LT(M̄): linear-extrapolated pre-trend ± M̄ × max|pre-residual|")
ax_sd.grid(True, alpha=0.25)

fig.suptitle(
    "Figure 7. Simplified Rambachan-Roth bounds on the pooled post-period coefficient (no sampling error)",
    fontsize=11,
)
fig.tight_layout()
Path("artifacts/figures").mkdir(parents=True, exist_ok=True)
fig.savefig("artifacts/figures/figure-7-honestdid.png", dpi=150, bbox_inches="tight")
plt.close(fig)
jc.save(
    {"path": "artifacts/figures/figure-7-honestdid.png"},
    "artifacts/fig7_honestdid_meta.json",
    caption=(
        "Figure 7. Simplified Rambachan-Roth bounds on the pooled "
        "post-period coefficient. Left: relative magnitudes RM(M̄). "
        "Right: linear-trend extrapolation LT(M̄). Bands exclude "
        "sampling uncertainty."
    ),
)

# %% [markdown]
# **Next:** `12_heterogeneous_effects.py` — TWFE estimate by borough.
