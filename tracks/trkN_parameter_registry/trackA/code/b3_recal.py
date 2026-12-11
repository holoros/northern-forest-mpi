from b2_fvs import *
import csv as _csv, re as _re
R = "FVS recalibrated"
CH = PME + "/tracks/C/config/fvs/study_recal_chosen_20261015.csv"
SCAL = RC + "/deliver_final/tables/rc_scalars.csv"
CARD = "/fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/"
CM = dict(plan="05ecb04f223a5205d7fcd1a0b2778165", am1="c8f32e8c945e074177b6a69a7a7b3a46", am2="e9ab0aae7476807b3313e52d64efffec", run="769527f602ecd64ee9e8e34713d42865", bystate="d4ae33b95d52c5a1cc80fcd52e7c7088", gsum="e3d483eb019c9c43cf9706b52ba8dbf5", split="e3d7eb99250487b7a96ad8510350288a", hold="055f993bd7fcb2eaccdeb19ad29d6b91")
def rr(st, arm, scen, grp, par, val, vt, unit, status, src, **kw):
    add(R, VER_FB, st, arm, scen, grp, par, val, vt, unit, status, src, **kw)
# ---- cross-fitted gross growth scalars
sc = list(_csv.DictReader(open(SCAL)))
for r in sc:
    if r["row"] != "fvs_recal": continue
    for k in (1, 2):
        rr(r["state"], "cross_fit_fold_%d" % k, "registered_scoring", "calibration_scalar", "gross_growth_scalar", r["scalar_fold%d" % k], "numeric", "ratio (observed / FVS gross growth, ratio of sums)", "calibrated", SCAL, default="1", itype="bootstrap draw SD in notes", fit="FIA remeasured common pairs of the state, plot-location fold %d (two folds by plot, seed 20261105, stratified by forest type group)" % k,
           deriv="Ratio of sums of observed to FVS default gross growth on the fold %d common pairs (target fixed per engine: gross growth for FVS, docs_PREREG_R1.md amendment item 1); applied in post-processing to FVS gross growth of the OTHER fold's plots with net = gross - mortality; refit inside every bootstrap draw (scorer, 1,000 draws, seed 20261103)." % k,
           notes="bootstrap draw SD of the fold %d scalar = %s; p2_recal %s, p5_recal %s. Fold sizes not recorded in the files read; state common pair set (facts) ME 7,510 NH 1,383 VT 1,188 MI 9,224 WI 10,230 MN 13,005. Fold scalars are fitted on the FVS default arm (not the registered SDIMAX arm). Rows of rc_scalars.csv equal scores/six_state_scalars.csv (same md5 5384654b)." % (k, r["draw_sd_fold%d" % k], r["p2_recal"], r["p5_recal"]))
for r in sc:
    if r["row"] == "fvs_recal": continue
    mod = "OSM" if r["row"] == "osm_recal" else "AcadianGY 14.1"
    for k in (1, 2):
        add(mod, "OSM 2.26.1" if mod == "OSM" else "AcadianGY 14.1", r["state"], "cross_fit_fold_%d" % k, "registered_scoring", "calibration_scalar", "survivor_mortality_scalar", r["scalar_fold%d" % k], "numeric", "ratio (observed / model survivor mortality, ratio of sums)", "calibrated", SCAL, default="1", itype="bootstrap draw SD in notes", fit="Maine common pairs, plot-location fold %d" % k,
            deriv="One survivor mortality scalar per fold, ratio of sums on that fold's common pairs, applied to the other fold's plots in post-processing (docs_PREREG_R1.md amendment item 1: OSM and AcadianGY 14.1 take a survivor mortality scalar).",
            notes="row %s; bootstrap draw SD %s; P2 and P5 recalibration not evaluated (no gross/mortality split stored) so p2_recal and p5_recal are False." % (r["row"], r["draw_sd_fold%d" % k]))
