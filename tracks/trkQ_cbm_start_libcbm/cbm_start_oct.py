#!/usr/bin/env python3
"""Maine CBM start stock from the October 2026 FIA mean AGB curves (libcbm).
Builds a libcbm SIT whose inventory is TreeMap 2020 area by species, ecoregion, curve group and stand age, and whose
volume yield curves are inverted numerically so that libcbm's own volume to biomass conversion (Maine AIDB) reproduces
the October mean AGB curve of each group at every 5 yr age. No scaling constant is applied to the result.
Usage: cbm_start_oct.py WORKDIR STRATA_CSV CURVES_CSV AIDB_DB [--years N]   (PYTHONPATH must include libcbm)
Aggregates only."""
import sys, os, json, importlib.util, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
wd, strata_p, curves_p, aidb = [os.path.abspath(x) for x in sys.argv[1:5]]
years = int(sys.argv[sys.argv.index("--years") + 1]) if "--years" in sys.argv else 0
os.makedirs(wd, exist_ok=True)
sp = importlib.util.spec_from_file_location("adapt", os.path.expanduser("~/repos-mirror/cbm_maine/08_cbm_runs/adapt_to_libcbm.py"))
AD = importlib.util.module_from_spec(sp); sp.loader.exec_module(AD)
from libcbm.input.sit import sit_cbm_factory
from libcbm.model.cbm import cbm_simulator

S = pd.read_csv(strata_p); C = pd.read_csv(curves_p)
AGES = list(range(0, 251, 5)); NV = len(AGES)
SPDESC = {"BF": "Balsam fir", "EWP": "Eastern white pine", "RP": "Red pine", "RO": "Red oak", "WA": "White ash",
          "SM": "Sugar maple", "TA": "Trembling aspen", "UHW": "Unspecified hardwood species", "SHW": "Unspecified hardwood species",
          "UND": "Unspecified softwood species"}
ECODESC = {"NH": "EPA L3 58", "NCZ": "EPA L3 59", "APH": "EPA L3 82"}
keys = S[["c1", "c2", "c3"]].drop_duplicates().sort_values(["c1", "c2", "c3"]).reset_index(drop=True)
target = {g: d.set_index("age").agb_mgha.reindex(AGES).values for g, d in C.groupby("c3")}

rows = [dict(classifier_id=1, name="_CLASSIFIER", description="Species")]
rows += [dict(classifier_id=1, name=s, description=SPDESC[s]) for s in sorted(keys.c1.unique())]
rows += [dict(classifier_id=2, name="_CLASSIFIER", description="Ecoregion")]
rows += [dict(classifier_id=2, name=e, description=ECODESC[e]) for e in sorted(keys.c2.unique())]
rows += [dict(classifier_id=3, name="_CLASSIFIER", description="CurveGroup")]
rows += [dict(classifier_id=3, name=g, description="Curve group " + g) for g in sorted(keys.c3.unique())]
cls = pd.DataFrame(rows)
dt = AD.build_disturbance_types_csv()
dummy_e = pd.DataFrame(dict(cbm_key=["k"], event_year=[2000], cbm_type=["wind"], n_conds=[1.0]))
dummy_c = pd.DataFrame(dict(cbm_key=["k"], TYPGRPCD=[800], ECOREGION_L3_CODE=[58], prod_class=[1]))
ev = AD.build_disturbance_events_csv(dummy_e, dummy_c, dt, 1985).iloc[:0]
ac = pd.DataFrame([dict(id="AGEID0", size=0)] + [dict(id=f"AGEID{i}", size=5) for i in range(1, NV)])
cfg = AD.build_sit_config_json(dt, cls)
cfg["mapping_config"]["species"]["species_mapping"] = [dict(user_species=SPDESC[s], default_species=SPDESC[s]) for s in sorted(keys.c1.unique())]
cfg["mapping_config"]["spatial_units"] = AD._spatial_units_mapping(cls, per_ecoregion=True)

INVCOLS = ["c1", "c2", "c3", "using_age_class", "age", "area", "delay", "landclass", "historic_disturbance", "last_pass_disturbance"]
def write_sit(d, V, inv):
    os.makedirs(d, exist_ok=True)
    cls.to_csv(f"{d}/classifiers.csv", index=False); ac.to_csv(f"{d}/age_classes.csv", index=False)
    dt.to_csv(f"{d}/disturbance_types.csv", index=False); ev.to_csv(f"{d}/disturbance_events.csv", index=False)
    AD.build_transition_rules_csv().to_csv(f"{d}/transition_rules.csv", index=False)
    y = keys.copy(); y["leading_species"] = y.c1
    for i in range(NV): y[f"v{i}"] = [V[(r.c1, r.c2, r.c3)][i] for r in keys.itertuples()]
    y.to_csv(f"{d}/growth_and_yield.csv", index=False); inv[INVCOLS].to_csv(f"{d}/inventory.csv", index=False)
    json.dump(cfg, open(f"{d}/sit_config.json", "w"), indent=2)

def run(d, inv_rows, n_steps):
    """returns per inventory row pools at each reporting timestep (DataFrame with timestep, row, pools)"""
    out = []
    sit = sit_cbm_factory.load_sit(f"{d}/sit_config.json", db_path=aidb)
    classifiers, inventory = sit_cbm_factory.initialize_inventory(sit)
    def rep(t, v):
        p = v.pools; p = p.to_pandas() if hasattr(p, "to_pandas") else p
        q = p.copy(); q["timestep"] = t; q["row"] = np.arange(len(q)); out.append(q)
    with sit_cbm_factory.initialize_cbm(sit) as cbm:
        rb = sit_cbm_factory.create_sit_rule_based_processor(sit, cbm)
        cbm_simulator.simulate(cbm, n_steps=n_steps, classifiers=classifiers, inventory=inventory, reporting_func=rep, pre_dynamics_func=rb.pre_dynamics_func)
    return pd.concat(out, ignore_index=True)

