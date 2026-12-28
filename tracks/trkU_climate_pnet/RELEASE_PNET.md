# PERSEUS-ME climate track: LANDIS-II PnET-Succession cells for Maine, 2025 to 2125 (25 December 2026; s = 4 check added 28 December 2026)

Pre-registration: PREREG_ADDENDUM_E.md (ed9632a864ad72e21fedb598ba808916), F (a9fbcda2033adc2c04fc1889e0fa9b77), G (992b738f1a3a9b356a1fc79af564b92d). Deviations DE1 to DE3 and DF1 to DF6 in DEVIATIONS.md. Compute: OSC Cardinal (PUOM0008), array 18299410, about 40 core-hours for the 60 cells. Statewide aggregates only. Typed SCENARIO, never forecast.

Model: LANDIS-II v8 with PnET-Succession 6.0.3 (Extension commit 5e7e5f95), published HF316 parameters (Duveneck and Thompson 2019), NoSpinup, Parallel 1, cohort library f322046 with patchF.diff (13 added lines, exits only; dll md5 74baee6559cb80c46bf9158dc5cb4075). Single-thread patched and unpatched pair runs are byte-identical. Systematic subsample s = 8 (14,468 of 928,252 active cells, totals x 64). Climate: ClimateNA v7.3 CMIP6 deltas for MPI-ESM1-2-HR and UKESM1-0-LL (least and most Maine warming of nine models), SSP2-4.5 and SSP5-8.5, held after 2085.5; CO2 from Meinshausen et al. 2020.

Status: 60 of 60 cells complete to 2125; 44 forced loop exits per cell at initialization; the four s = 4 reference cells are complete (53 forced exits each).

Aboveground live carbon, Tg C (biomass x 0.5 x c_pt), mean of 3 seeds, reference climate:
| Parameters | Harvest | 2025 | 2030 | 2075 | 2125 |
|---|---|---|---|---|---|
| published (m = 1.0) | bau_fia_matched | 346.1 | 298.6 | 490.8 | 495.1 |
| published (m = 1.0) | no_harvest | 346.1 | 318.5 | 686.6 | 828.3 |
| calibrated (m = 1.6) | bau_fia_matched | 346.1 | 359.5 | 824.7 | 801.3 |
| calibrated (m = 1.6) | no_harvest | 346.1 | 379.6 | 1092.5 | 1298.4 |
LANDIS-II Biomass Succession reference (release_2125): 456.7 and 528.5 with bau_fia_matched, 678.1 and 932.2 with no_harvest, at 2075 and 2125.

Climate effect at 2125, percent of reference (scenario minus reference, same seed; full table pnet_effects_summary.csv):
| Parameters | Harvest | MPI SSP2-4.5 | MPI SSP5-8.5 | UKESM SSP2-4.5 | UKESM SSP5-8.5 |
|---|---|---|---|---|---|
| published | bau_fia_matched | +15.8 | +15.0 | -6.2 | -33.4 |
| published | no_harvest | +13.3 | +11.0 | -11.4 | -35.8 |
| calibrated | bau_fia_matched | +9.9 | +10.3 | -8.4 | -29.7 |
| calibrated | no_harvest | +9.0 | +9.2 | -11.3 | -29.2 |
The index-driven Biomass Succession cells (SENSITIVITY) gave +2.0 to +13.7 percent in all eight cases. Under PnET-Succession the sign of the effect follows the climate model.

Limits. (1) Start-up transient: with published parameters carbon falls 14 percent (harvest) or 8 percent (no harvest) in the first five years before growing. (2) Year-0 stock is 0.9726 of the initial-communities stock (F5 1 percent rule not met). (3) The calibrated multiplier (1.6) was fitted to five-year pairs, that is to the transient, and overshoots afterward; it is reported because both were asked for and is not recommended. (4) Temperature and precipitation deltas are held after 2085 while CO2 keeps rising. (5) One model family, one parameter source, two GCMs; no disturbance other than harvest. (6) s = 8 subsample: see the check below.

Subsample check (addendum G1). Reference cells, seed 1234, both parameter sets and both harvest rules, s = 8 against s = 4 every 5 years (pnet_s8_vs_s4.csv, 84 rows): the largest difference is -0.78 percent (m = 1.0, bau_fia_matched, 2115), and at 2125 the differences are -0.64 to -0.48 percent. The 2 percent limit is met, so the cells are not rerun at s = 4. Assembled and pushed from OSC Cardinal on 28 December 2026 because firebreather has been unreachable since 25 December.

## Addendum H results (28 December 2026)