# ---- registered arm settings
ch = list(_csv.DictReader(open(CH)))
NFIT = {"ME":1500,"NH":709,"VT":608,"MI":1501,"WI":1500,"MN":1499}
FITHALF = {"ME":3720,"NH":709,"VT":608,"MI":4568,"WI":5169,"MN":6544}
HOLD = {"ME":3790,"NH":674,"VT":580,"MI":4656,"WI":5061,"MN":6461}
def setting_rows(row, st, arm):
    pref = "NE" if row["variant"] == "ne" else "LS"
    units = {"kB":("multiplier on every calibrated MORTMULT (background mortality) and a species 0 MORTMULT record","x"),
             "PL":("PMSDIL, lower SDI line onset (SDIMAX keyword field 5)","percent of SDImax"),
             "PU":("PMSDIU, upper SDI line (SDIMAX keyword field 6)","percent of SDImax"),
             "kS":("multiplier on every species SDIMAX value of the calibrated block","x"),
             "fa":("annual density independent mortality proportion added by FIXMORT (all species, all DBH, mode 1, point code 0)","proportion yr^-1")}
    for p in ("kB","PL","PU","kS","fa"):
        d = {"kB":"1","PL":"55","PU":"85","kS":"1","fa":"0"}[p]
        status = "calibrated"
        rr(st, arm, "registered_scoring", "calibration_keyword", p, row[p], "numeric", units[p][1], status, CH, default=d, n=NFIT[st] if st in NFIT else "",
           fit="fit half of the NCASI s41 FIA remeasured pairs (md5 of pair_id first 8 hex digits even = fit), stratified subsample of up to 1,500 pairs per state by t1 AGB class (seed 20261016)",
           deriv="Grid search on the fit subsample: minimise Jv = mean over states of the class mortality loss J (mean over four t1 AGB classes of (ln(FVS mort / obs mort))^2) among settings with gate excess Gv = 0 (else min Gv); ties to kS nearest 1, then smallest fa, then smallest kB, then PL and PU nearest 55/85 (PLAN and AMEND2 pre-registered 15 Oct 2026; driver fvsmr_run_20261015e.py md5 769527f6).",
           notes="%s. Grid 3 (AMEND2) selected this row: kB 1, PL 55, PU in {85, 95}, kS in {1.0, 1.1, 1.2, 1.3}, fa in {0, .0025, .005, .0075, .01, .0125, .015}. Chosen-file columns Gv=%s Jv=%s (variant objective). Setting file md5 ee99c734 equals the Cardinal s41 copy. %s" % (units[p][0], row["Gv"], row["Jv"], ("Selected value equals the default (null knob); default PMSDIL 55 and PMSDIU 85 are the values the plan states for the FVS SDIMAX keyword." if p in ("kB","PL") else "")))
for row in ch:
    if row["scope"] == "variant":
        for st in (["ME","NH","VT"] if row["variant"] == "ne" else ["MI","WI","MN"]):
            setting_rows(row, st, "study_recal")
    else:
        setting_rows(row, row["state"], "study_recal_state")
for st in STATES:
    v = "ne" if VAR[st]=="NE" else "ls"
    vr = [r for r in ch if r["variant"]==v and r["scope"]=="variant"][0]
    for nm, val, vt, u, deriv in [
        ("objective_Gv", vr["Gv"], "numeric", "ln ratio", "Variant gate excess: max over the variant's states of max(0, |ln r| - ln(upper band)) over gross, mortality, net (1.15) and dense stand gross growth (1.25 / 0.80); on the fit subsample."),
        ("objective_Jv", vr["Jv"], "numeric", "squared ln ratio", "Variant class loss: mean over states of the mean over four t1 AGB classes [0,100) [100,200) [200,250) [250,inf) Mg ha^-1 of (ln(FVS mortality / observed mortality))^2."),
        ("fit_half_pairs", FITHALF[st], "integer", "pairs", "Fit half of the state's common pairs by the md5(pair_id) parity split (counts from fvs_mortrecal_split_20261015.csv)."),
        ("holdout_pairs", HOLD[st], "integer", "pairs", "Holdout half on which C2 and P2 of the registered arm are scored (equals the formal holdout list).")]:
        rr(st, "study_recal", "registered_scoring", "calibration_objective" if nm.startswith("obj") else "fit_data", nm, val, vt, u, "calibrated" if nm.startswith("obj") else "fixed_by_design", CH, deriv=deriv, notes="Objective values from study_recal_chosen_20261015.csv (variant row); split counts from Cardinal %sfvs_mortrecal_split_20261015.csv md5 %s." % (CARD, CM["split"]))
# FIXMORT cycle proportion
for st in STATES:
    rr(st, "study_recal", "registered_scoring", "calibration_keyword", "FIXMORT_cycle_proportion", "1 - (1 - fa)^n, n = the pair's own cycle length (round(REMPER)); one FIXMORT record per cycle dated at the cycle start", "categorical", "proportion per cycle", "fixed_by_design", CARD + "fvsmr_run_20261015e.py", host="cardinal", smd5=CM["run"], notes="fixmort_lines(fa, n, ncyc, y0): FIXMORT fields date, species 0, proportion p, DBH 0.0 to 999.0, mode 1, point code 0. fa units are annual proportion; p for fa 0.01 and n 5 is 0.0490099501. Hindcast runner writes the same record per cycle with that cycle's length (run_hindcast.py).")
# per state scenario recal arm
for scen in ("no_harvest", "h2pct"):
    for st in STATES:
        vr = [r for r in ch if r["variant"]==("ne" if VAR[st]=="NE" else "ls") and r["scope"]=="variant"][0]
        rr(st, "recal", scen, "scenario_setting", "recal_arm_keywords", "calibrated block (fvs-modern Bayes calkw) with MORTMULT x kB=%s plus species 0 record, SDIMAX x kS=%s, SDIMAX PMSDIL=%s PMSDIU=%s, FIXMORT fa=%s as 1-(1-fa)^10 per 10 year cycle dated 2000, 2010, ..., 2100" % (vr["kB"], vr["kS"], vr["PL"], vr["PU"], vr["fa"]), "categorical", "", "scenario_setting", SC, notes="gen_scenarios.calblock(variant, state) = arms.keywords('study_recal', v, state, calkw, rows, INV_YEAR 2000, NC+1 = 11, TI 10). Per variant row (not the per state Lake States fallback). Same TimeInt 10, NumCycle 11, RanNSeed 55329 as the default arm.")
