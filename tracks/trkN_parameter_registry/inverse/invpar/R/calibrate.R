# calibrate(), as_registry_rows(), write_registry()

registry_columns <- c("model", "model_version", "state", "arm", "scenario", "parameter_group", "parameter",
  "value", "value_type", "unit", "status", "default_value", "interval_lower", "interval_upper",
  "interval_type", "n_fit", "fit_data", "derivation", "detail_file", "source_file", "source_host",
  "source_md5", "extracted_on", "notes")

calibrate <- function(adapter, state, data, config = list()) {
  validate_adapter(adapter)
  cfg <- merge_config(config)
  say <- function(...) if (isTRUE(cfg$verbose)) message(...)
  p <- adapter$params
  pack_path <- NA_character_; pack_md5 <- NA_character_
  if (is.character(data)) {
    pack_path <- normalizePath(pack_file(data), mustWork = TRUE)
    pack_md5 <- unname(tools::md5sum(pack_path))
    cl <- read_pack(data, state, adapter$required_cols %||% character())
  } else {
    validate_pack(data, adapter$required_cols %||% character())
    cl <- data[data$state == state, , drop = FALSE]
    if (!nrow(cl)) stop("No rows for state ", state)
  }
  box <- param_box(p)
  tg <- make_targets(cl, cfg)
  cl <- tg$cl  # clusters of kept strata only
  fn <- make_loss(adapter, state, tg, cfg, box)
  say("fitting ", state, " (", nrow(cl), " clusters)")
  fit <- fit_theta(fn, make_starts(box, cfg$n_starts, cfg$seed), box, cfg)
  t_hat <- fit$t
  theta <- stats::setNames(from_t(t_hat, p$transform, p$lower, p$upper), p$name)
  theta_default <- adapter_defaults(adapter)
  parts_def <- fn(box$t_default, parts = TRUE)
  parts_opt <- fn(t_hat, parts = TRUE)
  at_bound <- (t_hat - box$t_lower) / box$range < cfg$bound_tol | (box$t_upper - t_hat) / box$range < cfg$bound_tol

  prof <- flags <- NULL
  if (isTRUE(cfg$run_profile)) {
    say("profiling")
    prof <- profile_loss(adapter, state, tg, cfg, box, t_hat)
    flags <- profile_flags(prof, adapter, box, cfg)
  }
  boot <- ci <- NULL
  if (isTRUE(cfg$run_boot)) {
    say("bootstrap ", cfg$n_boot)
    boot <- boot_fit(adapter, state, cl, cfg, box, t_hat)
    ci <- boot_intervals(boot, cfg$ci_level)
  }
  cv <- NULL
  if (isTRUE(cfg$run_cv)) {
    say("cross fitting")
    cv <- cross_fit(adapter, state, cl, cfg, box)
  }
  diag <- list(
    convergence = list(code = fit$code, message = fit$message, n_starts = nrow(fit$starts),
                       n_starts_agree = fit$n_agree, starts = fit$starts),
    loss_default = parts_def, loss_opt = parts_opt,
    loss_total_default = sum(parts_def), loss_total_opt = sum(parts_opt),
    at_bound = stats::setNames(at_bound, p$name),
    identifiability = flags, cross_fit = cv,
    heldout_improvement = if (is.null(cv)) NA_real_ else sum(cv$loss_default) - sum(cv$loss_fit),
    heldout_rmse_default = if (is.null(cv)) NA_real_ else mean(cv$rmse_default),
    heldout_rmse_fit = if (is.null(cv)) NA_real_ else mean(cv$rmse_fit),
    targets = tg$tbl
  )
  structure(list(state = state, adapter = adapter[c("name", "version")], params = p,
                 registry_model = adapter$registry_model %||% adapter$name,
                 theta = theta, theta_default = theta_default, intervals = ci, boot = boot,
                 profile = prof, diagnostics = diag, config = cfg,
                 n_clusters = nrow(cl), n_plots = sum(cl$n_plots),
                 pack_path = pack_path, pack_md5 = pack_md5),
            class = "invpar_fit")
}

