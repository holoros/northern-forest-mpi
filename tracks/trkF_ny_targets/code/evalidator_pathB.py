"""Path B (independent second code path, pandas): EVALIDator-equivalent statewide totals.
Differs from path A: plot-level sums first, then stratum mean x stratum area (EXPNS x P2POINTCNT),
growth built as gross (mortality trees grown to MIDPT) and net = gross - mortality.
Aggregate output only."""
import sys, os
import numpy as np, pandas as pd

root = os.path.expanduser(sys.argv[1]); states = sys.argv[2].split(","); out = os.path.expanduser(sys.argv[3])
LB2TG = 0.45359237 / 1e9

def rd(st, t, cols):
    return pd.read_csv(os.path.join(root, st, f"{st}_{t}.csv"), usecols=cols, dtype={c: "string" for c in cols if c.endswith("CN")}, low_memory=False)

rows = []
for st in states:
    code = int(rd(st, "PLOT", ["STATECD"]).STATECD.iloc[0])
    evv, evg = code * 10000 + 2401, code * 10000 + 2403
    ps = rd(st, "POP_STRATUM", ["CN", "EVALID", "EXPNS", "P2POINTCNT", "ADJ_FACTOR_MICR", "ADJ_FACTOR_SUBP", "ADJ_FACTOR_MACR"]).rename(columns={"CN": "STRATUM_CN"})
    pa = rd(st, "POP_PLOT_STRATUM_ASSGN", ["PLT_CN", "STRATUM_CN", "EVALID"])
    pl = rd(st, "PLOT", ["CN", "MACRO_BREAKPOINT_DIA", "REMPER"]).rename(columns={"CN": "PLT_CN"})

    def estimate(ev, yplot):
        s = ps[ps.EVALID == ev].copy()
        a = pa[pa.EVALID == ev][["PLT_CN", "STRATUM_CN"]].merge(yplot, on="PLT_CN", how="left").fillna({"y": 0.0})
        m = a.groupby("STRATUM_CN").y.sum().rename("ysum").reset_index()
        s = s.merge(m, on="STRATUM_CN", how="left").fillna({"ysum": 0.0})
        s["ybar"] = s.ysum / s.P2POINTCNT
        return float((s.EXPNS * s.P2POINTCNT * s.ybar).sum())

    def adjtab(ev):
        return pa[pa.EVALID == ev][["PLT_CN", "STRATUM_CN"]].merge(ps[ps.EVALID == ev], on="STRATUM_CN").merge(pl, on="PLT_CN")

    cd = rd(st, "COND", ["PLT_CN", "CONDID", "COND_STATUS_CD"])
    forest = cd[cd.COND_STATUS_CD == 1][["PLT_CN", "CONDID"]]
    tr = rd(st, "TREE", ["CN", "PLT_CN", "CONDID", "STATUSCD", "DIA", "TPA_UNADJ", "DRYBIO_AG"])
    t = tr[(tr.STATUSCD == 1) & (tr.DIA >= 1) & tr.TPA_UNADJ.notna() & tr.DRYBIO_AG.notna()].merge(forest, on=["PLT_CN", "CONDID"])
    t = t.merge(adjtab(evv), on="PLT_CN")
    big = t.MACRO_BREAKPOINT_DIA.notna() & (t.DIA >= t.MACRO_BREAKPOINT_DIA)
    t["adj"] = np.where(t.DIA < 5, t.ADJ_FACTOR_MICR, np.where(big, t.ADJ_FACTOR_MACR, t.ADJ_FACTOR_SUBP))
    t["y"] = t.TPA_UNADJ * t.adj * t.DRYBIO_AG
    stock = estimate(evv, t.groupby("PLT_CN").y.sum().reset_index()) * LB2TG

    g = rd(st, "TREE_GRM_COMPONENT", ["TRE_CN", "PLT_CN", "MICR_COMPONENT_AL_FOREST", "MICR_SUBPTYP_GRM_AL_FOREST",
                                      "MICR_TPAGROW_UNADJ_AL_FOREST", "MICR_TPAMORT_UNADJ_AL_FOREST"])
    g.columns = ["TRE_CN", "PLT_CN", "comp", "sp", "tg", "tm"]
    be = rd(st, "TREE_GRM_BEGIN", ["TRE_CN", "DRYBIO_AG"]).rename(columns={"DRYBIO_AG": "BE"})
    mi = rd(st, "TREE_GRM_MIDPT", ["TRE_CN", "DRYBIO_AG"]).rename(columns={"DRYBIO_AG": "MI"})
    en = tr[["CN", "DRYBIO_AG"]].rename(columns={"CN": "TRE_CN", "DRYBIO_AG": "EN"})
    g = g.merge(be, on="TRE_CN", how="left").merge(mi, on="TRE_CN", how="left").merge(en, on="TRE_CN", how="left")
    g = g.merge(adjtab(evg), on="PLT_CN")
    g = g[g.REMPER.notna() & (g.REMPER > 0)].fillna({"tg": 0, "tm": 0, "BE": 0, "MI": 0, "EN": 0})
    g["adj"] = np.select([g.sp == 1, g.sp == 2, g.sp == 3], [g.ADJ_FACTOR_SUBP, g.ADJ_FACTOR_MICR, g.ADJ_FACTOR_MACR], 0.0)
    c = g.comp.fillna("").astype(str)
    live_end = c.isin(["SURVIVOR", "INGROWTH"]) | c.str.startswith("REVERSION")
    gone = c.str.startswith(("CUT", "DIVERSION", "MORTALITY"))
    endg = np.where(live_end, g.EN, np.where(gone, g.MI, 0.0))
    begg = np.where(c.isin(["SURVIVOR", "CUT1", "DIVERSION1", "MORTALITY1"]), g.BE, 0.0)
    g["yg"] = g.tg * g.adj * (endg - begg) / g.REMPER
    g["ym"] = np.where(c.str.startswith("MORTALITY"), g.tm * g.adj * g.MI, 0.0)
    gross = estimate(evg, g.groupby("PLT_CN").yg.sum().rename("y").reset_index()) * LB2TG
    mort = estimate(evg, g.groupby("PLT_CN").ym.sum().rename("y").reset_index()) * LB2TG
    for q, v in [("stock", stock), ("gross_growth", gross), ("mortality", mort), ("net_growth", gross - mort)]:
        rows.append(dict(state=st, quantity=q, pathB=v))
    print(st, rows[-4:], flush=True)

pd.DataFrame(rows).to_csv(os.path.join(out, "targets_pathB.csv"), index=False)
