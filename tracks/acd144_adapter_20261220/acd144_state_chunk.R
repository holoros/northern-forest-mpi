# PERSEUS-ME acd144 A3: statewide chunk runner for AcadianGY 12.5.1 + FVS-ACD 14.3 switches (arm A0) inside the tree list engine
# core (run_treelist144.py). Branch logic of engines/acd141/acd141_chunk.R (no harvest branch, each harvest management starts from the
# no harvest state at its first entry, proportional partial harvest of every record's stems, annual steps, 5 yr snapshots k = 0..10)
# with the engine setup of tracks/acd144/engines/acd144/acd144_bk_chunk.R (production AcadianGY.R sourced directly, ops by make_ops,
# stand$esi set after make_stand, sdimax.brms and eco.l3 per stand, switches by env, default all four on and lref 0).
# DEVIATION D13 (A3): thin.year is ACTIVE. After each scenario cut at offset 5k the stand ops carry thin.year = the tree year at the cut
# (cur$year[1], 5k), so the 14.3 years since cut term sees ysc = year - thin.year = 0 at the first annual step after the cut
# (the acd144_pairs.R convention tst0 = 0) and grows by one per annual step; a later cut resets it. Before the first cut thin.year is NA
# (identical to the no harvest branch). The acd141 statewide run used no tst.
# args: engine.R trees.csv stands.csv sched.csv out.csv     (writes out.csv, out.csv.fail.csv, out.csv.audit.csv)
a <- commandArgs(TRUE)
suppressPackageStartupMessages(library(dplyr))
source(a[1])
calib.fvs <- data.frame(sp = unique(sp.attr$species), ddbh.mult = 1, dht.mult = 1, mort.mult = 1, max.dbh = 200, max.height = 50, stringsAsFactors = FALSE)
sw <- function(v, d) identical(Sys.getenv(v, as.character(d)), "1")
LREF <- as.numeric(Sys.getenv("ACD144_LREF", "0"))
TR <- read.csv(a[2], stringsAsFactors = FALSE, colClasses = c(stand_id = "character"))
ST <- read.csv(a[3], stringsAsFactors = FALSE, colClasses = c(stand_id = "character", eco = "character"))
SC <- read.csv(a[4], stringsAsFactors = FALSE, colClasses = c(stand_id = "character"))
mk <- function(r) {
  # x144m4e arm of record (Riverwood bridge): ops from customRun (ingrowth Yes, min dbh 5.0 cm, cut point 0, thin.mod default Yes, SBW No,
  # v144 mortality and beech sprouting TRUE, v144 ingrowth rate FALSE) plus bridge env switches V_TREEMORT 1, V_LREF ln5, V_SDICAP 1,
  # V_CR 1, V_DGE 1, V_DHTD 1 (V_DG and V_DHT unset). use.treemort.v143.cut is not set by the bridge (FALSE).
  make_ops(use.ingrowth = TRUE, ingrowth.min.dbh = 5.0, ingrowth.thrshld = 0, use.cap.dbh = TRUE, use.cap.ht = TRUE,
           use.thin.mod = TRUE, use.sbw.mod = FALSE, use.cr.acd.v143 = TRUE,
           use.ingrowth.v144 = FALSE, use.sprout.beech.v144 = TRUE, use.mort.harvest.v144 = TRUE,
           use.mort.hwclass.v144 = TRUE, use.mort.beech.v144 = TRUE,
           use.treemort.v143 = TRUE, treemort.v143.lref = 1.6094379124341003, use.sdimax.cap.v143 = TRUE,
           use.dg.v143e = TRUE, use.dht.v143d = TRUE)
}
# 14.4 file takes per stand SDImax and L3 from env (ACD_SDIMAX_BRMS, ACD_ECO_L3), as the bridge sets them; ACD_JURIS stays unset (ME reference)
setenv_stand <- function(r) {
  if (!is.null(r$sdib) && is.finite(r$sdib)) Sys.setenv(ACD_SDIMAX_BRMS = r$sdib) else Sys.unsetenv("ACD_SDIMAX_BRMS")
  if (!is.null(r$eco) && !is.na(r$eco) && nzchar(r$eco)) Sys.setenv(ACD_ECO_L3 = r$eco) else Sys.unsetenv("ACD_ECO_L3")
  Sys.unsetenv("ACD_JURIS")
}
# x142 survival multiplier, fold 0 (full sample), form S3 from x142_gseq_noG.csv (bridge_silc3_esi.R xterms/xmult): mort.mult is multiplied by
# exp(sg %*% b[1:4] + log(d) b[5]) for the call and the production multiplier is restored on the output (D6 of the bridge). G and R rows are none.
XB <- as.numeric(strsplit("1.625035393 1.978962102 2.257966744 1.933172412 -0.573152956", " ")[[1]])
xgrp <- function(sp) ifelse(sp %in% c("BF", "RS", "BS", "WS", "NS"), "SF", ifelse(sp %in% c("PB", "GB", "BP", "BT", "QA", "PR", "PC"), "IH",
                     ifelse(sp %in% c("WP", "RN", "JP", "EH", "WC", "TA", "OS", "SP", "NC", "RC", "BN", "SC", "PP"), "OS", "NH")))
