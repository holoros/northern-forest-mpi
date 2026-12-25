#!/usr/bin/env python3
"""Six-state Maine rescore driver, 7 Dec 2026. Imports the track scorer ns_score.py UNCHANGED (md5 recorded) and calls its own
functions in ns_score.main order (as sens_20261115/sens_driver.py), rule set a, common (statewide) basis, view c5_net, seed 20261103,
1,000 draws. Variants:  R0 = registered acd141 slot (reproduction);  R1 = acd141 slot replaced by FVS-ACD 14.3 A0 outputs mapped by key
(C1 stand results, C2 hold pairs, C3 chains, C5 treated pairs, P3 Bakuzis trajectory; P5 has no 14.3 run on the 2006 frame -> absent);
R2 = control: 14.1 restricted to the same keys/pillars as R1 (C2 on the same hold pairs, no P5).
usage: driver.py R0|R1|R2 [--shuffle]   Aggregates only."""
import copy, hashlib, importlib.util, json, os, shutil, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
H = Path.home(); WT = H / "perseus_me/tracks/multistate"; J = H / "jobs/acd144_sixstate_20261222"
_sp = importlib.util.spec_from_file_location("ns_score", WT / "tools/ncasi_states/ns_score.py")
NS = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(NS)
C, A, RR, R, TRK, P3 = NS.C, NS.A, NS.RR, NS.R, NS.TRK, NS.P3
# 23 Dec 2026: CEM slot read from runs/cem_v3 (v3 engine, with treated runs), as score_cem_v3.py does; nothing else changes.
_orig_overlay = NS.overlay
def _overlay(st, root, fvs_arm=None, landis_b25=True):
    r = Path(_orig_overlay(st, root, fvs_arm, landis_b25)); c = r / "cem"
    assert c.is_symlink() and c.resolve() == (NS.TR / "cem").resolve(), "cem slot not as expected"
    c.unlink(); c.symlink_to(NS.TR / "cem_v3"); return r
NS.overlay = _overlay
VIEW, BASIS, K, ST = NS.VIEWS["c5_net"], "statewide", "a", "ME"
MS = H / "perseus_me/me_state"; A143 = MS / "acd143"
# 14.4 driver (23 Dec 2026): C2, C5, C3 chain and P5 from the 14.4 runs; C1 stand results and the P3 Bakuzis trajectory are CARRIED from 14.3 (no 14.4 run).
F143 = dict(
    c2=J / "restricted/runs/c2hold/pair_rows.csv", c5=H / "jobs/acd144_noharv_20261224/restricted/runs/treated/pair_rows.csv",  # 14.4
    chain=J / "restricted/h1_full/acd143__acd143_A0__chain.parquet",  # 14.4 chain (file keeps the acd143 slot label)
    stand=A143 / "restricted/a3/acd143_c1/stand_results/stand_results__acd143__me_state_9b48fdeb_a3_acd143_c1.parquet",
    traj=A143 / "release/a2/bk_full/traj__acd143__acd_v143_A0.csv")
OLD = H / "perseus_me/ncasi_rc/runs/acd141/ME/restricted"


def ln(src, dst):
    dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    dst.symlink_to(src)


def build_overlays(var, work):
    ovb = NS.overlay(ST, work / "ov_base", None, True)
    if var == "R0":
        return ovb
    a = ovb / "acd141"; a.unlink()
    rs = a / "ME/restricted"
    if var in ("R1", "R3"):
        ln(F143["c2"], rs / "pairs_all/pair_rows.csv"); ln(F143["c5"], rs / "treated/pair_rows.csv"); ln(F143["chain"], rs / "h1/acd141__registered__chain.parquet")
    else:  # R2 control: 14.1 on the 14.3 hold-pair set
        ids = set(A._ids(pd.read_csv(F143["c2"], dtype={"pair_id": str}).pair_id))
        x = pd.read_csv(OLD / "pairs_all/pair_rows.csv", dtype={"pair_id": str}); x = x[A._ids(x.pair_id).isin(ids).values]
        (rs / "pairs_all").mkdir(parents=True); x.to_csv(rs / "pairs_all/pair_rows.csv", index=False)
        ln(OLD / "treated/pair_rows.csv", rs / "treated/pair_rows.csv"); ln(OLD / "h1/acd141__registered__chain.parquet", rs / "h1/acd141__registered__chain.parquet")
    if var == "R3":
        h = pd.read_csv(F143["c2"], dtype={"pair_id": str}); f = pd.read_csv(J / "restricted/runs/c2fit/pair_rows.csv", dtype={"pair_id": str})
        assert list(h.columns) == list(f.columns), (list(h.columns), list(f.columns))
        full = pd.concat([h, f], ignore_index=True); assert full.pair_id.is_unique and len(full) == 7510
        ids_old = set(A._ids(pd.read_csv(OLD / "pairs_all/pair_rows.csv", dtype={"pair_id": str}).pair_id)); assert set(A._ids(full.pair_id)) == ids_old
        (rs / "pairs_all/pair_rows.csv").unlink(); full.to_csv(rs / "pairs_all/pair_rows.csv", index=False)
        sp = a / "ME/statewide_p5"; sp.mkdir(parents=True); shutil.copy(J / "p5_out/p5_series_model.csv", sp / "p5_series_model.csv")
    # no statewide_p5 under the slot (R1, R2): _p5_total records "p5_series_model.csv not found" and P5 is not evaluated (nothing imputed)
    mo = work / "ov_me_state"
    for p in MS.iterdir():
        if p.name != "ci_t2_engines":
            ln(p, mo / p.name)
    for p in (MS / "ci_t2_engines").iterdir():
        if p.name != "stand_results":
            ln(p, mo / "ci_t2_engines" / p.name)
    for p in (MS / "ci_t2_engines/stand_results").iterdir():
        if p.name != "stand_results__acd141__me_state_t2_acd141.parquet":
            ln(p, mo / "ci_t2_engines/stand_results" / p.name)
    old_stand = MS / "ci_t2_engines/stand_results/stand_results__acd141__me_state_t2_acd141.parquet"
    ln(F143["stand"] if var in ("R1", "R3") else old_stand, mo / "ci_t2_engines/stand_results/stand_results__acd141__me_state_t2_acd141.parquet")
    A.ME_STATE = mo
    bk = work / "ov_bk"
    for p in (MS / "bakuzis/work").iterdir():
        if p.name != "traj__acd141__acd_v141_csi14.csv":
            ln(p, bk / p.name)
    if var in ("R1", "R3"):   # 14.3 Bakuzis trajectory; only the engine and arm label columns are rewritten so score_v2.R output is keyed to the acd141 slot
        t = pd.read_csv(F143["traj"]); t0_ = t.copy(); t["engine"] = "acd141"; t["arm"] = "acd_v141_csi14"
        assert t.drop(columns=["engine", "arm"]).equals(t0_.drop(columns=["engine", "arm"]))
        (bk / "traj__acd141__acd_v141_csi14.csv").parent.mkdir(parents=True, exist_ok=True); t.to_csv(bk / "traj__acd141__acd_v141_csi14.csv", index=False)
    else:
        ln(MS / "bakuzis/work/traj__acd141__acd_v141_csi14.csv", bk / "traj__acd141__acd_v141_csi14.csv")
    ll = work / "ov_lines"
    for p in (MS / "v24_S/work/lines").iterdir():
        if p.name != "traj__acd141__acd_v141_csi14.csv":
            ln(p, ll / p.name)
    P3.ME_BK = bk; P3.ME_LINES = ll
    return ovb


