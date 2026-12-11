from b3_recal import *
# ---------------- OSM
O = "OSM"; OV = "OSM 2.26.1 Acadian variant (banner 2.26.0; binary md5 6ae5235b50019dd80fa253ed284b27c9)"
OENG = CODE + "/engines/osm/engine.yaml"; OPY = CODE + "/engines/osm/osm_engine.py"
OBIN = PME + "/me_state/v23_D/work/eng/osm/OSM.ConsoleApp"
OBGI = PME + "/me_state/v23_D/work/eng/osmwork/acd_plt_cn_lookup_with_bgi_csi.csv"
OXW = PME + "/me_state/v23_D/work/eng/osmwork/acadian_species_crosswalk.csv"
def o(st, par, val, vt, unit, status, src, grp="config", arm="continuous", scen="registered_scoring", **kw):
    add(O, OV, st, arm, scen, grp, par, val, vt, unit, status, src, **kw)
for st in ("ME","NH","VT"):
    sens = "" if st == "ME" else " NH and VT are labelled sensitivity runs outside the Acadian calibration domain; they enter no ensemble."
    o(st, "binary", OBIN, "file", "", "fixed_by_design", OBIN, notes="md5 6ae5235b50019dd80fa253ed284b27c9 (engines.yaml osm.binary_md5; asserted at every run)." + sens)
    o(st, "variant", "Acadian", "categorical", "", "fixed_by_design", OPY, notes="Run as 'OSM.ConsoleApp Acadian run.osmc'. Variants available: Acadian, NL, CAN (engines.yaml).")
    o(st, "cycle_years", "YPC = n and YEARS = 2n with n = round(REMPER) per pair (pair runs); hindcast continuous arm 55 years in 5 year cycles", "categorical", "yr", "fixed_by_design", OPY, grp="cycle", notes="run_pairs_treelist.osm_chunk calls OE.run_osm(osm, work, branches, 2n, n, (0,1)); docstring of osm_engine.py gives 55 years in 5 year cycles for the continuous run. Scenario runs use the segmented mode: one run per 5 year segment. Statewide P5 and C1 settings not read in detail.")
    o(st, "stand_list", "Plots 1; Zone ME (hard coded, also for NH and VT); Management None; PoorSite 0", "categorical", "", "fixed_by_design", OPY, grp="site")
    o(st, "mortality_scalar_env_OSM_MORT_SCALAR", 1.0, "numeric", "ratio", "default", OPY, grp="mortality", notes="Registered continuous arm asserts OSM_MORT_SCALAR unset (1 = released behaviour); the cross-fit mortality scalars are applied in post-processing only (see calibration_scalar rows).")
    o(st, "species_crosswalk", OXW, "file", "", "fixed_by_design", OXW, grp="species", notes="md5 973eec6704576d56a14dc32a7fe2685f. FIA SPCD to OSM_AD_CmdKey; In Model = 0 and unmapped species to OS (softwood) or OH (hardwood).")
    o(st, "ingrowth_rule", "not exposed", "categorical", "", "not_recorded", OPY, grp="ingrowth", notes="OSM ingrowth is internal to the closed OSM.ConsoleApp; no ingrowth setting is passed in the run file (recruits appear as new TreeIDs and are counted as eng_ingr). Looked in osm_engine.py, run_pairs_treelist osm_chunk, engines.yaml, ENGINE_SETUP.md.")
    o(st, "calibration", "as shipped (no local calibration)", "categorical", "", "default", OENG, grp="calibration", notes="Acadian calibration base ME, NB, NS, PEI, QC; overlap with the scored pairs unknown (ENGINE_SETUP.md).")
# BGI
o("ME", "BGI_table", OBGI, "file", "", "default", OBGI, grp="site", notes="md5 393658e9a6fb933d3f518af135b328a3 (engines.yaml bgi_me_md5). Lookup by PLT_CN, then by FIA plot location key median, then the median of frame plots; values are integers. Table has 17,326 plot rows.")
o("ME", "BGI_summary", "n 12763 positive BGI; min 1310; p05 3110; p25 3795; median 4125; mean 4092.49; p75 4459; p95 4944; max 5555", "vector_summary", "OSM biomass growth index", "default", OBGI, grp="site", deriv="Summary of the BGI column of the lookup (aggregate only, computed 2026-12-11 on firebreather).", notes="LAT and LON columns exist in the file and were not read.")
for st in ("NH","VT"):
    o(st, "BGI", 3500, "integer", "OSM biomass growth index", "fixed_by_design", ENGY, grp="site", scen="registered_scoring", arm="continuous_sensitivity", deriv="Variant default 'Biomass Growth Index. Variant default = 3500' assigned to every plot (no BGI exists outside Maine).", notes="engines.yaml osm.bgi_default 3500; run_treelist_state.py sets bmap for every t1_id to this value. Sensitivity only.")
