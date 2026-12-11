# Track A report (parameter registry, 2026-12-11)

Output: /home/aaron/jobs/param_registry_20261211/trackA/rows_trackA.csv (694 rows). Detail files in the same folder.

## Rows per model

- AcadianGY 14.1: 49
- AcadianGY 14.3: 29
- FVS default: 132
- FVS recalibrated: 123
- Garcia stand model: 232
- Harvest choice (HCM2): 98
- OSM: 31

## Rows per model and state

| model | state | rows |
|---|---|---|
| AcadianGY 14.1 | ME | 21 |
| AcadianGY 14.1 | NH | 14 |
| AcadianGY 14.1 | VT | 14 |
| AcadianGY 14.3 | ME | 27 |
| AcadianGY 14.3 | NH | 1 |
| AcadianGY 14.3 | VT | 1 |
| FVS default | ME | 22 |
| FVS default | MI | 22 |
| FVS default | MN | 22 |
| FVS default | NH | 22 |
| FVS default | VT | 22 |
| FVS default | WI | 22 |
| FVS recalibrated | ALL | 6 |
| FVS recalibrated | ME | 17 |
| FVS recalibrated | MI | 22 |
| FVS recalibrated | MN | 22 |
| FVS recalibrated | NH | 17 |
| FVS recalibrated | VT | 17 |
| FVS recalibrated | WI | 22 |
| Garcia stand model | ALL | 226 |
| Garcia stand model | ME | 1 |
| Garcia stand model | MI | 1 |
| Garcia stand model | MN | 1 |
| Garcia stand model | NH | 1 |
| Garcia stand model | VT | 1 |
| Garcia stand model | WI | 1 |
| Harvest choice (HCM2) | ALL | 32 |
| Harvest choice (HCM2) | ME | 11 |
| Harvest choice (HCM2) | MI | 11 |
| Harvest choice (HCM2) | MN | 11 |
| Harvest choice (HCM2) | NH | 11 |
| Harvest choice (HCM2) | VT | 11 |
| Harvest choice (HCM2) | WI | 11 |
| OSM | ME | 13 |
| OSM | NH | 9 |
| OSM | VT | 9 |

## Not found (status not_recorded)

- OSM | ME | ingrowth_rule | OSM ingrowth is internal to the closed OSM.ConsoleApp; no ingrowth setting is passed in the run file (recruits appear as new TreeIDs and are counted as eng_ingr). Looked in osm_engine.py, run_pairs_treelist osm_chunk, en
- OSM | NH | ingrowth_rule | OSM ingrowth is internal to the closed OSM.ConsoleApp; no ingrowth setting is passed in the run file (recruits appear as new TreeIDs and are counted as eng_ingr). Looked in osm_engine.py, run_pairs_treelist osm_chunk, en
- OSM | VT | ingrowth_rule | OSM ingrowth is internal to the closed OSM.ConsoleApp; no ingrowth setting is passed in the run file (recruits appear as new TreeIDs and are counted as eng_ingr). Looked in osm_engine.py, run_pairs_treelist osm_chunk, en
- AcadianGY 14.3 | ME | ingrowth.mult | 14.1 uses 2.5. DEVIATIONS D3 and D14: the production file has no ingrowth.mult, standcon, linked L2 mortality, use.thin.v141 or stand.managed. grep count of 'ingrowth.mult' in AcadianGY.R md5 b137017b = 0. Status not_rec
- FVS default | ME | fitting_data_of_variant_equations | ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, a
- FVS default | NH | fitting_data_of_variant_equations | ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, a
- FVS default | VT | fitting_data_of_variant_equations | ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, a
- FVS default | MI | fitting_data_of_variant_equations | ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, a
- FVS default | WI | fitting_data_of_variant_equations | ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, a
- FVS default | MN | fitting_data_of_variant_equations | ENGINE_SETUP.md and MODEL_DOCUMENTATION.md state the fitting data behind the NE and LS variant equations is not recorded (LS large tree DG is Deo and Froese 2013, FIA based). Looked in ENGINE_SETUP.md, trackA_facts.md, a
- FVS recalibrated | ALL | fold_sizes | Number of plots or pairs per fold not found in rc_scalars.csv, six_state_scalars.csv, PREREG or DEVIATIONS; folds from inputs/<ST>/restricted/folds (restricted).
- Garcia stand model | ALL | per_state_parameter_estimates | All Garcia fits are pooled over six states with modifiers for forest type group (and ecoregion province in density M2 and mortality M2); only leave-one-state-out errors exist per state (garcia_loso_cv_all.csv). Cross-fit

