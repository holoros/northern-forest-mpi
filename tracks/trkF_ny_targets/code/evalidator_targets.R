# evalidator_targets.R
# NCASI report card (six states): EVALIDator-equivalent statewide targets from FIADB DataMart CSVs.
# Path A (this script, R data.table): tree-level weights x EXPNS, stratum adjustment by tree size / SUBPTYP_GRM.
#   stock      : snum 10   AG dry biomass (DRYBIO_AG, no foliage), live trees DIA >= 1 in, forest land, EXPVOL eval (ST2401)
#   net growth : snum 311  MICR_TPAGROW_UNADJ_AL_FOREST x (END - BEGIN)/REMPER, EXPGROW eval (ST2403)
#                END = TREE.DRYBIO_AG for SURVIVOR/INGROWTH/REVERSION*, MIDPT.DRYBIO_AG for CUT*/DIVERSION*, 0 for MORTALITY*
#                BEGIN = GRM_BEGIN.DRYBIO_AG for SURVIVOR/CUT1/DIVERSION1/MORTALITY1, else 0
#   mortality  : snum 335  MICR_TPAMORT_UNADJ_AL_FOREST x MIDPT.DRYBIO_AG, EXPMORT eval
#   gross      : snum 1311 net + mortality (EVALIDator definition)
#   removals   : MICR_TPAREMV_UNADJ_AL_FOREST x MIDPT.DRYBIO_AG, EXPREMV eval
# Output: aggregate rows only. Inputs live in a restricted (700) folder.
suppressPackageStartupMessages(library(data.table))
args <- commandArgs(TRUE)
root <- if (length(args) >= 1) args[1] else "~/restricted/ncasi-modeleval/fia_data_rc"
states <- if (length(args) >= 2) strsplit(args[2], ",")[[1]] else c("ME","NH","VT","MI","WI","MN")
outdir <- if (length(args) >= 3) args[3] else "~/perseus_me/ncasi_rc/targets"
evalyr <- 24L
LB2TG <- 0.45359237 / 1e9
errlog <- file.path(outdir, "error_log.txt")

rd <- function(st, t, sel) {
  f <- file.path(path.expand(root), st, sprintf("%s_%s.csv", st, t))
  tryCatch(fread(f, select = sel, showProgress = FALSE, integer64 = "character"),
           error = function(e) { cat(format(Sys.time()), st, t, conditionMessage(e), "\n", file = errlog, append = TRUE); stop(e) })
}

