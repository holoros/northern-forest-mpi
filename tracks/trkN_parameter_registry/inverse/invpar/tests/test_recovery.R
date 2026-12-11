#!/usr/bin/env Rscript
# Headless recovery test. Exit status 0 on pass, 1 on any failure.
# Run: cd /home/aaron/jobs/param_registry_20261211/trackC/invpar && Rscript tests/test_recovery.R
suppressMessages({ library(dplyr); library(tibble); library(readr) })
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grepl("^--file=", args)])))
INVPAR_HOME <- normalizePath(file.path(here, ".."))
source(file.path(INVPAR_HOME, "load.R"))

fails <- character(); n_checks <- 0L
check <- function(label, ok) {
  n_checks <<- n_checks + 1L
  cat(sprintf("[%s] %s\n", if (isTRUE(ok)) "PASS" else "FAIL", label))
  if (!isTRUE(ok)) fails <<- c(fails, label)
}
B <- as.integer(Sys.getenv("INVPAR_TEST_B", "200"))
cores <- as.integer(Sys.getenv("INVPAR_TEST_CORES", "4"))
tmp <- tempfile("invpar_test_"); dir.create(tmp)

main <- function() {
  adapter <- surrogate_adapter()

  # 1 contract checks
  check("surrogate adapter validates", is.list(validate_adapter(adapter)))
  check("template adapter validates structurally", is.list(validate_adapter(engine_template_adapter())))
  check("template run() refuses to run (not implemented)",
        inherits(try(engine_template_adapter()$run(c(gross_scalar = 1, sdimax_mult = 1), "ME", NULL), silent = TRUE), "try-error"))
  bad <- adapter; bad$params$default[1] <- 99
  check("validate_adapter rejects default outside bounds", inherits(try(validate_adapter(bad), silent = TRUE), "try-error"))

  # 2 privacy guard
  leaky <- simulate_pack("ME", c(k = .08, bmax = 50, mu = .012, ig = .25, phantom = 1), 30, seed = 3)
  leaky$lat <- 45
  check("pack with a coordinate column is rejected", inherits(try(validate_pack(leaky), silent = TRUE), "try-error"))
  leaky$lat <- NULL; leaky$plt_cn <- 1
  check("pack with a plot identifier column is rejected", inherits(try(validate_pack(leaky), silent = TRUE), "try-error"))

  # 3 loss unit checks
  check("slope of obs on pred is 1 when pred equals obs", abs(slope_obs_on_pred(1:10, 1:10) - 1) < 1e-12)
  check("slope of obs on pred is 2 when obs = 2 * pred", abs(slope_obs_on_pred(2 * (1:10), 1:10) - 2) < 1e-12)

  # 4 two simulated states with different known truths, written to a data pack and read back
  truth <- list(
    ME = c(k = 0.080, bmax = 50, mu = 0.012, ig = 0.25, phantom = 1),
    NH = c(k = 0.065, bmax = 46, mu = 0.016, ig = 0.32, phantom = 1))
  packs <- dplyr::bind_rows(simulate_pack("ME", truth$ME, 300, seed = 101),
                            simulate_pack("NH", truth$NH, 300, seed = 202))
  pack_dir <- file.path(tmp, "pack"); dir.create(pack_dir)
  readr::write_csv(packs, file.path(pack_dir, "clusters.csv"))
  cfg <- list(n_boot = B, n_cores = cores, seed = 7,
              fit_data_label = "SIMULATED pairs (invpar recovery test), not FIA",
              notes_extra = "SIMULATED surrogate recovery test, not for the registry")
  fits <- list(); t0 <- Sys.time()
  for (st in names(truth)) {
    f <- calibrate(adapter, st, pack_dir, cfg)  # adding a state = data path + state code
    fits[[st]] <- f
    cat("\n--- ", st, " ---\n"); print(f)
    d <- f$diagnostics; id <- f$intervals
    ident <- setdiff(names(truth[[st]]), "phantom")
    for (nm in ident) {
      lo <- id$lower[id$parameter == nm]; hi <- id$upper[id$parameter == nm]
      tv <- truth[[st]][[nm]]
      # Single dataset coverage is a 95% event per interval, so a miss is expected about once in
      # 20 intervals. It is reported (INFO) and judged by the replicate study below, not pass/fail.
      cat(sprintf("[INFO] %s %s: true %.4g, bootstrap 95%% interval [%.4g, %.4g], %s\n", st, nm, tv, lo, hi,
                  if (tv >= lo && tv <= hi) "inside" else "OUTSIDE"))
    }
    check(sprintf("%s: unidentifiable parameter phantom flagged flat", st), isTRUE(d$identifiability$flat[d$identifiability$parameter == "phantom"]))
    check(sprintf("%s: identifiable parameters not flagged flat", st), !any(d$identifiability$flat[d$identifiability$parameter %in% ident]))
    check(sprintf("%s: optimum loss below default loss", st), d$loss_total_opt < d$loss_total_default)
    check(sprintf("%s: multistart agreement (>= 2 starts reach the best loss)", st), d$convergence$n_starts_agree >= 2)
    check(sprintf("%s: held-out improvement positive", st), d$heldout_improvement > 0)
    check(sprintf("%s: bootstrap resamples all converged", st), all(id$n_boot_ok == B))
  }
  cat(sprintf("\nelapsed fit time: %.1f s (B = %d, cores = %d)\n", as.numeric(difftime(Sys.time(), t0, units = "secs")), B, cores))

  # 5 registry rows
  rows <- dplyr::bind_rows(lapply(fits, as_registry_rows))
  check("registry rows have exactly the schema columns in order", identical(names(rows), registry_columns) && length(registry_columns) == 24)
  check("calibrated rows: 4 per state", sum(rows$status == "calibrated") == 8)
  check("flat parameter emitted as default with no interval",
        all(rows$status[rows$parameter == "phantom"] == "default") && all(rows$interval_lower[rows$parameter == "phantom"] == ""))
  cal <- rows[rows$status == "calibrated", ]
  check("calibrated rows carry default_value, interval, interval_type, n_fit, fit_data, derivation, source_md5",
        all(nzchar(cal$default_value), nzchar(cal$interval_lower), nzchar(cal$interval_upper), cal$interval_type == "95% bootstrap",
            nzchar(cal$n_fit), nzchar(cal$fit_data), nzchar(cal$derivation), nzchar(cal$source_md5)))
  check("no em dashes in registry text", !any(grepl("—", unlist(rows))))
  out <- file.path(tmp, "rows_test.csv")
  write_registry(rows, out); write_registry(rows[1:2, ], out)
  back <- readr::read_csv(out, col_types = readr::cols(.default = "c"), show_col_types = FALSE)
  check("write_registry appends (10 + 2 rows, one header)", nrow(back) == nrow(rows) + 2 && identical(names(back), registry_columns))

  # 6 replicate coverage study: R fresh simulated datasets per state (fixed seeds 9000 + job number),
  # bootstrap B_rep resamples each. Judged on pooled and per parameter coverage of the 95% interval.
  R <- as.integer(Sys.getenv("INVPAR_TEST_REPS", "20")); B_rep <- as.integer(Sys.getenv("INVPAR_TEST_BREP", "100"))
  jobs <- expand.grid(state = names(truth), rep = seq_len(R), stringsAsFactors = FALSE)
  t1 <- Sys.time()
  res <- parallel::mclapply(seq_len(nrow(jobs)), mc.cores = cores * 2, FUN = function(i) {
    st <- jobs$state[i]
    d <- simulate_pack(st, truth[[st]], 300, seed = 9000 + i)
    f <- calibrate(adapter, st, d, list(n_boot = B_rep, n_cores = 1, run_cv = FALSE, seed = 7))
    ci <- f$intervals; fl <- f$diagnostics$identifiability
    tibble::tibble(state = st, rep = jobs$rep[i], parameter = ci$parameter, truth = unname(truth[[st]][ci$parameter]),
                   lower = ci$lower, upper = ci$upper, flat = fl$flat[match(ci$parameter, fl$parameter)])
  })
  ok <- vapply(res, is.data.frame, logical(1))
  check(sprintf("replicate study: all %d replicate fits completed", nrow(jobs)), all(ok))
  cov <- dplyr::bind_rows(res[ok]) |> dplyr::mutate(inside = truth >= lower & truth <= upper)
  ident_cov <- cov |> dplyr::filter(parameter != "phantom")
  cat(sprintf("\nreplicate study: %d datasets per state, B = %d, elapsed %.1f s\n", R, B_rep,
              as.numeric(difftime(Sys.time(), t1, units = "secs"))))
  print(ident_cov |> dplyr::group_by(state, parameter) |> dplyr::summarise(coverage = mean(inside), n = dplyr::n(), .groups = "drop"))
  by_par <- ident_cov |> dplyr::group_by(parameter) |> dplyr::summarise(coverage = mean(inside), .groups = "drop")
  check(sprintf("pooled 95%% interval coverage of true values >= 0.88 (observed %.3f over %d intervals)", mean(ident_cov$inside), nrow(ident_cov)),
        mean(ident_cov$inside) >= 0.88)
  check(sprintf("per parameter coverage >= 0.80 (min observed %.3f)", min(by_par$coverage)), all(by_par$coverage >= 0.80))
  ph <- cov |> dplyr::filter(parameter == "phantom")
  check(sprintf("phantom flagged flat in >= 95%% of replicates (observed %.3f)", mean(ph$flat)), mean(ph$flat) >= 0.95)
  check("no identifiable parameter flagged flat in any replicate", !any(ident_cov$flat))
  invisible(NULL)
}

res <- try(main(), silent = FALSE)
if (inherits(res, "try-error")) { fails <- c(fails, "test script error"); cat("ERROR: ", conditionMessage(attr(res, "condition")), "\n") }
cat(sprintf("\n%d checks, %d failed\n", n_checks, length(fails)))
if (length(fails)) { cat("FAILED:\n", paste0(" - ", fails, collapse = "\n"), "\n"); quit(status = 1) }
cat("ALL PASSED\n"); quit(status = 0)
