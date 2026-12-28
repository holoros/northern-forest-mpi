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
