# Adapter template for a real engine. Nothing here calls an engine. Copy this file, rename the
# function, fill in the three marked functions, and keep the contract in R/adapter.R.
#
# First two real candidates (neither is implemented or tested here):
#
# 1. FVS gross growth scalar. Parameter `gross_scalar` (log transform, default 1, bounds 0.5 to 1.5)
#    multiplies the large tree diameter growth (FVS keyword READCORD / REGDMULT family, variant
#    specific; confirm the keyword in the variant's keyword guide before use). run() writes one
#    keyword file per cluster (or per pair, then aggregates to the cluster), runs the variant
#    binary (or rFVS) for the remeasurement interval, and reads the FVS_Summary / FVS_Mortality
#    tables. gross = survivor growth, mortality = volume or basal area of trees dying in the interval,
#    ingrowth = recruitment (FVS regeneration plus ingrowth handling must match the FIA definition).
#
# 2. FVS SDIMAX multiplier. Parameter `sdimax_mult` (log, default 1, bounds 0.6 to 1.4) scales the
#    variant's maximum SDI via the SDIMAX keyword (one multiplier on the species or forest type
#    values). It acts mainly through density dependent mortality, so it needs mortality and net
#    targets in dense strata to be identifiable.
#
# Two ways to implement run():
#   (a) Live call: loop over data rows, build the stand list from the aggregated initial state,
#       call the engine, collect predictions. Cost is the engine runtime times the loss evaluations
#       (starts x iterations x bootstrap), so keep n_clusters modest or use (b).
#   (b) Per pair projections: read projections that were produced once per pair on a grid of
#       parameter values (for example 7 values of each scalar), and interpolate predictions between
#       grid points inside run(). Fast enough for bootstrap, but accurate only inside the grid.
# Restricted data: stand lists built from FIA true coordinates or JDI parcel data stay on
# firebreather; only the aggregated predictions (one row per cluster) enter the data pack.

engine_template_adapter <- function(pack_covariates = c("ba0")) {
  params <- tibble::tribble(
    ~name,          ~default, ~lower, ~upper, ~transform, ~unit,          ~group,
    "gross_scalar", 1,        0.5,    1.5,    "log",       "dimensionless", "calibration_scalar",
    "sdimax_mult",  1,        0.6,    1.4,    "log",       "dimensionless", "mortality"
  )
  run <- function(theta, state, data) {
    # Input: theta (named: gross_scalar, sdimax_mult), state code, data (cluster rows with the
    # covariates listed in required_cols). Output: data frame with cluster, gross, mortality,
    # ingrowth (per unit area per year, same unit as the pack). Replace this stop() with the
    # engine call or the grid interpolation described above.
    stop("engine_template_adapter$run is a template and does not call any engine")
  }
  list(name = "Engine template", version = "unset", params = params, run = run,
       required_cols = pack_covariates, registry_model = NULL,
       notes = "Template only. Not implemented, not tested against FVS.")
}
