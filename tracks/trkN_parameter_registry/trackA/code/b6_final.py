from b5_garcia_hcm import *
import collections
for st in STATES:
    fd("FVS default", st, "default", "registered_scoring", "calibration", "fitting_data_of_variant_equations", "not recorded", "categorical", "", "not_recorded", ENGSETUP, notes="ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, arms.py.")
add("FVS recalibrated", VER_FB, "ALL", "cross_fit", "registered_scoring", "calibration_scalar", "fold_sizes", "not recorded", "categorical", "plots", "not_recorded", SCAL, notes="Number of plots or pairs per fold not found in rc_scalars.csv, six_state_scalars.csv, PREREG or DEVIATIONS; folds from inputs/<ST>/restricted/folds (restricted).")
add("Garcia stand model", GV, "ALL", "per_state", "registered_scoring", "calibration", "per_state_parameter_estimates", "not fitted per state", "categorical", "", "not_recorded", GL + "fit_ba.log", notes="All Garcia fits are pooled over six states with modifiers for forest type group (and ecoregion province in density M2 and mortality M2); only leave-one-state-out errors exist per state (garcia_loso_cv_all.csv). Cross-fit fold coefficients were re-extracted, not originally saved.")
add("AcadianGY 14.1", A1V, "ME", "acd_v141", "registered_scoring", "ingrowth", "ingrowth_species_composition_and_height_parameters", "engine internal (Li et al. 2011 ingrowth model in AcadianGY_13.1.r)", "categorical", "", "default", H + "/perseus_me/engines_ext/fvs-acd/engine/AcadianGY_13.1.r", notes="ingrowth.comp.spp and ingrowth.prob.parms tribbles are in the engine file (lines about 2514 to 2535 in the 14.3 file); not copied (per species table).")
write()
cnt = collections.Counter((r["model"], r["state"]) for r in rows)
mc = collections.Counter(r["model"] for r in rows)
with open(OUT + "/REPORT.md", "w") as f:
    f.write("# Track A report (parameter registry, 2026-12-11)\n\nOutput: %s/rows_trackA.csv (%d rows). Detail files in the same folder.\n\n## Rows per model\n\n" % (OUT, len(rows)))
    for m, n in sorted(mc.items()): f.write("- %s: %d\n" % (m, n))
    f.write("\n## Rows per model and state\n\n| model | state | rows |\n|---|---|---|\n")
    for (m, s), n in sorted(cnt.items()): f.write("| %s | %s | %d |\n" % (m, s, n))
    nr = [r for r in rows if r["status"] == "not_recorded"]
    f.write("\n## Not found (status not_recorded)\n\n")
    for r in nr: f.write("- %s | %s | %s | %s\n" % (r["model"], r["state"], r["parameter"], r["notes"][:220]))
    f.write("\n## Other gaps and caveats\n\n- Cardinal connection dropped on the first calls and worked after a test call; Cardinal files used (read only): Cardinal s41/fvs plan, amendments, driver, split and by-state fit files (md5 listed below).\n- OSM ingrowth and calibration internals: closed binary, no settings passed.\n- AcadianGY 14.1 versus 14.3: switch and ops differences recorded from the wrapper files and make_ops defaults; no line by line diff of the engine stacks.\n- 14.3 per species and coefficient tables (v143 hazard, dg, dht) are inside AcadianGY.R and were not extracted as rows.\n- Garcia fold coefficients (garcia_c2_fold_coefs.csv) and HCM2 M1 coefficients (hcm2_m1_multinom_coefs.csv) were re-extracted on 2026-12-11 by running the unchanged fit code; marked UNVERIFIED against the original runs.\n- Statewide FVS P5 runner (sw_fvs_p5.sh) and statewide OSM and AcadianGY P5 settings were not read in detail.\n- Fold scalars are fitted on the FVS default arm; the registered SDIMAX/FIXMORT arm (fvs_ncasi_recal) is a separate row set.\n- Doc versus file: docs and ENGINE_SETUP.md call the registered arm 'SDIMAX x1.3, FIXMORT 0.0100'; the file also sets PU 95 (PMSDIU), kB 1 and the full fvs-modern calibrated block, and fa is an annual proportion converted to 1-(1-fa)^n per cycle.\n\n## Content inventory (every source file read, with md5)\n\n| host | file | md5 |\n|---|---|---|\n")
    for p, (h, m) in sorted(inventory.items()): f.write("| %s | %s | %s |\n" % (h, p, m))
    f.write("\nFiles written by this track: rows_trackA.csv, fvs_calibrated_block_detail.csv, garcia_pooled_coefs_detail.csv, garcia_c2_fold_coefs.csv, garcia_loso_cv_all.csv, hcm2_m1_multinom_coefs.csv, hcm2_schedule_summary.csv, REPORT.md, _work/ (scripts).\n")
print(len(rows)); print(sorted(cnt.items()))
