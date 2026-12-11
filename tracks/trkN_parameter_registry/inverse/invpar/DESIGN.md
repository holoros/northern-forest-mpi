# invpar design

Generalized inverse parameterization for the NCASI/PERSEUS Northern Forest multi-model
evaluation. Goal: calibrate any growth or carbon engine to US Forest Service FIA remeasurement
targets for any state and write the result to the parameter registry (schema in
`../../SCHEMA.md`, one row per parameter and state).

## 1. What it can and cannot do

Can:
- Fit a small set of engine parameters (a handful of scalars or multipliers, not a full
  coefficient set) so that aggregate predictions match FIA remeasurement aggregates: gross
  growth, mortality, net growth, ingrowth, per unit area per year, by state and stratum.
- Return percentile cluster bootstrap intervals, cross fitted held-out scores, a profile based
  identifiability flag, and registry rows.
- Add a state with data only; add an engine with one adapter file.

Cannot (honest limits):
- Real engine adapters are NOT implemented and NOT tested. Only the surrogate engine is
  tested. `R/adapter_template.R` documents how an FVS gross growth scalar and an SDIMAX
  multiplier adapter would be written; it calls nothing.
- Not a replacement for fitting model forms (see the pre flight list below). It tunes scalars
  on a model form someone else chose.
- Intervals are conditional on the model form, the data pack, the bounds and the loss weights.
  The bootstrap resamples clusters, so it captures sampling variation of the targets, not model
  discrepancy. Treat intervals as lower bounds on real uncertainty.
- Aggregate targets only. Individual tree or plot level likelihoods are out of scope.
- The surrogate evaluates rates at the initial state (one step approximation); a real engine
  would project through the remeasurement interval.
- Net growth is defined as gross - mortality + ingrowth, so it is not independent of the other
  three targets and carries extra weight in the default loss (set `target_weights` to change).
- The identifiability threshold (profile rise of 3.84 loss units) is a chi square heuristic,
  not exact, because the loss weights assume independent aggregates.

## 2. Components

| File | Role |
|---|---|
| `R/adapter.R` | adapter contract and `validate_adapter()` |
| `R/data_pack.R` | data pack schema, `read_pack()`, privacy guard, `make_targets()` |
| `R/loss.R` | loss, slope term, ridge |
| `R/optimize.R` | bounded multi start `optim` in transformed space (base R) |
| `R/diagnostics.R` | cross fitting, cluster bootstrap, loss profile |
| `R/calibrate.R` | `calibrate()`, `as_registry_rows()`, `write_registry()` |
| `R/adapter_surrogate.R` | working surrogate engine and `simulate_pack()` |
| `R/adapter_template.R` | documented stub for real engines |
| `tests/test_recovery.R` | headless recovery test, exit status 1 on failure |

### Adapter contract
A list with `name`, `version`, `params` (data frame: `name, default, lower, upper, transform,
unit`; optional `group`, `description`), `run(theta, state, data)`, optional `notes`,
`required_cols`, `registry_model`. `theta` is a named numeric vector on the natural scale.
`data` is the cluster rows of one state. `run()` returns one row per cluster with `cluster`,
`gross`, `mortality`, `ingrowth` (and `net`, otherwise derived), per unit area per year in the
unit of the pack. Transforms: `identity`, `log`, `logit` (position inside the bounds, boxed to
[-8, 8]). Search happens in the transformed space inside the transformed bounds.

### Data pack (CSV schema)
One file `clusters.csv` (or any CSV path). One row per cluster, aggregated or plot cluster level
only. Never coordinates, never plot ids: `read_pack()` stops if a column looks like one
(lat, lon, x, y, coord*, plt_cn, plot_id, geometry, and similar).

| column | type | note |
|---|---|---|
| state | chr | state code |
| cluster | chr | aggregation cell id, unique within state, not a plot id and not coordinate derived |
| stratum | chr | reporting stratum for aggregate targets (density class, forest type group) |
| fold | int | cross fitting fold id supplied by the user (use spatial or cell blocks) |
| n_plots | int | remeasured plots pooled in the cluster; the weight |
| gross, mortality, net, ingrowth | num | observed cluster mean per unit area per year |
| engine covariates | num | aggregated initial state the engine needs (surrogate: `ba0`, `si`) |

