import sys, shutil, os, pandas as pd
sys.path.insert(0, "/fs/scratch/PUOM0008/crsfaaron/mmframe/adapters/engines/cbm_gated")
import adapter
src = "/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_h2pct"
db = os.path.expanduser("~/cbm_states/states/MN/data/processed/cbm_defaults_MN.db")
w = "work_mn_sort2"; shutil.rmtree(w, ignore_errors=True); shutil.copytree(src, w)
ev = pd.read_csv(f"{w}/disturbance_events.csv")
print(ev.groupby(["disturbance_type","sort_type"]).size())
h = ev.disturbance_type.isin(["DIST01","DIST05"]) | ((ev.sort_type == 3) & ev.disturbance_type.astype(str).str.startswith("DIST0"))
ev.loc[ev.sort_type == 3, "sort_type"] = 2
ev.to_csv(f"{w}/disturbance_events.csv", index=False)
adapter.run_sit(w, db, 50, ".", "mn_sort2")
F = pd.read_csv("flux_mn_sort2.csv")
r = (F.DisturbanceSoftProduction + F.DisturbanceHardProduction) / 1e6
print("MN sort2 removals:", [round(x, 2) for x in r[1:51]])
