# Track B parameter registry report (extracted 2026-12-11)

Output: `rows_trackB.csv` (910 rows, schema columns in SCHEMA.md order), detail CSVs `detail_*.csv`, staged read-only copies of source files under `_src/` (aggregate files only; no plot coordinates, plot ids or per plot records), `inventory.json`, builders `build_*.py`.

## Rows per model and state

| model                      |   ALL |   ME |   MI |   MN |   NH |   VT |   WI |
|:---------------------------|------:|-----:|-----:|-----:|-----:|-----:|-----:|
| CBM-CFS3 (FVS curves)      |     0 |   49 |   44 |   49 |   44 |   44 |   45 |
| CBM-CFS3 (Gompertz curves) |     0 |    1 |   41 |   41 |    1 |    1 |   41 |
| CEM                        |    32 |   34 |   34 |   34 |   34 |   34 |   34 |
| FIA yield curves           |    19 |   20 |   20 |   20 |   20 |   20 |   20 |
| LANDIS-II                  |     0 |   41 |   19 |   19 |   18 |   18 |   19 |

Rows by status

| status           |   rows |
|:-----------------|-------:|
| fixed_by_design  |    293 |
| default          |    223 |
| scenario_setting |    189 |
| calibrated       |    163 |
| not_recorded     |     42 |

## Detail files

- `detail_cbm_af_gompertz_fits.csv`: 195 rows, columns state, FTG, STK, level, n, alpha, beta, k, rmse, r2 ...
- `detail_cbm_af_preset_activity.csv`: 236 rows, columns state, kind, owner, system, ftg, a, b, note
- `detail_cbm_af_vol_to_biomass.csv`: 39 rows, columns state, FTG, species, level, a, b, n, vstar_over_v_at_50, vstar_over_v_at_100, vstar_over_v_at_200 ...
- `detail_cbm_gated_disturbance_events_summary.csv`: 24 rows, columns state, scenario, disturbance_type, n_rows, sum_target_ha, min_year, max_year
- `detail_cbm_gated_species_map.csv`: 58 rows, columns state, user_species, default_species
- `detail_cbm_gated_yield_curves_tabulated.csv`: 165 rows, columns state, forest_type, ecoregion, owner, leading_species, v0, v1, v2, v3, v4 ...
- `detail_cem_state_constants.csv`: 36 rows, columns state, constant, value, source
- `detail_fia_curves_cell_fits.csv`: 2292 rows, columns state, scope, cell_key, ft_group, prov_code, owner, response, A, k, p ...
- `detail_landis_species_data.csv`: 117 rows, columns state, SpeciesCode, LeafLongevity, WoodDecayRate, MortalityCurve, GrowthCurve, LeafLignin, ShadeTolerance, FireTolerance, Longevity ...
- `detail_landis_sppecoregion.csv`: 552 rows, columns state, Year, EcoregionName, SpeciesCode, ProbEstablish, ProbMortality, ANPPmax, BiomassMax

## Not found (status not_recorded rows)

- CBM-CFS3 (FVS curves) | chapman_richards_b0 | states ME,NH,VT,MI,WI,MN: Chapman-Richards form vol = b0 (1 - exp(-b1 age))^b2 (nlsLM) is in trkC c_fit_sit.R, which runs the registered NCASI builder (md5 af95202619a1353c5d9b31bd0a9fbc61); coefficients per stratum were not found. Looked in: Cardinal ncasi_cem_yield/output/2x2_ME (adapt and bundle logs, gcbm_input_*.db tables), ncasi_cem_yield/sit_yield_in, trackB_20261208 repo; only the tabulated curve values exist in the SIT
- CBM-CFS3 (FVS curves) | chapman_richards_b1 | states ME,NH,VT,MI,WI,MN: Chapman-Richards form vol = b0 (1 - exp(-b1 age))^b2 (nlsLM) is in trkC c_fit_sit.R, which runs the registered NCASI builder (md5 af95202619a1353c5d9b31bd0a9fbc61); coefficients per stratum were not found. Looked in: Cardinal ncasi_cem_yield/output/2x2_ME (adapt and bundle logs, gcbm_input_*.db tables), ncasi_cem_yield/sit_yield_in, trackB_20261208 repo; only the tabulated curve values exist in the SIT
- CBM-CFS3 (FVS curves) | chapman_richards_b2 | states ME,NH,VT,MI,WI,MN: Chapman-Richards form vol = b0 (1 - exp(-b1 age))^b2 (nlsLM) is in trkC c_fit_sit.R, which runs the registered NCASI builder (md5 af95202619a1353c5d9b31bd0a9fbc61); coefficients per stratum were not found. Looked in: Cardinal ncasi_cem_yield/output/2x2_ME (adapt and bundle logs, gcbm_input_*.db tables), ncasi_cem_yield/sit_yield_in, trackB_20261208 repo; only the tabulated curve values exist in the SIT
- CBM-CFS3 (FVS curves) | start_year_calendar | states ME,NH,VT,MI,WI,MN: trajectory files index year as timestep since initialization; no calendar year in the SIT files or scripts read
- CBM-CFS3 (Gompertz curves) | preset | states ME,NH,VT: No preset and no run output for ME. engine.yaml calibrated_states lists WI, MN, MI, MD, PA and presets/ holds MD, MI, MN, PA, WI; MODEL_DOCUMENTATION and trackA_facts say presets ME, MI, WI, MN (file value recorded: no ME preset; Cardinal out/ has only cbm_af_MI, cbm_af_MN, cbm_af_WI; runs/trkB_me/engines holds only cbm_gated). NH and VT have no preset
- CBM-CFS3 (Gompertz curves) | printed_to_fia_removals_ratio | states MN: ratio and printed harvest columns are blank in removals_check.csv for MN (FIA removals 1515242.2790302725 tC per yr only)
- CEM | harvest_choice_model_coefficients | states ALL: harvest choice coefficient tables (harvest_coefficients.csv per CONFIG coeff_file) are not in the staged config folder listing (config/ has maine_county_harvest_calibration.csv, maine_county_harvest_logit_offset.csv, cem_productivity_multipliers_v4.csv); runs use fixed_harvest_rate so the economic choice model is bypassed for the scenarios: UNVERIFIED
- LANDIS-II | fit_rule_to_fia_net_growth | states ME,NH,VT,MI,WI,MN: MODEL_DOCUMENTATION says species by ecoregion tables are fitted per state to FIA plots and FIA net growth; the objective, loss and search grid are not in the files read (only run names d10_confirm and multipliers); Cardinal landis2 scripts not located
- LANDIS-II | scenario_runs | states NH,VT,MI,WI,MN: no LANDIS-II no_harvest or h2pct scenario run exists for NH (scenarios Maine only per MODEL_DOCUMENTATION and trkD README)
- LANDIS-II | start_year_calendar | states ME,ME: trajectory.csv year is years since start (0 to 50); no calendar year in the scenario files. Initial communities come from TreeMap 2022 anchored to the Maine FIA 2024 target stock (anchor_scale in build calibration.json)

