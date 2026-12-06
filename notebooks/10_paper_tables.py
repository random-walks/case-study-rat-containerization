# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 10 — Paper tables
#
# Four tables built from the reconciled payload (§06) and the BH table
# (§08). Each is saved as parquet; the last cell reads those parquet
# files back and writes `artifacts/paper_tables.md`, so the markdown
# cannot drift from the tables.

# %% tags=["jc.step", "name=table_T1_descriptive"]
import json

import jellycell.api as jc
import pandas as pd

rec = json.loads(open("artifacts/reconciled_findings.json").read())
p = rec["panel"]
bal = rec["balance_pretreatment"]
n_t, n_c = p["n_treated"], p["never_treated_n"]
tcol, ccol = f"Treated ({n_t})", f"Never treated ({n_c})"
t1 = pd.DataFrame([
    {"Variable": "Community districts", tcol: str(n_t), ccol: str(n_c), "Total": str(p["n_units"])},
    {"Variable": "Months in window", tcol: str(p["n_periods"]), ccol: str(p["n_periods"]), "Total": str(p["n_periods"])},
    {"Variable": "District-months", tcol: f"{n_t * p['n_periods']:,}", ccol: f"{n_c * p['n_periods']:,}", "Total": f"{p['n_observations']:,}"},
    {"Variable": "Pre-period mean complaints per district-month", tcol: f"{bal['pre_treated_mean']:.1f}", ccol: f"{bal['pre_control_mean']:.2f}", "Total": "—"},
    {"Variable": "Rodent complaints in window", tcol: "—", ccol: "—", "Total": f"{p['total_complaints']:,}"},
])
jc.table(t1, name="table_T1_descriptive", caption=f"Table 1. Descriptive statistics, {p['window']}.")
print(t1.to_string(index=False))

# %% tags=["jc.step", "name=table_T2_did_estimators"]
import json

import jellycell.api as jc
import pandas as pd

rec = json.loads(open("artifacts/reconciled_findings.json").read())
BASE = {"twfe": "whole pre-period", "cs": "November 2024 only", "sa": "November 2024 only", "bjs": "whole pre-period"}


def _p(v):
    return "<.001" if v < 0.001 else f"{v:.3f}"


t2 = pd.DataFrame([
    {"Estimator": m.upper(), "ATT": f"{r['att']:+.2f}", "SE": f"{r['se']:.2f}", "p": _p(r["p_value"]),
     "Baseline": BASE[m]}
    for m, r in rec["estimators"].items()
])
jc.table(t2, name="table_T2_did_estimators",
         caption="Table 2. Four DiD estimators, treatment date 2024-11-12 (complaints per district per month; SEs clustered by district).")
print(t2.to_string(index=False))

# %% tags=["jc.step", "name=table_T3_robustness"]
import json

import jellycell.api as jc
import pandas as pd

rec = json.loads(open("artifacts/reconciled_findings.json").read())
rob = rec["robustness"]


def _cell(r):
    star = "*" if r["p_value"] < 0.05 else ""
    return f"{r['att']:+.2f}{star}"


rows = []
for key, label in [("placebo", "Placebo date 2023-11-12"), ("post_covid", "Post-COVID sample (2022-01 on)"),
                   ("phase_in_guard", "Window ends before 2025-06")]:
    rows.append({"Check": label, **{m.upper(): _cell(rob[key][m]) for m in ("twfe", "cs", "sa", "bjs")}})
t3 = pd.DataFrame(rows)
ff = pd.DataFrame([
    {"Specification": "TWFE on log(1 + complaints)", "Coefficient": f"{rob['log1p_twfe']['coef']:+.3f}",
     "Implied change": f"{rob['log1p_twfe']['pct']:+.1f}%",
     "p": "<.001" if rob["log1p_twfe"]["p_value"] < 0.001 else f"{rob['log1p_twfe']['p_value']:.3f}"},
    {"Specification": "Poisson PML, district and month FE", "Coefficient": f"{rob['ppml']['coef']:+.3f}",
     "Implied change": f"{rob['ppml']['pct']:+.1f}%",
     "p": "<.001" if rob["ppml"]["p_value"] < 0.001 else f"{rob['ppml']['p_value']:.3f}"},
])
jc.table(t3, name="table_T3_robustness",
         caption="Table 3a. Robustness: ATT by estimator (* p < .05).")
jc.table(ff, name="table_T3b_functional_form",
         caption="Table 3b. Functional form.")
print(t3.to_string(index=False)); print(ff.to_string(index=False))

# %% tags=["jc.step", "name=table_T4_diagnostic_checklist"]
import json

import jellycell.api as jc
import pandas as pd

rec = json.loads(open("artifacts/reconciled_findings.json").read())
bh = json.loads(open("artifacts/bh_correction.json").read())
d = rec["diagnostics"]
placebo_sig = sum(1 for r in rec["robustness"]["placebo"].values() if r["p_value"] < 0.05)
t4 = pd.DataFrame([
    {"Diagnostic": "Event-study pre-trend joint F",
     "Value": f"F({d['pre_trends_df'][0]}, {d['pre_trends_df'][1]}) = {d['pre_trends_F_stat']:.2f}",
     "p": "<.001" if d["pre_trends_F_p"] < 0.001 else f"{d['pre_trends_F_p']:.3f}"},
    {"Diagnostic": "Placebo estimators with p < .05", "Value": f"{placebo_sig} of 4", "p": "—"},
    {"Diagnostic": "Breusch-Pagan", "Value": d["bp_heteroskedastic"],
     "p": "<.001" if d["bp_p"] < 0.001 else f"{d['bp_p']:.3f}"},
    {"Diagnostic": "TWFE R²", "Value": f"{d['r_squared']:.3f}", "p": "—"},
    {"Diagnostic": "BH survivors (placebos excluded)", "Value": f"{bh['n_surviving_bh']} of {bh['n_tests']}", "p": "q < .05"},
])
jc.table(t4, name="table_T4_diagnostic_checklist", caption="Table 4. Diagnostics.")
print(t4.to_string(index=False))

# %% tags=["jc.step", "name=paper_tables_md", "deps=table_T1_descriptive", "deps=table_T2_did_estimators", "deps=table_T3_robustness", "deps=table_T4_diagnostic_checklist"]
import json
from pathlib import Path

import jellycell.api as jc
import pandas as pd

rec = json.loads(open("artifacts/reconciled_findings.json").read())
TABLES = [
    ("table_T1_descriptive", f"Table 1. Descriptive statistics, {rec['panel']['window']}."),
    ("table_T2_did_estimators", "Table 2. Four DiD estimators, treatment date 2024-11-12 (complaints per district per month; SEs clustered by district)."),
    ("table_T3_robustness", "Table 3a. Robustness: ATT by estimator (* p < .05)."),
    ("table_T3b_functional_form", "Table 3b. Functional form."),
    ("table_T4_diagnostic_checklist", "Table 4. Diagnostics."),
]


def df_to_md(df, caption):
    lines = [f"**{caption}**", "", "| " + " | ".join(df.columns) + " |",
             "| " + " | ".join(["---"] * len(df.columns)) + " |"]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for _, row in df.iterrows()]
    return "\n".join(lines + [""])


content = "\n".join(df_to_md(pd.read_parquet(f"artifacts/{n}.parquet"), c) for n, c in TABLES)
out = Path("artifacts/paper_tables.md")
out.write_text(content)
jc.save({"path": str(out), "n_bytes": len(content)}, "artifacts/paper_tables_meta.json",
        caption="Paper tables emitted as markdown from the parquet tables.")
print(content)