o("ME", "BGI_fill_rule", "PLT_CN lookup, else median BGI of lookup plots with the same FIA location key, else median of the frame", "categorical", "", "fixed_by_design", OPY, grp="site")
# ---------------- AcadianGY 14.1
A1 = "AcadianGY 14.1"; A1V = "FVS-ACD 14.1 (AcadianGY 14.1 R release, holoros/fvs-acd main 14aceae); stack AcadianGY_13.1.r + model_b0b1b2.r + AcadianGY_14.0.4.r + AcadianGY_14.1.r"
P141 = CODE + "/engines/acd141/acd141_pairs.R"; C141 = CODE + "/engines/acd141/acd141_chunk.R"; Y141 = CODE + "/engines/acd141/engine.yaml"
LD = PME + "/engines_ext/fvs-acd/engine/load_acd141.R"
def a1(st, par, val, vt, unit, status, src, grp="config", scen="registered_scoring", arm="acd_v141", **kw):
    add(A1, A1V, st, arm, scen, grp, par, val, vt, unit, status, src, **kw)
for st in ("ME","NH","VT"):
    dom = "in domain" if st == "ME" else "out of calibration domain, labelled sensitivity (csi 14 m, no new inputs)"
    a1(st, "region", "ME", "categorical", "", "fixed_by_design", P141, grp="site", notes="make_stand(stand.id, csi, elev, region = 'ME', esi = NA). Domain: " + dom + ".")
    a1(st, "csi_m", 14.0, "numeric", "m", "fixed_by_design", Y141, grp="site", notes="engine.yaml csi_m: benchmark value where no ESI was available; below the 14.0.4 BAI target calibration range of CSI 15.6 to 21.2 m. esi NA. Elevation = FIA ELEV x 0.3048 m.")
a1("ME", "ESI", "NA (not used)", "categorical", "", "fixed_by_design", P141, grp="site", notes="14.1 P5 used csi 14 m and no ESI (PLAN.md section 2 note).")
for st in ("ME","NH","VT"):
    a1(st, "use.ingrowth", "TRUE", "boolean", "", "fixed_by_design", P141, grp="ingrowth", notes="make_ops(use.ingrowth = TRUE). Shipped 13.1 base default is TRUE with ingrowth.min.dbh 3.0 and ingrowth.thrshld 0.")
    a1(st, "ingrowth.min.dbh", 5.0, "numeric", "cm", "fixed_by_design", P141, grp="ingrowth", notes="Shipped default 3.0 cm (13.1 make_ops). acd141_chunk.R header: ingrowth at 5.0 cm times 2.5.")
    a1(st, "ingrowth.thrshld", 0, "numeric", "probability", "fixed_by_design", P141, grp="ingrowth", notes="Shipped default 0 in 13.1 (0.95 in the 14.3 production file).")
    a1(st, "ingrowth.mult", 2.5, "numeric", "x", "fixed_by_design", P141, grp="ingrowth", default="1", notes="OPS0$ingrowth.mult <- 2.5; 13.1 file comment: default 1, about 2.5x was the v12.11 flat factor.")
    a1(st, "use.cap.dbh / use.cap.ht", "TRUE / TRUE (max.dbh 200 cm, max.height 50 m refilled for NA)", "categorical", "", "fixed_by_design", P141, grp="caps")
    a1(st, "linked mortality", "use.linked.mortality TRUE; linked.mortality.mode L2; linked.stage3.species.re TRUE; coef v14_coef_bundle_2026-09-08.rds md5 4740de88af8231677d828dec8e5b753c", "categorical", "", "fixed_by_design", P141, grp="mortality", notes="Shipped 14.0.4 default for use.linked.mortality is FALSE (env LINKED unset).")
    a1(st, "use.dba.v1404", "TRUE", "boolean", "", "fixed_by_design", P141, grp="growth", notes="14.0.4 BAI target on.")
    a1(st, "use.smalltree.dg", "FALSE", "boolean", "", "fixed_by_design", P141, grp="growth")
    a1(st, "use.lsdg.v141 (L) and use.thin.v141 (T)", "TRUE and TRUE; v141.coef.file v141_option3_offline_coefs_r5_2026-09-23.rds md5 c8f02f5841e98b93cb532b6fa9b1fc51; v141.rel.cap 2.9848; v141.d.lo 12.7 and v141.d.hi 15.0 (overlay defaults)", "categorical", "", "fixed_by_design", P141, grp="growth", notes="Shipped overlay defaults are FALSE. L and T fitted on Maine CTRN and BAXTER installations; increments used FIA plots among other data (Kuehne et al. 2022), overlap with scored pairs likely, unverified.")
    a1(st, "ddbh.standcon", "use.ddbh.standcon TRUE; lo 0.35; hi 0.45; qmin 18 cm", "categorical", "", "fixed_by_design", P141, grp="growth")
    a1(st, "use.mortcal", "FALSE (ACD_MORT_MULT = 1, mort.mult 1)", "categorical", "", "fixed_by_design", P141, grp="mortality", notes="Cross-fit survivor mortality scalar is applied in post-processing only.")
    a1(st, "annual_steps / start year", "nyears = cycle (round(REMPER)) annual steps from INVYR1; stand.managed FALSE", "categorical", "yr", "fixed_by_design", P141, grp="cycle", notes="Statewide P5 path (acd141_chunk.R): 5 year snapshots k = 0..10 from each plot's own INVYR on the 2006 evaluation (evalid 230601), no harvest.")