## Disagreements between prose and files (file value recorded)

- CBM Gompertz: MODEL_DOCUMENTATION and trackA_facts list presets ME, MI, WI, MN; engine.yaml and presets/ hold WI, MN, MI, MD, PA, and Cardinal has no cbm_af_ME run. No ME row was produced.
- CBM Gompertz horizon: MODEL_DOCUMENTATION says 2006 to 2100; run_meta.json and METHODS.md say start_year 2007, 94 annual steps to 2100.
- LANDIS-II: MODEL_DOCUMENTATION says the Biomass Succession version is not recorded; engine_meta.json (ME) says "Biomass Succession v7". File value recorded as 7 with this note. LANDIS-II v8 build id 7c255eed is from engine_meta.json (Maine only).
- CEM: documentation says same location donors are excluded; run specs show no exclusion list (CEM_EXCLUDE_PAIRS unset) and no self match filter was found in the matching code read.
- CEM: 00_config.R lists match_vars without ecoregion, but build_cem_key in 02_cem_matching.R includes cem_ecoregion; n_simulations is 100 in the config and 20 in every run (--n_sims 20); config seed 42, run unseeded.
- CEM state constants: the file state_constants.csv has rows for ME, MN, WA and GA only; NH, VT, MI and WI take the hardcoded Maine fallback (consistent with the repo page). Fallback is derived from code, no warning in the filtered logs.
- CBM with FVS curves: Chapman-Richards coefficients were not found anywhere; only tabulated volumes (age 0 to 200, 10 yr) per stratum exist in the SITs and bundles.
- FIA curves: addendum says 2025 starts are 68 to 79 percent of the 2024 FIA stock; derived ratios are in rows start_share_of_2024_stock_* (biomass based and carbon based).

Derived start shares (biomass, carbon): ME 0.732, 0.718; NH 0.790, 0.772; VT 0.814, 0.792; MI 0.762, 0.745; WI 0.757, 0.742; MN 0.699, 0.680

## Excluded or absent runs

- CBM with FVS curves, 2.0 percent per year: Maine and Minnesota (original run) excluded because the harvest did not apply (19.7 and 21.6 TgC removed); rerun with clearcut only (arm FVS_FIAW_NEW_clearcut_rerun).
- CBM with Gompertz curves: MI, MN, WI only; no_harvest runs record 21 to 35 TgC cumulative removals (unexplained per addendum).
- FIA yield curves: no_harvest only; h2pct not applicable (no annual area rule).
- LANDIS-II: scenarios (no_harvest, h2pct) for Maine only; other states have fit run inputs only.
- CEM: runs gate (2 cycles, rate 0.10, RCP 4.5), no_harvest (10 cycles) and h2pct (10 cycles, rate 0.10 per cycle = 2.0 percent per yr, Maine county flag removed) in all six states.

## Content inventory (source files read, with md5)

md5 of Cardinal files is of the staged copy; all 162 regular Cardinal copies were re-checked against the originals by ssh md5sum on 2026-12-11 with 0 mismatches. run.log entries carry the md5 of run.log recorded in the extract. AIDB md5 by ssh md5sum.

