"""Summarize Maine statewide no harvest runs for the individual tree engines.
Inputs are statewide aggregate trajectories (Tg dry aboveground live biomass); no plot records."""
import pandas as pd, os, shutil
H = os.path.expanduser("~"); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
SRC = {
 ("OSM", "Maine v2.4 frame"): "perseus_me/me_state/engines/osm/scenarios/trajectory.csv",
 ("AcadianGY 14.1", "Maine v2.4 frame"): "perseus_me/me_state/engines/acd141/scenarios/trajectory.csv",
 ("OSM", "six state evaluation frame"): "perseus_me/ncasi_rc/runs/osm/ME/statewide_p5/scenarios/trajectory.csv",
 ("AcadianGY 14.1", "six state evaluation frame"): "perseus_me/ncasi_rc/runs/acd141/ME/statewide_p5/scenarios/trajectory.csv",
 ("AcadianGY 14.3", "six state evaluation frame"): "jobs/acd143_2006start_20261207/p5_run/scenarios/trajectory.csv",
}
rows = []
for (eng, frame), p in SRC.items():
    d = pd.read_csv(os.path.join(H, p))
    tag = eng.lower().replace(" ", "").replace(".", "") + ("_v24" if "v2.4" in frame else "_eval")
    d.to_csv(os.path.join(OUT, f"trajectory_{tag}.csv"), index=False)
    g = d[(d.scenario == "no_harvest") & (d.pool == "ag_live")].sort_values("year")
    v0, v1 = g.value.iloc[0], g.value.iloc[-1]
    rows.append(dict(engine=eng, frame=frame, offset_years=int(g.year.max() - g.year.min()), start_Tg=round(v0, 2), end_Tg=round(v1, 2), change_pct=round(100 * (v1 / v0 - 1), 2), source=p))
pd.DataFrame(rows).to_csv(os.path.join(OUT, "statewide_noharvest_summary.csv"), index=False)
print(pd.DataFrame(rows).drop(columns="source").to_string(index=False))
