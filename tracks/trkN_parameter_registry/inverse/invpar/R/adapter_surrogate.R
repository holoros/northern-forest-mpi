# Surrogate engine: a Chapman-Richards style stand growth model with density dependent mortality.
# It exists to test the framework (recovery of known parameters). It is not a registry model and
# makes no claim about real forest dynamics.
#
# State: initial basal area ba0 (m^2 ha^-1) and site index si (m, base age reference 20 m).
# Rates are per year, evaluated at the initial state (a one step approximation).
#   f       = max(1 - ba0 / bmax, 0)                         (Chapman-Richards style approach to the asymptote)
#   gross   = k * (si / 20) * ba0 * f
#   mort    = mu * ba0 * (0.5 + ba0 / bmax)
#   ingrow  = ig * f
#   net     = gross - mort + ingrow
# phantom multiplies nothing: it is a deliberately unidentifiable parameter used to test that the
# profile based identifiability flag works.

surrogate_adapter <- function() {
  params <- tibble::tribble(
    ~name,     ~default, ~lower, ~upper, ~transform, ~unit,                     ~group,
    "k",       0.05,     0.01,   0.30,   "log",       "yr^-1",                   "growth",
    "bmax",    60,       30,     90,     "identity",  "m^2 ha^-1",               "growth",
    "mu",      0.02,     0.002,  0.08,   "log",       "yr^-1",                   "mortality",
    "ig",      0.40,     0.02,   1.50,   "log",       "m^2 ha^-1 yr^-1",         "ingrowth",
    "phantom", 1.0,      0.1,    10,     "log",       "dimensionless",           "calibration_scalar"
  )
  run <- function(theta, state, data) {
    b <- data$ba0
    f <- pmax(1 - b / theta[["bmax"]], 0)
    gross <- theta[["k"]] * (data$si / 20) * b * f
    mort <- theta[["mu"]] * b * (0.5 + b / theta[["bmax"]])
    ing <- theta[["ig"]] * f
    # a named list of equal length vectors is accepted as a data frame (faster inside the optimiser)
    list(cluster = data$cluster, gross = gross, mortality = mort, ingrowth = ing, net = gross - mort + ing)
  }
  list(name = "Surrogate Chapman-Richards (test only)", version = "0.1.0", params = params, run = run,
       required_cols = c("ba0", "si"),
       notes = "Test surrogate; phantom has no effect on any prediction by construction.")
}

# Simulate a data pack for one state from known true parameters. Cluster means are gamma
# distributed around the true prediction with coefficient of variation cv / sqrt(n_plots).
# Returns a tibble in data pack format (no coordinates, no plot ids).
simulate_pack <- function(state, truth, n_clusters = 300, seed = 1, cv = 1.0, n_folds = 5,
                          adapter = surrogate_adapter()) {
  with_seed(seed, {
    ba0 <- stats::runif(n_clusters, 5, 38)
    si <- stats::runif(n_clusters, 12, 28)
    n_plots <- sample(3:25, n_clusters, replace = TRUE)
    stratum <- cut(ba0, c(0, 15, 28, Inf), labels = c("ba_low", "ba_mid", "ba_high"))
    d <- tibble::tibble(state = state, cluster = sprintf("%s_c%04d", state, seq_len(n_clusters)),
                        stratum = as.character(stratum), fold = sample(rep_len(seq_len(n_folds), n_clusters)),
                        n_plots = n_plots, ba0 = ba0, si = si)
    pr <- adapter$run(truth, state, d)
    noisy <- function(mu) { sh <- n_plots / cv^2; stats::rgamma(n_clusters, shape = sh, scale = mu / sh) }
    d$gross <- noisy(pr$gross); d$mortality <- noisy(pr$mortality); d$ingrowth <- noisy(pr$ingrowth)
    d$net <- d$gross - d$mortality + d$ingrowth
    d
  })
}
