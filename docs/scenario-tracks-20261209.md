# Scenario, García, New York and CBM clearcut tracks (9 December 2026)

This note indexes the tracks added after the frozen six state scoring. None of them changes a registered score.

## Tracks

| Track | Path | Content | Status |
|---|---|---|---|
| D | tracks/trkD_scenarios | FVS no harvest and 2.0% yr-1 scenarios (default and recalibrated arms), CBM and CEM demonstration runs, QA and gate tables (PR 6) | scenario results verified against source files |
| E | tracks/trkE_garcia | García stand model fits and preliminary C2 net growth engine (PR 6) | preliminary, not an MPI score |
| F | tracks/trkF_ny_targets, tracks/trkF_ny_garcia | New York FIADB targets by two code paths, post hoc García C2 run (PR 7) | post hoc seventh state, out of sample |
| G | tracks/trkG_cbm_clearcut | CBM-CFS3 clearcut only rerun for Maine and Minnesota (PR 7) | demonstration, every CBM gate verdict is a fail |

## Key results

FVS six state total stem volume, 2000 to 2100: default no harvest +193%, default 2.0% yr-1 +69%, recalibrated no harvest +107%, recalibrated 2.0% yr-1 -1%. Harvest versus no harvest in 2100 is -42% (default) and -52% (recalibrated). The 2100 results are sensitivity experiments, not projections.

CBM-CFS3 over 50 years, aboveground live carbon: no harvest +59% to +70% in all six states; 2.0% yr-1 gives -60% to -69% (Maine and Minnesota from the clearcut rerun, -60% and -52%).

García C2 net growth ratio (model over observed): 0.52 to 0.76 in the six states, 0.48 in New York (3,557 pairs, pair correlation 0.00).

New York FIADB targets (2024 evaluations 362401 and 362403): stock 1,225.83 Tg, gross growth 34.22, mortality 12.79, net growth 21.44, removals 7.01 Tg yr-1, forest area 7.50 Mha. Stock, gross growth, mortality and net growth agree between the R and pandas paths to better than 1e-6. The EVALIDator comparison was not made.

## Gate definition

The formal gate compares exposed statewide quantities (stock, gross growth, mortality, net growth, density) with registered ratio bands around the FIA value (0.9 to 1.1 for stock). A state passes only if every exposed quantity is inside its band. CBM and CEM failed in all six states. LANDIS-II failed in Minnesota only.

## Restricted data

Plot level rows, a1 inputs and pair files stay on the analysis server. Only aggregate summaries are committed.

## Open items carried to the author

Maine ensemble basis (75.5 on AcadianGY 14.1, 76.05 on 14.3), the New Hampshire hindcast chain threshold, developer overlap disclosure for OSM and AcadianGY, the reference list, the Gompertz CBM horizon, FIA yield curve failures in all six states (job 17751119), and the García biomass mapping test.