def agb_t_ha(P):
    live = [c for c in P.columns if (c.startswith("Softwood") or c.startswith("Hardwood")) and c.split("Softwood")[-1].split("Hardwood")[-1] in ("Merch", "Foliage", "Other")]
    return P[live].sum(axis=1).values / 0.5, live       # biomass_to_carbon_rate 0.5 (AIDB)

# calibration inventory: one stand of area 1 per stratum and 5 yr age (ages 5..250), explicit age
cal = [dict(c1=r.c1, c2=r.c2, c3=r.c3, using_age_class=False, age=a, area=1.0, delay=0, landclass=0,
            historic_disturbance="DISTNAT", last_pass_disturbance="DISTNAT") for r in keys.itertuples() for a in AGES[1:]]
cal = pd.DataFrame(cal)
V = {(r.c1, r.c2, r.c3): np.array([0.0] + [max(t, 1.0) * 1.4 for t in target[r.c3][1:]]) for r in keys.itertuples()}  # trial m3 ha-1
hist = []
WT = S.assign(a=S.age.clip(lower=5)).groupby(["c1", "c2", "c3", "a"]).HA.sum()
best = (1e9, None, None)
for it in range(25):
    write_sit(f"{wd}/cal", V, cal)
    P = run(f"{wd}/cal", cal, 1); P0 = P[P.timestep == 0].sort_values("row")
    agb, live = agb_t_ha(P0); cal["agb"] = agb
    cal["tgt"] = [target[r.c3][r.age // 5] for r in cal.itertuples()]
    err = (cal.agb / cal.tgt - 1).abs()
    w = np.array([WT.get((r.c1, r.c2, r.c3, r.age), 0.0) for r in cal.itertuples()])
    werr = float((err * w).sum() / w.sum()); emax = float(err[w > 0].max())
    hist.append((it, float(err.max()), float(err.mean()), werr, emax))
    print("iter", it, "all-cell max", round(float(err.max()), 4), "area-weighted mean abs err", round(werr, 5), "max over cells with area", round(emax, 4), flush=True)
    if werr < best[0]: best = (werr, {k: v.copy() for k, v in V.items()}, cal.copy())
    if emax < 0.005: break
    for r in keys.itertuples():
        m = (cal.c1 == r.c1) & (cal.c2 == r.c2) & (cal.c3 == r.c3)
        ratio = (cal.loc[m, "tgt"].values / np.maximum(cal.loc[m, "agb"].values, 1e-6))
        V[(r.c1, r.c2, r.c3)][1:] = V[(r.c1, r.c2, r.c3)][1:] * np.clip(ratio, 0.5, 2.0) ** 0.6
V = best[1]
best[2].to_csv(f"{wd}/cal_best_by_age.csv", index=False)
pd.DataFrame(hist, columns=["iter", "max_rel_err_all", "mean_rel_err_all", "area_wtd_mean_abs_err", "max_rel_err_area_cells"]).to_csv(f"{wd}/inversion_history.csv", index=False)
print("best iteration area-weighted mean abs err", round(best[0], 5), flush=True)

# start state: TreeMap area by stratum and age (explicit ages), report t0 and (optionally) the no disturbance projection
inv = S.copy(); inv["area"] = inv.HA; inv = inv[inv.age >= 0]
inv = inv.assign(using_age_class=False, delay=0, landclass=0, historic_disturbance="DISTNAT", last_pass_disturbance="DISTNAT")
inv = inv[["c1", "c2", "c3", "using_age_class", "age", "area", "delay", "landclass", "historic_disturbance", "last_pass_disturbance"]]
inv["age"] = inv.age.clip(lower=5)       # age 0 cells (0.3% of area) start at 5 yr, a stated simplification
write_sit(f"{wd}/start", V, inv)
P = run(f"{wd}/start", inv, years)
res = []
for t, d in P.groupby("timestep"):
    d = d.sort_values("row"); agb, live = agb_t_ha(d); a = inv.area.values
    res.append(dict(timestep=int(t), area_Mha=a.sum() / 1e6, agb_Mg_ha=float((agb * a).sum() / a.sum()), agb_Tg=float((agb * a).sum() / 1e6),
                    live_C_Tg=float((d[live].sum(axis=1).values * a).sum() / 1e6)))
R = pd.DataFrame(res).round(3); R.to_csv(f"{wd}/start_stock_projection_nodist.csv", index=False)
print(R.head(3).to_string(index=False)); print(R.tail(2).to_string(index=False))

gr = []
for t in sorted({0, years}):
    d = P[P.timestep == t].sort_values("row"); agb, _ = agb_t_ha(d)
    for g in sorted(inv.c3.unique()):
        m = (inv.c3 == g).values; a = inv.area.values[m]
        tg = np.interp(np.minimum(inv.age.values[m] + t, 250), AGES, target[g])
        gr.append(dict(timestep=int(t), c3=g, area_Mha=a.sum() / 1e6, agb_libcbm=(agb[m] * a).sum() / a.sum(), agb_target=(tg * a).sum() / a.sum()))
G = pd.DataFrame(gr); G["rel_diff"] = G.agb_libcbm / G.agb_target - 1
G.round(4).to_csv(f"{wd}/start_by_group.csv", index=False); print(G.round(3).to_string(index=False))
