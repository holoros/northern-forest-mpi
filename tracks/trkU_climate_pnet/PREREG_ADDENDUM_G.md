# PERSEUS-ME climate track: pre-registration addendum G (cell design after the patch checks, 25 December 2026)

Filed 25 December 2026 on firebreather before any 100-year PnET cell existed. Extends PREREG.md and addenda A to F (F md5
a9fbcda2033adc2c04fc1889e0fa9b77), all unchanged. Freeze = md5 in PREREG_ADDENDUM_G.md5.

## G0. Results of the F2 checks (see DEVIATIONS DF1 to DF3)
- C1: with one thread the unpatched pairs run twice and the patched pairs run once give byte-identical site values (md5
  41f3b53ad4eceda8343e1a5b370148cf, m = 1.6, job 18299121) and no PATCH-F line. With four threads the unpatched model is not
  reproducible run to run, so every cell below runs with Parallel 1.
- C2: the s = 8 no_harvest 10-year reference cell (m = 1.0) completes in 335 s on one core with 0.59 GB, 44 forced exits and 140
  NoSpinup warnings. Year-0 stock is 0.9726 of the initial-communities stock, outside the 1 percent F5 rule (reported, not
  repaired; the pair builds show the same 0.9736). The s = 8 expansion of the initial stock is 762.8 Tg against 762.548 Tg.
- C3 timing: about 56 minutes per 100-year cell at s = 8; statewide (s = 1) about 60 hours and about 38 GB per cell.

## G1. Subsample (deviation from D4)
D4 calls for statewide cells when one fits in 6 days on at most 8 cores, which it does. This addendum uses s = 8 instead, for
cost: 60 cells at s = 8 need about 60 core-hours in total, against about 3,600 core-hours (more if billed by memory) statewide,
and Aaron's routing rule asks for Cardinal use to be kept to an exception with the cost stated first. The cost of the choice
is sampling error, measured by one extra pair of reference cells at s = 4 (no_harvest and bau_fia_matched, seed 1234, both m):
the s = 8 and s = 4 statewide totals are reported side by side every 25 years. If they differ by more than 2 percent at any
reported year, the cells are rerun at s = 4 and that is stated. Totals are expanded by s squared.

## G2. Cells
30 cells of D4 (reference, MPI-ESM1-2-HR and UKESM1-0-LL x SSP2-4.5 and SSP5-8.5; bau_fia_matched and no_harvest; seeds 1234,
2234, 3234; 2025 to 2125) x m in {1.6, 1.0}; Parallel 1; patched runtime (dll md5 74baee6559cb80c46bf9158dc5cb4075); NoSpinup.
Run folders runs_s8/m{m}/{cell}. Forced exits (PATCH-F lines) are counted per cell and reported.

## G3. Quantities and typing (unchanged from C3, D5, E2)
Aboveground live carbon, Tg C = TotalBiomass map sum x cell area x 64 x 0.5 x c_pt; effect = scenario minus reference with the
same seed, harvest and m; mean of three seeds with the seed range. Typed SCENARIO; m = 1.6 is a calibrated growth parameter
(foliar N 60 percent above published) and m = 1.0 is the published parameter set, which loses biomass on undisturbed pairs;
both are reported. Compared with the addendum C index cells (SENSITIVITY) and the space-for-time bound.