All 14 cells of Cardinal array 18410515 completed (12 split cells with 44 forced exits each, two 10-year spin-up cells). Published parameters (m = 1.0), 1-in-8 subsample, seed 1234. Tables: `pnet_split_H1.csv`, `pnet_spinup_H2.csv`, `pnet_net_increment_modifiers_H3.csv`, `eco_total_sums.csv`.

H1, CO2 against climate. With CO2 held at 382.8 ppm and climate changed, stock in 2125 under harvest is 3.8% and 18.6% below the reference (MPI-ESM1-2-HR, SSP2-4.5 and SSP5-8.5) and 21.9% and 50.8% below it (UKESM1-0-LL). With climate held and CO2 changed, stock is 19.2% (SSP2-4.5) and 35.6% (SSP5-8.5) above the reference. Without harvest the same figures are 6.2%, 21.1%, 26.2% and 50.2% below, and 18.0% and 30.9% above. The full-scenario effect differs from the sum of the two parts by -3.6 to +1.4 percentage points in six of eight cases at 2125 and by -18.3 (harvest) and -16.6 (no harvest) points for UKESM1-0-LL SSP5-8.5. Every gain in the full scenarios therefore comes from the CO2 response of the model.

H2, spin-up options (10-year reference cell, no harvest; Tg biomass at years 0, 5, 10). NoSpinup 741.86, 682.82, 756.27 (44 forced exits). SpinupLayersRescale 740.10, 729.18, 810.97 (101 forced exits). SpinupLayers 745.12, 752.81, 838.14 (48 forced exits). Year-0 stock is 0.9726, 0.9703 and 0.9769 of the initial-communities stock, so no option meets the 1% rule. The change over the first five years is -8.0%, -1.5% and +1.0%. No climate cell was rerun with another option.

H3, net increment modifiers (no harvest, all species; scenario net biomass change over reference net biomass change, mean of three seeds). Statewide by period (2025-2050, 2050-2075, 2075-2100, 2100-2125): MPI-ESM1-2-HR SSP2-4.5 1.26, 1.22, 1.22, 1.14; SSP5-8.5 1.28, 1.23, 1.04, 1.04; UKESM1-0-LL SSP2-4.5 0.93, 0.85, 0.72, 0.26; SSP5-8.5 0.93, 0.68, -0.47, -0.93. Reference net change is 324.8, 405.0, 226.3 and 77.4 Tg biomass by period. Ecoregion 59 has a reference change of 4.7, 9.9, 4.8 and -0.3 Tg, so its ratios are unstable and its last period should not be used. The first period includes the NoSpinup start-up decline. No species-level modifiers exist (DH1).

## Addendum I results: SpinupLayers rerun (28 December 2026)

All 30 cells of Cardinal array 18412659 completed (46 to 48 forced exits each). Published parameters (m = 1.0), 1-in-8 subsample, three seeds. Tables: `cells_trajectories_spl.csv`, `pnet_reference_spl_vs_nospinup.csv`, `pnet_effects_spl_vs_nospinup.csv`, `eco_total_sums_spl.csv`. Per addendum I3 these cells are the PnET panel of manuscript Figure 4 and the NoSpinup cells (addendum G) are the sensitivity case. The figure has not been redrawn yet.

Reference stock, mean of three seeds, Tg C at 2025, 2030, 2075, 2125. With harvest: 347.6, 327.3, 490.8, 489.8 (NoSpinup 346.1, 298.6, 490.8, 495.1). Without harvest: 347.6, 351.2, 691.8, 825.3 (NoSpinup 346.1, 318.5, 686.6, 828.3). The change over the first five years is -5.8% with harvest and +1.0% without (NoSpinup -13.7% and -8.0%).

Climate effect at 2125, percent of the reference, mean and range over seeds. With harvest: MPI-ESM1-2-HR SSP2-4.5 +15.2 (14.9 to 15.4), SSP5-8.5 +14.0 (13.8 to 14.2); UKESM1-0-LL SSP2-4.5 -6.5 (-6.6 to -6.4), SSP5-8.5 -33.9 (-34.1 to -33.7). Without harvest: +12.9 (12.9 to 13.0), +10.6 (10.6 to 10.6), -11.2 (-11.2 to -11.2), -35.7 (-35.7 to -35.7). At 2075 with harvest: +13.2, +13.9, -4.2, -8.4; without harvest: +11.1, +11.6, -5.7, -10.4. The largest difference from the NoSpinup effects across the 16 cases is 1.0 percentage point, and the largest range over seeds is 0.5 points.

The ecoregion sums reproduce the statewide totals for all 30 cells (largest relative difference 1.4e-9).
