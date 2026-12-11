from b4_osm_acd import *
import csv as _csv, shutil
G = "Garcia stand model"; GV = "tracks/trkE_garcia (fit_*.R, garcia_c2.R); fits of 7 Dec 2026 on garcia_ns_pairs.csv"
GD = H + "/jobs/garcia_ns_20261207"; GL = GD + "/logs/"; GC = GD + "/data/"
STG = H + "/jobs/ncasi_ghpush_20261209/stage/tracks/trkE_garcia/"
FILE = {"height_CR": (GC + "fit_height.rds", GD + "/code/fit_hba.R", "Dominant height Chapman-Richards difference form (Y = H - 1.3 m): Y2 = A (1 - (1 - (Y1/A)^(1/c)) exp(-b dt))^c, log A = logA_intercept + forest type group modifier; least squares by L-BFGS-B", 37851),
        "density_M0": (GC + "fit_density_M0.rds", GD + "/code/fit_density.R", "Self-thinning (spacing) equation S2^a = S1^a - (b H1)^g + (b H2)^g with S = sqrt(43560/N) ft, b = exp(b0 + modifiers); least squares on log S2; M0 base, M1 +forest type group, M2 +type group +ecoregion province", 26002),
        "density_M1": (GC + "fit_density_M1.rds", GD + "/code/fit_density.R", "as density_M0 with forest type group modifiers on b", 26002),
        "density_M2": (GC + "fit_density_M2.rds", GD + "/code/fit_density.R", "as density_M0 with forest type group and ecoregion province modifiers on b", 26002),
        "mort_M0": (GC + "fit_mort_M0.rds", GD + "/code/fit_mort.R", "Time based mortality dN/dt = -r N RD^k, RD = SDI / SDImax (brms plot SDImax), r = exp(b0 + modifiers), Euler 0.25 yr steps; least squares on log N2", 13769),
        "mort_M1": (GC + "fit_mort_M1.rds", GD + "/code/fit_mort.R", "as mort_M0 with forest type group modifiers", 13769),
        "mort_M2": (GC + "fit_mort_M2.rds", GD + "/code/fit_mort.R", "as mort_M0 with forest type group and ecoregion province modifiers", 13769),
        "fit_ba": (GC + "fit_ba.rds", GD + "/code/fit_ba.R", "Annual log basal area growth d lnBA / dt = f(lnBA, RD, RD^2, dominant height growth dh, forest type group, group x RD) by OLS (lm)", 37861),
        "fit_ba_log": (GC + "fit_ba_log.rds", GD + "/code/fit_ba_log.R", "Annual log basal area growth d lnBA / dt = f(lnBA, ln RD, dh, forest type group, group x ln RD) by OLS (lm)", 37861)}
for k in ("S0","S1","S2","S3"):
    FILE["fit_surv_" + k] = (GC + "fit_surv_%s.rds" % k, GD + "/code/fit_surv.R", "Tree level annual survival (binomial glm), model %s of S0..S3 (lnD, lnD^2, RD1, interaction terms); see fit_surv.R" % k, 630638)
pc = list(_csv.DictReader(open(OUT + "/_work/garcia_pooled_coefs.csv")))
NOTE = {"height_CR": ("fit_hba.log", "H fit conv 0, SSE 261628.67, rmse 2.63 m, bias 0.2 %"), "density_M0": ("fit_density.log", "full-sample SSE 2415.437 conv 0; a = 12 sits at the upper bound and b0 = ln(1e-4) = -9.2103 at the lower bound, so M0 is a boundary solution"),
        "density_M1": ("fit_density.log", "SSE 2415.186 conv 0; some modifiers sit at the +-3 bound"), "density_M2": ("fit_density.log", "SSE 2415.216 conv 0"),
        "mort_M0": ("fit_mort.log", "SSE 790.8456 conv 0; k = 0 sits at the lower bound, so mortality does not depend on RD in M0 (README: k = 0 with convergence code 1 refers to M1 and M2)"), "mort_M1": ("fit_mort.log", "SSE 767.8546 conv 1 (optim reported convergence code 1, iteration limit); k = 0 at the lower bound"), "mort_M2": ("fit_mort.log", "SSE 765.4774 conv 1; k = 0 at the lower bound")}