a1("ME", "B0NEW_B1NEW_B2NEW", "-1.88365516930746; 0.497878016309701; -0.0293425859449079", "vector_summary", "diameter increment coefficients", "default", LD, grp="growth", notes="Set by load_acd141.R (benchmark_ddbh = TRUE) to the values of the 16 Oct 2026 cross-version benchmark launcher.")
a1("ME", "engine_file_md5s", "13.1 5894df60; model_b0b1b2 bb51eead; 14.0.4 61f95d99; 14.1 0bf27dde; loader aa7baea2", "categorical", "", "fixed_by_design", Y141, grp="engine", notes="Full md5 in engine.yaml pins; loader asserts them.")
a1("ME", "bau_fia_matched_k_r", 2.221898, "numeric", "x", "calibrated", PME + "/tracks/acd143/AMENDMENT_A3_statewide_cardinal_20261203.md", grp="scenario_setting", scen="h2pct", deriv="Removal fraction multiplier of bau_fia_matched used by the original acd141 run_treelist.py gate run (k_r 2.221898); k_a 0.3403079492160131.", notes="Value read in the A3 amendment line describing the acd141 gate (first 20 stands). The acd141 calibration source file was not read (UNVERIFIED). Registered scenario is not the 2.0% h2pct arm; scenario label approximate.")
# ---------------- AcadianGY 14.3
A3 = "AcadianGY 14.3"; A3V = "production AcadianGY.R (AcadianV12.5.1) with 14.3 switches, holoros/fvs-acd origin/production/14.3-f53216b head 15ae8256cde5b5267141756b2f6315f62e085f27; engine md5 b137017bd29697712dff17a5423e9026"
ENG3 = H + "/jobs/acd143_2006start_20261207/engine/AcadianGY.R"
P143 = PME + "/tracks/acd143/engines/acd143/acd143_pairs.R"; C143 = H + "/jobs/acd143_2006start_20261207/code/a3/acd143_state_chunk.R"
PRE3 = PME + "/tracks/acd143/PREREG_acd143.md"; DEV3 = PME + "/tracks/acd143/DEVIATIONS.md"; A3A = PME + "/tracks/acd143/AMENDMENT_A3_statewide_cardinal_20261203.md"
PLAN3 = H + "/jobs/acd143_2006start_20261207/PLAN.md"
def a3(st, par, val, vt, unit, status, src, grp="config", scen="registered_scoring", arm="A0", **kw):
    add(A3, A3V, st, arm, scen, grp, par, val, vt, unit, status, src, **kw)
SW = [("use.treemort.v143", "TRUE", "FALSE", "14.3 annual tree mortality hazard (ACD143_MORT=1)"),
      ("use.treemort.v143.cut", "TRUE", "FALSE", "14.3 years-since-cut term in the hazard (ACD143_CUT=1)"),
      ("use.dg.v143", "TRUE", "FALSE", "14.3 diameter increment (ACD143_DG=1); needs ESI and juris"),
      ("use.dht.v143", "TRUE", "FALSE", "14.3 height increment (ACD143_DHT=1); needs ESI")]
