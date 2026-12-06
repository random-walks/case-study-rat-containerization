# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 06 — Synthesis and findings tearsheet
#
# Collates the numbers from §03–§05 into `FINDINGS.md` and
# `DIAGNOSTICS_CHECKLIST.md`. Every status in the checklist is computed
# from the artifacts, so the text cannot drift from the numbers.
#
# Design: one treatment date (2024-11-12, the citywide DSNY commercial
# containerization rule) for all 59 standard community districts, with
# 10 park/airport districts as the only controls. The four estimators
# are reported side by side; none is singled out as a headline, because
# they disagree by a factor of about 30 and the identifying assumption
# fails (see the checklist).

# %% tags=["jc.step", "name=reconciled_payload"]
import importlib.metadata
import json
import tomllib

import jellycell.api as jc

_version = tomllib.loads(open("pyproject.toml").read())["project"]["version"]
STABLE_OVERRIDES = {
    "project": "case-study-rat-containerization",
    "generated_at": "stable",
    "hostname": "showcase-runner",
    "author": "Blaise Albis-Burdige",
    "author_url": "https://blaiseab.com",
    "month_year": "December 2026",
    "version": _version,
    "factor_factory_version": importlib.metadata.version("factor-factory"),
}

did = json.loads(open("artifacts/did_results.json").read())
placebo = json.loads(open("artifacts/placebo_did.json").read())
log_out = json.loads(open("artifacts/log_outcome_did.json").read())
post_covid = json.loads(open("artifacts/post_covid_did.json").read())
phase_guard = json.loads(open("artifacts/phase_in_guard_did.json").read())
seasonal = json.loads(open("artifacts/seasonal_before_after.json").read())
es = json.loads(open("artifacts/event_study_summary.json").read())
resid = json.loads(open("artifacts/twfe_residual_diagnostics.json").read())
panel_summary = json.loads(open("artifacts/panel_summary.json").read())
balance = json.loads(open("artifacts/balance_pretreatment.json").read())

METHODS = ("twfe", "cs", "sa", "bjs")


def _row(d):
    return {"att": d["att"], "se": d["se"], "p_value": d["p_value"]}


atts = [did[m]["att"] for m in METHODS]
reconciled = {
    "meta": STABLE_OVERRIDES,
    "panel": {
        "n_units": panel_summary["n_units"],
        "n_periods": panel_summary["n_periods"],
        "n_observations": panel_summary["n_observations"],
        "window": f"{panel_summary['window_start']} to {panel_summary['window_end']}",
        "treatment_date": panel_summary["treated"]["treatment_date"],
        "n_treated": panel_summary["treated"]["n_units"],
        "never_treated_n": panel_summary["never_treated"]["n_units"],
        "never_treated_units": panel_summary["never_treated"]["units"],
        "total_complaints": panel_summary["total_complaints"],
        "n_records_dropped_unspecified": panel_summary["n_records_dropped_unspecified"],
    },
    "estimators": {m: _row(did[m]) for m in METHODS},
    "estimator_spread": {
        "min_att": min(atts),
        "max_att": max(atts),
        "ratio_max_to_min_abs": max(abs(a) for a in atts) / max(min(abs(a) for a in atts), 1e-9),
    },
    "robustness": {
        "placebo": {m: _row(placebo[m]) for m in METHODS},
        "post_covid": {m: _row(post_covid[m]) for m in METHODS},
        "phase_in_guard": {m: _row(phase_guard[m]) for m in METHODS},
        "log1p_twfe": {
            "coef": log_out["log1p_twfe"]["coef_treatment_log"],
            "pct": log_out["log1p_twfe"]["pct_change_point_est"],
            "p_value": log_out["log1p_twfe"]["p_value"],
        },
        "ppml": {
            "coef": log_out["ppml"]["coef_treatment"],
            "pct": log_out["ppml"]["pct_change_point_est"],
            "p_value": log_out["ppml"]["p_value"],
        },
    },
    "seasonal_before_after": seasonal,
    "diagnostics": {
        "pre_trends_F_reject": es["pre_trends_F_test"]["interpretation"],
        "pre_trends_F_stat": es["pre_trends_F_test"]["F_stat"],
        "pre_trends_F_p": es["pre_trends_F_test"]["p_value"],
        "pre_trends_df": [es["pre_trends_F_test"]["df_num"], es["pre_trends_F_test"]["df_denom"]],
        "bp_heteroskedastic": resid["breusch_pagan"]["interpretation"],
        "bp_p": resid["breusch_pagan"]["p_value"],
        "shapiro_normal": resid["shapiro_wilk_on_sampled_residuals"]["interpretation"],
        "shapiro_p": resid["shapiro_wilk_on_sampled_residuals"]["p_value"],
        "r_squared": resid["r_squared"],
    },
    "balance_pretreatment": {
        "pre_treated_mean": next(g for g in balance["group_means"] if g["group"] == "treated")["mean_complaints"],
        "pre_control_mean": next(g for g in balance["group_means"] if g["group"] == "control")["mean_complaints"],
        "cohens_d": balance["welch_t"]["cohens_d"],
    },
}
jc.save(
    reconciled,
    "artifacts/reconciled_findings.json",
    caption="Reconciled findings payload — input to FINDINGS.md and the checklist.",
)