for r in pc:
    f = r["fit"]; rds, code, form, nfit = FILE[f]
    est = float(r["estimate"]); se = r["se"]
    lo = hi = ""; itype = "none (optim point estimate, no SE saved)"
    if se not in ("", "NA"):
        s = float(se); lo = "%.10g" % (est - 1.96 * s); hi = "%.10g" % (est + 1.96 * s); itype = "95% Wald (estimate +- 1.96 SE, computed here from the SE in the fitted object)"
    ex = NOTE.get(f, (None, r["extra"]))[1]
    add(G, GV, "ALL", "pooled_six_state_fit", "registered_scoring" if False else "ALL", f, r["term"], r["estimate"], "numeric", "", "calibrated", rds, lo=lo, hi=hi, itype=itype, n=nfit,
        fit="FIA public FIADB remeasurement pairs, ME NH VT MI WI MN, DESIGNCD 1, single condition plots with condition proportion >= 0.95, all visit pairs on the same plot with no treatment or disturbance after the first visit, 3 to 25 years apart (37,861 pairs)",
        deriv=form + ". Code " + code + " (md5 " + md5(code) + ").", detail="garcia_pooled_coefs_detail.csv",
        notes="%s Pooled across the six states: no per state fit exists. n_fit for the height row is the sum of the leave-one-state-out n (37,851), for density the pairs after the 0.5 percent tails trim, for mortality the mortality-only pairs (N2 <= N1), for survival the tree records (22,770 pairs, 43,505 died). SE not saved for optim fits. Unit of terms follows the model: ft, m or log scales as in the code." % ex)
# fold fits of the scored engine
fc = list(_csv.DictReader(open(OUT + "/garcia_c2_fold_coefs.csv")))
FCODE = STG + "code/garcia_c2.R"
for r in fc:
    se = r["se"]; est = float(r["estimate"]); lo = hi = ""; itype = "none (optim point estimate)"
    if se not in ("", "NA"):
        s = float(se); lo = "%.10g" % (est - 1.96*s); hi = "%.10g" % (est + 1.96*s); itype = "95% Wald (estimate +- 1.96 SE, computed here)"
    add(G, "garcia_c2.R (scored engine), fold fits re-extracted 2026-12-11", "ALL", "cross_fit_fold_%s" % r["fold"], "registered_scoring", "c2_scored_engine_" + r["component"], r["term"], r["estimate"], "numeric", "", "calibrated", OUT + "/garcia_c2_fold_coefs.csv", lo=lo, hi=hi, itype=itype, n=r["n"],
        fit="Garcia pairs of plots NOT in the scored fold (pairs outside fold %s plus pairs with no fold), pooled across six states" % r["fold"],
        deriv="fitG() of garcia_c2.R (md5 %s): Chapman-Richards height with three asymptotes by softwood, mixedwood, hardwood group (g3 from TYPGRPCD < 400, < 500, else), lm for annual ln BA growth (lb, lrd, dh, g3, g3 x lrd) and lm for annual ln N change (lrd, g3). Coefficients re-extracted on 2026-12-11 by running the unchanged fitG on each fold's training set (script _work/garcia_fold_coefs.R); the original run did not save them." % md5(FCODE),
        detail="garcia_c2_fold_coefs.csv", notes="UNVERIFIED against the original 8 Dec run beyond identical code, data and deterministic optimiser; log of the original run (garcia_engine_20261208/run.log) has summary scores only. Fold files are the registered plot-location folds (restricted, not read into output). SE is NA for the optim height parameters.")
