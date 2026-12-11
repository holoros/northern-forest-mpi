# Utilities: parameter transforms, seeds, config.

`%||%` <- function(a, b) if (is.null(a)) b else a

# Run expr with a fixed seed and restore the caller's RNG state afterwards.
with_seed <- function(seed, expr) {
  had <- exists(".Random.seed", envir = globalenv(), inherits = FALSE)
  if (had) old <- get(".Random.seed", envir = globalenv())
  on.exit({
    if (had) assign(".Random.seed", old, envir = globalenv())
    else if (exists(".Random.seed", envir = globalenv(), inherits = FALSE)) rm(".Random.seed", envir = globalenv())
  })
  set.seed(seed)
  force(expr)
}

transform_types <- c("identity", "log", "logit")
logit_box <- 8  # logit-transformed parameters are boxed to [-8, 8]

# natural scale -> transformed scale. logit is the position inside [lower, upper].
to_t <- function(x, transform, lower, upper) {
  vapply(seq_along(x), function(i) switch(transform[i],
    identity = x[i],
    log = log(x[i]),
    logit = stats::qlogis((x[i] - lower[i]) / (upper[i] - lower[i]))), numeric(1))
}

from_t <- function(t, transform, lower, upper) {
  vapply(seq_along(t), function(i) switch(transform[i],
    identity = t[i],
    log = exp(t[i]),
    logit = lower[i] + (upper[i] - lower[i]) * stats::plogis(t[i])), numeric(1))
}

param_box <- function(params) {
  tl <- vapply(seq_len(nrow(params)), function(i) switch(params$transform[i],
    identity = params$lower[i], log = log(params$lower[i]), logit = -logit_box), numeric(1))
  tu <- vapply(seq_len(nrow(params)), function(i) switch(params$transform[i],
    identity = params$upper[i], log = log(params$upper[i]), logit = logit_box), numeric(1))
  list(t_default = to_t(params$default, params$transform, params$lower, params$upper),
       t_lower = tl, t_upper = tu, range = tu - tl)
}

fmt_num <- function(x) ifelse(is.na(x), "", format(x, digits = 15, scientific = FALSE, trim = TRUE))

# Defaults and meaning of every config field are documented in DESIGN.md section 4.
default_config <- function() {
  list(
    targets = c("gross", "mortality", "net", "ingrowth"),
    target_weights = c(gross = 1, mortality = 1, net = 1, ingrowth = 1),
    slope_targets = "net", w_slope = 1, slope_sd = 0.1,
    w_ridge = 1,
    se_floor_rel = 0.01, min_clusters_per_stratum = 5,
    optim_method = "L-BFGS-B", n_starts = 4, cv_starts = 2, maxit = 300, seed = 1,
    run_cv = TRUE, run_boot = TRUE, run_profile = TRUE, n_cores = 1,
    n_boot = 200, boot_starts = 2, boot_idx = NULL, ci_level = 0.95,
    profile_points = 9, profile_delta = 3.84, flat_frac = 0.8, bound_tol = 0.01,
    emit_flat_as = "default",
    arm = "recal", scenario = "ALL", model_label = NULL,
    fit_data_label = NULL, notes_extra = "", source_host = "firebreather",
    verbose = FALSE
  )
}

merge_config <- function(user = list()) {
  cfg <- default_config()
  bad <- setdiff(names(user), names(cfg))
  if (length(bad)) stop("Unknown config field(s): ", paste(bad, collapse = ", "))
  for (n in names(user)) cfg[n] <- list(user[[n]])
  if (!all(cfg$targets %in% c("gross", "mortality", "net", "ingrowth")))
    stop("targets must be a subset of gross, mortality, net, ingrowth")
  if (!all(cfg$targets %in% names(cfg$target_weights)))
    stop("target_weights must name every target")
  if (!all(cfg$slope_targets %in% cfg$targets)) stop("slope_targets must be a subset of targets")
  if (!cfg$emit_flat_as %in% c("default", "calibrated")) stop("emit_flat_as must be default or calibrated")
  cfg
}
