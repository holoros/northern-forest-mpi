"""Track B for cbm_af: no_harvest (observed activity to 2019, no harvest 2020 to 2100) and h2pct (observed to 2019, then 2.0 pct per yr of forest area clearcut 2020 to 2100).
usage: cbm_af_scen.py --repo REPO --build BUILD --out OUT --state ST"""
import argparse, os, sys, json, shutil
import pandas as pd
ap = argparse.ArgumentParser()
for k in ("repo", "build", "out", "state"): ap.add_argument("--" + k, required=True)
ap.add_argument("--rate", type=float, default=0.02)
a = ap.parse_args()
a.repo, a.build, a.out = [os.path.abspath(x) for x in (a.repo, a.build, a.out)]
eng = os.path.join(a.repo, "engines", "cbm_af"); sys.path.insert(0, eng); os.chdir(eng)
from cbm_af import run as R
meta = json.load(open(f"{a.build}/sit/meta.json")); g0 = 2020 - meta["start_year"] + 1; n = meta["n_years"]
os.makedirs(a.out, exist_ok=True)
# no_harvest: gate mode stretched to the end of the horizon
R.main(a.build, "gate", f"{a.out}/no_harvest", gate_start=2020, gate_years=n - g0 + 1)
# h2pct
b2 = f"{a.out}/build_h2pct"
if os.path.exists(b2): shutil.rmtree(b2)
shutil.copytree(a.build, b2)
ev = pd.read_csv(f"{b2}/sit/disturbance_events_all.csv"); inv = pd.read_csv(f"{b2}/sit/inventory.csv")
hid = set(meta["harvest_ids"]); h = ev.disturbance_type.isin(hid)
keep = ev[~(h & (ev.disturbance_year >= g0))]
fa = inv[inv.FTG != "NF"].groupby("FTG").area.sum(); F = float(fa.sum())
rows = []
for y in range(g0, n + 1):
    for ft, ar in fa.items():
        r = {c: -1 for c in ev.columns}
        r.update({c: "?" for c in ["UNIT", "OWN", "RES", "FTG", "STK", "THIN"]}); r["FTG"] = ft
        r.update(using_age_class=False, efficiency=1, sort_type=3, target_type="A", target=a.rate * F * ar / F, disturbance_type="H_clearcut", disturbance_year=y)
        rows.append(r)
pd.concat([keep, pd.DataFrame(rows, columns=ev.columns)], ignore_index=True).to_csv(f"{b2}/sit/disturbance_events_all.csv", index=False)
R.main(b2, "bau", f"{a.out}/h2pct")
json.dump(dict(state=a.state, forest_area_ha=F, annual_target_ha=a.rate * F, harvest_type="H_clearcut only", first_step=g0, years="2020-2100", sort_type=3), open(f"{a.out}/h2pct_spec.json", "w"), indent=1)
res = []
for sc in ("no_harvest", "h2pct"):
    X = pd.read_csv(f"{a.out}/{sc}/extra.csv"); Fx = pd.read_csv(f"{a.out}/{sc}/flux.csv")
    rem = Fx[[c for c in ("DisturbanceSoftProduction", "DisturbanceHardProduction") if c in Fx.columns]].sum(axis=1)
    for t in range(len(X)):
        res.append(dict(engine="cbm_af", state=a.state, scenario=sc, year=int(X.year[t]), ag_live_TgC=X.ag_forestlc[t] / 1e6,
                        removals_TgC_yr=(rem[t] / 1e6 if t > 0 else float("nan")), ag_live_MgC_ha=X.ag_forestlc[t] / X.area_forestlc[t], total_area_ha=X.area_forestlc[t]))
pd.DataFrame(res).to_csv(f"{a.out}/traj_cbm_af_{a.state}.csv", index=False)
print("ok", a.state)