for par, val, dflt, d in SW:
    a3("ME", par, val, "boolean", "", "fixed_by_design", P143, grp="switch", default=dflt, deriv=d + ". Arm A0 primary: all four 14.3 components on.", notes="Shipped default of make_ops in the 14.3 file is %s (14.1 stack has no such switch). Switch values from PREREG_acd143.md section 2 and acd143_pairs.R mk(); sensitivity arms S1 (mortality only), S2 (dg and dht only), S3 (default lref ln 5) not run in the registered row." % dflt)
a3("ME", "treemort.v143.lref", 0, "numeric", "ln(years)", "fixed_by_design", P143, grp="switch", default="1.6094379124341003 (log 5)", notes="ln 1 yr for annual steps; the shipped default log(5) is S3 sensitivity only.")
a3("ME", "sdimax.brms", "per stand from me_sdib_base.csv (trees ha^-1 at 25.4 cm); NA falls back to the Weiskittel and Kuehne (2019) equation", "categorical", "trees ha^-1", "fixed_by_design", P143, grp="site", default="NA", notes="Statewide coverage 5,051 of 5,340 plots (2006 evaluation), 6,202 of 6,963 in the A2 frame; missing left NA (D12), not imputed.")
a3("ME", "eco.l3", "per stand CEC Level 3 code from me_pltcn_eco.csv", "categorical", "", "fixed_by_design", P143, grp="site", default="NA", notes="Hazard eco term knows 3.4.3, 4.1.2, 5.1.3, 5.1.6, 5.2.3, 5.3.1, 8.1.1, 8.1.8, 8.1.9; unlisted codes (Maine 8.1.7) take 0 (PREREG).")
a3("ME", "juris", "ME", "categorical", "", "fixed_by_design", P143, grp="site", default="NA (NA or unlisted takes ME)")
a3("ME", "csi_m", "FIA SICOND x 0.3048 where SIBASE 50, else 14.0 m", "categorical", "m", "fixed_by_design", PREREG if False else PRE3, grp="site", notes="Deviation D1 and D15. 14.1 used csi 14.0 m everywhere; acd142 showed the csi choice moves C2 RMSE 1.4445 vs 1.4535.")
a3("ME", "esi", "per stand from esi_by_pltcn / csimap_*_esi.csv; stand$esi set after make_stand", "categorical", "m", "fixed_by_design", P143, grp="site", default="NA", notes="make_stand has no esi argument in this file; dg and dht v143 silently fall back when esi is not finite. 2006 evaluation: ESI 5,340 of 5,340 plots (3,116 public, 1,810 true, 414 fallback 14).")
a3("ME", "use.ingrowth", "TRUE", "boolean", "", "fixed_by_design", P143, grp="ingrowth", default="FALSE", notes="Shipped make_ops default FALSE in the 14.3 file (TRUE in the 13.1 base of the 14.1 stack).")
a3("ME", "ingrowth.min.dbh", 5.0, "numeric", "cm", "fixed_by_design", P143, grp="ingrowth", default="3.0", notes="Same as 14.1 (5.0 cm).")
a3("ME", "ingrowth.thrshld", 0, "numeric", "probability", "fixed_by_design", P143, grp="ingrowth", default="0.95", notes="Shipped default 0.95 in the 14.3 file, 0 in the 14.1 stack; both registered runs use 0.")
a3("ME", "ingrowth.mult", "not available in the 14.3 production file (multiplier 1 by omission)", "categorical", "x", "not_recorded", ENG3, grp="ingrowth", notes="14.1 uses 2.5. DEVIATIONS D3 and D14: the production file has no ingrowth.mult, standcon, linked L2 mortality, use.thin.v141 or stand.managed. grep count of 'ingrowth.mult' in AcadianGY.R md5 b137017b = 0. Status not_recorded because the effective multiplier is 1 by absence, not a stored value.")
for par, v141, v143 in [("use.linked.mortality (linked L2 mortality)", "TRUE", "absent"), ("use.dba.v1404 (14.0.4 BAI target)", "TRUE", "absent"), ("use.lsdg.v141 (L) and use.thin.v141 (T)", "TRUE", "absent"), ("use.ddbh.standcon", "TRUE (0.35, 0.45, qmin 18)", "absent"), ("ingrowth.mult", "2.5", "absent"), ("stand.managed / tst", "FALSE / NA in C2, per stand in treated", "absent; thin.year = -tst0 in pairs; thin.year active at scenario cuts in statewide (D13)")]:
    a3("ME", "removed_vs_14.1: " + par, v143, "categorical", "", "fixed_by_design", DEV3, grp="diff_vs_14.1", notes="14.1 value: %s; 14.3 value: %s. Source DEVIATIONS.md D3, D13, D14 and PREREG section 1." % (v141, v143))
