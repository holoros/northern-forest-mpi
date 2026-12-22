#!/usr/bin/env python3
"""Maine CBM start stock decomposition: TreeMap 2020 area by forest type and stand age, with aboveground biomass (AGB)
taken from (a) TreeMap itself, (b) the older ME.AGB curves, (c) the October 2026 FIA generic curves (ALL sections, mean).
Usage: cbm_start_decomposition.py TREEMAP_SUM_CSV OLD_CURVES_WIDE_CSV OCT_CURVES_XLSX OUT_CSV
Aggregates only. No plot identifiers or coordinates are read or written."""
import sys
import numpy as np, pandas as pd
tm_p, old_p, oct_p, out_p = sys.argv[1:5]
t = pd.read_csv(tm_p)
ages_cap = 250
def grp(f):
    if 121 <= f <= 127: return "SF"
    if f in (101, 102, 103, 104, 105, 167, 381, 384): return "WRPH"
    if 400 <= f < 600: return "OAK"
    if 700 <= f < 800: return "EAC"
    if 900 <= f <= 905: return "AB"
    return "MBB"          # 801, 802, 805, 809, 962, 999 and the remainder (assumption, see README)
t["type"] = t.FORTYPCD.map(grp); t["age"] = t["StdAge.5"].clip(upper=ages_cap)
c = pd.read_excel(oct_p, sheet_name="Curves_annual")
c.columns = ["type", "sec", "age", "med", "mean", "lo", "hi", "p5", "p95", "cap", "ext", "n"]
A = c[c.sec == "ALL"].set_index(["type", "age"])["mean"]
t["oct_mean"] = [A.get((r.type, int(r.age)), np.nan) for r in t.itertuples()]
o = pd.read_csv(old_p); ages = np.array([float(x) for x in o.columns[2:]])
V = o.set_index(o.ECO.astype(str) + "|" + o.ForTyp.astype(int).astype(str))[list(o.columns[2:])]
def old(r):
    k = f"{r.ECOL3}|{int(r.FORTYPCD)}"
    return np.interp(min(r["StdAge.5"], ages[-1]), ages, V.loc[k].values) if k in V.index else np.nan
t["old_curve"] = t.apply(old, axis=1)
assert t[["oct_mean", "old_curve"]].notna().all().all()
HA = t.HA
rows = []
for name, d in [("ALL", t)] + list(t.groupby("type")):
    w = d.HA
    rows.append(dict(group=name, area_Mha=w.sum() / 1e6, mean_age_yr=np.average(d.age, weights=w),
                     treemap_Mg_ha=np.average(d["AGB_mt.ha"], weights=w), old_curve_Mg_ha=np.average(d.old_curve, weights=w),
                     oct_mean_curve_Mg_ha=np.average(d.oct_mean, weights=w)))
r = pd.DataFrame(rows).round(2); r.to_csv(out_p, index=False); print(r.to_string(index=False))
