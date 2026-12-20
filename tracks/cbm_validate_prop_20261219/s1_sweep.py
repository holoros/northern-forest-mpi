import sys, shutil, os, pandas as pd
sys.path.insert(0, "/fs/scratch/PUOM0008/crsfaaron/mmframe/adapters/engines/cbm_gated")
import adapter
src = "/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_h2pct"
db = os.path.expanduser("~/cbm_maine/data/processed/cbm_defaults_ME.db")
out = []
for rate, mult in ((0, 0.0), (1, 0.5), (2, 1.0), (4, 2.0)):
    w = f"work_s1_{rate}"; shutil.rmtree(w, ignore_errors=True); shutil.copytree(src, w)
    ev = pd.read_csv(f"{w}/disturbance_events.csv")
    h = ev.disturbance_type.isin(["DIST01", "DIST05"])
    ev.loc[h, "sort_type"] = 2
    if mult == 0: ev.loc[h, "disturbance_year"] = 9999
    else: ev.loc[h, "target"] = ev.loc[h, "target"] * mult
    ev.to_csv(f"{w}/disturbance_events.csv", index=False)
    adapter.run_sit(w, db, 50, ".", f"s1_{rate}")
    F = pd.read_csv(f"flux_s1_{rate}.csv"); P = pd.read_csv(f"pools_s1_{rate}.csv")
    t = adapter.trajectory(P, "x", "nm"); ag = t[t.pool == "ag_live"].set_index("year").value
    rem = ((F.DisturbanceSoftProduction + F.DisturbanceHardProduction) / 1e6)[1:51]
    out.append(dict(rate_pct=rate, ag0=ag[0], ag10=ag[10], ag50=ag[50], rel50=ag[50]/ag[0]-1, rem_mean=rem.mean(), rem_y1=rem.iloc[0], rem_y10=rem.iloc[9], rem_y50=rem.iloc[-1]))
    print(out[-1], flush=True)
pd.DataFrame(out).to_csv("s1_sweep_ME.csv", index=False)
