## Technical report figures, CRSF house register (theme_wl tokens; showtext not installed on this host, so the installed sans is used).
## Inputs are aggregate tables only. Outputs: fig1..fig4 PNG at 300 dpi plus 72 dpi thumbnails.
suppressMessages({library(ggplot2); library(data.table); library(patchwork)})
H <- Sys.getenv("HOME")
wl <- list(poi="#134a31", context="#9DB2C0", band="#79bde9", ink="#14201a", muted="#4a5750", faint="#5f6b65", rule="#d3dcd6",
           cat=c("#0072b2","#e69f00","#009e73","#cc79a7","#56b4e9","#d55e00"))
theme_wl <- function(b=13) theme_minimal(base_size=b) + theme(panel.grid.minor=element_blank(), panel.grid.major=element_line(colour=wl$rule, linewidth=0.3),
  plot.title=element_text(face="bold", size=rel(1.25), colour=wl$ink), plot.subtitle=element_text(colour=wl$muted), axis.title=element_text(face="bold", colour=wl$ink),
  axis.text=element_text(colour=wl$muted), strip.text=element_text(face="bold", hjust=0, colour=wl$ink), plot.caption=element_text(colour=wl$faint, hjust=0, size=rel(0.75)),
  plot.title.position="plot", plot.caption.position="plot", plot.background=element_rect(fill="white", colour=NA), legend.position="top", legend.title=element_text(face="bold"))
sv <- function(p, f, w, h){ ggsave(paste0(f,".png"), p, width=w, height=h, dpi=300); ggsave(paste0(f,"_thumb.png"), p, width=w, height=h, dpi=72) }
SN <- c(ME="Maine",NH="New Hampshire",VT="Vermont",MI="Michigan",WI="Wisconsin",MN="Minnesota"); so <- names(SN)

## Figure 1: MPI by model and state with 95% bootstrap interval in each cell
S <- fread(file.path(H,"jobs/nf_mpi_relabel_20261118/data_fig1_scorecard_v3.csv"))[in_headline_scorecard==TRUE]
lab <- c(fvs="FVS default", fvs_recal="FVS recalibrated", osm="OSM", acd141="AcadianGY 14.1", acd143="AcadianGY 14.3", cem="CEM", landis="LANDIS-II", cbm_gated="CBM, FVS curves", cbm_af="CBM, Gompertz", fia_curves="FIA yield curves", E_state="Ensemble")
cat("models:", paste(unique(S$model), collapse=", "), "\n")
S <- S[model %in% names(lab)][, m:=factor(lab[model], levels=rev(unique(lab)))][, st:=factor(SN[state], levels=SN)]
S[, txt:=sprintf("%.0f\n%.0f to %.0f", MPI, lo95, hi95)][, tier2:=tier!=1]
p1 <- ggplot(S, aes(st, m, fill=MPI)) + geom_tile(colour="white", linewidth=1.2) +
  geom_text(aes(label=txt, fontface=ifelse(tier2,"italic","bold")), size=3.1, lineheight=0.9, colour=ifelse(S$MPI>62 | S$MPI<38,"white",wl$ink)) +
  scale_fill_gradient2(low="#b2182b", mid="#f7f3d6", high=wl$poi, midpoint=55, limits=c(0,100), name="MPI (0 to 100)") +
  scale_x_discrete(position="top") + labs(x=NULL, y=NULL) + theme_wl() + theme(panel.grid=element_blank(), legend.key.width=unit(1.6,"cm"))
sv(p1, "fig1_mpi_scorecard", 9, 6.2)

## Figure 2: FVS scenario trajectories by state (six panels)
Tt <- fread(file.path(H,"jobs/tech_report_20261208/trackC/state_by_year_totals.csv"))
Tt[, st:=factor(SN[state], levels=SN)][, sc:=ifelse(scenario=="NOH","No harvest","2.0% per year harvest")][, arm2:=ifelse(arm=="default","Default FVS","Recalibrated FVS")]
p2 <- ggplot(Tt, aes(year, vol_total_Mm3, colour=sc, linetype=arm2, group=interaction(sc,arm2))) + geom_line(linewidth=0.9) +
  facet_wrap(~st, ncol=3, scales="free_y") + scale_colour_manual(values=c("No harvest"=wl$context, "2.0% per year harvest"=wl$poi), name=NULL) +
  scale_linetype_manual(values=c("Default FVS"="solid","Recalibrated FVS"="22"), name=NULL) + expand_limits(y=0) +
  labs(x="Year", y=expression(bold("Total stem volume (Mm"^3*")"))) + theme_wl() + theme(legend.key.width=unit(1.4,"cm"))
sv(p2, "fig2_fvs_scenarios", 10, 6.2)

