#!/usr/bin/env python3
"""Amendment H1 (harvest_2pct), Maine cbm_af (Gompertz CBM-CFS3): harvest events of 2026 on scaled by k by secant so that the mean
annual harvested area over calendar 2026 to 2075 is 2.0 percent of the build forest area. Reads the existing build read only."""
import json, os, sys
import pandas as pd
ROOT = "/fs/scratch/PUOM0008/crsfaaron/mmframe/t5_rerun"
sys.path.insert(0, f"{ROOT}/engines/cbm_af"); sys.path.insert(0, f"{ROOT}/engines")
from cbm_af import run as RUN
build, out = sys.argv[1], sys.argv[2]
meta = json.load(open(f"{build}/sit/meta.json")); start = meta["start_year"]; FA = meta["forest_area_ha"]
t0 = 2026 - start + 1; t1 = 2075 - start + 1          # year = start - 1 + timestep, as in cbm_af_runs.py
TARGET = 0.02 * FA
def area(d):
    H = pd.read_csv(f"{d}/harvest.csv"); w = H[(H.timestep >= t0) & (H.timestep <= t1)]
    return float(w.harvest_area_ha.sum()) / (t1 - t0 + 1), float(w.ag_removed_tC.sum()) / (t1 - t0 + 1)
its = []
def go(k):
    d = f"{out}/calib/it{len(its)}"; RUN.main(build, "scen", d, hmult=k, from_year=2026)
    a, r = area(d); its.append(dict(it=len(its), k=k, mean_area_ha_yr=a, share=a / FA, mean_removed_tC_yr=r, dir=d)); print("iteration", its[-1], flush=True); return a
a_bau = area("/fs/scratch/PUOM0008/crsfaaron/mmframe/perseus_me_runs/me_state/rerun/cbm_af/bau")[0]
k0, a0 = 1.0, a_bau; k1 = TARGET / a_bau; a1 = go(k1)
while abs(a1 / TARGET - 1) > 0.005 and len(its) < 8:
    k0, a0, k1 = k1, a1, k1 + (TARGET - a1) * (k1 - k0) / (a1 - a0); a1 = go(k1)
best = min(its, key=lambda x: abs(x["mean_area_ha_yr"] / TARGET - 1))
os.symlink(os.path.relpath(best["dir"], out), f"{out}/harvest_2pct")
json.dump(dict(target_ha_yr=TARGET, forest_area_ha=FA, window="2026-2075", frozen_bau_mean_area_ha_yr=a_bau, iterations=its, chosen=best, k_af=best["k"]), open(f"{out}/cbm_af_h2pct.json", "w"), indent=1)
print("chosen", best)