# %% tags=["jc.step", "name=findings_md", "deps=reconciled_payload"]
import json
from pathlib import Path

import jellycell.api as jc

rec = json.loads(open("artifacts/reconciled_findings.json").read())
meta, p, est, rob, dg, bal, sea = (
    rec["meta"], rec["panel"], rec["estimators"], rec["robustness"],
    rec["diagnostics"], rec["balance_pretreatment"], rec["seasonal_before_after"],
)
METHODS = ("twfe", "cs", "sa", "bjs")


def _fmt_p(p_):
    if p_ is None:
        return "—"
    if p_ < 0.001:
        return "&lt; .001"
    return f"{p_:.3f}"


def _est_table(block):
    out = ["| Estimator | ATT | SE | *p* |", "| :--- | ---: | ---: | ---: |"]
    for m in METHODS:
        r = block[m]
        out.append(f"| {m.upper()} | {r['att']:+.2f} | {r['se']:.2f} | {_fmt_p(r['p_value'])} |")
    return out


lines = [
    f"# Findings — {meta['project']}",
    "",
    f"*{meta['month_year']} · v{meta['version']}*",
    "",
    "Auto-generated from `artifacts/reconciled_findings.json`; edits are "
    "overwritten on the next run. See `MANUSCRIPT.md` for the narrative.",
    "",
    "## Bottom line",
    "",
    f"Rodent complaints in the {p['n_treated']} treated community districts "
    f"averaged {sea['mean_per_cd_month_post']:.1f} per district per month over "
    f"{sea['post_window']}, against {sea['mean_same_months_two_years_earlier']:.1f} "
    f"in the same calendar months two years earlier "
    f"({sea['change_post_vs_two_years_earlier_pct']:+.1f}%). This is a "
    "before/after comparison with no counterfactual. The difference-in-"
    "differences design cannot attribute the change to the containerization "
    "rule: every standard district was treated on the same date, the only "
    f"controls are {p['never_treated_n']} park and airport districts with "
    f"about {bal['pre_control_mean']:.2f} complaints a month, pre-trends are "
    "rejected, the placebo date shows an effect, and the four estimators "
    "disagree on magnitude.",
    "",
    "## Panel",
    "",
    f"- Community districts: {p['n_units']} ({p['n_treated']} treated, "
    f"{p['never_treated_n']} never treated).",
    f"- Period: {p['window']}, monthly ({p['n_periods']} periods, "
    f"{p['n_observations']:,} district-months).",
    f"- Rodent complaints in window: {p['total_complaints']:,} "
    f"({p['n_records_dropped_unspecified']:,} records without a district dropped).",
    f"- Treatment date: {p['treatment_date']} for all treated districts.",
    "- Never treated: " + ", ".join(p["never_treated_units"]) + ".",
    "",
    "## Difference-in-differences estimates",
    "",
] + _est_table(est) + [
    "",
    f"Standard errors are clustered by community district for all four "
    f"estimators (factor-factory {meta['factor_factory_version']}); with 10 "
    "control clusters they may still be optimistic. TWFE and BJS compare "
    "post-period levels with "
    "the whole pre-period; CS and SA compare each post-period month with "
    "November 2024 alone (the last month coded untreated; December 2024 is "
    "the first treated month). With one cohort and near-zero controls, that choice of "
    "baseline is what drives the gap between "
    f"{rec['estimator_spread']['min_att']:+.2f} and "
    f"{rec['estimator_spread']['max_att']:+.2f}.",
    "",
    "## Robustness",
    "",
    "Placebo treatment date 2023-11-12 (one year early, post-period truncated):",
    "",
] + _est_table(rob["placebo"]) + [
    "",
    "Post-COVID sample (2022-01 onward):",
    "",
] + _est_table(rob["post_covid"]) + [
    "",
    "Phase-in guard (window ends before 2025-06):",
    "",
] + _est_table(rob["phase_in_guard"]) + [
    "",
    "Functional form:",
    "",
    "| Specification | Coefficient | Implied change | *p* |",
    "| :--- | ---: | ---: | ---: |",
    f"| TWFE on log(1 + complaints) | {rob['log1p_twfe']['coef']:+.3f} | "
    f"{rob['log1p_twfe']['pct']:+.1f}% | {_fmt_p(rob['log1p_twfe']['p_value'])} |",
    f"| Poisson PML, CD and month FE | {rob['ppml']['coef']:+.3f} | "
    f"{rob['ppml']['pct']:+.1f}% | {_fmt_p(rob['ppml']['p_value'])} |",
    "",
    "## Diagnostics",
    "",
    "| Diagnostic | Value |",
    "| :--- | :--- |",
    f"| Event-study pre-trend joint *F* | *F*({dg['pre_trends_df'][0]}, {dg['pre_trends_df'][1]}) = "
    f"{dg['pre_trends_F_stat']:.2f}, *p* {_fmt_p(dg['pre_trends_F_p'])} |",
    f"| Breusch-Pagan | *p* {_fmt_p(dg['bp_p'])} ({dg['bp_heteroskedastic']}) |",
    f"| Shapiro-Wilk (sampled residuals) | *p* {_fmt_p(dg['shapiro_p'])} ({dg['shapiro_normal']}) |",
    f"| TWFE *R*² | {dg['r_squared']:.3f} |",
    f"| Pre-period mean, treated vs control | {bal['pre_treated_mean']:.1f} vs "
    f"{bal['pre_control_mean']:.2f} |",
    "",
    "---",
    f"Author: [{meta['author']}]({meta['author_url']}). Stable overrides "
    f"`generated_at=\"{meta['generated_at']}\"`, `hostname=\"{meta['hostname']}\"`.",
    "",
]
out = Path("manuscripts/FINDINGS.md")
out.write_text("\n".join(lines))
jc.save(
    {"path": str(out), "n_lines": len(lines)},
    "artifacts/findings_md_meta.json",
    caption="FINDINGS.md emitted from reconciled payload.",
)
print(f"wrote {out} — {len(lines)} lines")