Targets are weighted (`n_plots`) stratum means; the standard error comes from the spread of the
cluster means with an effective cluster count (floor `se_floor_rel` x |mean|). Strata with fewer
than `min_clusters_per_stratum` clusters are dropped. Bootstrap resample lists: by default the
framework resamples cluster rows; supply `config$boot_idx` (a list of integer row index vectors
into the state's cluster rows) to use your own resamples.

### Loss (all weights are config fields; defaults in `default_config()`)
`L(theta) = sum_k w_k z_k^2 + w_slope * sum_s ((b_s - 1)/slope_sd)^2 + w_ridge * sum_j ((t_j - t_j,default)/range_j)^2`

- `z_k = (predicted aggregate - observed aggregate) / SE`, for each stratum x target; `w_k` from
  `target_weights` (default 1 each).
- `b_s` is the slope of observed on predicted across clusters for the targets in
  `slope_targets` (default `net`). It counters attenuation: a model whose predictions are too
  compressed has b > 1. Defaults `w_slope = 1`, `slope_sd = 0.1` (a slope miss of 0.1 costs 1
  unit, the same as a 1 SE aggregate miss).
- Ridge is range normalized in transformed space; default `w_ridge = 1` is deliberately weak
  (moving a parameter 5% of its range costs 0.0025). It only decides parameters the data do not,
  and keeps them at the default.

### Optimizer and diagnostics
- `optim` L-BFGS-B (or Nelder-Mead with clipping), `n_starts` (default 4: the default plus random
  starts inside the central 80% of the box). Reported: best code, how many starts reached the
  best loss, bound hits (`bound_tol`).
- Cross fitting: `fold` column; fit on K-1 folds, score the data loss (z term only) and cluster
  level RMSE of net on the held-out fold, for default and fitted theta. Held-out improvement is
  the summed difference.
- Bootstrap: `n_boot` cluster resamples (default 200), refit warm started at the full data
  optimum plus the default, percentile `ci_level` (default 0.95) intervals. `n_cores` uses
  `parallel::mclapply`.
- Profile (prior/posterior style): for every parameter, the data loss (no ridge) over its whole
  prior box with the other parameters re-optimised. The data supported region is where the
  profile stays within `profile_delta` (3.84) of the minimum. `contraction = 1 - extent/box`
  compares posterior like width with the prior box. A parameter is flagged flat when the region
  covers at least `flat_frac` (0.8) of the box.

### Output
`calibrate(adapter, state, data, config)` returns an `invpar_fit` with `theta`, `theta_default`,
`intervals`, `boot`, `profile`, `diagnostics` (convergence, identifiability, loss at default and
optimum, held-out improvement, targets used) and the pack md5. `as_registry_rows(fit)` gives the
24 registry columns. Calibrated parameters get status `calibrated`, `default_value`, interval
bounds, `interval_type` "95% bootstrap", `n_fit` (total remeasured plots), `fit_data`,
`derivation`, `source_file`, `source_md5`. A flat parameter is emitted as status `default`
(value held at default, no interval) with a note, unless `emit_flat_as = "calibrated"`.
`write_registry(rows, path)` appends to a CSV (writes the header when the file is new). The
registry `model` column takes `adapter$registry_model` (or `config$model_label`); the registry
schema lists the accepted model names, so a real adapter must set one of them.

## 3. Pre flight sanity checks (Aaron's)
Run these before trusting any calibration; the framework supports but does not enforce them.
1. Is the model form defensible? Calibrating a scalar cannot fix a wrong functional form. Check
   residuals by stratum and the law-like stand relations (Bakuzis style) first.
2. Is the extrapolation domain honest? Fit strata and covariate ranges bound where the
   parameters apply. Do not apply a calibrated value outside the range of the pack.
3. Is uncertainty quantified? Always run the bootstrap and profile, report intervals, and carry
   the held-out improvement; an interval from `run_boot = FALSE` is not an interval.
4. Attenuation bias: when a continuous response is predicted from many predictors, predictions
   shrink toward the mean and tails are underpredicted. Keep the slope term on, inspect the
   observed on predicted slope of the held-out folds, and do not report only RMSE.
Also: a flat profile means the data say nothing about that parameter; do not publish its value
as an estimate.

## 4. Restricted data rule
FIA true coordinates and JDI per parcel data never leave firebreather. Only fitted parameters
and aggregates leave. Packs hold cluster aggregates only (the privacy guard rejects coordinate
and plot id columns). Registry rows carry aggregate facts only. Any adapter that builds stand
lists from true coordinates or JDI data runs on firebreather and returns only cluster level
predictions. Simulated test packs contain no FIA data.

## 5. Config fields
`targets, target_weights, slope_targets, w_slope, slope_sd, w_ridge, se_floor_rel,
min_clusters_per_stratum, optim_method, n_starts, cv_starts, maxit, seed, run_cv, run_boot,
run_profile, n_cores, n_boot, boot_starts, boot_idx, ci_level, profile_points, profile_delta,
flat_frac, bound_tol, emit_flat_as, arm, scenario, model_label, fit_data_label, notes_extra,
source_host, verbose`. Unknown fields are an error. See `R/utils.R` for defaults.

## 6. Adding a state
Data only. Add rows for the state to a pack (same columns), then
`calibrate(adapter, state = "VT", data = "path/to/pack", config)`. No code change. Make sure each
stratum has at least `min_clusters_per_stratum` clusters and that `fold` blocks are defined for
the new state.

## 7. Adding an engine
Copy `R/adapter_template.R`, set `params` (defaults must be the engine's shipped values),
implement `run()` (live call or interpolation of per pair projections produced on firebreather),
list engine covariates in `required_cols`, set `registry_model` to a name accepted by the
registry schema, then run `validate_adapter()` and a small recovery test of your own: simulate
targets from the engine at known parameter values and check they are recovered. Cost warning for
live engines: loss evaluations number roughly n_starts x iterations x (1 + n_boot) plus profile
fits, so budget engine runtime or use per pair projection grids.

## 8. Test status
`tests/test_recovery.R` (surrogate engine, two simulated states with different truths) is the
only test. Its log and the history of how its pass criterion was set are in the final report;
`tests/run1_single_seed_criterion.log` is the first run, kept as is.
