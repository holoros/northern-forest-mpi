# Bounded multi start search in transformed space, base R only.

make_starts <- function(box, n_starts, seed, extra = list()) {
  rnd <- with_seed(seed, lapply(seq_len(max(n_starts - 1, 0)), function(i)
    box$t_lower + stats::runif(length(box$range), 0.1, 0.9) * box$range))
  c(list(box$t_default), extra, rnd)
}

fit_theta <- function(fn, starts, box, cfg) {
  lo <- box$t_lower; hi <- box$t_upper
  one <- function(s) {
    if (cfg$optim_method == "Nelder-Mead") {
      fc <- function(t) fn(pmin(pmax(t, lo), hi))
      r <- stats::optim(s, fc, method = "Nelder-Mead", control = list(maxit = cfg$maxit * 5, parscale = box$range))
      r$par <- pmin(pmax(r$par, lo), hi)
    } else {
      r <- stats::optim(s, fn, method = "L-BFGS-B", lower = lo, upper = hi,
                        control = list(maxit = cfg$maxit, parscale = box$range, factr = 1e5))
    }
    r
  }
  fits <- lapply(starts, one)
  vals <- vapply(fits, function(r) r$value, numeric(1))
  b <- which.min(vals)
  list(t = fits[[b]]$par, value = vals[b], code = fits[[b]]$convergence,
       message = fits[[b]]$message %||% "",
       starts = tibble::tibble(start = seq_along(fits), value = vals,
                               code = vapply(fits, function(r) r$convergence, numeric(1))),
       n_agree = sum(vals - vals[b] <= 1e-3 * (1 + abs(vals[b]))))
}
