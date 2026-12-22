suppressMessages({library(terra); library(data.table)})
W <- "/fs/scratch/PUOM0008/crsfaaron/trkB_landis_20261216"
out <- list()
for (st in c("NH","VT","MI","WI","MN","ME")) for (h in c("noharv","h2pct")) {
  R <- file.path(W,"runs",st,paste0(h,"_cap_d50_seed1234"))
  ok <- any(grepl("Model run is complete", readLines(file.path(R,"Landis-log.txt"), warn=FALSE)))
  cell <- fread(file.path(R,"build_summary.csv"))$cell_m[1]
  for (y in seq(0,50,10)) {
    f <- file.path(R,"output/biomass",sprintf("biomass-TotalBiomass-%d.tif",y))
    tg <- if (file.exists(f)) sum(values(rast(f))[,1], na.rm=TRUE)*cell^2/1e12 else NA_real_
    out[[length(out)+1]] <- data.table(state=st, scenario=h, year=y, cal_year=2025+y, complete=ok, agb_Tg=tg, agc_Tg_cf0.5=tg*0.5, promoted=!(st %in% c("MN","ME")), status=fifelse(st=="MN","demonstration only, failed Track B gate",fifelse(st=="ME","added 18 Dec 2026, outside the Track B gate set; cap does not bind (0 of 45 rows capped)","promoted")))
  }
}
d <- rbindlist(out); fwrite(d, file.path(W,"out","landis_trkB_stock_by_year_cap_ext_20261218.csv"))
w <- dcast(d, state ~ scenario + year, value.var="agb_Tg")
print(d[year %in% c(0,50), .(state,scenario,year,agb_Tg=round(agb_Tg,1))][order(state,scenario,year)])
print(d[year==50, .(chg_pct = round(100*(agb_Tg[scenario=="noharv"]/d[year==0 & scenario=="noharv" & state==.BY$state, agb_Tg]-1),1), vs_h2pct_pct=round(100*(agb_Tg[scenario=="h2pct"]/agb_Tg[scenario=="noharv"]-1),1)), by=state])
