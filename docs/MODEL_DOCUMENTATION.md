# Model documentation: data, assumptions and coding procedures

Northern Forest multi-model evaluation (Maine, New Hampshire, Vermont, Michigan, Wisconsin, Minnesota). This file answers the 8 December 2026 request for more detailed documentation of the modeling ensemble. It is drawn from the technical report and the files in this repository. Items marked "not recorded" were not found in the study files and should be supplied by the model's expert.

## 1. Common data

- Observations: US Forest Service FIA remeasurement pairs from the public FIADB tables, fully forested and undisturbed for the common set, first visits 1999 to 2003 for hindcast chains.
- Statewide targets: EVALIDator-equivalent totals computed from FIADB by two code paths (R and pandas): aboveground live dry biomass (DRYBIO_AG, no foliage, live trees with diameter of 1 in or more, forest land), gross growth, mortality, net growth and removals.
- Restricted inputs (true plot coordinates, pair level rows) stay on the analysis server. Only aggregate summaries are in this repository.

## 2. Scoring (MPI)

Five pillars: P1 accuracy (30), P2 hindcast (20), P3 realism (20), P4 harvest response (15), P5 trend (15). Points = 100 x max(0, 1 - e/0.5), where e = exp(S) - 1 and S is the absolute log ratio of model to observed. Grades: A 85, B 70, C 55, D 40. A row is tier 1 with pillar coverage of 0.65 or more. A hindcast horizon is scored only with 100 or more chains. Scores are compared within a state only.

Formal gate (2 November): statewide stock within 0.9 to 1.1 of FIA; gross growth, mortality and net growth within 0.85 to 1.15; gross growth rate in dense stands within 0.8 to 1.25. A state passes only if every exposed quantity is in band.

## 3. Engines

| Engine | Family | States | Source repository (as referenced by the framework code) | Formal gate |
|---|---|---|---|---|
| FVS default | individual tree | all six (NE and LS variants) | advanced-forestry-systems/fvs-modern | pass ME, NH, VT, WI; fail MI, MN (mortality) |
| FVS recalibrated | individual tree | all six | same, plus scalars in this repo | scored on holdout only |
| OSM 2.26.1 Acadian | individual tree | Maine | external (Open Stand Model) | fail (gross, net) |
| AcadianGY 14.1 and 14.3 | individual tree | Maine | holoros/fvs-acd | not in the verdict file read |
| CEM | plot imputation | all six | holoros/fia-cem-maine | fail all six (mortality, net) |
| LANDIS-II v8 Biomass Succession | landscape process | all six scored; scenarios Maine only | holoros/landis2HPC | pass five; fail MN |
| CBM-CFS3 with FVS curves | carbon budget | all six | holoros/multimodel-carbon (engines/cbm_gated) | fail all six |
| CBM-CFS3 with Gompertz curves | carbon budget | ME, MI, WI, MN presets | holoros/multimodel-carbon (engines/cbm_af) | Track B gate fail MI, MN, WI |
| FIA yield curves | empirical curves | all six | holoros/multimodel-carbon (engines/fia_curves) | in sample, tier 2 |

### FVS default
Setup: fvs-modern pinned binaries, no calibration keywords. The Northeast build matches the pinned binary to 1e-16 on 40 Maine pairs; the Lake States build matches on 38 of 40 Michigan pairs and differs by up to 4.1% on two. Fitting data behind the variant equations: not recorded. Known behavior: overpredicts net growth on cut plots; triples six state standing volume in 100 years with no harvest.

### FVS recalibrated
Cross-fitted arm: one gross growth scalar per fold applied in post-processing (12 fold scalars, 0.846 to 0.915), net growth recomputed as gross minus mortality. Registered arm: SDIMAX x 1.3 (Northeast) or 1.1 (Lake States) with FIXMORT 0.01, fitted on the fit half of the pairs and scored on holdout for C2 and P2 only. Fitting grid, loss and FIXMORT units: not recorded. MPI lift over default: 2.7 (Minnesota) to 15.8 (Maine) points.

### OSM (Maine)
Open Stand Model 2.26.1, Acadian variant, 5 yr cycles, as shipped with the Maine site index (BGI) table. Overlap of its calibration data with the scored pairs: unknown. NH and VT runs with BGI 3500 are sensitivity checks only.

