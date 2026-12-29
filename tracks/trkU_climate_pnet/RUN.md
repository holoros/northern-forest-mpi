# trkU_climate_pnet (25 Dec 2026)

Maine climate scenario cells with LANDIS-II PnET-Succession, run for Figure 4 of the manuscript. Hosts: OSC Cardinal (model runs, array 18299410, about 40 core-hours) and firebreather (calibration summary, climate files, summaries, figure; R 4.5.1 with ggplot2). Seeds 1234, 2234, 3234.

- Pre-registration addenda E, F, G and the deviations DE1 to DF7 (DEVIATIONS_E_F.md) are the record of what was decided before each step. RELEASE_PNET.md holds the results and limits.
- patchF.diff: exit-only patch to Library-PnET-Cohort commit f322046 (SiteCohorts.cs); build.sh and Library-PnET-Cohort_patchF.csproj rebuild it in the registered image.
- Cardinal scripts: make_cell.sh, run_cellG.sh, cellsG.slurm (cells), assemble_cellsG.py and assembleG.slurm (statewide sums), pair scripts and check jobs (init_diag, checkF, c1p1, reproU, pairs_gridE). Host names and keys are replaced by placeholders.
- firebreather scripts: calib_E.py (foliar N grid), build_climate.py (scenario climate files), summ_pnet.py (summaries), make_fig4_pnet.R (figure).
- Data: cells_trajectories.csv (statewide sums per cell and year), pnet_trajectories_summary.csv, pnet_effects_summary.csv, pnet_status_summary.csv, calibration_grid_E_nospinup.csv, landis_index_trajectories_2125_summary.csv (the Biomass Succession index cells of 19 Nov 2026, the top row of the figure).
- Not included: pair-level site values, plot keys and model inputs built from plot data (restricted, server side only); the LANDIS image.
- Zenodo: draft 24357352 is refreshed after merge; publishing is Aaron's action.

Paths in the Cardinal scripts are left as run (cluster account and user name appear in them). Later addenda H, I and J and deviations DH1 to DH5 are covered in RELEASE_PNET.md and DEVIATIONS_E_F.md.
