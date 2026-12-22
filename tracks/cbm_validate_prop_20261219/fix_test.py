import sys, shutil, os, glob, pandas as pd
sys.path.insert(0, "/fs/scratch/PUOM0008/crsfaaron/mmframe/adapters/engines/cbm_gated")
import adapter
src = "/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_h2pct"
import libcbm; d = os.path.dirname(libcbm.__file__)
db = os.path.expanduser("~/cbm_maine/data/processed/cbm_defaults_ME.db")
for tag, sort in (("age3", 3), ("prop1", 1)):
    w = f"work_{tag}"
    shutil.rmtree(w, ignore_errors=True); shutil.copytree(src, w)
    ev = pd.read_csv(f"{w}/disturbance_events.csv")
    h = ev.disturbance_type.isin(["DIST01", "DIST05"])
    ev.loc[h, "sort_type"] = sort
    ev.to_csv(f"{w}/disturbance_events.csv", index=False)
    adapter.run_sit(w, db, 12, ".", tag)
    F = pd.read_csv(f"flux_{tag}.csv"); P = pd.read_csv(f"pools_{tag}.csv")
    prod = (F.DisturbanceSoftProduction + F.DisturbanceHardProduction) / 1e6
    print(tag, "db", os.path.basename(db), "removals TgC yr1..12:", [round(x, 2) for x in prod[1:13]])
