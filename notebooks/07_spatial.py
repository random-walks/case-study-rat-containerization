# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///

# %% [markdown]
# # 07 — Spatial pattern of the before/after change
#
# Descriptive only. For each of the 59 standard community districts,
# the change in mean monthly rodent complaints from before to after
# 2024-11 is mapped onto district centroids, and Moran's *I* and LISA
# test whether neighbouring districts changed by similar amounts. The
# 10 park/airport districts are excluded: they have almost no
# complaints and their centroids are not meaningful neighbours. This is
# not a treatment-effect map; every mapped district was treated on the
# same date.

# %% tags=["jc.step", "name=cd_centroids"]
import json
import re
from pathlib import Path

import jellycell.api as jc
import numpy as np
import pandas as pd

from nyc311.io import load_service_requests

# Derive a centroid per CD by averaging lat/lon of the service requests
# attributed to that CD (using the already-cached records).
date_re = re.compile(r"_(\d{4})-\d{2}-\d{2}_(\d{4})-\d{2}-\d{2}_")
records = []
for p in sorted(Path("data/cache").glob("*_rodent_*.csv")):
    if date_re.search(p.name):
        records.extend(load_service_requests(p))

rows = [
    {"unit_id": r.community_district, "lat": r.latitude, "lon": r.longitude}
    for r in records
    if r.community_district and r.latitude is not None and r.longitude is not None
]
df_pts = pd.DataFrame(rows).dropna()
centroids = (
    df_pts.groupby("unit_id")[["lat", "lon"]]
    .median()
    .reset_index()
    .sort_values("unit_id")
)
centroids.to_csv("artifacts/cd_centroids.csv", index=False)
jc.save(centroids.to_dict(orient="records"), "artifacts/cd_centroids.json",
        caption=f"Community-district centroids (median of complaint lat/lon), N = {len(centroids)}.")
print(f"centroids computed for {len(centroids)} community districts")

# %% tags=["jc.step", "name=spatial_morans_i", "deps=cd_centroids"]
import json
from math import asin, cos, radians, sin, sqrt

import jellycell.api as jc
import numpy as np
import pandas as pd

CUT = pd.Timestamp("2024-11-01")
CUTOFF_KM = 10.0
panel = pd.read_parquet("artifacts/panel_long.parquet").reset_index()
events = json.loads(open("data/rat_mitigation_events_2023.json").read())
TREATED = sorted({e["unit"] for e in events["events"]})
panel["period"] = pd.to_datetime(panel["period"].astype(str))
panel = panel[panel["unit_id"].isin(TREATED)]
pre = panel[panel["period"] < CUT].groupby("unit_id")["complaint_count"].mean()
post = panel[panel["period"] >= CUT].groupby("unit_id")["complaint_count"].mean()
change = (post - pre).rename("change").reset_index()
merged = change.merge(pd.read_csv("artifacts/cd_centroids.csv"), on="unit_id").dropna().reset_index(drop=True)


def haversine_km(lat1, lon1, lat2, lon2):
    dlat = radians(lat2 - lat1); dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(a))


n = len(merged)
W = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        if i != j:
            d = haversine_km(merged.at[i, "lat"], merged.at[i, "lon"], merged.at[j, "lat"], merged.at[j, "lon"])
            if 0 < d <= CUTOFF_KM:
                W[i, j] = 1.0 / d
rs = W.sum(axis=1, keepdims=True); rs[rs == 0] = 1.0
Wr = W / rs
S0 = Wr.sum()  # row-standardised weights: S0 = number of units with neighbours


def morans_i(x):
    z = x - x.mean()
    return (n / S0) * (z @ Wr @ z) / (z @ z)


x = merged["change"].to_numpy()
I = morans_i(x)
E = -1.0 / (n - 1)
rng = np.random.default_rng(42)
perms = 9999
I_perm = np.array([morans_i(rng.permutation(x)) for _ in range(perms)])
p_two = float((1 + (np.abs(I_perm - E) >= abs(I - E)).sum()) / (perms + 1))

payload = {
    "morans_I": float(I),
    "expectation_under_null": float(E),
    "permutation_p_value_two_sided": p_two,
    "n_permutations": perms,
    "n_units": int(n),
    "n_isolates": int((W.sum(axis=1) == 0).sum()),
    "distance_cutoff_km": CUTOFF_KM,
    "weight_scheme": "inverse distance within 10 km, row standardised",
    "variable": "mean monthly complaints from 2024-11 minus mean before 2024-11, 59 standard districts",
}
jc.save(payload, "artifacts/spatial_morans_i.json",
        caption="Moran's I on the per-district before/after change (descriptive).")
print(json.dumps(payload, indent=2))

# %% tags=["jc.step", "name=lisa_clusters", "deps=spatial_morans_i"]
import json
from math import asin, cos, radians, sin, sqrt

import jellycell.api as jc
import numpy as np
import pandas as pd

