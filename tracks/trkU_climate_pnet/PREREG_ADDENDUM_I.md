# Pre-registration addendum I: Maine PnET climate cells with SpinupLayers

Filed 28 December 2026, before any cell of this addendum is run. Aaron chose the rerun on 28 December after seeing the addendum H2 diagnostic (change over the first five years: NoSpinup -8.0%, SpinupLayers +1.0%).

I1. Cells. 30 cells: climate in {ref, MPIESM12HR_ssp245, MPIESM12HR_ssp585, UKESM10LL_ssp245, UKESM10LL_ssp585} x harvest in {bau_fia_matched, no_harvest} x seed in {1234, 2234, 3234}. Published parameters (m = 1.0), 100 years, 1-in-8 subsample, one thread, patched cohort library (addendum F), same inputs and climate files as addendum G. The only change is InitialCommunitiesSpinup = SpinupLayers. Run folder runs_s8_spl/m1.0.

I2. Reported for every cell: completion, forced exits, stock by 5-year step. Headline: reference stock at 2025, 2030, 2075, 2125 and the climate effect at 2075 and 2125 as a percentage of the reference, mean and range over seeds.

I3. Use. If all 30 cells complete, these cells become the PnET panel of manuscript Figure 4 and the NoSpinup cells (addendum G) are reported as a sensitivity case. If any cell fails, the addendum G cells stay as the figure and the failure is reported. The year-0 stock is 0.9769 of the initial-communities stock under this option (H2), so the 1% rule is still not met and that is reported.

I4. Not done here. No calibrated (m = 1.6) cells, no split cells, no change to parameters, harvest or climate inputs.