# C2 scored pairs per state
GS = STG + "results/garcia_c2_summary.csv"
for r in _csv.DictReader(open(GS)):
    add(G, "garcia_c2.R (scored engine)", r["state"], "cross_fit", "registered_scoring", "c2_scored_engine_result", "c2_common_pairs_scored", r["n"], "integer", "pairs", "fixed_by_design", GS, n=r["n"],
        deriv="Common FIA pair set with finite observed net growth, forest type group, brms SDImax and fold; scored on net aboveground biomass growth (C2).",
        notes="Ratio model / observed mean net growth %.4f (mean model %.4f, observed %.4f Mg ha^-1 yr^-1), C2 points %.2f. README: not an MPI score; dominant height rule is the top quartile by diameter, not crown class." % (float(r["ratio"]), float(r["mean_model_net"]), float(r["mean_obs_net"]), float(r["points"])))
# detail csvs
shutil.copy(OUT + "/_work/garcia_pooled_coefs.csv", OUT + "/garcia_pooled_coefs_detail.csv")
with open(OUT + "/garcia_loso_cv_all.csv", "w", newline="") as f:
    w = _csv.writer(f); w.writerow(["fit", "state", "n", "metric_1", "metric_2", "metric_3", "metric_4", "note"])
    for fn, cols in [("fit_height_loso_cv", "rmse_m;bias_pct"), ("fit_ba_loso_cv", "rmse_BA;bias_pct"), ("fit_ba_log_loso_cv", "rmse_BA;bias_pct"), ("fit_density_loso_cv", "rmse_logS;biasN_pct;rmseN_pct;model"), ("fit_mort_loso_cv", "rmse_logN;biasN_pct;rmseN_pct;model"), ("fit_surv_loso_cv", "dev_per_tree;pred_mort;obs_mort;model;bias_pct")]:
        used(GC + fn + ".csv")
        for r in _csv.DictReader(open(GC + fn + ".csv")):
            vals = list(r.values()); keys = list(r.keys())
            w.writerow([fn, r.get("state", ""), r.get("n", ""), *[r[k] for k in keys if k not in ("state", "n")][:4], "columns after state,n: " + ";".join(k for k in keys if k not in ("state","n"))])
# ---------------- HCM2
HM = "Harvest choice (HCM2)"; HV = "HCM2 schedule (mk_schedule.py, M1 harvest choice) of 8 Dec 2026 on FVS-NE and FVS-LS runs"
TC = H + "/jobs/tech_report_20261208/trackC/"
def hc(st, grp, par, val, vt, unit, status, src, arm="default_and_recal", **kw):
    add(HM, HV, st, arm, "h2pct", grp, par, val, vt, unit, status, src, **kw)
