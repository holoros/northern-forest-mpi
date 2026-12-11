# Parameter registry schema (long format, one row per parameter value)

File: `parameter_registry.csv`, UTF-8, comma separated, header row, no index column. A track writes its own `rows_<track>.csv` with exactly these columns in this order; the main thread concatenates them.

| column | meaning |
|---|---|
| model | FVS default; FVS recalibrated; OSM; AcadianGY 14.1; AcadianGY 14.3; CEM; LANDIS-II; CBM-CFS3 (FVS curves); CBM-CFS3 (Gompertz curves); FIA yield curves; Garcia stand model; Harvest choice (HCM2) |
| model_version | version, build or commit as recorded (blank if not recorded) |
| state | ME, NH, VT, MI, WI, MN, or ALL when one value applies to every state, or a variant such as NE or LS in `notes` |
| arm | arm, fold, configuration or run set name (for example default, recal, cross_fit_fold_3, evaluation_run_set, v24); blank if none |
| scenario | registered_scoring, no_harvest, h2pct, or ALL |
| parameter_group | short group name (for example growth, mortality, ingrowth, site, yield_curve, calibration_scalar, scenario_setting) |
| parameter | parameter name exactly as used by the model code or config |
| value | numeric value as text without rounding; for a categorical setting the literal text |
| value_type | numeric, integer, categorical, boolean, file, or vector_summary |
| unit | unit or blank; use exponent form (Mg ha^-1) in plain text |
| status | default (model as shipped), calibrated (estimated from data for this project), fixed_by_design (set by protocol, not estimated), scenario_setting, or not_recorded (a parameter is known to exist but its value was not found) |
| default_value | the value of the same parameter in the shipped default when status is calibrated, else blank |
| interval_lower | lower bound of a stated interval, blank if none |
| interval_upper | upper bound, blank if none |
| interval_type | for example 95% bootstrap, fold range, SE, none |
| n_fit | sample size of the fit (pairs, plots, stands, conditions) if recorded |
| fit_data | data the value was fitted or tuned to, or blank for defaults |
| derivation | one sentence on how the value was obtained, including the loss or rule and the code that produced it |
| detail_file | path, relative to the track folder, of a larger table with the full parameter set (curve parameters by cell, species by ecoregion tables), blank if none |
| source_file | absolute path on the host where the value was read |
| source_host | firebreather, cardinal, or repo path |
| source_md5 | md5 of source_file at extraction time |
| extracted_on | YYYY-MM-DD |
| notes | caveats; mark anything unverified with UNVERIFIED |

Rules for every track. Never invent a value: a parameter that exists but whose value cannot be found gets a row with status not_recorded and a note saying where it was looked for. Read values from the actual run configs, fitted outputs and engine files used in the runs, not from README prose; when README prose and a file disagree, record the file value and say so in notes. Aggregated or fitted values only: no FIA plot coordinates, plot identifiers or per plot records, and no JDI data. No em dashes. Do not print, copy or log any token. Do not push to GitHub or Zenodo and do not send anything to an outside party. Cardinal is read only for this job; its default command timeout is 15 seconds, so pass a longer timeout and keep commands small. Write outputs only under the track folder on firebreather. Finish with a short report: rows written per model and state, what was not found, and a content inventory (every source file read with md5).
