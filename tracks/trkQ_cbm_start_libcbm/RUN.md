# trkQ CBM start stock from the October FIA mean AGB curves (libcbm, Maine)

Date 2026-12-22. Host: Cardinal (OSC, PUOM0008), job 18178143, 1 core, 96 s, exit 0. Python 3.12.4, pandas 2.3.3, numpy 2.0.2, scipy 1.13.1, numba 0.60.0, libcbm 2.10.4. Maine AIDB (spatial_unit and parameter tables only).

Method. The script builds a libcbm SIT whose inventory is the TreeMap 2020 area by species (c1), ecoregion (c2), October curve group (c3) and 5 yr age, 6.766 Mha. Volume yield curves are inverted numerically so that libcbm's own volume to biomass conversion reproduces the October FIA mean AGB curve of each group (AGB = softwood and hardwood merchantable, foliage and other pools divided by the 0.5 biomass to carbon rate). The update is damped (ratio^0.6, ratio clipped to 0.5 to 2), the best of 25 iterations by area weighted mean absolute error is kept, and no scaling constant is applied. Age 0 cells (about 0.3 percent of area) start at age 5.

Result. Aggregate AGB at t=0 is 107.82 Mg ha-1 (729.5 Tg) against the target 107.67 Mg ha-1 (728.5 Tg). At t=5 with no disturbance it is 115.19 Mg ha-1 (779.4 Tg) against 115.05 Mg ha-1 (778.4 Tg). All six curve groups are within 0.3 percent of target at t=0 and t=5 (start_by_group.csv).

Known residual. The per age cell calibration did not meet the 0.5 percent gate: best iteration area weighted mean absolute error 0.75 percent, and 99 of 1,650 stratum by age cells (ages 5 to 15, mostly oak and white pine and pine hardwood strata) miss by more than 5 percent. Those cells carry 4.08 percent of the area (276,081 ha). A per cell bisection variant was tried and was worse (area weighted mean absolute error 2.7 percent, max cell error 19.8, 282 cells above 0.5 percent), which suggests libcbm's volume to AGB response is not monotone in volume. That cause was not confirmed. The bisection variant is not included.

Files. cbm_start_oct.py (md5 b46e2c74cebe6bb3e37506c6f5454f80, run as cbm_start_oct_v2.py), inversion_history.csv, start_by_group.csv, start_stock_projection_nodist.csv. Aggregates only. Inputs (strata and curve tables) are TreeMap 2020 and October curve aggregates and are not committed here. The script imports adapt_to_libcbm.py from ~/repos-mirror/cbm_maine/08_cbm_runs.

Zenodo: not applicable, intermediate result.
