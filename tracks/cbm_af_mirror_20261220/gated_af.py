"""cbm_gated AF-mirror BAU: clearcut-only events (sort_type 2), 80 yr (2021 to 2100), area target calibrated by secant so mean removals
(Tg C/yr, DisturbanceSoft+HardProduction) match a stated removal target. Scenarios: afcc (AF stated clearcut removals) and afall (cbm_af BAU total removals, our own proxy)."""
import sys, os, shutil, json, pandas as pd
sys.path.insert(0, "/fs/scratch/PUOM0008/crsfaaron/mmframe/adapters/engines/cbm_gated")
import adapter as AD
ST = sys.argv[1]; R = "/fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208"
sit = f"{R}/runs/trkB_{ST.lower()}/engines/cbm_gated/sit"
db = os.path.expanduser(f"~/cbm_states/states/{ST}/data/processed/cbm_defaults_{ST}.db")
TG = {"MI": dict(afcc=1.0895, afall=2.06), "MN": dict(afcc=1.1071, afall=2.32), "WI": dict(afcc=0.27184, afall=1.58)}[ST]
YEARS = 80; out = f"out_{ST}"; os.makedirs(out, exist_ok=True)
inv = pd.read_csv(f"{sit}/inventory.csv"); A = float(inv.area.sum())
def mk(tag, area_ha):
    w = f"{out}/work_{tag}"; shutil.rmtree(w, ignore_errors=True); shutil.copytree(sit, w)
    ev = pd.read_csv(f"{w}/disturbance_events.csv"); cols = list(ev.columns); rows = []
    for y in range(1, YEARS + 1):
        r = {c: -1 for c in cols}
        r.update(c1="?", c2="?", c3="?", using_age_class=False, efficiency=1, sort_type=2, target_type="A", target=area_ha, disturbance_type="DIST01", disturbance_year=y)
        rows.append(r)
    pd.DataFrame(rows, columns=cols).to_csv(f"{w}/disturbance_events.csv", index=False)
    if area_ha == 0:  # no harvest: leave empty events
        pd.DataFrame(columns=cols).to_csv(f"{w}/disturbance_events.csv", index=False)
    AD.run_sit(w, db, YEARS, out, tag)
    F = pd.read_csv(f"{out}/flux_{tag}.csv"); rem = (F.DisturbanceSoftProduction + F.DisturbanceHardProduction) / 1e6
    return float(rem[1:YEARS + 1].mean())
rep = dict(state=ST, inventory_area_ha=A, targets_TgC_yr=TG, iters={})
mk("noharv", 0.0)
for sc, tgt in TG.items():
    x0, x1 = 0.01 * A, 0.02 * A; y0 = mk(f"{sc}_i0", x0); y1 = mk(f"{sc}_i1", x1); its = [(x0, y0), (x1, y1)]
    for i in range(2, 8):
        (xa, ya), (xb, yb) = its[-2], its[-1]
        if abs(yb / tgt - 1) < 0.01: break
        xn = max(xb + (tgt - yb) * (xb - xa) / (yb - ya), 0.0005 * A); its.append((xn, mk(f"{sc}_i{i}", xn)))
    best = min(its, key=lambda t: abs(t[1] / tgt - 1))
    k = its.index(best); rep["iters"][sc] = dict(target=tgt, chosen_area_ha_yr=best[0], share=best[0] / A, mean_removals=best[1], tag=f"{sc}_i{k}", its=its)
    print(sc, rep["iters"][sc], flush=True)
json.dump(rep, open(f"{out}/gated_af.json", "w"), indent=1)