CUT = pd.Timestamp("2024-11-01")
panel = pd.read_parquet("artifacts/panel_long.parquet").reset_index()
events = json.loads(open("data/rat_mitigation_events_2023.json").read())
TREATED = sorted({e["unit"] for e in events["events"]})
panel["period"] = pd.to_datetime(panel["period"].astype(str))
panel = panel[panel["unit_id"].isin(TREATED)]
pre = panel[panel["period"] < CUT].groupby("unit_id")["complaint_count"].mean()
post = panel[panel["period"] >= CUT].groupby("unit_id")["complaint_count"].mean()
change = (post - pre).rename("change").reset_index()
merged = change.merge(pd.read_csv("artifacts/cd_centroids.csv"), on="unit_id").dropna().reset_index(drop=True)


def haversine_km(lat1, lon1, lat2, lon2):
    dlat = radians(lat2 - lat1); dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(a))


n = len(merged)
W = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        if i != j:
            d = haversine_km(merged.at[i, "lat"], merged.at[i, "lon"], merged.at[j, "lat"], merged.at[j, "lon"])
            if 0 < d <= 10.0:
                W[i, j] = 1.0 / d
rs = W.sum(axis=1, keepdims=True); rs[rs == 0] = 1.0
Wr = W / rs

x = merged["change"].to_numpy()
z = (x - x.mean()) / x.std(ddof=0)
lag = Wr @ z
I_local = z * lag

# Conditional permutation: hold unit i fixed, redraw the other values
# into its neighbour slots, keep i's own weights.
rng = np.random.default_rng(42)
perms = 9999
p = np.ones(n)
for i in range(n):
    nb = np.flatnonzero(Wr[i])
    if nb.size == 0:
        continue
    others = np.delete(z, i)
    w = Wr[i, nb]
    null = np.array([z[i] * (w @ rng.choice(others, size=nb.size, replace=False)) for _ in range(perms)])
    p[i] = (1 + (np.abs(null) >= abs(I_local[i])).sum()) / (perms + 1)

# Benjamini-Hochberg across the n local tests.
order = np.argsort(p)
ranked = p[order] * n / np.arange(1, n + 1)
q = np.empty(n)
q[order] = np.minimum.accumulate(ranked[::-1])[::-1].clip(max=1.0)


def classify(zi, lz, sig):
    if not sig:
        return "ns"
    return {(True, True): "HH", (False, False): "LL", (True, False): "HL", (False, True): "LH"}[(zi > 0, lz > 0)]


merged["z"] = z
merged["lag_z"] = lag
merged["I_local"] = I_local
merged["p_perm"] = p
merged["q_bh"] = q
merged["cluster"] = [classify(z[i], lag[i], p[i] < 0.05) for i in range(n)]
merged["cluster_bh"] = [classify(z[i], lag[i], q[i] < 0.05) for i in range(n)]
merged.to_csv("artifacts/lisa_clusters.csv", index=False)

payload = {
    "n_units": int(n),
    "cluster_counts_unadjusted_p05": merged["cluster"].value_counts().to_dict(),
    "cluster_counts_bh_q05": merged["cluster_bh"].value_counts().to_dict(),
    "units_unadjusted": merged.loc[merged["cluster"] != "ns", ["unit_id", "cluster", "change", "p_perm", "q_bh"]]
    .round(4).to_dict(orient="records"),
}
jc.save(payload, "artifacts/lisa_clusters.json",
        caption="LISA on the per-district before/after change, with BH adjustment.")
print(json.dumps(payload, indent=2))

# %% tags=["jc.figure", "name=fig4_spatial_effect", "deps=lisa_clusters"]
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

m = pd.read_csv("artifacts/lisa_clusters.csv")
fig, ax = plt.subplots(figsize=(8, 9))
sc = ax.scatter(m["lon"], m["lat"], c=m["change"], cmap="RdBu_r",
                vmin=-m["change"].abs().max(), vmax=m["change"].abs().max(),
                s=110, edgecolor="black", linewidth=0.3)
sig = m[m["cluster"] != "ns"]
ax.scatter(sig["lon"], sig["lat"], facecolors="none", edgecolor="black", s=260, linewidth=1.5,
           label=f"LISA p < .05, unadjusted (n={len(sig)})")
fig.colorbar(sc, ax=ax, shrink=0.6, label="Change in mean monthly complaints (from 2024-11 minus before)")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.set_title("Figure 4. Before/after change in rodent complaints, 59 community districts")
ax.legend(loc="lower left", frameon=True, fontsize=9)
ax.set_aspect("equal", adjustable="datalim")
fig.tight_layout()
Path("artifacts/figures").mkdir(parents=True, exist_ok=True)
fig.savefig("artifacts/figures/figure-4-spatial-clusters.png", dpi=150)
plt.close(fig)

from IPython.display import Image
Image("artifacts/figures/figure-4-spatial-clusters.png")

# %% [markdown]
# **Next:** `08_extended_robustness.py` — minimum detectable effect and
# Benjamini-Hochberg across the estimator matrix.
