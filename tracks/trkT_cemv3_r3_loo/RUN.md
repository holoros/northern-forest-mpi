# trkT: CEM v3 basis for the Maine R3 rescore and the leave-one-out sensitivity (23 Dec 2026)

Host firebreather, through fbq, one thread per job. Scorer ns_score.py imported unchanged (seed 20261103, 1,000 draws).

- driver_143_cemv3.py, driver_144_cemv3.py: Maine R3 rescore with AcadianGY 14.3 and 14.4 in the acd slot and the CEM slot read from runs/cem_v3. Outputs rows_R3_acd143_cemv3.csv and rows_R3_acd144_cemv3.csv. E_state 76.03 (73.20 to 78.57) with 14.3 and 76.67 (73.88 to 79.17) with 14.4; row-shuffle max abs MPI 1.4e-13 in both. For 14.4 the stand results (C1) and the Bakuzis trajectory (P3) are carried from 14.3.
- sens_driver_cemv3.py: sens_20261115/sens_driver.py with the same CEM v3 overlay, six states. loo_extract.py writes ensemble_leave_one_out_cemv3.csv (36 rows). Best single model minus the ensemble without default FVS: ME 8.57, MI 6.14, WI 3.97, MN 12.22.
- make_fig1_report_v5b.R: lines 1 to 24 of tracks/trkK_techreport_figures/make_figs.R pointed at data/fig1_scorecard_v5b.csv. Figure_1_scorecard_v5b.png is from figures/make_fig1_fig3.py with the same file.

Inputs under restricted/ stay on the server. Aggregates only here. Zenodo: draft 24357352 to be refreshed after merge; publishing is Aaron's action.