| source file | host | md5 |
|---|---|---|
| /fs/scratch/PUOM0008/crsfaaron/home_relocated/cbm_maine_data/processed/cbm_defaults_maine.db | cardinal | ff6b305ab16b5c074810f723865db3bf |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/gate/RUN_SPEC.txt | cardinal | e5dd0ded0dc1d7f1957b0841fca5543c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/gate/run.log | cardinal | 8c5b3099f3ae17ea5f8179b8d0bdf2a2 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/R/00_config.R | cardinal | 026a9152777b11274e6a27c2c6cf5080 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/R/02_cem_matching.R | cardinal | 866202996b71821b750f207198c7c4c8 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/R/03_harvest_choice.R | cardinal | eebe1b625676118a0bf79a3050ff959d |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/R/06_projection_engine.R | cardinal | 3aa24c74b22e0d4858a7e38876ac0fd3 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/RUN_SPEC.txt | cardinal | 86955cfdc1a328ae0a5fea15ce9bed47 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/config/state_constants.csv | cardinal | 0c2c9f9b2d2aa4c9ed615ddba2cef325 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/h2pct/run.log | cardinal | 26f1efec8352b96d521dd090f1f7d00f |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/no_harvest/RUN_SPEC.txt | cardinal | 3f3ba3ce8fd73d0a89e4e5cb7a6e317b |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/ME/runs/no_harvest/run.log | cardinal | 2154587c66ccdb9562707997c14be6a0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MI/runs/gate/RUN_SPEC.txt | cardinal | 0441d7a5de00f802ec9df3d0b5f3f6af |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MI/runs/gate/run.log | cardinal | cd28759f8f78f948db29273e1cbf623c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MI/runs/h2pct/RUN_SPEC.txt | cardinal | 7388f4a12980b974726e115252567a68 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MI/runs/h2pct/run.log | cardinal | 8a52f7dc8ce6f29233e2c73bdd77ea49 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MI/runs/no_harvest/RUN_SPEC.txt | cardinal | 8381084abb6e28cad4f108bef31a4238 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MI/runs/no_harvest/run.log | cardinal | 9de16067d13f7201372bc5e42af23dff |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MN/runs/gate/RUN_SPEC.txt | cardinal | c428f9e6dfe15ab6ecf6d0ecd7a68df6 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MN/runs/gate/run.log | cardinal | 98d5a960c7b9721f487ada029dfd51b0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MN/runs/h2pct/RUN_SPEC.txt | cardinal | 0343ea97c0706b7bd0ec6a7bb3a3f824 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MN/runs/h2pct/run.log | cardinal | 5177da38582dbe4164e26c209b756c15 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MN/runs/no_harvest/RUN_SPEC.txt | cardinal | ef2cbe94cdd0c8cbc2a5eb8666e5be26 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/MN/runs/no_harvest/run.log | cardinal | b0a0c9468a729e304eb8238be234d4c1 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/NH/runs/gate/RUN_SPEC.txt | cardinal | 727f2778f3563a730006a2e2b33375bc |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/NH/runs/gate/run.log | cardinal | 6c2acae769cec441b27a3dd7eaf0859c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/NH/runs/h2pct/RUN_SPEC.txt | cardinal | 2af5618dca708c166c7189f9637eca3c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/NH/runs/h2pct/run.log | cardinal | ffe25c31812a76995336343d5c6de7a3 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/NH/runs/no_harvest/RUN_SPEC.txt | cardinal | 02b96881738a47b70c66e4360821a516 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/NH/runs/no_harvest/run.log | cardinal | 2e94155afa9b54b313bb770884350dab |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/VT/runs/gate/RUN_SPEC.txt | cardinal | e8d1cb9b6292483df6cdddfe1a6e810f |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/VT/runs/gate/run.log | cardinal | 234e7c72e3a64a833b9950bd35452b16 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/VT/runs/h2pct/RUN_SPEC.txt | cardinal | a477839309b6d1c052319332eaa97cdf |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/VT/runs/h2pct/run.log | cardinal | e50ff161d653354cc7bdcabe9690e64d |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/VT/runs/no_harvest/RUN_SPEC.txt | cardinal | 529d7337d93136b53fd52810844f5b95 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/VT/runs/no_harvest/run.log | cardinal | 0a467eade0da85c19ea2b5d0f51e4878 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/WI/runs/gate/RUN_SPEC.txt | cardinal | 385d093507d038c11716776ae0b528a3 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/WI/runs/gate/run.log | cardinal | b947cd6bb8e6e64cdf67ab4e84147bbf |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/WI/runs/h2pct/RUN_SPEC.txt | cardinal | 0ccbbdc5220d7cfeaf3d843f49ffc94d |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/WI/runs/h2pct/run.log | cardinal | f956f32663b616fbe45da48ffc14675a |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/WI/runs/no_harvest/RUN_SPEC.txt | cardinal | f8531a1ed34830e359bd4384ad443754 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/cem/WI/runs/no_harvest/run.log | cardinal | 444a0ddff25e74cdbed981fe9554eccd |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/diag/curve_diag.csv | cardinal | e084ea3706a8aa10740c607f1cb7881b |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/diag/curve_fits.csv | cardinal | 505830787a5cb78d64e1231895685a97 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/diag/dom_targets.csv | cardinal | 472f4a2ca8a5dcf86023718191ca1029 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/diag/hist_fia.csv | cardinal | ade478ff966166a0cd9cae1fb998d2f3 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/diag/removals_check.csv | cardinal | 0cea1e9fd81d277fa459f12723e1ce9b |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/diag/v2b_calibration.csv | cardinal | 32edc58d350bbdae5517743d87cc04cb |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/sit/age_classes.csv | cardinal | 11b719bd4b95a7dbae6d81d1fee1e8e4 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/build_h2pct/sit/meta.json | cardinal | 22658654ca424eef0830686f14b192f6 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/h2pct/run_meta.json | cardinal | 1eb9a1636e46e2802fbd259b76498037 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MI/h2pct_spec.json | cardinal | b7ef36305a5a792b587c00b13eb18d39 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/diag/curve_diag.csv | cardinal | 66b3a2d031965273665438d180747bc5 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/diag/curve_fits.csv | cardinal | f1b2a09abfb3c1fa400be99a3d83b3c9 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/diag/dom_targets.csv | cardinal | 80c3cf59522b8f09dd077ebc7a6428cb |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/diag/hist_fia.csv | cardinal | fce7d1c9c686ea3fd357cf5092e9d769 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/diag/removals_check.csv | cardinal | e50e203aef44de3ebdbaaaf2a5060d8f |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/diag/v2b_calibration.csv | cardinal | 62d5944dba9e0ffa4276912c4b31ce69 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/sit/age_classes.csv | cardinal | 11b719bd4b95a7dbae6d81d1fee1e8e4 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/build_h2pct/sit/meta.json | cardinal | afb4774c8c22a3673d4ee7112bbd8717 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/h2pct/run_meta.json | cardinal | 98bd478426ca18d468b8875b7a67c9bc |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_MN/h2pct_spec.json | cardinal | c08d0e0e1c72d211573f16a0a8c724f5 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/diag/curve_diag.csv | cardinal | 6cb1a879b128451036288be0d4cf1d95 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/diag/curve_fits.csv | cardinal | cb51bddf981ee0c4a74a5170c005a453 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/diag/dom_targets.csv | cardinal | 4d15f3bed0ebcb690c38712dcfd4b86d |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/diag/hist_fia.csv | cardinal | 335fd7904226796f88e8872bb558d962 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/diag/removals_check.csv | cardinal | bf40388d4610cf23f0c1e8984ad389c8 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/diag/v2b_calibration.csv | cardinal | 475e6b1149c23770c9dc47b607c5162c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/sit/age_classes.csv | cardinal | 11b719bd4b95a7dbae6d81d1fee1e8e4 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/build_h2pct/sit/meta.json | cardinal | abb3436bb64fe8b4a7e916bdfa54c2fd |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/h2pct/run_meta.json | cardinal | ef932d22ffddd426f7cb248f739621b2 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_af_WI/h2pct_spec.json | cardinal | fdf6f6d7a74a9a586f63e9fcfef4e35c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/h2pct_spec.json | cardinal | 692b0bc6895edc8665c7302fa2f01d05 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/age_classes.csv | cardinal | 479cdef5aa46a829e323cb1e43fb2835 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/calibration.json | cardinal | 10ee6edafc69e64914a82be9e24c1e45 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/classifiers.csv | cardinal | 27f85506c8dd9f98804949a3f7a6f726 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/disturbance_events.csv | cardinal | 0164f62efc4fd3a00a3ef14d93042b72 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/disturbance_types.csv | cardinal | d4714b0246e63322753bf017b7f9d7dc |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/growth_and_yield.csv | cardinal | c4180610ec9b013198cd201e75ee002f |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/inventory.csv | cardinal | 5190b2fc10cf37c452d080f097995684 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/sit_config.json | cardinal | 996f0537025c685128451a45e56526eb |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_ME/work_no_harvest/transition_rules.csv | cardinal | 23b5aa30aecc43e2585d761cdeffbdf7 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/h2pct_spec.json | cardinal | 2b3ddf37886d472586d84d9c7de067bc |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/age_classes.csv | cardinal | 479cdef5aa46a829e323cb1e43fb2835 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/calibration.json | cardinal | 8bdfa05c8478dd32eca4c9acb96b379b |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/classifiers.csv | cardinal | 8b9460cf3e924e81f82fca7830bf086d |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/disturbance_events.csv | cardinal | e112caf765933052e9f56ab549cb8b7e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/disturbance_types.csv | cardinal | 4e4b42ccb218c8a54cec055ebe01d2c0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/growth_and_yield.csv | cardinal | ccecae297043a2ff42108f92573977b5 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/inventory.csv | cardinal | a18bd068e67c208b473c136b37984c13 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/sit_config.json | cardinal | d72f82cef09e6a4115ed8fff40944c43 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MI/work_no_harvest/transition_rules.csv | cardinal | 23b5aa30aecc43e2585d761cdeffbdf7 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/h2pct_spec.json | cardinal | 77eee199dbff26386c776ecda203e2b4 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/age_classes.csv | cardinal | 479cdef5aa46a829e323cb1e43fb2835 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/calibration.json | cardinal | ae7b10719787681b0b23d75ace0a7cba |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/classifiers.csv | cardinal | ea4fdf43dcb166223b494c099073efd6 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/disturbance_events.csv | cardinal | 119861e8ca14240ac1cd1d47276ea350 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/disturbance_types.csv | cardinal | 4a41a21dc0e54bab1352d6e7caeadf85 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/growth_and_yield.csv | cardinal | aaccd2118a9ae0408f723295dc5c3864 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/inventory.csv | cardinal | e1ec5572bff287424d1e37f19a799359 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/sit_config.json | cardinal | c9cf26848b997298a81f15f8d8513907 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_MN/work_no_harvest/transition_rules.csv | cardinal | 23b5aa30aecc43e2585d761cdeffbdf7 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/h2pct_spec.json | cardinal | a670e62674bce75d37ca3fd4d4639e0c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/age_classes.csv | cardinal | 479cdef5aa46a829e323cb1e43fb2835 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/calibration.json | cardinal | 4a0bf7ab41abb7aba43d05a28f6632f3 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/classifiers.csv | cardinal | ebbb02908643ac324d8a50f3ea97cc44 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/disturbance_events.csv | cardinal | e112caf765933052e9f56ab549cb8b7e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/disturbance_types.csv | cardinal | 4e4b42ccb218c8a54cec055ebe01d2c0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/growth_and_yield.csv | cardinal | bd019a734c51067e594ee7bcfcffad90 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/inventory.csv | cardinal | 52ea0eb566d469bd0c1103489c250262 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/sit_config.json | cardinal | 415513483e04e5086caba042b0f2b234 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_NH/work_no_harvest/transition_rules.csv | cardinal | 23b5aa30aecc43e2585d761cdeffbdf7 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/h2pct_spec.json | cardinal | a781548cc447c8db47ea108565b58e7e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/age_classes.csv | cardinal | 479cdef5aa46a829e323cb1e43fb2835 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/calibration.json | cardinal | eb1650ab2e8ff2b0f1df8a37153c07a5 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/classifiers.csv | cardinal | ba6dbb6d9b07058927c55b7cee10f155 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/disturbance_events.csv | cardinal | e112caf765933052e9f56ab549cb8b7e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/disturbance_types.csv | cardinal | 4e4b42ccb218c8a54cec055ebe01d2c0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/growth_and_yield.csv | cardinal | a6a37e0716932f733f8de9d3fc58987c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/inventory.csv | cardinal | ba842ce74719d0a343e91c419e241652 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/sit_config.json | cardinal | 35ef9f38f4a7a548b0d997cc8c14e307 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_VT/work_no_harvest/transition_rules.csv | cardinal | 23b5aa30aecc43e2585d761cdeffbdf7 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/h2pct_spec.json | cardinal | 4c274930589053e54d974f1841d93579 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/age_classes.csv | cardinal | 479cdef5aa46a829e323cb1e43fb2835 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/calibration.json | cardinal | b1a777755857be7926ad60f5a94439c4 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/classifiers.csv | cardinal | 38f7e130e5dc8902ac87a7b8986ae9da |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/disturbance_events.csv | cardinal | e112caf765933052e9f56ab549cb8b7e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/disturbance_types.csv | cardinal | 4e4b42ccb218c8a54cec055ebe01d2c0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/growth_and_yield.csv | cardinal | c047cf139609866c7043321c7805d480 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/inventory.csv | cardinal | cb356171b01fcb98f404915d898c1b17 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/sit_config.json | cardinal | 41ec362dd9467df8a2df39e05fa7f695 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_WI/work_no_harvest/transition_rules.csv | cardinal | 23b5aa30aecc43e2585d761cdeffbdf7 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_cc_ME/h2pct_spec.json | cardinal | efa26f50f1533b335b6951a16804fd62 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/cbm_gated_cc_MN/h2pct_spec.json | cardinal | 2e0128f072d923c1329b52e1b179adfe |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/fia_curves_fix_ME/yc_nohv.csv | cardinal | bbf5382da959bea8b3dcd928d283290e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/fia_curves_fix_MI/yc_nohv.csv | cardinal | d3aa8ef223230f36cca2ceb1fc387747 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/fia_curves_fix_MN/yc_nohv.csv | cardinal | 4d1ca603331c6961fbbbc2ec1ac2eb09 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/fia_curves_fix_NH/yc_nohv.csv | cardinal | 9cdc14d9366ba6eb6db16edc3ba270da |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/fia_curves_fix_VT/yc_nohv.csv | cardinal | daab2d908e14137f47db69da0529a5b1 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/out/fia_curves_fix_WI/yc_nohv.csv | cardinal | 945e24024179d60725ad574c7e03415c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/config/scenarios/h2pct_scenarios_2026-12-08.yml | cardinal | 399d0afb474eb65163d4c31d8e576ab0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/config/scenarios/trkB_nohv_only_2026-12-09.yml | cardinal | 2f897c8dd28fdd5799be2c2e98b88743 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_af/METHODS.md | cardinal | f87835bbcfd14fc9a64e457079a14b35 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_af/cbm_af/build.py | cardinal | 0f11d20d0403f3f9f90a70b4fad5569d |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_af/engine.yaml | cardinal | 6cc5d027db59bcc82b1b771be90a8498 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_af/presets/MI.yaml | cardinal | 19390515d62265a1a0594eb7a529ef99 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_af/presets/MN.yaml | cardinal | 52501d36e7069b6273accff4c53712a2 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_af/presets/WI.yaml | cardinal | 81055511ac35bc5ee893a7fbbb96c0cc |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_common/spinup.py | cardinal | 582f6d4f65eaea7cc7c0d5903b0ec2e5 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_gated/adapter.py | cardinal | bf2a3649dd06a630b2d771bda85a8387 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cbm_gated/engine.yaml | cardinal | 6373e04ef5c78ec0c84133cdabca372c |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/cem/run_cem.sh | cardinal | 8068862dd04d13f0383849cbbd00be4f |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/fia_curves/engine.yaml | cardinal | 2d9e677663c692ef265d30fa74ba8e45 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/repo/engines/fia_curves/yc_project.R | cardinal | ffbff1302a40a5d390bdddb9fc2b9c55 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_fc_me/aoi/aoi_ext.json | cardinal | 3c014173e2cfdfb0efddaf58c193df43 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_fc_mi/aoi/aoi_ext.json | cardinal | 39a0e53232bffab1c9034b6b0438b659 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_fc_mn/aoi/aoi_ext.json | cardinal | 421fe658a5b0a670d26e821846112d10 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_fc_nh/aoi/aoi_ext.json | cardinal | 5f2e84f8aff408a3911d6dcf9c54f5d6 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_fc_vt/aoi/aoi_ext.json | cardinal | 838f9ae9b3f0b026dece36f359955fc4 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_fc_wi/aoi/aoi_ext.json | cardinal | f91f9b8764c50417083142e4f6c85880 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/build/calibration.json | cardinal | cca9c0f6eb10a0fd9bb59501c8971dee |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/engine_meta.json | cardinal | c66e7a36e18c8f579827a4b9752fb26b |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/scenarios/runs/h2pct/RUN_SPEC.txt | cardinal | dbc28e221d99d6b266938b13f285a3ec |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/scenarios/runs/h2pct/biomass-harvest.txt | cardinal | be17d9dd900c668de24f18624ffbd74b |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/scenarios/runs/h2pct/biomass_succession.txt | cardinal | 8e343422ef69c48c0205ceaa10844ff8 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/scenarios/runs/h2pct/scenario.txt | cardinal | b1f8d2f22061b4ab4b3074522010a5bb |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/scenarios/runs/no_harvest/RUN_SPEC.txt | cardinal | 4716bb2f1053073bab0e023d0949790e |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/runs/trkB_me_ld/engines/landis/scenarios/runs/no_harvest/scenario.txt | cardinal | 292f7151ce5b66ebbd4e2d53db50fec8 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/scripts/cbm_af_scen.py | cardinal | 6b682ad6604caee2ef82c75f45b06fc9 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/scripts/cbm_scen.py | cardinal | fad31f51a2f7c0149eaa8e52a6a0eac8 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/scripts/cbm_scen_cc.py | cardinal | 479b48267b4e4e29b7379f475bd8b1e0 |
| /fs/scratch/PUOM0008/crsfaaron/mmframe/trackB_20261208/trackB_scenario_summary.csv | cardinal | dfd121456ea9ee3d3af5c6ae5a1bf645 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/ME/RUN_SPEC.txt | firebreather | e5ee872f6a81819f10403dc9414fb310 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/ME/SpeciesData.csv | firebreather | 727bf0737ff01fdd3ec0d9ea42f5393e |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/ME/SppEcoregionData_fia.csv | firebreather | b73361188430fe67dce53bbdf9957df9 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/ME/biomass_succession.txt | firebreather | e9a724e63e4397b28b15d0d3f20e6f9a |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/ME/build_summary.csv | firebreather | 693947b8a88e6bdb77f052cdc483001b |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/ME/climate-generator.txt | firebreather | dedebf8b76be77b64ea32595f686be0d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MI/RUN_SPEC.txt | firebreather | 88fef298014bea2e9c310b616fa0f17d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MI/SpeciesData.csv | firebreather | fefcc7dbbfafab39d12232bac9752833 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MI/SppEcoregionData_fia.csv | firebreather | b8752e12bf80bacdfb319f5808b8c225 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MI/biomass_succession.txt | firebreather | 6f25140e5d03aa1fee80ad9749ef032c |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MI/build_summary.csv | firebreather | 450f69ab963f5e897d8469a207dd0d05 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MI/climate-generator.txt | firebreather | dedebf8b76be77b64ea32595f686be0d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MN/RUN_SPEC.txt | firebreather | b8ec4dd59a5480d7fee74d6116d5dde4 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MN/SpeciesData.csv | firebreather | fefcc7dbbfafab39d12232bac9752833 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MN/SppEcoregionData_fia.csv | firebreather | fb295178181728b699893d875d468966 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MN/biomass_succession.txt | firebreather | 85a92b25a738de7672336b62516286e8 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MN/build_summary.csv | firebreather | 1bca19ca3cc8593bbcd200aa1b1afe88 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/MN/climate-generator.txt | firebreather | dedebf8b76be77b64ea32595f686be0d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/NH/RUN_SPEC.txt | firebreather | cebf1f3fa783af3e405c73589ae2de63 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/NH/SpeciesData.csv | firebreather | 727bf0737ff01fdd3ec0d9ea42f5393e |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/NH/SppEcoregionData_fia.csv | firebreather | be9147fbb33b6728873d27d3bfa555f4 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/NH/biomass_succession.txt | firebreather | e16d6343d3f35c2030c558d6f115f1ff |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/NH/build_summary.csv | firebreather | a4d7ea3949e8f7ea801e46483bc0e27d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/NH/climate-generator.txt | firebreather | dedebf8b76be77b64ea32595f686be0d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/VT/RUN_SPEC.txt | firebreather | b711f034386b6453b2aa326d2d274ef1 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/VT/SpeciesData.csv | firebreather | 727bf0737ff01fdd3ec0d9ea42f5393e |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/VT/SppEcoregionData_fia.csv | firebreather | abe21ee1530ceadd4c987c0dbf7cfb43 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/VT/biomass_succession.txt | firebreather | 987b6375bc74b0152ae529edce7cf2fc |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/VT/build_summary.csv | firebreather | df3be8daf691fd7e05c5fec97285f805 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/VT/climate-generator.txt | firebreather | dedebf8b76be77b64ea32595f686be0d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/WI/RUN_SPEC.txt | firebreather | 11ab182e70383d0601f5680b8e2abf44 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/WI/SpeciesData.csv | firebreather | fefcc7dbbfafab39d12232bac9752833 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/WI/SppEcoregionData_fia.csv | firebreather | 46aa9ec78d3b5b8d6e445ad2c8968fc5 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/WI/biomass_succession.txt | firebreather | 2feabd35a11f35b38948d40903caa247 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/WI/build_summary.csv | firebreather | 1291cafe221ff3569cd28f1ca263ea3d |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz!/WI/climate-generator.txt | firebreather | dedebf8b76be77b64ea32595f686be0d |
| /users/PUOM0008/crsfaaron/cbm_states/states/MI/data/processed/cbm_defaults_MI.db | cardinal | 7bab81c70dd1b9e7ebc6271c14df06cf |
| /users/PUOM0008/crsfaaron/cbm_states/states/MN/data/processed/cbm_defaults_MN.db | cardinal | 0a8dce888469806994b217fbb5e8aadf |
| /users/PUOM0008/crsfaaron/cbm_states/states/NH/data/processed/cbm_defaults_NH.db | cardinal | 97728f042b07f6f1e7c4bed1d82089be |
| /users/PUOM0008/crsfaaron/cbm_states/states/VT/data/processed/cbm_defaults_VT.db | cardinal | 9e510df33a6a7c2e196307f24cf4d9fe |
| /users/PUOM0008/crsfaaron/cbm_states/states/WI/data/processed/cbm_defaults_WI.db | cardinal | ae356e705c6e4e339ee7dd5ca05f338b |
| /users/PUOM0008/crsfaaron/yield_curves_conus/config/csi_states_ext.csv | cardinal | df72a9650650686644940a94d83643f0 |
| /users/PUOM0008/crsfaaron/yield_curves_conus/config/ycx_beta.txt | cardinal | 8732bafa7239f928dd100b3e59c2ef51 |
| /users/PUOM0008/crsfaaron/yield_curves_conus/ycx_ME_hybrid_fits.csv | cardinal | baca397170a4958653759a112c55b9e6 |
| /users/PUOM0008/crsfaaron/yield_curves_conus/ycx_MI_hybrid_fits.csv | cardinal | bf15eacef96a87f813b209957d1c3d75 |
| /users/PUOM0008/crsfaaron/yield_curves_conus/ycx_MN_hybrid_fits.csv | cardinal | afbc2801ec9d971fda4e9c9e9aae256d |
| /users/PUOM0008/crsfaaron/yield_curves_conus/ycx_NH_hybrid_fits.csv | cardinal | 1827883266239e471f47ff2b7fe599bc |
| /users/PUOM0008/crsfaaron/yield_curves_conus/ycx_VT_hybrid_fits.csv | cardinal | 333ea65eb7f10856a0f0801d943f4ed6 |
| /users/PUOM0008/crsfaaron/yield_curves_conus/ycx_WI_hybrid_fits.csv | cardinal | bc9aea1ffbacf61c298a7b777109e9a0 |
| /users/PUOM0008/crsfaaron/zenodo_staging/perseus-yield-curves/zenodo_upload/fia_mgmt_shares_bystate.csv | cardinal | 0e993d1685c94c92621f975f0866211e |