## Other gaps and caveats

- Cardinal connection dropped on the first calls and worked after a test call; Cardinal files used (read only): Cardinal s41/fvs plan, amendments, driver, split and by-state fit files (md5 listed below).
- OSM ingrowth and calibration internals: closed binary, no settings passed.
- AcadianGY 14.1 versus 14.3: switch and ops differences recorded from the wrapper files and make_ops defaults; no line by line diff of the engine stacks.
- 14.3 per species and coefficient tables (v143 hazard, dg, dht) are inside AcadianGY.R and were not extracted as rows.
- Garcia fold coefficients (garcia_c2_fold_coefs.csv) and HCM2 M1 coefficients (hcm2_m1_multinom_coefs.csv) were re-extracted on 2026-12-11 by running the unchanged fit code; marked UNVERIFIED against the original runs.
- Statewide FVS P5 runner (sw_fvs_p5.sh) and statewide OSM and AcadianGY P5 settings were not read in detail.
- Fold scalars are fitted on the FVS default arm; the registered SDIMAX/FIXMORT arm (fvs_ncasi_recal) is a separate row set.
- Doc versus file: docs and ENGINE_SETUP.md call the registered arm 'SDIMAX x1.3, FIXMORT 0.0100'; the file also sets PU 95 (PMSDIU), kB 1 and the full fvs-modern calibrated block, and fa is an annual proportion converted to 1-(1-fa)^n per cycle.

## Content inventory (every source file read, with md5)

