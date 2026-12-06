# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 08 — Multiple testing
#
# Benjamini-Hochberg across the effect tests the paper reports: the four
# estimators on the main, post-COVID and phase-in samples, the two
# functional-form checks, and Moran's *I*. Placebo tests are left out of
# the family: a placebo is a test we want to fail to reject, so counting
# its rejections as "discoveries" would make the evidence look stronger.
# They are listed separately with their raw *p*-values.
#
# An earlier version also reported a minimum detectable effect and a
# power curve. Both were dropped: power is not informative for an
# estimate whose identifying assumption fails, and the calculation
# treated the 10 near-zero control districts as if they were a
# comparable sample.

# %% tags=["jc.step", "name=bh_correction"]
import json

import jellycell.api as jc
import pandas as pd
from statsmodels.stats.multitest import multipletests

did = json.loads(open("artifacts/did_results.json").read())
placebo = json.loads(open("artifacts/placebo_did.json").read())
log_out = json.loads(open("artifacts/log_outcome_did.json").read())
pc = json.loads(open("artifacts/post_covid_did.json").read())
pg = json.loads(open("artifacts/phase_in_guard_did.json").read())
mi = json.loads(open("artifacts/spatial_morans_i.json").read())

METHODS = ("twfe", "cs", "sa", "bjs")
entries = (
    [(f"main_{m}", did[m]["p_value"]) for m in METHODS]
    + [(f"post_covid_{m}", pc[m]["p_value"]) for m in METHODS]
    + [(f"phase_in_guard_{m}", pg[m]["p_value"]) for m in METHODS]
    + [("log1p_twfe", log_out["log1p_twfe"]["p_value"]),
       ("ppml", log_out["ppml"]["p_value"]),
       ("morans_i_perm", mi["permutation_p_value_two_sided"])]
)
labels = [e[0] for e in entries]
raw_p = [e[1] for e in entries]
reject, p_bh, _, _ = multipletests(raw_p, method="fdr_bh", alpha=0.05)
rows = [
    {"test": labels[i], "raw_p": float(raw_p[i]), "bh_p": float(p_bh[i]), "reject_at_bh_05": bool(reject[i])}
    for i in range(len(labels))
]
payload = {
    "method": "benjamini_hochberg_fdr",
    "alpha": 0.05,
    "n_tests": len(labels),
    "results": rows,
    "n_surviving_bh": int(sum(reject)),
    "placebo_tests_excluded": [
        {"test": f"placebo_{m}", "raw_p": float(placebo[m]["p_value"])} for m in METHODS
    ],
    "note": (
        "Surviving BH says the p-value is small, not that the estimate is "
        "causal. The TWFE/BJS rejections come from a design whose "
        "parallel-trends and placebo checks fail."
    ),
}
jc.save(payload, "artifacts/bh_correction.json",
        caption="Benjamini-Hochberg correction across reported effect tests (placebos excluded).")
df = pd.DataFrame(rows)
df["raw_p"] = df["raw_p"].map(lambda v: f"{v:.3g}")
df["bh_p"] = df["bh_p"].map(lambda v: f"{v:.3g}")
jc.table(df, name="bh_correction_table",
         caption="Benjamini-Hochberg FDR correction across reported effect tests (placebos excluded).")
print(df.to_string(index=False))

# %% [markdown]
# **Next:** `09_paper_figures.py` — figure index; `10_paper_tables.py` —
# paper tables.
