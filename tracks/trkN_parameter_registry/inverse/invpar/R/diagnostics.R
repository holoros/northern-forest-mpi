# Cross fitting, cluster bootstrap and loss profiles.

# Data only loss (aggregate z term) at t on a target set; no slope, no ridge.
z_loss <- function(adapter, state, tg, cfg, box, t) {
  make_loss(adapter, state, tg, cfg, box, ridge = FALSE, slope = FALSE)(t)
}

# Cluster level RMSE of the primary target (net if present, else the first target).
rmse_primary <- function(adapter, state, cl, cfg, t) {
  p <- adapter$params
  th <- stats::setNames(from_t(t, p$transform, p$lower, p$upper), p$name)
  m <- predict_matrix(adapter, th, state, cl, cfg$targets)
  j <- if ("net" %in% cfg$targets) match("net", cfg$targets) else 1
  sqrt(mean((as.data.frame(cl)[[cfg$targets[j]]] - m[, j])^2))
}

# Fit on K-1 folds, score on the held-out fold. Folds are the user supplied `fold` column.
cross_fit <- function(adapter, state, cl, cfg, box) {
  folds <- sort(unique(cl$fold))
  if (length(folds) < 2) return(NULL)
  dplyr::bind_rows(lapply(folds, function(k) {
    tr <- cl[cl$fold != k, , drop = FALSE]
    te <- cl[cl$fold == k, , drop = FALSE]
    tg_tr <- make_targets(tr, cfg)
    tg_te <- make_targets(te, cfg, min_clusters = min(2, cfg$min_clusters_per_stratum))
    fit <- fit_theta(make_loss(adapter, state, tg_tr, cfg, box),
                     make_starts(box, cfg$cv_starts, cfg$seed + 100 + k), box, cfg)
    te_k <- te[te$stratum %in% names(tg_te$idx), , drop = FALSE]
    tibble::tibble(fold = k, n_train = nrow(tr), n_test = nrow(te),
                   loss_default = z_loss(adapter, state, tg_te, cfg, box, box$t_default),
                   loss_fit = z_loss(adapter, state, tg_te, cfg, box, fit$t),
                   rmse_default = rmse_primary(adapter, state, te_k, cfg, box$t_default),
                   rmse_fit = rmse_primary(adapter, state, te_k, cfg, fit$t))
  }))
}

# Cluster bootstrap refits. Resamples clusters with replacement (or uses cfg$boot_idx, a list of
# integer row index vectors into the state's cluster rows). Returns a natural scale matrix.
boot_fit <- function(adapter, state, cl, cfg, box, t_hat) {
  p <- adapter$params
  n <- nrow(cl)
  draws <- cfg$boot_idx %||% with_seed(cfg$seed + 1, lapply(seq_len(cfg$n_boot), function(b) sample.int(n, n, replace = TRUE)))
  res <- parallel::mclapply(seq_along(draws), mc.cores = cfg$n_cores, FUN = function(b) {
    tryCatch({
      tg <- make_targets(cl[draws[[b]], , drop = FALSE], cfg)
      fit <- fit_theta(make_loss(adapter, state, tg, cfg, box),
                       c(list(t_hat), if (cfg$boot_starts > 1) list(box$t_default)),
                       box, cfg)
      from_t(fit$t, p$transform, p$lower, p$upper)
    }, error = function(e) rep(NA_real_, nrow(p)))
  })
  m <- do.call(rbind, res)
  colnames(m) <- p$name
  m
}

boot_intervals <- function(m, level) {
  a <- (1 - level) / 2
  tibble::tibble(parameter = colnames(m),
                 lower = apply(m, 2, stats::quantile, probs = a, na.rm = TRUE, names = FALSE),
                 upper = apply(m, 2, stats::quantile, probs = 1 - a, na.rm = TRUE, names = FALSE),
                 boot_sd = apply(m, 2, stats::sd, na.rm = TRUE),
                 n_boot_ok = colSums(!is.na(m)))
}

# Profile of the data loss (z term plus slope term, no ridge) over each parameter's whole box,
# other parameters re-optimised. A parameter is flat when the region where the profile stays
# within profile_delta of the minimum covers at least flat_frac of the box (transformed scale).
profile_loss <- function(adapter, state, tg, cfg, box, t_hat) {
  p <- adapter$params; np <- nrow(p)
  fn <- make_loss(adapter, state, tg, cfg, box, ridge = FALSE, slope = TRUE)
  base <- fn(t_hat)
  prof <- dplyr::bind_rows(parallel::mclapply(seq_len(np), mc.cores = min(cfg$n_cores, np), FUN = function(j) {
    grid <- sort(unique(c(seq(box$t_lower[j], box$t_upper[j], length.out = cfg$profile_points), t_hat[j])))
    vals <- vapply(grid, function(tj) {
      if (np == 1) return(fn(tj))
      free <- setdiff(seq_len(np), j)
      f <- function(tf) { t <- t_hat; t[free] <- tf; t[j] <- tj; fn(t) }
      sub <- list(lower = box$t_lower[free], upper = box$t_upper[free], range = box$range[free], t_default = box$t_default[free])
      fit <- fit_theta(f, list(t_hat[free], box$t_default[free]), c(sub, list(t_lower = sub$lower, t_upper = sub$upper)), cfg)
      fit$value
    }, numeric(1))
    tibble::tibble(parameter = p$name[j], t_value = grid,
                   value = from_t(grid, rep(p$transform[j], length(grid)), rep(p$lower[j], length(grid)), rep(p$upper[j], length(grid))),
                   profile_loss = vals)
  }))
  mn <- min(prof$profile_loss, base)
  prof$delta <- prof$profile_loss - mn
  prof
}

profile_flags <- function(prof, adapter, box, cfg) {
  p <- adapter$params
  dplyr::bind_rows(lapply(seq_len(nrow(p)), function(j) {
    d <- prof[prof$parameter == p$name[j], ]
    ins <- d$delta <= cfg$profile_delta
    ext <- if (any(ins)) (max(d$t_value[ins]) - min(d$t_value[ins])) / box$range[j] else 0
    tibble::tibble(parameter = p$name[j], extent_in_region = ext, contraction = 1 - ext,
                   region_lower = if (any(ins)) min(d$value[ins]) else NA_real_,
                   region_upper = if (any(ins)) max(d$value[ins]) else NA_real_,
                   flat = ext >= cfg$flat_frac)
  }))
}