MK = TC + "mk_schedule.py"; M1S = TC + "m1_scores.R"; RRC = TC + "removal_ratio_state_choice.csv"; SFA = TC + "state_forest_area.csv"; SSM = TC + "schedule_summary.csv"; QA = TC + "qa_summary.csv"
hc("ALL", "scenario_setting", "target_area_fraction", "0.20 of forest area per 10 year cycle = 2.0 percent per year", "categorical", "fraction per cycle", "scenario_setting", MK, notes="TARGET = 0.20; k = round(TARGET x N stands) stands per cycle; equal area stands (state forest area / frame stands).")
hc("ALL", "scenario_setting", "cycles", "cuts at cycle starts 2010, 2020, ..., 2090 (cycles 2 to 10); runs 2000 to 2100 in 10 year cycles (NumCycle 11)", "categorical", "yr", "scenario_setting", MK)
hc("ALL", "scenario_setting", "min_basal_area_for_eligibility", 11.5, "numeric", "m^2 ha^-1 (50 ft^2 ac^-1)", "fixed_by_design", MK, notes="MINBA 11.5 on the no harvest (NOH_recal) basal area at the cycle start.")
hc("ALL", "scenario_setting", "reentry_interval", "eligible only if the stand had no entry in the previous 2 cycles (c - last >= 3), i.e. 20 year re-entry", "categorical", "cycles", "fixed_by_design", MK)
hc("ALL", "scenario_setting", "reserved_exclusion", "stands with RESERVCD 1 are never eligible", "categorical", "", "fixed_by_design", MK)
hc("ALL", "scenario_setting", "stand_draw", "weighted draw without replacement, weight = M1 predicted P(any harvest) clipped at 1e-6 (Efraimidis-Spirakis keys u^(1/w)); seed 20261208 + 100 x state index + cycle (state index ME 0, NH 1, VT 2, MI 3, WI 4, MN 5)", "categorical", "", "fixed_by_design", MK, notes="numpy default_rng.")
hc("ALL", "scenario_setting", "harvest_type", "Final with probability M1 P(final | any harvest), else Partial", "categorical", "", "fixed_by_design", MK)
hc("ALL", "scenario_setting", "prescription", "FVS ThinDBH, DBH 5.0 to 999 in, cutting efficiency = removal fraction by state and type, proportional over all records, species 0", "categorical", "", "fixed_by_design", SC, notes="run_scen.keyfile: K('ThinDBH', cycle, 5.0, 999, eff, 0). The scenario keyfile carries no ESTAB NOSPROUT (run_scen.py); FVS sprouting behaviour unchanged (UNVERIFIED effect).")
hc("ALL", "scenario_setting", "arms", "default (no calibration block) and recal (study_recal block)", "categorical", "", "scenario_setting", SC)
hc("ALL", "scenario_setting", "total_frame_stands", 30400, "integer", "stands", "scenario_setting", SFA, notes="3,228 + 1,133 + 1,004 + 10,896 + 7,299 + 6,840 equal area frame stands; every stand returned code 10 with 11 summary rows (QA).")
hc("ALL", "scenario_setting", "m1_model_form", "multinom(choice ~ own + RD1 + I(RD1^2) + log(vol1) + swshare + ELEV + lh), choice in None, Partial, Final; lh = logit of the HCS probability of any harvest at the pair", "categorical", "", "calibrated", M1S, n=74059, fit="six-state harvest_pairs (public FIADB, pairs MI 15,466, WI 18,708, MN 21,860, ME 13,236, VT 2,283, NH 2,506)", deriv="nnet::multinom, maxit 500, fit on all pairs (in sample) and used only to RANK stands; coefficients in hcm2_m1_multinom_coefs.csv re-extracted 2026-12-11 by running the unchanged first lines of m1_scores.R.", detail="hcm2_m1_multinom_coefs.csv", notes="Harvest choice ranking is the in sample M1 ranking (README trkD). Frame stands take p_any and p_fin from their own pair (pair2), the previous pair (pair1) or an owner group fallback mean.")
M1C = OUT + "/hcm2_m1_multinom_coefs.csv"
for r in _csv.DictReader(open(M1C)):
    s = float(r["se"]); e = float(r["estimate"])
    hc("ALL", "m1_multinom", "%s:%s" % (r["outcome"], r["term"]), r["estimate"], "numeric", "log odds vs None", "calibrated", M1C, lo="%.10g" % (e - 1.96 * s), hi="%.10g" % (e + 1.96 * s), itype="95% Wald (estimate +- 1.96 SE, computed here)", n=r["n"], arm="M1", fit="six-state harvest_pairs, 74,059 pairs", deriv="nnet::multinom coefficient; reference level None; own reference Family.", detail="hcm2_m1_multinom_coefs.csv", notes="Re-extracted 2026-12-11; original fitted object is harvest_ns_20261207/data/harvest_multinom.rds (relation to this refit not checked, UNVERIFIED).")
