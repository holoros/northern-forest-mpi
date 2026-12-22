#!/usr/bin/env python3
"""Amendment H1 summary: ag_live (Tg dry biomass, tree engines; Tg C, cbm_af) at 2025, 2050, 2075 and cumulative removals, from the
run folders. Aggregates only. Reference rows (bau, no_harvest) are read from the existing T5 and A3 outputs, unchanged."""
import json, sys, pandas as pd
H = "/fs/scratch/PUOM0008/crsfaaron/mmframe/h2pct_20261218"; RS = "/fs/scratch/PUOM0008/crsfaaron/mmframe/perseus_me_runs/me_state"
A3 = "/fs/scratch/PUOM0008/crsfaaron/mmframe/a2_acd143/out"
src = {"osm": (f"{H}/out_osm/scenarios/trajectory.csv", f"{RS}/rerun/osm/scenarios/trajectory.csv", f"{H}/out_osm/scenarios/fia_matched_area.csv"),
       "acd141": (f"{H}/out_acd141/scenarios/trajectory.csv", f"{RS}/rerun/acd141/scenarios/trajectory.csv", f"{H}/out_acd141/scenarios/fia_matched_area.csv"),
       "acd143": (f"{H}/out_acd143/scenarios/trajectory.csv", f"{A3}/acd143_c1/scenarios/trajectory.csv", f"{H}/out_acd143/scenarios/fia_matched_area.csv")}
rows = []
for e, (new, ref, ar) in src.items():
    try: N = pd.read_csv(new)
    except FileNotFoundError: continue
    R = pd.read_csv(ref); Ar = pd.read_csv(ar)
    for tag, T, sc in (("harvest_2pct", N, "bau_fia_matched"), ("bau", R, "bau"), ("no_harvest", R, "no_harvest")):
        for y in (2025, 2050, 2075):
            v = T[(T.scenario == sc) & (T.pool == "ag_live") & (T.year == y)].value
            p = T[(T.scenario == sc) & (T.pool == "products") & (T.year == y)].value
            rows.append(dict(engine=e, scenario=tag, year=y, ag_live_Tg=float(v.iloc[0]) if len(v) else None, removed_cum_Tg=float(p.iloc[0]) if len(p) else None,
                             window_area_ha_yr=float(Ar.harvested_area_ha_yr[:2].mean()) if tag == "harvest_2pct" else None,
                             mean_area_all_ha_yr=float(Ar.harvested_area_ha_yr.mean()) if tag == "harvest_2pct" else None))
pd.DataFrame(rows).to_csv(f"{H}/h2pct_tree_summary_DATA.csv", index=False); print(pd.DataFrame(rows).round(2).to_string())
