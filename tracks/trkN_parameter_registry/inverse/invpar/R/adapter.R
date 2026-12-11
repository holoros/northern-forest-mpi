# Adapter contract.
#
# An adapter is a plain list:
#   name      chr   engine name (registry `model` column unless registry_model is given)
#   version   chr   engine version or commit
#   params    data frame: name, default, lower, upper, transform (identity|log|logit), unit
#             optional columns: group (registry parameter_group), description
#   run       function(theta, state, data) -> data frame (or named list of equal length vectors) keyed to targets
#               theta: named numeric vector on the natural scale
#               state: state code, for engines with state specific setup
#               data:  the cluster rows of one state (the data pack rows), in the pack order
#             returns one row per input row with column `cluster` (the pack cluster id) and
#             predicted per unit area per year values in columns gross, mortality, ingrowth
#             (and net; if net is absent it is computed as gross - mortality + ingrowth).
#   notes     optional chr
#   required_cols  optional chr, engine covariates that the pack must contain
#   registry_model optional chr, registry `model` label

validate_adapter <- function(adapter) {
  if (!is.list(adapter)) stop("adapter must be a list")
  miss <- setdiff(c("name", "version", "params", "run"), names(adapter))
  if (length(miss)) stop("adapter is missing: ", paste(miss, collapse = ", "))
  if (!is.function(adapter$run)) stop("adapter$run must be a function")
  if (!identical(names(formals(adapter$run))[1:3], c("theta", "state", "data")))
    stop("adapter$run must have arguments (theta, state, data)")
  p <- adapter$params
  need <- c("name", "default", "lower", "upper", "transform", "unit")
  if (!is.data.frame(p) || !all(need %in% names(p)))
    stop("adapter$params needs columns: ", paste(need, collapse = ", "))
  if (anyDuplicated(p$name)) stop("duplicate parameter names")
  if (!all(p$transform %in% transform_types)) stop("transform must be one of ", paste(transform_types, collapse = ", "))
  if (any(!is.finite(p$default) | !is.finite(p$lower) | !is.finite(p$upper))) stop("params must be finite")
  if (any(p$lower >= p$upper)) stop("lower must be below upper")
  if (any(p$default < p$lower | p$default > p$upper)) stop("default must lie inside [lower, upper]")
  if (any(p$transform == "log" & p$lower <= 0)) stop("log transform needs lower > 0")
  if (any(p$transform == "logit" & (p$default <= p$lower | p$default >= p$upper)))
    stop("logit transform needs default strictly inside the bounds")
  invisible(adapter)
}

adapter_defaults <- function(adapter) stats::setNames(adapter$params$default, adapter$params$name)
