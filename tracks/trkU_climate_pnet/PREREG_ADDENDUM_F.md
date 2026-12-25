# PERSEUS-ME climate track: pre-registration addendum F (cohort library patch, 25 December 2026)

Filed 25 December 2026 on firebreather before any patched build or run existed. Extends PREREG.md and addenda A to E (E md5
ed9632a864ad72e21fedb598ba808916), all unchanged. Freeze = md5 in PREREG_ADDENDUM_F.md5. Decisions by Aaron, 24 December 2026:
patch the cohort library (in place of excluding communities), and report the calibrated (m = 1.6, DE1) and published (m = 1)
runs side by side.

## F0. What was found (source reading only, no run)
The runtime dll Landis.Library.PnETCohorts-v2.dll (md5 e74d723170583ace292ec1af6163155d, Support-Library-Dlls-v8 commit 2c04464,
1 May 2025) corresponds to Library-PnET-Cohort commit f322046 (1 May 2025, "Fix for Infinite Loop"). In SiteCohorts.cs of that
commit the initialization repeats while (runAgain); two inner loops match cohort biomass (while (!match) at lines 729 and 889).
The loop at 889 stops after 1,000 iterations (loopCount). The loop at 729 has no limit and its non-positive or NaN exit applies
only while attempts < 3. DE2 and DE3 show each stalling community warned twice and then never returning, which is the third pass.

## F1. Patch (exits only; no equation, parameter or default is changed)
P1. Loop at line 729: count iterations and leave the loop after 1,000, the limit the loop at 889 already has; leave it at once
    when the trial biomass is NaN, on any attempt.
P2. Outer while (runAgain): if attempts exceeds 10, write a warning and stop repeating (runAgain = false).
P3. Every forced exit writes one line beginning "PATCH-F" with the community code, species, cohort age, target and trial
    biomass, so the number of forced exits and the biomass gap are counted from the log.
The patch is kept as a unified diff against f322046 with the md5 of the built dll. If P1 and P2 do not remove the stall, the
stalling statement is located by adding log lines only, and any further change is filed as addendum G before it is run.

## F2. Checks before any climate cell
C1. Pair builds (C2, NoSpinup, m = 1.0 and m = 1.6) rerun with the patched dll: site values must equal the unpatched values
    exactly (the pairs never stalled), and the log must hold no PATCH-F line. A difference is reported and stops the work.
C2. s = 8 no_harvest 10-year reference cell: must pass initialization and reach year 10; forced exits counted; year-0 stock
    against the initial-communities stock within 1 percent (D3 F5 rule), reported, not repaired.
C3. Timing from C2 sets the subsample s by the D4 rule (100-year cell under 6 days with at most 8 cores).

## F3. Cells
D4 design unchanged (reference, MPI-ESM1-2-HR and UKESM1-0-LL x SSP2-4.5 and SSP5-8.5; bau_fia_matched and no_harvest; seeds 1234,
2234, 3234; 2025 to 2125), run twice: m = 1.6 (calibrated, DE1) and m = 1.0 (published parameters). Typing per E2: SCENARIO, both
reported. Cardinal cost is estimated from C3 and stated to Aaron before the 60 cells are submitted.
