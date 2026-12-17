# Parameter registry, Northern Forest multi-model evaluation

parameter_registry.csv is a long format table (one row per model, state, arm, scenario and parameter) with 1,604 rows covering FVS default and recalibrated, OSM 2.26.1, AcadianGY 14.1 and 14.3, the Garcia stand model, HCM2 harvest choice, CBM-CFS3 (FVS curves and Gompertz curves), CEM, LANDIS-II and FIA yield curves, for ME, NH, VT, MI, WI and MN (state ALL where one value applies to every state). Columns and rules are in SCHEMA.md. Status is one of default, calibrated, fixed_by_design, scenario_setting or not_recorded. A not_recorded row means the parameter exists but its value could not be found in any file read; it is never filled by inference.

Large parameter sets (curve tables, species by ecoregion tables, per cell fits) sit in detail_*.csv files under trackA and trackB, referenced from the detail_file column. Every row carries source_file and source_md5, and REPORT.md in each track lists every source read.

Build: trackA and trackB rows are concatenated by assemble.py, which checks identical columns, valid status values and no dashes. The inverse parameterization framework is in inverse/invpar (R, base only; the scripts still carry the original server path trackC/invpar). It is a framework only: it has not been applied to LANDIS-II, FVS or any other scored model, and no calibration in this study came from it. Only a surrogate adapter is implemented and tested; adapters for FVS and the other engines are documented templates, not working code.

Known limits: Chapman-Richards coefficients for CBM with FVS curves are not stored anywhere found (tabulated curves only); Garcia fits are pooled over states; Garcia fold and HCM2 multinomial coefficients were re-extracted on 2026-12-11 and are marked UNVERIFIED.

The HCM2 schedule summary referenced by the harvest choice rows is not duplicated here: it is tracks/trkD_scenarios/results/schedule_summary.csv on main (byte identical to the file read).