a3("ME", "make_ops_default_diff", "use.ingrowth default TRUE (14.1 base 13.1) vs FALSE (14.3); ingrowth.thrshld default 0 vs 0.95; ingrowth.min.dbh 3.0 both; cap defaults TRUE both", "categorical", "", "default", ENG3, grp="diff_vs_14.1", notes="Compared by reading make_ops in AcadianGY_13.1.r (line 3348) and AcadianGY.R (line ~3000). Full line diff of the two engine stacks not made (4,406 line file vs a four file stack).")
a3("ME", "start_year", "2006 evaluation (evalid 230601), calendar year = INVYR + offset, series 2006 to 2024", "categorical", "calendar year", "fixed_by_design", PLAN3, grp="cycle", notes="PLAN.md: 14.3 P5 on the same ME_p5 inventory as 14.1 (eval_year 2006); the 14.3 no harvest +95% is from 652 Tg on the 2006 evaluation frame while 14.1 +26% is from 762 Tg with 2025 start labels (addendum2). 3,498 stands, csi from SICOND, ESI, sdib, L3 by maps. Pair runs: INVYR1, annual steps for round(REMPER) years.")
a3("ME", "steps", "annual steps; 5 year snapshots k = 0..10 in the statewide chunk runner", "categorical", "yr", "fixed_by_design", C143, grp="cycle")
a3("ME", "caps_and_multipliers", "use.cap.dbh TRUE, use.cap.ht TRUE; max.dbh 200 cm, max.height 50 m; ddbh.mult = dht.mult = mort.mult = 1", "categorical", "", "fixed_by_design", P143, grp="caps")
a3("ME", "bau_fia_matched_k_r", 2.173223, "numeric", "x", "calibrated", A3A, grp="scenario_setting", scen="h2pct", deriv="Removal fraction multiplier calibrated by the T5 rule: pilot k_r 1, first run k_r 2.139209 (missed R* by -1.54 percent), secant run k_r 2.173223 accepted (miss -0.028 percent; target R* 0.012620646080628106 of 762.430 Tg, FIA harvested area 121890.832863468 ha per year).", notes="Statewide set on Cardinal (2025 frame, 3,565 stands); D20: P1 C1, P4 and P5 use the second run. Scenario label approximate: bau_fia_matched is a harvest scenario, not the 2.0 percent h2pct run (no 2.0 percent run exists for these engines, addendum2).")
for st in ("NH","VT"):
    a3(st, "csi_m", 14.0, "numeric", "m", "fixed_by_design", DEV3, grp="site", arm="A1_sensitivity", notes="D4: NH and VT csi 14 m; ESI is the CONUS v9na 30 m product at fuzzed public positions (D5), SDImax follows the Maine L3 x type lookup (D6). Sensitivity, not scored as MPI.")
# LOO
LOO = H + "/jobs/ncasi_ghpush_20261209/stage7/tracks/trkJ_acd143_leave_one_out/code/driver_loo.py"
LOOR = H + "/jobs/ncasi_ghpush_20261209/stage7/tracks/trkJ_acd143_leave_one_out/README.md"
a3("ME", "leave_one_out_ensemble_rule", "E_state_wo_<member> = equal weight mean of the other members; members fvs, osm, acd141 (slot holds 14.3), cem, landis, cbm_gated, cbm_af, fia_curves", "categorical", "", "fixed_by_design", LOO, grp="ensemble", arm="R3_loo", notes="Driver: ns_score.main order, rule set a, common (statewide) basis, view c5_net, seed 20261103, 1,000 draws, row shuffle seed 11 check (max abs MPI 0.0). Base rows reproduce R3 exactly. README: E_state 76.05 (73.23 to 78.56), without FVS 69.64 (66.81 to 72.24).")
a3("ME", "scoring_seed_draws", "seed 20261103; 1,000 bootstrap draws by plot", "categorical", "", "fixed_by_design", LOO, grp="ensemble", arm="R3_loo")