### AcadianGY 14.1 and 14.3 (Maine)
Run through the holoros/fvs-acd engine files with the Maine region code and a 14 m site index. Build 14.3 was scored from a 2006 start after the 14.1 result was known, so it is post hoc. FIA plots were among the fitting data, so overlap with scored pairs is likely.

### CEM
Coarsened exact matching to remeasured FIA donor plots, same location donors excluded. State constants exist for Maine and Minnesota; NH, VT, MI and WI use the Maine fallback. Only 5 to 9% of treated conditions match a partly cut donor, so its harvest response is not interpretable.

### LANDIS-II
LANDIS-II v8 with Biomass Succession, 270 m cells, 5 yr step. Gross growth is ANPP to year 5, net growth is (B5 - B0)/5, mortality is the difference. Species by ecoregion tables are fitted per state to FIA plots and FIA net growth (partly in sample). The fit is an earlier calibration against FIA, not the inverse parameterization framework in trkN, and its only acceptance test was a 10 year behavioral gate (source off repository). Unverified from this repository: the next three statements come from a 17 December 2026 check against `bmax_vs_fia_p99_formal_20261102.csv` and the s43 climate test, both on OSC Cardinal and not committed here. In New Hampshire, Vermont, Michigan and Wisconsin the calibrated BiomassMax ceilings reach 1.15 to 2.83 times the FIA 99th percentile of stand biomass (maximum ratio; the median is about equal to the percentile), while Maine and Minnesota ceilings are below it (Maine 0.64 to 0.68). Fifty year no harvest runs therefore approach the ceiling almost linearly and are not comparable with the other engines without a caveat. No climate tables are used (an off repository test found them inert in Biomass Succession v7). Biomass Succession is version 7 per the run configuration; the exact extension build is not recorded.

### CBM-CFS3 with FVS curves
libcbm 2.10.2 driven by Chapman-Richards volume curves fitted to calibrated FVS projections of FIA conditions, so it is not independent of FVS. Harvest by a level rule or an age reset rule. In the 2.0% scenario Maine and Minnesota needed a clearcut only rerun (tracks/trkG_cbm_clearcut).

### CBM-CFS3 with Gompertz curves
The American Forests method (Papa et al. 2023; citation not verified, reference list not assembled): Gompertz merchantable volume on age by forest type group and productivity class. Lake States runs are a reconstruction of the published configuration. Output horizon is 2006 to 2100.

### FIA yield curves
Hybrid curve per forest type group, province and owner cell, with a state fallback, fitted to the scored plots (in sample). The scenario file must carry owner_regimes and scale_rcp (tracks/trkH_fia_curves_nohv). Starts at 68% to 79% of the 2024 FIA stock.

### Layers and candidates
Harvest choice (HCM2), the Garcia stand model (tracks/trkE_garcia, trkE_garcia_maptest), the land value join (tracks/trkI_nolte_landvalue) and LANDIS-PRO (suggested, not run) are described in their track READMEs and the technical report.

## 4. No harvest scenario protocol for expert modelers

Purpose: each expert runs no harvest in the core model with the original code, for comparison with the ensemble runs here.

- Extent: one or more of the six states, all forest land.
- Start: state the start year and the inventory used. Ensemble runs here start in 2000 (FVS), 2006 (Gompertz CBM) or 2025 (yield curves); CBM, CEM and LANDIS-II run 50 years.
- Harvest: none. Say whether natural disturbance and regeneration are on.
- Climate: none or baseline. Say which.
- Return per state and year (5 or 10 yr steps, at least 50 years): aboveground live biomass (Tg dry mass, live trees 1 in and larger, no foliage) or carbon with the fraction stated, forest area (ha), and gross growth and mortality if available.
- Reference values, no harvest, 50 years unless noted: FVS stem volume 2000 to 2100 +193% (default) and +107% (recalibrated), six state total; CBM with FVS curves +59% to +70%; Gompertz CBM +17% (MI), +31% (MN), +26% (WI); CEM +16% (NH) to +59% (WI); LANDIS-II Maine +91%; FIA yield curves +28% (NH) to +51% (MI). These are demonstration or sensitivity results, not projections.

## 5. Known gaps

Reference list not assembled (the Papa et al. citations in this repository are unverified); fitting data for default FVS and OSM not recorded; LANDIS-II extension version not recorded; Gompertz no harvest runs record 21 to 35 TgC of removals (unexplained); Wisconsin yield curve carbon and biomass diverge (unexplained).