## Figure 3: 50 year no harvest change by engine and state
B <- fread(file.path(H,"jobs/ncasi_ghpush_20261209/stage/tracks/trkD_scenarios/results/trackB_scenario_summary.csv"))[scenario=="no_harvest"]
cat("engines in summary:", paste(unique(B$engine), collapse=", "), "\n")
f50 <- merge(Tt[scenario=="NOH" & year==2050, .(state, arm, v50=vol_total_Mm3)], Tt[scenario=="NOH" & year==2000, .(state, arm, v0=vol_total_Mm3)], by=c("state","arm"))
D <- rbind(f50[, .(engine=ifelse(arm=="default","FVS default","FVS recalibrated"), state, chg=100*(v50/v0-1))],
  B[engine=="cbm_gated", .(engine="CBM, FVS curves", state, chg=change_pct)], B[grepl("cem", engine), .(engine="CEM", state, chg=change_pct)],
  data.table(engine="CBM, Gompertz", state=c("MI","MN","WI"), chg=c(17.2,30.8,25.7)),
  data.table(engine="FIA yield curves", state=so, chg=c(47.9,27.6,30.5,51.3,48.3,44.9)),
  data.table(engine=c("LANDIS-II","OSM","AcadianGY 14.1","AcadianGY 14.3"), state="ME", chg=c(90.6,75.1,26.4,94.5)))
D[, st:=factor(SN[state], levels=SN)]; ord <- D[, .(m=median(chg)), by=engine][order(m), engine]; D[, engine:=factor(engine, levels=ord)]
print(dcast(D, engine~state, value.var="chg")[, lapply(.SD, function(x) if(is.numeric(x)) round(x,1) else x)])
p3 <- ggplot(D, aes(chg, engine, colour=st)) + geom_vline(xintercept=0, colour=wl$context, linewidth=0.6) + geom_point(size=3.4, alpha=0.9) +
  scale_colour_manual(values=setNames(wl$cat, SN), name=NULL) + scale_x_continuous(labels=function(x) paste0(ifelse(x>0,"+",""), x, "%")) +
  labs(x="Change in aboveground live stock over 50 years, no harvest", y=NULL) + theme_wl() + guides(colour=guide_legend(nrow=1))
sv(p3, "fig3_noharvest_50yr", 9, 5.2)

## Figure 4: Garcia shortfall and land value (four panels)
G <- fread(file.path(H,"jobs/garcia_ny_20261209/garcia_ny_summary.csv"))[, .(state, v=ratio)]
M <- fread(file.path(H,"jobs/garcia_maptest_20261209/maptest_matched_summary.csv"))[, .(state, v=ratio_map_obsnet)]
N <- fread(file.path(H,"jobs/nolte_join_20261209/nolte_loso_by_state.csv"))
bar <- function(d, ttl, xl, lim, ref=1) { d[, st:=factor(state, levels=rev(c(so,"NY")))]
  ggplot(d, aes(v, st)) + geom_vline(xintercept=ref, colour=wl$context, linewidth=0.7, linetype="22") + geom_segment(aes(x=ref, xend=v, yend=st), colour=wl$band, linewidth=1.6) +
  geom_point(size=3.2, colour=wl$poi) + geom_text(aes(label=sprintf("%.2f", v)), hjust=-0.45, size=3.2, colour=wl$ink) + coord_cartesian(xlim=lim) + labs(title=ttl, x=xl, y=NULL) + theme_wl(12) }
pa <- bar(G, "(a) Stand model engine", "Modeled over observed net growth", c(0.3,1.1))
pb <- bar(M, "(b) Biomass mapping alone", "Mapped over observed net growth", c(0.3,1.1))
W <- dcast(N[model %in% c("M1","M12")], state~model, value.var=c("logloss","bias"))
pc <- bar(W[, .(state, v=1000*(logloss_M12-logloss_M1))], "(c) Land value added to harvest model", "Change in held out log loss (× 1,000)", c(min(1000*(W$logloss_M12-W$logloss_M1))*1.25, 3), ref=0)
B2 <- melt(W[, .(state, `Harvest probability`=abs(bias_M1), `Plus land value`=abs(bias_M12))], id.vars="state"); B2[, st:=factor(state, levels=rev(so))]
pd <- ggplot(B2, aes(value, st, colour=variable)) + geom_line(aes(group=st), colour=wl$band, linewidth=1.6) + geom_point(size=3.2) +
  scale_colour_manual(values=c("Harvest probability"=wl$context, "Plus land value"=wl$poi), name=NULL) + labs(title="(d) Bias in predicted harvest rate", x="Absolute bias (%)", y=NULL) + theme_wl(12)
sv((pa | pb) / (pc | pd), "fig4_garcia_landvalue", 10, 7.4)
cat("DONE\n")
