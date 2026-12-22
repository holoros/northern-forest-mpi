import sys, shutil, os, pandas as pd
sys.path.insert(0, "/fs/scratch/PUOM0008/crsfaaron/mmframe/adapters/engines/cbm_gated")
import adapter
src = "/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_h2pct"
db = os.path.expanduser("~/cbm_maine/data/processed/cbm_defaults_ME.db")
rows = []
for lab, g in (("g090", 0.9), ("g100", 1.0), ("g110", 1.1)):
    w = f"work_s3_{lab}"; shutil.rmtree(w, ignore_errors=True); shutil.copytree(src, w)
    ev = pd.read_csv(f"{w}/disturbance_events.csv"); h = ev.disturbance_type.isin(["DIST01", "DIST05"]); ev.loc[h, "sort_type"] = 2
    ev.to_csv(f"{w}/disturbance_events.csv", index=False)
    gy = pd.read_csv(f"{w}/growth_and_yield.csv"); vc = [c for c in gy.columns if c.startswith("v")]; gy[vc] = gy[vc] * g
    gy.to_csv(f"{w}/growth_and_yield.csv", index=False)
    adapter.run_sit(w, db, 50, ".", f"s3_{lab}")
    P = pd.read_csv(f"pools_s3_{lab}.csv"); F = pd.read_csv(f"flux_s3_{lab}.csv")
    t = adapter.trajectory(P, lab, "x").pivot(index="year", columns="pool", values="value")["ag_live"]
    prod = (F.DisturbanceSoftProduction + F.DisturbanceHardProduction) / 1e6
    rows.append(dict(growth_mult=g, ag_y0=t[0], ag_y10=t[10], ag_y50=t[50], rem_mean=prod[1:51].mean(), rem_y1=prod[1], rem_y50=prod[50]))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("s3_growth_ME.csv", index=False)