| host | file | md5 |
|---|---|---|
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_PLAN_20261015.md | 05ecb04f223a5205d7fcd1a0b2778165 |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_PLAN_AMEND2_20261015.md | e9ab0aae7476807b3313e52d64efffec |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvsmr_run_20261015e.py | 769527f602ecd64ee9e8e34713d42865 |
| firebreather | /home/aaron/jobs/acd143_2006start_20261207/PLAN.md | cc236f402056e5d3221917cd5df90415 |
| firebreather | /home/aaron/jobs/acd143_2006start_20261207/code/a3/acd143_state_chunk.R | b778541ab04045766b4e1448df59d6d6 |
| firebreather | /home/aaron/jobs/acd143_2006start_20261207/engine/AcadianGY.R | b137017bd29697712dff17a5423e9026 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_ba.rds | 034fb7a5baeac78dc43c772791fedef4 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_ba_log.rds | b34410252af5557dc8db84502b6dd0ab |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_ba_log_loso_cv.csv | 961313258dffa2c679fde967353fc772 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_ba_loso_cv.csv | 3b3e3beed274451b7b29c0ec5d7d2031 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_density_M0.rds | 5247a8a3d525d1d21fe0a932c0f794e3 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_density_M1.rds | 3b84988b914aa35dec0504e76820118a |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_density_M2.rds | 6dbd3ac3410487816a3b3894e6fd8768 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_density_loso_cv.csv | 0a82d8d6666b1a9ae5a42e9029ec550f |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_height.rds | c60df1bb2a4c2362bcac114434f016a2 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_height_loso_cv.csv | e3c3d3da57a64a96ce7aa822226ebfe4 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_mort_M0.rds | 7d77c28baaeefddebb295db260f8bb20 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_mort_M1.rds | b3d8e6561fb519a9da09ac314c57cff1 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_mort_M2.rds | cc20c691486b5d4273d09b0b135ff368 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_mort_loso_cv.csv | b40b6acac832e651dac604c32ebd1b99 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_surv_S0.rds | 5ccb58a42248db7bf1d5e4f802cc58a1 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_surv_S1.rds | fa2e6565a4557185e35b57f914b38eb0 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_surv_S2.rds | 3589e1cf2f09c6480183e206d211cfd3 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_surv_S3.rds | e19a331b5a9fb550db20f1dfdbaa3d2f |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/data/fit_surv_loso_cv.csv | 12d730387e76f9739e5db20fe0c8d439 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_ba.log | 38d1a1c7ef3e2c314a38789486f6b875 |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkE_garcia/results/garcia_c2_summary.csv | 5a49702860b377030f5cb828feebd44f |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage7/tracks/trkJ_acd143_leave_one_out/code/driver_loo.py | ece577e5eccfdd5017e7ff81e53821d3 |
| firebreather | /home/aaron/jobs/param_registry_20261211/trackA/garcia_c2_fold_coefs.csv | cbdfce95bbc0b93348568a57309f32be |
| firebreather | /home/aaron/jobs/param_registry_20261211/trackA/hcm2_m1_multinom_coefs.csv | 753da96ea6d705ee5ed01947335867c2 |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/m1_scores.R | fc7029e378a383a31025ec4acf577b25 |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/md5s.json | f949015e83edaea6f2e9c21d2632df2d |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/mk_schedule.py | ba58748e68f5bbc26c1de1a54433db0f |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/qa_summary.csv | 0bd01120bd9247213f4bb7d4aa3186b8 |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/removal_ratio_state_choice.csv | 966c6ac738dfc40a4e6509ca6cd210f4 |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/run_scen.py | 12faa3d4935451b04ec18be0372faf9e |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/schedule_summary.csv | a17e44e6c51e1c0d97603f712946bd0f |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/state_forest_area.csv | 1c7bacaf2b00816b5a0f0194dd3f673b |
| firebreather | /home/aaron/perseus_me/code/config/ncasi_rc/engines.yaml | cf28d8744d80daf1cb7986a61a48b302 |
| firebreather | /home/aaron/perseus_me/code/engines/acd141/acd141_pairs.R | 71542315caf1b6d30d1e31f117fdd62b |
| firebreather | /home/aaron/perseus_me/code/engines/acd141/engine.yaml | 008951d138ad5d038a4ce43819208dfa |
| firebreather | /home/aaron/perseus_me/code/engines/fvs/pairs.py | bb3f8f8b6472cb95c438870aabd6edbf |
| firebreather | /home/aaron/perseus_me/code/engines/fvs/run_gate.py | c2f18191c3245de9e357f6093e183231 |
| firebreather | /home/aaron/perseus_me/code/engines/fvs/run_hindcast.py | 0795f4e448dad94c23f9590cdf754160 |
| firebreather | /home/aaron/perseus_me/code/engines/osm/engine.yaml | 9b23f4890bb881c0e5e05c0b8d617917 |
| firebreather | /home/aaron/perseus_me/code/engines/osm/osm_engine.py | 91aa4a370aa9f64495b7cc7b593b0e82 |
| firebreather | /home/aaron/perseus_me/code/tools/ncasi_rc/eng/run_treelist_state.py | 24e6f1c4e783c0446e6385bb901544dd |
| firebreather | /home/aaron/perseus_me/engines_ext/fvs-acd/engine/AcadianGY_13.1.r | 5894df6013c701d09e7ba67ba6c2f090 |
| firebreather | /home/aaron/perseus_me/engines_ext/fvs-acd/engine/load_acd141.R | aa7baea21c65b05fa0b3198d9d681df8 |
| firebreather | /home/aaron/perseus_me/me_state/v23_D/work/eng/osm/OSM.ConsoleApp | 6ae5235b50019dd80fa253ed284b27c9 |
| firebreather | /home/aaron/perseus_me/me_state/v23_D/work/eng/osmwork/acadian_species_crosswalk.csv | 973eec6704576d56a14dc32a7fe2685f |
| firebreather | /home/aaron/perseus_me/me_state/v23_D/work/eng/osmwork/acd_plt_cn_lookup_with_bgi_csi.csv | 393658e9a6fb933d3f518af135b328a3 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/deliver_final/tables/rc_scalars.csv | 5384654bcd76b41255670146ec610f53 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/engines/ENGINE_SETUP.md | 27533a64c1c3d753e338b80798530bd3 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/engines/pulled/calkw_ls.txt | f515d9811cbbd883bfa65a483667f0ba |
| firebreather | /home/aaron/perseus_me/ncasi_rc/engines/pulled/calkw_ne.txt | 71f62152f461cefd836bf6a6ad669ecf |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/ME/restricted/pairs_std/trees_built.csv | 6362761c46a036573e9524e1c2f81d38 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/MI/restricted/pairs_std/trees_built.csv | 2342962a66a7972aa62f845325ab101d |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/MN/restricted/pairs_std/trees_built.csv | 6c3e75184c58f274905739de21b3aec2 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/NH/restricted/pairs_std/trees_built.csv | a7c2b62c00f71dd88583afb93243b18f |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/VT/restricted/pairs_std/trees_built.csv | 40efa904b412a2c3646713c7980402ae |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/WI/restricted/pairs_std/trees_built.csv | 7aba9a08c1284c45c90e57a790eb2d93 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/runs/fvs/ME/restricted/pairs_hold_study_recal/run_meta.json | cc538080bfab5cb378bbef92e6470be9 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/runs/fvs/MI/restricted/pairs_hold_study_recal/run_meta.json | 26b95b99d327a0b9f9d7253968f56991 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/runs/fvs/MN/restricted/pairs_hold_study_recal/run_meta.json | 109d7c190f0fafbddafaf9cc7f0fa51e |
| firebreather | /home/aaron/perseus_me/ncasi_rc/runs/fvs/NH/restricted/pairs_hold_study_recal/run_meta.json | 7a4cb2a5df7f696837c9a1bf11e5d07e |
| firebreather | /home/aaron/perseus_me/ncasi_rc/runs/fvs/VT/restricted/pairs_hold_study_recal/run_meta.json | b7f7d11962a98fbcc5209034e50ba030 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/runs/fvs/WI/restricted/pairs_hold_study_recal/run_meta.json | 6f4f0860fbb5b11f285757e428d2f0c7 |
| firebreather | /home/aaron/perseus_me/tracks/C/config/fvs/study_recal_chosen_20261015.csv | ee99c734edac4fd82c0aa7acabafac32 |
| firebreather | /home/aaron/perseus_me/tracks/acd143/AMENDMENT_A3_statewide_cardinal_20261203.md | f13eed5ad3d0173d30bc4a21ece3b652 |
| firebreather | /home/aaron/perseus_me/tracks/acd143/DEVIATIONS.md | d6cab91a8a0c9c76ec28a05a7899e13e |
| firebreather | /home/aaron/perseus_me/tracks/acd143/PREREG_acd143.md | 6a572aa34bc26bc0564df07bf13be934 |
| firebreather | /home/aaron/perseus_me/tracks/acd143/engines/acd143/acd143_pairs.R | 5b0cbd79968bfc5f55d71db52e131503 |