def main():
    var = sys.argv[1]; shuf = "--shuffle" in sys.argv; assert var in ("R0", "R1", "R2", "R3")
    work = J / "restricted" / (var + "_cemv3_nomult"); work.mkdir(parents=True, exist_ok=True); os.chmod(J / "restricted", 0o700)
    out = J / "out" / (var + "_cemv3_nomult"); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
    log = lambda s: print(str(s)[:300], flush=True)  # noqa: E731
    acc = dict(variant=var, seed=NS.SEED, draws=NS.B, ns_score_md5=hashlib.md5(Path(NS.__file__).read_bytes()).hexdigest(),
               rc_p3_md5=hashlib.md5((WT / "tools/ncasi_rc/score/rc_p3.py").read_bytes()).hexdigest(),
               rc_adapt_md5=hashlib.md5((WT / "tools/ncasi_rc/score/rc_adapt.py").read_bytes()).hexdigest())
    ovb = build_overlays(var, work)
    b = NS.load(ST, ovb, NS.SEED, log)
    NS.set_runs(ovb); sets = NS.rule_sets(ST, b)
    acc["p3_report"] = NS.attach_p3_all(ST, b, sets, work / "p3", log); acc["t_p3"] = round(time.time() - t0)
    rows, memb = NS.score_view(b, sets[K], K, VIEW, BASIS)
    T = pd.DataFrame([{x: y for x, y in r.items() if x != "_bt"} for r in rows]); T.insert(0, "variant", var)
    T.to_csv(out / "rows.csv", index=False, float_format="%.9g"); pd.DataFrame(memb).to_csv(out / "membership.csv", index=False)
    acc["missing"] = b["missing"]; acc["members"] = b["members"]; acc["units"] = b.get("units")
    e = b["engines"]["acd141"]
    acc["acd_slot_units"] = dict(C2_nonnan=int(np.isfinite(e["C2"]["net_growth"]).sum()) if e.get("C2") else None,
                                 C5_nonnan=int(np.isfinite(e["C5"]["net_growth"]).sum()) if e.get("C5") else None,
                                 P5=None if e.get("P5") is None else "present", C1=None if e.get("C1") is None else str(e["C1"].get("src", "")).split("/")[-1],
                                 C3=None if e.get("C3") is None else "present")
    acc["t_score"] = round(time.time() - t0)
    (out / "checks.json").write_text(json.dumps(acc, indent=1, default=float))
    if shuf:
        sb = TRK.shuffle_bundle(b, 11); rs, _ = NS.score_view(sb, sets[K], K, VIEW, BASIS)
        assert [x["row"] for x in rows] == [x["row"] for x in rs]
        d = [abs(x["MPI"] - y["MPI"]) for x, y in zip(rows, rs) if np.isfinite(x["MPI"]) and np.isfinite(y["MPI"])]
        pil = [abs(x[p] - y[p]) for x, y in zip(rows, rs) for p in ("P1", "P2", "P3", "P4", "P5") if np.isfinite(x[p]) and np.isfinite(y[p])]
        lo = [abs(x[p] - y[p]) for x, y in zip(rows, rs) for p in ("MPI_lo95", "MPI_hi95") if np.isfinite(x[p]) and np.isfinite(y[p])]
        acc["shuffle"] = dict(seed=11, max_abs_MPI=float(max(d)), max_abs_pillars=float(max(pil)), max_abs_interval=float(max(lo)), rows=len(d))
        acc["t_shuffle"] = round(time.time() - t0)
    acc["wall_s"] = round(time.time() - t0)
    (out / "checks.json").write_text(json.dumps(acc, indent=1, default=float)); print("DONE", var, acc["wall_s"], flush=True)


if __name__ == "__main__":
    main()
