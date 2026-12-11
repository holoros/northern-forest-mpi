# Loss: weighted squared standardized error of aggregate targets
#     + w_slope * sum over slope_targets of ((b - 1) / slope_sd)^2     (b = slope of observed on predicted, cluster level)
#     + w_ridge * sum(((t - t_default) / t_range)^2)                    (transformed space, range normalized)

agg_matrix <- function(m, tg) {
  unlist(lapply(tg$idx, function(i) {
    w <- tg$w[i]
    colSums(m[i, , drop = FALSE] * w) / sum(w)
  }), use.names = FALSE)
}

slope_obs_on_pred <- function(obs, pred) {
  vp <- sum((pred - mean(pred))^2)
  if (vp < 1e-12) return(0)
  sum((pred - mean(pred)) * (obs - mean(obs))) / vp
}

predict_matrix <- function(adapter, theta, state, cl, targets) {
  pr <- adapter$run(theta, state, cl)
  cn <- pr[["cluster"]]
  if (is.null(cn)) stop("run() must return a `cluster` column")
  if ("net" %in% targets && is.null(pr[["net"]]) && !is.null(pr[["gross"]]) && !is.null(pr[["mortality"]]) && !is.null(pr[["ingrowth"]]))
    pr[["net"]] <- pr[["gross"]] - pr[["mortality"]] + pr[["ingrowth"]]
  miss <- targets[vapply(targets, function(t) is.null(pr[[t]]), logical(1))]
  if (length(miss)) stop("run() output lacks: ", paste(miss, collapse = ", "))
  k <- if (identical(as.character(cn), cl$cluster)) seq_along(cn) else match(cl$cluster, cn)
  if (anyNA(k)) stop("run() did not return every cluster")
  m <- matrix(unlist(lapply(targets, function(t) pr[[t]][k]), use.names = FALSE), ncol = length(targets))
  if (any(!is.finite(m))) return(NULL)
  m
}

loss_parts <- function(m, tg, cfg) {
  pa <- agg_matrix(m, tg)
  z <- (pa - tg$tbl$obs) / tg$tbl$se
  sl <- 0
  for (s in cfg$slope_targets) {
    j <- match(s, tg$tg)
    b <- slope_obs_on_pred(tg$obs_m[, j], m[, j])
    sl <- sl + cfg$w_slope * ((b - 1) / cfg$slope_sd)^2
  }
  c(z = sum(tg$tbl$wt * z^2), slope = sl)
}

ridge_term <- function(t, box, cfg) cfg$w_ridge * sum(((t - box$t_default) / box$range)^2)

# Returns f(t, parts = FALSE) on the transformed scale.
make_loss <- function(adapter, state, tg, cfg, box, ridge = TRUE, slope = TRUE) {
  p <- adapter$params
  cfg_l <- cfg
  if (!slope) cfg_l$slope_targets <- character()
  function(t, parts = FALSE) {
    th <- stats::setNames(from_t(t, p$transform, p$lower, p$upper), p$name)
    m <- predict_matrix(adapter, th, state, tg$cl, cfg$targets)
    if (is.null(m)) return(if (parts) c(z = NA_real_, slope = NA_real_, ridge = NA_real_) else 1e12)
    lp <- loss_parts(m, tg, cfg_l)
    rd <- if (ridge) ridge_term(t, box, cfg) else 0
    if (parts) c(lp, ridge = rd) else sum(lp) + rd
  }
}
