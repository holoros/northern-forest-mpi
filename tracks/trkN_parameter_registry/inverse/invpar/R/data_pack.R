# Data pack: one CSV (clusters.csv) of aggregated or plot-cluster level rows. Never coordinates,
# never plot identifiers. A cluster is an aggregation cell (for example an equal area hex or a
# county by forest type cell) that contains n_plots remeasured FIA plots.

pack_schema <- function() {
  tibble::tribble(
    ~column, ~type, ~required, ~description,
    "state", "chr", TRUE, "State code (ME, NH, VT, MI, WI, MN, ...)",
    "cluster", "chr", TRUE, "Aggregation cell id, unique within state. Not a plot id, not derived from coordinates",
    "stratum", "chr", TRUE, "Reporting stratum used to form aggregate targets (for example density class or forest type group)",
    "fold", "int", TRUE, "User supplied cross fitting fold id (blocks of clusters, ideally spatial blocks)",
    "n_plots", "int", TRUE, "Number of remeasured plots pooled in the cluster (weight)",
    "gross", "num", FALSE, "Observed gross growth per unit area per year (cluster mean)",
    "mortality", "num", FALSE, "Observed mortality per unit area per year (cluster mean)",
    "net", "num", FALSE, "Observed net growth per unit area per year (cluster mean)",
    "ingrowth", "num", FALSE, "Observed ingrowth per unit area per year (cluster mean)",
    "<engine covariates>", "num", FALSE, "Aggregated initial stand state the engine needs (for the surrogate: ba0, si)"
  )
}

forbidden_col_regex <- paste0("^(lat|lon|long|lng|latitude|longitude|x|y|easting|northing|geometry|geom|wkt|",
                              "plt_cn|plot_cn|plot_id|plotid|plot|cn|plt|subp|subplot_id)$|coord|_cn$|fuzz")

validate_pack <- function(x, required_cols = character()) {
  bad <- names(x)[grepl(forbidden_col_regex, names(x), ignore.case = TRUE)]
  if (length(bad)) stop("Data pack rejected: column(s) look like coordinates or plot identifiers: ",
                        paste(bad, collapse = ", "), ". Aggregate first.")
  need <- c("state", "cluster", "stratum", "fold", "n_plots", required_cols)
  miss <- setdiff(need, names(x))
  if (length(miss)) stop("Data pack is missing column(s): ", paste(miss, collapse = ", "))
  if (anyNA(x$cluster) || anyNA(x$stratum) || anyNA(x$n_plots)) stop("NA in cluster, stratum or n_plots")
  if (any(x$n_plots <= 0)) stop("n_plots must be positive")
  if (anyDuplicated(x[c("state", "cluster")])) stop("cluster must be unique within state")
  invisible(x)
}

pack_file <- function(path) if (dir.exists(path)) file.path(path, "clusters.csv") else path

read_pack <- function(path, state = NULL, required_cols = character()) {
  f <- pack_file(path)
  if (!file.exists(f)) stop("Data pack not found: ", f)
  x <- readr::read_csv(f, show_col_types = FALSE, progress = FALSE,
                       col_types = readr::cols(state = "c", cluster = "c", stratum = "c", fold = "i", n_plots = "d",
                                               .default = readr::col_guess()))
  validate_pack(x, required_cols)
  if (!is.null(state)) {
    x <- x[x$state == state, , drop = FALSE]
    if (!nrow(x)) stop("No rows for state ", state, " in ", f)
  }
  x
}

# Aggregate targets: weighted (n_plots) means per stratum and target with SE from the cluster
# spread (effective number of clusters from the weights). Strata with fewer than
# min_clusters clusters are dropped. All rows of the returned list are aligned.
make_targets <- function(cl, cfg, min_clusters = cfg$min_clusters_per_stratum) {
  tg <- cfg$targets
  miss <- setdiff(tg, names(cl))
  if (length(miss)) stop("Data pack lacks target column(s): ", paste(miss, collapse = ", "))
  n_by <- table(cl$stratum)
  keep <- names(n_by)[n_by >= min_clusters]
  if (!length(keep)) stop("No stratum has at least ", min_clusters, " clusters")
  cl <- cl[cl$stratum %in% keep, , drop = FALSE]
  strata <- sort(unique(cl$stratum))
  idx <- lapply(strata, function(s) which(cl$stratum == s))
  names(idx) <- strata
  w <- cl$n_plots
  obs_m <- as.matrix(as.data.frame(cl)[, tg, drop = FALSE])
  tbl <- dplyr::bind_rows(lapply(strata, function(s) {
    i <- idx[[s]]; ww <- w[i]; neff <- sum(ww)^2 / sum(ww^2)
    o <- vapply(tg, function(t) sum(ww * obs_m[i, t]) / sum(ww), numeric(1))
    se <- vapply(tg, function(t) {
      m <- sum(ww * obs_m[i, t]) / sum(ww)
      sqrt(sum(ww * (obs_m[i, t] - m)^2) / sum(ww) / neff)
    }, numeric(1))
    tibble::tibble(stratum = s, target = tg, obs = unname(o),
                   se = pmax(unname(se), cfg$se_floor_rel * abs(unname(o)), 1e-8),
                   n_clusters = length(i))
  }))
  tbl$wt <- unname(cfg$target_weights[tbl$target])
  list(cl = cl, idx = idx, w = w, tg = tg, obs_m = obs_m, tbl = tbl)
}