STATE_ORDER = ["ME","NH","VT","MI","WI","MN"]
fa = {r["state"]: r for r in _csv.DictReader(open(SFA))}
qa = {(r["state"], r["arm"], r["scenario"]): r for r in _csv.DictReader(open(QA))}
rrc = list(_csv.DictReader(open(RRC)))
ss = list(_csv.DictReader(open(SSM)))
for si, st in enumerate(STATE_ORDER):
    hc(st, "scenario_setting", "forest_area", fa[st]["forest_area_Mha"], "numeric", "Mha", "scenario_setting", SFA, notes="EVALID %s; %s frame stands; %s ha per stand." % (fa[st]["evalid"], fa[st]["n_frame_stands"], fa[st]["ha_per_stand"]))
    hc(st, "scenario_setting", "frame_stands", fa[st]["n_frame_stands"], "integer", "stands", "scenario_setting", SFA)
    hc(st, "scenario_setting", "ha_per_stand", fa[st]["ha_per_stand"], "numeric", "ha", "scenario_setting", SFA)
    hc(st, "scenario_setting", "seed_base", 20261208 + 100 * si, "integer", "", "fixed_by_design", MK, notes="Cycle c adds c: seed = 20261208 + 100 x %d + c." % si)
    tgt = sorted({r["target_n"] for r in ss if r["state"] == st}); el = [int(r["eligible_n"]) for r in ss if r["state"] == st]
    hc(st, "scenario_setting", "stands_cut_per_cycle", tgt[0], "integer", "stands", "scenario_setting", SSM, notes="Every cycle 2010 to 2090 scheduled_n equals target_n; eligible stands per cycle range %d to %d (first cycle %d); full table in hcm2_schedule_summary.csv." % (min(el), max(el), el[0]), detail="hcm2_schedule_summary.csv")
    for r in rrc:
        if r["state"] == st:
            hc(st, "removal_fraction", "eff_" + r["choice"], r["eff"], "numeric", "fraction of stems and volume", "calibrated", RRC, fit="state median observed volume ratio by harvest type from harvest_pairs", deriv="median(ratio) of observed removal ratio among harvest pairs of the state by choice (m1_scores.R); used as ThinDBH cutting efficiency.", notes="Aggregates of FIA pairs only.")
    for arm in ("default", "recal"):
        q = qa[(st, arm, "HCM2")]
        hc(st, "scenario_check", "realized_area_cut_pct_per_yr", q["annualized_pct_per_yr"], "numeric", "percent yr^-1", "scenario_setting", QA, arm=arm, notes="Mean area cut per decade 2010 to 2090 %s percent; %s of %s stands done, error lines %s." % (q["mean_area_cut_pct_per_decade_2010_2090"], q["stands_done"], q["frame_stands"], q["runs_error_lines"]))
shutil.copy(SSM, OUT + "/hcm2_schedule_summary.csv"); used(SSM)
# No harvest scenario
for st in STATE_ORDER:
    for arm in ("default", "recal"):
        q = qa[(st, arm, "NOH")]
        add(HM, HV, st, arm, "no_harvest", "scenario_setting", "no_harvest_scenario", "NOH: no ThinDBH events; same keyfile (TimeInt 10, NumCycle 11, start 2000, RanNSeed 55329), all frame stands", "categorical", "", "scenario_setting", QA, notes="%s frame stands, %s done, error lines %s, area cut %s percent per yr. Schedule files schedule_%s.csv (md5 in md5s.json) are used only by HCM2." % (q["frame_stands"], q["stands_done"], q["runs_error_lines"], q["annualized_pct_per_yr"], st))
hc("ALL", "scenario_setting", "schedule_files", "schedule_ME.csv, schedule_NH.csv, schedule_VT.csv, schedule_MI.csv, schedule_WI.csv, schedule_MN.csv (columns STAND_ID, cycle, type, eff)", "file", "", "scenario_setting", TC + "md5s.json", notes="Stand level schedules contain stand identifiers and are not copied here; md5s in md5s.json: ME fc8f4835, MI fe8a2e7e, MN 8c62f881, NH 07f4bf86, VT 4f2fa186, WI 8d3f8222.")
