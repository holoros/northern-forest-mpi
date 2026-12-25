# PERSEUS-ME climate track: pre-registration addendum E (PnET-Succession, resumed 24 December 2026)

Filed 24 December 2026 on firebreather before any value below existed. Extends PREREG.md and addenda A to D, all unchanged.
Freeze = md5 in PREREG_ADDENDUM_E.md5. Compute: OSC Cardinal (PUOM0008), the host Aaron named for this track on 13 November
2026; resumed on his instruction of 24 December 2026 ("resume with next steps using pnet and landis").

## E0. State found (no new value computed)
- D2 calibration. With SpinupLayersRescale (release_stage/calibration_grid.csv) the net growth ratio on 3,782 undisturbed
  pairs is 0.153 at m = 1 and 1.023 at m = 1.4, the upper grid edge. With NoSpinup (release_stage_ns, the option DP4 fixed for
  every run) it is -0.267 at m = 1 and 0.606 at m = 1.4, so no grid value reaches observed growth and the loss is undefined
  at and below m = 1.1. By the D2 edge rule m = 1 is used in both cases (M_USED 1.0).
- D4 climate cells: none run. Landscape initialization stalls under NoSpinup after the warning "initial community N could not
  initialize properly on first attempt using NoSpinup. Reprocessing." (statewide and s = 8, Parallel 1, 12 h timeouts, jobs
  16723117_0 to _2).

## E1. Initialization diagnostic (not a result; decides inputs only)
Job pnet_initdiag: the s = 8 no_harvest 10-year reference cell with (0) inputs unchanged, (1) cohorts under 5 g m-2 dropped,
(2) cohorts under 25 g m-2 dropped, 20 minutes each. If a threshold removes the stall, climate cells use the smallest such
threshold, and the dropped share of initial biomass is reported (F2, F6). If neither does, the stall is traced by community
(bisection on map codes) before any other change. No model source is patched without a further addendum.

## E2. Calibration grid extension
The D2 grid is extended upward to m in {1.5, 1.6, 1.7, 1.8, 1.9, 2.0}, same pairs, loss, county cross-fitting and decision
rule (m_cf if the cross-fitted loss is below the loss at m = 1 and the optimum is interior to 0.6 to 2.0, else m = 1).
Realism report, not a gate: the implied FolN (published HF316 value x m_cf) per species group is listed beside the published
value. A multiplier at or above 1.4 means foliar N at least 40 percent above the published parameter, so a calibrated run is
typed SCENARIO with a calibrated growth parameter, and the m = 1 result is always reported beside it. If the optimum is
still at the 2.0 edge, m = 1 is used and PnET-Succession is reported as failing the growth check for Maine.

## E3. Unchanged
D4 cell design (30 cells, subsample rule), D5 comparison and typing, all restricted-data rules.