Other files read without rows citing them: SCHEMA.md; stage6/docs/MODEL_DOCUMENTATION.md, scenario-tracks addenda 1 and 2, trkD, trkG, trkH READMEs, repodocs northern-forest-evaluation.md pages, tech_report_20261208 trackA_facts.md and verify_report.md, GitHub northern-forest-mpi b_fit.py and c_fit_sit.R (public repo, via API), multimodel-carbon README (Cardinal copy), cbm_af METHODS.md.

## Additional files read (firebreather and GitHub fetches)

| file | md5 |
|---|---|
| /home/aaron/jobs/param_registry_20261211/SCHEMA.md | a8156b32ea41677ecc0d3e4236cc6bf4 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage6/docs/MODEL_DOCUMENTATION.md | edb796ac6888a2b0692de5a5e829b7f3 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage6/docs/scenario-tracks-20261209-addendum.md | ad8cd023cdaf6503a22a4d72374efada |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage7/docs/scenario-tracks-20261209-addendum2.md | baef0685bef3d0ce8ecb8c32609e966a |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/README.md | a2b441864a7d8891255731de25f65dda |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage3/tracks/trkG_cbm_clearcut/README.md | cad7a23e926d9942a689aba1d5469391 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage5/tracks/trkH_fia_curves_nohv/README.md | 0c52832ab1ba2ef5bded8f0f97a763d3 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage5/tracks/trkH_fia_curves_nohv/results/fia_curves_nohv_all.csv | 6c0769c3f498a8ae28ce9f97d564bf2e |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage5/tracks/trkH_fia_curves_nohv/code/trkB_nohv_only_2026-12-09.yml | 2f897c8dd28fdd5799be2c2e98b88743 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage5/tracks/trkH_fia_curves_nohv/code/trkB_fc_fix_job.slurm | 6e5621a60a290a4d716aff92e5d9c4b8 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/code/cbm_gated_job.sh | 3079e8595b790895da2e8790f1d543a9 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/code/cbm_scen.py | fad31f51a2f7c0149eaa8e52a6a0eac8 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/code/run_cem_h2pct.sh | 5921f771123f477c2773a7e36192c200 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/code/cem_state.sh | eb5cd8b5fc3c67a778a72648ac014793 |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/code/cbm_af_job.sh | 889879a69fc9dda22d4e56e54119c56e |
| /home/aaron/jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/code/cbm_af_scen.py | 6b682ad6604caee2ef82c75f45b06fc9 |
| /home/aaron/jobs/ncasi_rc_landis_sw/ncasi_rc_landis_inputs.tgz | 873544c5b277a169eef3ef86751271c3 |
| /home/aaron/jobs/tech_report_20261208/trackA_facts.md | 16a2cf351dcc77b2d1406c0333c48d17 |
| /home/aaron/jobs/tech_report_20261208/verify_report.md | 698b2da63aa84647de7f97e3973e80d6 |
| /home/aaron/jobs/ncasi_ghpush_20261209/repodocs/advanced-forestry-systems__fvs-modern/northern-forest-evaluation.md | f476fa92612f7355d5c25508dcb1080d |
| /home/aaron/jobs/ncasi_ghpush_20261209/repodocs/holoros__fia-cem-maine/northern-forest-evaluation.md | 687507903828a7cf75f10d701ff8d64c |
| /home/aaron/jobs/ncasi_ghpush_20261209/repodocs/holoros__fvs-acd/northern-forest-evaluation.md | 5813536a7881e00a15ecab51907daa63 |
| /home/aaron/jobs/ncasi_ghpush_20261209/repodocs/holoros__landis2HPC/northern-forest-evaluation.md | 7bef40709f09d25bc33a17d9706eedd9 |
| /home/aaron/jobs/ncasi_ghpush_20261209/repodocs/holoros__multimodel-carbon/northern-forest-evaluation.md | 98a4cd0200998fe238dad1f8eb161f07 |
| /home/aaron/jobs/param_registry_20261211/trackB/_src/gh/northern-forest-mpi__README.md | 93831c9f31bae179aa1e748ff52f6a73 |
| /home/aaron/jobs/param_registry_20261211/trackB/_src/gh/northern-forest-mpi__docs__scenario-tracks-20261209.md | 0423ff7048eb74a2ffd81dae3dbc3055 |
| /home/aaron/jobs/param_registry_20261211/trackB/_src/gh/northern-forest-mpi__tracks__trkB_engine_fixes__b_fit.py | ed436f450765a7c330d7cee21291a9c3 |
| /home/aaron/jobs/param_registry_20261211/trackB/_src/gh/northern-forest-mpi__tracks__trkC_ga_in__c_fit_sit.R | 2246761ff753c685cfe2540ce85978e5 |

Cardinal-side reads that are not file rows: directory listings, and read-only sqlite queries of the six state AIDB files (spatial unit, spinup parameters; output staged as _src/aidb_spatial_unit.csv). The staged code copies on firebreather (cbm_scen.py, cbm_af_scen.py, run_cem_h2pct.sh, cem_state.sh, cbm_gated_job.sh) were read; the Cardinal script copies were used as sources of record.
