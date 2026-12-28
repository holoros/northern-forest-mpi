# Pre-registration addendum J: CO2 and climate split under SpinupLayers

Filed 28 December 2026, before any cell of this addendum is run. Reason: the review of addenda H and I found that the split (H1) exists only for the NoSpinup cells, while addendum I makes the SpinupLayers cells the figure. A statement about the source of the gains cannot be attached to the figure without the split under the same setting.

J1. Cells. 12 cells: the six split climates of addendum H1 (four climate-only, two CO2-only; files unchanged, md5 list in SPLIT_CLIMATE_MD5.txt) x harvest in {bau_fia_matched, no_harvest}, seed 1234, published parameters (m = 1.0), 100 years, 1-in-8 subsample, one thread, patched library, InitialCommunitiesSpinup = SpinupLayers. Run folder runs_s8_spl/m1.0. Reference and full-scenario cells are the seed 1234 cells of addendum I.

J2. Reported: completion and forced exits; for 2075 and 2125 and both harvest settings, the full, climate-only and CO2-only effect in Tg C and in percent of the reference, and the residual (full minus the sum of the parts). A residual smaller in absolute value than 1 percentage point is reported as not distinguishable from zero, because the seed range of a full effect is up to 0.5 points.

J3. Wording rule set in advance. "Climate alone lowers stock" is stated only for the cases where the climate-only effect is negative at both years; cases where it is positive or inside 1 point of zero are named.

J4. Not done here: no new seeds, no calibrated cells, no modifiers.
