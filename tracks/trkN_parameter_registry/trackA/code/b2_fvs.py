from b1_helpers import *
import json, pandas as pd
VER_FB = "fvs-modern 9c99ff1 firebreather build (FVSne ba9d0fa463c3bcc8d2e7e57d84310965, FVSls 14d60c05d23c9c7ee400d5922699d1dc); pinned Cardinal bin-v1_20260906 from fvs-modern 895f5aa (FVSne d764e6776d57d0e626cd2d447c4dad70, FVSls 7a4883c13ba1dd99547215c83ec1d647)"
ENGY = CODE + "/config/ncasi_rc/engines.yaml"
RUNTL = CODE + "/tools/ncasi_rc/eng/run_treelist_state.py"
PAIRS = CODE + "/engines/fvs/pairs.py"
ARMS = CODE + "/engines/fvs/arms.py"
RUNGATE = CODE + "/engines/fvs/run_gate.py"
RUNHC = CODE + "/engines/fvs/run_hindcast.py"
HCCFG = RC + "/runs/cfg/h1_fvs_rc.yaml"
ENGSETUP = RC + "/engines/ENGINE_SETUP.md"
VAR = {"ME":"NE","NH":"NE","VT":"NE","MI":"LS","WI":"LS","MN":"LS"}
BINFB = {"NE":"/home/aaron/jobs/fvs-build-9c99ff1/bin-v1_9c99ff1_fb/FVSne","LS":"/home/aaron/jobs/fvs-build-9c99ff1/bin-v1_9c99ff1_fb/FVSls"}
BINFBMD5 = {"NE":"ba9d0fa463c3bcc8d2e7e57d84310965","LS":"14d60c05d23c9c7ee400d5922699d1dc"}
BINPIN = {"NE":"d764e6776d57d0e626cd2d447c4dad70","LS":"7a4883c13ba1dd99547215c83ec1d647"}
def fd(model, st, arm, scen, grp, par, val, vt, unit, status, src, **kw):
    add(model, VER_FB, st, arm, scen, grp, par, val, vt, unit, status, src, **kw)