Files written by this track: rows_trackA.csv, fvs_calibrated_block_detail.csv, garcia_pooled_coefs_detail.csv, garcia_c2_fold_coefs.csv, garcia_loso_cv_all.csv, hcm2_m1_multinom_coefs.csv, hcm2_schedule_summary.csv, REPORT.md, _work/ (scripts).

## Additional files read (context, not the direct source of a row)

| host | file | md5 |
|---|---|---|
| firebreather | /home/aaron/jobs/tech_report_20261208/trackA_facts.md | 16a2cf351dcc77b2d1406c0333c48d17 |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage6/docs/MODEL_DOCUMENTATION.md | edb796ac6888a2b0692de5a5e829b7f3 |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage6/docs/scenario-tracks-20261209-addendum.md | ad8cd023cdaf6503a22a4d72374efada |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage7/docs/scenario-tracks-20261209-addendum2.md | baef0685bef3d0ce8ecb8c32609e966a |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage4/docs/scenario-tracks-20261209.md | 0423ff7048eb74a2ffd81dae3dbc3055 |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/README.md | a2b441864a7d8891255731de25f65dda |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkE_garcia/README.md | d16cfc69383e801e5a1a83b3e9761bfa |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage7/tracks/trkJ_acd143_leave_one_out/README.md | 264769f804a2ab17ef02259e361f1a1d |
| firebreather | /home/aaron/perseus_me/ncasi_rc/docs_PREREG_R1.md | 8d4964a38dc01c5cf73ce16d5ddb747b |
| firebreather | /home/aaron/perseus_me/ncasi_rc/DEVIATIONS.md | f9c3dbd54d133605082a262f1a017093 |
| firebreather | /home/aaron/perseus_me/ncasi_rc/inputs/INPUTS_REPORT.md | d5216611121a7ec912c3e5ee3759e71a |
| firebreather | /home/aaron/perseus_me/ncasi_rc/engines/ENGINE_SETUP.md | 27533a64c1c3d753e338b80798530bd3 |
| firebreather | /home/aaron/jobs/acd143_2006start_20261207/out/ANALYSIS.txt | 1523d6fa427493fa6b49fee993cce7ef |
| firebreather | /home/aaron/jobs/acd143_2006start_20261207/PLAN.md | cc236f402056e5d3221917cd5df90415 |
| firebreather | /home/aaron/perseus_me/tracks/acd143/PREREG_acd143.md | 6a572aa34bc26bc0564df07bf13be934 |
| firebreather | /home/aaron/perseus_me/tracks/acd143/DEVIATIONS.md | d6cab91a8a0c9c76ec28a05a7899e13e |
| firebreather | /home/aaron/perseus_me/tracks/acd143/AMENDMENT_A3_statewide_cardinal_20261203.md | f13eed5ad3d0173d30bc4a21ece3b652 |
| firebreather | /home/aaron/jobs/mike_scenarios_20261207/gen_scenarios.py | bd1895b9ec93a154a8e4c422f4301bdf |
| firebreather | /home/aaron/perseus_me/code/engines/fvs/README.md | b2baf5abca45b87e949a7dbe79ccd28f |
| firebreather | /home/aaron/perseus_me/tracks/C/config/fvs/arms.yaml | ce287a9a1bd00d0dce6b1eb2301ae4f4 |
| firebreather | /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkE_garcia/code/garcia_c2.R | 9a038a5ddb481cfec6921fa8693f5b7a |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_ba.log | 38d1a1c7ef3e2c314a38789486f6b875 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_density.log | f77dd3636ca5a6967bfa1e2621f1ab15 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_mort.log | b8f841966bb95c42cf5174253535476e |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_hba.log | eef836eaaa49bb239e9910a4c0f29087 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_surv.log | 07b56074acfac67a68a6ce97909bcf70 |
| firebreather | /home/aaron/jobs/garcia_ns_20261207/logs/fit_ba_log.log | dafddafc29cc723e2a8349a643e7449e |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/m1_scores.R | fc7029e378a383a31025ec4acf577b25 |
| firebreather | /home/aaron/jobs/tech_report_20261208/trackC/mk_schedule.py | ba58748e68f5bbc26c1de1a54433db0f |
| firebreather | /home/aaron/perseus_me/code/engines/acd141/acd141_chunk.R | 65c884b5773bab1333550dad3256159f |
| firebreather | /home/aaron/perseus_me/engines_ext/fvs-acd/engine/AcadianGY_14.0.4.r | 61f95d99f896e8e513930d6e33a7391a |
| firebreather | /home/aaron/perseus_me/engines_ext/fvs-acd/engine/AcadianGY_14.1.r | 0bf27dde81240e6bdf59c9a90f0051bd |
| firebreather | /home/aaron/perseus_me/engines_ext/fvs-acd/engine/AcadianGY_13.1.r | 5894df6013c701d09e7ba67ba6c2f090 |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_PLAN_AMEND1_20261015.md | c8f32e8c945e074177b6a69a7a7b3a46 |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_split_20261015.csv | e3d7eb99250487b7a96ad8510350288a |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_fit_chosen_by_state_20261015.csv | d4ae33b95d52c5a1cc80fcd52e7c7088 |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_grid_summary_20261015.csv | e3d483eb019c9c43cf9706b52ba8dbf5 |
| cardinal | /fs/scratch/PUOM0008/crsfaaron/ncasi_gates_20261015/s41/fvs/fvs_mortrecal_chosen_20261015.csv | ee99c734edac4fd82c0aa7acabafac32 |

Note: the Cardinal fit-by-state file gives the fit subsample size per state (ME 1500, NH 709, VT 608, MI 1501, WI 1500, MN 1499) used in n_fit of the registered arm rows.