# %% tags=["jc.step", "name=diagnostics_checklist_md", "deps=reconciled_payload"]
import json
from pathlib import Path

import jellycell.api as jc

rec = json.loads(open("artifacts/reconciled_findings.json").read())
meta, dg, rob, est, bal = (
    rec["meta"], rec["diagnostics"], rec["robustness"], rec["estimators"],
    rec["balance_pretreatment"],
)
METHODS = ("twfe", "cs", "sa", "bjs")


def _fmt(p):
    if p is None:
        return "—"
    if p < 0.001:
        return "&lt; .001"
    return f"{p:.3f}"


def _sig(r):
    return r["p_value"] is not None and r["p_value"] < 0.05


pt_violated = dg["pre_trends_F_reject"].startswith("reject")
placebo_sig = [m for m in METHODS if _sig(rob["placebo"][m])]
signs = {m: (est[m]["att"] > 0) for m in METHODS}
mag = [abs(est[m]["att"]) for m in METHODS]
mag_agree = max(mag) <= 1.2 * min(mag)
log_neg = rob["log1p_twfe"]["coef"] < 0
ppml_neg = rob["ppml"]["coef"] < 0
form_agree = log_neg == ppml_neg and _sig(rob["ppml"]) == _sig(rob["log1p_twfe"])


def _robust_row(name, block):
    sig_neg = [m.upper() for m in METHODS if _sig(block[m]) and block[m]["att"] < 0]
    vals = ", ".join(f"{m.upper()} {block[m]['att']:+.2f} (*p* {_fmt(block[m]['p_value'])})" for m in METHODS)
    status = "Consistent" if len(sig_neg) == 4 else "Mixed"
    return f"| {name} | **{status}** | {vals}. |"