xsurv <- function(tr) {
  d <- pmax(tr$dbh, 1e-6); g <- xgrp(tr$sp)
  sg <- sapply(c("SF", "OS", "IH", "NH"), function(s) as.numeric(g == s)); if (nrow(tr) == 1) sg <- matrix(sg, nrow = 1)
  as.vector(exp(cbind(sg, log(d)) %*% XB))
}
refill <- function(x) {
  for (v in c("ddbh.mult", "dht.mult", "mort.mult")) x[[v]][is.na(x[[v]])] <- 1
  x$max.dbh[is.na(x$max.dbh)] <- 200; x$max.height[is.na(x$max.height)] <- 50
  x
}
# n annual steps from tree list cur; ty = thin.year of the stand ops (NA before any cut)
step <- function(cur, st, o0, ty, n) {
  for (i in seq_len(n)) {
    o <- o0; o$thin.year <- ty
    assign("ops", o, envir = globalenv()); assign("stand", st, envir = globalenv())
    if (nrow(cur) > 0) {
      for (v in c("ddbh.mult", "mort.mult")) cur[[v]][is.na(cur[[v]])] <- 1
      base_m <- cur$mort.mult; ids <- cur$tree; cur$mort.mult <- cur$mort.mult * xsurv(cur)
    }
    out1 <- AcadianGYOneStand(tree = cur, stand = st, ops = o)
    if (nrow(cur) > 0 && !inherits(out1, "try-error") && all(c("mort.mult", "tree") %in% names(out1))) {
      k <- match(out1$tree, ids); hit <- !is.na(k); out1$mort.mult[hit] <- base_m[k[hit]]
    }
    cur <- refill(out1)
  }
  cur
}
snap <- function(cur, sid, mid, k, cut) {
  data.frame(stand_id = sid, mgmt = mid, k = k, tree = cur$tree, sp = cur$sp, dbh = cur$dbh, ht = cur$ht,
             expf = cur$expf, cut = cut, stringsAsFactors = FALSE)
}
out <- list(); fails <- list(); audit <- list(); cutlog <- list()
for (sid in unique(ST$stand_id)) {
  r <- ST[ST$stand_id == sid, ]; t <- TR[TR$stand_id == sid, ]
  res <- tryCatch({
    st <- make_stand(stand.id = sid, csi = r$csi, elev = r$elev_m, region = "ME")
    st$esi <- if (!is.null(r$esi) && is.finite(r$esi)) as.numeric(r$esi) else NA_real_
    tree <- data.frame(year = 0, plot = 1L, tree = t$tree, sp = t$sp, dbh = t$dbh, ht = ifelse(is.finite(t$ht) & t$ht > 0, t$ht, NA_real_),
                       hcb = NA_real_, cr = NA_real_, expf = t$expf, form = NA_character_, risk = NA_character_,
                       ddbh.mult = 1, dht.mult = 1, mort.mult = 1, max.dbh = 200, max.height = 50, stringsAsFactors = FALSE)
    setenv_stand(r); o0 <- mk(r)
    nh <- vector("list", 11); nh[[1]] <- tree; cur <- tree
    for (k in 1:10) {
      cur <- step(cur, st, o0, NA_real_, 5); nh[[k + 1]] <- cur
      if (k == 1) {    # year 0 heights: the engine's predicted start height where FIA gave none (pht of the first step)
        y1 <- step(tree, st, o0, NA_real_, 1); h0 <- y1$pht[match(tree$tree, y1$tree)]
        nh[[1]]$ht <- ifelse(is.na(tree$ht), h0, tree$ht)
      }
    }
    audit[[length(audit) + 1]] <- data.frame(stand_id = sid, esi_finite = is.finite(st$esi), sdib_used = nzchar(Sys.getenv("ACD_SDIMAX_BRMS")),
                                             eco_set = nzchar(Sys.getenv("ACD_ECO_L3")), csi = r$csi)
    o <- lapply(0:10, function(k) snap(nh[[k + 1]], sid, "no_harvest", k, 0))
    for (mid in setdiff(unique(SC$mgmt[SC$stand_id == sid]), "no_harvest")) {
      s <- SC[SC$stand_id == sid & SC$mgmt == mid, ]; E <- sort(s$offset[is.finite(s$offset)]); f <- s$fraction[1]
      if (!length(E)) next
      k0 <- E[1] / 5; cur <- nh[[k0 + 1]]; ty <- NA_real_
      for (k in k0:10) {
        is_cut <- (5 * k) %in% E
        cutv <- if (is_cut) cur$expf * f else 0 * cur$expf
        o[[length(o) + 1]] <- snap(cur, sid, mid, k, cutv)
        cur$expf <- cur$expf - cutv
        if (is_cut) {
          ty <- cur$year[1]    # D13: tree year at the cut = thin.year; ysc = 0 at the first annual step after it
          cutlog[[length(cutlog) + 1]] <- data.frame(stand_id = sid, mgmt = mid, k = k, offset = 5 * k, thin_year = ty)
        }
        if (k < 10) cur <- step(cur, st, o0, ty, 5)
      }
    }
    do.call(rbind, o)
  }, error = function(e) { fails[[length(fails) + 1]] <<- data.frame(stand_id = sid, note = substr(conditionMessage(e), 1, 180)); NULL })
  if (!is.null(res)) out[[length(out) + 1]] <- res
}
write.csv(if (length(out)) do.call(rbind, out) else data.frame(), a[5], row.names = FALSE)
write.csv(if (length(fails)) do.call(rbind, fails) else data.frame(stand_id = character(), note = character()),
          paste0(a[5], ".fail.csv"), row.names = FALSE)
if (length(audit)) write.csv(do.call(rbind, audit), paste0(a[5], ".audit.csv"), row.names = FALSE)
if (length(cutlog)) write.csv(do.call(rbind, cutlog), paste0(a[5], ".cutlog.csv"), row.names = FALSE)
