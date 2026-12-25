#!/usr/bin/env python3
"""Stress alternatives on the manuscript scorer, 24 Dec 2026 (CEM v3 basis): the alternatives of run_track_r.py (report card, item 11)
passed as option overrides to ns_score.score_view; rule set a, common basis, c5_net. Built on the sensitivity driver of 15 Nov 2026 (see PREREG.md in this folder). Imports the track scorer ns_score.py unchanged and calls its
own functions in the order of ns_score.main; scratch under this folder; rule set a, common basis, c5_net only. Aggregates only.
usage: sens_driver.py ST [--shuffle]"""
import copy, hashlib, importlib.util, json, os, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
H = Path.home(); WT = H / "perseus_me/tracks/multistate"; S = H / "jobs/ncasi_stress2_cemv3_20261224"
_sp = importlib.util.spec_from_file_location("ns_score", WT / "tools/ncasi_states/ns_score.py")
NS = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(NS)
C, A, RR, R, TRK = NS.C, NS.A, NS.RR, NS.R, NS.TRK
# 23 Dec 2026: CEM slot read from runs/cem_v3 (v3 engine with treated runs); nothing else changes from sens_20261115/sens_driver.py.
_orig_overlay = NS.overlay
def _overlay(st, root, fvs_arm=None, landis_b25=True):
    r = Path(_orig_overlay(st, root, fvs_arm, landis_b25)); c = r / "cem"
    assert c.is_symlink() and c.resolve() == (NS.TR / "cem").resolve(), "cem slot not as expected"
    c.unlink(); c.symlink_to(NS.TR / "cem_v3"); return r
NS.overlay = _overlay
REG = S / "IN_SAMPLE_REGISTER_landisC1in.csv"
VIEW, BASIS, K = NS.VIEWS["c5_net"], "statewide", "a"


def tab(rows, run):
    T = pd.DataFrame([{x: y for x, y in r.items() if x != "_bt"} for r in rows]); T.insert(0, "run", run); return T


def maxdiff(r1, r2):
    d = [abs(x["MPI"] - y["MPI"]) for x, y in zip(r1, r2) if np.isfinite(x["MPI"]) and np.isfinite(y["MPI"])]
    assert [x["row"] for x in r1] == [y["row"] for y in r2]
    return dict(max_abs=float(max(d)) if d else 0.0, rows_compared=len(d))


def main():
    st = sys.argv[1].upper(); shuf = "--shuffle" in sys.argv
    assert not os.environ.get("RC_REGISTER"), "RC_REGISTER must be unset at start"
    work = S / "restricted/score_work" / st; work.mkdir(parents=True, exist_ok=True); os.chmod(work, 0o700)
    out = S / "scores" / st; out.mkdir(parents=True, exist_ok=True); t0 = time.time(); tm = {}
    log = lambda s: print(str(s)[:300], flush=True)  # noqa: E731
    acc = dict(state=st, seed=NS.SEED, draws=NS.B, ns_score_md5=hashlib.md5(Path(NS.__file__).read_bytes()).hexdigest())
    ovb = NS.overlay(st, work / "ov_base", None, True); b = NS.load(st, ovb, NS.SEED, log); tm["load"] = time.time() - t0
    for row, arm in NS.ARMS.items():      # as ns_score.main
        if st in NS.NE and (NS.NSR / arm / st / "restricted/pairs_all_default/pair_rows.csv").exists():
            bx = NS.load(st, NS.overlay(st, work / f"ov_{row}", arm, True), NS.SEED, log)
            E = dict(bx["engines"]["fvs"]); E["role"] = "member"; E["arm"] = arm; b["engines"][row] = E
            b["missing"] += [f"{row}: {m}" for m in bx["missing"] if "fvs" in m.lower()]
    NS.set_runs(ovb); sets = NS.rule_sets(st, b); tm["arms"] = time.time() - t0
    mem = list(b["members"]); aug = copy.deepcopy(sets)
    for m in mem:                           # task (c): leave-one-out ensembles, scorer tuple format (name, members, recal, how, ranked)
        aug[K]["ens"].append((f"E_state_wo_{m}", [x for x in mem if x != m], False, "mean", False))
    acc["p3_report"] = NS.attach_p3_all(st, b, aug, work / "p3", log); tm["p3"] = time.time() - t0
    ins0 = set(b["insample"])
    # ---- switch off: registered path
    r0, m0 = NS.score_view(b, sets[K], K, VIEW, BASIS); tm["base"] = time.time() - t0
    T0 = tab(r0, "base"); T0.to_csv(out / "stress_base.csv", index=False, float_format="%.6g")
    base = T0.set_index("row").MPI
    # 24 Dec 2026 supplement: the manuscript basis B1 already sets curve_rule="ageq" and ens_c5_curves="ageq", so S4 and S15 of the first
    # run equalled the base. These are the opposite settings. S19c lifts the CEM mostly-untreated-donors flag (CEM enters ensemble C5).
    alt = {"S4L": dict(curve_rule="level"), "S15X": dict(ens_c5_curves="exclude"), "S4L_S14": dict(curve_rule="level", ens_c5_curves="level")}
    AV, note = {}, {}
    for k, o in alt.items():
        try:
            v = dict(VIEW); v.update(o); rk, _ = NS.score_view(b, sets[K], K, v, BASIS); AV[k] = tab(rk, k).set_index("row").MPI
            note[k] = float((AV[k].reindex(base.index) - base).abs().max())
        except Exception as ex:  # noqa: BLE001
            log(f"{st} stress {k}: {ex!r}"); AV[k] = None; note[k] = repr(ex)[:200]
        tm[k] = time.time() - t0
    bb = copy.deepcopy(b)
    if "cem" in bb["engines"]:
        acc["cem_C5_flag_base"] = str(bb["engines"]["cem"].get("C5_flag")); bb["engines"]["cem"]["C5_flag"] = ""
        rk, _ = NS.score_view(bb, sets[K], K, VIEW, BASIS); AV["S19c"] = tab(rk, "S19c").set_index("row").MPI
        note["S19c"] = float((AV["S19c"].reindex(base.index) - base).abs().max())
    Ti = T0.set_index("row"); srows = []
    applies = lambda k, r: True  # noqa: E731
    for r in Ti.index:
        alts = {k: (float(v[r]) if v is not None and r in v.index and np.isfinite(v[r]) else None) for k, v in AV.items() if applies(k, r)}
        if not np.isfinite(Ti.loc[r, "MPI"]):
            continue
        sr = C.stress_range(float(Ti.loc[r, "MPI"]), alts)
        srows.append(dict(state=st, row=r, MPI=Ti.loc[r, "MPI"], range_lo=sr["lo"], range_hi=sr["hi"], n_alternatives=sr["n_alternatives"],
                          at_favourable_extreme=sr["at_favourable_extreme"], alternatives=";".join(sr["applied"]),
                          **{f"MPI_{k}": alts.get(k) for k in sorted(set(AV))}))
    pd.DataFrame(srows).to_csv(out / "stress.csv", index=False, float_format="%.6g")
    acc["max_abs_change_vs_base"] = note; acc["timing_s"] = {k: round(v, 1) for k, v in tm.items()}
    json.dump(acc, open(out / "checks.json", "w"), indent=1, default=str); log("DONE")


if __name__ == "__main__":
    main()