rows = [
    ("Parallel trends (flat event-study leads)",
     "Violated" if pt_violated else "Pass",
     f"Joint *F* = {dg['pre_trends_F_stat']:.2f}, *p* {_fmt(dg['pre_trends_F_p'])}."),
    ("No anticipation / no spurious effect at a placebo date",
     "Violated" if placebo_sig else "Pass",
     "Placebo 2023-11-12: " + ", ".join(
         f"{m.upper()} {rob['placebo'][m]['att']:+.2f} (*p* {_fmt(rob['placebo'][m]['p_value'])})"
         for m in METHODS) + "."),
    ("Comparable controls",
     "Violated" if bal["pre_control_mean"] < 0.05 * bal["pre_treated_mean"] else "Pass",
     f"Pre-period mean {bal['pre_treated_mean']:.1f} (treated) vs "
     f"{bal['pre_control_mean']:.2f} (park/airport controls)."),
    ("Estimators agree on magnitude (within 20%)",
     "Pass" if mag_agree else "Fail",
     ", ".join(f"{m.upper()} {est[m]['att']:+.2f}" for m in METHODS) + "."),
    ("Estimators agree on sign",
     "Pass" if len(set(signs.values())) == 1 else "Fail",
     "Point estimates only; CS and SA are not distinguishable from zero."
     if not (_sig(est["cs"]) or _sig(est["sa"])) else "See table."),
    ("Functional form (log1p TWFE vs Poisson PML)",
     "Pass" if form_agree else "Fail",
     f"log1p {rob['log1p_twfe']['pct']:+.1f}% (*p* {_fmt(rob['log1p_twfe']['p_value'])}); "
     f"PPML {rob['ppml']['pct']:+.1f}% (*p* {_fmt(rob['ppml']['p_value'])})."),
    ("Clustered standard errors",
     "Pass",
     f"All four estimators cluster by district (factor-factory {meta['factor_factory_version']}); "
     f"only {rec['panel']['never_treated_n']} control clusters."),
    ("Residual heteroskedasticity (Breusch-Pagan)",
     "Violated" if dg["bp_heteroskedastic"] == "heteroskedastic" else "Pass",
     f"*p* {_fmt(dg['bp_p'])}."),
    ("Residual normality (Shapiro-Wilk)",
     "Violated" if dg["shapiro_normal"] != "normal" else "Pass",
     f"*p* {_fmt(dg['shapiro_p'])}; count data."),
]

lines = [
    f"# Diagnostics checklist — {meta['project']}",
    "",
    f"*{meta['month_year']} · v{meta['version']}. Auto-generated; statuses are computed from the artifacts.*",
    "",
    "## Identification assumptions",
    "",
    "| # | Check | Status | Evidence |",
    "| :--- | :--- | :--- | :--- |",
] + [f"| {i} | {name} | **{status}** | {ev} |" for i, (name, status, ev) in enumerate(rows, 1)] + [
    "",
    "## Robustness probes",
    "",
    "| Probe | Status | Estimates |",
    "| :--- | :--- | :--- |",
    _robust_row("Post-COVID sample (2022-01 onward)", rob["post_covid"]),
    _robust_row("Phase-in guard (window ends before 2025-06)", rob["phase_in_guard"]),
    "",
    "## Reading",
    "",
]
n_viol = sum(1 for _, s, _ in rows[:4] if s in ("Violated", "Fail"))
if n_viol:
    lines.append(
        f"{n_viol} of the 4 core identification checks fail. The design does not "
        "support a causal estimate of the rule's effect on rodent complaints; "
        "the estimates above describe the data, not the policy."
    )
else:
    lines.append("The core identification checks pass.")
lines.append("")

out = Path("manuscripts/DIAGNOSTICS_CHECKLIST.md")
out.write_text("\n".join(lines))
jc.save(
    {"path": str(out), "n_rows": len(rows), "n_core_failures": n_viol},
    "artifacts/diagnostics_checklist_meta.json",
    caption="Diagnostics checklist emitted.",
)
print(f"wrote {out}")

# %% [markdown]
# **Next:** `07_spatial.py` — spatial pattern of the before/after change.