M = "FVS default"
for st in STATES:
    v = VAR[st]
    meta = RC + "/runs/fvs/%s/restricted/pairs_hold_study_recal/run_meta.json" % st
    mj = json.load(open(meta))
    tb = RC + "/inputs/%s/restricted/pairs_std/trees_built.csv" % st
    mind = pd.read_csv(tb, usecols=["DIA"]).DIA.min()
    fd(M, st, "default", "ALL", "variant", "fvs_variant", v, "categorical", "", "fixed_by_design", RUNTL, deriv="NE variant for ME NH VT, LS variant for MI WI MN (run_treelist_state.py NE_STATES, LS_STATES).")
    fd(M, st, "default", "ALL", "binary", "binary_firebreather", BINFB[v], "file", "", "fixed_by_design", meta, notes="md5 %s read from run_meta.json (binary_md5); firebreather build used for the report-card pair runs and the scenario runs because the pinned Cardinal binary stops with Illegal instruction (exit 132) on firebreather (no AVX)." % mj["binary_md5"])
    assert mj["binary_md5"] == BINFBMD5[v]
    fd(M, st, "default", "ALL", "binary", "binary_pinned_md5", BINPIN[v], "categorical", "", "fixed_by_design", ENGY, notes="Pinned Cardinal binary (bin-v1_20260906, fvs-modern 895f5aa); not runnable on firebreather. LS firebreather build equals pinned on 38 of 40 MI pairs, 2 differ up to 4.1% (ENGINE_SETUP.md); NE build equals pinned to 1e-16 on 40 Maine pairs.")
    fd(M, st, "default", "registered_scoring", "keywords", "calibration_keywords", "none", "categorical", "", "default", PAIRS, deriv="Arm default adds no calibration block (arms.keywords returns empty string for arm default).", notes="The documentation statement 'no calibration keywords' is confirmed by arms.py keywords().")
    fd(M, st, "default", "registered_scoring", "keywords", "NOTRIPLE", "on", "categorical", "", "fixed_by_design", PAIRS, notes="Written in the pair runner keyword extras (run_pair).")
    fd(M, st, "default", "registered_scoring", "keywords", "TREELIST/DATABASE", "TREELIST 0; DATABASE DSNOUT fvsout.db TREELIDB 2", "categorical", "", "fixed_by_design", PAIRS, notes="Output tree list per cycle read from FVS_TreeList.")
    fd(M, st, "default", "registered_scoring", "cycle", "cycle_length_years", "max(1, round(REMPER)) per pair", "categorical", "yr", "fixed_by_design", PAIRS, notes="cycle_of(remper) = max(1, int(round(remper))); TIMEINT 0 n; one FVS cycle per pair (num_cycles 1).")
    fd(M, st, "default", "registered_scoring", "cycle", "num_cycles", 1, "integer", "", "fixed_by_design", PAIRS)
    fd(M, st, "default", "registered_scoring", "cycle", "start_year", "INVYR1 of each pair (inventory year of the first visit)", "categorical", "calendar year", "fixed_by_design", PAIRS, notes="inv_year = int(r.INVYR1).")
    fd(M, st, "default", "registered_scoring", "tree_input", "tree_record_convention", "t1 live FIA trees, one record per tree, tree_count = TPA_UNADJ, species = FIA SPCD mapped by resolve_fvs_code(use_spctrn=True, other_fallback=True), DIA clipped at 99.9 in, HT missing -> 0, CR missing -> 50 (flagged missing), records sorted with site species first; trees with no FVS code are held static", "categorical", "", "fixed_by_design", PAIRS, notes="Records stay one to one with the t1 tree list; no regeneration or ingrowth added in pair runs; aboveground biomass per record scaled by the NSVB ratio emulator exp(b ln(D2/D1) + c ln(H2/H1)).")
    fd(M, st, "default", "registered_scoring", "tree_input", "min_tree_dia_in", repr(float(mind)), "numeric", "in", "fixed_by_design", tb, deriv="Minimum DIA over all tree records of the state's built pair tree list (aggregate only).", notes="Tree table is trees_built.csv of the common pair set; targets use live trees of 1.0 in and larger.")
    fd(M, st, "default", "registered_scoring", "site", "site_index_si_med", mj["si_med"], "numeric", "ft", "fixed_by_design", meta, notes="State level fill value: median of SICOND_FVS > 0 over the full state pair table; used when a pair's SICOND_FVS is missing or <= 0. Otherwise the pair's own SICOND_FVS is passed as site_index. Species and base age of SICOND_FVS not recorded in the files read (UNVERIFIED).")
    fd(M, st, "default", "registered_scoring", "site", "stand_age_age_med", mj["age_med"], "numeric", "yr", "fixed_by_design", meta, notes="State level fill value: median STDAGE > 0; used when the pair's STDAGE is missing or <= 0.")
    fd(M, st, "default", "registered_scoring", "site", "other_stand_settings", "aspect = ASPECT else 0; slope = SLOPE else 5; elevation ft = ELEV else 1000; forest_type = FORTYPCD when present; site species SISP_FVS else -9", "categorical", "", "fixed_by_design", PAIRS)
    fd(M, st, "default", "registered_scoring", "growth", "fvs_gregdg_greghg_env", "unset (FVS_GREGDG and FVS_GREGHG removed from the environment)", "categorical", "", "fixed_by_design", PAIRS)
    fd(M, st, "default", "registered_scoring", "regeneration", "hindcast_regeneration", "ESTAB NOSPROUT END; no regeneration or ingrowth keywords", "categorical", "", "fixed_by_design", RUNHC, notes="Hindcast chains (run_hindcast.py): one FVS cycle per remeasurement period round(REMPER), NOTRIPLE, tree records one to one.")
    fd(M, st, "default", "registered_scoring", "cycle", "statewide_gate_cycles", "2 cycles of 5 years from the current evaluation conditions (CYCLES, CYLEN = 2, 5)", "categorical", "yr", "fixed_by_design", RUNGATE, notes="Statewide C1 and gate runs (run_gate.py), totals expanded by the FIA design. The statewide P5 path uses sw_fvs_p5.sh (not read in detail).")
# scenario settings common to all states (default arm)
SC = "/home/aaron/jobs/tech_report_20261208/trackC/run_scen.py"
GEN = "/home/aaron/jobs/mike_scenarios_20261207/gen_scenarios.py"
for scen in ("no_harvest", "h2pct"):
    sname = "NOH" if scen == "no_harvest" else "HCM2"
    for st in STATES:
        add(M, VER_FB, st, "default", scen, "scenario_setting", "keyword_file", "StdIdent; Database DSNIn FVS_Data.db with StandSQL and TreeSQL from FVS_StandInit and FVS_TreeInit; Summary 2; TimeInt 0 10; NumCycle 11; RanNSeed 55329; SpGroup HW (14 common hardwood codes); no calibration keywords" + ("" if scen == "no_harvest" else "; one ThinDBH record per scheduled cycle"), "categorical", "", "scenario_setting", SC, notes="keyfile() of run_scen.py (scenario %s, arm default). Start year 2000 (INV_YEAR), 11 cycles of 10 years to 2100, FFE off. Binary %s." % (sname, BINFB[VAR[st]]))
        add(M, VER_FB, st, "default", scen, "scenario_setting", "TimeInt_NumCycle_start_year", "TimeInt 10 yr; NumCycle 11; start 2000; output to 2100", "categorical", "yr", "scenario_setting", SC)