print.invpar_fit <- function(x, ...) {
  cat("invpar fit:", x$adapter$name, x$adapter$version, "state", x$state, "\n")
  cat("clusters:", x$n_clusters, " plots:", x$n_plots, "\n")
  d <- x$diagnostics
  cat(sprintf("loss default %.2f, optimum %.2f; held-out improvement %.2f\n",
              d$loss_total_default, d$loss_total_opt, d$heldout_improvement))
  out <- tibble::tibble(parameter = names(x$theta), default = x$theta_default, fitted = x$theta)
  if (!is.null(x$intervals)) out <- dplyr::left_join(out, x$intervals[c("parameter", "lower", "upper")], by = "parameter")
  if (!is.null(d$identifiability)) out <- dplyr::left_join(out, d$identifiability[c("parameter", "flat")], by = "parameter")
  print(out)
  invisible(x)
}

as_registry_rows <- function(fit, extracted_on = Sys.Date()) {
  cfg <- fit$config; p <- fit$params; d <- fit$diagnostics
  have_ci <- !is.null(fit$intervals); have_fl <- !is.null(d$identifiability)
  rows <- lapply(seq_len(nrow(p)), function(j) {
    nm <- p$name[j]
    flat <- have_fl && isTRUE(d$identifiability$flat[d$identifiability$parameter == nm])
    as_default <- flat && cfg$emit_flat_as == "default"
    ci <- if (have_ci) fit$intervals[fit$intervals$parameter == nm, ] else NULL
    notes <- c(
      sprintf("n_clusters=%d", fit$n_clusters),
      if (have_ci) sprintf("bootstrap B=%d (ok %d), percentile %.0f%%", cfg$n_boot, ci$n_boot_ok, 100 * cfg$ci_level),
      if (flat) "Profile flat: parameter not identified by these targets" else NULL,
      if (as_default) "value held at default, not estimated" else NULL,
      if (isTRUE(d$at_bound[[nm]])) "fitted value at or near a search bound" else NULL,
      if (!is.na(d$heldout_improvement)) sprintf("held-out z loss improvement over default (sum over folds)=%.4g", d$heldout_improvement) else NULL,
      if (nzchar(cfg$notes_extra)) cfg$notes_extra else NULL)
    use_fit <- !as_default
    tibble::tibble(
      model = cfg$model_label %||% fit$registry_model,
      model_version = fit$adapter$version, state = fit$state, arm = cfg$arm, scenario = cfg$scenario,
      parameter_group = if ("group" %in% names(p)) p$group[j] else "calibration_scalar",
      parameter = nm,
      value = fmt_num(if (use_fit) fit$theta[[nm]] else fit$theta_default[[nm]]),
      value_type = "numeric", unit = p$unit[j],
      status = if (use_fit) "calibrated" else "default",
      default_value = if (use_fit) fmt_num(fit$theta_default[[nm]]) else "",
      interval_lower = if (use_fit && have_ci) fmt_num(ci$lower) else "",
      interval_upper = if (use_fit && have_ci) fmt_num(ci$upper) else "",
      interval_type = if (use_fit && have_ci) sprintf("%.0f%% bootstrap", 100 * cfg$ci_level) else "none",
      n_fit = if (use_fit) as.character(fit$n_plots) else "",
      fit_data = if (use_fit) (cfg$fit_data_label %||% sprintf("FIA remeasurement pair aggregate targets (%s), data pack %s",
                                                         fit$state, if (is.na(fit$pack_path)) "in memory" else basename(fit$pack_path))) else "",
      derivation = if (use_fit) sprintf(
        "Minimised weighted squared standardized error of aggregate %s targets plus calibration slope term (%s, w=%g) and ridge toward default (w=%g) over a bounded transformed space with %s and %d starts; invpar calibrate() in trackC/invpar/R/calibrate.R.",
        paste(cfg$targets, collapse = "/"), paste(cfg$slope_targets, collapse = "/"), cfg$w_slope, cfg$w_ridge,
        cfg$optim_method, cfg$n_starts) else "",
      detail_file = "",
      source_file = if (is.na(fit$pack_path)) "" else fit$pack_path,
      source_host = cfg$source_host,
      source_md5 = if (is.na(fit$pack_md5)) "" else fit$pack_md5,
      extracted_on = format(extracted_on),
      notes = paste(notes, collapse = "; "))
  })
  out <- dplyr::bind_rows(rows)
  out[registry_columns]
}

# Append rows to a registry CSV (header written when the file is new or empty).
write_registry <- function(rows, path) {
  if (!identical(names(rows), registry_columns)) stop("rows do not match the registry schema columns")
  new <- !file.exists(path) || file.size(path) == 0
  readr::write_csv(rows, path, append = !new, col_names = new, na = "")
  invisible(path)
}
