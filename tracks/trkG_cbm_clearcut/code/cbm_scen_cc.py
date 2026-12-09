"""Track B: no_harvest and h2pct (2.0 percent of inventory area per yr) for a built libcbm SIT. Used by cbm_gated and cbm_af-style SITs.
usage: cbm_scen.py --repo REPO --sit SITDIR --db AIDB --out OUT --state ST --engine ENG [--years 50] [--rate 0.02]"""
import argparse, os, shutil, sys, json, math
import pandas as pd
ap = argparse.ArgumentParser()
for k in ("repo", "sit", "db", "out", "state", "engine"): ap.add_argument("--" + k, required=True)
ap.add_argument("--years", type=int, default=50); ap.add_argument("--rate", type=float, default=0.02)
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.repo, "engines", "cbm_gated"))
import adapter as AD
os.makedirs(a.out, exist_ok=True)
rep = {}
# ---- no_harvest (registered noharv definition, recurred natural-disturbance block)
w0 = os.path.join(a.out, "work_no_harvest")
if os.path.exists(w0): shutil.rmtree(w0)
shutil.copytree(a.sit, w0)
AD.edit_events(w0, 0.0, a.years)
AD.run_sit(w0, a.db, a.years, a.out, "scen_no_harvest")
# ---- h2pct
w1 = os.path.join(a.out, "work_h2pct")
if os.path.exists(w1): shutil.rmtree(w1)
shutil.copytree(a.sit, w1)
ev = pd.read_csv(os.path.join(w1, "disturbance_events.csv")); dt = pd.read_csv(os.path.join(w1, "disturbance_types.csv"))
inv = pd.read_csv(os.path.join(w1, "inventory.csv")); A = float(inv.area.sum())
hid = set(dt[dt.name.str.contains(AD.HARVEST_RE, case=False, regex=True)].id)
h = ev.disturbance_type.isin(hid)
if False:
    sh = ev[h].groupby("disturbance_type").target.sum(); sh = (sh / sh.sum()).to_dict()
    src = "template harvest area shares"
else:
    cc = dt[dt.name.str.contains("clear ?cut", case=False, regex=True)].id.tolist()
    assert cc, "no clearcut type"; sh = {cc[0]: 1.0}; src = "clearcut type only (forced, like-for-like with MI NH VT WI)"
keep = ev[~h].copy()
if len(keep) and a.years > 10:   # recur the non-harvest block exactly as edit_events does
    span = int(keep.disturbance_year.max())
    keep = pd.concat([keep.assign(disturbance_year=keep.disturbance_year + k * span) for k in range(math.ceil(a.years / span))])
cols = list(ev.columns); rows = []
for y in range(1, a.years + 1):
    for t, f in sh.items():
        r = {c: -1 for c in cols}
        r.update(c1="?", c2="?", c3="?", using_age_class=False, efficiency=1, sort_type=3, target_type="A",
                 target=a.rate * A * f, disturbance_type=t, disturbance_year=y)
        rows.append(r)
out = pd.concat([keep, pd.DataFrame(rows, columns=cols)], ignore_index=True)
out.to_csv(os.path.join(w1, "disturbance_events.csv"), index=False)
rep.update(state=a.state, engine=a.engine, inventory_area_ha=A, rate=a.rate, annual_target_ha=a.rate * A, type_shares=sh, share_source=src,
           nonharvest_events_kept=int(len(keep)))
AD.run_sit(w1, a.db, a.years, a.out, "scen_h2pct")
json.dump(rep, open(os.path.join(a.out, "h2pct_spec.json"), "w"), indent=1)
# ---- tidy outputs: Tg C ag_live and removals Tg C per yr
AG, REM = AD.AG, AD.REM
res = []
for sc in ("no_harvest", "h2pct"):
    P = pd.read_csv(os.path.join(a.out, f"pools_scen_{sc}.csv")).set_index("timestep"); F = pd.read_csv(os.path.join(a.out, f"flux_scen_{sc}.csv")).set_index("timestep")
    ag = P[[c for c in AG if c in P.columns]].sum(axis=1) / 1e6
    rem = F[[c for c in REM if c in F.columns]].sum(axis=1) / 1e6
    area = P["total_area_ha"]
    for t in P.index:
        res.append(dict(engine=a.engine, state=a.state, scenario=sc, year=int(t), ag_live_TgC=ag[t], removals_TgC_yr=(rem.get(t, float("nan")) if t > 0 else float("nan")),
                        ag_live_MgC_ha=ag[t] * 1e6 / area[t], total_area_ha=area[t]))
pd.DataFrame(res).to_csv(os.path.join(a.out, f"traj_{a.engine}_{a.state}.csv"), index=False)
print("ok", a.state, a.engine, rep)