# calibrated block summary and detail
DET = []
for v in ("ne","ls"):
    p = RC + "/engines/pulled/calkw_%s.txt" % v
    used(p); mdv = md5(p)
    cnt = {}
    for ln in open(p):
        ln = ln.rstrip("\n")
        if not ln.strip(): continue
        kw = ln[:10].strip(); f = [ln[i:i+10].strip() for i in range(10, 70, 10)]
        cnt[kw] = cnt.get(kw, 0) + 1
        DET.append(dict(variant=v.upper(), keyword=kw, field1=f[0], field2=f[1], field3=f[2], field4=f[3], field5=f[4], field6=f[5]))
    vr = [r for r in ch if r["variant"]==v and r["scope"]=="variant"][0]
    for kw, n in cnt.items():
        for st in (["ME","NH","VT"] if v=="ne" else ["MI","WI","MN"]):
            rr(st, "study_recal", "registered_scoring", "calibrated_base_block", "%s_records" % kw, n, "vector_summary", "records", "calibrated", p, default="1 for MORTMULT and BAIMULT (multiplier 1 = shipped equations)" if kw in ("MORTMULT","BAIMULT") else "",
               fit="fvs-modern Bayesian posterior median multipliers fitted to the variant's region (upstream calibration, no plot list recorded; labeled in sample unknown)",
               deriv="Count of %s keyword records in calkw_%s.txt (md5 %s); FvsConfigLoader(variant, 'calibrated') block, base of the registered study_recal arm. Species level values in the detail file; study_recal multiplies MORTMULT by kB and SDIMAX by kS." % (kw, v, mdv),
               detail="fvs_calibrated_block_detail.csv", notes="Plan text (fvs_mortrecal_PLAN) gives NE MORTMULT 84 and SDIMAX 85, LS MORTMULT 61 and SDIMAX 53; counts here are from the file. BAIMULT (growth multipliers) are present in the block and untouched by the study recal. Source json md5 (arms.yaml): ne e8f0c9ea15b0c733691e70772a59eeec, ls a7645db0 (fm_frame ls.json; firebreather ls.json is 4a3a82b1 so the block cannot be rebuilt on firebreather).")
with open(OUT + "/fvs_calibrated_block_detail.csv", "w", newline="") as f:
    w = _csv.DictWriter(f, fieldnames=list(DET[0].keys())); w.writeheader(); w.writerows(DET)
# grid definition
for nm, val in [("grid1", "kB {1.0,1.5,2.0,2.5,3.0,3.5,4.0,5.0} x PL {55,65,75} x PU {85,90,95} x kS {1.0,1.25,1.5} (216 per variant)"),
                ("grid2_amend1", "kB {1.0,2.0,3.0} x PL {20,25,30,35,40,45} x PU {85,90,95} x kS {1.0,1.1,1.2,1.25,1.35} (270 per variant)"),
                ("grid3_amend2", "kB 1 x PL 55 x PU {85,95} x kS {1.0,1.1,1.2,1.3} x fa {0,0.0025,0.005,0.0075,0.01,0.0125,0.015} (56 per variant)")]:
    rr("ALL", "study_recal", "registered_scoring", "calibration_grid", nm, val, "categorical", "", "fixed_by_design", CARD + "fvs_mortrecal_PLAN_AMEND2_20261015.md", host="cardinal", smd5=CM["am2"], notes="Selection over the union of all three grids; PLAN md5 %s, AMEND1 %s, AMEND2 %s; GRID, GRID2 and GRID3 constants in fvsmr_run_20261015e.py md5 %s." % (CM["plan"], CM["am1"], CM["am2"], CM["run"]))
rr("ALL", "study_recal", "registered_scoring", "calibration_scalar", "FIXMORT_SDIMAX_multipliers_summary", "NE: SDIMAX x1.3, FIXMORT fa 0.01 per year; LS: SDIMAX x1.1, FIXMORT fa 0.01 per year", "categorical", "", "calibrated", CH, notes="Confirms the doc statement (1.3 Northeast, 1.1 Lake States, FIXMORT 0.01). Units: fa is an ANNUAL proportion converted to a per cycle proportion 1-(1-fa)^n; the doc and ENGINE_SETUP.md write 'FIXMORT 0.0100' without units. The registered arm also changes PU to 95 and adds the base block (MORTMULT, BAIMULT, SDIMAX per species).")
rr("ALL", "study_recal", "registered_scoring", "calibration_scalar", "loss_and_selection", "Gate excess Gv (primary) then class mortality loss Jv", "categorical", "", "fixed_by_design", CARD + "fvs_mortrecal_PLAN_20261015.md", host="cardinal", smd5=CM["plan"], notes="Gate bands: gross, mortality, net ratio 0.85 to 1.15; gross growth at t1 AGB >= 200 Mg ha^-1 within 0.80 to 1.25. The cross-fit scalar arm uses a ratio of sums, not this loss.")