one_state <- function(st) {
  code <- rd(st, "PLOT", c("STATECD"))$STATECD[1]
  ev_vol <- code * 10000L + evalyr * 100L + 1L
  ev_grm <- code * 10000L + evalyr * 100L + 3L
  pe <- rd(st, "POP_EVAL", c("EVALID", "EVAL_DESCR", "END_INVYR"))
  stopifnot(ev_vol %in% pe$EVALID, ev_grm %in% pe$EVALID)
  et <- rd(st, "POP_EVAL_TYP", c("EVAL_CN", "EVAL_TYP"))
  ps <- rd(st, "POP_STRATUM", c("CN", "EVALID", "EXPNS", "ADJ_FACTOR_MICR", "ADJ_FACTOR_SUBP", "ADJ_FACTOR_MACR"))
  pa <- rd(st, "POP_PLOT_STRATUM_ASSGN", c("PLT_CN", "STRATUM_CN", "EVALID"))
  pl <- rd(st, "PLOT", c("CN", "MACRO_BREAKPOINT_DIA", "REMPER"))
  setnames(pl, "CN", "PLT_CN")
  cd <- rd(st, "COND", c("PLT_CN", "CONDID", "COND_STATUS_CD", "CONDPROP_UNADJ", "PROP_BASIS"))

  strat <- function(ev) {
    x <- merge(pa[EVALID == ev], ps[EVALID == ev, .(STRATUM_CN = CN, EXPNS, ADJ_FACTOR_MICR, ADJ_FACTOR_SUBP, ADJ_FACTOR_MACR)], by = "STRATUM_CN")
    merge(x, pl, by = "PLT_CN")
  }
  sv <- strat(ev_vol); sg <- strat(ev_grm)

  # forest area (EVALIDator snum 2 style)
  ca <- merge(cd[COND_STATUS_CD == 1], sv, by = "PLT_CN")
  ca[, adj := fifelse(PROP_BASIS == "MACR", ADJ_FACTOR_MACR, ADJ_FACTOR_SUBP)]
  area_ha <- ca[, sum(CONDPROP_UNADJ * adj * EXPNS)] * 0.40468564224

  # stock
  tr <- rd(st, "TREE", c("CN", "PLT_CN", "CONDID", "STATUSCD", "DIA", "TPA_UNADJ", "DRYBIO_AG"))
  t1 <- tr[STATUSCD == 1 & DIA >= 1 & !is.na(TPA_UNADJ) & !is.na(DRYBIO_AG)]
  t1 <- merge(t1, cd[COND_STATUS_CD == 1, .(PLT_CN, CONDID)], by = c("PLT_CN", "CONDID"))
  t1 <- merge(t1, sv, by = "PLT_CN")
  t1[, adj := fifelse(DIA < 5, ADJ_FACTOR_MICR,
                fifelse(!is.na(MACRO_BREAKPOINT_DIA) & DIA >= MACRO_BREAKPOINT_DIA, ADJ_FACTOR_MACR, ADJ_FACTOR_SUBP))]
  stock <- t1[, sum(TPA_UNADJ * adj * DRYBIO_AG * EXPNS)] * LB2TG

  # GRM
  g <- rd(st, "TREE_GRM_COMPONENT", c("TRE_CN", "PLT_CN", "MICR_COMPONENT_AL_FOREST", "MICR_SUBPTYP_GRM_AL_FOREST",
                                     "MICR_TPAGROW_UNADJ_AL_FOREST", "MICR_TPAMORT_UNADJ_AL_FOREST", "MICR_TPAREMV_UNADJ_AL_FOREST"))
  setnames(g, c("TRE_CN", "PLT_CN", "comp", "sp", "tg", "tm", "trm"))
  b <- rd(st, "TREE_GRM_BEGIN", c("TRE_CN", "DRYBIO_AG")); setnames(b, "DRYBIO_AG", "BE")
  m <- rd(st, "TREE_GRM_MIDPT", c("TRE_CN", "DRYBIO_AG")); setnames(m, "DRYBIO_AG", "MI")
  e <- tr[, .(TRE_CN = CN, EN = DRYBIO_AG)]
  g <- merge(g, b, by = "TRE_CN", all.x = TRUE)
  g <- merge(g, m, by = "TRE_CN", all.x = TRUE)
  g <- merge(g, e, by = "TRE_CN", all.x = TRUE)
  g <- merge(g, sg, by = "PLT_CN")
  g[, adj := fcase(sp == 1, ADJ_FACTOR_SUBP, sp == 2, ADJ_FACTOR_MICR, sp == 3, ADJ_FACTOR_MACR, default = 0)]
  for (v in c("tg", "tm", "trm", "BE", "MI", "EN")) set(g, which(is.na(g[[v]])), v, 0)
  g[, endv := fcase(comp %in% c("SURVIVOR", "INGROWTH") | comp %like% "^REVERSION", EN,
                    comp %like% "^CUT" | comp %like% "^DIVERSION", MI, default = 0)]
  g[, begv := fifelse(comp %in% c("SURVIVOR", "CUT1", "DIVERSION1", "MORTALITY1"), BE, 0)]
  g <- g[!is.na(REMPER) & REMPER > 0]
  net  <- g[, sum(tg * adj * (endv - begv) / REMPER * EXPNS)] * LB2TG
  mort <- g[comp %like% "^MORTALITY", sum(tm * adj * MI * EXPNS)] * LB2TG
  remv <- g[comp %like% "^CUT" | comp %like% "^DIVERSION", sum(trm * adj * MI * EXPNS)] * LB2TG
  data.table(state = st, quantity = c("forest_area_ha", "stock", "gross_growth", "mortality", "net_growth", "removals"),
             evalid = c(ev_vol, ev_vol, ev_grm, ev_grm, ev_grm, ev_grm),
             ours = c(area_ha, stock, net + mort, mort, net, remv),
             n_plots = c(nrow(unique(ca, by = "PLT_CN")), uniqueN(t1$PLT_CN), rep(uniqueN(g$PLT_CN), 4)))
}

res <- rbindlist(lapply(states, function(s) { r <- one_state(s); gc(); r }))
fwrite(res, file.path(path.expand(outdir), "targets_pathA.csv"))
print(res)
